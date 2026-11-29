import json, math, os, sys, uuid
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import arte_placa
from shapely import affinity
URL_REPO = "https://github.com/danielh121220-cmd/N.A.V.I"
FUENTE = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'fuentes', 'inter', 'InterDisplay-Bold.otf')

NOMBRE = "navi_placa_base"
OX, OY = 100.0, 200.0

def U():
    return str(uuid.uuid4())

def K(x, y):
    return (round(OX + x, 4), round(OY - y, 4))

NETS = ["", "GND", "+5V", "+3V3", "LED_D0", "LED_DIN", "I2S_BCLK", "I2S_LRC", "I2S_DIN", "SDA", "SCL",
        "TFT_CS", "TFT_DC", "TFT_SCK", "TFT_BLK", "TFT_MOSI", "VBUS", "LED_D5V", "PWR_LED"]
NID = {n: i for i, n in enumerate(NETS)}

XIAO_PINES = {1: "LED_D0", 2: "I2S_BCLK", 3: "I2S_LRC", 4: "I2S_DIN", 5: "SDA", 6: "SCL", 7: "TFT_CS",
              8: "TFT_DC", 9: "TFT_SCK", 10: "TFT_BLK", 11: "TFT_MOSI", 12: "+3V3", 13: "GND", 14: "VBUS"}
XIAO_NOMBRES = {1: "D0", 2: "D1", 3: "D2", 4: "D3", 5: "D4", 6: "D5", 7: "D6", 8: "D7", 9: "D8", 10: "D9",
                11: "D10", 12: "3V3", 13: "GND", 14: "5V"}

PIEZAS = [
    {"ref": "U1", "valor": "XIAO ESP32S3 Sense", "tipo": "xiao", "pos": (0, 135), "pines": XIAO_PINES,
     "nombres": XIAO_NOMBRES, "nota": "Va sobre 2 tiras hembra 1x7 de 8,5 mm"},
    {"ref": "J1", "valor": "PANTALLA ST7789", "tipo": "xh", "n": 8, "pos": (-24, 104.1), "dir": "abajo",
     "pines": {1: "GND", 2: "+3V3", 3: "TFT_SCK", 4: "TFT_MOSI", 5: "+3V3", 6: "TFT_DC", 7: "TFT_CS", 8: "TFT_BLK"},
     "nombres": {1: "GND", 2: "VCC", 3: "SCL", 4: "SDA", 5: "RES", 6: "DC", 7: "CS", 8: "BLK"}},
    {"ref": "J2", "valor": "NFC PN532", "tipo": "xh", "n": 4, "pos": (4.25, 16.5), "dir": "derecha",
     "pines": {1: "GND", 2: "+3V3", 3: "SDA", 4: "SCL"}, "nombres": {1: "GND", 2: "VCC", 3: "SDA", 4: "SCL"}},
    {"ref": "J3", "valor": "VL53L0X", "tipo": "xh", "n": 4, "pos": (29.5, 26.0), "dir": "arriba", "lado": "izq",
     "pines": {1: "+3V3", 2: "GND", 3: "SCL", 4: "SDA"}, "nombres": {1: "VIN", 2: "GND", 3: "SCL", 4: "SDA"}},
    {"ref": "J4", "valor": "ANILLO LED", "tipo": "xh", "n": 3, "pos": (-22.5, 16.5), "dir": "derecha",
     "pines": {1: "+5V", 2: "LED_DIN", 3: "GND"}, "nombres": {1: "5V", 2: "DIN", 3: "GND"}},
    {"ref": "J5", "valor": "AMPLIFICADOR MAX98357A", "tipo": "xh", "n": 7, "pos": (-30.0, 62.5), "dir": "abajo",
     "pines": {1: "I2S_LRC", 2: "I2S_BCLK", 3: "I2S_DIN", 4: "", 5: "", 6: "GND", 7: "+5V"},
     "nombres": {1: "LRC", 2: "BCLK", 3: "DIN", 4: "GAIN", 5: "SD", 6: "GND", 7: "VIN"}},
    {"ref": "R1", "valor": "330", "tipo": "r", "pos": (-14.5, 18.5), "dir": "derecha", "pines": {1: "LED_D5V", 2: "LED_DIN"}},
    {"ref": "R2", "valor": "4k7", "tipo": "r", "pos": (16.5, 17.0), "dir": "arriba", "pines": {1: "SDA", 2: "+3V3"}},
    {"ref": "R3", "valor": "4k7", "tipo": "r", "pos": (20.0, 17.0), "dir": "arriba", "pines": {1: "SCL", 2: "+3V3"}},
    {"ref": "R4", "valor": "330", "tipo": "r", "pos": (25.0, 104.0), "dir": "arriba", "pines": {1: "PWR_LED", 2: "+3V3"}},
    {"ref": "C1", "valor": "1000uF 10V", "tipo": "cp", "d": 8.0, "p": 3.5, "pos": (-29.5, 26.0), "dir": "derecha", "pines": {1: "+5V", 2: "GND"}},
    {"ref": "C2", "valor": "100nF", "tipo": "c", "pos": (-14.0, 95.0), "dir": "arriba", "pines": {1: "+3V3", 2: "GND"}},
    {"ref": "C3", "valor": "100nF", "tipo": "c", "pos": (23.5, 17.0), "dir": "arriba", "pines": {1: "+3V3", 2: "GND"}},
    {"ref": "C4", "valor": "100nF", "tipo": "c", "pos": (-12.0, 122.0), "dir": "arriba", "pines": {1: "VBUS", 2: "GND"}, "ref_at": (-12.0, 119.6)},
    {"ref": "C5", "valor": "10uF 10V", "tipo": "cp", "d": 5.0, "p": 2.0, "pos": (7.0, 27.0), "dir": "derecha", "pines": {1: "+3V3", 2: "GND"}},
    {"ref": "C6", "valor": "100uF 10V", "tipo": "cp", "d": 6.3, "p": 2.5, "pos": (-26.5, 42.0), "dir": "derecha", "pines": {1: "+5V", 2: "GND"}, "ref_at": (-20.0, 42.0)},
    {"ref": "C7", "valor": "100nF", "tipo": "c", "pos": (-19.62, 37.0), "dir": "derecha", "pines": {1: "+5V", 2: "GND"}},
    {"ref": "U2", "valor": "74AHCT125", "tipo": "dip", "pos": (-12.0, 30.0), "ref_at": (-1.4, 30.0),
     "pines": {1: "GND", 2: "LED_D0", 3: "LED_D5V", 4: "GND", 5: "GND", 6: "", 7: "GND", 8: "", 9: "GND", 10: "GND", 11: "", 12: "GND", 13: "GND", 14: "+5V"},
     "nombres": {1: "1OE", 2: "1A", 3: "1Y", 4: "2OE", 5: "2A", 6: "2Y", 7: "GND", 8: "3Y", 9: "3A", 10: "3OE", 11: "4Y", 12: "4A", 13: "4OE", 14: "VCC"}},
    {"ref": "F1", "valor": "PTC 1.1A", "tipo": "ptc", "pos": (-16.0, 121.5), "dir": "arriba", "pines": {1: "+5V", 2: "VBUS"}, "ref_at": (-19.2, 124.0)},
    {"ref": "D1", "valor": "SA5.0A", "tipo": "d", "pos": (-14.0, 114.16), "dir": "abajo", "pines": {1: "+5V", 2: "GND"}},
    {"ref": "D2", "valor": "LED verde 3mm", "tipo": "led", "pos": (17.73, 108.0), "dir": "derecha", "pines": {1: "GND", 2: "PWR_LED"}},
    {"ref": "TP1", "valor": "5V", "tipo": "tp", "pos": (13.0, 32.0), "pines": {1: "+5V"}},
    {"ref": "TP2", "valor": "3V3", "tipo": "tp", "pos": (16.0, 32.0), "pines": {1: "+3V3"}},
    {"ref": "TP3", "valor": "GND", "tipo": "tp", "pos": (19.0, 32.0), "pines": {1: "GND"}},
    {"ref": "H1", "valor": "M2", "tipo": "h", "pos": (-28.0, 70.0), "pines": {1: "GND"}},
    {"ref": "H2", "valor": "M2", "tipo": "h", "pos": (28.0, 70.0), "pines": {1: "GND"}},
    {"ref": "H3", "valor": "M2", "tipo": "h", "pos": (0.0, 113.0), "pines": {1: "GND"}},
]

