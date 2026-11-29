# Conexiones del lector N.A.V.I v5 (XIAO ESP32S3 Sense)

Este es el lector actual, el de la carcasa triangular Delta. Todos los pines están en `firmware/navi_xiao_s3/config.h` por si necesitas cambiarlos.

![Diagrama de conexiones](conexiones.png)

Versión vectorial para imprimir: `conexiones.svg`. El primer lector (ESP32 DevKit con OLED) está en [`legado/CONEXIONES_V1_ESP32.md`](legado/CONEXIONES_V1_ESP32.md).

**Antes de conectar:** arma todo con la XIAO desconectada del USB, revisa dos veces 5V, 3V3 y GND, y conecta el USB al final. La XIAO trabaja a 3,3 V: nunca le llegues con 5 V a un pin D.

## 1. Resumen de pines

| Pin de la XIAO | GPIO | Va a | Notas |
| --- | --- | --- | --- |
| D0 | 1 | DIN del anillo WS2812B | Con resistencia de 330 Ω en serie, cerca del anillo |
| D1 | 2 | BCLK del MAX98357A | Audio I2S |
| D2 | 3 | LRC del MAX98357A | Audio I2S |
| D3 | 4 | DIN del MAX98357A | Audio I2S |
| D4 | 5 | SDA del PN532 y del VL53L0X | Bus I2C compartido |
| D5 | 6 | SCL del PN532 y del VL53L0X | Bus I2C compartido |
| D6 | 43 | CS de la pantalla | |
| D7 | 44 | DC de la pantalla | |
| D8 | 7 | SCL (SCK) de la pantalla | En la XIAO está impreso como SCK |
| D9 | 8 | BLK de la pantalla | Brillo por PWM: se atenúa en reposo |
| D10 | 9 | SDA (MOSI) de la pantalla | En la XIAO está impreso como MOSI |
| 5V | – | Anillo y amplificador | Viene directo del USB-C |
| 3V3 | – | PN532, VL53L0X y pantalla | Regulador de la XIAO |
| GND | – | Todos | Todas las tierras unidas |

La cámara OV2640 viene en la placa Sense y se encaja en su conector: no usa ningún pin D.

## 2. Pantalla IPS ST7789 2.0" (240×320, SPI)

| Pantalla | XIAO |
| --- | --- |
| GND | GND |
| VCC | 3V3 |
| SCL | D8 |
| SDA | D10 |
| RES | 3V3 (el firmware no usa pin de reset) |
| DC | D7 |
| CS | D6 |
| BLK | D9 |

- La pantalla va **horizontal** (320×240), como la ventana del marco de la carcasa. Si la imagen sale de cabeza, cambia `TFT_ROTACION` a `3` en `config.h`.
- Si la pantalla muestra los colores invertidos (fondo blanco en vez de azul oscuro), cambia `TFT_INVERTIR` a `false` en `config.h`.
- Si sale corrida o con ruido, baja `TFT_SPI_HZ` a `27000000`. Con cables cortos (menos de 10 cm) puedes probar `80000000` para animaciones aún más fluidas.

## 3. Lector NFC PN532 V3 (I2C)

| Switch | Posición |
| :---: | :---: |
| 1 | **ON** |
| 2 | **OFF** |

| PN532 | XIAO |
| --- | --- |
| VCC | 3V3 |
| GND | GND |
| SDA | D4 |
| SCL | D5 |
| IRQ y RSTO | Sin conectar |

- Cambia los switches con todo apagado: el PN532 solo los lee al encender.
- La antena es el recuadro impreso. No pongas metal ni cables por delante. En la carcasa va justo detrás del difusor de la zona de toque.
- Usa cables de menos de 15 cm para el I2C.
- Si la XIAO se reinicia al acercar un llavero, alimenta el PN532 desde 5V (su placa tiene regulador propio) y mide con el multímetro entre SDA y GND: debe marcar unos 3,3 V. Si marca 5 V, vuelve a 3V3.

## 4. Sensor de presencia VL53L0X

| VL53L0X | XIAO |
| --- | --- |
| VIN | 3V3 |
| GND | GND |
| SDA | D4 |
| SCL | D5 |

Va mirando al frente, por la ventana de la carcasa. Sirve para dos cosas: despertar la pantalla cuando alguien se acerca y la regla "una presencia, una tarjeta". `PRESENCE_MM` (650 mm) es la distancia a la que se activa. Si no lo conectas, el lector funciona igual, solo que no se duerme ni se despierta solo.

## 5. Anillo WS2812B ×12 + LED de estado

| Anillo | XIAO |
| --- | --- |
| DIN | D0, con resistencia de 330 Ω en serie |
| 5V | 5V |
| GND | GND |

- El LED de estado (un WS2812B suelto, detrás de la guía de luz) va encadenado: **DOUT del anillo → DIN del LED de estado**, más 5V y GND. El firmware lo maneja como el LED número 13.
- Pon un condensador de 1000 µF (6,3 V o más) entre 5V y GND junto al anillo, con la pata negativa a GND.
- El brillo general está en `BRILLO_LEDS` (90 %). Bájalo si los LEDs encandilan en el aula.

