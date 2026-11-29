import sys, os, zipfile, io, json
import numpy as np
import trimesh
from shapely.geometry import Polygon
from shapely.ops import unary_union
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Rectangle, Polygon as MPoly

CAMA = 256.0
MARGEN = 4.0
SEP = 7.0

COLORES = {
    "azul": "#1382FD", "grafito": "#3A3D44", "blanco": "#F2F2F5", "gris": "#9AA0A8",
    "naranja": "#FF5B00", "negro": "#2A2A30", "verde": "#00C96F", "cafe": "#8B5732",
    "natural": "#D8E6EE", "tpu": "#1E8BFF", "plata": "#C9CDD3",
}


def rx(g):
    a = np.radians(g)
    m = np.eye(4)
    m[1, 1], m[1, 2], m[2, 1], m[2, 2] = np.cos(a), -np.sin(a), np.sin(a), np.cos(a)
    return m


def base_mundo():
    m = np.zeros((4, 4))
    m[0, 2] = 1
    m[1, 0] = 1
    m[2, 1] = 1
    m[3, 3] = 1
    return m


def apoyo_plano(m):
    mejor = None
    for t in (np.eye(4), rx(180), rx(90), rx(-90),
              trimesh.transformations.rotation_matrix(np.pi / 2, [0, 1, 0]),
              trimesh.transformations.rotation_matrix(-np.pi / 2, [0, 1, 0])):
        c = m.copy()
        c.apply_transform(t)
        z0 = c.bounds[0][2]
        sel = (c.face_normals[:, 2] < -0.99) & (c.triangles_center[:, 2] < z0 + 0.05)
        area = c.area_faces[sel].sum()
        if mejor is None or area > mejor[0] + 1e-6:
            mejor = (area, t)
    return mejor[1]


def cargar(carpeta, archivo, orient="igual"):
    m = trimesh.load(os.path.join(carpeta, archivo), force="mesh")
    if orient == "voltear":
        m.apply_transform(rx(180))
    elif orient == "base":
        m.apply_transform(base_mundo())
    elif orient == "x-90":
        m.apply_transform(rx(-90))
    elif orient == "x90":
        m.apply_transform(rx(90))
    elif orient == "plano":
        m.apply_transform(apoyo_plano(m))
    m.apply_translation(-m.bounds[0])
    return m


def separar(m):
    partes = m.split(only_watertight=False)
    salida = []
    for p in partes:
        p = p.copy()
        p.apply_translation(-p.bounds[0])
        salida.append(p)
    return salida


def cortar_ojos(m, z):
    abajo = trimesh.intersections.slice_mesh_plane(m, [0, 0, -1], [0, 0, z], cap=True)
    arriba = trimesh.intersections.slice_mesh_plane(m, [0, 0, 1], [0, 0, z], cap=True)
    return abajo, arriba


def huella(m):
    tri = m.triangles[:, :, :2]
    polys = [Polygon(t) for t in tri if Polygon(t).area > 1e-6]
    return unary_union(polys).buffer(0)


def empacar(items):
    orden = sorted(items, key=lambda it: -max(it["ext"][0], it["ext"][1]) * min(it["ext"][0], it["ext"][1]))
    util = CAMA - 2 * MARGEN
    for intento in range(2):
        x = y = 0.0
        alto_fila = 0.0
        ok = True
        for it in orden:
            w, h = it["ext"][0], it["ext"][1]
            if intento == 1 and w > h and h <= util:
                w, h = h, w
                it["rot"] = True
            else:
                it["rot"] = False
            if x + w > util + 1e-6:
                x = 0.0
                y += alto_fila + SEP
                alto_fila = 0.0
            it["pos"] = (x, y)
            x += w + SEP
            alto_fila = max(alto_fila, h)
            if y + h > util + 1e-6 or w > util + 1e-6:
                ok = False
        if ok:
            ancho = max(it["pos"][0] + (it["ext"][1] if it["rot"] else it["ext"][0]) for it in orden)
            alto = max(it["pos"][1] + (it["ext"][0] if it["rot"] else it["ext"][1]) for it in orden)
            dx = (CAMA - ancho) / 2
            dy = (CAMA - alto) / 2
            for it in orden:
                it["pos"] = (it["pos"][0] + dx, it["pos"][1] + dy)
            return True
    return False