def borde_base():
    xr = lambda y: 60.37 - 0.4 * (y - 32.91)
    yc = 32.91 + (60.37 - 34.0) / 0.4
    ytop = 144.5
    return [(-34.0, 13.0), (34.0, 13.0), (34.0, yc), (xr(ytop), ytop), (-xr(ytop), ytop), (-34.0, yc)]

def redondear(poly, r, pasos=8):
    out = []
    n = len(poly)
    for i in range(n):
        p0, p1, p2 = poly[i - 1], poly[i], poly[(i + 1) % n]
        a = (p0[0] - p1[0], p0[1] - p1[1]); b = (p2[0] - p1[0], p2[1] - p1[1])
        la, lb = math.hypot(*a), math.hypot(*b)
        a = (a[0] / la, a[1] / la); b = (b[0] / lb, b[1] / lb)
        ang = math.acos(max(-1, min(1, a[0] * b[0] + a[1] * b[1])))
        d = r / math.tan(ang / 2)
        t1 = (p1[0] + a[0] * d, p1[1] + a[1] * d); t2 = (p1[0] + b[0] * d, p1[1] + b[1] * d)
        bis = (a[0] + b[0], a[1] + b[1]); lbis = math.hypot(*bis); bis = (bis[0] / lbis, bis[1] / lbis)
        c = (p1[0] + bis[0] * r / math.sin(ang / 2), p1[1] + bis[1] * r / math.sin(ang / 2))
        a1 = math.atan2(t1[1] - c[1], t1[0] - c[0]); a2 = math.atan2(t2[1] - c[1], t2[0] - c[0])
        da = a2 - a1
        while da > math.pi: da -= 2 * math.pi
        while da < -math.pi: da += 2 * math.pi
        for k in range(pasos + 1):
            t = a1 + da * k / pasos
            out.append((c[0] + r * math.cos(t), c[1] + r * math.sin(t)))
    return out

def desplazar(dirn, i, paso):
    return {"derecha": (i * paso, 0), "izquierda": (-i * paso, 0), "arriba": (0, i * paso), "abajo": (0, -i * paso)}[dirn]

def pads_de(p):
    t = p["tipo"]; x0, y0 = p["pos"]
    if t == "xiao":
        res = {}
        for k in range(7):
            res[k + 1] = (x0 + 7.62, y0 - 7.62 + k * 2.54)
            res[14 - k] = (x0 - 7.62, y0 - 7.62 + k * 2.54)
        return res
    if t == "xh":
        return {i + 1: (x0 + desplazar(p["dir"], i, 2.5)[0], y0 + desplazar(p["dir"], i, 2.5)[1]) for i in range(p["n"])}
    if t == "r":
        return {i + 1: (x0 + desplazar(p["dir"], i, 7.62)[0], y0 + desplazar(p["dir"], i, 7.62)[1]) for i in range(2)}
    if t == "c":
        return {i + 1: (x0 + desplazar(p["dir"], i, 5.0)[0], y0 + desplazar(p["dir"], i, 5.0)[1]) for i in range(2)}
    if t in ("cp", "ptc", "d", "led"):
        paso = {"cp": p.get("p", 3.5), "ptc": 5.0, "d": 10.16, "led": 2.54}[t]
        return {i + 1: (x0 + desplazar(p["dir"], i, paso)[0], y0 + desplazar(p["dir"], i, paso)[1]) for i in range(2)}
    if t == "dip":
        res = {}
        for k in range(7):
            res[k + 1] = (x0 - 7.62 + k * 2.54, y0 - 3.81)
            res[14 - k] = (x0 - 7.62 + k * 2.54, y0 + 3.81)
        return res
    if t in ("h", "tp"):
        return {1: (x0, y0)}

def fp_linea(a, b, capa, w=0.15):
    return f'(fp_line (start {a[0]:.4f} {a[1]:.4f}) (end {b[0]:.4f} {b[1]:.4f}) (stroke (width {w}) (type solid)) (layer "{capa}") (uuid "{U()}"))'

def fp_rect(x1, y1, x2, y2, capa, w=0.15):
    return f'(fp_rect (start {x1:.4f} {y1:.4f}) (end {x2:.4f} {y2:.4f}) (stroke (width {w}) (type solid)) (fill none) (layer "{capa}") (uuid "{U()}"))'

def fp_circ(cx, cy, r, capa, w=0.15, relleno="none"):
    return f'(fp_circle (center {cx:.4f} {cy:.4f}) (end {cx + r:.4f} {cy:.4f}) (stroke (width {w}) (type solid)) (fill {relleno}) (layer "{capa}") (uuid "{U()}"))'

