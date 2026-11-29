# Lector N.A.V.I con ESP32 DevKit y pantalla TFT

Firmware `lector-5.0-esp32tft` para la carcasa v1.5 Delta: ESP32 DevKit clásico, PN532, TFT ST7789 de 2,0" (240 × 320, vertical), ESP32-CAM, 3 LEDs y buzzer pasivo. Usa el mismo motor de animaciones de la v5 (el bot Delta, el brillo de color, los textos y los chips con iconos), adaptado a pantalla vertical y a una placa sin PSRAM: dibuja la pantalla en franjas de 32 líneas y solo envía las que cambiaron.

## Arduino IDE

| Ajuste | Valor |
| --- | --- |
| Placas | esp32 de Espressif, versión 3.x |
| Placa | ESP32 Dev Module |
| Partition Scheme | Huge APP (3MB No OTA/1MB SPIFFS) |
| Librerías | LovyanGFX, Adafruit PN532, ArduinoJson |

`mis_datos.h` (WiFi) y `servidor.h` (lo crea INICIAR_NAVI) se copian desde `navi_xiao_s3`: son los mismos y no se suben al repositorio.

## Pines

Están en `config.h`. Conexiones completas en `docs/CARCASA_V15_DELTA.md`.

| Qué | GPIO |
| --- | --- |
| PN532 SDA/TXD y SCL/RXD (I2C o UART, mismos cables) | 16 y 17 |
| TFT SCK / MOSI / CS / DC / RES / BL | 18 / 21 / 25 / 26 / 27 / 14 |
| LED verde / amarillo / rojo | 33 / 32 / 12 |
| Buzzer | 23 |
| Disparo ESP32-CAM | 13 |

Son los pines de la placa de baquelita de 1 cara (`hardware/pcb/navi_placa_baquelita_v15`). La MOSI de la pantalla va por la matriz de GPIO, por eso `TFT_SPI_HZ` está en 27 MHz.

El lector prueba el PN532 por I2C y por UART al encender (los dos por los GPIO 16 y 17), usa el que responda y lo recuerda. Si los colores salen invertidos, cambia `TFT_INVERTIR` a `false`.

## LEDs

| Estado | LEDs |
| --- | --- |
| Esperando, con servidor | Verde suave que respira |
| Esperando, sin servidor | Amarillo |
| Sin WiFi | Rojo suave |
| Leyendo | Los tres corren |
| Puntual | Verde fuerte |
| Atraso o revisión | Amarillo fuerte |
| No registrado o error | Rojo que parpadea |
