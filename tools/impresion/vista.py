import glob, json, os, sys
import numpy as np, trimesh
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.collections import PolyCollection
OUT = sys.argv[1]
HEX = {"azul": "#1A58D6", "naranja": "#FA6A28", "blanco": "#E9EBEE", "plata": "#B9BEC6", "negro": "#2A2C31", "gris": "#7A7E86", "tpu": "#2B6BE0", "cafe": "#784E34", "verde": "#8CC48C"}
R = json.load(open(os.path.join(OUT, "camas.json")))
fig, axs = plt.subplots(2, 3, figsize=(18, 12.6), dpi=110)
for ax, r in zip(axs.ravel(), R):
    d = os.path.join(OUT, r["cama"])
    ax.add_patch(plt.Rectangle((0, 0), 256, 256, fc="#f5f6f8", ec="#9aa0a8", lw=1.5))
    for s in sorted(glob.glob(os.path.join(d, "*.stl")), key=lambda f: ("linea" in f, "aro" in f)):
        m = trimesh.load(s)
        c = os.path.basename(s).split("__")[1][:-4]
        n = m.face_normals[:, 2]
        tri = m.vertices[m.faces][:, :, :2]
        sh = np.clip(0.55 + 0.45 * np.abs(n), 0, 1)
        base = np.array(matplotlib.colors.to_rgb(HEX[c]))
        order = np.argsort(m.triangles_center[:, 2])
        cols = (base[None, :] * sh[:, None])[order]
        ax.add_collection(PolyCollection(tri[order], facecolors=cols, edgecolors="none", antialiased=False))
    ax.set_xlim(-4, 260); ax.set_ylim(-4, 260); ax.set_aspect("equal"); ax.axis("off")
    ax.set_title(f'{r["cama"].replace("_", " ")}\n' + " · ".join(f'E{i+1} {f}' for i, f in enumerate(r["filamentos"])), fontsize=12)
fig.suptitle("N.A.V.I v1.5 · camas para Flashforge Creator 5 Pro (256 × 256 mm)", fontsize=16, fontweight="bold")
plt.tight_layout(); plt.savefig(os.path.join(OUT, "camas_vista.png")); print("ok")
