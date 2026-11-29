<p align="center">
  <img src="docs/readme/banner.png" alt="N.A.V.I · Near Action Vital Interface · Toca. Listo." width="100%">
</p>

<p align="center">
  <img src="https://img.shields.io/badge/XIAO_ESP32--S3-PN532_NFC-0A5BD8?style=for-the-badge&logo=espressif&logoColor=white" alt="XIAO ESP32-S3 + PN532">
  <img src="https://img.shields.io/badge/Node.js-22-5FA04E?style=for-the-badge&logo=nodedotjs&logoColor=white" alt="Node.js 22">
  <img src="https://img.shields.io/badge/SQLite-integrada-003B57?style=for-the-badge&logo=sqlite&logoColor=white" alt="SQLite">
  <img src="https://img.shields.io/badge/App-PWA_%2B_Android-141414?style=for-the-badge&logo=android&logoColor=white" alt="PWA y Android">
  <img src="https://img.shields.io/badge/KILLTRONIC_8.0-Impacto_Tecnol%C3%B3gico-E4572E?style=for-the-badge" alt="KILLTRONIC 8.0">
</p>

<h3 align="center">Asistencia escolar con tarjetas NFC</h3>

<p align="center">
  El estudiante acerca su tarjeta, el lector lo registra en menos de un segundo,<br>
  la familia recibe el aviso al instante y el docente solo confirma a quien no está.
</p>

<p align="center">
  <a href="#significado"><b>Significado</b></a> ·
  <a href="#como-funciona"><b>Cómo funciona</b></a> ·
  <a href="#app"><b>La app</b></a> ·
  <a href="#hardware"><b>Hardware</b></a> ·
  <a href="#probarlo-ya"><b>Probarlo ya</b></a> ·
  <a href="#documentación"><b>Documentación</b></a>
</p>

<br>

<a id="significado"></a>

<p align="center">
  <img src="docs/readme/significado.png" alt="N de Near, A de Action, V de Vital, I de Interface" width="100%">
</p>

<a id="como-funciona"></a>

<p align="center">
  <img src="docs/readme/como.png" alt="1 acercas la tarjeta, 2 el lector registra y toma la foto, 3 el docente y la familia se enteran" width="100%">
</p>

Todo corre en la red del colegio: sin internet, en el WiFi del colegio o en el hotspot de un celular. El lector y la app encuentran el servidor solos, e internet solo se usa para enviar los avisos.

<a id="app"></a>

<p align="center">
  <img src="docs/readme/app.png" alt="Pantallas de la app: mascota, estudiante, pase de lista y ficha de emergencia" width="100%">
</p>

<p align="center">
  <img src="docs/readme/panel.png" alt="Panel del docente en vivo con anillos de asistencia" width="100%">
</p>

<p align="center">
  <img src="docs/readme/bots.png" alt="Los seis bots: Pebble, Delta, Nimbo, Kuro, Bean y Bloom" width="100%">
</p>

Cada estudiante tiene su propia mascota, que crece cuando llega a tiempo y lo extraña cuando falta. Es privada y no hay rankings: la meta es de todo el curso. Cada cuenta nueva recibe un recorrido guiado por su bot.

## Nadie marca por otro

Ningún sistema barato impide al 100 % que un amigo pase la tarjeta de otro. N.A.V.I lo vuelve **detectable** y **arriesgado**:

1. **El docente confirma la lista por excepción.** Si una tarjeta marcó pero el alumno no está sentado, el registro pasa a revisión. Toma unos 20 segundos.
2. **Una presencia, una tarjeta.** Con el sensor VL53L0X opcional, dos tarjetas mientras la misma persona está frente al lector quedan marcadas. Sin el sensor, se marca a quien pasa dos tarjetas en menos de 1,5 s.
3. **Foto en cada toque.** Sin foto o con la cámara tapada, el registro queda para revisión.
4. **Patrones.** Si las mismas dos tarjetas se marcan juntas varios días, se avisa.

> [!NOTE]
> Los registros sospechosos **nunca** mandan alertas de "fraude" a los padres. El docente o inspector revisa y decide; solo si confirma la suplantación se avisa al representante que el estudiante no estaba en el aula.

## Qué hace cada parte

