# Carcasa del lector y llaveros NFC

## Lector Delta v5 (el actual)

Está en `hardware/cad/v5_delta_pro_plus/`: el modelo paramétrico de Fusion (`NAVI_v5_Delta_Pro_Plus.f3d`), el ensamble completo en STEP y una pieza por STL.

| Pieza | Material | Para qué |
| --- | --- | --- |
| `cuerpo_delta_frontal.stl` | PLA o PETG de color | Cuerpo triangular con la ventana de la pantalla y la zona de toque |
| `tapa_trasera_panal.stl` | PLA o PETG | Tapa trasera con ventilación en panal |
| `marco_de_pantalla.stl` | PLA o PETG | Marco de la pantalla ST7789 |
| `difusor_PETG_con_costillas.stl` | PETG natural | Zona de toque: deja pasar la luz del anillo y el campo NFC |
| `aro_de_color.stl` | PLA de color | Aro alrededor del difusor (un color por aula) |
| `guia_de_luz_de_estado.stl` | PETG natural | Lleva la luz del LED de estado al frente |
| `obturador_con_clic.stl` | PLA | Tapa de privacidad de la cámara |
| `base_delta_bayoneta.stl` | PLA o PETG | Base de mesa con cierre de bayoneta e imanes |
| `arbol_de_mascotas_bayoneta.stl` | PLA | Árbol para colgar los llaveros |
| `placa_de_aula_intercambiable.stl` | PLA | Placa con el nombre del aula |
| `soporte_de_pared_magnetico.stl` | PLA o PETG | Montaje en la pared con imanes de 6 × 3 mm |
| `pies_TPU_base_x4.stl`, `almohadillas_TPU_pared_x5.stl` | TPU | Pies antideslizantes y almohadillas |
| `probeta_de_tolerancias.stl` | El que vayas a usar | Imprímela primero para ajustar los encajes |

### Renders publicitarios

Ocho imágenes de estudio (fondo blanco, luz suave) hechas en Blender con las piezas exportadas de Fusion y la pantalla real del simulador. Las versiones para redes están en [`docs/img/publicidad`](img/publicidad); las originales de 2400 × 3000 px y el archivo de Blender (`NAVI_v5_estudio_publicidad.blend`, con el script `tomas.py` que arma cada toma) quedan en la PC, en `hardware/cad/v5_delta_pro_plus/renders/publicidad`.

| Imagen | Qué muestra |
| --- | --- |
| `01_NAVI_lector_heroe` | El lector en su base, en tres cuartos |
| `02_NAVI_lector_frontal` | Vista de frente |
| `03_NAVI_toque_llavero` | El llavero Delta llegando, anillo verde y "¡Hola, Daniel!" en la pantalla |
| `04_NAVI_vista_explosionada` | Todas las piezas separadas, con la electrónica |
| `05_NAVI_llaveros_bots` | Los seis bots, el llavero TPU y el Delta antiestrés |
| `06_NAVI_familia_completa` | Lector, árbol de mascotas y accesorios |
| `07_NAVI_edicion_TPU` | Lector con bumper, Delta antiestrés y llavero irrompible |
| `08_NAVI_tapa_panal` | La tapa trasera de panal |

### Qué comprar además de la electrónica

| Cosa | Cantidad | Dónde va |
| --- | --- | --- |
| Imanes de neodimio 6 × 3 mm | 12 (+1 para la probeta) | 4 en la tapa trasera, 4 en la base, 4 en el soporte de pared |
| Insertos térmicos M2 × 4 × 3,2 (agujero de 3 mm, 6 mm de hondo) | 3 | Postes del cuerpo |
| Tornillos M2 × 6 mm de cabeza redonda | 6 | 3 cierran la tapa trasera y 3 sujetan la placa base a la tapa |
| Etiquetas NTAG213 redondas de 25 mm (sticker) | 1 por llavero | Hueco de atrás de cada llavero |
| Cinta de espuma doble faz, pegamento instantáneo (CA) | 1 | Pantalla, imanes, etiquetas |

### Cómo imprimir cada pieza

Ajustes base: capa de 0,2 mm, 3 perímetros, 20 % de relleno gyroid. Lo que cambia está en la tabla.