def ubicar(it):
    t = np.eye(4)
    if it["rot"]:
        t = trimesh.transformations.rotation_matrix(np.pi / 2, [0, 0, 1])
    salida = []
    ref = None
    for nombre, malla, fil in it["partes"]:
        c = malla.copy()
        c.apply_transform(t)
        salida.append([nombre, c, fil])
    lo = np.min([c.bounds[0] for _, c, _ in salida], axis=0)
    for s in salida:
        s[1].apply_translation([it["pos"][0] - lo[0], it["pos"][1] - lo[1], -lo[2]])
    return salida


def malla_xml(m, oid, nombre):
    v = "".join(f'<vertex x="{a:.4f}" y="{b:.4f}" z="{c:.4f}"/>' for a, b, c in m.vertices)
    t = "".join(f'<triangle v1="{a}" v2="{b}" v3="{c}"/>' for a, b, c in m.faces)
    return f'<object id="{oid}" type="model" name="{nombre}"><mesh><vertices>{v}</vertices><triangles>{t}</triangles></mesh></object>'


def escribir_3mf(ruta, objetos, titulo):
    recursos = []
    build = []
    oid = 1
    for nombre, partes in objetos:
        if len(partes) == 1:
            recursos.append(malla_xml(partes[0][1], oid, nombre))
            build.append(f'<item objectid="{oid}"/>')
            oid += 1
        else:
            ids = []
            for pn, pm, _ in partes:
                recursos.append(malla_xml(pm, oid, pn))
                ids.append(oid)
                oid += 1
            comps = "".join(f'<component objectid="{i}"/>' for i in ids)
            recursos.append(f'<object id="{oid}" type="model" name="{nombre}"><components>{comps}</components></object>')
            build.append(f'<item objectid="{oid}"/>')
            oid += 1
    modelo = ('<?xml version="1.0" encoding="UTF-8"?>'
              '<model unit="millimeter" xml:lang="es-EC" xmlns="http://schemas.microsoft.com/3dmanufacturing/core/2015/02">'
              f'<metadata name="Title">{titulo}</metadata><metadata name="Designer">N.A.V.I</metadata>'
              f'<resources>{"".join(recursos)}</resources><build>{"".join(build)}</build></model>')
    tipos = ('<?xml version="1.0" encoding="UTF-8"?><Types xmlns="http://schemas.openxmlformats.org/package/2006/content-types">'
             '<Default Extension="rels" ContentType="application/vnd.openxmlformats-package.relationships+xml"/>'
             '<Default Extension="model" ContentType="application/vnd.ms-package.3dmanufacturing-3dmodel+xml"/></Types>')
    rels = ('<?xml version="1.0" encoding="UTF-8"?><Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships">'
            '<Relationship Target="/3D/3dmodel.model" Id="rel0" Type="http://schemas.microsoft.com/3dmanufacturing/2013/01/3dmodel"/></Relationships>')
    with zipfile.ZipFile(ruta, "w", zipfile.ZIP_DEFLATED) as z:
        z.writestr("[Content_Types].xml", tipos)
        z.writestr("_rels/.rels", rels)
        z.writestr("3D/3dmodel.model", modelo)