def fp_texto(tipo, texto, x, y, capa, tam=1.0, oculto=False):
    h = " hide" if oculto else ""
    return f'(property "{tipo}" "{texto}" (at {x:.4f} {y:.4f} 0) (layer "{capa}"){h} (uuid "{U()}") (effects (font (size {tam} {tam}) (thickness {tam * 0.15:.3f}))))'

FUNC = {"J1": "PANTALLA", "J2": "NFC", "J3": "VL53L0X", "J4": "ANILLO LED", "J5": "AUDIO", "D2": "PWR"}

def fp_tx(txt, x, y, capa="F.SilkS", tam=0.8, just=None):
    j = f" (justify {just})" if just else ""
    return f'(fp_text user "{txt}" (at {x:.4f} {y:.4f} 0) (layer "{capa}") (uuid "{U()}") (effects (font (size {tam} {tam}) (thickness {tam * 0.15:.3f})){j}))'

def caja_eje(cx, cy, horiz, med_largo, med_ancho):
    if horiz:
        return cx - med_largo, cy - med_ancho, cx + med_largo, cy + med_ancho
    return cx - med_ancho, cy - med_largo, cx + med_ancho, cy + med_largo

def huella(p):
    t = p["tipo"]; pads = pads_de(p)
    ax, ay = K(*p["pos"])
    rel = {n: (K(*xy)[0] - ax, K(*xy)[1] - ay) for n, xy in pads.items()}
    xs = [v[0] for v in rel.values()]; ys = [v[1] for v in rel.values()]
    graf = []; padtxt = []
    nombre_fp = {"xiao": "NAVI:XIAO_ESP32S3_THT_2x7", "xh": f"NAVI:JST_XH_B{p.get('n', 0)}B-XH-A_Vertical",
                 "r": "NAVI:R_Axial_P7.62mm", "c": "NAVI:C_Disc_P5.00mm",
                 "cp": f"NAVI:CP_Radial_D{p.get('d', 8.0):.1f}mm_P{p.get('p', 3.5):.2f}mm",
                 "h": "NAVI:MountingHole_M2_Pad", "dip": "NAVI:DIP-14_W7.62mm_Socket", "ptc": "NAVI:Fuse_PTC_Radial_P5.00mm",
                 "d": "NAVI:D_DO-15_P10.16mm_Horizontal", "led": "NAVI:LED_D3.0mm", "tp": "NAVI:TestPoint_THT_D2.0mm"}[t]
    def pad(n, forma, tam, taladro):
        x, y = rel[n]
        net = p["pines"].get(n, "")
        nett = f' (net {NID[net]} "{net}")' if net else ""
        return f'(pad "{n}" thru_hole {forma} (at {x:.4f} {y:.4f}) (size {tam} {tam}) (drill {taladro}) (layers "*.Cu" "*.Mask"){nett} (uuid "{U()}"))'
    func = FUNC.get(p["ref"])
    if t == "xiao":
        for n in rel:
            padtxt.append(pad(n, "rect" if n == 1 else "circle", 1.8, 1.0))
        graf.append(fp_rect(-8.9, -10.5, 8.9, 10.5, "F.SilkS"))
        graf.append(fp_rect(-4.5, 10.5, 4.5, 13.2, "F.SilkS", 0.12))
        graf.append(fp_rect(-9.4, -11.0, 9.4, 13.7, "F.CrtYd", 0.05))
        graf.append(fp_rect(-8.9, -10.5, 8.9, 10.5, "F.Fab", 0.1))
        for n in rel:
            x, y = rel[n]
            lado = 1 if x > 0 else -1
            graf.append(fp_tx(p["nombres"][n], x - lado * 3.0, y, just="right" if lado > 0 else "left"))
        graf.append(fp_tx("USB-C", 0, 12.0))
        refpos = (0, -12.2); valpos = (0, 0)
    elif t == "xh":
        horiz = p["dir"] in ("derecha", "izquierda")
        mnx, mxx, mny, mxy = min(xs), max(xs), min(ys), max(ys)
        if horiz:
            bx1, bx2, by1, by2 = mnx - 2.45, mxx + 2.45, -2.35, 3.4
        else:
            bx1, bx2, by1, by2 = -3.4, 2.35, mny - 2.45, mxy + 2.45
        for n in rel:
            padtxt.append(pad(n, "rect" if n == 1 else "circle", 1.7, 1.0))
        graf.append(fp_rect(bx1, by1, bx2, by2, "F.SilkS"))
        graf.append(fp_rect(bx1 - 0.5, by1 - 0.5, bx2 + 0.5, by2 + 0.5, "F.CrtYd", 0.05))
        x1, y1 = rel[1]
        izq = p.get("lado") == "izq"
        if horiz:
            graf.append(fp_circ(x1, by2 - 0.85, 0.3, "F.SilkS", 0.15, "solid"))
        else:
            graf.append(fp_circ(bx1 + 1.0, y1, 0.3, "F.SilkS", 0.15, "solid"))
        for n in rel:
            x, y = rel[n]
            nm = p["nombres"][n]
            if horiz:
                graf.append(fp_tx(nm, x, by1 - 0.9, tam=0.7))
            elif izq:
                graf.append(fp_tx(nm, bx1 - 0.7, y, tam=0.7, just="right"))
            else:
                graf.append(fp_tx(nm, bx2 + 0.7, y, tam=0.7, just="left"))
        if horiz:
            refpos = (bx1 - 1.5, (by1 + by2) / 2)
            if func:
                graf.append(fp_tx(func, (bx1 + bx2) / 2, by1 - 2.3, tam=0.8))
        else:
            refpos = ((bx1 + bx2) / 2, by1 - 1.0)
            if func:
                graf.append(fp_tx(func, (bx1 + bx2) / 2, by1 - 2.4, tam=0.8))
        valpos = ((bx1 + bx2) / 2, (by1 + by2) / 2)
    elif t in ("r", "c", "cp", "ptc", "d", "led"):
        (x1, y1), (x2, y2) = rel[1], rel[2]
        cx, cy = (x1 + x2) / 2, (y1 + y2) / 2
        horiz = abs(x2 - x1) > abs(y2 - y1)
        tam, tal = {"r": (1.6, 0.8), "c": (1.6, 0.8), "cp": (1.6, 0.8), "ptc": (1.8, 0.9), "d": (2.0, 1.1), "led": (1.8, 0.9)}[t]
        for n in rel:
            padtxt.append(pad(n, "rect" if (n == 1 and t in ("cp", "led", "d")) else "circle", tam, tal))
        semi = 0
        if t == "r":
            graf.append(fp_rect(*caja_eje(cx, cy, horiz, 3.15, 1.25), "F.SilkS")); semi = 1.25
        elif t == "c":
            graf.append(fp_rect(*caja_eje(cx, cy, horiz, 3.5, 1.5), "F.SilkS")); semi = 1.5
        elif t == "ptc":
            graf.append(fp_rect(*caja_eje(cx, cy, horiz, 4.0, 1.6), "F.SilkS"))
            graf.append(fp_rect(*caja_eje(cx, cy, horiz, 4.4, 2.0), "F.CrtYd", 0.05)); semi = 1.6
        elif t == "d":
            graf.append(fp_rect(*caja_eje(cx, cy, horiz, 3.9, 1.9), "F.SilkS"))
            graf.append(fp_rect(*caja_eje(cx, cy, horiz, 6.2, 2.3), "F.CrtYd", 0.05))
            ux, uy = ((x2 - x1) / abs(x2 - x1), 0) if horiz else (0, (y2 - y1) / abs(y2 - y1))
            for k in (0.5, 0.8, 1.1):
                bx, by = cx - ux * (3.9 - k), cy - uy * (3.9 - k)
                graf.append(fp_linea((bx - uy * 1.9, by - ux * 1.9), (bx + uy * 1.9, by + ux * 1.9), "F.SilkS", 0.2))
            graf.append(fp_linea((x1 + ux * 1.2, y1 + uy * 1.2), (cx - ux * 3.9, cy - uy * 3.9), "F.SilkS"))
            graf.append(fp_linea((x2 - ux * 1.2, y2 - uy * 1.2), (cx + ux * 3.9, cy + uy * 3.9), "F.SilkS"))
            semi = 1.9
        elif t == "led":
            graf.append(fp_circ(cx, cy, 1.9, "F.SilkS"))
            graf.append(fp_circ(cx, cy, 2.3, "F.CrtYd", 0.05))
            graf.append(fp_linea((cx - 2.2, cy - 1.3), (cx - 2.2, cy + 1.3), "F.SilkS", 0.2))
            semi = 1.9
        else:
            d = p.get("d", 8.0)
            graf.append(fp_circ(cx, cy, d / 2 + 0.1, "F.SilkS"))
            graf.append(fp_circ(cx, cy, d / 2 + 0.35, "F.CrtYd", 0.05))
            m = 0.6 if d >= 6 else 0.45
            sx, sy = (x1 - d * 0.3, y1 - d * 0.3)
            graf.append(fp_linea((sx - m, sy), (sx + m, sy), "F.SilkS"))
            graf.append(fp_linea((sx, sy - m), (sx, sy + m), "F.SilkS"))
            semi = d / 2 + 0.1
        if horiz:
            refpos = (cx, cy - semi - 1.0); valpos = (cx, cy + semi + 1.0)
        else:
            refpos = (cx + semi + 1.2, cy); valpos = (cx - semi - 1.2, cy)
        if func:
            graf.append(fp_tx(func, cx, cy + semi + 1.1 if horiz else cy, tam=0.8))
    elif t == "dip":
        for n in rel:
            padtxt.append(pad(n, "rect" if n == 1 else "circle", 1.6, 0.8))
        graf.append(fp_rect(-9.0, -2.55, 9.0, 2.55, "F.SilkS"))
        graf.append(f'(fp_arc (start -9.0 -1.0) (mid -8.0 0) (end -9.0 1.0) (stroke (width 0.15) (type solid)) (layer "F.SilkS") (uuid "{U()}"))')
        graf.append(fp_rect(-9.6, -4.9, 9.6, 4.9, "F.CrtYd", 0.05))
        graf.append(fp_tx(p["valor"], 0.6, 0, tam=0.9))
        refpos = (10.4, 0); valpos = (0, 0)
    elif t == "tp":
        padtxt.append(pad(1, "circle", 2.0, 1.0))
        graf.append(fp_circ(0, 0, 1.5, "F.SilkS"))
        graf.append(fp_circ(0, 0, 1.8, "F.CrtYd", 0.05))
        graf.append(fp_tx(p["valor"], 0, -2.4, tam=0.8))
        refpos = (0, 2.4); valpos = (0, 2.4)
    else:
        padtxt.append(pad(1, "circle", 4.2, 2.2))
        graf.append(fp_circ(0, 0, 2.6, "F.CrtYd", 0.05))
        refpos = (0, -3.4); valpos = (0, 3.4)
    if "ref_at" in p:
        rx, ry = K(*p["ref_at"]); refpos = (rx - ax, ry - ay)
    oculto_ref = t in ("h", "tp")
    s = [f'(footprint "{nombre_fp}" (layer "F.Cu") (uuid "{U()}") (at {ax:.4f} {ay:.4f} 0)',
         fp_texto("Reference", p["ref"], refpos[0], refpos[1], "F.SilkS", 1.0, oculto_ref),
         fp_texto("Value", p["valor"], valpos[0], valpos[1], "F.Fab", 0.9),
         f'(attr through_hole)'] + graf + padtxt + [")"]
    return "\n  ".join(s)

