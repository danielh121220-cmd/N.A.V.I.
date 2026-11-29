import os
import sys

DOCS = sys.argv[1] if len(sys.argv) > 1 else os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'docs')
W, H = 1420, 960

C5V = '#dc2626'
C33 = '#ea580c'
CGND = '#1e293b'
TINTA = '#0f172a'
GRIS = '#64748b'
BORDE = '#cbd5e1'
SDA = '#2563eb'
SCL = '#ca8a04'
SCK = '#7c3aed'
MOSI = '#0d9488'
CS = '#db2777'
DC = '#9333ea'
RES = '#475569'
BL = '#f59e0b'
LED = '#16a34a'
CAM = '#0891b2'

R5, R33, RG = 800, 822, 844

p = []
encima = []


def add(s):
    p.append(s)


def arriba(s):
    encima.append(s)


def texto(x, y, t, tam=14, peso=500, color=TINTA, ancla='start'):
    t = t.replace('&', '&amp;').replace('<', '&lt;').replace('>', '&gt;')
    add(f'<text x="{x}" y="{y}" font-size="{tam}" font-weight="{peso}" fill="{color}" text-anchor="{ancla}">{t}</text>')


def caja(x, y, w, h, titulo, borde=BORDE, punteada=False):
    d = ' stroke-dasharray="8 6"' if punteada else ''
    add(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="14" fill="#f8fafc" stroke="{borde}" stroke-width="2"{d}/>')
    texto(x + w / 2, y - 12, titulo, 17, 700, TINTA, 'middle')


def pin(x, y, nombre, lado):
    arriba(f'<circle cx="{x}" cy="{y}" r="5" fill="#ffffff" stroke="{TINTA}" stroke-width="2"/>')
    if lado == 'der':
        texto(x - 12, y + 5, nombre, 14, 700, TINTA, 'end')
    else:
        texto(x + 12, y + 5, nombre, 14, 700, TINTA, 'start')


def cable(puntos, color, ancho=3.2, punteado=False):
    d = 'M' + ' L'.join(f'{x} {y}' for x, y in puntos)
    s = ' stroke-dasharray="9 7"' if punteado else ''
    add(f'<path d="{d}" fill="none" stroke="#ffffff" stroke-width="{ancho + 5}" stroke-linejoin="round" stroke-linecap="butt"/>')
    add(f'<path d="{d}" fill="none" stroke="{color}" stroke-width="{ancho}" stroke-linejoin="round" stroke-linecap="round"{s}/>')


def union(x, y, color):
    arriba(f'<circle cx="{x}" cy="{y}" r="5.5" fill="{color}"/>')


def bajar(x, y, red):
    yy = {'5V': R5, '3V3': R33, 'GND': RG}[red]
    col = {'5V': C5V, '3V3': C33, 'GND': CGND}[red]
    cable([(x, y), (x, yy)], col)
    union(x, yy, col)


def resistencia(x, y, color):
    add(f'<rect x="{x - 20}" y="{y - 8}" width="40" height="16" rx="4" fill="#fde68a" stroke="#92400e" stroke-width="1.5"/>')
    texto(x, y + 4, '220Ω', 10, 700, '#92400e', 'middle')


def led(x, y, color, hacia):
    s = 1 if hacia == 'der' else -1
    add(f'<path d="M{x - 9 * s} {y - 10} L{x + 9 * s} {y} L{x - 9 * s} {y + 10} Z" fill="{color}" stroke="{TINTA}" stroke-width="1.5"/>')
    add(f'<line x1="{x + 9 * s}" y1="{y - 10}" x2="{x + 9 * s}" y2="{y + 10}" stroke="{TINTA}" stroke-width="2.5"/>')


L = ['EN', 'VP', 'VN', 'D34', 'D35', 'D32', 'D33', 'D25', 'D26', 'D27', 'D14', 'D12', 'D13', 'GND', 'VIN']
R = ['D23', 'D22', 'TX0', 'RX0', 'D21', 'D19', 'D18', 'D5', 'TX2 · 17', 'RX2 · 16', 'D4', 'D2', 'D15', 'GND', '3V3']
BX, BY, BW = 560, 150, 220
PX0, PX1, PY0, PASO = BX + 16, BX + BW - 16, BY + 62, 30
USADOS = {'D32', 'D33', 'D25', 'D26', 'D27', 'D14', 'D12', 'D13', 'GND', 'VIN', 'D23', 'D21', 'D18', 'TX2 · 17', 'RX2 · 16', '3V3'}


def py(i):
    return PY0 + i * PASO


def iz(n):
    return PX0, py(L.index(n))


def de(n):
    return PX1, py(R.index(n))


def main():
    add(f'<rect width="{W}" height="{H}" fill="#ffffff"/>')
    texto(50, 52, 'N.A.V.I v1.5 · Conexiones del lector', 30, 800)
    texto(50, 82, 'ESP32 DevKit · pantalla TFT ST7789 2,0" por SPI · PN532 por I2C (o UART) · 3 LEDs · buzzer · disparo de la ESP32-CAM. Un punto ● es una unión.', 15, 500, GRIS)

    add(f'<rect x="{BX}" y="{BY}" width="{BW}" height="{PY0 + 14 * PASO + 40 - BY}" rx="16" fill="#1e3a5f"/>')
    add(f'<rect x="{BX + 62}" y="{BY + 12}" width="96" height="40" rx="5" fill="#cbd5e1"/>')
    texto(BX + BW / 2, BY + 38, 'ESP32', 15, 800, '#1e293b', 'middle')
    texto(BX + BW / 2, BY - 14, 'ESP32 DevKit (30 pines)', 17, 700, TINTA, 'middle')
    yb = PY0 + 14 * PASO + 40
    add(f'<rect x="{BX + 85}" y="{yb - 12}" width="50" height="26" rx="4" fill="#94a3b8"/>')
    texto(BX + BW / 2, yb + 34, 'USB', 12, 600, GRIS, 'middle')
    for i, n in enumerate(L):
        on = n in USADOS
        arriba(f'<circle cx="{PX0}" cy="{py(i)}" r="6" fill="{"#facc15" if on else "#475569"}" stroke="#0f172a" stroke-width="1.5"/>')
        texto(PX0 + 14, py(i) + 5, n, 13, 700 if on else 500, '#ffffff' if on else '#94a3b8')
    for i, n in enumerate(R):
        on = n in USADOS
        arriba(f'<circle cx="{PX1}" cy="{py(i)}" r="6" fill="{"#facc15" if on else "#475569"}" stroke="#0f172a" stroke-width="1.5"/>')
        texto(PX1 - 14, py(i) + 5, n, 13, 700 if on else 500, '#ffffff' if on else '#94a3b8', 'end')

    nx, ny, nw, nh = 80, 150, 250, 190
    caja(nx, ny, nw, nh, 'PN532 · lector NFC')
    add(f'<rect x="{nx + 22}" y="{ny + 28}" width="120" height="96" rx="8" fill="#fff7ed" stroke="#c2410c" stroke-width="2"/>')
    add(f'<rect x="{nx + 36}" y="{ny + 42}" width="92" height="68" rx="6" fill="none" stroke="#c2410c" stroke-width="1.5"/>')
    texto(nx + 82, ny + 81, 'antena', 13, 600, '#c2410c', 'middle')
    texto(nx + 22, ny + 160, 'Switches: 1 ON · 2 OFF (I2C)', 12, 600, GRIS)
    npins = {'VCC': ny + 42, 'GND': ny + 72, 'SDA': ny + 102, 'SCL': ny + 132}
    for k, y in npins.items():
        pin(nx + nw, y, k, 'der')

    tx, ty, tw, th = 1040, 150, 250, 330
    caja(tx, ty, tw, th, 'Pantalla TFT ST7789 2,0"')
    add(f'<rect x="{tx + 140}" y="{ty + 30}" width="86" height="114" rx="6" fill="#0f172a"/>')
    add(f'<rect x="{tx + 146}" y="{ty + 36}" width="74" height="102" rx="3" fill="#eef2ff"/>')
    add(f'<path d="M{tx + 183} {ty + 54} L{tx + 205} {ty + 96} L{tx + 161} {ty + 96} Z" fill="#1382fd" stroke="#1382fd" stroke-width="8" stroke-linejoin="round"/>')
    add(f'<rect x="{tx + 176}" y="{ty + 80}" width="4" height="9" rx="2" fill="#fff"/><rect x="{tx + 186}" y="{ty + 80}" width="4" height="9" rx="2" fill="#fff"/>')
    texto(tx + 183, ty + 124, '¡Hola!', 11, 800, TINTA, 'middle')
    texto(tx + 183, ty + 164, '240 × 320 · vertical', 11, 600, GRIS, 'middle')
    tp = ['VCC', 'GND', 'SCL', 'SDA', 'RES', 'DC', 'CS', 'BLK']
    tpy = {n: ty + 42 + i * 36 for i, n in enumerate(tp)}
    for n in tp:
        pin(tx, tpy[n], n, 'izq')

    cable([(nx + nw, npins['SDA']), (365, npins['SDA']), (365, 104), (822, 104), (822, de('RX2 · 16')[1]), de('RX2 · 16')], SDA)
    cable([(nx + nw, npins['SCL']), (382, npins['SCL']), (382, 118), (806, 118), (806, de('TX2 · 17')[1]), de('TX2 · 17')], SCL)
    cable([(nx + nw, npins['VCC']), (352, npins['VCC']), (352, 376), (60, 376), (60, R33)], C33)
    union(60, R33, C33)
    cable([(nx + nw, npins['GND']), (342, npins['GND']), (342, 360), (44, 360), (44, RG)], CGND)
    union(44, RG, CGND)

    cable([de('D21'), (982, de('D21')[1]), (982, tpy['SDA']), (tx, tpy['SDA'])], MOSI)
    cable([de('D18'), (1000, de('D18')[1]), (1000, tpy['SCL']), (tx, tpy['SCL'])], SCK)
    cable([iz('D14'), (548, iz('D14')[1]), (548, 738), (928, 738), (928, tpy['BLK']), (tx, tpy['BLK'])], BL)
    cable([iz('D27'), (536, iz('D27')[1]), (536, 754), (946, 754), (946, tpy['RES']), (tx, tpy['RES'])], RES)
    cable([iz('D26'), (524, iz('D26')[1]), (524, 770), (964, 770), (964, tpy['DC']), (tx, tpy['DC'])], DC)
    cable([iz('D25'), (512, iz('D25')[1]), (512, 786), (1018, 786), (1018, tpy['CS']), (tx, tpy['CS'])], CS)
    cable([(tx, tpy['VCC']), (1020, tpy['VCC']), (1020, 100), (1340, 100), (1340, R33)], C33)
    union(1340, R33, C33)
    cable([(tx, tpy['GND']), (1028, tpy['GND']), (1028, 112), (1360, 112), (1360, RG)], CGND)
    union(1360, RG, CGND)

    def led_der(n, color, x):
        x0, y0 = de(n)
        cable([(x0, y0), (x - 30, y0)], LED)
        resistencia(x - 50 + 30, y0, LED)
        led(x + 22, y0, color, 'der')
        cable([(x + 31, y0), (x + 48, y0)], CGND)
        bajar(x + 48, y0, 'GND')

    def led_izq(n, color, x):
        x0, y0 = iz(n)
        cable([(x0, y0), (x + 30, y0)], LED)
        resistencia(x + 20, y0, LED)
        led(x - 22, y0, color, 'izq')
        cable([(x - 31, y0), (x - 48, y0)], CGND)

    led_izq('D33', '#22c55e', 470)
    led_izq('D32', '#eab308', 470)
    led_izq('D12', '#ef4444', 470)
    cable([(422, iz('D32')[1]), (422, iz('D12')[1])], CGND)
    union(422, iz('D33')[1], CGND)
    bajar(422, iz('D12')[1], 'GND')
    union(422, iz('D12')[1], CGND)
    texto(452, iz('D32')[1] - 18, 'amarillo', 11, 600, GRIS, 'middle')
    texto(452, iz('D33')[1] + 26, 'verde', 11, 600, GRIS, 'middle')
    texto(452, iz('D12')[1] - 18, 'rojo', 11, 600, GRIS, 'middle')
    xb, yb4 = de('D23')
    cable([(xb, yb4), (852, yb4)], LED)
    add(f'<circle cx="866" cy="{yb4}" r="14" fill="#1e293b"/><circle cx="866" cy="{yb4}" r="4" fill="#64748b"/>')
    texto(866, yb4 - 22, 'buzzer pasivo', 11, 600, GRIS, 'middle')
    cable([(880, yb4), (884, yb4)], CGND)
    bajar(884, yb4, 'GND')

    cx0, cy0, cw, ch = 80, 520, 250, 150
    caja(cx0, cy0, cw, ch, 'ESP32-CAM (sin microSD)')
    add(f'<circle cx="{cx0 + 80}" cy="{cy0 + 70}" r="26" fill="#1e293b"/><circle cx="{cx0 + 80}" cy="{cy0 + 70}" r="10" fill="#475569"/>')
    pin(cx0 + cw, iz('D13')[1], 'GPIO13', 'der')
    pin(cx0 + 40, cy0 + ch, '5V', 'izq')
    pin(cx0 + 120, cy0 + ch, 'GND', 'izq')
    cable([(cx0 + cw, iz('D13')[1]), iz('D13')], CAM)
    cable([(cx0 + 40, cy0 + ch), (cx0 + 40, R5)], C5V)
    union(cx0 + 40, R5, C5V)
    cable([(cx0 + 120, cy0 + ch), (cx0 + 120, RG)], CGND)
    union(cx0 + 120, RG, CGND)
    texto(cx0 + 122, cy0 + 84, 'Disparo opcional:', 11, 600, GRIS)
    texto(cx0 + 122, cy0 + 100, 'la foto también', 11, 600, GRIS)
    texto(cx0 + 122, cy0 + 116, 'se pide por WiFi', 11, 600, GRIS)

    x, y = iz('VIN')
    cable([(x, y), (554, y)], C5V)
    bajar(554, y, '5V')
    x, y = iz('GND')
    cable([(x, y), (568, y)], CGND)
    bajar(568, y, 'GND')
    x, y = de('GND')
    cable([(x, y), (792, y)], CGND)
    bajar(792, y, 'GND')
    x, y = de('3V3')
    cable([(x, y), (806, y)], C33)
    bajar(806, y, '3V3')

    for yy, col, nom in ((R5, C5V, '5V'), (R33, C33, '3V3'), (RG, CGND, 'GND')):
        add(f'<line x1="36" y1="{yy}" x2="1384" y2="{yy}" stroke="{col}" stroke-width="5" stroke-linecap="round"/>')
        texto(1392, yy + 5, nom, 14, 800, col)

    leyenda = [(SDA, 'SDA/TXD (GPIO 16)'), (SCL, 'SCL/RXD (GPIO 17)'), (SCK, 'SCK (18)'), (MOSI, 'MOSI (21)'), (CS, 'CS (25)'), (DC, 'DC (26)'), (RES, 'RES (27)'), (BL, 'Brillo (14)'), (LED, 'LEDs 33/32/12 · buzzer 23'), (CAM, 'Disparo (13)')]
    lx, ly = 50, 892
    for col, t in leyenda:
        add(f'<line x1="{lx}" y1="{ly}" x2="{lx + 26}" y2="{ly}" stroke="{col}" stroke-width="5" stroke-linecap="round"/>')
        texto(lx + 34, ly + 5, t, 13, 600, TINTA)
        lx += 34 + len(t) * 6.9 + 12
    texto(50, 930, 'Los mismos 2 cables del PN532 sirven por I2C (switch 1 ON, 2 OFF) o por UART (los dos en OFF): el firmware detecta solo cuál usa. Igual que la placa de baquelita. Alimentación: USB de 5 V y 2 A.', 13, 600, GRIS)

    svg = f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}" font-family="Inter, Segoe UI, Arial, sans-serif">' + ''.join(p + encima) + '</svg>'
    os.makedirs(DOCS, exist_ok=True)
    ruta = os.path.join(DOCS, 'conexiones_v15.svg')
    with open(ruta, 'w', encoding='utf-8') as f:
        f.write(svg)
    try:
        import cairosvg
        cairosvg.svg2png(bytestring=svg.encode('utf-8'), write_to=os.path.join(DOCS, 'conexiones_v15.png'), output_width=W * 2, output_height=H * 2)
    except ImportError:
        pass
    print(ruta)


if __name__ == '__main__':
    main()