def dibujar(ruta, titulo, colocados, filamentos):
    fig, ax = plt.subplots(figsize=(6.4, 7.2), dpi=150)
    ax.add_patch(Rectangle((0, 0), CAMA, CAMA, facecolor="#20242B", edgecolor="#5A6170", lw=1.5))
    for k in range(0, int(CAMA) + 1, 32):
        ax.plot([k, k], [0, CAMA], color="#2C313A", lw=0.6)
        ax.plot([0, CAMA], [k, k], color="#2C313A", lw=0.6)
    for nombre, partes in colocados:
        for pn, pm, fil in sorted(partes, key=lambda p: p[1].bounds[0][2]):
            g = huella(pm)
            geoms = [g] if g.geom_type == "Polygon" else list(g.geoms)
            for gg in geoms:
                ax.add_patch(MPoly(np.array(gg.exterior.coords), closed=True,
                                   facecolor=COLORES[filamentos[fil][1]], edgecolor="#0E1014", lw=0.5))
                for h in gg.interiors:
                    ax.add_patch(MPoly(np.array(h.coords), closed=True, facecolor="#20242B", edgecolor="#0E1014", lw=0.4))
    ax.set_xlim(-4, CAMA + 4)
    ax.set_ylim(-4, CAMA + 4)
    ax.set_aspect("equal")
    ax.axis("off")
    ax.set_title(titulo, fontsize=11, color="#111", pad=8)
    leyenda = "   ".join(f"{f}: {d[0]}" for f, d in filamentos.items())
    fig.text(0.5, 0.04, leyenda, ha="center", fontsize=8, color="#222")
    fig.savefig(ruta, bbox_inches="tight", facecolor="white")
    plt.close(fig)