## 6. Amplificador MAX98357A + parlante

| MAX98357A | XIAO |
| --- | --- |
| LRC | D2 |
| BCLK | D1 |
| DIN | D3 |
| GAIN | Sin conectar (9 dB) |
| SD | Sin conectar (encendido, mono) |
| GND | GND |
| VIN | 5V |

El parlante de 8 Ω y 20 mm va a los bornes + y − del amplificador. El volumen está en `VOLUMEN` (60 de 100).

## 7. Alimentación

Usa un cargador USB-C de **5 V y 2 A** y un cable corto de buena calidad.

| Parte | Rail | Consumo aproximado |
| --- | --- | --- |
| XIAO con WiFi y cámara | 3V3 (interno) | 250 a 350 mA |
| PN532 leyendo | 3V3 | 100 a 150 mA |
| Pantalla con luz al máximo | 3V3 | 40 a 70 mA |
| VL53L0X | 3V3 | 20 mA |
| Anillo + LED de estado (con los colores del firmware) | 5V | 60 a 350 mA |
| Amplificador en un sonido | 5V | hasta 250 mA |

Los números son estimados para planificar, no medidos en el lector.

## 8. Direcciones I2C esperadas

Al encender, el Monitor serie lista lo que encontró en el bus:

- `0x24`: PN532
- `0x29`: VL53L0X

## 9. Grabar los llaveros con el mismo lector

Funciona igual que antes, ahora con animación:

1. En la app: **Estudiantes → (estudiante) → Tarjeta y acceso → Grabar con el lector del aula**.
2. El estudiante deja el llavero quieto. La pantalla muestra **Grabando llavero · No lo retires**.
3. Si sale bien: Delta salta feliz, ✓ **¡Llavero listo!** y una melodía de cuatro notas. Si falla: Delta triste, ✕ **No se grabó** y el motivo (`Se movió el llavero`, `No se pudo verificar`, `No es un llavero NTAG`).

Usa llaveros **NTAG213** o NTAG215.

## 10. Qué muestra la pantalla

La pantalla muestra a Delta, el bot de la marca, con el estilo de la app.

| Pantalla | Cuándo | Anillo | Sonido |
| --- | --- | --- | --- |
| Delta aparece con rebote, "N.A.V.I · Toca. Listo." | Al encender | Barrido azul | Arpegio de inicio |
| Delta mira de lado a lado, "Conectando al WiFi" | Mientras se conecta | Cometa azul rápido | – |
| Delta parpadea, mira y respira, "Acerca tu llavero" | Esperando | Cometa azul lento que respira | – |
| Delta salta y sonríe, "¡Hola!" | Alguien se acerca (VL53L0X) | Cometa celeste | Opcional (`SONAR_AL_ACERCARSE`) |
| Delta dormido con una luna, pantalla tenue | 90 s sin nadie (solo con VL53L0X) | Respiración muy suave | – |
| Delta mira al lector, "Leyendo tu llavero" | Al detectar un llavero | Cometa blanco | Tic corto |
| Salto, ojos `^ ^`, brillo verde, ✓ "A tiempo" y su mascota | A tiempo | Barrido verde | Tres notas que suben |
| Delta preocupado, brillo naranja, "Atraso" | Atraso | Barrido ámbar | Dos notas que bajan |
| Delta pensando, "En revisión" | El docente debe revisar | Barrido ámbar | Dos notas que bajan |
| Guiño, "¡Ya marcaste!" | Ya marcó hoy | Pulsos azules | Doble bip |
| Delta confundido que niega, brillo rojo, "Avisa a tu docente" | Llavero no registrado | Parpadeo rojo | Tono grave |
| Nube tachada, "Guardado" | Sin WiFi o sin servidor: se envía después | Respiración morada | Tres notas que bajan |
| Su mascota con destellos y el código en 6 casillas | Nació su mascota (primer toque) | Arcoíris | Arpegio de seis notas |
| Cruz roja que late, "Ficha médica" | Llavero de emergencia | Parpadeo rojo | Tono grave |
| Delta triste, "Revisa los cables" | El PN532 no responde | Parpadeo rojo | Tono grave |

El LED de estado indica la red: verde en línea, ámbar sin servidor, rojo sin WiFi y azul pulsante buscando.

La vista previa de todas las animaciones está en [`PANTALLA_Y_ANIMACIONES.md`](PANTALLA_Y_ANIMACIONES.md).

## 11. Configurar y subir el firmware

La guía paso a paso está en [`PROBAR_CON_LOS_MODULOS.md`](../PROBAR_CON_LOS_MODULOS.md). En corto:

1. Abre `INICIAR_NAVI.bat`: escribe `servidor.h` en `firmware/navi_xiao_s3` y crea `mis_datos.h` (si ya tenías el del lector anterior, copia tu WiFi).
2. En Arduino IDE: placa **XIAO_ESP32S3**, **PSRAM: OPI PSRAM**.
3. Librerías: **LovyanGFX**, **Adafruit PN532**, **Adafruit NeoPixel**, **Adafruit VL53L0X** y **ArduinoJson**.
4. Sube `navi_xiao_s3.ino`.
