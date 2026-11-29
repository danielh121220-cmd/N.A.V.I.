import os
import sys

from PIL import Image, ImageDraw, ImageFont
from shapely import affinity
from shapely.geometry import LineString, Point, Polygon, box
from shapely.ops import unary_union

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import arte_placa as A
import baquelita_placa as P

FUENTE = P.FUENTE
FUENTE_TXT = os.environ.get("NAVI_FUENTE_TXT", os.path.join(P.AQUI, "..", "fuentes", "inter", "Inter-SemiBold.otf"))
NOMBRE = "navi_placa_baquelita_v15"
URL_REPO = "github.com/danielh121220-cmd/N.A.V.I"


def geoms(g):
    if g.is_empty:
        return []
    if hasattr(g, "geoms"):
        out = []
        for x in g.geoms:
            out += geoms(x)
        return out
    return [g] if g.geom_type == "Polygon" else []


def espejo_grupo(gs, cx):
    return [affinity.scale(g, -1, 1, origin=(cx, 0)) for g in gs]


def texto(t, alto, x, y, fuente=None):
    return affinity.translate(A.texto(t, alto, fuente or FUENTE), x, y)


def bot(nombre, cx, cy, ancho):
    g = A.bot(nombre)
    b = g.bounds
    k = ancho / (b[2] - b[0])
    g = affinity.scale(g, k, k, origin=(50, 50))
    b = g.bounds
    return affinity.translate(g, cx - (b[0] + b[2]) / 2, cy - (b[1] + b[3]) / 2)


def arte_cobre():
    gs = []
    g1 = [bot("Delta", -49.0, 29.5, 11.0), texto("N.A.V.I", 5.2, -31.0, 30.0),
          texto("Toca. Listo.", 3.0, -38.5, 20.5), texto("toca tu llavero", 1.9, -38.5, 15.6, FUENTE_TXT)]
    gs += espejo_grupo(g1, -38.5)
    orden = ["Pebble", "Delta", "Nimbo", "Kuro", "Bean", "Bloom"]
    g2 = [bot(n, -13.0 + 5.2 * i, 40.25, 4.4) for i, n in enumerate(orden)]
    gs += espejo_grupo(g2, 0.0)
    g3 = [texto("EQUIPO N.A.V.I", 2.2, 40.0, 22.2), texto("Salesiano", 1.8, 40.0, 18.9, FUENTE_TXT),
          texto("Domingo Comín", 1.8, 40.0, 16.2, FUENTE_TXT), texto("Guayaquil 2026", 1.8, 40.0, 13.5, FUENTE_TXT)]
    gs += espejo_grupo(g3, 40.0)
    g4 = [bot("Delta", 45.0, 59.5, 10.0), texto("v1.5 · 1 cara", 2.0, 45.0, 51.4, FUENTE_TXT), texto("rev 1.0", 1.8, 45.0, 48.4, FUENTE_TXT)]
    gs += espejo_grupo(g4, 45.0)
    return unary_union(gs)


def relleno_gnd(lista, rs, contorno, arte):
    zona = contorno.buffer(-1.0)
    otros = [g for n, g in P.cobre_pistas(rs) if n != "GND"] + [g for n, g, nm in P.cobre_pads(lista) if n != "GND"]
    zona = zona.difference(unary_union(otros).buffer(P.CLR_RELLENO))
    zona = zona.difference(P.ANTENA)
    for x, y in P.AGUJEROS:
        zona = zona.difference(Point(x, y).buffer(P.DIAM_AGUJERO / 2 + 1.0))
    zona = zona.difference(arte.buffer(0.7))
    pads_gnd = [(g, pd) for pz in lista for pd in pz["pads"] if pd["net"] == "GND" for g in [P.forma_pad(pd)]]
    zona = zona.difference(unary_union([g for g, _ in pads_gnd]).buffer(0.6))
    zona = zona.buffer(-0.3, join_style=2).buffer(0.3, join_style=2)
    radios = []
    for g, pd in pads_gnd:
        for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            radios.append(LineString([(pd["x"], pd["y"]), (pd["x"] + dx * 2.8, pd["y"] + dy * 2.8)]).buffer(0.45, cap_style=2))
    radios = unary_union(radios).intersection(contorno.buffer(-1.0)).difference(unary_union(otros).buffer(P.CLR_RELLENO))
    zona = unary_union([zona, radios])
    gnd = unary_union([g for n, g in P.cobre_pistas(rs) if n == "GND"] + [g for g, _ in pads_gnd])
    total = unary_union([zona, gnd])
    piezas = [p for p in geoms(total) if p.area > 3.0 or p.intersects(gnd)]
    return unary_union(piezas)


