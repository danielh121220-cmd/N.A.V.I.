import math
import os
import sys

from shapely import affinity
from shapely.geometry import LineString, MultiPolygon, Point, Polygon, box
from shapely.ops import unary_union

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import arte_placa

AQUI = os.path.dirname(os.path.abspath(__file__))
FUENTE = os.environ.get("NAVI_FUENTE", os.path.join(AQUI, "..", "fuentes", "inter", "InterDisplay-Bold.otf"))

W_SEN = 0.9
W_POT = 1.3
CLR = 0.6
CLR_RELLENO = 0.8
BORDE_CLR = 0.9
POTENCIA = ("GND", "+5V", "+3V3")
TALADRO_TIRA = 1.0
TALADRO_RES = 0.8
AGUJEROS = [(-58.0, 24.0), (58.0, 24.0)]
DIAM_AGUJERO = 2.4
ANTENA = box(18.8, 26.0, 34.0, 54.0)


def ancho(net):
    return W_POT if net in POTENCIA else W_SEN


def borde():
    p = Polygon([(-62.5, 10.0), (-24.0, 10.0), (-24.0, 18.0), (12.0, 18.0), (12.0, 10.0), (62.5, 10.0),
                 (62.5, 30.0), (55.5, 70.0), (-55.5, 70.0), (-62.5, 30.0)])
    return p.buffer(-3.0, join_style=1).buffer(3.0, join_style=1, quad_segs=12)


ARRIBA = ["EN", "VP", "VN", "D34", "D35", "D32", "D33", "D25", "D26", "D27", "D14", "D12", "D13", "GND", "VIN"]
ABAJO = ["D23", "D22", "TX0", "RX0", "D21", "D19", "D18", "D5", "TX2", "RX2", "D4", "D2", "D15", "GND", "3V3"]
YT, YB = 52.7, 27.3


def xi(i):
    return 17.78 - 2.54 * i


RED_ESP = {("T", "VIN"): "+5V", ("T", "GND"): "GND", ("B", "GND"): "GND", ("B", "3V3"): "+3V3",
           ("T", "D14"): "TFT_BL", ("T", "D27"): "TFT_RES", ("T", "D26"): "TFT_DC", ("T", "D25"): "TFT_CS",
           ("B", "D18"): "TFT_SCK", ("B", "D21"): "TFT_MOSI", ("T", "D13"): "CAM_IO13",
           ("T", "D12"): "LED_R_ESP", ("T", "D33"): "LED_V_ESP", ("T", "D32"): "LED_A_ESP",
           ("B", "D23"): "BUZZER", ("B", "RX2"): "NFC_SDA_TX", ("B", "TX2"): "NFC_SCL_RX"}


def T(n):
    return (xi(ARRIBA.index(n)), YT)


def B(n):
    return (xi(ABAJO.index(n)), YB)


def pad(num, nombre, x, y, net, forma, taladro=TALADRO_TIRA):
    return {"num": num, "nombre": nombre, "x": x, "y": y, "net": net, "forma": forma, "taladro": taladro}


def pieza_esp():
    pads = []
    for i, n in enumerate(ARRIBA):
        pads.append(pad(15 - i, n, xi(i), YT, RED_ESP.get(("T", n), ""), "oval_v"))
    for i, n in enumerate(ABAJO):
        pads.append(pad(16 + i, n, xi(i), YB, RED_ESP.get(("B", n), ""), "oval_v"))
    return {"ref": "U1", "valor": "ESP32 DevKit V1 (30 pines)", "tipo": "esp32", "pads": pads}


def tira(ref, valor, xy0, paso, nombres, redes, etiqueta):
    x0, y0 = xy0
    dx, dy = paso
    forma = "oval_v" if dy == 0 else "oval_h"
    pads = [pad(i + 1, n, x0 + i * dx, y0 + i * dy, r, forma) for i, (n, r) in enumerate(zip(nombres, redes))]
    return {"ref": ref, "valor": valor, "tipo": "tira", "pads": pads, "etiqueta": etiqueta, "paso": paso}


def resistencia(ref, xy, red_izq, red_der, etiqueta):
    x, y = xy
    return {"ref": ref, "valor": "220", "tipo": "res", "etiqueta": etiqueta,
            "pads": [pad(1, "1", x, y, red_izq, "redondo", TALADRO_RES), pad(2, "2", x + 10.16, y, red_der, "redondo", TALADRO_RES)]}


YJ = 63.5
J4X = -54.0
J4Y = [51.0, 48.46, 45.92, 43.38]
RX0, RY = -48.16, [47.8, 43.9, 40.0]


