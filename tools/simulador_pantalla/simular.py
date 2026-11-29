import colorsys
import json
import math
import os
import random
import subprocess
import sys
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter

RAIZ = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..'))
SALIDA = sys.argv[1] if len(sys.argv) > 1 else os.path.join(os.path.dirname(__file__), 'salida')
FUENTES = os.path.join(RAIZ, 'tools', 'fuentes', 'inter') + os.sep
W, H = 320, 240
Q = 2
FPS = 30

FONDO_A = (248, 248, 251)
FONDO_B = (235, 235, 241)
TINTA = (28, 28, 30)
GRIS = (134, 134, 140)
CAJA = (229, 229, 234)
DELTA = (19, 130, 253)
AZUL = (0, 122, 255)
VERDE = (52, 199, 89)
NARANJA = (255, 149, 0)
ROJO = (255, 59, 48)
INDIGO = (88, 86, 214)
TEAL = (48, 176, 199)
ROSA = (255, 45, 85)
RUBOR = (255, 143, 163)
BLANCO = (255, 255, 255)
NEGRO = (0, 0, 0)
LUNA = (150, 160, 190)
DORADO = (255, 204, 0)
PALETA_MASCOTA = [(0, 122, 255), (52, 199, 89), (255, 149, 0), (255, 45, 85), (175, 82, 222), (48, 176, 199), (88, 86, 214), (255, 59, 48), (0, 199, 190), (162, 132, 94)]

BASES = ['ARRANQUE', 'CONECTANDO', 'ESPERA', 'PRESENCIA', 'REPOSO', 'SIN_LECTOR']

S = 1.4
OX, OY = 160.0, 94.0
U0, V0 = 50.0, 53.0
ORX, ORY = 50.0, 86.0
TA, TB, TC, TR = (50.0, 27.0), (76.0, 75.0), (24.0, 75.0), 11.0
OJO_I, OJO_D = (45.0, 64.0), (57.0, 64.0)
OJO_W, OJO_H = 8.0, 20.0
GLOW_C = (160.0, 94.0)
GLOW_R = 112.0

P_ABRE_I, P_ABRE_D, P_FELIZ_I, P_FELIZ_D, P_CERR_I, P_CERR_D, P_ESC, P_ENOJO, P_TRISTE_I, P_TRISTE_D, P_SONRISA, P_PUCHERO, P_BOCA_O, P_PLANA, P_RUBOR, NP = range(16)


def lim(v, a, b):
    return a if v < a else (b if v > b else v)


def suave(t):
    t = lim(t, 0, 1)
    return t * t * (3 - 2 * t)


def sale(t):
    t = lim(t, 0, 1)
    u = 1 - t
    return 1 - u * u * u


def mezcla(a, b, t):
    t = lim(t, 0, 1)
    return tuple(a[i] + (b[i] - a[i]) * t for i in range(3))


def acercar(x, obj, tau, dt):
    return x + (obj - x) * (1 - math.exp(-dt / tau))


def bezier(x1, y1, x2, y2, t):
    t = lim(t, 0, 1)
    s = t
    for _ in range(6):
        u = 1 - s
        x = 3 * u * u * s * x1 + 3 * u * s * s * x2 + s * s * s - t
        dx = 3 * u * u * x1 + 6 * u * s * (x2 - x1) + 3 * s * s * (1 - x2)
        if abs(dx) < 1e-5:
            break
        s = lim(s - x / dx, 0, 1)
    u = 1 - s
    return 3 * u * u * s * y1 + 3 * u * s * s * y2 + s * s * s


def resorte(t):
    return bezier(0.32, 1.25, 0.5, 1.0, t)


def cuadros(claves, t):
    if t <= claves[0][0]:
        return claves[0][1:]
    for i in range(1, len(claves)):
        if t <= claves[i][0]:
            a, b = claves[i - 1], claves[i]
            k = (t - a[0]) / (b[0] - a[0])
            k = k * k * (3 - 2 * k)
            return tuple(a[j] + (b[j] - a[j]) * k for j in range(1, len(a)))
    return claves[-1][1:]


HOP = [(0, 0, 1, 1), (0.3, 0, 1.08, 0.9), (0.55, -6.0, 0.95, 1.06), (1.0, 0, 1, 1)]
SQUISH = [(0, 0, 0.7, 0.7), (0.6, 0, 1.06, 0.96), (1.0, 0, 1, 1)]
SHAKE = [(0, 0), (0.1, -1), (0.2, 3), (0.3, -5), (0.4, 5), (0.5, -5), (0.6, 5), (0.7, -5), (0.8, 3), (0.9, -1), (1.0, 0)]


def sd_caja(x, y, bx, by, r):
    qx = np.abs(x) - bx + r
    qy = np.abs(y) - by + r
    return np.hypot(np.maximum(qx, 0), np.maximum(qy, 0)) + np.minimum(np.maximum(qx, qy), 0) - r


def sd_circulo(x, y, r):
    return np.hypot(x, y) - r


def sd_segmento(px, py, ax, ay, bx, by):
    pax, pay = px - ax, py - ay
    bax, bay = bx - ax, by - ay
    h = np.clip((pax * bax + pay * bay) / (bax * bax + bay * bay + 1e-6), 0, 1)
    return np.hypot(pax - bax * h, pay - bay * h)


def sd_arco(x, y, sa, ca, ra):
    x = np.abs(x)
    return np.where(ca * x > sa * y, np.hypot(x - sa * ra, y - ca * ra), np.abs(np.hypot(x, y) - ra))


def sd_elipse(x, y, rx, ry):
    return (np.hypot(x / rx, y / ry) - 1) * min(rx, ry)


def sd_tri(px, py, p0, p1, p2):
    e0 = (p1[0] - p0[0], p1[1] - p0[1])
    e1 = (p2[0] - p1[0], p2[1] - p1[1])
    e2 = (p0[0] - p2[0], p0[1] - p2[1])
    v0 = (px - p0[0], py - p0[1])
    v1 = (px - p1[0], py - p1[1])
    v2 = (px - p2[0], py - p2[1])

    def pq(v, e):
        h = np.clip((v[0] * e[0] + v[1] * e[1]) / (e[0] * e[0] + e[1] * e[1]), 0, 1)
        return (v[0] - e[0] * h, v[1] - e[1] * h)
    q0, q1, q2 = pq(v0, e0), pq(v1, e1), pq(v2, e2)
    s = 1.0 if e0[0] * e2[1] - e0[1] * e2[0] > 0 else -1.0
    d0 = q0[0] ** 2 + q0[1] ** 2
    d1 = q1[0] ** 2 + q1[1] ** 2
    d2 = q2[0] ** 2 + q2[1] ** 2
    c0 = s * (v0[0] * e0[1] - v0[1] * e0[0])
    c1 = s * (v1[0] * e1[1] - v1[1] * e1[0])
    c2 = s * (v2[0] * e2[1] - v2[1] * e2[0])
    d = np.minimum(np.minimum(d0, d1), d2)
    c = np.minimum(np.minimum(c0, c1), c2)
    return -np.sqrt(d) * np.sign(c)


def sd_estrella(x, y, r, n=4, m=2.4):
    an = math.pi / n
    en = math.pi / m
    acs = (math.cos(an), math.sin(an))
    ecs = (math.cos(en), math.sin(en))
    bn = np.mod(np.arctan2(x, y), 2 * an) - an
    ln = np.hypot(x, y)
    px = ln * np.cos(bn) - r * acs[0]
    py = ln * np.abs(np.sin(bn)) - r * acs[1]
    k = np.clip(-(px * ecs[0] + py * ecs[1]), 0, r * acs[1] / ecs[1])
    px = px + ecs[0] * k
    py = py + ecs[1] * k
    return np.hypot(px, py) * np.sign(px)


