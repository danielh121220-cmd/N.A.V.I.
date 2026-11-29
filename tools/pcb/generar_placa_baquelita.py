import csv
import os
import sys

from PIL import Image, ImageDraw
from reportlab.lib.units import mm
from reportlab.pdfgen import canvas

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import baquelita_kicad as EK
import baquelita_placa as P
import baquelita_salidas as S
from shapely.geometry import Point, Polygon
from shapely.ops import unary_union


def pdf_capa(negro, contorno, ruta, espejo, titulo, rojo=True):
    f = S.marco(contorno)
    fx0, fy0, fx1, fy1 = f.bounds
    W, H = (fx1 - fx0) * mm, (fy1 - fy0) * mm
    c = canvas.Canvas(ruta, pagesize=(W, H))
    c.setTitle(titulo)

    def X(x):
        return (fx1 - x if espejo else x - fx0) * mm

    def Y(y):
        return (y - fy0) * mm

    def camino(g):
        p = c.beginPath()
        for pol in S.geoms(g):
            for anillo in [pol.exterior] + list(pol.interiors):
                pts = list(anillo.coords)
                p.moveTo(X(pts[0][0]), Y(pts[0][1]))
                for x, y in pts[1:]:
                    p.lineTo(X(x), Y(y))
                p.close()
        return p

    c.setFillColorRGB(0, 0, 0)
    c.drawPath(camino(negro), stroke=0, fill=1, fillMode=0)
    if rojo:
        c.setStrokeColorRGB(1, 0, 0)
        c.setLineWidth(0.1 * mm)
        c.drawPath(camino(Polygon(contorno.exterior)), stroke=1, fill=0)
    c.setStrokeColorRGB(0, 0, 1)
    c.setLineWidth(0.1 * mm)
    c.rect(0.05 * mm, 0.05 * mm, W - 0.1 * mm, H - 0.1 * mm, stroke=1, fill=0)
    c.showPage()
    c.save()


def png_capa(negro, contorno, ruta, espejo, dpi=1200):
    L = S.Lienzo(contorno, dpi, margen=S.MARGEN, espejo=espejo)
    img = Image.new("L", (L.w, L.h), 255)
    d = ImageDraw.Draw(img)
    L.poly(d, negro, 0, 255)
    img.save(ruta, dpi=(dpi, dpi))


def main(salida):
    os.makedirs(salida, exist_ok=True)
    lista = P.piezas(); rs = P.rutas(); cont = P.borde()
    errores = P.drc(lista, rs, cont)
    if errores:
        raise SystemExit(f"DRC: {errores}")
    cobre, rel, arte = S.todo_cobre(lista, rs, cont)
    grupos = S.revisar_gnd(lista, rel)
    if len(grupos) != 1:
        raise SystemExit(f"GND partido: {grupos}")
    n = S.NOMBRE
    quemar = S.quemar_cobre(cobre, cont, lista)
    seri = S.serigrafia_geom(lista, cont)
    png_capa(quemar, cont, os.path.join(salida, f"{n}_1_COBRE_laser_negativo_espejo_1200dpi.png"), True)
    S.svg_laser(cobre, cont, lista, os.path.join(salida, f"{n}_1_COBRE_laser_negativo_espejo.svg"), True)
    pdf_capa(quemar, cont, os.path.join(salida, f"{n}_1_COBRE_laser_negativo_espejo.pdf"), True, "N.A.V.I placa v1.5 - 1 cobre negativo espejo")
    cobre_b = unary_union([g for _, g in P.cobre_pistas(rs)] + [g for _, g, _ in P.cobre_pads(lista)] + [arte, cont.exterior.buffer(0.2)])
    quemar_b = S.marco(cont).difference(cobre_b)
    for x, y, t in S.taladros(lista):
        quemar_b = quemar_b.union(Point(x, y).buffer(0.35 if t < 2 else t / 2, quad_segs=12))
    png_capa(quemar_b, cont, os.path.join(salida, f"{n}_1B_COBRE_sin_plano_negativo_espejo_1200dpi.png"), True)
    S.svg_capa(quemar_b, cont, os.path.join(salida, f"{n}_1B_COBRE_sin_plano_negativo_espejo.svg"), True)
    pdf_capa(quemar_b, cont, os.path.join(salida, f"{n}_1B_COBRE_sin_plano_negativo_espejo.pdf"), True, "N.A.V.I placa v1.5 - 1B cobre sin plano negativo espejo", rojo=False)
    S.vista(cobre_b, cont, lista, os.path.join(salida, f"{n}_vista_sin_plano.png"), 300)
    png_capa(seri, cont, os.path.join(salida, f"{n}_2_COMPONENTES_laser_serigrafia_1200dpi.png"), False)
    S.svg_capa(seri, cont, os.path.join(salida, f"{n}_2_COMPONENTES_laser_serigrafia.svg"), False)
    pdf_capa(seri, cont, os.path.join(salida, f"{n}_2_COMPONENTES_laser_serigrafia.pdf"), False, "N.A.V.I placa v1.5 - 2 componentes serigrafia", rojo=False)
    S.laser(cobre, cont, lista, os.path.join(salida, f"{n}_referencia_cobre_positivo_vista_superior.png"), 600, False, False, 0.7)
    S.imagen_serigrafia(lista, cont, os.path.join(salida, f"{n}_serigrafia_componentes.png"), 600)
    S.vista(cobre, cont, lista, os.path.join(salida, f"{n}_vista.png"), 300)
    with open(os.path.join(salida, f"{n}_taladros.csv"), "w", newline="") as f:
        w = csv.writer(f)
        w.writerow(["x_mm", "y_mm", "broca_mm"])
        for x, y, t in S.taladros(lista):
            w.writerow([f"{x:.2f}", f"{y:.2f}", t])
    EK.main(salida)


if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv) > 1 else os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "hardware", "pcb", "navi_placa_baquelita_v15"))
