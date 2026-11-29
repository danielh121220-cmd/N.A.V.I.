import os
import struct
import sys
from PIL import Image, ImageDraw, ImageFont

BASE = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'inter') + os.sep
SALIDA = sys.argv[1] if len(sys.argv) > 1 else os.path.join(os.path.dirname(__file__), '..', '..', 'firmware', 'navi_xiao_s3', 'fuentes.h')

TEXTO = [chr(c) for c in range(0x20, 0x7F)] + list('¡¿°·áéíóúñüÁÉÍÓÚÑÜ…')

FUENTES = [
    ('fuente17', 'Inter-SemiBold.otf', 17, TEXTO),
    ('fuente22', 'Inter-SemiBold.otf', 22, TEXTO),
    ('fuente30', 'InterDisplay-Bold.otf', 30, TEXTO),
]


def vlw(ruta, tam, caracteres):
    f = ImageFont.truetype(ruta, tam)
    asc, desc = f.getmetrics()
    glifos = []
    for ch in sorted(set(caracteres), key=ord):
        avance = int(round(f.getlength(ch)))
        if ch == ' ':
            glifos.append((ord(ch), 0, 0, avance, 0, 0, b''))
            continue
        x0, y0, x1, y1 = f.getbbox(ch, anchor='ls')
        w, h = max(0, x1 - x0), max(0, y1 - y0)
        if w == 0 or h == 0:
            glifos.append((ord(ch), 0, 0, avance, 0, 0, b''))
            continue
        img = Image.new('L', (w, h), 0)
        ImageDraw.Draw(img).text((-x0, -y0), ch, font=f, fill=255, anchor='ls')
        glifos.append((ord(ch), h, w, avance, -y0, x0, img.tobytes()))
    cab = struct.pack('>6i', len(glifos), 11, tam, 0, asc, desc)
    tabla = b''.join(struct.pack('>7i', u, h, w, a, dy, dx, 0) for u, h, w, a, dy, dx, _ in glifos)
    mapas = b''.join(g[6] for g in glifos)
    return cab + tabla + mapas


def main():
    partes = ['#pragma once', '#include <Arduino.h>', '']
    for nombre, archivo, tam, chars in FUENTES:
        datos = vlw(BASE + archivo, tam, chars)
        filas = []
        for i in range(0, len(datos), 24):
            filas.append('  ' + ','.join('0x%02X' % b for b in datos[i:i + 24]))
        partes.append('const uint8_t %s[] PROGMEM = {' % nombre)
        partes.append(',\n'.join(filas))
        partes.append('};')
        partes.append('const uint32_t %s_len = %d;' % (nombre, len(datos)))
        partes.append('')
        print(nombre, len(datos), 'bytes')
    with open(SALIDA, 'w') as fh:
        fh.write('\n'.join(partes))


if __name__ == '__main__':
    main()
