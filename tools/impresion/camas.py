import json
import math
import os
import sys
import zipfile

import numpy as np
import trimesh
from shapely import affinity
from shapely.geometry import MultiPoint, Polygon, box
from shapely.ops import unary_union

SRC = sys.argv[1]
OUT = sys.argv[2]
BED = 256.0
MARGEN = 6.0
SEP = 5.0

COL = {
    "azul": ("PLA azul", "#1A58D6"), "naranja": ("PLA naranja", "#FA6A28"), "blanco": ("PLA blanco", "#F2F2F2"),
    "plata": ("PLA plata", "#C8CCD2"), "negro": ("PLA negro", "#202226"), "gris": ("PLA gris", "#7A7E86"),
    "tpu": ("TPU azul", "#2B6BE0"), "cafe": ("PLA café", "#784E34"), "verde": ("PLA verde", "#8CC48C"),
}


def rx(a):
    return trimesh.transformations.rotation_matrix(math.radians(a), [1, 0, 0])


def ry(a):
    return trimesh.transformations.rotation_matrix(math.radians(a), [0, 1, 0])


def alinea(v):
    return trimesh.geometry.align_vectors(np.array(v, float), np.array([0, 0, -1.0]))


I = np.eye(4)
ORIENT = {
    "cuerpo_delta_frontal": I, "linea_naranja": I, "aro_de_color": I, "marco_tft": rx(180), "obturador_camara": rx(180),
    "difusor_bayoneta": I, "guia_luz_roja": I, "guia_luz_amarilla": I, "guia_luz_verde": I,
    "tapa_trasera_bisagra_panal": rx(180), "base_horquilla": rx(90), "base_cuna_encajable": I,
    "perilla_izquierda": ry(90), "perilla_derecha": ry(-90), "placa_de_aula": alinea([0, 0.31, -0.95]),
    "banda_tpu": I, "arbol_de_mascotas_bayoneta": I,
    "llavero_delta": I, "llavero_bloom": I, "llavero_kuro": I, "llavero_bean": I, "llavero_nimbo": I, "llavero_pebble": I,
}

CAMAS = [
    ("01_frente_4_colores", "Frente del lector", [
        ("frente_multicolor", [("cuerpo_delta_frontal", "azul"), ("linea_naranja", "naranja")]),
        ("aro_de_color", "naranja"), ("obturador_camara", "naranja"), ("perilla_izquierda", "naranja"), ("perilla_derecha", "naranja"),
        ("difusor_bayoneta", "blanco"), ("guia_luz_roja", "blanco"), ("guia_luz_amarilla", "blanco"), ("guia_luz_verde", "blanco"),
        ("marco_tft", "plata")]),
    ("02_tapa_trasera_negro", "Tapa trasera, placa del aula y Kuro", [
        ("tapa_trasera_bisagra_panal", "negro"), ("placa_de_aula", "negro"), ("llavero_kuro", "negro")]),
    ("03_base_horquilla_blanco", "Base horquilla", [("base_horquilla", "blanco")]),
    ("04_cuna_blanco", "Cuna encajable, Nimbo y Pebble", [
        ("base_cuna_encajable", "blanco"), ("llavero_nimbo", "blanco"), ("llavero_pebble", "verde")]),
    ("05_banda_tpu", "Banda de TPU", [("banda_tpu", "tpu")]),
    ("06_arbol_y_llaveros", "Árbol de mascotas y llaveros", [
        ("arbol_de_mascotas_bayoneta", "gris"), ("llavero_delta", "azul"), ("llavero_bloom", "naranja"), ("llavero_bean", "cafe")]),
]


def cargar(n):
    m = trimesh.load(os.path.join(SRC, n + ".stl"), process=True)
    m.apply_transform(ORIENT[n])
    return m


def huella(meshes):
    pts = np.vstack([m.vertices[:, :2] for m in meshes])
    return MultiPoint(pts).convex_hull