def poly_xy(pts):
    return " ".join(f"(xy {K(x, y)[0]:.4f} {K(x, y)[1]:.4f})" for x, y in pts)

def delta_silueta(cx, cy, ancho):
    s = ancho / 74.0
    v = [(0, (86 - 27)), (26, (86 - 75)), (-26, (86 - 75))]
    v = [(cx + a * s, cy + (b - 43) * s) for a, b in v]
    R = 11 * s
    ccx = sum(p[0] for p in v) / 3; ccy = sum(p[1] for p in v) / 3
    pts = []
    for i in range(3):
        a, b, c = v[i - 1], v[i], v[(i + 1) % 3]
        def nrm(p, q):
            dx, dy = q[0] - p[0], q[1] - p[1]; l = math.hypot(dx, dy); n = (dy / l, -dx / l)
            if (p[0] - ccx) * n[0] + (p[1] - ccy) * n[1] < 0: n = (-n[0], -n[1])
            return n
        n1 = nrm(a, b); n2 = nrm(b, c)
        a1 = math.atan2(n1[1], n1[0]); a2 = math.atan2(n2[1], n2[0])
        da = a2 - a1
        while da < 0: da += 2 * math.pi
        if da > math.pi: da -= 2 * math.pi
        for k in range(9):
            t = a1 + da * k / 8
            pts.append((b[0] + R * math.cos(t), b[1] + R * math.sin(t)))
    return pts, s

