# Lista de materiales del lector v5 (Delta)

Estos son los componentes del lector actual, los que ya pedimos. Los precios son aproximados en dólares (tiendas de Guayaquil o AliExpress) y cambian bastante: tómalos como referencia.

## 1. Electrónica de un lector

| Componente | Cantidad | Precio aprox. | Para qué |
| --- | --- | --- | --- |
| Seeed **XIAO ESP32S3 Sense** (con su placa de cámara OV2640) | 1 | $14 – $18 | Cerebro del lector: WiFi, 8 MB de PSRAM y la cámara de evidencia en la misma placa |
| Pantalla **IPS 2.0" ST7789** 240×320, SPI, 8 pines | 1 | $5 – $8 | Delta animado, el bot de la marca |
| Módulo NFC **PN532 V3** (rojo, con switches) | 1 | $8 – $12 | Lee y graba los llaveros; va en modo I2C |
| Anillo **WS2812B** de 12 LEDs | 1 | $2 – $4 | Luz de color detrás del difusor |
| LED **WS2812B** suelto (o una tira cortada de 1 LED) | 1 | $0,30 – $0,60 | LED de estado detrás de la guía de luz |
| Sensor de distancia **VL53L0X** | 1 | $3 – $6 | Despierta la pantalla y aplica "una presencia, una tarjeta" |
| Amplificador **MAX98357A** (I2S) | 1 | $3 – $6 | Saca el sonido de la XIAO |
| Parlante **8 Ω, 20 mm** | 1 | $1 – $2 | Las melodías de cada resultado |
| Resistencia **330 Ω** | 1 | $0,05 | En serie con el DIN del anillo |
| Condensador electrolítico **1000 µF, 6,3 V o más** | 1 | $0,30 | Junto al anillo, entre 5V y GND |
| Cables dupont cortos o cable fino para soldar | 1 juego | $3 – $5 | Mejor soldado dentro de la carcasa |
| Cargador **USB-C 5 V 2 A** + cable de datos corto | 1 | $5 – $8 | Alimentación. Muchos cables solo cargan: si la PC no ve la XIAO, cambia el cable |
| Llaveros **NTAG213** (o NTAG215) | 1 por estudiante | $0,30 – $1 c/u | Credencial firmada y ficha médica; también los lee cualquier celular |

**Subtotal de electrónica:** unos $45 – $70 por lector, con la cámara incluida.

## 2. Para la carcasa impresa

Las piezas están en `hardware/cad/v5_delta_pro_plus` (STL, STEP y el modelo de Fusion).

| Material | Para qué |
| --- | --- |
| PLA o PETG de color | Cuerpo, tapa panal, base, marco de pantalla, aro, árbol de mascotas y soporte de pared |
| PETG natural o translúcido | Difusor de la zona de toque y guía de luz de estado |
| TPU | Pies de la base y almohadillas del soporte de pared |
| Imanes de neodimio 6 × 3 mm | Base y soporte de pared magnéticos |
| Insertos térmicos y tornillos M3 | Tapa trasera y montaje de la electrónica |

Imprime primero la `probeta_de_tolerancias.stl` para ajustar los encajes a tu impresora.

## 3. Para el día de la competencia

- **Laptop** con el servidor (`INICIAR_NAVI.bat`).
- **Un WiFi propio** de 2.4 GHz: router pequeño o el hotspot de tu celular. El WiFi de los eventos suele pedir inicio de sesión en una página, y el lector no puede pasarla.
- Extensión eléctrica y regleta.
- Llaveros de repuesto ya registrados y un lector armado de respaldo si se puede.

## 4. Software

1. **Arduino IDE 2**: https://www.arduino.cc/en/software
2. Placa **esp32 de Espressif** 3.1 o más nueva, y en *Herramientas* la placa **XIAO_ESP32S3** con **PSRAM: OPI PSRAM**.
3. Librerías: **LovyanGFX**, **Adafruit PN532**, **Adafruit NeoPixel**, **Adafruit VL53L0X** y **ArduinoJson** (versión 7).

La guía paso a paso está en [`PROBAR_CON_LOS_MODULOS.md`](../PROBAR_CON_LOS_MODULOS.md). La lista del primer lector (ESP32 DevKit con OLED) quedó en [`legado/LISTA_DE_MATERIALES_V1.md`](legado/LISTA_DE_MATERIALES_V1.md).