def piezas():
    p = [pieza_esp()]
    p.append(tira("J1", "PANTALLA TFT", (-7.62, YJ), (2.54, 0), ["BLK", "RES", "DC", "CS", "VCC", "GND", "SCL", "SDA"],
                  ["TFT_BL", "TFT_RES", "TFT_DC", "TFT_CS", "+3V3", "GND", "TFT_SCK", "TFT_MOSI"], "PANTALLA TFT"))
    p.append(tira("J2", "PN532", (16.0, 13.5), (2.54, 0), ["VCC", "GND", "SDA", "SCL"],
                  ["+3V3", "GND", "NFC_SDA_TX", "NFC_SCL_RX"], "NFC PN532"))
    p.append(tira("J3", "ENTRADA 5V", (-37.46, YJ), (2.54, 0), ["GND", "5V"], ["GND", "+5V"], "5V USB-C"))
    p.append(tira("J4", "LEDS", (J4X, J4Y[0]), (0, -2.54), ["GND", "R", "V", "A"], ["GND", "LED_R", "LED_V", "LED_A"], "LEDS"))
    p.append(tira("J5", "BUZZER", (36.0, 44.0), (0, -2.54), ["GND", "SIG"], ["GND", "BUZZER"], "BUZZER"))
    p.append(tira("J6", "ESP32-CAM", (-30.0, YJ), (2.54, 0), ["5V", "GND", "IO13"], ["+5V", "GND", "CAM_IO13"], "CAMARA"))
    p.append(resistencia("R1", (RX0, RY[0]), "LED_R", "LED_R_ESP", "ROJO"))
    p.append(resistencia("R2", (RX0, RY[1]), "LED_V", "LED_V_ESP", "VERDE"))
    p.append(resistencia("R3", (RX0, RY[2]), "LED_A", "LED_A_ESP", "AMARILLO"))
    return p


def forma_pad(pd):
    x, y, f = pd["x"], pd["y"], pd["forma"]
    if f == "oval_v":
        return LineString([(x, y - 0.5), (x, y + 0.5)]).buffer(0.9, quad_segs=12)
    if f == "oval_h":
        return LineString([(x - 0.5, y), (x + 0.5, y)]).buffer(0.9, quad_segs=12)
    return Point(x, y).buffer(1.15, quad_segs=16)


def chaflan(pts, c=0.9):
    if len(pts) < 3:
        return pts
    out = [pts[0]]
    for k in range(1, len(pts) - 1):
        a, b, d = pts[k - 1], pts[k], pts[k + 1]
        v1 = (b[0] - a[0], b[1] - a[1]); v2 = (d[0] - b[0], d[1] - b[1])
        l1, l2 = math.hypot(*v1), math.hypot(*v2)
        cr = abs(v1[0] * v2[1] - v1[1] * v2[0]) / (l1 * l2)
        dot = (v1[0] * v2[0] + v1[1] * v2[1]) / (l1 * l2)
        if cr < 1e-6 or dot < -0.5:
            out.append(b)
            continue
        cc = min(c, l1 * 0.45, l2 * 0.45)
        out.append((b[0] - v1[0] / l1 * cc, b[1] - v1[1] / l1 * cc))
        out.append((b[0] + v2[0] / l2 * cc, b[1] + v2[1] / l2 * cc))
    out.append(pts[-1])
    return out


