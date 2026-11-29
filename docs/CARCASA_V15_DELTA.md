# Lector N.A.V.I v1.5 "Delta mecánica"

La electrónica de la primera N.A.V.I en una carcasa Delta nueva, más grande y con mecanismos: ESP32 DevKit, PN532, pantalla TFT ST7789 de 2,0" (240 × 320, vertical), ESP32-CAM, 3 LEDs y buzzer. La pantalla muestra las mismas animaciones de N.A.V.I que la v5 (firmware `firmware/navi_esp32_tft/`). La placa base propia (PCB rev 2.0, ya en fabricación) es la mejora que viene.

Todo está en `hardware/cad/v15_delta_mecanica/`:

| Carpeta o archivo | Qué es |
| --- | --- |
| `navi_delta_v15.py` | Modelo paramétrico en CadQuery. Cambias una medida, lo ejecutas y se regeneran todas las piezas |
| `step/NAVI_v15_ensamble.step` | Ensamble completo con colores, cada pieza como componente. En Fusion: Archivo → Abrir → *Abrir desde mi equipo* |
| `step/*.step` | Cada pieza suelta, para editar en Fusion |
| `stl/*.stl` | Listas para el programa de impresión. Las que empiezan con `mod_` son bloques de referencia de los módulos electrónicos: no se imprimen |
| `render/` | Escena de Blender, animación y video de presentación |

Medidas del lector: 188 × 178 × 50 mm (con la tapa).

## Mecanismos

| Mecanismo | Cómo funciona |
| --- | --- |
| Tapa trasera con bisagra | 5 nudillos en el costado. El eje es una varilla de acero de 2 mm (o un trozo de filamento de 1,75 mm) de 85 mm. Abre hasta 120° sin chocar |
| Cierre magnético | 2 imanes de 6 × 3 mm en el cuerpo y 2 en la tapa, del lado contrario a la bisagra, más un tornillo M2 opcional en la punta |
| Difusor con bayoneta | Entra por las 3 muescas y se gira 30° hasta que hace clic. Se saca sin abrir la carcasa |
| Obturador de la cámara | Corre en un riel en T: tapa o destapa el lente con un dedo |
| Base inclinable | Horquilla con trinquete de 24 dientes (pasos de 15°, de −15° a +15°) y perillas moleteadas con tornillo M3 |
| Soporte encajable | La cuna es una sola pieza: bandeja bajo el lector, cubos del eje a los lados y aleta Delta atrás con 4 imanes. El lector baja, encaja en los 2 conos de centrado y la tapa se pega a la aleta |
| Bandeja interna | La ESP32 DevKit va en una bandeja atornillada con 2 M2, con rieles y pasacables. La placa de baquelita de 1 cara ocupa el mismo lugar y usa los mismos 2 postes |
| Árbol de mascotas | La horquilla tiene a la derecha el encaje de bayoneta para el árbol de llaveros de la v5 (delta, bloom, kuro, bean, nimbo, pebble) y a la izquierda una bandeja para dejar un llavero |

Revisión de choques hecha en el modelo (todas las piezas contra todas, con los módulos): sin interferencias. También se probó la tapa abriendo a 30°, 60°, 90° y 120°, y la base inclinada a −15° y +15°.

## Piezas e impresión

Ajustes base: capa de 0,2 mm, 3 perímetros, 20 % de relleno gyroid. Lo que cambia está en la tabla.

| Pieza | Material y color | Cara sobre la cama | Notas |
| --- | --- | --- | --- |
| `cuerpo_delta_frontal` + `linea_naranja` | PLA azul + PLA naranja | El frente | Se imprimen juntas como un solo objeto de 2 colores: la línea naranja es una incrustación de 0,6 mm en el frente |
| `tapa_trasera_bisagra_panal` | PLA o PETG grafito | La de afuera | Sin soportes |
| `banda_tpu` | TPU 95A negro | De pie | Se mete a presión en el canal del costado |
| `difusor_bayoneta` | PETG natural | El frente | 100 % de relleno, capa de 0,16 mm |
| `aro_de_color`, `obturador_camara`, `perilla_izquierda`, `perilla_derecha` | PLA naranja | Plana | Capa de 0,12 mm |
| `marco_tft` | PLA plata | El frente | Capa de 0,12 mm. Sujeta la TFT de 2,0" con la ventana de 31 × 41 mm |
| `guias_de_luz_x3` (o `guia_luz_verde`, `guia_luz_amarilla`, `guia_luz_roja`) | PETG transparente | De pie | 100 % de relleno |
| `bandeja_esp32` | PLA blanco | Plana | |
| `base_cuna_encajable` | PLA blanco | La de abajo | Soportes solo desde la cama, para los cubos del eje |
| `base_horquilla` | PLA blanco | La de abajo | Sin soportes |
| `placa_de_aula` | PLA grafito + blanco | Acostada | Cambia el texto en `name_plate()` |
| Llaveros y árbol de mascotas | Los de la v5 | Como en `CARCASA_Y_LLAVEROS.md` | Sticker NTAG213 de 25 mm en cada llavero |

