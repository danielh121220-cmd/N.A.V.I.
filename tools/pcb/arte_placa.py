import math, os, re
from shapely.geometry import Polygon, Point, LineString, box
from shapely.ops import unary_union
from shapely import affinity
from matplotlib.textpath import TextPath
from matplotlib.font_manager import FontProperties

BOTS = {
    "Pebble": {"cuerpo": ("path", "M50 14C68 14 84 46 84 68C84 84 70 94 50 94C30 94 16 84 16 68C16 46 32 14 50 14Z"), "ojos": [(40.5, 57), (57.5, 57)], "w": 9, "h": 22, "giro": 0, "pivote": (49, 57)},
    "Delta": {"cuerpo": ("path", "M50 16C54 16 58 20 62 26L86 70C90 77 85 86 77 86L23 86C15 86 10 77 14 70L38 26C42 20 46 16 50 16Z"), "ojos": [(45, 64), (57, 64)], "w": 8, "h": 20, "giro": 0, "pivote": (51, 64)},
    "Nimbo": {"cuerpo": ("path", "M36 30C42 22 56 22 62 28C70 24 80 30 82 40C90 46 90 62 82 70C78 78 66 82 58 78C50 84 38 82 32 76C24 72 22 60 26 50C22 40 28 32 36 30Z"), "ojos": [(43.5, 47), (55.5, 47)], "w": 7, "h": 18, "giro": -20, "pivote": (48, 50)},
    "Kuro": {"cuerpo": ("circulo", (50, 50, 42)), "ojos": [(38.5, 43), (50.5, 43)], "w": 7, "h": 18, "giro": -28, "pivote": (42, 44)},
    "Bean": {"cuerpo": ("rect", [(12, 24, 76, 52, 26, 0)]), "ojos": [(43, 50), (57, 50)], "w": 8, "h": 20, "giro": 0, "pivote": (50, 50)},
    "Bloom": {"cuerpo": ("rect", [(18, 28, 64, 44, 22, 25), (18, 28, 64, 44, 22, -65)]), "ojos": [(43.5, 47), (55.5, 47)], "w": 7, "h": 18, "giro": -25, "pivote": (48, 48)},
}

def bezier(p0, p1, p2, p3, n=16):
    return [((1 - t) ** 3 * p0[0] + 3 * (1 - t) ** 2 * t * p1[0] + 3 * (1 - t) * t * t * p2[0] + t ** 3 * p3[0],
             (1 - t) ** 3 * p0[1] + 3 * (1 - t) ** 2 * t * p1[1] + 3 * (1 - t) * t * t * p2[1] + t ** 3 * p3[1]) for t in [k / n for k in range(1, n + 1)]]

def ruta(d):
    tok = re.findall(r"[MCLZ]|-?\d+\.?\d*", d)
    pts = []; i = 0; cmd = None
    while i < len(tok):
        if tok[i] in "MCLZ":
            cmd = tok[i]; i += 1
            if cmd == "Z": continue
        if cmd == "M":
            pts.append((float(tok[i]), float(tok[i + 1]))); i += 2
        elif cmd == "L":
            pts.append((float(tok[i]), float(tok[i + 1]))); i += 2
        elif cmd == "C":
            c = [float(v) for v in tok[i:i + 6]]; i += 6
            pts += bezier(pts[-1], (c[0], c[1]), (c[2], c[3]), (c[4], c[5]))
    return Polygon(pts)

def rect_redondo(x, y, w, h, r, giro):
    p = box(x + r, y + r, x + w - r, y + h - r).buffer(r, 24)
    return affinity.rotate(p, giro, origin=(50, 50))

def pastilla(cx, cy, w, h):
    r = w / 2
    return LineString([(cx, cy - (h / 2 - r)), (cx, cy + (h / 2 - r))]).buffer(r, 16)

def sonrisa(mx, my, ancho=1.6):
    pts = [((1 - t) ** 2 * (mx - 5) + 2 * (1 - t) * t * mx + t * t * (mx + 5), (1 - t) ** 2 * my + 2 * (1 - t) * t * (my + 4.5) + t * t * my) for t in [k / 20 for k in range(21)]]
    return LineString(pts).buffer(ancho / 2, 12)

def bot(nombre):
    b = BOTS[nombre]
    t, v = b["cuerpo"]
    if t == "path":
        cuerpo = ruta(v)
    elif t == "circulo":
        cuerpo = Point(v[0], v[1]).buffer(v[2], 64)
    else:
        cuerpo = unary_union([rect_redondo(*r) for r in v])
    (lx, ly), (rx, ry) = b["ojos"]
    cara = [pastilla(lx, ly, b["w"], b["h"]), pastilla(rx, ry, b["w"], b["h"])]
    my = max(ly, ry) + b["h"] / 2 + 4.5
    cara.append(sonrisa((lx + rx) / 2, my))
    cara = affinity.rotate(unary_union(cara), b["giro"], origin=b["pivote"])
    g = cuerpo.difference(cara.buffer(0.4))
    return affinity.scale(g, 1, -1, origin=(50, 50))

def texto(t, alto, fuente):
    tp = TextPath((0, 0), t, size=10, prop=FontProperties(fname=fuente))
    polys = sorted([Polygon(p) for p in tp.to_polygons() if len(p) > 2], key=lambda p: -p.area)
    g = Polygon()
    for p in polys:
        g = g.difference(p) if g.contains(p) else g.union(p)
    b = g.bounds; k = alto / (b[3] - b[1])
    g = affinity.scale(g, k, k, origin=(b[0], b[1])); b = g.bounds
    return affinity.translate(g, -(b[0] + b[2]) / 2, -(b[1] + b[3]) / 2)

