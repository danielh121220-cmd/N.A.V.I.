import os
import subprocess

AQUI = os.path.dirname(os.path.abspath(__file__))
SRC = os.path.join(AQUI, "..", "..", "docs", "NAVI_pantalla_animaciones.mp4")
OUT = os.path.join(AQUI, "assets", "pantalla")
os.makedirs(OUT, exist_ok=True)
for nombre, ini, dur in (("i", 56.0, 7.9), ("f", 12.8, 3.6)):
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-ss", str(ini), "-t", str(dur), "-i", SRC,
                    "-vf", "crop=480:640:60:50,fps=30", "-q:v", "3", os.path.join(OUT, nombre + "_%03d.jpg")], check=True)
print("ok", len(os.listdir(OUT)))
