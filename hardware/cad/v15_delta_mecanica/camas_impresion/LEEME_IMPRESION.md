# N.A.V.I v1.5 · Camas de impresión

Para la Flashforge Creator 5 Pro (cama de 256 × 256 mm, 4 cabezales). Cada carpeta es una cama: tiene un `.3mf` con todo ya acomodado y orientado, y el `.stl` de cada pieza por si lo quieres armar a mano. El nombre del `.stl` dice el filamento (`__azul`, `__naranja`…).

En Orca-Flashforge abre el `.3mf` de la cama, asigna el filamento de cada pieza según la tabla (E1, E2…) y lamina.

| Cama | Piezas | Filamentos (cabezal) | Notas |
| --- | --- | --- | --- |
| 01 frente | Cuerpo frontal con la línea naranja incrustada, aro de color, obturador, 2 perillas, difusor, 3 guías de luz, marco de la pantalla | E1 azul · E2 naranja · E3 blanco · E4 plata | El cuerpo y la línea son una sola pieza de 2 partes: asigna azul al cuerpo y naranja a la línea. Sale todo el frente en una impresión |
| 02 tapa trasera | Tapa trasera con bisagra y panal, placa del aula, llavero Kuro | E1 negro | |
| 03 base horquilla | Base horquilla | E1 blanco | Mide 254 mm: apaga la falda (skirt) y el borde (brim) |
| 04 cuna | Cuna encajable, llaveros Nimbo y Pebble | E1 blanco · E2 verde | |
| 05 banda TPU | Banda de TPU | E1 TPU | Sola en la cama, despacio |
| 06 árbol y llaveros | Árbol de mascotas, llaveros Delta, Bloom y Bean | E1 gris · E2 azul · E3 naranja · E4 café | El árbol mide 193,5 mm de alto |

## Ajustes recomendados

| Pieza | Capa | Paredes | Relleno | Soportes |
| --- | --- | --- | --- | --- |
| Cuerpo frontal | 0,2 mm | 4 | 20 % giroide | Árbol, solo desde la cama |
| Tapa trasera | 0,2 mm | 3 | 15 % | Árbol, solo desde la cama |
| Base horquilla y cuna | 0,2 mm | 4 | 20 % giroide | Árbol, solo desde la cama |
| Árbol de mascotas | 0,2 mm | 3 | 20 % | Árbol + borde (brim) de 5 mm |
| Llaveros | 0,16 mm | 3 | 20 % | No |
| Difusor, aro, marco, obturador, perillas | 0,16 mm | 3 | 20 % | No |
| Guías de luz | 0,16 mm | 2 | 100 % | No (mejor en PLA o PETG transparente/natural) |
| Banda TPU | 0,2 mm | 3 | 15 % | No · 25–35 mm/s, retracción baja |

El frente y el difusor van con la cara visible hacia la cama: la placa PEI texturizada les deja el acabado. La tapa trasera también va con la cara de afuera hacia abajo.

No incluí la bandeja de la ESP32 porque ahora va la placa de baquelita en esos mismos postes.