| Parte | Qué hace |
| --- | --- |
| **Lector** (XIAO ESP32S3 Sense + PN532 + pantalla ST7789) | Lee el llavero y responde en ~1 segundo con Delta animado en la pantalla, el anillo de luz y una melodía. Si se cae el WiFi guarda los registros con su hora y los envía después. |
| **Cámara** (OV2640 de la XIAO Sense) | Toma una foto en el momento del toque. Si sale negra (cámara tapada) el registro queda para revisión. |
| **Servidor** (Node.js + SQLite) | Clasifica puntual o atraso, marca ausentes al pasar el límite, detecta señales raras y avisa a los representantes. |
| **Ficha médica de emergencia** | Alergias, condiciones, medicamentos y contactos. Quien acerque su celular a la tarjeta ve qué hacer; el colegio y el representante reciben un aviso. |
| **App web instalable** | Estilo iOS (claro y oscuro), panel en vivo con anillos, pase de lista por excepción, revisión con fotos, estudiantes, simulador del lector, reportes CSV y ajustes. |
| **App de Android** | NFC nativo y la demostración completa dentro del celular con el código **12122008**. |

<a id="hardware"></a>

<p align="center">
  <img src="docs/readme/hardware.png" alt="Lector Delta v5, su pantalla animada y los llaveros NFC impresos en 3D" width="100%">
</p>

<p align="center">
  <img src="docs/img/publicidad/01_NAVI_lector_heroe.jpg" alt="Lector Delta sobre su base" width="32%">
  <img src="docs/img/publicidad/03_NAVI_toque_llavero.jpg" alt="Llavero Delta acercándose al lector, anillo verde encendido" width="32%">
  <img src="docs/img/publicidad/07_NAVI_edicion_TPU.jpg" alt="Lector con bumper TPU, Delta antiestrés y llavero irrompible" width="32%">
</p>
<p align="center">
  <img src="docs/img/publicidad/06_NAVI_familia_completa.jpg" alt="Lector, árbol de mascotas, Delta antiestrés y llavero TPU" width="49%">
  <img src="docs/img/publicidad/04_NAVI_vista_explosionada.jpg" alt="Vista explosionada del lector con su electrónica" width="49%">
</p>

El lector Delta v5 (con base magnética, soporte de pared y árbol de mascotas) está en [`hardware/cad/v5_delta_pro_plus`](hardware/cad/v5_delta_pro_plus), con el modelo de Fusion, el STEP y los STL listos para imprimir. En [`hardware/cad`](hardware/cad) están también el exhibidor de mesa con ganchos y un llavero de una sola pieza para cada bot.

| | |
| --- | --- |
| Materiales y costos | [`docs/LISTA_DE_MATERIALES.md`](docs/LISTA_DE_MATERIALES.md) |
| Conexiones y esquemático | [`docs/CONEXIONES_Y_ESQUEMATICO.md`](docs/CONEXIONES_Y_ESQUEMATICO.md) |
| Carcasa, soporte y llaveros | [`docs/CARCASA_Y_LLAVEROS.md`](docs/CARCASA_Y_LLAVEROS.md) |
| Pantalla y animaciones | [`docs/PANTALLA_Y_ANIMACIONES.md`](docs/PANTALLA_Y_ANIMACIONES.md) |
| Placa base (PCB) | [`docs/PCB_PLACA_BASE.md`](docs/PCB_PLACA_BASE.md) |
| Programar el lector | [`PROBAR_CON_LOS_MODULOS.md`](PROBAR_CON_LOS_MODULOS.md) |

<details>
<summary><b>Ver el diagrama de conexiones</b></summary>
<br>
<p align="center"><img src="docs/conexiones.png" alt="Diagrama de conexiones del lector v5 con la XIAO ESP32S3 Sense" width="100%"></p>
</details>

## Probarlo ya

1. Instala **Node.js LTS** si no lo tienes: https://nodejs.org/es
2. Elige cómo abrirlo:
   - **`INICIAR_NAVI.bat`**: el sistema real del colegio. Empieza vacío: la primera cuenta que crees es la del administrador. Tu bot te da un recorrido de un minuto y luego la app te guía con **Primeros pasos** (curso, estudiantes, lector y tarjetas).
   - **`INICIAR_NAVI_DEMO.bat`**: la demostración, con estudiantes de ejemplo, la cuenta demo y el simulador del lector. Usa su propia base de datos (`backend/data-demo`), así que nunca se mezcla con la real.
3. La primera vez instala lo necesario y abre el navegador en `http://localhost:3000`.