def todo_cobre(lista, rs, contorno):
    arte = arte_cobre()
    rel = relleno_gnd(lista, rs, contorno, arte)
    resto = unary_union([g for n, g in P.cobre_pistas(rs) if n != "GND"] + [g for n, g, nm in P.cobre_pads(lista) if n != "GND"])
    return unary_union([rel, resto, arte]), rel, arte


def taladros(lista):
    t = [(pd["x"], pd["y"], pd["taladro"]) for pz in lista for pd in pz["pads"]]
    t += [(x, y, P.DIAM_AGUJERO) for x, y in P.AGUJEROS]
    return t


def revisar_gnd(lista, rel):
    partes = geoms(rel)
    grupos = []
    for p in partes:
        ns = [pz["ref"] + "." + pd["nombre"] for pz in lista for pd in pz["pads"] if pd["net"] == "GND" and P.forma_pad(pd).intersects(p)]
        if ns:
            grupos.append(ns)
    return grupos


class Lienzo:
    def __init__(self, contorno, dpi, margen=4.0, espejo=False):
        b = contorno.bounds
        self.x0, self.y0, self.x1, self.y1 = b[0] - margen, b[1] - margen, b[2] + margen, b[3] + margen
        self.k = dpi / 25.4
        self.espejo = espejo
        self.w = int(round((self.x1 - self.x0) * self.k))
        self.h = int(round((self.y1 - self.y0) * self.k))

    def px(self, x, y):
        if self.espejo:
            x = self.x0 + self.x1 - x
        return ((x - self.x0) * self.k, (self.y1 - y) * self.k)

    def poly(self, d, g, color, hueco):
        for p in sorted(geoms(g), key=lambda q: -q.area):
            d.polygon([self.px(*c) for c in p.exterior.coords], fill=color)
            for h in p.interiors:
                d.polygon([self.px(*c) for c in h.coords], fill=hueco)

    def circulo(self, d, x, y, r, color):
        cx, cy = self.px(x, y)
        rr = r * self.k
        d.ellipse([cx - rr, cy - rr, cx + rr, cy + rr], fill=color)

    def linea(self, d, coords, ancho, color):
        d.line([self.px(*c) for c in coords], fill=color, width=max(1, int(round(ancho * self.k))))


def laser(cobre, contorno, lista, ruta, dpi=1200, espejo=True, negativo=True, guia_taladro=0.7):
    L = Lienzo(contorno, dpi, espejo=espejo)
    quemar, dejar = (0, 255) if negativo else (255, 0)
    img = Image.new("L", (L.w, L.h), dejar if negativo else 255)
    d = ImageDraw.Draw(img)
    if negativo:
        L.poly(d, contorno, quemar, dejar)
        L.poly(d, cobre, dejar, quemar)
    else:
        L.poly(d, cobre, 0, 255)
    for x, y, t in taladros(lista):
        L.circulo(d, x, y, guia_taladro / 2 if t < 2 else t / 2, quemar if negativo else 255)
    L.linea(d, list(contorno.exterior.coords), 0.25, 0)
    marca(d, L, contorno)
    img.save(ruta, dpi=(dpi, dpi))
    return img


def marca(d, L, contorno):
    b = contorno.bounds
    for (x, y) in ((b[0] - 2.5, b[1] - 2.5), (b[2] + 2.5, b[1] - 2.5), (b[0] - 2.5, b[3] + 2.5), (b[2] + 2.5, b[3] + 2.5)):
        L.linea(d, [(x - 1.5, y), (x + 1.5, y)], 0.2, 0)
        L.linea(d, [(x, y - 1.5), (x, y + 1.5)], 0.2, 0)


MARGEN = 4.0


def marco(contorno):
    b = contorno.bounds
    return box(b[0] - MARGEN, b[1] - MARGEN, b[2] + MARGEN, b[3] + MARGEN)


def anillo_linea(coords, ancho):
    return LineString(coords).buffer(ancho / 2, cap_style=2, join_style=2)


def serigrafia_geom(lista, contorno):
    lineas, polys, txt = serigrafia(lista, contorno)
    gs = [anillo_linea(list(contorno.exterior.coords), 0.25)]
    gs += [anillo_linea(l, 0.25) for l in lineas]
    gs += polys
    for t, x, y, alto, giro in txt:
        g = A.texto(t, alto, FUENTE_TXT)
        if giro:
            g = affinity.rotate(g, giro, origin=(0, 0))
        gs.append(affinity.translate(g, x, y))
    for x, y, t in taladros(lista):
        r = t / 2 + 0.55
        gs.append(Point(x, y).buffer(r, quad_segs=16).exterior.buffer(0.1))
    return unary_union(gs)


