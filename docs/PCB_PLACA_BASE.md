# Placa base del lector v5 (rev 2.0)

Una PCB de 2 capas que va detrás de los módulos, dentro del cuerpo Delta. La XIAO se enchufa encima y cada módulo se conecta con un cable JST-XH, que tiene una sola posición posible. Así no quedan cables sueltos ni soldaduras al aire.

![Vista 3D en EasyEDA Pro](../hardware/pcb/navi_placa_base/vista_3d_easyeda.jpg)

![Cara de arriba y cara de abajo](../hardware/pcb/navi_placa_base/vista_previa.png)

| | |
| --- | --- |
| Tamaño | 68 × 131,5 mm, 2 capas, 1,6 mm, 1 oz |
| Forma | Recortada a la silueta interior del cuerpo Delta, sin tocar los postes de los tornillos, la salida del cable, el parlante ni el VL53L0X |
| Altura | Cara de abajo a 5,5 mm de la tapa; cara de arriba a 7,1 mm |
| Pistas | 0,4 mm, separación 0,2 mm, vías de 0,6/0,3 mm. Planos de GND en las dos caras |
| Ruteo | Automático en EasyEDA Pro: 192 pistas, 2 vías, 100 % conectado. DRC sin errores |
| Cara de arriba | Los seis bots rellenos en blanco, "N.A.V.I" en Inter Display Bold con "Near · Action · Vital · Interface" debajo, nombre de cada conector (PANTALLA, AUDIO, ANILLO LED, NFC, VL53L0X), nombre de cada pin, zonas "PROTECCION" y "NIVEL 5V", LED "PWR" y línea blanca en el borde |
| Cara de abajo | El Delta grande dentro de un anillo con marcas, "N.A.V.I", un código QR al repositorio, los créditos del equipo y del colegio, "Toca. Listo.", el mapa de conectores y "rev 2.0". Todo está espejado para que se lea mirando la placa por detrás |
| Costo en JLCPCB | 8,40 USD por 5 placas azules (8,06 USD en verde), sin envío |

## Qué cambió en la rev 2.0

Revisé todas las conexiones contra los pines de la XIAO y de cada módulo. Todo estaba bien conectado, pero faltaban dos cosas importantes:

| Problema | Solución |
| --- | --- |
| La XIAO saca los datos del anillo a 3,3 V y el WS2812B, alimentado con 5 V, necesita al menos 3,5 V para leer un "1". Podía fallar o parpadear | U2, un 74AHCT125, sube la señal D0 a 5 V antes de R1 |
| El 5 V del USB iba directo al anillo y al amplificador. Un corto en un cable podía dañar el USB de la XIAO o de la PC | F1, fusible reseteable de 1,1 A, entre el USB y todo lo demás. D1, diodo TVS SA5.0A, recorta picos de tensión |
| Solo había un condensador grande, el del anillo | C5 (10 µF) junto al NFC, C6 (100 µF) junto al amplificador y C7 (100 nF) junto a U2 |
| No había forma de ver si la placa tenía energía ni dónde medir | D2, LED verde con R4 de 330 Ω en 3V3, y TP1, TP2 y TP3 (5V, 3V3 y GND) para el multímetro |
| Los nombres de los pines de J2, J3 y J4 se salían del borde | J3 bajó a (29,5; 26) con los nombres a la izquierda, y en J2 y J4 los nombres van arriba |

La red que sale de la XIAO ahora se llama VBUS y pasa por F1 para convertirse en +5V. C4 filtra VBUS.

## Archivos

En [`hardware/pcb/navi_placa_base`](../hardware/pcb/navi_placa_base):

- `Gerber_navi_placa_base_v5_rev2.zip`: el que hay que pedir en JLCPCB, PCBWay o cualquier fábrica. Se sube tal cual.
- `Gerber_navi_placa_base_v5.zip`: la rev 1.0, sin protecciones. Ya no se usa.
- `navi_placa_base.kicad_pro`, `.kicad_sch` y `.kicad_pcb`: el proyecto en formato KiCad. EasyEDA Pro lo importa con *Import KiCad* usando `navi_placa_base_kicad_v2.zip`.
- `tools/pcb/generar_placa_base.py`: genera el proyecto desde cero. Las posiciones de cada pieza están en la lista `PIEZAS`.
- `tools/pcb/arte_placa.py`: dibuja los bots con las mismas formas de `backend/public/bots.js`, el arte de la cara de abajo y el código QR.

