import sys, json, math
import numpy as np, trimesh
from shapely.geometry import Polygon
import os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import generar_placa_base as G
A = '/mnt/user-data/uploads/Escritorio/NAVI/hardware/cad/v5_delta_pro_plus/'
E = A + 'para_blender/estudio/'
Z0, Z1 = 5.5, 7.1
def caja(x1, x2, y1, y2, z1, z2):
    b = trimesh.creation.box(extents=[x2 - x1, y2 - y1, z2 - z1]); b.apply_translation([(x1 + x2) / 2, (y1 + y2) / 2, (z1 + z2) / 2]); return b
def cil(x, y, r, z1, z2):
    c = trimesh.creation.cylinder(radius=r, height=z2 - z1, sections=32); c.apply_translation([x, y, (z1 + z2) / 2]); return c
borde = G.redondear(G.borde_base(), 3.0)
placa = trimesh.creation.extrude_polygon(Polygon(borde), Z1 - Z0); placa.apply_translation([0, 0, Z0])
env = {"Placa PCB": placa}
for p in G.PIEZAS:
    pads = G.pads_de(p); xs = [v[0] for v in pads.values()]; ys = [v[1] for v in pads.values()]
    t = p["tipo"]; r = p["ref"]
    if t == "xiao":
        env["U1 tiras hembra"] = trimesh.util.concatenate([caja(x - 1.27, x + 1.27, min(ys) - 1.27, max(ys) + 1.27, Z1, Z1 + 8.5) for x in (min(xs), max(xs))])
    elif t == "xh":
        if p["dir"] in ("derecha", "izquierda"):
            env[r + " conector+enchufe"] = caja(min(xs) - 2.45, max(xs) + 2.45, ys[0] - 3.4, ys[0] + 2.35, Z1, Z1 + 9.8)
        else:
            env[r + " conector+enchufe"] = caja(xs[0] - 2.35, xs[0] + 3.4, min(ys) - 2.45, max(ys) + 2.45, Z1, Z1 + 9.8)
    elif t == "r":
        env[r] = caja(min(xs) - 1.3 if min(xs) != max(xs) else xs[0] - 1.3, max(xs) + 1.3, min(ys) - 1.3, max(ys) + 1.3, Z1, Z1 + 2.6)
    elif t == "c":
        env[r] = caja(min(xs) - 1.5, max(xs) + 1.5, min(ys) - 1.5, max(ys) + 1.5, Z1, Z1 + 6.5)
    elif t == "cp":
        alto = {8.0: 12.0, 6.3: 11.0, 5.0: 7.0}[p["d"]]
        env[r] = cil((xs[0] + xs[1]) / 2, (ys[0] + ys[1]) / 2, p["d"] / 2 + 0.2, Z1, Z1 + alto)
    elif t == "dip":
        env[r + " zocalo+chip"] = caja(min(xs) - 1.3, max(xs) + 1.3, min(ys) - 1.3, max(ys) + 1.3, Z1, Z1 + 8.5)
    elif t == "ptc":
        cx, cy = (xs[0] + xs[1]) / 2, (ys[0] + ys[1]) / 2
        env[r] = caja(cx - 1.6, cx + 1.6, cy - 4.0, cy + 4.0, Z1, Z1 + 12.0) if xs[0] == xs[1] else caja(cx - 4.0, cx + 4.0, cy - 1.6, cy + 1.6, Z1, Z1 + 12.0)
    elif t == "d":
        cx, cy = (xs[0] + xs[1]) / 2, (ys[0] + ys[1]) / 2
        env[r] = caja(cx - 1.9, cx + 1.9, min(ys) - 0.5, max(ys) + 0.5, Z1, Z1 + 3.8) if xs[0] == xs[1] else caja(min(xs) - 0.5, max(xs) + 0.5, cy - 1.9, cy + 1.9, Z1, Z1 + 3.8)
    elif t == "led":
        env[r] = cil((xs[0] + xs[1]) / 2, (ys[0] + ys[1]) / 2, 2.0, Z1, Z1 + 6.0)
    elif t == "tp":
        env[r] = cil(xs[0], ys[0], 1.3, Z1, Z1 + 5.0)
    elif t == "h":
        env[r + " cabeza M2"] = cil(xs[0], ys[0], 2.0, Z1, Z1 + 1.6)
    for n, (x, y) in pads.items():
        env.setdefault("Soldaduras abajo", []).append(cil(x, y, 0.9, Z0 - 1.2, Z0))
env["Soldaduras abajo"] = trimesh.util.concatenate(env["Soldaduras abajo"])
obst = {"Cuerpo Delta": trimesh.load(A + 'cuerpo_delta_frontal.stl'), "Tapa trasera": trimesh.load(A + 'tapa_trasera_panal.stl'),
        "Junta TPU": trimesh.load(A + 'junta_TPU_cuerpo_tapa.stl'), "Protector USB-C": trimesh.load(A + 'protector_cable_USBC_TPU.stl')}
for f, n in (("PN532_NFC", "PN532"), ("PN532_pines", "PN532 pines"), ("PN532_header", "PN532 header"), ("PN532_chip", "PN532 chip"),
             ("XIAO_ESP32S3_placa", "XIAO"), ("XIAO_Sense_expansion", "XIAO Sense"), ("Pantalla_2_0_PCB", "Pantalla PCB"), ("Pantalla_2_0_IPS", "Pantalla IPS"),
             ("Parlante_20mm", "Parlante"), ("VL53L0X", "VL53L0X"), ("Anillo_LED_WS2812B", "Anillo LED"), ("Camara_OV2640", "Camara")):
    obst[n] = trimesh.load(E + 'Electronica_referencia_' + f + '.stl')
obst["Guia de luz"] = trimesh.load(E + 'Guia_de_luz_de_estado_Guia_de_luz.stl')
def vol(a, b):
    try:
        i = trimesh.boolean.intersection([a, b], engine='manifold'); return i.volume if i is not None and not i.is_empty else 0.0
    except Exception as e:
        return -1
res = []
for ne, me in env.items():
    for no, mo in obst.items():
        if np.any(me.bounds[1] < mo.bounds[0] - 1) or np.any(mo.bounds[1] < me.bounds[0] - 1): continue
        v = vol(me, mo)
        if v > 0.001 or v < 0:
            res.append((ne, no, round(v, 3)))
        else:
            d = trimesh.proximity.closest_point(mo, me.sample(4000) if me.area > 0 else me.vertices)[1].min()
            if d < 1.0: res.append((ne, no, f"cerca {d:.2f} mm"))
for r in res: print(r)
xiao = obst["XIAO"].bounds; print("XIAO z", xiao[:, 2].round(2), "tope tiras", Z1 + 8.5)
print("tapa z max", obst["Tapa trasera"].bounds[1][2].round(2), "cuerpo z", obst["Cuerpo Delta"].bounds[:, 2].round(2))
