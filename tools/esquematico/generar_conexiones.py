import os
import sys

DOCS = sys.argv[1] if len(sys.argv) > 1 else os.path.join(os.path.dirname(__file__), '..', '..', 'docs')
W, H = 1640, 1180

C5V = '#dc2626'
C33 = '#ea580c'
CGND = '#334155'
TINTA = '#0f172a'
GRIS = '#64748b'
BORDE = '#cbd5e1'

piezas = []


def add(s):
    piezas.append(s)


def texto(x, y, t, tam=14, peso=500, color=TINTA, ancla='start', fam=None):
    f = f' font-family="{fam}"' if fam else ''
    t = t.replace('&', '&amp;').replace('<', '&lt;').replace('>', '&gt;')
    add(f'<text x="{x}" y="{y}" font-size="{tam}" font-weight="{peso}" fill="{color}" text-anchor="{ancla}"{f}>{t}</text>')


def caja(x, y, w, h, titulo, sub, color):
    add(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="14" fill="#ffffff" stroke="{BORDE}" stroke-width="1.5"/>')
    add(f'<path d="M{x} {y + 14} a14 14 0 0 1 14 -14 h{w - 28} a14 14 0 0 1 14 14 v30 h-{w} z" fill="{color}"/>')
    texto(x + 16, y + 28, titulo, 16, 700, '#ffffff')
    if sub:
        texto(x + w - 14, y + 28, sub, 12, 600, '#ffffffcc', 'end')


def pin(x, y, nombre, lado, color=TINTA):
    add(f'<circle cx="{x}" cy="{y}" r="5" fill="#ffffff" stroke="{TINTA}" stroke-width="2"/>')
    if lado == 'der':
        texto(x - 12, y + 5, nombre, 13, 600, color, 'end')
    else:
        texto(x + 12, y + 5, nombre, 13, 600, color, 'start')


def bandera(x, y, red, lado):
    color = {'5V': C5V, '3V3': C33, 'GND': CGND}[red]
    largo = 38 if red != 'GND' else 44
    dx = largo if lado == 'der' else -largo
    add(f'<line x1="{x}" y1="{y}" x2="{x + dx}" y2="{y}" stroke="{color}" stroke-width="3" stroke-linecap="round"/>')
    bx = x + dx + (0 if lado == 'der' else -46)
    add(f'<rect x="{bx}" y="{y - 11}" width="46" height="22" rx="11" fill="{color}"/>')
    texto(bx + 23, y + 5, red, 12, 700, '#ffffff', 'middle')


def cable(puntos, color, ancho=3):
    d = 'M' + ' L'.join(f'{x} {y}' for x, y in puntos)
    add(f'<path d="{d}" fill="none" stroke="{color}" stroke-width="{ancho}" stroke-linejoin="round" stroke-linecap="round"/>')


def union(x, y, color):
    add(f'<circle cx="{x}" cy="{y}" r="5.5" fill="{color}"/>')


def resistencia(x, y, valor, color):
    add(f'<rect x="{x - 22}" y="{y - 9}" width="44" height="18" rx="4" fill="#fff7ed" stroke="{color}" stroke-width="2.5"/>')
    texto(x, y - 16, valor, 12, 700, color, 'middle')


def etiqueta(x, y, t, color):
    w = 8 + len(t) * 7.4
    add(f'<rect x="{x - w / 2}" y="{y - 11}" width="{w}" height="22" rx="6" fill="#ffffff" stroke="{color}" stroke-width="1.5"/>')
    texto(x, y + 5, t, 12, 700, color, 'middle')


def main():
    add(f'<rect width="{W}" height="{H}" fill="#ffffff"/>')
    texto(60, 62, 'N.A.V.I v5 · Conexiones del lector', 30, 800)
    texto(60, 92, 'Seeed XIAO ESP32S3 Sense · pantalla ST7789 2.0" · PN532 por I2C · anillo WS2812B · VL53L0X · MAX98357A', 16, 500, GRIS)

    bx, by, bw, bh = 690, 300, 270, 440
    add(f'<rect x="{bx}" y="{by}" width="{bw}" height="{bh}" rx="18" fill="#0b3b5c" stroke="#082a42" stroke-width="2"/>')
    mx = bx + bw / 2
    add(f'<rect x="{mx - 35}" y="{by - 18}" width="70" height="34" rx="9" fill="#cbd5e1" stroke="#94a3b8" stroke-width="2"/>')
    texto(mx, by + 42, 'USB-C', 12, 700, '#cbd5e1', 'middle')
    add(f'<rect x="{mx - 46}" y="{by + 110}" width="92" height="110" rx="10" fill="#0f4c75" stroke="#3b82f6" stroke-width="1.5"/>')
    texto(mx, by + 160, 'ESP32-S3', 14, 800, '#e0f2fe', 'middle')
    texto(mx, by + 180, '8 MB PSRAM', 11, 600, '#93c5fd', 'middle')
    add(f'<rect x="{mx - 46}" y="{by + 250}" width="92" height="120" rx="10" fill="#111827" stroke="#475569" stroke-width="1.5"/>')
    add(f'<circle cx="{mx}" cy="{by + 300}" r="22" fill="#1f2937" stroke="#64748b" stroke-width="3"/>')
    add(f'<circle cx="{mx}" cy="{by + 300}" r="9" fill="#0ea5e9" opacity="0.6"/>')
    texto(mx, by + 345, 'Cámara', 11, 700, '#cbd5e1', 'middle')
    texto(mx, by + 360, 'OV2640', 11, 700, '#cbd5e1', 'middle')
    texto(mx, by + bh + 30, 'XIAO ESP32S3 Sense', 17, 800, TINTA, 'middle')
    texto(mx, by + bh + 50, 'vista de arriba · USB hacia arriba', 12, 500, GRIS, 'middle')

    izq = [('D0', 'GPIO1'), ('D1', 'GPIO2'), ('D2', 'GPIO3'), ('D3', 'GPIO4'), ('D4', 'GPIO5'), ('D5', 'GPIO6'), ('D6', 'GPIO43')]
    der = [('5V', ''), ('GND', ''), ('3V3', ''), ('D10', 'GPIO9'), ('D9', 'GPIO8'), ('D8', 'GPIO7'), ('D7', 'GPIO44')]
    py = {}
    for i, (n, g) in enumerate(izq):
        y = by + 70 + i * 52
        py['L' + n] = y
        add(f'<rect x="{bx - 12}" y="{y - 8}" width="24" height="16" rx="4" fill="#fbbf24" stroke="#b45309" stroke-width="1"/>')
        texto(bx + 18, y + 5, n, 13, 800, '#ffffff')
        texto(bx + 50, y + 5, g, 11, 600, '#93c5fd')
    for i, (n, g) in enumerate(der):
        y = by + 70 + i * 52
        py['R' + n] = y
        add(f'<rect x="{bx + bw - 12}" y="{y - 8}" width="24" height="16" rx="4" fill="#fbbf24" stroke="#b45309" stroke-width="1"/>')
        texto(bx + bw - 18, y + 5, n, 13, 800, '#ffffff', 'end')
        if g:
            texto(bx + bw - 50, y + 5, g, 11, 600, '#93c5fd', 'end')
    L = bx - 12
    R = bx + bw + 12
    bandera(R, py['R5V'], '5V', 'der')
    bandera(R, py['RGND'], 'GND', 'der')
    bandera(R, py['R3V3'], '3V3', 'der')

    cx, cy, cw, ch = 80, 140, 340, 200
    caja(cx, cy, cw, ch, 'Anillo WS2812B ×12 + LED de estado', '5 V', '#7c3aed')
    for k in range(12):
        import math
        a = math.pi / 2 + k * 2 * math.pi / 12
        x = cx + 110 + math.cos(a) * 52
        y = cy + 118 + math.sin(a) * 52
        add(f'<circle cx="{x:.1f}" cy="{y:.1f}" r="9" fill="#ede9fe" stroke="#7c3aed" stroke-width="2"/>')
    add(f'<circle cx="{cx + 110}" cy="{cy + 118}" r="28" fill="none" stroke="#ddd6fe" stroke-width="2" stroke-dasharray="4 4"/>')
    cable([(cx + 171, cy + 118), (cx + 236, cy + 118)], '#a78bfa', 2)
    add(f'<circle cx="{cx + 246}" cy="{cy + 118}" r="9" fill="#dcfce7" stroke="#16a34a" stroke-width="2"/>')
    texto(cx + 204, cy + 108, 'DOUT→DIN', 10, 600, GRIS, 'middle')
    texto(cx + 246, cy + 145, 'LED de estado', 10, 600, GRIS, 'middle')
    pr = cx + cw
    pin(pr, cy + 70, 'DIN', 'der')
    pin(pr, cy + 112, '5V', 'der')
    pin(pr, cy + 154, 'GND', 'der')
    bandera(pr, cy + 112, '5V', 'izq' if False else 'der')
    bandera(pr, cy + 154, 'GND', 'der')
    texto(cx + 16, cy + ch - 10, 'Condensador 1000 µF entre 5V y GND junto al anillo', 11, 600, GRIS)
    cable([(pr, cy + 70), (655, cy + 70), (655, py['LD0']), (L, py['LD0'])], '#7c3aed')
    resistencia(560, cy + 70, '330 Ω', '#7c3aed')

    ax, ay, aw, ah = 80, 390, 340, 230
    caja(ax, ay, aw, ah, 'Amplificador MAX98357A', 'I2S', '#0891b2')
    pr = ax + aw
    nombres = [('LRC', 'D2'), ('BCLK', 'D1'), ('DIN', 'D3'), ('GAIN', None), ('SD', None), ('GND', 'GND'), ('VIN', '5V')]
    for i, (n, d) in enumerate(nombres):
        y = ay + 66 + i * 23
        pin(pr, y, n, 'der', GRIS if d is None else TINTA)
        if d in ('GND', '5V'):
            bandera(pr, y, d, 'der')
    texto(ax + 16, ay + 92, 'GAIN y SD sin conectar', 11, 600, GRIS)
    texto(ax + 16, ay + 108, '(9 dB, canal mono)', 11, 600, GRIS)
    add(f'<circle cx="{ax + 70}" cy="{ay + 170}" r="30" fill="#ecfeff" stroke="#0891b2" stroke-width="2.5"/>')
    add(f'<circle cx="{ax + 70}" cy="{ay + 170}" r="14" fill="#cffafe" stroke="#0891b2" stroke-width="2"/>')
    texto(ax + 112, ay + 166, 'Parlante 8 Ω 20 mm', 12, 700, TINTA)
    texto(ax + 112, ay + 184, 'a los bornes + y −', 11, 600, GRIS)
    lanes = {'LRC': 620, 'BCLK': 600, 'DIN': 580}
    colores = {'LRC': '#0e7490', 'BCLK': '#0891b2', 'DIN': '#22d3ee'}
    for i, (n, d) in enumerate(nombres[:3]):
        y = ay + 66 + i * 23
        xl = lanes[n]
        cable([(pr, y), (xl, y), (xl, py['L' + d]), (L, py['L' + d])], colores[n])

    nx, ny, nw, nh = 80, 680, 340, 250
    caja(nx, ny, nw, nh, 'Lector NFC PN532 V3', 'I2C 0x24', '#c2410c')
    add(f'<rect x="{nx + 24}" y="{ny + 64}" width="130" height="110" rx="10" fill="none" stroke="#c2410c" stroke-width="3"/>')
    add(f'<rect x="{nx + 36}" y="{ny + 76}" width="106" height="86" rx="7" fill="none" stroke="#c2410c" stroke-width="2"/>')
    texto(nx + 89, ny + 124, 'antena', 12, 700, '#9a3412', 'middle')
    add(f'<rect x="{nx + 40}" y="{ny + 188}" width="58" height="34" rx="5" fill="#ef4444"/>')
    add(f'<rect x="{nx + 46}" y="{ny + 194}" width="20" height="22" rx="3" fill="#fff"/>')
    add(f'<rect x="{nx + 72}" y="{ny + 194}" width="20" height="22" rx="3" fill="#fff"/>')
    add(f'<rect x="{nx + 48}" y="{ny + 196}" width="16" height="9" rx="2" fill="#334155"/>')
    add(f'<rect x="{nx + 74}" y="{ny + 206}" width="16" height="9" rx="2" fill="#334155"/>')
    texto(nx + 56, ny + 238, '1', 11, 700, GRIS, 'middle')
    texto(nx + 82, ny + 238, '2', 11, 700, GRIS, 'middle')
    texto(nx + 108, ny + 204, 'Switch 1 ON', 11, 700, '#c2410c')
    texto(nx + 108, ny + 220, 'Switch 2 OFF', 11, 700, '#c2410c')
    pr = nx + nw
    pn = [('SDA', ny + 80), ('SCL', ny + 112), ('VCC', ny + 144), ('GND', ny + 176)]
    for n, y in pn:
        pin(pr, y, n, 'der')
    bandera(pr, ny + 144, '3V3', 'der')
    bandera(pr, ny + 176, 'GND', 'der')

    vx, vy, vw, vh = 80, 960, 340, 170
    caja(vx, vy, vw, vh, 'Sensor de presencia VL53L0X', 'I2C 0x29', '#16a34a')
    add(f'<rect x="{vx + 26}" y="{vy + 70}" width="70" height="60" rx="8" fill="#f0fdf4" stroke="#16a34a" stroke-width="2"/>')
    add(f'<circle cx="{vx + 50}" cy="{vy + 100}" r="7" fill="#111827"/>')
    add(f'<circle cx="{vx + 74}" cy="{vy + 100}" r="7" fill="#111827"/>')
    texto(vx + 112, vy + 96, 'Mira hacia el frente', 11, 600, GRIS)
    texto(vx + 112, vy + 112, 'Despierta la pantalla', 11, 600, GRIS)
    pr = vx + vw
    vn = [('SDA', vy + 66), ('SCL', vy + 92), ('VIN', vy + 118), ('GND', vy + 144)]
    for n, y in vn:
        pin(pr, y, n, 'der')
    bandera(pr, vy + 118, '3V3', 'der')
    bandera(pr, vy + 144, 'GND', 'der')

    cable([(nx + nw, ny + 80), (540, ny + 80), (540, py['LD4']), (L, py['LD4'])], '#2563eb')
    cable([(nx + nw, ny + 112), (515, ny + 112), (515, py['LD5']), (L, py['LD5'])], '#059669')
    cable([(vx + vw, vy + 66), (540, vy + 66), (540, ny + 80)], '#2563eb')
    cable([(vx + vw, vy + 92), (515, vy + 92), (515, ny + 112)], '#059669')
    union(540, ny + 80, '#2563eb')
    union(515, ny + 112, '#059669')
    etiqueta(560, py['LD4'] - 18, 'SDA', '#2563eb')
    etiqueta(505, py['LD5'] + 22, 'SCL', '#059669')

    sx, sy, sw, sh = 1240, 220, 340, 420
    caja(sx, sy, sw, sh, 'Pantalla IPS ST7789 2.0"', '240×320 · SPI', '#1d4ed8')
    add(f'<rect x="{sx + 140}" y="{sy + 70}" width="180" height="250" rx="12" fill="#0e1f45" stroke="#1e3a8a" stroke-width="3"/>')
    add(f'<rect x="{sx + 186}" y="{sy + 130}" width="24" height="56" rx="12" fill="#f4f8ff"/>')
    add(f'<rect x="{sx + 250}" y="{sy + 130}" width="24" height="56" rx="12" fill="#f4f8ff"/>')
    add(f'<path d="M{sx + 205} {sy + 226} q25 18 50 0" fill="none" stroke="#f4f8ff" stroke-width="5" stroke-linecap="round"/>')
    texto(sx + 230, sy + 288, 'Acerca tu llavero', 13, 700, '#f4f8ff', 'middle')
    pl = sx
    sp = [('GND', 'GND'), ('VCC', '3V3'), ('SCL', 'RD8'), ('SDA', 'RD10'), ('RES', '3V3'), ('DC', 'RD7'), ('CS', 'LD6'), ('BLK', 'RD9')]
    sy0 = sy + 80
    for i, (n, d) in enumerate(sp):
        y = sy0 + i * 38
        pin(pl, y, n, 'izq')
        if d in ('GND', '3V3'):
            bandera(pl, y, d, 'izq')
    ys = {n: sy0 + i * 38 for i, (n, d) in enumerate(sp)}
    texto(sx + 16, sy + sh - 40, 'RES va a 3V3 (el firmware no usa pin de reset)', 11, 600, GRIS)
    texto(sx + 16, sy + sh - 22, 'BLK controla el brillo por PWM (reposo atenuado)', 11, 600, GRIS)
    cable([(R, py['RD10']), (1112, py['RD10']), (1112, ys['SDA']), (pl, ys['SDA'])], '#db2777')
    cable([(R, py['RD9']), (1135, py['RD9']), (1135, ys['BLK']), (pl, ys['BLK'])], '#a16207')
    cable([(R, py['RD8']), (1091, py['RD8']), (1091, ys['SCL']), (pl, ys['SCL'])], '#9333ea')
    cable([(R, py['RD7']), (1070, py['RD7']), (1070, ys['DC']), (pl, ys['DC'])], '#0d9488')
    cable([(L, py['LD6']), (665, py['LD6']), (665, by + bh + 80), (1160, by + bh + 80), (1160, ys['CS']), (pl, ys['CS'])], '#4f46e5')
    etiqueta(1112, ys['SDA'] + 40, 'MOSI', '#db2777')
    etiqueta(1091, ys['SCL'] + 22, 'SCK', '#9333ea')
    etiqueta(1070, py['RD7'] - 30, 'DC', '#0d9488')
    etiqueta(1135, py['RD9'] - 24, 'BLK', '#a16207')
    etiqueta(900, by + bh + 80, 'CS', '#4f46e5')

    tx, ty = 1000, 860
    add(f'<rect x="{tx}" y="{ty}" width="580" height="270" rx="14" fill="#f8fafc" stroke="{BORDE}" stroke-width="1.5"/>')
    texto(tx + 20, ty + 34, 'Resumen de pines', 17, 800)
    filas = [('D0 · GPIO1', 'DIN del anillo (con 330 Ω)'), ('D1 · GPIO2', 'BCLK del MAX98357A'), ('D2 · GPIO3', 'LRC del MAX98357A'), ('D3 · GPIO4', 'DIN del MAX98357A'), ('D4 · GPIO5', 'SDA: PN532 y VL53L0X'), ('D5 · GPIO6', 'SCL: PN532 y VL53L0X'), ('D6 · GPIO43', 'CS de la pantalla'), ('D7 · GPIO44', 'DC de la pantalla'), ('D8 · GPIO7', 'SCL/SCK de la pantalla'), ('D9 · GPIO8', 'BLK (brillo) de la pantalla'), ('D10 · GPIO9', 'SDA/MOSI de la pantalla')]
    for i, (a, b) in enumerate(filas):
        col = i // 6
        fila = i % 6
        x = tx + 20 + col * 290
        y = ty + 66 + fila * 32
        texto(x, y, a, 13, 800, '#1d4ed8')
        texto(x + 104, y, b, 12, 600, TINTA)

    texto(60, H - 26, 'Alimentación: cargador USB-C de 5 V y 2 A. 5V alimenta el anillo y el amplificador; 3V3 de la XIAO alimenta PN532, VL53L0X y pantalla. Todas las tierras unidas.', 13, 600, GRIS)

    svg = f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}" font-family="Inter, Segoe UI, Arial, sans-serif">' + ''.join(piezas) + '</svg>'
    ruta = os.path.join(DOCS, 'conexiones.svg')
    with open(ruta, 'w', encoding='utf-8') as f:
        f.write(svg)
    try:
        import cairosvg
        cairosvg.svg2png(bytestring=svg.encode('utf-8'), write_to=os.path.join(DOCS, 'conexiones.png'), output_width=W * 2, output_height=H * 2)
    except ImportError:
        pass
    print(ruta)


if __name__ == '__main__':
    main()