## Qué comprar además de la electrónica

| Cosa | Cantidad | Dónde va |
| --- | --- | --- |
| Imanes de neodimio 6 × 3 mm | 12 | 2 cuerpo, 2 tapa (cierre), 4 tapa por fuera, 4 aleta de la cuna |
| Insertos térmicos M2 × 4 × 3,2 | 3 | 2 postes de la bandeja y 1 en la punta |
| Tornillos M2 × 6 | 3 | Bandeja y punta |
| Insertos térmicos M3 | 2 | Cubos de la cuna |
| Tornillos M3 × 16 | 2 | Perillas |
| Varilla de acero de 2 mm × 85 mm | 1 | Eje de la bisagra |
| Resistencias 220 Ω | 3 | Una por LED |

## Conexiones

| Módulo | Pin | ESP32 DevKit |
| --- | --- | --- |
Son los pines de la placa de baquelita (`docs/PCB_BAQUELITA_V15.md`). Si cableas con jumpers, usa los mismos.

| Módulo | Pin | ESP32 DevKit |
| --- | --- | --- |
| PN532 | SDA/TXD · SCL/RXD | GPIO 16 · 17 (los mismos 2 cables sirven por I2C con switch 1 ON y 2 OFF, o por UART con los dos en OFF; el firmware detecta cuál) |
| PN532 | VCC / GND | 3V3 / GND |
| TFT ST7789 2,0" | SCL (SCK) / SDA (MOSI) | GPIO 18 / 21 |
| TFT ST7789 2,0" | CS / DC / RES / BLK | GPIO 25 / 26 / 27 / 14 |
| TFT ST7789 2,0" | VCC / GND | 3V3 / GND |
| LED verde / amarillo / rojo | ánodo con 220 Ω | GPIO 33 / 32 / 12 |
| Buzzer pasivo | + | GPIO 23 |
| ESP32-CAM | disparo (a su GPIO 13) | GPIO 13 |
| ESP32-CAM | 5V / GND | VIN / GND |

Diagrama: `docs/img/conexiones_v15.png`. Más detalle en `docs/legado/CONEXIONES_V1_ESP32.md` (pines de la versión anterior).

## Extras opcionales

Se pueden volver a poner sin cambiar pines de lo demás:

| Extra | Conexión | En `config.h` |
| --- | --- | --- |
| Sensor VL53L0X (despierta solo al acercarse) | SDA 16, SCL 17, VIN 3V3, GND (dirección 0x29; solo con el PN532 en modo I2C, comparte el bus) | `USE_PRESENCE_SENSOR 1` y la librería Adafruit VL53L0X |
| Anillo WS2812 de 12 LEDs | DIN al GPIO 15 con 330 Ω en serie, 5V a VIN, GND | Pide la versión del firmware con anillo |

## Armado

1. Calienta y mete los insertos M2 y M3.
2. Pega los imanes con una gota de CA. Revisa la polaridad antes: la tapa tiene que atraer al cuerpo y a la aleta de la cuna.
3. En el frente: guías de luz, marco de la TFT y obturador (va en su riel antes de cerrar). Luego el difusor con bayoneta y el aro de color.
4. Por dentro: la TFT en el marco, el PN532 en sus guías detrás del difusor, ESP32-CAM en su cuna con el lente en el agujero, buzzer, LEDs y el conector USB-C de alimentación.
5. Atornilla la bandeja con la ESP32 DevKit (o la placa de baquelita con la DevKit soldada en zócalos) y conecta todo según la tabla de conexiones.
6. Mete la varilla de la bisagra, cierra la tapa y pon la banda de TPU.
7. Arma la base: la cuna entre los brazos de la horquilla, tornillos M3 por las perillas. Afloja la perilla derecha para cambiar la inclinación.