def colocar(items):
    cama = box(MARGEN, MARGEN, BED - MARGEN, BED - MARGEN)
    if any(huella(ms).bounds[2] - huella(ms).bounds[0] > BED - 2 * MARGEN for _, ms, _ in items):
        cama = box(0.8, 0.8, BED - 0.8, BED - 0.8)
    puestos = []
    ocupado = None
    orden = sorted(items, key=lambda it: -huella(it[1]).area)
    res = []
    for k, (nombre, ms, cols) in enumerate(orden):
        h0 = huella(ms)
        mejor = None
        angs = [0, 90, 180, 270] + [a for a in range(15, 360, 15) if a % 90]
        for a in angs:
            h = affinity.rotate(h0, a, origin=(0, 0))
            bx = h.bounds
            w, d = bx[2] - bx[0], bx[3] - bx[1]
            if w > cama.bounds[2] - cama.bounds[0] + 1e-6 or d > cama.bounds[3] - cama.bounds[1] + 1e-6:
                continue
            if k == 0:
                cx = (cama.bounds[0] + cama.bounds[2]) / 2 - (bx[0] + bx[2]) / 2
                cy = (cama.bounds[1] + cama.bounds[3]) / 2 - (bx[1] + bx[3]) / 2
                cand = [(0.0, cx, cy)]
            else:
                cand = []
                for y in np.arange(cama.bounds[1] - bx[1], cama.bounds[3] - bx[3] + 1e-6, 2.0):
                    for x in np.arange(cama.bounds[0] - bx[0], cama.bounds[2] - bx[2] + 1e-6, 2.0):
                        cx0, cy0 = BED / 2, BED / 2
                        cand.append((math.hypot(x + (bx[0] + bx[2]) / 2 - cx0, y + (bx[1] + bx[3]) / 2 - cy0), x, y))
                cand.sort()
            for score, x, y in cand:
                hp = affinity.translate(h, x, y)
                if not cama.buffer(1e-6).contains(hp):
                    continue
                if ocupado is not None and hp.distance(ocupado) < SEP:
                    continue
                if mejor is None or score < mejor[0]:
                    mejor = (score, a, x, y, hp)
                break
            if k == 0 and mejor:
                break
        if mejor is None:
            raise SystemExit(f"no cabe {nombre}")
        _, a, x, y, hp = mejor
        ocupado = hp if ocupado is None else unary_union([ocupado, hp])
        T = trimesh.transformations.translation_matrix([x, y, 0]) @ trimesh.transformations.rotation_matrix(math.radians(a), [0, 0, 1])
        res.append((nombre, ms, cols, T, hp))
    return res


def malla_xml(m):
    v = "".join(f'<vertex x="{a:.4f}" y="{b:.4f}" z="{c:.4f}"/>' for a, b, c in m.vertices)
    t = "".join(f'<triangle v1="{a}" v2="{b}" v3="{c}"/>' for a, b, c in m.faces)
    return f"<mesh><vertices>{v}</vertices><triangles>{t}</triangles></mesh>"


def tr(T):
    M = T[:3, :3].T.ravel().tolist() + T[:3, 3].tolist()
    return " ".join(f"{x:.6f}" for x in M)


