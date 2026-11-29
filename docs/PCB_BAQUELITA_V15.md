# Placa de baquelita de 1 cara · lector N.A.V.I v1.5

Placa casera para la carcasa Delta v1.5. Se hace con baquelita virgen de una cara pintada de negro: el láser quema la pintura donde el cobre tiene que irse y el ácido se lleva ese cobre. Ocupa el lugar de la bandeja interna, se atornilla en los mismos 2 postes M2 y lleva solo lo que ya tiene el lector: ESP32 DevKit, PN532, pantalla TFT de 2,0", ESP32-CAM, 3 LEDs y buzzer.

![Vista de la placa](img/PCB_BAQUELITA_V15_vista.png)

Medidas: 125 × 60 mm (entra en una baquelita de 10 × 15 cm). Muesca abajo para el USB de la DevKit y 2 agujeros de montaje a 116 mm entre centros.

## Archivos

Todo está en `hardware/pcb/navi_placa_baquelita_v15/`. Los dos archivos para grabar tienen el mismo marco de 133 × 68 mm, así que las dos caras quedan alineadas:

| Archivo | Para qué |
| --- | --- |
| `navi_placa_baquelita_v15_1_COBRE_laser_negativo_espejo.pdf` (y `.svg`, `_1200dpi.png`) | **Cara 1, el cobre, con plano de tierra.** Negativo y en espejo, para la pintura negra |
| `navi_placa_baquelita_v15_1B_COBRE_sin_plano_negativo_espejo.pdf` (y `.svg`, `_1200dpi.png`) | **Cara 1, el cobre, sin plano** (como la placa de la casa inteligente): todo negro menos pistas, pads, dibujos y una línea fina de contorno para cortar. Usa esta **o** la de arriba, no las dos |
| `navi_placa_baquelita_v15_2_COMPONENTES_laser_serigrafia.pdf` (y `.svg`, `_1200dpi.png`) | **Cara 2, el plástico (sin cobre).** Nombres de pines, contornos, logo y bots. Normal, sin espejo |
| `navi_placa_baquelita_v15_referencia_cobre_positivo_vista_superior.png` | Cómo queda el cobre visto desde arriba (para revisar) |
| `navi_placa_baquelita_v15_serigrafia_componentes.png` | Guía de dónde va cada pieza |
| `navi_placa_baquelita_v15_vista.png` y `_vista_sin_plano.png` | Vista de los dos lados de cada versión |
| `navi_placa_baquelita_v15_taladros.csv` | Posición y broca de cada agujero |
| `navi_placa_baquelita_v15.kicad_pcb`, `.kicad_pro` y `_easyeda.zip` | Proyecto para EasyEDA (el zip es el que se importa) |

Los genera `tools/pcb/generar_placa_baquelita.py`. Si cambias algo en `baquelita_placa.py`, lo vuelves a ejecutar y salen todos otra vez con la revisión de reglas incluida.

## Colores de los archivos

| Color | Cara 1 (cobre) | Cara 2 (plástico) |
| --- | --- | --- |
| Negro | El láser quema la pintura → el ácido se come ese cobre | El láser marca el plástico |
| Blanco | Queda pintura → queda cobre (pistas, pads, tierra y dibujos) | No se toca |
| Rojo | Contorno de corte: capa sin salida | No hay |
| Azul | Marco de 133 × 68 mm: capa sin salida, solo para alinear | Igual |

La cara 1 ya está **en espejo** y se graba con el cobre hacia el láser. Si tu programa graba el blanco en vez del negro, invierte la imagen, no la espejes otra vez. La cara 2 va normal.

## Materiales

Solo lo que ya tiene el lector, más lo mínimo para conectarlo:

| Cosa | Cantidad | Dónde |
| --- | --- | --- |
| Baquelita virgen de 1 cara (FR2 o FR4, 1,6 mm, cobre de 35 µm) | 1 de 10 × 15 cm | Se corta a 133 × 68 mm |
| ESP32 DevKit V1 (30 pines) | 1 | U1, en 2 tiras hembra de 1 × 15 |
| PN532, TFT 2,0", ESP32-CAM, 3 LEDs, buzzer pasivo | los del lector | con cables Dupont a sus conectores |
| Resistencias 220 Ω | 3 | R1, R2, R3 (una por LED, ya estaban en la lista) |
| Tira hembra 1 × 15 | 2 | Zócalo de la DevKit |
| Tira macho de 2,54 mm | 23 pines | J1 (8), J2 (4), J3 (2), J4 (4), J5 (2), J6 (3) |

No lleva fusible, transistor ni capacitores.

## Conectores

| Conector | Pines (del 1 al último) | Va a |
| --- | --- | --- |
| J1 PANTALLA TFT | BLK, RES, DC, CS, VCC, GND, SCL, SDA | Los pines del mismo nombre de la TFT |
| J2 NFC PN532 | VCC, GND, SDA, SCL | PN532. SDA es también TXD y SCL es RXD: los mismos cables sirven por I2C o por UART |
| J3 5V | GND, 5V | Conector USB-C de alimentación de la carcasa (opcional: si alimentas por el USB de la DevKit, no lo uses al mismo tiempo) |
| J4 LEDS | GND, R, V, A | Cátodos de los 3 LEDs a GND; ánodos a R (rojo), V (verde) y A (amarillo). Las resistencias ya están en la placa |
| J5 BUZZER | GND, SIG | Buzzer pasivo |
| J6 CAMARA | 5V, GND, IO13 | ESP32-CAM: 5V, GND y su GPIO 13 |