def svg_capa(negro, contorno, ruta, espejo, rojo=None):
    f = marco(contorno)
    x0, y0, x1, y1 = f.bounds
    W, H = x1 - x0, y1 - y0

    def X(x):
        return (x1 - x) if espejo else (x - x0)

    def Y(y):
        return y1 - y

    def camino(g):
        s = []
        for p in geoms(g):
            for anillo in [p.exterior] + list(p.interiors):
                c = list(anillo.coords)
                s.append("M" + " L".join(f"{X(a):.3f} {Y(bb):.3f}" for a, bb in c) + " Z")
        return " ".join(s)

    out = [f'<svg xmlns="http://www.w3.org/2000/svg" width="{W:.3f}mm" height="{H:.3f}mm" viewBox="0 0 {W:.3f} {H:.3f}">',
           f'<rect x="0.05" y="0.05" width="{W - 0.1:.3f}" height="{H - 0.1:.3f}" fill="none" stroke="#0000ff" stroke-width="0.1"/>',
           f'<path d="{camino(negro)}" fill="#000000" fill-rule="evenodd" stroke="none"/>']
    if rojo is not None:
        out.append(f'<path d="{camino(rojo)}" fill="none" stroke="#ff0000" stroke-width="0.1"/>')
    out.append('</svg>')
    open(ruta, "w", encoding="utf-8").write("\n".join(out))


def quemar_cobre(cobre, contorno, lista):
    q = contorno.difference(cobre)
    for x, y, t in taladros(lista):
        q = q.union(Point(x, y).buffer(0.35 if t < 2 else t / 2, quad_segs=12))
    return q


def svg_laser(cobre, contorno, lista, ruta, espejo=True):
    svg_capa(quemar_cobre(cobre, contorno, lista), contorno, ruta, espejo, Polygon(contorno.exterior))


def serigrafia(lista, contorno):
    lineas = []
    polys = []
    txt = []
    bx = box(-26.7, 40 - 15.6, 26.7, 40 + 15.6)
    lineas.append(list(bx.exterior.coords))
    lineas.append([(19.6, 24.4), (19.6, 55.6)])
    txt.append(("ANTENA", 23.0, 40.0, 1.6, 90))
    txt.append(("ESP32 DevKit 30 pines", 0.0, 42.4, 2.0, 0))
    txt.append(("USB-C", -23.5, 40.0, 1.5, 90))
    for pz in lista:
        for pd in pz["pads"]:
            if pz["ref"] == "U1" and pd["net"]:
                y = pd["y"] - 2.95 if pd["y"] > 40 else pd["y"] + 2.95
                txt.append((pd["nombre"], pd["x"], y, 0.95, 90))
        if pz["tipo"] == "tira":
            xs = [p["x"] for p in pz["pads"]]; ys = [p["y"] for p in pz["pads"]]
            hor = pz["paso"][1] == 0
            r = box(min(xs) - 1.6, min(ys) - 1.9, max(xs) + 1.6, max(ys) + 1.9) if hor else box(min(xs) - 1.9, min(ys) - 1.6, max(xs) + 1.9, max(ys) + 1.6)
            lineas.append(list(r.exterior.coords))
            p1 = pz["pads"][0]
            lineas.append([(p1["x"] - 1.6, p1["y"] - 1.9), (p1["x"] - 1.6, p1["y"] + 1.9)] if hor else [(p1["x"] - 1.9, p1["y"] + 1.6), (p1["x"] + 1.9, p1["y"] + 1.6)])
            for p in pz["pads"]:
                if hor:
                    abajo = pz["ref"] != "J2"
                    txt.append((p["nombre"], p["x"], p["y"] - 3.9 if abajo else p["y"] + 3.9, 0.95, 90))
                else:
                    txt.append((p["nombre"], p["x"] + 4.0, p["y"], 0.95, 0))
            cx, cy = (min(xs) + max(xs)) / 2, (min(ys) + max(ys)) / 2
            if not hor:
                if pz["ref"] == "J4":
                    txt.append((pz["etiqueta"], cx, max(ys) + 3.0, 1.3, 0))
                else:
                    txt.append((pz["etiqueta"], cx + 7.0, cy, 1.3, 90))
        if pz["tipo"] == "res":
            a, b = pz["pads"]
            lineas.append(list(box(a["x"] + 2.2, a["y"] - 1.1, b["x"] - 2.2, a["y"] + 1.1).exterior.coords))
            lineas.append([(a["x"] + 1.6, a["y"]), (a["x"] + 2.2, a["y"])])
            lineas.append([(b["x"] - 2.2, a["y"]), (b["x"] - 1.6, a["y"])])
            txt.append((f'{pz["ref"]} 220Ω', (a["x"] + b["x"]) / 2, a["y"] + 0.05, 0.8, 0))
    txt += [("PANTALLA TFT", 1.27, 67.0, 1.3, 0), ("5V", -36.19, 67.0, 1.3, 0), ("CAM", -27.46, 67.0, 1.3, 0),
            ("NFC PN532", 31.0, 13.5, 1.3, 0)]
    for hx, hy in P.AGUJEROS:
        lineas.append(list(Point(hx, hy).buffer(2.6, quad_segs=16).exterior.coords))
    polys.append(texto("N.A.V.I", 4.6, -38.5, 31.0))
    orden = ["Pebble", "Delta", "Nimbo", "Kuro", "Bean", "Bloom"]
    for i, n in enumerate(orden):
        polys.append(bot(n, -51.0 + 4.6 * i, 20.6, 3.8))
    polys.append(texto("Near · Action · Vital · Interface", 1.35, -38.5, 16.2, FUENTE_TXT))
    polys.append(texto("Toca. Listo.", 2.0, -38.5, 13.0))
    txt += [("Placa del lector v1.5", 44.0, 63.0, 1.6, 0), ("baquelita 1 cara", 44.0, 60.6, 1.3, 0),
            ("Equipo N.A.V.I · 2026", 44.0, 58.2, 1.1, 0)]
    return lineas, polys, txt


