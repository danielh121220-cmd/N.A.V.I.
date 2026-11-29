# Probar N.A.V.I con los módulos reales

Guía para pasar de la app al lector de verdad: XIAO ESP32S3 Sense, pantalla ST7789, PN532, anillo de LEDs, sensor VL53L0X y parlante. La cámara ya viene en la XIAO Sense.

La IP de tu PC y la **clave de terminal** se ponen solas en el firmware. Solo tienes que escribir el nombre y la clave de tu WiFi.

![Conexiones](docs/conexiones.png)

## 1. Conecta los módulos

Con la XIAO **desconectada** del USB:

| Módulo | Pines del módulo | Pines de la XIAO |
| --- | --- | --- |
| Pantalla ST7789 2.0" | GND · VCC · SCL · SDA · RES · DC · CS · BLK | GND · 3V3 · D8 · D10 · 3V3 · D7 · D6 · D9 |
| PN532 (switch 1 en ON, 2 en OFF) | VCC · GND · SDA · SCL | 3V3 · GND · D4 · D5 |
| VL53L0X | VIN · GND · SDA · SCL | 3V3 · GND · D4 · D5 |
| Anillo WS2812B | DIN · 5V · GND | D0 (con 330 Ω) · 5V · GND |
| LED de estado WS2812B | DIN · 5V · GND | DOUT del anillo · 5V · GND |
| MAX98357A | LRC · BCLK · DIN · GND · VIN | D2 · D1 · D3 · GND · 5V |
| Parlante 8 Ω | + · − | + · − del MAX98357A |

El detalle de cada módulo está en [`docs/CONEXIONES_Y_ESQUEMATICO.md`](docs/CONEXIONES_Y_ESQUEMATICO.md).

## 2. Enciende el servidor

1. La PC y el lector deben estar en el **mismo WiFi** de 2.4 GHz. Si en el colegio los equipos no se ven entre sí, usa el hotspot de tu celular para los dos.
2. Doble clic en **`INICIAR_NAVI.bat`** (o `INICIAR_NAVI_DEMO.bat` para la demostración).
3. En la ventana negra debe salir `Firmware listo: la IP ... ya están en firmware/navi_xiao_s3/servidor.h ...`.

`INICIAR_NAVI` también crea `firmware/navi_xiao_s3/mis_datos.h`. Si ya habías configurado el lector anterior, copia tu WiFi de ahí. `mis_datos.h` y `servidor.h` no se suben a GitHub.

## 3. Prepara Arduino IDE (una sola vez)

1. **Archivo → Preferencias → URLs adicionales de gestor de placas:**
   `https://espressif.github.io/arduino-esp32/package_esp32_index.json`
2. **Herramientas → Placa → Gestor de placas:** instala **esp32 de Espressif**, versión 3.1 o más nueva.
3. **Herramientas → Administrar bibliotecas:** instala
   - **LovyanGFX** (de lovyan03)
   - **Adafruit PN532** (instala también Adafruit BusIO si lo pide)
   - **Adafruit NeoPixel**
   - **Adafruit VL53L0X**
   - **ArduinoJson** (versión 7)

La cámara y el audio no necesitan librerías: ya vienen con la placa esp32.

## 4. Sube el programa

1. Abre `firmware/navi_xiao_s3/navi_xiao_s3.ino`.
2. En la pestaña **mis_datos.h** escribe tu WiFi:

   ```
   #define WIFI_SSID "NOMBRE_DE_TU_WIFI"
   #define WIFI_PASS "CLAVE_DE_TU_WIFI"
   ```

3. En **Herramientas**:

   | Opción | Valor |
   | --- | --- |
   | Placa | **XIAO_ESP32S3** |
   | PSRAM | **OPI PSRAM** (sin esto no hay animaciones ni cámara) |
   | Partition Scheme | La que viene (8 MB con 3 MB para el programa) |
   | USB CDC On Boot | Enabled |

4. Clic en **Subir**. Si se queda en "Connecting…", desconecta el USB, mantén presionado el botón **B** (BOOT) de la XIAO, conéctala y suelta.
5. Abre el **Monitor serie** a **115200**. Debe decir:

   ```
   N.A.V.I lector lector-5.0-xiao iniciando
   PN532 v1.6 listo por I2C (D4 SDA, D5 SCL)
   Modulos I2C encontrados: 0x24 (PN532) 0x29 (VL53L0X)
   Camara OV2640 lista
   WiFi OK (...), IP del lector: 192.168.x.x
   Servidor conectado
   ```