> [!TIP]
> ¿Sin instalar nada? Abre [`docs/NAVI_prueba_navegador.html`](docs/NAVI_prueba_navegador.html): es la demostración completa en un solo archivo. En la app de Android, escribe **12122008** en el campo del servidor y toca **Conectar**.

## Documentación

| Para | Lee |
| --- | --- |
| Conectar el lector real | [`PROBAR_CON_LOS_MODULOS.md`](PROBAR_CON_LOS_MODULOS.md) |
| Todo un colegio (un lector por aula) | [`docs/VARIOS_LECTORES_Y_CURSOS.md`](docs/VARIOS_LECTORES_Y_CURSOS.md) |
| Instalar la app en PC o celular | [`docs/INSTALAR_APP.md`](docs/INSTALAR_APP.md) |
| App de Android y mascotas | [`docs/APP_ANDROID_Y_MASCOTAS.md`](docs/APP_ANDROID_Y_MASCOTAS.md) |
| Ficha médica | [`docs/FICHA_MEDICA.md`](docs/FICHA_MEDICA.md) |
| Avisos por WhatsApp y correo | [`docs/CONFIGURACION_WHATSAPP_Y_EMAIL.md`](docs/CONFIGURACION_WHATSAPP_Y_EMAIL.md) |
| Informe técnico (KILLTRONIC 8.0) | [`docs/INFORME_TECNICO_NAVI.pdf`](docs/INFORME_TECNICO_NAVI.pdf) |
| Presentación | [`docs/NAVI_Presentacion.html`](docs/NAVI_Presentacion.html) |
| Guía de exposición | [`docs/GUIA_DE_COMPETENCIA_PITCH.md`](docs/GUIA_DE_COMPETENCIA_PITCH.md) |

<details>
<summary><b>Estructura del proyecto</b></summary>

```
proyecto con pn532/
├── INICIAR_NAVI.bat            Sistema real: inicia el servidor y abre la app
├── INICIAR_NAVI_DEMO.bat       Demostración con datos de ejemplo (base de datos aparte)
├── PROBAR_CON_LOS_MODULOS.md   Guía para conectar y programar el lector
├── COMPARTIR_EN_CELULAR.bat    Enlace HTTPS temporal para instalar la app en el celular
├── backend/                    Servidor (Node.js 22.13 o más nuevo, sin nada que compilar)
│   ├── server.js               API REST + WebSocket
│   ├── attendance.js           Asistencia, ausencias, revisión y cámara
│   ├── pet.js / student.js     Mascotas, corazones y cuenta del estudiante
│   ├── credential.js           Credencial firmada que se graba en la tarjeta
│   ├── notifier.js             Correo, SMS, Telegram y WhatsApp (un toque, Twilio o Meta)
│   ├── database.js / sqlite.js Esquema y base de datos SQLite integrada en Node
│   ├── data/ y data-demo/      Datos reales y de la demostración (se crean solos)
│   └── public/                 App web instalable (PWA)
├── android/                    App de Android (NFC nativo, demostración con el código 12122008)
├── firmware/
│   ├── navi_xiao_s3/           Lector actual: XIAO ESP32S3 Sense, pantalla animada, NFC, luz, sonido y cámara
│   └── navi_esp32_pn532/ y navi_esp32_cam/   Primer lector (ESP32 DevKit + OLED + ESP32-CAM)
├── hardware/cad/               Lector Delta v5, llaveros y exhibidor (STEP, STL y Fusion)
├── tools/                      APK, demostración, video, fuentes, esquemático y simulador de la pantalla
└── docs/                       Guías, informe técnico, presentación y demostración en un solo archivo
```

</details>

## Privacidad

- La base de datos está en `backend/data/navi.sqlite`. Ni ella, ni las fotos, ni `mis_datos.h` (tu WiFi) ni `servidor.h` (la clave de terminal) se suben a GitHub.
- La clave de terminal se genera sola y aparece en la ventana del servidor y en **Lector → Configuración del firmware** (solo para el administrador).
- N.A.V.I no usa datos biométricos.

<br>

<p align="center">
  <b>Daniel Heredia · Noelya Arreaga</b><br>
  Bachillerato Técnico en Mecatrónica · Colegio Fiscomisional Salesiano Domingo Comín<br>
  Docente tutor: Alejandro Sánchez<br>
  <sub>KILLTRONIC 8.0 · Impacto Tecnológico · Hecho en Guayaquil, Ecuador</sub>
</p>