def composicion(cx, cy, fuente):
    orden = ["Pebble", "Delta", "Nimbo", "Kuro", "Bean", "Bloom"]
    pos = [(-14.5, 9.0), (0, 10.5), (14.5, 9.0), (-14.5, -5.5), (0, -4.0), (14.5, -5.5)]
    piezas = []
    for n, (dx, dy) in zip(orden, pos):
        g = bot(n)
        k = 12.6 / 84.0
        g = affinity.scale(g, k, k, origin=(50, 50))
        g = affinity.translate(g, cx + dx - 50, cy + dy - 50)
        piezas.append(g)
    t = affinity.translate(texto("N.A.V.I", 6.2, fuente), cx, cy - 19.0)
    return piezas + [t]

def anillos(g):
    geoms = list(g.geoms) if g.geom_type in ("MultiPolygon", "GeometryCollection") else [g]
    salida = []
    for p in geoms:
        if p.is_empty or p.geom_type != "Polygon" or p.area < 0.01:
            continue
        ext = list(p.exterior.coords)[:-1]
        if Polygon(ext).exterior.is_ccw is False:
            ext = ext[::-1]
        for h in p.interiors:
            hc = list(h.coords)[:-1]
            if Polygon(hc).exterior.is_ccw:
                hc = hc[::-1]
            i, j = min(((a, b) for a in range(len(ext)) for b in range(len(hc))), key=lambda ab: (ext[ab[0]][0] - hc[ab[1]][0]) ** 2 + (ext[ab[0]][1] - hc[ab[1]][1]) ** 2)
            hc = hc[j:] + hc[:j]
            ext = ext[:i + 1] + hc + [hc[0], ext[i]] + ext[i + 1:]
        salida.append(ext)
    return salida

def piezas_simples(g, ancho=0.0):
    from shapely.ops import split
    pend = list(g.geoms) if g.geom_type in ("MultiPolygon", "GeometryCollection") else [g]
    salida = []
    while pend:
        p = pend.pop()
        if p.is_empty or p.geom_type != "Polygon" or p.area < 0.005:
            continue
        if not p.interiors:
            ext = list(p.exterior.coords)[:-1]
            if not Polygon(ext).exterior.is_ccw:
                ext = ext[::-1]
            salida.append(ext)
            continue
        x = Polygon(p.interiors[0]).representative_point().x
        b = p.bounds
        partes = split(p, LineString([(x, b[1] - 1), (x, b[3] + 1)]))
        pend += [q for q in partes.geoms if q.geom_type == "Polygon"]
    return salida

def espejar(g):
    b = g.bounds
    return affinity.scale(g, -1, 1, origin=((b[0] + b[2]) / 2, (b[1] + b[3]) / 2))

def delta_grande(cx, cy, ancho):
    g = bot("Delta")
    k = ancho / 76.0
    g = affinity.scale(g, k, k, origin=(50, 50))
    b = g.bounds
    return affinity.translate(g, cx - (b[0] + b[2]) / 2, cy - (b[1] + b[3]) / 2)

def anillo(cx, cy, r, ancho):
    return Point(cx, cy).buffer(r + ancho / 2, 96).difference(Point(cx, cy).buffer(r - ancho / 2, 96))

def qr_filas(url, cx, cy, modulo, borde=2, espejo=True):
    import segno
    q = segno.make(url, error="m")
    m = [list(f) for f in q.matrix]
    n = len(m) + 2 * borde
    claro = [[True] * n for _ in range(n)]
    for i, fila in enumerate(m):
        for j, v in enumerate(fila):
            claro[i + borde][j + borde] = not bool(v)
    lado = n * modulo
    x0, y0 = cx - lado / 2, cy + lado / 2
    rects = []
    for i in range(n):
        fila = claro[i][::-1] if espejo else claro[i]
        j = 0
        while j < n:
            if fila[j]:
                k = j
                while k < n and fila[k]:
                    k += 1
                xa, xb = x0 + j * modulo, x0 + k * modulo
                ya, yb = y0 - (i + 1) * modulo - 0.01, y0 - i * modulo + 0.01
                rects.append([(xa, ya), (xb, ya), (xb, yb), (xa, yb)])
                j = k
            else:
                j += 1
    return rects, lado

def reverso(fuente, url):
    geoms = []
    geoms.append(espejar(delta_grande(0.0, 86.0, 19.0)))
    geoms.append(anillo(0.0, 86.0, 13.2, 0.5))
    for a in list(range(15, 360, 30)) + [0, 90, 180, 270]:
        r1, r2 = (14.3, 15.2) if a % 90 else (14.3, 16.2)
        t = math.radians(a)
        geoms.append(LineString([(r1 * math.cos(t), 86 + r1 * math.sin(t)), (r2 * math.cos(t), 86 + r2 * math.sin(t))]).buffer(0.2, cap_style=1))
    geoms.append(espejar(affinity.translate(texto("N.A.V.I", 5.0, fuente), 0.0, 66.2)))
    geoms.append(espejar(affinity.translate(texto("Near · Action · Vital · Interface", 1.4, fuente), 0.0, 61.4)))
    geoms.append(espejar(affinity.translate(texto("Toca. Listo.", 1.6, fuente), -13.0, 45.6)))
    polys = []
    for g in geoms:
        polys += piezas_simples(g)
    rects, lado = qr_filas(url, 14.5, 49.4, 0.45)
    polys += rects
    return polys, lado