En la pantalla verás a Delta aparecer con "Toca. Listo.", luego "Conectando al WiFi" y después esperando el llavero.

## 5. Prueba en la app

| Prueba | Qué debe pasar |
| --- | --- |
| **Lector → Hardware conectado** | `ESP32-AULA-1` y su cámara aparecen **En línea** |
| Acerca un llavero no registrado | Delta se inclina confundido, brillo rojo y **Llavero no registrado**. En la app aparece el botón **Registrar** |
| Registra al estudiante y vuelve a acercarlo | Delta salta, aparece su mascota con destellos y el código para su cuenta en 6 casillas |
| En un celular: **Estudiante → Usar el lector del aula** y escribe el código | Se crea su PIN y ve su mascota |
| **Tarjeta y acceso → Grabar con el lector del aula** | **Grabando llavero** y luego **¡Llavero listo!** |
| Acerca el mismo llavero otra vez | Guiño y **¡Ya marcaste!** con la hora del primer toque |
| Desconecta el WiFi del router y acerca un llavero | Nube tachada y **Guardado**. Arriba aparece un número naranja con los registros en cola, que se envían solos al volver la red |
| Aléjate 90 segundos (con el VL53L0X) | Se duerme y baja el brillo. Al acercarte se despierta con **¡Hola!** |

Cada foto se toma al detectar el llavero y se envía justo después del registro, así la respuesta en pantalla no espera a la foto.

## 6. En cualquier red

N.A.V.I funciona **sin internet**: la PC, el lector y los celulares solo necesitan estar en la misma red.

- Guarda hasta tres redes en `mis_datos.h` (`WIFI_SSID_2`, `WIFI_SSID_3`). El lector usa la que tenga mejor señal.
- Si la IP de la PC cambia, el lector busca el servidor solo en la red y lo recuerda. En el Monitor serie sale `Servidor encontrado en la red`.
- Con el hotspot de un celular, ponlo en **2.4 GHz** (en iPhone: *Maximizar compatibilidad*).

## 7. Ver las animaciones sin el hardware

```
python tools/simulador_pantalla/simular.py
```

Genera un video y una hoja con todas las escenas en `tools/simulador_pantalla/salida`. Usa el mismo diseño y los mismos tiempos que `cara.h`.

## Si algo no funciona

| Mensaje o síntoma | Qué hacer |
| --- | --- |
| `Sin PSRAM` en el Monitor serie, o la pantalla queda negra | **Herramientas → PSRAM → OPI PSRAM** y vuelve a subir. |
| La pantalla queda en blanco | Revisa VCC a 3V3, RES a 3V3 y que CS, DC, SCL y SDA estén en D6, D7, D8 y D10. |
| Los colores salen al revés | `#define TFT_INVERTIR false` en `config.h`. |
| `PN532 no detectado` | Switch 1 en ON y 2 en OFF, SDA al D4, SCL al D5, VCC a 3V3. Desconecta y conecta el USB: el PN532 solo lee los switches al encender. |
| La XIAO se reinicia al acercar un llavero | Cargador de 5 V y 2 A, cable corto, condensador de 1000 µF junto al anillo. Si sigue, alimenta el PN532 desde 5V (sección 3 de las conexiones). |
| `Camara no detectada` | Encaja bien la placa de la cámara en el conector de la XIAO Sense y revisa que la placa elegida sea XIAO_ESP32S3. |
| No suena | Revisa VIN del MAX98357A a 5V, GND común y LRC, BCLK y DIN en D2, D1 y D3. |
| Los LEDs no encienden o salen colores raros | Resistencia de 330 Ω en el DIN, GND común y condensador de 1000 µF. Si el primer LED parpadea, acorta el cable de datos. |
| `Clave de terminal incorrecta` | Abre `INICIAR_NAVI.bat` y vuelve a subir el programa. |
| Arduino marca un error al compilar | Copia el error completo y lo corregimos: el firmware no se pudo compilar aún en una placa real. |

La guía del primer lector (ESP32 DevKit, OLED y ESP32-CAM) está en [`docs/legado/PROBAR_V1_ESP32.md`](docs/legado/PROBAR_V1_ESP32.md).