El pin 1 de cada conector está marcado con una raya en la serigrafía.

## Pines de la ESP32

| Función | GPIO |
| --- | --- |
| TFT SCK / MOSI | 18 / 21 |
| TFT CS / DC / RES / BLK | 25 / 26 / 27 / 14 |
| PN532 SDA-TXD / SCL-RXD | 16 / 17 |
| LED verde / amarillo / rojo | 33 / 32 / 12 |
| Buzzer | 23 |
| Disparo ESP32-CAM | 13 |

El firmware `firmware/navi_esp32_tft/` ya tiene estos pines en `config.h`. Se eligieron para que todas las pistas entren en una sola cara sin puentes.

## Reglas de la placa

| Regla | Valor |
| --- | --- |
| Pista de señal | 0,9 mm |
| Pista de 5V, 3V3 y GND | 1,3 mm |
| Separación mínima entre cobres | 0,6 mm (plano de tierra: 0,8 mm) |
| Cobre al borde | 1 mm |
| Pads de tiras | óvalo 1,8 × 2,8 mm |
| Pads de resistencias | Ø 2,3 mm |
| Zona de la antena | Sin plano de tierra debajo de la antena de la ESP32 |

Revisión hecha con el generador: 0 errores de separación y todas las redes conectadas solo con pistas (la tierra también tiene pistas a todos los conectores, así que la versión sin plano funciona igual). En EasyEDA el DRC tampoco marcó errores.

## Brocas

| Broca | Agujeros | Para |
| --- | --- | --- |
| 0,8 mm | 6 | Resistencias |
| 1,0 mm | 53 | Tiras de pines y zócalo de la DevKit |
| 2,5 mm | 2 | Montaje M2 |

## Especificaciones del láser

Son valores para empezar. Antes de la placa, haz una prueba en un pedazo pintado con *Laser Tools → Material Test* de LightBurn y usa la combinación más rápida que deje el cobre limpio.

| | Láser de diodo 5–10 W | Láser CO2 40–60 W |
| --- | --- | --- |
| Cara 1, quitar pintura | Fill, 2000–3000 mm/min, 60–80 %, 1–2 pasadas | Fill, 250–350 mm/s, 15–22 %, 1 pasada |
| Cara 2, marcar plástico | Fill, 3000 mm/min, 25–40 %, 1 pasada | Fill, 350–400 mm/s, 10–14 %, 1 pasada |
| Intervalo de línea | 0,08–0,1 mm (254–318 LPI) | 0,08 mm |
| Tiempo aproximado | 30–40 min por pasada (la versión sin plano quema más) | 5–8 min |
| Modo | Bidireccional, overscan 2,5 % | Igual |
| Enfoque | Sobre la superficie de la placa | Igual |
| Aire | Air assist encendido | Igual |

En LightBurn: importa el SVG o el PDF (ya vienen a 133 × 68 mm), deja el negro en *Fill* y apaga la salida de las capas roja y azul. Usa el extractor: el humo de la baquelita y de la pintura es tóxico.

## Paso a paso

1. **La DevKit ya está revisada:** la tuya (30 pines, USB-C) tiene las filas a 25,4 mm y el mismo orden de pines que la placa. D16 y D17 son RX2 y TX2.
2. Corta la baquelita a **133 × 68 mm** exactos, con los bordes rectos. Lija el cobre con lija fina o lana de acero y límpialo con alcohol.
3. Pinta el cobre con 2 capas finas de pintura negra mate en aerosol y deja secar 1 hora.
4. Pon en la cama del láser una escuadra (dos reglas pegadas en L) y apoya la placa en la esquina, con el cobre hacia arriba. Alinea el marco azul del archivo con esa esquina usando *Frame* en LightBurn.
5. Graba la **cara 1**. Quita el polvo con una brocha seca y revisa con lupa que no haya pistas unidas.
6. Ataca en cloruro férrico tibio moviendo el recipiente hasta que se vaya el cobre al descubierto. Luego quita la pintura con thinner o acetona.
7. Perfora con las brocas de la tabla, usando los puntos como guía.
8. **Voltea la placa como una página de libro** (de izquierda a derecha, sin girarla) y apóyala en la misma esquina de la escuadra, con el plástico hacia arriba.
9. Graba la **cara 2**. Los círculos tienen que quedar alrededor de los agujeros; si no, mueve la placa antes de grabar todo.
10. Corta por el contorno y lima los bordes y la muesca.
11. Revisa con el multímetro que 5V, 3V3 y GND no estén en corto entre ellos.
12. Suelda primero las resistencias, luego las tiras hembra de la DevKit y al final las tiras macho.

## EasyEDA

EasyEDA Pro: *Archivo → Importar → KiCad* y elige el `.kicad_pcb`. Al abrirlo, rellena el plano de tierra con *Shift + B*. La placa es de una sola capa: todo el cobre está en la capa inferior (B.Cu) y los componentes van arriba.

Si cambias algo en EasyEDA y quieres sacar otro archivo para el láser, exporta la capa inferior en PDF o SVG **en espejo y en negativo**, con los agujeros visibles.