def main(carpeta, salida):
    os.makedirs(salida, exist_ok=True)
    L = lambda a, o="igual": cargar(carpeta, a, o)
    camas = []

    camas.append(("00", "Probeta de tolerancias", {"F1": ("PLA del color que uses", "azul")},
                  [("Probeta", [("Probeta", L("probeta_de_tolerancias.stl"), "F1")])]))

    camas.append(("01", "Cuerpo y frente",
                  {"F1": ("PLA azul", "azul"), "F2": ("PLA gris plata", "plata"), "F3": ("PLA naranja", "naranja")},
                  [("Cuerpo Delta", [("Cuerpo Delta", L("cuerpo_delta_frontal.stl", "voltear"), "F1")]),
                   ("Aro de color", [("Aro de color", L("aro_de_color.stl"), "F3")]),
                   ("Marco de pantalla", [("Marco de pantalla", L("marco_de_pantalla.stl", "voltear"), "F2")]),
                   ("Obturador camara", [("Obturador camara", L("obturador_con_clic.stl", "plano"), "F3")])]))

    camas.append(("02", "Tapa trasera y placa del aula",
                  {"F1": ("PLA grafito", "grafito"), "F2": ("PLA blanco", "blanco")},
                  [("Tapa trasera panal", [("Tapa trasera panal", L("tapa_trasera_panal.stl"), "F1")]),
                   ("Placa del aula", [("Placa del aula", L("placa_de_aula_intercambiable.stl", "plano"), "F2")])]))

    camas.append(("03", "Base Delta", {"F1": ("PLA blanco", "blanco")},
                  [("Base Delta", [("Base Delta", L("base_delta_bayoneta.stl", "base"), "F1")])]))

    camas.append(("04", "Arbol de mascotas y soporte de pared",
                  {"F1": ("PLA gris", "gris"), "F2": ("PLA grafito", "grafito")},
                  [("Arbol de mascotas", [("Arbol de mascotas", L("arbol_de_mascotas_bayoneta.stl"), "F1")]),
                   ("Soporte de pared", [("Soporte de pared", L("soporte_de_pared_magnetico.stl"), "F2")])]))

    def llavero(nombre, archivo, fil):
        m = L(archivo)
        abajo, arriba = cortar_ojos(m, 4.02)
        return (f"Llavero {nombre}", [(f"Llavero {nombre} - cuerpo", abajo, fil), (f"Llavero {nombre} - ojos y boca", arriba, "F4")])

    camas.append(("05", "Llaveros Delta, Kuro y Nimbo",
                  {"F1": ("PLA azul", "azul"), "F2": ("PLA negro", "negro"), "F3": ("PLA naranja", "naranja"), "F4": ("PLA blanco", "blanco")},
                  [llavero("Delta", "llavero_delta.stl", "F1"), llavero("Kuro", "llavero_kuro.stl", "F2"), llavero("Nimbo", "llavero_nimbo.stl", "F3")]))

    camas.append(("06", "Llaveros Pebble, Bean y Bloom",
                  {"F1": ("PLA gris", "gris"), "F2": ("PLA verde", "verde"), "F3": ("PLA cafe", "cafe"), "F4": ("PLA blanco", "blanco")},
                  [llavero("Pebble", "llavero_pebble.stl", "F1"), llavero("Bean", "llavero_bean.stl", "F2"), llavero("Bloom", "llavero_bloom.stl", "F3")]))

    camas.append(("07", "Difusor y guia de luz", {"F1": ("PETG natural o transparente", "natural")},
                  [("Difusor", [("Difusor", L("difusor_PETG_con_costillas.stl", "voltear"), "F1")]),
                   ("Guia de luz", [("Guia de luz", L("guia_de_luz_de_estado.stl"), "F1")]),
                   ("Guia de luz repuesto", [("Guia de luz repuesto", L("guia_de_luz_de_estado.stl"), "F1")])]))

    camas.append(("08", "Bumper y Delta antiestres", {"F1": ("TPU azul", "tpu")},
                  [("Bumper TPU", [("Bumper TPU", L("bumper_TPU_lector.stl"), "F1")]),
                   ("Delta antiestres", [("Delta antiestres", L("delta_antiestres_TPU.stl"), "F1")])]))

    pequenas = [("Junta TPU", [("Junta TPU", L("junta_TPU_cuerpo_tapa.stl"), "F1")]),
                ("Protector cable USB-C", [("Protector cable USB-C", L("protector_cable_USBC_TPU.stl", "x-90"), "F1")]),
                ("Llavero Delta TPU", [("Llavero Delta TPU", L("llavero_delta_TPU_irrompible.stl"), "F1")])]
    for i, p in enumerate(separar(L("pies_TPU_base_x4.stl", "x90")), 1):
        pequenas.append((f"Pie TPU {i}", [(f"Pie TPU {i}", p, "F1")]))
    for i, p in enumerate(separar(L("almohadillas_TPU_pared_x5.stl")), 1):
        pequenas.append((f"Almohadilla TPU {i}", [(f"Almohadilla TPU {i}", p, "F1")]))
    camas.append(("09", "Junta, protector USB-C, pies y llavero TPU", {"F1": ("TPU azul", "tpu")}, pequenas))

    resumen = []
    for num, titulo, fil, objetos in camas:
        items = []
        for nombre, partes in objetos:
            lo = np.min([p[1].bounds[0] for p in partes], axis=0)
            hi = np.max([p[1].bounds[1] for p in partes], axis=0)
            items.append({"nombre": nombre, "partes": partes, "ext": hi - lo})
        if num == "03":
            it = items[0]
            it["rot"] = False
            it["pos"] = ((CAMA - it["ext"][0]) / 2, (CAMA - it["ext"][1]) / 2)
        elif not empacar(items):
            raise SystemExit(f"No entra la cama {num}")
        colocados = [(it["nombre"], ubicar(it)) for it in items]
        todas = [p[1] for _, ps in colocados for p in ps]
        lo = np.min([m.bounds[0] for m in todas], axis=0)
        hi = np.max([m.bounds[1] for m in todas], axis=0)
        huellas = [(n, unary_union([huella(p[1]) for p in ps])) for n, ps in colocados]
        choques = [(a[0], b[0]) for i, a in enumerate(huellas) for b in huellas[i + 1:] if a[1].distance(b[1]) < 2.0]
        base = f"Cama_{num}_{titulo.replace(',', '').replace(' ', '_')}"
        escribir_3mf(os.path.join(salida, base + ".3mf"), colocados, f"NAVI - {titulo}")
        dibujar(os.path.join(salida, base + ".png"), f"Cama {num} · {titulo}", colocados, fil)
        resumen.append({"cama": num, "titulo": titulo, "archivo": base + ".3mf",
                        "piezas": [n for n, _ in colocados],
                        "x": [round(lo[0], 1), round(hi[0], 1)], "y": [round(lo[1], 1), round(hi[1], 1)],
                        "alto": round(hi[2], 1), "choques": choques,
                        "volumen_cm3": round(sum(m.volume for m in todas) / 1000, 1)})
    with open(os.path.join(salida, "resumen.json"), "w") as f:
        json.dump(resumen, f, ensure_ascii=False, indent=1)
    for r in resumen:
        print(r)


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2])