def pastilla(cx, cy, w, h, pasos=8):
    r = w / 2; hh = h / 2 - r
    pts = []
    for k in range(pasos + 1):
        t = math.pi * k / pasos
        pts.append((cx + r * math.cos(t), cy + hh + r * math.sin(t)))
    for k in range(pasos + 1):
        t = math.pi + math.pi * k / pasos
        pts.append((cx + r * math.cos(t), cy - hh + r * math.sin(t)))
    return pts

def gr_texto(txt, x, y, tam=1.0, capa="F.SilkS", grosor=None, espejo=False):
    g = grosor or tam * 0.15
    X, Y = K(x, y)
    j = " (justify mirror)" if espejo else ""
    return f'(gr_text "{txt}" (at {X:.4f} {Y:.4f} 0) (layer "{capa}") (uuid "{U()}") (effects (font (size {tam} {tam}) (thickness {g:.3f})){j}))'

def arte_placa_borde():
    from shapely.geometry import Polygon
    p = Polygon(redondear(borde_base(), 3.0)).buffer(-0.6, join_style=2)
    return list(p.exterior.coords)[:-1]

def pcb():
    borde = redondear(borde_base(), 3.0)
    zona = redondear([(x * 0.985, y) for x, y in borde_base()], 3.0)
    s = ['(kicad_pcb (version 20240108) (generator "navi_generador") (generator_version "8.0")',
         '(general (thickness 1.6) (legacy_teardrops no))', '(paper "A4")',
         '(title_block (title "NAVI - Placa base del lector v5") (date "2026-11-16") (rev "2.0") (company "Equipo N.A.V.I - Colegio Fiscomisional Salesiano Domingo Comin"))',
         '(layers (0 "F.Cu" signal) (31 "B.Cu" signal) (32 "B.Adhes" user "B.Adhesive") (33 "F.Adhes" user "F.Adhesive") (34 "B.Paste" user) (35 "F.Paste" user) (36 "B.SilkS" user "B.Silkscreen") (37 "F.SilkS" user "F.Silkscreen") (38 "B.Mask" user) (39 "F.Mask" user) (40 "Dwgs.User" user "User.Drawings") (41 "Cmts.User" user "User.Comments") (44 "Edge.Cuts" user) (45 "Margin" user) (46 "B.CrtYd" user "B.Courtyard") (47 "F.CrtYd" user "F.Courtyard") (48 "B.Fab" user) (49 "F.Fab" user))',
         '(setup (pad_to_mask_clearance 0) (allow_soldermask_bridges_in_footprints no) (pcbplotparams (layerselection 0x00010fc_ffffffff) (plot_on_all_layers_selection 0x0000000_00000000) (outputformat 1) (outputdirectory "gerber/")))']
    for i, n in enumerate(NETS):
        s.append(f'(net {i} "{n}")')
    for p in PIEZAS:
        s.append(huella(p))
    s.append(f'(gr_poly (pts {poly_xy(borde)}) (stroke (width 0.1) (type solid)) (fill none) (layer "Edge.Cuts") (uuid "{U()}"))')
    for capa in ("F.Cu", "B.Cu"):
        s.append(f'(zone (net 1) (net_name "GND") (layer "{capa}") (uuid "{U()}") (name "GND {capa}") (hatch edge 0.5) (connect_pads (clearance 0.3)) (min_thickness 0.25) (filled_areas_thickness no) (fill yes (thermal_gap 0.5) (thermal_bridge_width 0.5)) (polygon (pts {poly_xy(zona)})))')
    for g in arte_placa.composicion(2.0, 74.0, FUENTE):
        for anillo in arte_placa.piezas_simples(g):
            s.append(f'(gr_poly (pts {poly_xy(anillo)}) (stroke (width 0) (type solid)) (fill solid) (layer "F.SilkS") (uuid "{U()}"))')
    linea = redondear([(x, y) for x, y in arte_placa_borde()], 2.4)
    s.append(f'(gr_poly (pts {poly_xy(linea)}) (stroke (width 0.2) (type solid)) (fill none) (layer "F.SilkS") (uuid "{U()}"))')
    for anillo in arte_placa.piezas_simples(affinity.translate(arte_placa.texto("Near · Action · Vital · Interface", 1.3, FUENTE), 2.0, 49.9)):
        s.append(f'(gr_poly (pts {poly_xy(anillo)}) (stroke (width 0) (type solid)) (fill solid) (layer "F.SilkS") (uuid "{U()}"))')
    s.append(gr_texto("Placa base v5", 19.0, 100.0, 1.2, grosor=0.2))
    s.append(gr_texto("rev 2.0", 19.0, 97.7, 0.9))
    s.append(gr_texto("Toca. Listo.", 19.0, 95.6, 0.9))
    s.append(gr_texto("XIAO ESP32S3", 0.0, 121.2, 0.9))
    s.append(gr_texto("NIVEL 5V", -12.0, 23.6, 0.8))
    s.append(gr_texto("PROTECCION", -16.0, 116.6, 0.8))
    polys, _ = arte_placa.reverso(FUENTE, URL_REPO)
    for anillo in polys:
        s.append(f'(gr_poly (pts {poly_xy(anillo)}) (stroke (width 0) (type solid)) (fill solid) (layer "B.SilkS") (uuid "{U()}"))')
    s.append(f'(gr_poly (pts {poly_xy(linea)}) (stroke (width 0.2) (type solid)) (fill none) (layer "B.SilkS") (uuid "{U()}"))')
    for txt, x, y, tam, gr in (("github.com/danielh121220-cmd/N.A.V.I", 14.5, 39.9, 0.8, 0.13),
                               ("EQUIPO N.A.V.I", -13.0, 57.0, 1.2, 0.22), ("Colegio Fiscomisional", -13.0, 55.0, 0.9, 0.15),
                               ("Salesiano Domingo Comin", -13.0, 53.4, 0.9, 0.15), ("Hecho en Guayaquil, Ecuador", -13.0, 51.8, 0.9, 0.15),
                               ("2026", -13.0, 49.9, 1.0, 0.17),
                               ("J1 PANTALLA - J2 NFC - J3 VL53L0X", 2.0, 108.2, 0.8, 0.13), ("J4 ANILLO LED - J5 AUDIO", 2.0, 106.4, 0.8, 0.13),
                               ("F1 1.1A - D1 TVS 5V - U2 NIVEL 5V", 2.0, 104.6, 0.8, 0.13), ("rev 2.0", 0.0, 118.6, 0.9, 0.15)):
        s.append(gr_texto(txt, x, y, tam, "B.SilkS", gr, espejo=True))
    s.append(")")
    return "\n".join(s)

