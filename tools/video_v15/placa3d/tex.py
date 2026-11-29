import json
import os
import sys

import numpy as np
from PIL import Image, ImageDraw

sys.path.insert(0, "/tmp/repo/tools/pcb")
import baquelita_placa as P
import baquelita_salidas as S

PX = 24
lista = P.piezas(); rs = P.rutas(); cont = P.borde()
cobre, rel, arte = S.todo_cobre(lista, rs, cont)
seri = S.serigrafia_geom(lista, cont)
b = cont.bounds
x0, y0, x1, y1 = b[0] - 1, b[1] - 1, b[2] + 1, b[3] + 1
W, H = int((x1 - x0) * PX), int((y1 - y0) * PX)


def px(x, y):
    return ((x - x0) * PX, (y1 - y) * PX)


def poly(d, g, col, hueco):
    for p in sorted(S.geoms(g), key=lambda q: -q.area):
        d.polygon([px(*c) for c in p.exterior.coords], fill=col)
        for h in p.interiors:
            d.polygon([px(*c) for c in h.coords], fill=hueco)


fen = (205, 160, 98)
top = Image.new("RGB", (W, H), fen)
d = ImageDraw.Draw(top)
poly(d, seri, (78, 46, 22), fen)
rng = np.random.default_rng(3)
a = np.asarray(top).astype(np.float32)
a += rng.normal(0, 3.0, a.shape[:2])[..., None]
Image.fromarray(np.clip(a, 0, 255).astype(np.uint8)).save("top.png")
fen2 = (198, 163, 112)
bot = Image.new("RGB", (W, H), fen2)
d = ImageDraw.Draw(bot)
poly(d, cobre, (206, 112, 58), fen2)
bot.save("bot.png")
mask = Image.new("L", (W, H), 0)
poly(ImageDraw.Draw(mask), cobre, 255, 0)
mask.save("cu_mask.png")
holes = [(x, y, t) for x, y, t in S.taladros(lista)]
pads = []
for pz in lista:
    for pd in pz["pads"]:
        pads.append({"ref": pz["ref"], "tipo": pz["tipo"], "x": pd["x"], "y": pd["y"], "nombre": pd["nombre"]})
json.dump({"outline": [list(c) for c in cont.exterior.coords], "holes": holes, "uv": [x0, y0, x1 - x0, y1 - y0],
           "parts": [{"ref": pz["ref"], "tipo": pz["tipo"], "pads": [[pd["x"], pd["y"]] for pd in pz["pads"]]} for pz in lista]},
          open("pcb.json", "w"))
print(W, H, len(holes))