class Lienzo:
    def __init__(self):
        self.f17 = ImageFont.truetype(FUENTES + 'Inter-SemiBold.otf', 17 * Q)
        self.f22 = ImageFont.truetype(FUENTES + 'Inter-SemiBold.otf', 22 * Q)
        self.f30 = ImageFont.truetype(FUENTES + 'InterDisplay-Bold.otf', 30 * Q)
        self.fuentes = {17: self.f17, 22: self.f22, 30: self.f30}
        ys = (np.arange(H * Q) + 0.5) / Q
        xs = (np.arange(W * Q) + 0.5) / Q
        self.X, self.Y = np.meshgrid(xs, ys)
        t = np.clip(self.Y / (H - 1.0), 0, 1)[..., None]
        self.base = np.array(FONDO_A, dtype=np.float32) * (1 - t) + np.array(FONDO_B, dtype=np.float32) * t
        d = np.hypot(self.X - GLOW_C[0], self.Y - GLOW_C[1])
        f = np.clip(1 - d / GLOW_R, 0, 1)
        self.brillo = (f ** 1.8)[..., None].astype(np.float32)
        self.fondo = self.base.copy()
        self.dib = (-1, (0, 0, 0))
        self.textos = []

    def preparar_fondo(self, k, color):
        dc = sum(abs(color[i] - self.dib[1][i]) for i in range(3))
        if abs(k - self.dib[0]) > 0.003 or dc > 1.5:
            c = np.array(color, dtype=np.float32)
            self.fondo = self.base + (c - self.base) * (self.brillo * k)
            self.dib = (k, color)

    def nuevo(self):
        self.img = self.fondo.copy()
        self.textos = []

    def fondo_xy(self, x, y):
        ix = int(lim(x, 0, W - 0.01) * Q)
        iy = int(lim(y, 0, H - 0.01) * Q)
        return tuple(float(v) for v in self.fondo[iy, ix])

    def caja(self, x0, y0, x1, y1):
        ix0 = max(0, int(math.floor(x0 * Q)))
        iy0 = max(0, int(math.floor(y0 * Q)))
        ix1 = min(W * Q, int(math.ceil(x1 * Q)))
        iy1 = min(H * Q, int(math.ceil(y1 * Q)))
        if ix1 <= ix0 or iy1 <= iy0:
            return None
        return iy0, iy1, ix0, ix1

    def pintar(self, x0, y0, x1, y1, sdf, color, alfa=1.0, difuso=0.0):
        if alfa <= 0.002:
            return
        c = self.caja(x0, y0, x1, y1)
        if not c:
            return
        iy0, iy1, ix0, ix1 = c
        X = self.X[iy0:iy1, ix0:ix1]
        Y = self.Y[iy0:iy1, ix0:ix1]
        d = sdf(X, Y)
        if difuso > 0:
            a = np.clip(0.5 - d / difuso, 0, 1)
        else:
            a = np.clip(0.5 - d * Q, 0, 1)
        a = (a * alfa)[..., None]
        reg = self.img[iy0:iy1, ix0:ix1]
        reg += (np.array(color, dtype=np.float32) - reg) * a

    def texto(self, s, n, x, y, color, ancla='mm'):
        self.textos.append((s, n, x, y, color, ancla))

    def ancho(self, s, n):
        return self.fuentes[n].getlength(s) / Q

    def terminar(self, brillo=1.0):
        im = Image.fromarray(np.clip(self.img, 0, 255).astype(np.uint8))
        d = ImageDraw.Draw(im)
        for s, n, x, y, color, ancla in self.textos:
            d.text((x * Q, y * Q), s, font=self.fuentes[n], fill=tuple(int(lim(v, 0, 255)) for v in color), anchor=ancla)
        if brillo < 0.999:
            im = Image.eval(im, lambda v: int(v * brillo))
        return im