U2N = {1: "1OE", 2: "1A", 3: "1Y", 4: "2OE", 5: "2A", 6: "2Y", 7: "GND", 8: "3Y", 9: "3A", 10: "3OE", 11: "4Y", 12: "4A", 13: "4OE", 14: "VCC"}

def sym_lib():
    def pin(tipo, x, y, ang, nombre, num, largo=2.54):
        return f'(pin {tipo} line (at {x} {y} {ang}) (length {largo}) (name "{nombre}" (effects (font (size 1.27 1.27)))) (number "{num}" (effects (font (size 1.27 1.27)))))'
    def prop(n, v, x, y, oculto=False):
        h = " (hide yes)" if oculto else ""
        return f'(property "{n}" "{v}" (at {x} {y} 0) (effects (font (size 1.27 1.27)){h}))'
    libs = []
    xp = []
    for k in range(7):
        y = round(7.62 - k * 2.54, 2)
        xp.append(pin("bidirectional", -12.7, y, 0, XIAO_NOMBRES[k + 1], k + 1))
        xp.append(pin("bidirectional" if 14 - k not in (12, 13, 14) else "power_in", 12.7, y, 180, XIAO_NOMBRES[14 - k], 14 - k))
    libs.append(f'(symbol "NAVI:XIAO_ESP32S3" (pin_names (offset 1.016)) (exclude_from_sim no) (in_bom yes) (on_board yes) {prop("Reference", "U", 0, 12.7)} {prop("Value", "XIAO_ESP32S3", 0, -12.7)} {prop("Footprint", "NAVI:XIAO_ESP32S3_THT_2x7", 0, -15.24, True)} {prop("Datasheet", "", 0, 0, True)} (symbol "XIAO_ESP32S3_0_1" (rectangle (start -10.16 10.16) (end 10.16 -10.16) (stroke (width 0.254) (type default)) (fill (type background)))) (symbol "XIAO_ESP32S3_1_1" {" ".join(xp)}))')
    for n in (3, 4, 7, 8):
        ps = []
        for i in range(n):
            y = round(((n - 1) / 2 - i) * 2.54, 2)
            ps.append(pin("passive", -5.08, y, 0, f"Pin_{i + 1}", i + 1))
        top = round((n - 1) / 2 * 2.54 + 1.27, 2)
        libs.append(f'(symbol "NAVI:Conn_01x{n:02d}" (pin_names (offset 1.016) hide) (exclude_from_sim no) (in_bom yes) (on_board yes) {prop("Reference", "J", 0, top + 1.27)} {prop("Value", f"Conn_01x{n:02d}", 0, -top - 1.27)} {prop("Footprint", "", 0, 0, True)} {prop("Datasheet", "", 0, 0, True)} (symbol "Conn_01x{n:02d}_0_1" (rectangle (start -2.54 {top}) (end 1.27 {-top}) (stroke (width 0.254) (type default)) (fill (type background)))) (symbol "Conn_01x{n:02d}_1_1" {" ".join(ps)}))')
    for nombre, cuerpo in (("R", '(rectangle (start -1.016 2.54) (end 1.016 -2.54) (stroke (width 0.254) (type default)) (fill (type none)))'),
                           ("C", '(polyline (pts (xy -2.032 0.762) (xy 2.032 0.762)) (stroke (width 0.508) (type default)) (fill (type none))) (polyline (pts (xy -2.032 -0.762) (xy 2.032 -0.762)) (stroke (width 0.508) (type default)) (fill (type none)))'),
                           ("CP", '(rectangle (start -2.286 1.016) (end 2.286 0.508) (stroke (width 0.254) (type default)) (fill (type none))) (polyline (pts (xy -2.286 -0.762) (xy 2.286 -0.762)) (stroke (width 0.508) (type default)) (fill (type none))) (polyline (pts (xy -1.778 2.286) (xy -0.762 2.286)) (stroke (width 0.254) (type default)) (fill (type none))) (polyline (pts (xy -1.27 2.794) (xy -1.27 1.778)) (stroke (width 0.254) (type default)) (fill (type none)))')):
        largo = 1.27 if nombre == "R" else 3.048
        ps = pin("passive", 0, 3.81, 270, "~", 1, largo) + " " + pin("passive", 0, -3.81, 90, "~", 2, largo)
        libs.append(f'(symbol "NAVI:{nombre}" (pin_numbers hide) (pin_names (offset 0) hide) (exclude_from_sim no) (in_bom yes) (on_board yes) {prop("Reference", nombre if nombre != "CP" else "C", 2.54, 1.27)} {prop("Value", nombre, 2.54, -1.27)} {prop("Footprint", "", 0, 0, True)} {prop("Datasheet", "", 0, 0, True)} (symbol "{nombre}_0_1" {cuerpo}) (symbol "{nombre}_1_1" {ps}))')
    for nombre, cuerpo in (("Polyfuse", '(rectangle (start -1.016 2.54) (end 1.016 -2.54) (stroke (width 0.254) (type default)) (fill (type none))) (polyline (pts (xy -1.524 -2.032) (xy 1.524 2.032)) (stroke (width 0.254) (type default)) (fill (type none)))'),
                           ("D_TVS", '(polyline (pts (xy -1.27 -1.27) (xy 1.27 -1.27) (xy 0 1.27) (xy -1.27 -1.27)) (stroke (width 0.254) (type default)) (fill (type none))) (polyline (pts (xy -1.778 1.778) (xy -1.27 1.27) (xy 1.27 1.27) (xy 1.778 0.762)) (stroke (width 0.254) (type default)) (fill (type none)))'),
                           ("LED", '(polyline (pts (xy -1.27 1.27) (xy 1.27 1.27) (xy 0 -1.27) (xy -1.27 1.27)) (stroke (width 0.254) (type default)) (fill (type none))) (polyline (pts (xy -1.27 -1.27) (xy 1.27 -1.27)) (stroke (width 0.254) (type default)) (fill (type none))) (polyline (pts (xy 1.778 0) (xy 3.048 1.27)) (stroke (width 0.254) (type default)) (fill (type none)))')):
        ps = pin("passive", 0, 3.81, 270, "K" if nombre != "Polyfuse" else "~", 1, 2.54) + " " + pin("passive", 0, -3.81, 90, "A" if nombre != "Polyfuse" else "~", 2, 2.54)
        if nombre == "LED":
            ps = pin("passive", 0, -3.81, 90, "K", 1, 2.54) + " " + pin("passive", 0, 3.81, 270, "A", 2, 2.54)
        refp = {"Polyfuse": "F", "D_TVS": "D", "LED": "D"}[nombre]
        libs.append(f'(symbol "NAVI:{nombre}" (pin_numbers hide) (pin_names (offset 0) hide) (exclude_from_sim no) (in_bom yes) (on_board yes) {prop("Reference", refp, 2.54, 1.27)} {prop("Value", nombre, 2.54, -1.27)} {prop("Footprint", "", 0, 0, True)} {prop("Datasheet", "", 0, 0, True)} (symbol "{nombre}_0_1" {cuerpo}) (symbol "{nombre}_1_1" {ps}))')
    libs.append(f'(symbol "NAVI:TestPoint" (pin_numbers hide) (pin_names (offset 0.762) hide) (exclude_from_sim no) (in_bom yes) (on_board yes) {prop("Reference", "TP", 0, 5.842)} {prop("Value", "TestPoint", 0, 4.064)} {prop("Footprint", "", 0, 0, True)} {prop("Datasheet", "", 0, 0, True)} (symbol "TestPoint_0_1" (circle (center 0 3.302) (radius 0.762) (stroke (width 0) (type default)) (fill (type none)))) (symbol "TestPoint_1_1" {pin("passive", 0, 0, 90, "1", 1, 2.54)}))')
    up = []
    for k in range(7):
        y = round(7.62 - k * 2.54, 2)
        up.append(pin("input" if k + 1 not in (3, 6, 7) else ("power_in" if k + 1 == 7 else "output"), -12.7, y, 0, U2N[k + 1], k + 1))
        up.append(pin("power_in" if 14 - k == 14 else ("output" if 14 - k in (8, 11) else "input"), 12.7, y, 180, U2N[14 - k], 14 - k))
    libs.append(f'(symbol "NAVI:74AHCT125" (pin_names (offset 1.016)) (exclude_from_sim no) (in_bom yes) (on_board yes) {prop("Reference", "U", 0, 12.7)} {prop("Value", "74AHCT125", 0, -12.7)} {prop("Footprint", "NAVI:DIP-14_W7.62mm_Socket", 0, -15.24, True)} {prop("Datasheet", "", 0, 0, True)} (symbol "74AHCT125_0_1" (rectangle (start -10.16 10.16) (end 10.16 -10.16) (stroke (width 0.254) (type default)) (fill (type background)))) (symbol "74AHCT125_1_1" {" ".join(up)}))')
    libs.append(f'(symbol "NAVI:MountingHole_Pad" (pin_numbers hide) (pin_names (offset 1.016) hide) (exclude_from_sim yes) (in_bom no) (on_board yes) {prop("Reference", "H", 0, 6.35)} {prop("Value", "MountingHole_Pad", 0, 4.445)} {prop("Footprint", "", 0, 0, True)} {prop("Datasheet", "", 0, 0, True)} (symbol "MountingHole_Pad_0_1" (circle (center 0 1.27) (radius 1.27) (stroke (width 1.27) (type default)) (fill (type none)))) (symbol "MountingHole_Pad_1_1" {pin("input", 0, -2.54, 90, "1", 1, 2.54)}))')
    return "(lib_symbols " + " ".join(libs) + ")"