| Pieza | Material y color | Cara sobre la cama | Soportes | Notas |
| --- | --- | --- | --- | --- |
| `probeta_de_tolerancias` | El que vayas a usar | Plana | No | Primero que todo: prueba imán e inserto |
| `cuerpo_delta_frontal` | PLA o PETG azul | El frente (cara con la ventana) | No | Los postes, rieles y topes crecen hacia arriba. Unos 65 g |
| `tapa_trasera_panal` | PLA o PETG grafito | La cara de los huecos de imán | No | Unos 45 g |
| `marco_de_pantalla` | PLA gris plata o negro | El frente, pines hacia arriba | No | Capa de 0,12 mm |
| `difusor_PETG_con_costillas` | PETG natural | El frente, costillas hacia arriba | No | 100 % de relleno, capa de 0,16 mm. En cama texturizada queda esmerilado |
| `aro_de_color` | PLA del color del aula | Plana | No | Capa de 0,12 mm |
| `guia_de_luz_de_estado` | PETG transparente | De pie | No | 100 % de relleno, con borde (brim) |
| `obturador_con_clic` | PLA naranja | Plana | No | Capa de 0,12 mm |
| `base_delta_bayoneta` | PLA o PETG blanco | La de abajo (huecos de los pies) | Solo desde la cama | Mide 255 × 110 mm: necesita cama de 256 mm (Bambu P1S, X1C o A1). Unos 170 g |
| `arbol_de_mascotas_bayoneta` | PLA gris | De pie, sobre la bayoneta | Sí, tipo árbol, para los ganchos | 193 mm de alto |
| `soporte_de_pared_magnetico` | PLA o PETG grafito | La que va contra la pared | No | Unos 50 g |
| `placa_de_aula_intercambiable` | PLA | Acostada | No | El archivo trae dos piezas |
| `pies_TPU_base_x4`, `almohadillas_TPU_pared_x5` | TPU 95A | Plana | No | Lento (20 a 25 mm/s) |
| 6 llaveros (Delta, Pebble, Nimbo, Kuro, Bean, Bloom) | PLA del color del bot + blanco | La de atrás (hueco del NFC) | No | Pausa a 4,0 mm y cambia a blanco: ojos y boca salen blancos |

### Accesorios en TPU azul

![Bumper, antiestrés y llavero TPU](img/accesorios_tpu.png)

| Pieza | Para qué | Cara sobre la cama | Ajustes |
| --- | --- | --- | --- |
| `bumper_TPU_lector` | Borde de goma en los dos lados y la punta del lector. Se traba en la línea de diseño del costado y deja libre la parte que entra en la base | La de atrás (borde plano) | 3 perímetros, 15 % de relleno, sin soportes. Unos 30 g |
| `junta_TPU_cuerpo_tapa` | Empaque en la ranura del borde del cuerpo: sella el polvo y quita el ruido de plástico contra plástico. Sobresale 0,2 mm para que la tapa la apriete | Plana | 100 % de relleno, primera capa lenta |
| `protector_cable_USBC_TPU` | Tapa la salida del cable: una pestaña adentro, el tapón en la pared y una bota que entra en el canal de la base. Tiene una ranura para ponerlo sin desconectar el cable | La pestaña ancha | 100 % de relleno |
| `delta_antiestres_TPU` | Delta en 3D para apretar: para el jurado y la mesa del stand | La de atrás (plana) | 2 perímetros y 8 % de gyroid, para que quede blando |
| `llavero_delta_TPU_irrompible` | Llavero Delta flexible con la etiqueta NFC sellada adentro: no se rompe ni se moja | La de atrás | **Pausa a 1,8 mm:** mete el sticker NTAG213 de 25 mm en el hueco y sigue. 100 % de relleno |

Los 6 llaveros de bots también se pueden imprimir en TPU tal como están. Con la pausa a 4,0 mm, cambia a TPU o PLA blanco para los ojos, o déjalos en azul para que queden en relieve.

TPU: imprímelo lento (20 a 25 mm/s), sin retracción o con muy poca, y sécalo unas horas antes si estuvo al aire.

### Camas para la Flashforge Creator 5 Pro

En `hardware/cad/v5_delta_pro_plus/camas_creator5pro/` hay 10 camas listas, una por archivo `.3mf`. Todas son de 256 × 256 mm y usan como máximo 4 colores por cama, uno por cabezal. Ábrelas en **Orca-Flashforge** con *Archivo → Importar*: las piezas ya vienen acomodadas y en la orientación de impresión. Las regenera `tools/camas_impresion/generar_camas.py`.

![Las 10 camas](../hardware/cad/v5_delta_pro_plus/camas_creator5pro/NAVI_camas_creator5pro.png)