El proyecto ruteado de EasyEDA Pro es `NAVI_placa_base_v5_rev2_final` y queda en la carpeta de proyectos de EasyEDA, en la PC. `NAVI_placa_base_v5`, `NAVI_placa_base_v5_bots`, `NAVI_placa_base_v5_final` y `NAVI_placa_base_v5_rev2` son versiones anteriores y se pueden borrar.

## Conectores

| Ref | Va a | Pines (del 1 al último) |
| --- | --- | --- |
| U1 | XIAO ESP32S3 Sense | Dos tiras hembra 1×7 de 8,5 mm. El USB-C mira hacia abajo, hacia la salida del cable |
| J1 | Pantalla ST7789 | GND, VCC (3V3), SCL, SDA, RES (3V3), DC, CS, BLK. Mismo orden que el módulo NULLLAB: cable directo |
| J2 | PN532 (I2C) | GND, VCC (3V3), SDA, SCL |
| J3 | VL53L0X | VIN (3V3), GND, SCL, SDA |
| J4 | Anillo WS2812B | 5V, DIN (D0 → U2 → R1 de 330 Ω), GND. El LED de estado va encadenado a DOUT del anillo |
| J5 | MAX98357A | LRC, BCLK, DIN, GAIN, SD, GND, VIN (5V). GAIN y SD quedan libres. El parlante va al borne del módulo |

R2 y R3 (4,7 kΩ) son las resistencias pull-up del bus I2C. C1 (1000 µF) es la reserva para el anillo LED. C2 y C3 (100 nF) filtran 3V3. H1, H2 y H3 son agujeros M2 conectados a GND.

En U2 solo se usa la primera compuerta (entrada 1A, salida 1Y). Las otras tres tienen las entradas y los OE a GND para que no queden flotando.

## Lista de materiales de la placa

| Cantidad | Pieza |
| --- | --- |
| 1 | PCB (Gerber de arriba) |
| 2 | Tira hembra 1×7, paso 2,54, alto 8,5 mm |
| 1 de cada uno | Conector JST-XH vertical de 8, 7, 3 y 4 pines (2 de 4 pines), con sus cables |
| 1 | 74AHCT125N (DIP-14) y un zócalo DIP-14 |
| 1 | Fusible reseteable PTC 1,1 A, radial, paso 5 mm, de máximo 7,4 mm de ancho y 14,2 mm de alto: RUEF110 o RUEF110S. El RXEF110 (12,8 × 17,5 mm) no entra: choca con el cuerpo y con la pantalla |
| 1 | Diodo TVS SA5.0A, DO-15 |
| 1 | LED verde de 3 mm |
| 2 | Resistencia 330 Ω, 1/4 W (R1 y R4) |
| 2 | Resistencia 4,7 kΩ, 1/4 W |
| 1 | Condensador electrolítico 1000 µF 10 V, Ø8 mm, máximo 12 mm de alto, paso 3,5 mm |
| 1 | Condensador electrolítico 100 µF 10 o 16 V, Ø5 o Ø6,3 mm, máximo 11 mm de alto |
| 1 | Condensador electrolítico 10 µF 16 V, Ø4 o Ø5 mm, máximo 7 mm de alto |
| 4 | Condensador cerámico 100 nF, paso 5 mm |
| 3 | Pin de prueba o un trozo de alambre en lazo (TP1 a TP3) |
| 3 | Tornillo M2 × 6 |

## Armado

1. Suelda primero lo más bajo: resistencias, D1 (la franja va hacia arriba, hacia F1), condensadores cerámicos y el zócalo de U2 con la muesca a la izquierda.
2. Después el LED D2 (la pata corta va al cuadrado), F1, los puntos de prueba, los conectores JST-XH y las dos tiras hembra.
3. Por último los electrolíticos C1, C5 y C6, respetando el "+".
4. Corta las patas que salen por abajo a 1 mm o menos: la placa queda a 1,5 mm de la tapa.
5. Pon el 74AHCT125 en el zócalo, con el punto del pin 1 hacia la muesca.
6. En la XIAO suelda tiras macho con las patas hacia abajo, y enchúfala con el USB-C mirando hacia abajo.
7. Antes de conectar los módulos, alimenta por USB: D2 se tiene que prender. Mide 5 V entre TP1 y TP3, y 3,3 V entre TP2 y TP3.
8. Conecta los cables uno por uno siguiendo la tabla.