def sch():
    raiz = U()
    s = [f'(kicad_sch (version 20231120) (generator "eeschema") (generator_version "8.0") (uuid "{raiz}") (paper "A4")',
         '(title_block (title "NAVI - Placa base del lector v5") (date "2026-11-16") (rev "2.0") (company "Equipo N.A.V.I - Colegio Fiscomisional Salesiano Domingo Comin") (comment 1 "Lector Delta v5: XIAO ESP32S3 Sense, ST7789 2.0, PN532, VL53L0X, MAX98357A, anillo WS2812B"))',
         sym_lib()]
    g = lambda v: round(round(v / 1.27) * 1.27, 2)
    pos = {"U1": (g(127), g(96.52)), "J1": (g(205.74), g(66.04)), "J2": (g(205.74), g(101.6)), "J3": (g(205.74), g(129.54)),
           "J4": (g(60.96), g(149.86)), "J5": (g(60.96), g(68.58)), "R1": (g(101.6), g(149.86)), "R2": (g(167.64), g(149.86)),
           "R3": (g(177.8), g(149.86)), "C1": (g(83.82), g(149.86)), "C2": (g(236.22), g(66.04)), "C3": (g(236.22), g(101.6)),
           "C4": (g(149.86), g(66.04)), "H1": (g(236.22), g(149.86)), "H2": (g(246.38), g(149.86)), "H3": (g(256.54), g(149.86)),
           "U2": (g(83.82), g(111.76)), "R4": (g(254.0), g(30.48))}
    for i, r in enumerate(["F1", "D1", "C5", "C6", "C7", "D2", "TP1", "TP2", "TP3"]):
        pos[r] = (g(50.8 + i * 20.32), g(30.48))
    lib = {"xiao": "NAVI:XIAO_ESP32S3", "r": "NAVI:R", "c": "NAVI:C", "cp": "NAVI:CP", "h": "NAVI:MountingHole_Pad",
           "dip": "NAVI:74AHCT125", "ptc": "NAVI:Polyfuse", "d": "NAVI:D_TVS", "led": "NAVI:LED", "tp": "NAVI:TestPoint"}
    fpn = {"xiao": "NAVI:XIAO_ESP32S3_THT_2x7", "r": "NAVI:R_Axial_P7.62mm", "c": "NAVI:C_Disc_P5.00mm",
           "h": "NAVI:MountingHole_M2_Pad", "dip": "NAVI:DIP-14_W7.62mm_Socket", "ptc": "NAVI:Fuse_PTC_Radial_P5.00mm",
           "d": "NAVI:D_DO-15_P10.16mm_Horizontal", "led": "NAVI:LED_D3.0mm", "tp": "NAVI:TestPoint_THT_D2.0mm"}
    for p in PIEZAS:
        X, Y = pos[p["ref"]]
        t = p["tipo"]
        lid = lib.get(t) or f"NAVI:Conn_01x{p['n']:02d}"
        fp = fpn.get(t) or (f"NAVI:CP_Radial_D{p.get('d', 8.0):.1f}mm_P{p.get('p', 3.5):.2f}mm" if t == "cp" else f"NAVI:JST_XH_B{p['n']}B-XH-A_Vertical")
        if t in ("xiao", "dip"):
            pins = {n: ((-12.7, round(7.62 - (n - 1) * 2.54, 2)) if n <= 7 else (12.7, round(7.62 - (14 - n) * 2.54, 2))) for n in range(1, 15)}
            refo, valo = (0, -12.7), (0, 12.7)
        elif t == "xh":
            n = p["n"]
            pins = {i + 1: (-5.08, round(((n - 1) / 2 - i) * 2.54, 2)) for i in range(n)}
            top = (n - 1) / 2 * 2.54 + 1.27
            refo, valo = (0, -top - 2.54), (0, top + 2.54)
        elif t in ("h", "tp"):
            pins = {1: (0, -2.54)} if t == "h" else {1: (0, 0)}
            refo, valo = (2.54, -2.54), (2.54, 0)
        else:
            pins = {1: (0, -3.81), 2: (0, 3.81)} if t == "led" else {1: (0, 3.81), 2: (0, -3.81)}
            refo, valo = (2.54, -1.27), (2.54, 1.27)
        oc = ' (hide yes)'
        s.append(f'(symbol (lib_id "{lid}") (at {X} {Y} 0) (unit 1) (exclude_from_sim {"yes" if t == "h" else "no"}) (in_bom {"no" if t == "h" else "yes"}) (on_board yes) (dnp no) (uuid "{U()}") '
                 f'(property "Reference" "{p["ref"]}" (at {X + refo[0]} {Y + refo[1]} 0) (effects (font (size 1.27 1.27)))) '
                 f'(property "Value" "{p["valor"]}" (at {X + valo[0]} {Y + valo[1]} 0) (effects (font (size 1.27 1.27)))) '
                 f'(property "Footprint" "{fp}" (at {X} {Y} 0) (effects (font (size 1.27 1.27)){oc})) '
                 f'(property "Datasheet" "" (at {X} {Y} 0) (effects (font (size 1.27 1.27)){oc})) '
                 + " ".join(f'(pin "{n}" (uuid "{U()}"))' for n in pins) +
                 f' (instances (project "{NOMBRE}" (path "/{raiz}" (reference "{p["ref"]}") (unit 1)))))')
        for n, (px, py) in pins.items():
            net = p["pines"].get(n, "")
            cx, cy = round(X + px, 2), round(Y - py, 2)
            if not net:
                s.append(f'(no_connect (at {cx} {cy}) (uuid "{U()}"))')
                continue
            if t in ("xiao", "xh", "dip") and px != 0:
                d = -1 if px < 0 else 1
                ex, ey = round(cx + d * 5.08, 2), cy
                ang, just = (180, "right") if d < 0 else (0, "left")
            else:
                d = -1 if py >= 0 else 1
                ex, ey = cx, round(cy + d * 2.54, 2)
                ang, just = (90, "left") if d < 0 else (270, "right")
            s.append(f'(wire (pts (xy {cx} {cy}) (xy {ex} {ey})) (stroke (width 0) (type default)) (uuid "{U()}"))')
            s.append(f'(label "{net}" (at {ex} {ey} {ang}) (fields_autoplaced yes) (effects (font (size 1.27 1.27)) (justify {just} bottom)) (uuid "{U()}"))')
    notas = [("Alimentacion: USB-C de la XIAO. 5V para el anillo LED y el amplificador; 3V3 para pantalla, PN532 y VL53L0X.", 20.32, 185.42),
             ("RES de la pantalla va a 3V3. El LED de estado va encadenado a la salida DOUT del anillo.", 20.32, 190.5),
             ("PN532 en modo I2C: interruptor 1 en ON, 2 en OFF. GAIN y SD del MAX98357A sin conectar.", 20.32, 195.58)]
    for txt, x, y in notas:
        s.append(f'(text "{txt}" (exclude_from_sim no) (at {x} {y} 0) (effects (font (size 1.524 1.524)) (justify left bottom)) (uuid "{U()}"))')
    s.append('(sheet_instances (path "/" (page "1")))')
    s.append(")")
    return "\n".join(s)