| Cama | Piezas | Filamentos (cabezales) | Ajustes |
| --- | --- | --- | --- |
| 00 | Probeta de tolerancias | F1 el PLA que uses | Imprímela primero y prueba un imán y un inserto |
| 01 | Cuerpo, aro, marco de pantalla, obturador | F1 PLA azul (cuerpo), F2 gris plata (marco), F3 naranja (aro y obturador) | 0,2 mm, 3 perímetros, 20 %, sin soportes |
| 02 | Tapa trasera, placa del aula | F1 PLA grafito (tapa), F2 blanco (placa) | Sin soportes |
| 03 | Base Delta | F1 PLA blanco | Mide 255 mm: **sin falda ni borde (skirt 0, brim off)**. Soportes tipo árbol solo desde la cama |
| 04 | Árbol de mascotas, soporte de pared | F1 PLA gris (árbol), F2 grafito (soporte) | Soportes tipo árbol solo desde la cama, para los ganchos del árbol |
| 05 | Llaveros Delta, Kuro, Nimbo | F1 azul, F2 negro, F3 naranja, F4 blanco | Cada llavero trae dos partes: asigna F4 a las partes "ojos y boca" |
| 06 | Llaveros Pebble, Bean, Bloom | F1 gris, F2 verde, F3 café, F4 blanco | Igual que la 05 |
| 07 | Difusor y 2 guías de luz | F1 PETG natural | 0,16 mm, 100 % de relleno |
| 08 | Bumper, Delta antiestrés | F1 TPU azul | 25 mm/s. Al antiestrés ponle por objeto 2 perímetros y 8 % gyroid |
| 09 | Junta, protector USB-C, llavero TPU, 4 pies, 5 almohadillas | F1 TPU azul | 25 mm/s, 100 % de relleno. **Pausa a 1,8 mm** para meter el sticker NFC en el llavero |

Cómo asignar los filamentos en Orca-Flashforge: arriba a la izquierda configura los 4 filamentos de la cama. Luego, en la lista de objetos, haz clic en el número de filamento de cada pieza (o de cada parte, en los llaveros) y elige el que dice la tabla.

### Armado

1. Calienta y mete los 3 insertos M2 en los postes del cuerpo.
2. Pega los imanes con una gota de CA. Antes de pegar, comprueba la polaridad: la tapa tiene que atraer a la base y al soporte de pared.
3. Monta el difusor y el aro a presión en el frente, y el marco de pantalla con sus pines. Pon la junta TPU en la ranura del borde trasero del cuerpo.
4. La pantalla va girada (horizontal), con cinta de espuma detrás. Después van el anillo LED, el PN532 en sus guías, la XIAO y el VL53L0X en sus rieles, el parlante y la guía de luz.
5. Pasa el cable por el protector USB-C (se abre por la ranura) y encájalo en la salida. Prueba todo encendido y recién entonces cierra con los 3 tornillos M2 × 6.
6. Pon el bumper: entra desde atrás y se traba en la línea del costado.
7. Pega los pies TPU en la base y las almohadillas en el soporte de pared.

**Pantalla:** el módulo NULLLAB de 2,0" va girado 90° (horizontal), con los 8 pines hacia un costado. El hueco de la pantalla en `cuerpo_delta_frontal.stl` tiene 40 mm de alto libre entre los dos topes, para la placa de unos 39 mm. El STL, el STEP y el `.f3d` ya tienen este cambio. Si la placa queda floja, pon una tira de cinta de espuma detrás.

**Revisión de interferencias en Fusion (15/11/2026):**

| Problema | Arreglo |
|---|---|
| Topes de la pantalla a 36 mm, la placa NULLLAB mide unos 39 mm | Topes a 40 mm |
| 8 de los 12 LED del anillo rozaban el collar (esquinas a 24,2 mm, collar a 24,0 mm) | Collar interior a 24,5 mm |
| La ventana de la pantalla (42 × 32, esquinas en punta) era más chica que el marco y se veía una línea azul | Ventana de 43 × 33 con esquinas de 1,5 mm, igual al marco |
| El ala del árbol de mascotas tapaba la mitad del hueco de un pie TPU | Huecos de los pies recortados al final del historial |
| Los llaveros Kuro y Bloom se atravesaban en la vista del árbol | Bloom girado 7° en su gancho |

Lo que queda tocándose es a propósito: el difusor y el marco van a presión, y los llaveros cuelgan de sus ganchos.

Las conexiones de la electrónica que va adentro están en [`CONEXIONES_Y_ESQUEMATICO.md`](CONEXIONES_Y_ESQUEMATICO.md).

## Primer lector (v1)

Todo está en `hardware/cad/`. Cada pieza viene en dos formatos:

- `.step`: ábrelo en Fusion (Archivo → Abrir → *Abrir desde mi equipo*). Se abre como un cuerpo sólido que puedes medir, cortar y modificar con *Presionar/Tirar*, *Combinar*, etc.
- `.stl`: listo para el programa de impresión (Cura, PrusaSlicer, Bambu Studio).

El modelo se generó con código (`navi_cad.py`, con CadQuery). Si cambias una medida en ese archivo y lo ejecutas, se vuelven a crear todas las piezas.

En tu Fusion ya está armado el ensamble **"NAVI - Lector, camara y llaveros"** (Default Project): el lector cerrado con su panel negro, la caja de la cámara y los dos llaveros, con colores. Incluye un componente **"Modulos (referencia)"** con bloques del tamaño del PN532, la OLED, el VL53L0X, el ESP32, el buzzer y los LEDs. El análisis de interferencias de Fusion no encontró choques entre las piezas impresas ni con los módulos.

![Ensamble en Fusion](../hardware/cad/vistas/fusion_ensamble.png)

![Lector](../hardware/cad/vistas/lector.png)

## 1. Lector (igual al del video)

Medidas externas: **90 × 126 × 40 mm**.

| Pieza | Archivo | Color | Cómo imprimirla |
| --- | --- | --- | --- |
| Frente | `lector_frente` | Blanco | Con la cara frontal sobre la cama, sin soportes |
| Tapa trasera | `lector_tapa` | Blanco | Con la cara exterior sobre la cama, sin soportes |
| Panel de la pantalla | `lector_panel_negro` | Negro | Plano sobre la cama (0,8 mm) |

Ajustes sugeridos: PLA, capa de 0,2 mm, 3 perímetros, 20 % de relleno. El frente tiene solo 1,6 mm de pared delante del PN532 para que lea bien la tarjeta o el llavero.

### Dónde va cada componente (visto de frente)

| Componente | Posición | Cómo se sujeta |
| --- | --- | --- |
| OLED 0,96" (27,3 × 27,8 mm) | Detrás del panel negro, arriba | 4 esquineros + cinta doble faz |
| VL53L0X GY-530 (25 × 10,7 mm, opcional) | A la izquierda de la pantalla, ventana de 6 × 4 mm en el panel | 4 esquineros + cinta |
| PN532 V3 (43 × 41 × 4 mm), switches en I2C | Centro, detrás del símbolo NFC, pegado al frente | 4 esquineros + cinta doble faz |
| 3 LEDs de 5 mm | Abajo: verde a la izquierda, amarillo al centro, rojo a la derecha | Entran a presión en sus tubos |
| Buzzer de 12 mm | Arriba a la izquierda por dentro; el sonido sale por las ranuras del lado izquierdo | Vaso a presión |
| ESP32 DevKit V1 de 30 pines (52 × 28 mm) | En la tapa trasera, abajo, con el USB hacia el lado derecho | 4 esquineros + cinta |
| Cable USB de 5 V | Sale por la muesca del lado derecho | — |

**Tornillería:** 4 tornillos M3 × 10 mm (los postes tienen agujero de 2,6 mm para autorroscar, o pon insertos térmicos M3). Para la pared: 2 tornillos con cabeza de 7 a 8 mm en las ranuras tipo bocallave, separadas 40 mm.

**Cables:** el espacio interior es justo. Usa cables soldados o conectores Dupont con los pines doblados a 90°, sobre todo en el PN532 y el ESP32.

### Pasos de armado

1. Pega el panel negro en su hueco del frente.
2. Coloca el OLED, el PN532 (con switch 1 en ON y switch 2 en OFF) y, si lo usas, el VL53L0X en sus esquineros. Ponlos con la cara hacia el frente.
3. Mete los LEDs desde adentro. La pata larga (+) va al GPIO y la corta a GND con su resistencia de 220 Ω.
4. Encaja el buzzer en su vaso.
5. Pega el ESP32 en la tapa con el USB hacia la muesca.
6. Conecta todo según `CONEXIONES_Y_ESQUEMATICO.md`, prueba que funcione y recién entonces cierra con los 4 tornillos.

## 2. Cámara (módulo aparte)

El ESP32-CAM no entra en el lector sin tapar la pantalla, y necesita su propia fuente de 5 V y 2 A. Por eso tiene su propia cajita:

| Pieza | Archivo |
| --- | --- |
| Frente con agujero para el lente | `camara_frente` |
| Tapa con bocallave para la pared | `camara_tapa` |