def dibujar_texto(img, L, s, x, y, alto, giro, color, fuente_path=None):
    f = ImageFont.truetype(fuente_path or FUENTE_TXT, max(6, int(alto * L.k * 1.38)))
    bb = f.getbbox(s)
    tw, th = bb[2] - bb[0], bb[3] - bb[1]
    capa = Image.new("L", (tw + 8, th + 8), 0)
    ImageDraw.Draw(capa).text((4 - bb[0], 4 - bb[1]), s, font=f, fill=255)
    if giro:
        capa = capa.rotate(giro, expand=True)
    cx, cy = L.px(x, y)
    img.paste(Image.new(img.mode, capa.size, color), (int(cx - capa.width / 2), int(cy - capa.height / 2)), capa)


def imagen_serigrafia(lista, contorno, ruta, dpi=1200):
    L = Lienzo(contorno, dpi)
    img = Image.new("L", (L.w, L.h), 255)
    d = ImageDraw.Draw(img)
    lineas, polys, txt = serigrafia(lista, contorno)
    L.linea(d, list(contorno.exterior.coords), 0.3, 0)
    for l in lineas:
        L.linea(d, l, 0.25, 0)
    for g in polys:
        L.poly(d, g, 0, 255)
    for s, x, y, alto, giro in txt:
        dibujar_texto(img, L, s, x, y, alto, giro, 0)
    for x, y, t in taladros(lista):
        L.circulo(d, x, y, t / 2, 0)
    marca(d, L, contorno)
    img.save(ruta, dpi=(dpi, dpi))
    return img


def vista(cobre, contorno, lista, ruta, dpi=300):
    fenol = (196, 150, 92)
    fenol_osc = (168, 120, 66)
    cu = (214, 132, 72)
    L1 = Lienzo(contorno, dpi, margen=6)
    L2 = Lienzo(contorno, dpi, margen=6, espejo=True)
    sep = int(10 * L1.k)
    tit = int(14 * L1.k)
    img = Image.new("RGB", (L1.w * 2 + sep * 3, L1.h + tit + sep), (15, 23, 34))
    a = Image.new("RGB", (L1.w, L1.h), (15, 23, 34))
    d = ImageDraw.Draw(a)
    L1.poly(d, contorno, fenol, (15, 23, 34))
    lineas, polys, txt = serigrafia(lista, contorno)
    for l in lineas:
        L1.linea(d, l, 0.25, (70, 42, 20))
    for g in polys:
        L1.poly(d, g, (70, 42, 20), fenol)
    for s, x, y, alto, giro in txt:
        dibujar_texto(a, L1, s, x, y, alto, giro, (70, 42, 20))
    for x, y, t in taladros(lista):
        L1.circulo(d, x, y, t / 2 + 0.25, (120, 80, 40))
        L1.circulo(d, x, y, t / 2, (15, 23, 34))
    b = Image.new("RGB", (L2.w, L2.h), (15, 23, 34))
    d2 = ImageDraw.Draw(b)
    L2.poly(d2, contorno, fenol_osc, (15, 23, 34))
    L2.poly(d2, cobre, cu, fenol_osc)
    for x, y, t in taladros(lista):
        L2.circulo(d2, x, y, t / 2, (15, 23, 34))
    img.paste(a, (sep, tit))
    img.paste(b, (sep * 2 + L1.w, tit))
    di = ImageDraw.Draw(img)
    f = ImageFont.truetype(FUENTE, int(5 * L1.k))
    di.text((sep + L1.w / 2, tit / 2), "Lado de componentes", font=f, fill=(230, 235, 245), anchor="mm")
    di.text((sep * 2 + L1.w * 1.5, tit / 2), "Lado del cobre (visto desde abajo)", font=f, fill=(230, 235, 245), anchor="mm")
    img.save(ruta)
    return img