def tres_mf(ruta, nombre_cama, colocadas, filamentos):
    objs, build, cfg = [], [], []
    oid = 1
    for nombre, ms, cols, T, hp in colocadas:
        partes = []
        for m, (pn, c) in zip(ms, cols):
            objs.append(f'<object id="{oid}" name="{pn}" type="model">{malla_xml(m)}</object>')
            partes.append((oid, pn, c))
            oid += 1
        zmin = min(m.bounds[0][2] for m in ms)
        Tz = trimesh.transformations.translation_matrix([0, 0, -zmin]) @ np.eye(4)
        comp = "".join(f'<component objectid="{p[0]}" transform="{tr(Tz)}"/>' for p in partes)
        objs.append(f'<object id="{oid}" name="{nombre}" type="model"><components>{comp}</components></object>')
        build.append(f'<item objectid="{oid}" transform="{tr(T)}" printable="1"/>')
        pxml = "".join(f'<part id="{p[0]}" subtype="normal_part"><metadata key="name" value="{p[1]}"/><metadata key="extruder" value="{filamentos.index(p[2]) + 1}"/></part>' for p in partes)
        cfg.append(f'<object id="{oid}"><metadata key="name" value="{nombre}"/><metadata key="extruder" value="{filamentos.index(partes[0][2]) + 1}"/>{pxml}</object>')
        oid += 1
    model = ('<?xml version="1.0" encoding="UTF-8"?>\n<model unit="millimeter" xml:lang="en-US" xmlns="http://schemas.microsoft.com/3dmanufacturing/core/2015/02">'
             f'<metadata name="Title">N.A.V.I v1.5 - {nombre_cama}</metadata><metadata name="Designer">Equipo N.A.V.I</metadata>'
             f'<resources>{"".join(objs)}</resources><build>{"".join(build)}</build></model>')
    ct = ('<?xml version="1.0" encoding="UTF-8"?>\n<Types xmlns="http://schemas.openxmlformats.org/package/2006/content-types">'
          '<Default Extension="rels" ContentType="application/vnd.openxmlformats-package.relationships+xml"/>'
          '<Default Extension="model" ContentType="application/vnd.ms-package.3dmanufacturing-3dmodel+xml"/>'
          '<Default Extension="config" ContentType="text/xml"/></Types>')
    rels = ('<?xml version="1.0" encoding="UTF-8"?>\n<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships">'
            '<Relationship Target="/3D/3dmodel.model" Id="rel0" Type="http://schemas.microsoft.com/3dmanufacturing/2013/01/3dmodel"/></Relationships>')
    conf = '<?xml version="1.0" encoding="UTF-8"?>\n<config>' + "".join(cfg) + '</config>'
    with zipfile.ZipFile(ruta, "w", zipfile.ZIP_DEFLATED) as z:
        z.writestr("[Content_Types].xml", ct)
        z.writestr("_rels/.rels", rels)
        z.writestr("3D/3dmodel.model", model)
        z.writestr("Metadata/model_settings.config", conf)


def main():
    os.makedirs(OUT, exist_ok=True)
    resumen = []
    for carpeta, titulo, lista in CAMAS:
        items = []
        for e in lista:
            if isinstance(e[1], list):
                ms = [cargar(n) for n, _ in e[1]]
                items.append((e[0], ms, [(n, c) for n, c in e[1]]))
            else:
                items.append((e[0], [cargar(e[0])], [(e[0], e[1])]))
        filamentos = []
        for _, _, cols in items:
            for _, c in cols:
                if c not in filamentos:
                    filamentos.append(c)
        col = colocar(items)
        d = os.path.join(OUT, carpeta)
        os.makedirs(d, exist_ok=True)
        tres_mf(os.path.join(d, f"NAVI_v15_cama_{carpeta}.3mf"), titulo, col, filamentos)
        piezas = []
        for nombre, ms, cols, T, hp in col:
            zmin = min(m.bounds[0][2] for m in ms)
            for m, (pn, c) in zip(ms, cols):
                mm = m.copy()
                mm.apply_translation([0, 0, -zmin])
                mm.apply_transform(T)
                mm.export(os.path.join(d, f"{pn}__{c}.stl"))
                piezas.append({"pieza": pn, "filamento": COL[c][0], "extrusor": filamentos.index(c) + 1,
                               "alto_mm": round(float(m.bounds[1][2] - zmin), 1), "volumen_cm3": round(float(m.volume) / 1000, 1)})
        resumen.append({"cama": carpeta, "titulo": titulo, "filamentos": [COL[c][0] for c in filamentos], "piezas": piezas,
                        "huellas": [list(hp.exterior.coords) for *_, hp in col]})
        print(carpeta, [COL[c][0] for c in filamentos], [p["pieza"] for p in piezas])
    json.dump(resumen, open(os.path.join(OUT, "camas.json"), "w"), ensure_ascii=False, indent=1)


main()
