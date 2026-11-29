import sys, json, math
import numpy as np
sys_argv = sys.argv[:]
sys.argv = [sys.argv[0], "none"]
import navi_delta_v15 as N
sys.argv = sys_argv


def T(x, y, z):
    m = np.eye(4); m[:3, 3] = (x, y, z); return m


def Ry(a):
    a = math.radians(a); c, s = math.cos(a), math.sin(a)
    m = np.eye(4); m[0, 0] = c; m[0, 2] = s; m[2, 0] = -s; m[2, 2] = c; return m


MAP = np.array([[-1, 0, 0, 0], [0, 0, 1, 0], [0, 1, 0, 0], [0, 0, 0, 1]], float)
TREE = T(N.TREE_X, N.BASE_TOP, N.HUB_Z) @ Ry(N.TREE_YAW) @ MAP @ T(-125.0, 0.0, -8.0)
PEGS = {"izq_abajo": (92.5, -17.0, 108.5), "der_abajo": (157.5, -17.0, 108.5), "frente_abajo": (125.0, -46.0, 110.0),
        "izq_arriba": (92.5, -17.0, 173.5), "der_arriba": (157.5, -17.0, 173.5), "frente_arriba": (125.0, -46.0, 175.0)}
TOPS = {"llavero_delta": 34.8, "llavero_bloom": 31.2, "llavero_kuro": 31.2, "llavero_bean": 24.3, "llavero_nimbo": 28.9, "llavero_pebble": 39.6}
HANG = {"llavero_bloom": "izq_arriba", "llavero_nimbo": "frente_arriba",
        "llavero_bean": "izq_abajo", "llavero_kuro": "frente_abajo"}
LOW = {"llavero_pebble": -21.3, "llavero_delta": -15.6}


def Rx(a):
    a = math.radians(a); c, s = math.cos(a), math.sin(a)
    m = np.eye(4); m[1, 1] = c; m[1, 2] = -s; m[2, 1] = s; m[2, 2] = c; return m


def in_dish(name):
    yc = (TOPS[name] + LOW[name]) / 2
    return T(-100.0, N.BASE_TOP - 2.6 + 0.05, N.HUB_Z + 4.0) @ Rx(-90.0) @ T(0, -yc, 0)


def hang(name, peg, swing=0.0):
    tip = TREE @ np.array([*PEGS[peg], 1.0])
    loc = T(0, -TOPS[name] + 4.0, -2.4)
    return T(*tip[:3]) @ Ry(N.TREE_YAW) @ Ry(180.0 + swing) @ loc


def all_poses():
    out = {"arbol_de_mascotas_bayoneta": TREE}
    for n, p in HANG.items():
        out[n] = hang(n, p)
    out["llavero_pebble"] = in_dish("llavero_pebble")
    return out


if __name__ == "__main__":
    d = {k: [round(float(v), 5) for v in m.flatten()] for k, m in all_poses().items()}
    json.dump(d, open("mascotas_poses.json", "w"))
    for k, m in all_poses().items():
        print(k, np.round(m[:3, 3], 1))