def rutas():
    J1 = {n: (-7.62 + 2.54 * i, YJ) for i, n in enumerate(["BLK", "RES", "DC", "CS", "VCC", "GND", "SCL", "SDA"])}
    J2 = {n: (16.0 + 2.54 * i, 13.5) for i, n in enumerate(["VCC", "GND", "SDA", "SCL"])}
    J3 = {"GND": (-37.46, YJ), "5V": (-34.92, YJ)}
    J6 = {"5V": (-30.0, YJ), "GND": (-27.46, YJ), "IO13": (-24.92, YJ)}
    J4 = {n: (J4X, y) for n, y in zip(["GND", "R", "V", "A"], J4Y)}
    J5 = {"GND": (36.0, 44.0), "SIG": (36.0, 41.46)}
    R = [((RX0, y), (RX0 + 10.16, y)) for y in RY]
    r = []

    def add(net, pts, ch=0.9):
        r.append((net, chaflan(pts, ch)))

    for n, p in (("TFT_BL", T("D14")), ("TFT_RES", T("D27")), ("TFT_DC", T("D26")), ("TFT_CS", T("D25"))):
        dest = J1[{"TFT_BL": "BLK", "TFT_RES": "RES", "TFT_DC": "DC", "TFT_CS": "CS"}[n]]
        add(n, [p, dest])
    x14, _ = B("3V3")
    add("+3V3", [B("3V3"), (x14, 34.85), (21.5, 34.85), (21.5, 55.4), (J1["VCC"][0], 55.4), J1["VCC"]])
    x13, _ = B("GND")
    add("GND", [B("GND"), (x13, 32.95), (23.6, 32.95), (23.6, 57.45), (J1["GND"][0], 57.45), J1["GND"]])
    xs, _ = B("D18")
    add("TFT_SCK", [B("D18"), (xs, 31.25), (25.4, 31.25), (25.4, 59.15), (J1["SCL"][0], 59.15), J1["SCL"]])
    xm, _ = B("D21")
    add("TFT_MOSI", [B("D21"), (xm, 29.75), (27.0, 29.75), (27.0, 60.65), (J1["SDA"][0], 60.65), J1["SDA"]])
    add("BUZZER", [B("D23"), (J5["SIG"][0], YB), J5["SIG"]])
    add("+3V3", [B("3V3"), (x14, 19.55), (J2["VCC"][0], 19.55), J2["VCC"]])
    add("GND", [B("GND"), (x13, 21.45), (J2["GND"][0], 21.45), J2["GND"]])
    xa, _ = B("RX2")
    add("NFC_SDA_TX", [B("RX2"), (xa, 23.15), (J2["SDA"][0], 23.15), J2["SDA"]])
    xb, _ = B("TX2")
    add("NFC_SCL_RX", [B("TX2"), (xb, 24.65), (J2["SCL"][0], 24.65), J2["SCL"]])
    xv, _ = T("VIN")
    add("+5V", [T("VIN"), (xv, 56.0), (J3["5V"][0], 56.0), J3["5V"]])
    add("+5V", [(J6["5V"][0], 56.0), J6["5V"]], 0.0)
    xg, _ = T("GND")
    add("GND", [T("GND"), (xg, 58.6), (J6["GND"][0], 58.6), J6["GND"]])
    xc, _ = T("D13")
    add("CAM_IO13", [T("D13"), (xc, 60.9), (J6["IO13"][0], 60.9), J6["IO13"]])
    add("GND", [T("GND"), (xg, 50.05), (-21.0, 50.05), (-21.95, 51.0), J4["GND"]])
    xr, _ = T("D12")
    add("LED_R_ESP", [T("D12"), (xr, 48.35), (-33.0, 48.35), (-33.55, RY[0]), R[0][1]])
    xvv, _ = T("D33")
    add("LED_V_ESP", [T("D33"), (xvv, 46.85), (-30.5, 46.85), (-30.5 - (46.85 - RY[1]), RY[1]), R[1][1]])
    xaa, _ = T("D32")
    add("LED_A_ESP", [T("D32"), (xaa, 45.35), (-28.0, 45.35), (-28.0 - (45.35 - RY[2]), RY[2]), R[2][1]])
    add("GND", [J3["GND"], (J3["GND"][0], 51.0)], 0.0)
    add("GND", [J5["GND"], (J5["GND"][0], 66.5), (J1["GND"][0], 66.5), J1["GND"]])
    add("GND", [(J1["GND"][0], 66.5), (J6["GND"][0], 66.5), J6["GND"]])
    add("LED_R", [R[0][0], J4["R"]], 0.0)
    add("LED_V", [R[1][0], J4["V"]], 0.0)
    add("LED_A", [R[2][0], J4["A"]], 0.0)
    return r


def cobre_pistas(rs):
    return [(net, LineString(pts).buffer(ancho(net) / 2, quad_segs=10)) for net, pts in rs]


def cobre_pads(lista):
    return [(pd["net"], forma_pad(pd), pz["ref"] + "." + str(pd["nombre"])) for pz in lista for pd in pz["pads"]]


def drc(lista, rs, contorno):
    objs = [(n, g, "pad " + nm) for n, g, nm in cobre_pads(lista)]
    objs += [(n, g, "pista " + n) for n, g in cobre_pistas(rs)]
    errores = []
    for i in range(len(objs)):
        for j in range(i + 1, len(objs)):
            a, b = objs[i], objs[j]
            if a[0] == b[0] and a[0] != "":
                continue
            d = a[1].distance(b[1])
            if d < CLR - 1e-3:
                errores.append((round(d, 3), a[2], b[2]))
    dentro = contorno.buffer(-BORDE_CLR)
    for n, g, nm in objs:
        if not dentro.contains(g):
            errores.append(("borde", nm, ""))
    for x, y in AGUJEROS:
        h = Point(x, y).buffer(DIAM_AGUJERO / 2 + 0.6)
        for n, g, nm in objs:
            if g.intersects(h):
                errores.append(("agujero", nm, ""))
    for n, g in cobre_pistas(rs):
        if n not in ("+3V3", "GND", "TFT_SCK", "TFT_MOSI", "BUZZER") and g.intersects(ANTENA):
            errores.append(("antena", n, ""))
    return errores


def conectividad(lista, rs):
    redes = {}
    for n, g, nm in cobre_pads(lista):
        if n:
            redes.setdefault(n, {"pads": [], "geo": []})["pads"].append((nm, g))
    for n, g in cobre_pistas(rs):
        redes.setdefault(n, {"pads": [], "geo": []})["geo"].append(g)
    sueltas = {}
    for n, d in redes.items():
        u = unary_union([g for _, g in d["pads"]] + d["geo"])
        partes = list(u.geoms) if hasattr(u, "geoms") else [u]
        if len(partes) > 1:
            grupos = []
            for p in partes:
                grupos.append([nm for nm, g in d["pads"] if g.intersects(p)])
            sueltas[n] = grupos
    return sueltas