class Cara:
    def __init__(self, lz):
        self.lz = lz
        self.rnd = random.Random(11)
        self.par = [0.0] * NP
        self.obj = [0.0] * NP
        self.par[P_ABRE_I] = self.par[P_ABRE_D] = self.par[P_ESC] = 1.0
        self.inclina = 0.0
        self.inclina_v = 0.0
        self.inclina_obj = 0.0
        self.gx = self.gy = 0.0
        self.tx = self.ty = 0.0
        self.mirada_fija = None
        self.parp = -1.0
        self.prox_parp = 1.4
        self.doble = False
        self.prox_mirada = 1.0
        self.anim = None
        self.anim_t = 0.0
        self.bot_alfa = 0.0
        self.bot_esc = 1.0
        self.ins = 0.0
        self.ins_v = 0.0
        self.ins_obj = 0.0
        self.heroe = 0.0
        self.heroe_v = 0.0
        self.heroe_obj = 0.0
        self.glow_k = 0.0
        self.glow_obj = 0.0
        self.glow_col = DELTA
        self.glow_col_obj = DELTA
        self.chispas = []
        self.reloj = 0.0
        self.esc_t = 0.0
        self.prev_t = 9.0
        self.modo_base = 'ARRANQUE'
        self.esc = self.escena('ARRANQUE')
        self.prev = None
        self.red = 'BUSCANDO'
        self.cola = 0
        self.hora = '07:12'
        self.brillo = 0.0
        self.antojo_t = -1.0
        self.prox_antojo = 18.0
        self.antojo_tipo = 0
        self.luz = 'ARRANQUE'
        self.luz_t = 0.0
        self.entrar('ARRANQUE')

    def azar(self, a, b):
        return a + (b - a) * self.rnd.random()

    def escena(self, modo, titulo='', detalle='', chip='', codigo='', mascota=None, duracion=0):
        return dict(modo=modo, titulo=titulo, detalle=detalle, chip=chip, codigo=codigo, mascota=mascota, duracion=duracion)

    def luces(self, m):
        if m != self.luz:
            self.luz_t = 0.0
        self.luz = m

    def animo(self, a):
        o = [0.0] * NP
        o[P_ABRE_I] = o[P_ABRE_D] = o[P_ESC] = 1.0
        self.inclina_obj = 0.0
        self.mirada_fija = None
        if a == 'FELIZ':
            o[P_FELIZ_I] = o[P_FELIZ_D] = 1
            o[P_SONRISA] = 1
            o[P_RUBOR] = 0.85
        elif a == 'GUINO':
            o[P_FELIZ_D] = 1
            o[P_SONRISA] = 1
            o[P_RUBOR] = 0.85
        elif a == 'ENOJO':
            o[P_ABRE_I] = o[P_ABRE_D] = 0.62
            o[P_ENOJO] = 1
            o[P_PUCHERO] = 1
        elif a == 'TRISTE':
            o[P_ABRE_I] = o[P_ABRE_D] = 0.78
            o[P_TRISTE_I] = o[P_TRISTE_D] = 1
            o[P_PUCHERO] = 1
            self.mirada_fija = (0, 0.6)
        elif a == 'PREOCUPADO':
            o[P_TRISTE_I] = o[P_TRISTE_D] = 1
            o[P_PLANA] = 1
            self.mirada_fija = (0, 0.6)
        elif a == 'CONFUNDIDO':
            o[P_ABRE_I] = 0.6
            o[P_TRISTE_D] = 1
            o[P_PLANA] = 1
            self.inclina_obj = 7
        elif a == 'SORPRESA':
            o[P_ESC] = 1.18
            o[P_BOCA_O] = 1
        elif a == 'TIMIDO':
            o[P_CERR_I] = o[P_CERR_D] = 1
            o[P_RUBOR] = 0.85
            self.inclina_obj = -6
            self.mirada_fija = (-0.9, 0.3)
        elif a == 'DORMIDO':
            o[P_CERR_I] = o[P_CERR_D] = 1
        elif a == 'PENSANDO':
            o[P_ABRE_I] = 0.85
            self.mirada_fija = (0.7, -0.8)
        elif a == 'ENFOQUE':
            o[P_ABRE_I] = o[P_ABRE_D] = 0.82
            self.mirada_fija = (0, 0.9)
        self.obj = o
        self.animo_actual = a

    def animar(self, tipo):
        self.anim = tipo
        self.anim_t = 0.0

    def textos_base(self, m):
        e = self.esc
        if e['titulo'] or e['chip'] or e['detalle']:
            return
        if m == 'ARRANQUE':
            e['titulo'] = 'N.A.V.I'
        elif m == 'CONECTANDO':
            e['chip'] = 'Conectando al WiFi'
        elif m == 'ESPERA':
            e['titulo'] = 'Acerca tu llavero'
        elif m == 'PRESENCIA':
            e['titulo'] = '¡Hola!'
            e['detalle'] = 'Acerca tu llavero abajo'
        elif m == 'REPOSO':
            e['detalle'] = 'Acércate para despertarme'
        elif m == 'SIN_LECTOR':
            e['titulo'] = 'Lector sin respuesta'
            e['chip'] = 'Revisa los cables'
        elif m == 'LEYENDO':
            e['chip'] = 'Leyendo tu llavero'

    def entrar(self, m):
        self.esc_t = 0.0
        self.chispas = []
        self.ins_obj = 0.0
        self.heroe_obj = 0.0
        self.antojo_t = -1.0
        self.prox_antojo = self.azar(18, 30)
        self.textos_base(m)
        tabla = {
            'ARRANQUE': ('NEUTRO', DELTA, 0.30, 'ARRANQUE'),
            'CONECTANDO': ('NEUTRO', DELTA, 0.18, 'CONECTANDO'),
            'ESPERA': ('NEUTRO', DELTA, 0.30, 'ESPERA'),
            'PRESENCIA': ('SORPRESA', DELTA, 0.45, 'PRESENCIA'),
            'REPOSO': ('DORMIDO', DELTA, 0.0, 'REPOSO'),
            'SIN_LECTOR': ('TRISTE', GRIS, 0.30, 'ERROR'),
            'LEYENDO': ('ENFOQUE', DELTA, 0.42, 'LEYENDO'),
            'EXITO': ('FELIZ', VERDE, 0.55, 'EXITO'),
            'ATRASO': ('PREOCUPADO', NARANJA, 0.48, 'ATRASO'),
            'REVISION': ('PENSANDO', NARANJA, 0.42, 'ATRASO'),
            'REPETIDO': ('GUINO', AZUL, 0.45, 'REPETIDO'),
            'DESCONOCIDO': ('CONFUNDIDO', ROJO, 0.42, 'ERROR'),
            'SIN_RED': ('PENSANDO', INDIGO, 0.42, 'SIN_RED'),
            'ERROR': ('TRISTE', ROJO, 0.42, 'ERROR'),
            'GRABANDO': ('ENFOQUE', TEAL, 0.42, 'GRABANDO'),
            'GRABADO': ('FELIZ', VERDE, 0.52, 'EXITO'),
            'NACIO': ('FELIZ', ROSA, 0.55, 'FIESTA'),
            'EMERGENCIA': ('NEUTRO', ROJO, 0.50, 'ERROR'),
        }
        a, col, k, luz = tabla[m]
        self.animo(a)
        self.glow_col_obj = col
        self.glow_obj = k
        self.luces(luz)
        if m == 'ARRANQUE':
            self.bot_alfa = 0.0
            self.anim = None
        if m in ('EXITO', 'REPETIDO', 'GRABADO', 'NACIO', 'PRESENCIA'):
            self.animar('HOP')
        if m in ('DESCONOCIDO', 'ERROR'):
            self.animar('SHAKE')
        if m in ('EXITO', 'GRABADO', 'NACIO', 'REPETIDO', 'ATRASO', 'DESCONOCIDO', 'ERROR', 'EMERGENCIA'):
            self.glow_k = max(self.glow_k, 0.0)
            self.golpe = 0.25
        else:
            self.golpe = 0.0

    def mostrar(self, e):
        self.prev = self.esc
        self.prev_t = 0.0
        self.esc = e
        self.entrar(e['modo'])

    def actualizar(self, dt):
        self.reloj += dt
        self.esc_t += dt
        self.prev_t += dt
        self.luz_t += dt
        t = self.esc_t
        m = self.esc['modo']
        if m in BASES and m != self.modo_base and not (m == 'ARRANQUE' and t < 2.4):
            self.mostrar(self.escena(self.modo_base))
            m, t = self.modo_base, 0.0
        elif m not in BASES and self.esc['duracion'] and t * 1000 > self.esc['duracion']:
            self.mostrar(self.escena(self.modo_base))
            m, t = self.modo_base, 0.0
        vis = 1.0
        if m == 'ARRANQUE':
            vis = 1.0 if t > 0.15 else 0.0
            if 0.15 <= t < 0.15 + dt * 1.5:
                self.animar('SQUISH')
            if 1.25 <= t < 1.25 + dt * 1.5:
                self.parp = 0.0
        if m == 'PRESENCIA':
            if t > 0.5 and self.animo_actual == 'SORPRESA':
                self.animo('FELIZ')
            if t > 2.4 and self.animo_actual == 'FELIZ':
                self.animo('NEUTRO')
                self.mirada_fija = (0, -0.2)
        if m == 'CONECTANDO':
            self.mirada_fija = (math.sin(t * 1.3) * 0.8, 0.1)
        if m == 'NACIO' and self.esc['mascota'] is not None:
            if t > 0.65:
                vis = 0.0
                if self.heroe_obj == 0:
                    self.heroe_obj = 1.0
                    for i in range(9):
                        a = i * 2 * math.pi / 9 + self.azar(-0.2, 0.2)
                        v = self.azar(70, 120)
                        self.chispas.append(dict(x=160, y=86, vx=math.cos(a) * v * 0.8, vy=math.sin(a) * v * 0.8, vida=self.azar(0.8, 1.1), max=1.0, tam=self.azar(4, 7.5), oro=self.rnd.random() < 0.5))
        if m == 'EMERGENCIA':
            vis = 0.0
            self.heroe_obj = 1.0
        if m in ('EXITO', 'ATRASO', 'REVISION') and self.esc['mascota'] is not None and t > 0.55:
            self.ins_obj = 1.0
        if m == 'ESPERA':
            if self.antojo_t < 0 and t > self.prox_antojo:
                self.antojo_t = 0.0
                f = getattr(self, 'antojo_forzado', None)
                self.antojo_tipo = f if f is not None else self.rnd.randrange(3)
                self.antojo_forzado = None
                if self.antojo_tipo == 0:
                    self.animo('NEUTRO')
                    self.mirada_fija = (0, 0.95)
                elif self.antojo_tipo == 1:
                    self.animo('GUINO')
                    self.animar('HOP')
                else:
                    self.animo('PENSANDO')
            if self.antojo_t >= 0:
                self.antojo_t += dt
                if self.antojo_t > (1.3 if self.antojo_tipo != 2 else 1.8):
                    self.antojo_t = -1.0
                    self.prox_antojo = t + self.azar(18, 30)
                    self.animo('NEUTRO')
        self.bot_alfa = acercar(self.bot_alfa, vis, 0.10, dt)
        self.bot_esc = acercar(self.bot_esc, 1.0 if vis > 0.5 else 0.86, 0.12, dt)
        for i in range(NP):
            self.par[i] = acercar(self.par[i], self.obj[i], 0.085, dt)
        a = 200 * (self.inclina_obj - self.inclina) - 20 * self.inclina_v
        self.inclina_v += a * dt
        self.inclina += self.inclina_v * dt
        a = 260 * (self.ins_obj - self.ins) - 22 * self.ins_v
        self.ins_v += a * dt
        self.ins += self.ins_v * dt
        a = 220 * (self.heroe_obj - self.heroe) - 20 * self.heroe_v
        self.heroe_v += a * dt
        self.heroe += self.heroe_v * dt
        if self.mirada_fija is not None:
            self.tx, self.ty = self.mirada_fija
        elif m in ('ESPERA', 'ARRANQUE'):
            if self.reloj > self.prox_mirada:
                self.prox_mirada = self.reloj + self.azar(1.4, 4.0)
                if self.rnd.random() < 0.45:
                    self.tx, self.ty = 0.0, 0.0
                else:
                    self.tx, self.ty = self.azar(-0.8, 0.8), self.azar(-0.5, 0.5)
        else:
            self.tx, self.ty = 0.0, 0.0
        self.gx = acercar(self.gx, self.tx, 0.095, dt)
        self.gy = acercar(self.gy, self.ty, 0.095, dt)
        puede = self.animo_actual not in ('FELIZ', 'TIMIDO', 'DORMIDO')
        if self.parp < 0 and self.reloj > self.prox_parp and puede:
            self.parp = 0.0
        if self.parp >= 0:
            self.parp += dt
            if self.parp > 0.28:
                self.parp = -1.0
                if not self.doble and self.rnd.random() < 0.18:
                    self.doble = True
                    self.prox_parp = self.reloj + 0.1
                else:
                    self.doble = False
                    self.prox_parp = self.reloj + self.azar(2.2, 5.6)
        if self.anim:
            self.anim_t += dt
            dur = {'HOP': 0.5, 'SQUISH': 0.42, 'SHAKE': 0.42}[self.anim]
            if self.anim_t > dur:
                self.anim = None
        self.golpe = max(0.0, self.golpe - dt * 0.6)
        self.glow_k = acercar(self.glow_k, self.glow_obj + self.golpe, 0.22, dt)
        self.glow_col = mezcla(self.glow_col, self.glow_col_obj, 1 - math.exp(-dt / 0.18))
        vivos = []
        for c in self.chispas:
            c['vida'] -= dt
            if c['vida'] <= 0:
                continue
            c['vx'] *= 1 - 3.0 * dt
            c['vy'] *= 1 - 3.0 * dt
            c['x'] += c['vx'] * dt
            c['y'] += c['vy'] * dt
            vivos.append(c)
        self.chispas = vivos
        obj_br = 22 if m == 'REPOSO' else 255
        self.brillo += (obj_br - self.brillo) * lim(dt * (6 if obj_br > self.brillo else 1.5), 0, 1)

    def parpadeo(self):
        if self.parp < 0:
            return 0.0
        t = self.parp
        if t < 0.08:
            return (t / 0.08) ** 2
        if t < 0.14:
            return 1.0
        return 1 - sale((t - 0.14) / 0.14)

    def cuerpo(self):
        dy, sx, sy, shx = 0.0, 1.0, 1.0, 0.0
        if self.anim == 'HOP':
            dy, sx, sy = cuadros(HOP, resorte(self.anim_t / 0.5))
        elif self.anim == 'SQUISH':
            dy, sx, sy = cuadros(SQUISH, resorte(self.anim_t / 0.42))
        elif self.anim == 'SHAKE':
            shx = cuadros(SHAKE, bezier(0.36, 0.07, 0.19, 0.97, self.anim_t / 0.42))[0]
        if self.animo_actual == 'DORMIDO':
            b = 0.5 - 0.5 * math.cos(self.reloj * 2 * math.pi / 3.2)
            sx *= 1 + 0.03 * b
            sy *= 1 - 0.03 * b
        else:
            b = 0.5 - 0.5 * math.cos(self.reloj * 2 * math.pi / 4.2)
            sx *= 1 + 0.008 * b
            sy *= 1 - 0.008 * b
        return dy, sx, sy, shx

    def dibujar_bot(self):
        a_bot = self.bot_alfa
        if a_bot < 0.01:
            return
        lz = self.lz
        dy, sx, sy, shx = self.cuerpo()
        s = S * self.bot_esc
        ang = math.radians(self.inclina)
        ca, sa = math.cos(-ang), math.sin(-ang)
        c = lz.caja(92, 14, 228, 158)
        iy0, iy1, ix0, ix1 = c
        X = lz.X[iy0:iy1, ix0:ix1]
        Y = lz.Y[iy0:iy1, ix0:ix1]
        u = U0 + (X - OX) / s
        v = V0 + (Y - OY) / s
        qx = u - ORX - shx
        qy = v - ORY - dy
        rx = (qx * ca - qy * sa) / sx
        ry = (qx * sa + qy * ca) / sy
        bu = rx + ORX
        bv = ry + ORY
        ppu = s * min(sx, sy) * Q
        cov = np.clip(0.5 - (sd_tri(bu, bv, TA, TB, TC) - TR) * ppu, 0, 1)
        col = np.empty(X.shape + (3,), dtype=np.float32)
        col[:] = DELTA
        fu = bu - self.gx * 5
        fv = bv - self.gy * 3.6
        p = self.par

        def capa(d, color, alfa=1.0):
            k = (np.clip(0.5 - d * ppu, 0, 1) * alfa)[..., None]
            col[:] = col + (np.array(color, dtype=np.float32) - col) * k

        if p[P_RUBOR] > 0.01:
            capa(sd_elipse(fu - 37.8, fv - 75, 4.4, 2.56), RUBOR, p[P_RUBOR])
            capa(sd_elipse(fu - 64.2, fv - 75, 4.4, 2.56), RUBOR, p[P_RUBOR])
        b = self.parpadeo()
        for lado, (ex, ey) in (('i', OJO_I), ('d', OJO_D)):
            abre = p[P_ABRE_I if lado == 'i' else P_ABRE_D] * (1 - 0.92 * b)
            feliz = p[P_FELIZ_I if lado == 'i' else P_FELIZ_D]
            cerr = p[P_CERR_I if lado == 'i' else P_CERR_D]
            e = p[P_ESC]
            x = fu - ex
            y = fv - ey
            hw = OJO_W * 0.5 * e
            hh = max(OJO_H * 0.5 * e * abre * (1 - 0.6 * feliz) * (1 - 0.7 * cerr), 0.35)
            d = sd_caja(x, y, hw, hh, min(hw, hh))
            if feliz > 0.002:
                dh = sd_arco(x, -(y - 2.5 * e), 1.0, 0.0, 5.0 * e) - 1.5 * e
                d = d + (dh - d) * feliz
            if cerr > 0.002:
                dc = sd_arco(x, y + 4.43 * e, 0.749, 0.663, 6.68 * e) - 1.5 * e
                d = d + (dc - d) * cerr
            capa(d, BLANCO)
            dr = 1.0 if lado == 'i' else -1.0
            bw = OJO_W * 0.62
            by = -OJO_H * 0.5 * abre - 3.4
            if p[P_ENOJO] > 0.01:
                capa(sd_segmento(x, y, -bw * dr, by - 1.3, bw * 0.8 * dr, by + 1.5) - 1.1, BLANCO, p[P_ENOJO])
            tr = p[P_TRISTE_I if lado == 'i' else P_TRISTE_D]
            if tr > 0.01:
                capa(sd_segmento(x, y, -bw * dr, by + 1.5, bw * 0.8 * dr, by - 1.2) - 1.1, BLANCO, tr)
        mx, my = 51.0, 78.5
        pesos = [p[P_SONRISA], p[P_PUCHERO], p[P_BOCA_O], p[P_PLANA]]
        total = sum(pesos)
        if total > 0.01:
            ds = [
                sd_arco(fu - mx, fv - (my + 2.25 - 6.68), 0.7485, 0.663, 6.68) - 1.2,
                sd_arco(fu - mx, -(fv - (my + 0.5 + 6.06)), 0.7426, 0.6697, 6.06) - 1.2,
                sd_elipse(fu - mx, fv - (my + 1), 2.6, 3.2),
                sd_segmento(fu, fv, mx - 4, my + 1, mx + 4, my + 1) - 1.2,
            ]
            d = sum(w * di for w, di in zip(pesos, ds) if w > 0.001) / total
            capa(d, BLANCO, min(1.0, total))
        k = (cov * a_bot)[..., None]
        reg = lz.img[iy0:iy1, ix0:ix1]
        reg += (col - reg) * k

    def dibujar_sombra(self):
        if self.bot_alfa < 0.01:
            return
        dy, sx, sy, shx = self.cuerpo()
        alto = -dy
        rx = 38 * sx * self.bot_esc * (1 - alto * 0.025)
        ry = 4.0
        cx = OX + shx * S
        cy = 145.0
        al = 0.11 * self.bot_alfa * (1 - alto * 0.05)
        self.lz.pintar(cx - rx - 12, cy - 14, cx + rx + 12, cy + 14, lambda X, Y: sd_elipse(X - cx, Y - cy, rx, ry), NEGRO, al, difuso=6.0)

    def color_mascota(self, i):
        return PALETA_MASCOTA[i % len(PALETA_MASCOTA)]

    def dibujar_insignia(self, cx, cy, lado, escala, alfa, idx, bmp):
        if escala < 0.02 or alfa < 0.01:
            return
        lz = self.lz
        L = lado * escala
        h = L / 2
        r = L * 0.225
        lz.pintar(cx - h - 16, cy - h - 10, cx + h + 16, cy + h + 22, lambda X, Y: sd_caja(X - cx, Y - (cy + L * 0.07), h, h, r), NEGRO, 0.16 * alfa, difuso=L * 0.14)
        c = lz.caja(cx - h - 1, cy - h - 1, cx + h + 1, cy + h + 1)
        if not c:
            return
        iy0, iy1, ix0, ix1 = c
        X = lz.X[iy0:iy1, ix0:ix1]
        Y = lz.Y[iy0:iy1, ix0:ix1]
        cov = np.clip(0.5 - sd_caja(X - cx, Y - cy, h, h, r) * Q, 0, 1)
        col = np.empty(X.shape + (3,), dtype=np.float32)
        col[:] = self.color_mascota(idx)
        if bmp:
            p = L / 38.0
            gx = np.floor((X - (cx - 16 * p)) / p).astype(int)
            gy = np.floor((Y - (cy - 16 * p)) / p).astype(int)
            dentro = (gx >= 0) & (gx < 32) & (gy >= 0) & (gy < 32)
            gxc = np.clip(gx, 0, 31)
            gyc = np.clip(gy, 0, 31)
            arr = np.frombuffer(bytes(bmp), dtype=np.uint8)
            bits = (arr[gyc * 4 + gxc // 8] >> (7 - (gxc % 8))) & 1
            fx = X - (cx - 16 * p) - gxc * p - p / 2
            fy = Y - (cy - 16 * p) - gyc * p - p / 2
            hp = p * 0.5 - (0.32 if p >= 2.5 else 0.0)
            dd = sd_caja(fx, fy, hp, hp, p * 0.2 if p >= 2.5 else 0.0)
            k = np.clip(0.5 - dd * Q, 0, 1) * (dentro & (bits == 1))
            col[:] = col + (np.array(BLANCO, dtype=np.float32) - col) * (k * 0.97)[..., None]
        reg = lz.img[iy0:iy1, ix0:ix1]
        reg += (col - reg) * (cov * alfa)[..., None]

    def dibujar_cruz(self, cx, cy, lado, escala):
        if escala < 0.02:
            return
        lz = self.lz
        L = lado * escala * (1 + 0.03 * math.sin(self.reloj * 2 * math.pi / 1.6))
        h = L / 2
        r = L * 0.225
        lz.pintar(cx - h - 16, cy - h - 10, cx + h + 16, cy + h + 22, lambda X, Y: sd_caja(X - cx, Y - (cy + L * 0.07), h, h, r), NEGRO, 0.16, difuso=L * 0.14)
        lz.pintar(cx - h - 1, cy - h - 1, cx + h + 1, cy + h + 1, lambda X, Y: sd_caja(X - cx, Y - cy, h, h, r), ROJO)
        a, b = L * 0.11, L * 0.31
        lz.pintar(cx - b - 1, cy - b - 1, cx + b + 1, cy + b + 1, lambda X, Y: np.minimum(sd_caja(X - cx, Y - cy, a, b, L * 0.04), sd_caja(X - cx, Y - cy, b, a, L * 0.04)), BLANCO)

    def glifo(self, tipo, cx, cy, color, alfa, prog):
        lz = self.lz
        R = 9.0 * (0.6 + 0.4 * sale(alfa))
        if tipo == 'GIRO':
            cabeza = int(self.reloj * 10) % 8
            for i in range(8):
                a = i * math.pi / 4
                k = 0.22 + 0.78 * (1 - ((cabeza - i) % 8) / 8.0)
                x0, y0 = cx + math.sin(a) * R * 0.45, cy - math.cos(a) * R * 0.45
                x1, y1 = cx + math.sin(a) * R * 0.95, cy - math.cos(a) * R * 0.95
                lz.pintar(min(x0, x1) - 3, min(y0, y1) - 3, max(x0, x1) + 3, max(y0, y1) + 3, lambda X, Y, x0=x0, y0=y0, x1=x1, y1=y1: sd_segmento(X, Y, x0, y0, x1, y1) - R * 0.1, GRIS, alfa * k)
            return
        if tipo == 'NUBE':
            def nube(X, Y):
                d = np.minimum(sd_circulo(X - (cx - 0.38 * R), Y - (cy + 0.12 * R), 0.42 * R), sd_circulo(X - (cx + 0.08 * R), Y - (cy - 0.12 * R), 0.56 * R))
                d = np.minimum(d, sd_circulo(X - (cx + 0.52 * R), Y - (cy + 0.16 * R), 0.36 * R))
                return np.minimum(d, sd_caja(X - (cx + 0.06 * R), Y - (cy + 0.34 * R), 0.62 * R, 0.2 * R, 0.18 * R))
            lz.pintar(cx - R - 2, cy - R - 2, cx + R + 2, cy + R + 2, nube, color, alfa)
            fx = lz.fondo_xy(cx, cy)
            lz.pintar(cx - R - 2, cy - R - 2, cx + R + 2, cy + R + 2, lambda X, Y: sd_segmento(X, Y, cx - 0.72 * R, cy - 0.72 * R, cx + 0.72 * R, cy + 0.72 * R) - 0.26 * R, fx, alfa)
            lz.pintar(cx - R - 2, cy - R - 2, cx + R + 2, cy + R + 2, lambda X, Y: sd_segmento(X, Y, cx - 0.72 * R, cy - 0.72 * R, cx + 0.72 * R, cy + 0.72 * R) - 0.11 * R, color, alfa)
            return
        lz.pintar(cx - R - 2, cy - R - 2, cx + R + 2, cy + R + 2, lambda X, Y: sd_circulo(X - cx, Y - cy, R), color, alfa)
        w = 0.1 * R
        if tipo == 'CHECK':
            pts = [(-0.42, 0.02), (-0.12, 0.32), (0.42, -0.28)]
            l1 = math.hypot(0.3, 0.3)
            l2 = math.hypot(0.54, 0.6)
            p = lim(prog, 0, 1) * (l1 + l2)
            segs = []
            if p > 0:
                k = min(p / l1, 1)
                segs.append((pts[0], (pts[0][0] + (pts[1][0] - pts[0][0]) * k, pts[0][1] + (pts[1][1] - pts[0][1]) * k)))
            if p > l1:
                k = min((p - l1) / l2, 1)
                segs.append((pts[1], (pts[1][0] + (pts[2][0] - pts[1][0]) * k, pts[1][1] + (pts[2][1] - pts[1][1]) * k)))
            for a, b in segs:
                lz.pintar(cx - R, cy - R, cx + R, cy + R, lambda X, Y, a=a, b=b: sd_segmento(X, Y, cx + a[0] * R, cy + a[1] * R, cx + b[0] * R, cy + b[1] * R) - w, BLANCO, alfa)
        elif tipo == 'RELOJ':
            lz.pintar(cx - R, cy - R, cx + R, cy + R, lambda X, Y: np.minimum(sd_segmento(X, Y, cx, cy, cx, cy - 0.52 * R), sd_segmento(X, Y, cx, cy, cx + 0.36 * R, cy + 0.14 * R)) - w * 0.9, BLANCO, alfa)
        elif tipo == 'EXCLAM':
            lz.pintar(cx - R, cy - R, cx + R, cy + R, lambda X, Y: np.minimum(sd_segmento(X, Y, cx, cy - 0.5 * R, cx, cy + 0.1 * R) - w, sd_circulo(X - cx, Y - (cy + 0.44 * R), 0.12 * R)), BLANCO, alfa)
        elif tipo == 'X':
            lz.pintar(cx - R, cy - R, cx + R, cy + R, lambda X, Y: np.minimum(sd_segmento(X, Y, cx - 0.32 * R, cy - 0.32 * R, cx + 0.32 * R, cy + 0.32 * R), sd_segmento(X, Y, cx - 0.32 * R, cy + 0.32 * R, cx + 0.32 * R, cy - 0.32 * R)) - w, BLANCO, alfa)
        elif tipo == 'PREGUNTA':
            lz.texto('?', 17, cx, cy, mezcla(color, BLANCO, alfa))

    def estilo(self, m):
        return {
            'EXITO': ('CHECK', VERDE), 'GRABADO': ('CHECK', VERDE), 'REPETIDO': ('CHECK', AZUL),
            'ATRASO': ('RELOJ', NARANJA), 'REVISION': ('EXCLAM', NARANJA), 'SIN_LECTOR': ('EXCLAM', NARANJA),
            'DESCONOCIDO': ('PREGUNTA', ROJO), 'ERROR': ('X', ROJO), 'EMERGENCIA': ('EXCLAM', ROJO),
            'SIN_RED': ('NUBE', INDIGO), 'GRABANDO': ('GIRO', TEAL), 'LEYENDO': ('GIRO', GRIS), 'CONECTANDO': ('GIRO', GRIS),
        }.get(m, (None, GRIS))

    def texto(self, s, n, x, y, color, k, dy=0.0):
        if not s or k <= 0.003:
            return
        lz = self.lz
        if n == 30 and lz.ancho(s, 30) > 290:
            n = 22
        if n == 22 and lz.ancho(s, 22) > 296:
            n = 17
        if lz.ancho(s, n) > 300:
            while s and lz.ancho(s + '…', n) > 300:
                s = s[:-1]
            s = s + '…'
        yy = y + dy
        lz.texto(s, n, x, yy, mezcla(lz.fondo_xy(x, yy), color, k))

    def bloque(self, e, t, salida, espera=0.0):
        if salida is None:
            ent = lambda d: sale((t - d - espera) / 0.32)
            mov = lambda d: (1 - sale((t - d - espera) / 0.32)) * 10
        else:
            ent = lambda d: 1 - sale(salida / 0.14)
            mov = lambda d: -6 * sale(salida / 0.14)
        m = e['modo']
        if m == 'ARRANQUE':
            self.texto('N.A.V.I', 30, 160, 172, TINTA, ent(0.7), mov(0.7))
            k = ent(0.95)
            if k > 0.003:
                lz = self.lz
                w1 = lz.ancho('Toca. ', 22)
                w2 = lz.ancho('Listo.', 22)
                x0 = 160 - (w1 + w2) / 2
                yy = 200 + mov(0.95)
                lz.texto('Toca. ', 22, x0, yy, mezcla(lz.fondo_xy(160, yy), TINTA, k), 'lm')
                lz.texto('Listo.', 22, x0 + w1, yy, mezcla(lz.fondo_xy(160, yy), DELTA, k), 'lm')
            return
        hT, hC, hD = bool(e['titulo']), bool(e['chip']), bool(e['detalle'])
        if e['codigo']:
            self.texto(e['titulo'], 30, 160, 158, TINTA, ent(0.06), mov(0.06))
            self.texto('Código de la app', 17, 160, 181, GRIS, ent(0.14), mov(0.14))
            cod = e['codigo'][:6]
            n = len(cod)
            bw, bh, gap = 28.0, 34.0, 6.0
            x0 = 160 - (n * bw + (n - 1) * gap) / 2
            for i, ch in enumerate(cod):
                k = ent(0.22 + i * 0.05)
                if k <= 0.003:
                    continue
                bx = x0 + i * (bw + gap)
                yy = 193 + mov(0.22 + i * 0.05)
                self.lz.pintar(bx - 1, yy - 1, bx + bw + 1, yy + bh + 1, lambda X, Y, bx=bx, yy=yy: sd_caja(X - (bx + bw / 2), Y - (yy + bh / 2), bw / 2, bh / 2, 8), CAJA, k)
                self.lz.texto(ch, 30, bx + bw / 2, yy + bh / 2, mezcla(CAJA, TINTA, k))
            return
        ola = m in ('ESPERA', 'PRESENCIA')
        if ola:
            yT, yC, yD = (178, 0, 0) if m == 'ESPERA' else (170, 0, 195)
        elif hT and hC and hD:
            yT, yC, yD = 168, 194, 216
        elif hT and (hC or hD):
            yT, yC, yD = 174, 202, 202
        elif hC and hD:
            yT, yC, yD = 0, 182, 206
        elif hT:
            yT, yC, yD = 182, 0, 0
        elif hC:
            yT, yC, yD = 0, 188, 0
        else:
            yT, yC, yD = 0, 0, 194
        self.texto(e['titulo'], 30, 160, yT, TINTA, ent(0.06), mov(0.06))
        if hC:
            tipo, color = self.estilo(m)
            k = ent(0.12)
            lz = self.lz
            s = e['chip']
            n = 17
            tw = lz.ancho(s, n)
            gw = 18 + 7 if tipo else 0
            if tw + gw > 296:
                while s and lz.ancho(s + '…', n) + gw > 296:
                    s = s[:-1]
                s += '…'
                tw = lz.ancho(s, n)
            x0 = 160 - (tw + gw) / 2
            yy = yC + mov(0.12)
            tc = GRIS if tipo == 'GIRO' else color
            if tipo:
                self.glifo(tipo, x0 + 9, yy, color, k, (t - 0.3 - espera) / 0.38 if salida is None else 1.0)
            lz.texto(s, n, x0 + gw, yy, mezcla(lz.fondo_xy(160, yy), tc, k), 'lm')
        if hD:
            self.texto(e['detalle'], 17, 160, yD, GRIS, ent(0.18), mov(0.18))
        if ola and salida is None:
            k = ent(0.3)
            for i in range(3):
                f = max(0.0, math.sin(self.reloj * 2 * math.pi * 0.7 - i * 0.75))
                a = (0.22 + 0.78 * f * f) * k
                r = 6 + i * 5.5
                yo = 204.0 if m == 'ESPERA' else 212.0
                self.lz.pintar(160 - r - 3, yo - 3, 160 + r + 3, yo + r + 3, lambda X, Y, r=r, yo=yo: sd_arco(X - 160, Y - yo, 0.766, 0.643, r) - 1.25, DELTA, a)

    def barra(self):
        lz = self.lz
        lz.texto(self.hora, 17, 18, 14, TINTA, 'lm')
        cx, cy = 302.0, 19.0
        estado = self.red
        for i, r in enumerate((0.0, 5.0, 9.5)):
            if estado == 'BUSCANDO':
                f = max(0.0, math.sin(self.reloj * 5 - i * 1.1))
                al = 0.25 + 0.75 * f
                col = TINTA
            elif estado == 'SIN_WIFI':
                al, col = 0.3, TINTA
            else:
                al, col = 1.0, (TINTA if estado == 'EN_LINEA' else NARANJA)
            if r == 0:
                lz.pintar(cx - 4, cy - 4, cx + 4, cy + 4, lambda X, Y: sd_circulo(X - cx, Y - cy, 1.7), col, al)
            else:
                lz.pintar(cx - r - 3, cy - r - 3, cx + r + 3, cy + 3, lambda X, Y, r=r: sd_arco(X - cx, -(Y - cy), 0.707, 0.707, r) - 1.15, col, al)
        if estado == 'SIN_WIFI':
            fx = lz.fondo_xy(cx, cy - 5)
            lz.pintar(cx - 12, cy - 15, cx + 12, cy + 4, lambda X, Y: sd_segmento(X, Y, cx - 8, cy - 12, cx + 8, cy + 2) - 2.2, fx)
            lz.pintar(cx - 12, cy - 15, cx + 12, cy + 4, lambda X, Y: sd_segmento(X, Y, cx - 8, cy - 12, cx + 8, cy + 2) - 0.9, TINTA, 0.55)
        if self.cola > 0:
            n = str(min(self.cola, 99))
            tw = lz.ancho(n, 17) + 14
            x1 = 284
            lz.pintar(x1 - tw - 1, 4, x1 + 1, 25, lambda X, Y: sd_caja(X - (x1 - tw / 2), Y - 14.5, tw / 2, 9.5, 9.5), NARANJA)
            lz.texto(n, 17, x1 - tw / 2, 14, BLANCO)

    def dibujar(self):
        lz = self.lz
        lz.preparar_fondo(self.glow_k, self.glow_col)
        lz.nuevo()
        t = self.esc_t
        m = self.esc['modo']
        self.dibujar_sombra()
        self.dibujar_bot()
        masc = self.esc['mascota']
        if masc is not None and m in ('EXITO', 'ATRASO', 'REVISION'):
            self.dibujar_insignia(210, 128, 46, self.ins, lim(self.ins * 1.4, 0, 1), masc[0], masc[1])
        if m == 'NACIO' and masc is not None:
            self.dibujar_insignia(160, 84, 96, self.heroe, lim(self.heroe * 1.4, 0, 1), masc[0], masc[1])
        if m == 'EMERGENCIA':
            self.dibujar_cruz(160, 84, 84, self.heroe)
        for c in self.chispas:
            k = c['vida'] / c['max']
            a = sale(min(1, (1 - k) * 6)) * suave(k * 2.2)
            col = DORADO if c['oro'] else BLANCO
            cx, cy, r = c['x'], c['y'], c['tam'] * (0.6 + 0.4 * k)
            lz.pintar(cx - r - 2, cy - r - 2, cx + r + 2, cy + r + 2, lambda X, Y, cx=cx, cy=cy, r=r: sd_estrella(X - cx, Y - cy, r), mezcla(col, ROSA, 0.15), a)
        if m == 'REPOSO':
            f = math.sin(self.reloj * 1.2) * 3
            cx, cy = 196.0, 50.0 + f
            k = sale(t / 0.8)
            lz.pintar(cx - 12, cy - 12, cx + 12, cy + 12, lambda X, Y: np.maximum(sd_circulo(X - cx, Y - cy, 8.5), -sd_circulo(X - (cx + 4.5), Y - (cy - 3.5), 7.2)), LUNA, k)
        hay_prev = self.prev is not None and (self.prev['titulo'] or self.prev['chip'] or self.prev['detalle'] or self.prev['modo'] == 'ARRANQUE')
        if hay_prev and self.prev_t < 0.15:
            self.bloque(self.prev, 9.0, self.prev_t)
        self.bloque(self.esc, t, None, 0.1 if hay_prev else 0.0)
        self.barra()

    def leds(self):
        t = self.luz_t
        n = 12

        def rgb(r, g, b, k):
            m = k * 0.9
            return (lim(r * m, 0, 1) ** 2.2, lim(g * m, 0, 1) ** 2.2, lim(b * m, 0, 1) ** 2.2)

        def sv(x):
            x = lim(x, 0, 1)
            return x * x * (3 - 2 * x)

        def cometa(vel, r, g, b, base, largo):
            cab = (t * vel % 1.0) * n
            res = []
            for i in range(n):
                d = cab - i
                while d < 0:
                    d += n
                k = 1 - d / largo if d < largo else 0
                res.append(rgb(r, g, b, base + (1 - base) * k * k))
            return res

        def barrido(dur, r, g, b):
            p = sv(t / dur) * n
            fin = 0.55 + 0.45 * math.exp(-(t - dur) * 1.6) if t > dur else 1.0
            res = [(0, 0, 0)] * n
            for i in range(n):
                res[(i + n // 2) % n] = rgb(r, g, b, lim(p - i, 0, 1) * fin)
            return res

        L = self.luz
        if L == 'ARRANQUE':
            out = barrido(1.2, 0.12, 0.42, 1.0)
        elif L == 'CONECTANDO':
            out = cometa(0.9, 0.12, 0.42, 1.0, 0.04, 4.0)
        elif L == 'ESPERA':
            out = cometa(0.08, 0.10, 0.55, 1.0, 0.18 + 0.10 * (0.5 + 0.5 * math.sin(t * 1.4)), 5.0)
        elif L == 'PRESENCIA':
            out = cometa(0.6, 0.15, 0.75, 1.0, 0.35, 6.0)
        elif L == 'REPOSO':
            out = [rgb(0.10, 0.30, 1.0, 0.03 + 0.03 * (0.5 + 0.5 * math.sin(t * 0.8)))] * n
        elif L == 'LEYENDO':
            out = cometa(1.8, 1, 1, 1, 0.10, 5.0)
        elif L == 'EXITO':
            out = barrido(0.45, 0.17, 0.90, 0.45)
        elif L == 'ATRASO':
            out = barrido(0.55, 1.0, 0.62, 0.08)
        elif L == 'REPETIDO':
            out = [rgb(0.15, 0.45, 1.0, math.exp(-(t % 0.6) * 6) * (1 if t < 1.2 else 0.25) + 0.2)] * n
        elif L == 'ERROR':
            out = [rgb(1.0, 0.18, 0.25, 1.0 if (t < 1.0 and t % 0.33 < 0.18) else 0.25)] * n
        elif L == 'SIN_RED':
            out = [rgb(0.62, 0.38, 1.0, 0.25 + 0.25 * (0.5 + 0.5 * math.sin(t * 3)))] * n
        elif L == 'GRABANDO':
            out = cometa(1.2, 0.25, 0.80, 1.0, 0.12, 7.0)
        else:
            out = []
            for i in range(n):
                r, g, b = colorsys.hsv_to_rgb((t * 0.35 + i / n) % 1.0, 200 / 255, 1)
                k = 0.9 * (0.6 + 0.4 * math.exp(-t))
                out.append((lim(r * k, 0, 1) ** 2.2, lim(g * k, 0, 1) ** 2.2, lim(b * k, 0, 1) ** 2.2))
        pulso = 0.35 + 0.65 * (0.5 + 0.5 * math.sin(self.reloj * 1000 / 260))
        st = {'EN_LINEA': rgb(0.17, 0.9, 0.45, 0.45), 'SIN_SERVIDOR': rgb(1.0, 0.62, 0.08, 0.55), 'SIN_WIFI': rgb(1.0, 0.18, 0.25, 0.55)}.get(self.red, rgb(0.12, 0.42, 1.0, pulso))
        if L == 'REPOSO':
            st = rgb(0.17, 0.9, 0.45, 0.06)
        return out, st


def componer(pantalla, leds, estado, ancho=800, alto=900):
    base = Image.new('RGB', (ancho, alto), (16, 17, 21))
    d = ImageDraw.Draw(base)
    sx, sy = 80, 50
    d.rounded_rectangle([sx - 22, sy - 22, sx + 640 + 22, sy + 480 + 22], radius=34, fill=(28, 30, 38))
    d.rounded_rectangle([sx - 5, sy - 5, sx + 640 + 5, sy + 480 + 5], radius=10, fill=(4, 5, 8))
    base.paste(pantalla, (sx, sy))
    cx, cy, rr = ancho // 2, 750, 92
    glow = Image.new('RGB', (ancho, alto), (0, 0, 0))
    g = ImageDraw.Draw(glow)
    puntos = [(cx + math.cos(math.pi / 2 + i * 2 * math.pi / 12) * rr, cy + math.sin(math.pi / 2 + i * 2 * math.pi / 12) * rr) for i in range(12)]
    d.ellipse([cx - rr - 26, cy - rr - 26, cx + rr + 26, cy + rr + 26], fill=(36, 40, 50))
    d.ellipse([cx - rr + 26, cy - rr + 26, cx + rr - 26, cy + rr - 26], fill=(16, 17, 21))
    for (x, y), c in zip(puntos, leds):
        g.ellipse([x - 26, y - 26, x + 26, y + 26], fill=tuple(int(255 * v) for v in c))
    g.ellipse([cx + rr + 58, cy - 12, cx + rr + 82, cy + 12], fill=tuple(int(255 * v) for v in estado))
    glow = glow.filter(ImageFilter.GaussianBlur(14))
    base = Image.fromarray(np.clip(np.asarray(base, dtype='float32') + np.asarray(glow, dtype='float32') * 1.6, 0, 255).astype('uint8'))
    d = ImageDraw.Draw(base)
    for (x, y), c in zip(puntos, leds):
        d.ellipse([x - 7, y - 7, x + 7, y + 7], fill=tuple(int(lim(60 + 255 * v * 1.4, 0, 255)) for v in c))
    d.ellipse([cx + rr + 65, cy - 5, cx + rr + 75, cy + 5], fill=tuple(int(lim(60 + 255 * v * 1.4, 0, 255)) for v in estado))
    f = ImageFont.truetype(FUENTES + 'Inter-Medium.otf', 18)
    d.text((cx, 580), 'Vista previa · pantalla ST7789 320×240 + anillo WS2812B', font=f, fill=(120, 128, 145), anchor='mm')
    return base


def cargar_mascotas():
    return json.load(open(os.path.join(RAIZ, 'backend', 'mascot-bitmaps.json')))


def guion(m):
    def masc(i):
        return (i, bytes.fromhex(m['happy'][i]))
    return [
        ('base', 'ARRANQUE', 2.6, {}),
        ('base', 'CONECTANDO', 2.4, {'red': 'BUSCANDO'}),
        ('base', 'ESPERA', 5.0, {'red': 'EN_LINEA'}),
        ('base', 'PRESENCIA', 2.6, {}),
        ('esc', 'LEYENDO', 0.7, {}),
        ('esc', 'EXITO', 3.2, dict(titulo='¡Hola, Daniel!', detalle=m['names'][3] + ' está feliz', chip='A tiempo · 07:12', mascota=masc(3), duracion=3200)),
        ('base', 'ESPERA', 1.6, {}),
        ('esc', 'LEYENDO', 0.6, {}),
        ('esc', 'ATRASO', 3.0, dict(titulo='Hola, Noelya', chip='Atraso · 07:31', mascota=masc(11), duracion=3000)),
        ('esc', 'LEYENDO', 0.6, {}),
        ('esc', 'REPETIDO', 2.6, dict(titulo='¡Ya marcaste!', chip='Daniel · 07:12', duracion=2600)),
        ('esc', 'LEYENDO', 0.6, {}),
        ('esc', 'DESCONOCIDO', 2.9, dict(titulo='Llavero no registrado', chip='Avisa a tu docente', duracion=2900)),
        ('esc', 'LEYENDO', 0.6, {'red': 'SIN_WIFI', 'cola': 1}),
        ('esc', 'SIN_RED', 2.8, dict(titulo='Guardado', detalle='Se enviará al volver el WiFi', chip='Sin WiFi', duracion=2800)),
        ('base', 'ESPERA', 1.4, {'red': 'EN_LINEA', 'cola': 0}),
        ('esc', 'LEYENDO', 0.6, {}),
        ('esc', 'NACIO', 5.0, dict(titulo='¡Nació ' + m['names'][7] + '!', codigo='482193', mascota=masc(7), duracion=5000)),
        ('esc', 'GRABANDO', 1.6, dict(titulo='Grabando llavero', detalle='Mateo', chip='No lo retires', duracion=8000)),
        ('esc', 'GRABADO', 2.6, dict(titulo='¡Llavero listo!', detalle='Mateo', chip='Grabado', duracion=2600)),
        ('esc', 'LEYENDO', 0.6, {}),
        ('esc', 'REVISION', 2.9, dict(titulo='Hola, Sofía', detalle='Tu docente lo revisará', chip='En revisión · 07:20', duracion=2900)),
        ('esc', 'EMERGENCIA', 3.2, dict(titulo='Ficha médica', detalle='Valentina', chip='Emergencia', duracion=3200)),
        ('esc', 'ERROR', 2.6, dict(titulo='No se grabó', detalle='Se movió el llavero', chip='Vuelve a acercarlo', duracion=2600)),
        ('base', 'SIN_LECTOR', 2.8, {}),
        ('base', 'ESPERA', 3.4, {'antojo': (0.8, 0)}),
        ('base', 'ESPERA', 2.8, {'antojo': (0.5, 1)}),
        ('base', 'ESPERA', 3.0, {'antojo': (0.5, 2)}),
        ('base', 'REPOSO', 4.6, {}),
        ('base', 'PRESENCIA', 2.6, {}),
    ]


def main():
    os.makedirs(SALIDA, exist_ok=True)
    lz = Lienzo()
    m = cargar_mascotas()
    cara = Cara(lz)
    video = os.path.join(SALIDA, 'NAVI_pantalla_animaciones.mp4')
    try:
        ff = subprocess.Popen(['ffmpeg', '-y', '-loglevel', 'error', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', '800x900', '-r', str(FPS), '-i', '-', '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '17', '-pix_fmt', 'yuv420p', '-movflags', '+faststart', video], stdin=subprocess.PIPE)
    except FileNotFoundError:
        ff = None
        print('No encontré ffmpeg: solo genero la hoja de escenas. Instálalo para tener también el video.')
    fotos = []
    dt = 1.0 / FPS
    for tipo, modo, dur, extra in guion(m):
        if 'red' in extra:
            cara.red = extra['red']
        if 'cola' in extra:
            cara.cola = extra['cola']
        if tipo == 'base':
            cara.modo_base = modo
            if cara.esc['modo'] not in BASES or cara.esc['modo'] == modo:
                if cara.esc['modo'] != modo:
                    cara.mostrar(cara.escena(modo))
        else:
            datos = {k: v for k, v in extra.items() if k not in ('red', 'cola')}
            cara.mostrar(cara.escena(modo, **datos))
        if 'antojo' in extra:
            cara.prox_antojo = cara.esc_t + extra['antojo'][0]
            cara.antojo_forzado = extra['antojo'][1]
        etiqueta = modo.replace('_', ' ').title()
        foto_t = dur * 0.78
        if 'antojo' in extra:
            etiqueta = ['Mira el lector', 'Guiño', 'Pensando'][extra['antojo'][1]]
            foto_t = extra['antojo'][0] + 0.5
        elif modo == 'REPOSO':
            foto_t = dur * 0.6
        foto_en = min(int(dur * FPS) - 1, int(foto_t * FPS))
        for i in range(int(round(dur * FPS))):
            cara.actualizar(dt)
            cara.dibujar()
            pant = lz.terminar(0.04 + 0.96 * (cara.brillo / 255.0))
            if ff:
                leds, st = cara.leds()
                ff.stdin.write(componer(pant, leds, st).tobytes())
            if i >= foto_en and cara.parpadeo() < 0.02 and not any(f[0] == etiqueta for f in fotos):
                fotos.append((etiqueta, lz.terminar(1.0).resize((320, 240), Image.LANCZOS)))
    if ff:
        ff.stdin.close()
        ff.wait()
        print(video)
    cols = 5
    filas = math.ceil(len(fotos) / cols)
    hoja = Image.new('RGB', (cols * 340 + 20, filas * 290 + 20), (16, 17, 21))
    dh = ImageDraw.Draw(hoja)
    f = ImageFont.truetype(FUENTES + 'Inter-SemiBold.otf', 16)
    for i, (nombre, im) in enumerate(fotos):
        x = 20 + (i % cols) * 340
        y = 20 + (i // cols) * 290
        hoja.paste(im, (x, y))
        dh.text((x + 160, y + 256), nombre, font=f, fill=(200, 205, 215), anchor='mm')
    hoja.save(os.path.join(SALIDA, 'NAVI_pantalla_escenas.png'))
    print(os.path.join(SALIDA, 'NAVI_pantalla_escenas.png'), '·', len(fotos), 'escenas')


if __name__ == '__main__':
    main()