## Encaje verificado en 3D

`tools/pcb/verificar_encaje.py` arma la placa en 3D con todo lo que lleva encima y debajo y la cruza con las piezas que se imprimen y con los módulos:

| Pieza de la placa | Medida usada |
| --- | --- |
| PCB | 1,6 mm, de 5,5 a 7,1 mm sobre la tapa |
| Tiras hembra de la XIAO | 8,5 mm de alto |
| Conectores JST-XH con el cable enchufado | 9,8 mm de alto |
| U2 en su zócalo | 8,5 mm de alto |
| F1 | 8 × 3,2 × 12 mm |
| C1 / C6 / C5 | Ø8,4 × 12 / Ø6,7 × 11 / Ø5,4 × 7 mm |
| D1 acostado / D2 / puntos de prueba | 3,8 / 6 / 5 mm de alto |
| Soldaduras de abajo | 1,2 mm |

Resultado contra el cuerpo Delta, la tapa, la junta TPU, el protector USB-C, el PN532, la XIAO, la pantalla, el parlante, el VL53L0X, el anillo LED, la cámara y la guía de luz: **ningún choque**.

- U2, C5 y los puntos de prueba quedan debajo del PN532, que tiene 11 mm libres. C5 pasa a 0,6 mm de los pines del PN532 y U2 a 0,2 mm de su tira de pines, sin tocarlos.
- C6 queda fuera del PN532, entre J5 y U2, donde hay 17 mm libres.
- La XIAO queda apoyada justo sobre las tiras hembra, a 15,6 mm: la misma altura que tiene en el modelo.
- Las soldaduras de abajo quedan a 0,3 mm de la tapa: corta las patas a 1 mm o menos.
- Nada alto queda entre x = -7 y x = 7 debajo de la XIAO, por donde pasa el cable USB-C.

## El envío más barato

Cotización de JLCPCB del 16 de noviembre de 2026 para 5 placas azules (0,27 kg con la caja):

| Ruta | Envío desde China | Lo que sigue | Total aproximado |
| --- | --- | --- | --- |
| Al casillero de Easton, Pensilvania (Global Standard Direct Line, 8 a 10 días hábiles) | 9,05 USD | Arancel de EE. UU. 0 a 2,94 USD, impuesto de venta unos 1 USD, casillero 7 USD (1 lb), tasa 4x4 de Ecuador 20 USD | **46 a 49 USD** |
| Directo a Ecuador (FedEx, la más barata) | 36,37 USD | Desaduanización del courier en Ecuador (la última vez, unos 45 USD) | 85 a 90 USD |

Al casillero se ahorran unos 40 USD. Para aprovecharlo mejor:

- Pide los componentes nuevos (74AHCT125N, PTC, SA5.0A, electrolíticos) al mismo casillero y pide que los consoliden en un solo paquete: la tasa de 20 USD es por paquete.
- El paquete tiene que quedar en 4 kg o menos y 400 USD o menos para entrar como 4x4.
- En JLCPCB elige Global Standard Direct Line. Las otras opciones a EE. UU. (UPS, DHL o FedEx) cuestan de 26 a 32 USD.

## Postes en la tapa

La tapa trasera tiene tres postes M2 justo debajo de H1 (-28, 70), H2 (28, 70) y H3 (0, 113), en coordenadas del cuerpo (mm):

| | |
| --- | --- |
| Isla maciza | Ø7 mm, ocupa todo el grosor de la tapa (el panal tenía huecos justo ahí) |
| Poste | Ø4,8 mm, de 4 a 5,5 mm: la placa se apoya encima |
| Agujero | Ø1,7 mm, de 4,5 mm de hondo: el tornillo M2 hace su propia rosca en el plástico. No atraviesa la cara de afuera |
| Tornillos | 3 × M2 × 6 de cabeza redonda (los mismos del kit de insertos), desde arriba de la placa |

La tapa se imprime con la cara de afuera sobre la cama, así que los postes crecen hacia arriba y no necesitan soportes. La cama 02 de la Creator 5 Pro ya trae la tapa nueva. La verificación 3D no da choques: la placa toca solo la punta de los tres postes.

`tools/fusion/postes_tapa.py` hace estos postes en Fusion. Se corre desde *Comandos de texto* en modo Py.