def proyecto():
    clases = [{"name": "Default", "clearance": 0.2, "track_width": 0.3, "via_diameter": 0.7, "via_drill": 0.35,
               "microvia_diameter": 0.3, "microvia_drill": 0.1, "diff_pair_gap": 0.25, "diff_pair_via_gap": 0.25,
               "diff_pair_width": 0.2, "line_style": 0, "pcb_color": "rgba(0, 0, 0, 0.000)", "schematic_color": "rgba(0, 0, 0, 0.000)",
               "wire_width": 6, "bus_width": 12, "priority": 2147483647},
              {"name": "Potencia", "clearance": 0.25, "track_width": 0.8, "via_diameter": 0.9, "via_drill": 0.45,
               "microvia_diameter": 0.3, "microvia_drill": 0.1, "diff_pair_gap": 0.25, "diff_pair_via_gap": 0.25,
               "diff_pair_width": 0.2, "line_style": 0, "pcb_color": "rgba(0, 0, 0, 0.000)", "schematic_color": "rgba(0, 0, 0, 0.000)",
               "wire_width": 6, "bus_width": 12, "priority": 0}]
    return json.dumps({"board": {"design_settings": {"rules": {"min_clearance": 0.2, "min_track_width": 0.2, "min_via_diameter": 0.6,
                                                                "min_through_hole_diameter": 0.3, "min_copper_edge_clearance": 0.5}}},
                       "meta": {"filename": f"{NOMBRE}.kicad_pro", "version": 1},
                       "net_settings": {"classes": clases, "meta": {"version": 3},
                                        "netclass_patterns": [{"netclass": "Potencia", "pattern": "+5V"},
                                                              {"netclass": "Potencia", "pattern": "GND"},
                                                              {"netclass": "Potencia", "pattern": "+3V3"}]},
                       "schematic": {"legacy_lib_dir": "", "legacy_lib_list": []},
                       "sheets": [], "text_variables": {}}, indent=2)

def main(salida):
    os.makedirs(salida, exist_ok=True)
    open(os.path.join(salida, f"{NOMBRE}.kicad_pcb"), "w", encoding="utf-8").write(pcb())
    open(os.path.join(salida, f"{NOMBRE}.kicad_sch"), "w", encoding="utf-8").write(sch())
    open(os.path.join(salida, f"{NOMBRE}.kicad_pro"), "w", encoding="utf-8").write(proyecto())
    json.dump({p["ref"]: {"pads": {str(k): v for k, v in pads_de(p).items()}, "tipo": p["tipo"], "valor": p["valor"]} for p in PIEZAS},
              open(os.path.join(salida, "colocacion.json"), "w"), indent=1)

if __name__ == "__main__":
    main(sys.argv[1])