- **Medidas:** 38 × 52 × 25 mm.
- **Montaje:** va en la pared, justo encima del lector.
- **Cables:** por el agujero inferior pasan los 2 cables al lector (GPIO 25 → GPIO 13 y GND común) y el de alimentación.

## 3. Llaveros NFC personalizados (dos partes)

![Llaveros](../hardware/cad/vistas/llaveros.png)

Hay dos modelos. Los dos llevan adentro una **etiqueta NFC NTAG213 redonda de 25 mm**, de las que vienen en stickers.

| Modelo | Base (con nombre atrás) | Tapa (con el logo) | Medidas |
| --- | --- | --- | --- |
| Icono de la app | `llavero_icono_base_mateo` | `llavero_icono_tapa` | 34 × 43 × 5,4 mm |
| Bot triángulo | `llavero_bot_base_mateo` | `llavero_bot_tapa` | 52 × 49 × 5,4 mm |

### Logo a dos colores sin impresora multicolor

La tapa se imprime **con la cara del logo sobre la cama** y una **pausa a 0,6 mm** para cambiar el filamento:

- **Icono:** empieza en azul. En la pausa cambia a blanco. Queda azul con el triángulo blanco y los ojos azules, igual al ícono de la app.
- **Bot:** empieza en blanco. En la pausa cambia a azul. Queda el triángulo blanco con los ojos azules.

En Cura: *Extensiones → Postprocesado → Pausa a una altura de 0,6 mm*. En PrusaSlicer o Bambu Studio: clic derecho sobre la capa 0,6 mm en la vista previa → *Agregar pausa* o *Cambio de filamento*.

La base se imprime en azul con la parte de atrás sobre la cama. Así el nombre queda grabado y se lee bien.

### Armado del llavero

1. Pega la etiqueta NFC en el hueco redondo de la base.
2. Presiona la tapa: el borde interior encaja en la base. Una gota de pegamento la deja permanente.
3. Pon la argolla.
4. En la app: **Estudiantes → (estudiante) → Tarjeta y acceso → Tarjeta nueva con el lector** y acerca el llavero al lector. Queda asignado y grabado con su credencial firmada.

No uses argolla gruesa de metal pegada a la etiqueta: el metal muy cerca de la antena reduce la distancia de lectura.

### Un llavero con otro nombre

```
python navi_cad.py nombre "SOFIA" "MEC-3A"
```

Crea `llavero_icono_base_sofia` y `llavero_bot_base_sofia`. La tapa es la misma para todos.

## Medidas usadas y comprobación

| Módulo | Medida del modelo | Fuente |
| --- | --- | --- |
| PN532 V3 | 43 × 41 × 4 mm (el fabricante indica 42,7 × 40,4 y 43 × 41) | [Manual Elechouse V3](https://www.elechouse.com/elechouse/images/product/PN532_module_V3/PN532_%20Manual_V3.pdf) |
| ESP32 DevKit V1 (30 pines) | 52 × 28,3 mm | [SpeakCAD](https://speakcad.com/blog/esp32-enclosure-3d-print) |
| OLED 0,96" SSD1306 (4 pines) | 27,3 × 27,8 mm; ventana de 25 × 15 mm, más grande que el área activa (unos 22 × 11 mm) | Medida común del módulo |
| VL53L0X GY-530 | 25 × 10,7 mm; el sensor ve en un cono de 25° | [Electropeak](https://electropeak.com/gy-530-vl53l0x-laser-ranging-sensor-module-double-hole), [hoja de datos ST](https://www.pololu.com/file/0J1187/vl53l0x.pdf) |
| ESP32-CAM | 27 × 40,5 × 4,5 mm | [DFRobot](https://wiki.dfrobot.com/dfr0602/) |
| Buzzer pasivo | Ø 12 × 9,5 mm | Medida común |
| Etiqueta NTAG213 | Ø 25 mm | Medida común del sticker |

Cada esquinero deja entre 0,35 y 0,5 mm de holgura por lado.

En Fusion se pusieron bloques de esas medidas dentro de las carcasas. El análisis de interferencias dio **0 choques**: los módulos entran y no tocan los postes, las paredes ni la tapa. La OLED va con los pines hacia arriba.

## Antes de imprimir el lote

- Las medidas de los módulos son las más comunes, pero cambian según el fabricante. Mide los tuyos con un calibrador y compáralos con la tabla de arriba. Las medidas están al inicio de `navi_cad.py`.
- Imprime primero solo el frente del lector o un llavero y prueba que encajen.
- Las piezas no se han impreso todavía. Si algo queda justo o flojo, dime cuánto (por ejemplo, "el PN532 no entra por 0,5 mm") y lo ajusto.
