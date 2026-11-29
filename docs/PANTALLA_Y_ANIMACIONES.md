# Pantalla y animaciones del lector v5

La pantalla muestra a **Delta**, el bot triangular de la marca, con el mismo estilo de la app: fondo claro de iOS, un brillo suave del color del resultado, letras Inter y los colores del sistema (verde a tiempo, naranja atraso, rojo error). Delta reacciona a cada toque con las mismas expresiones que tiene en la app. La pantalla va horizontal (320×240), igual que la ventana del marco de la carcasa Delta. Todo está en `firmware/navi_xiao_s3/cara.h`.

![Todas las escenas](img/pantalla_escenas.png)

Video con todas las animaciones y el anillo de LEDs: [`NAVI_pantalla_animaciones.mp4`](NAVI_pantalla_animaciones.mp4).

## Por qué se ve limpio y fluido

| Técnica | Qué hace |
| --- | --- |
| Delta de la marca | La forma y los ojos son los mismos del archivo `backend/public/bots.js`: triángulo #1382FD con dos ojos blancos tipo píldora. La pantalla, la app y los llaveros muestran al mismo personaje. |
| Formas matemáticas (SDF) | Cada figura (Delta, ojos, cejas, boca, íconos) se calcula píxel por píxel con su distancia al borde. Los bordes salen suaves, sin escalones, y una forma se puede convertir en otra: los ojos pasan de píldora a sonrisa `^ ^` sin cortes. |
| Movimiento de la app | Saltito, aparición y sacudida usan los mismos tiempos y curvas de resorte que las animaciones CSS de la app (`hop`, `squish`, `shake`). La mirada y los cambios de expresión se suavizan en unos 90 ms. |
| Parpadeo natural | Cierra en 80 ms, abre en 140 ms, cada 2,2 a 5,6 s y a veces doble, igual que en la app. No parpadea cuando está feliz o dormido. |
| Brillo y sombra | Un halo suave del color del estado detrás de Delta y una sombra en el piso que se achica cuando salta. El fondo usa tramado (dithering) para que el degradado no muestre franjas en los 16 bits de la pantalla. |
| Textos como en iOS | El texto anterior se desvanece hacia arriba y el nuevo entra desde abajo, título primero y luego el estado. Los íconos de estado (✓, reloj, !, ?, ✕, nube tachada, ruedita de carga) imitan los SF Symbols de Apple; la ✓ se dibuja sola. |
| Solo se envía lo que cambia | Cada cuadro se compara con el anterior y solo se mandan por SPI las filas que cambiaron. En espera eso es menos de la mitad de la pantalla, lo que deja tiempo para apuntar a 30 cuadros por segundo. |
| Tarea propia | La pantalla corre en su propia tarea del procesador: nunca frena la lectura de los llaveros ni la red. |

## Escenas

| Escena | Cuándo | Delta | Brillo | Estado |
| --- | --- | --- | --- | --- |
| Arranque | Al encender | Aparece con rebote y parpadea | Azul | "N.A.V.I · Toca. Listo." |
| Conectando | Buscando WiFi | Mira de lado a lado | Azul tenue | Ruedita + "Conectando al WiFi" |
| Espera | Listo para leer | Parpadea, mira alrededor, respira | Azul | "Acerca tu llavero" y ondas NFC hacia abajo |
| Antojos | Cada 18 a 30 s en espera | Mira el lector, guiña o se pone a pensar | Azul | – |
| Presencia | Alguien se acerca | Sorpresa, salta y sonríe | Azul más fuerte | "¡Hola!" |
| Reposo | 90 s sin nadie | Ojos cerrados, respira lento, luna | Apagado, pantalla tenue | "Acércate para despertarme" |
| Leyendo | Llavero detectado | Mira hacia el lector | Azul | Ruedita + "Leyendo tu llavero" |
| A tiempo | Llegó puntual | Salta, ojos `^ ^`, mejillas | Verde | ✓ "A tiempo · 07:12" + su mascota |
| Atraso | Llegó tarde | Preocupado, mira abajo | Naranja | Reloj "Atraso · 07:31" + su mascota |
| En revisión | El docente debe revisar | Pensando | Naranja | ! "En revisión · 07:20" |
| Ya marcaste | Ya registrado hoy | Guiño y saltito | Azul | ✓ "Nombre · hora" |
| No registrado | Llavero desconocido | Confundido, se inclina y niega | Rojo | ? "Avisa a tu docente" |
| Guardado | Sin WiFi o sin servidor | Pensando | Índigo | Nube tachada; la cola aparece arriba |
| Nació su mascota | Primer toque | Salta y le da paso a la mascota con destellos | Rosa | Código de 6 números en casillas |
| Grabando / Grabado | Grabar un llavero | Mira el lector / salta feliz | Turquesa / verde | Ruedita / ✓ |
| Error | Algo falló | Triste y sacudida | Rojo | ✕ con el motivo |
| Emergencia | Llavero de ficha médica | Cruz roja que late | Rojo | ! "Emergencia" |
| Sin lector | El PN532 no responde | Triste | Gris | ! "Revisa los cables" |

Arriba está la barra de estado como en el iPhone: la hora a la izquierda y el WiFi a la derecha (negro en línea, naranja sin servidor, tachado sin WiFi y animado mientras busca). Los registros en cola aparecen como un número en una cápsula naranja.

## Cambiar textos, colores o tiempos

- Los textos de cada resultado están en `handleResult` de `navi_xiao_s3.ino`; los de las escenas fijas, en `textosBase` de `cara.h`.
- Los colores están arriba en `cara.h` (`DELTA`, `VERDE`, `NARANJA`, `ROJO`...), con los mismos valores que `backend/public/style.css`.
- La duración de cada resultado es el último número de `escenaNueva(...)`, en milisegundos.
- Los textos largos se achican solos (30, 22 o 17 px) y, si aun así no caben, terminan en "…".

## Simulador

`tools/simulador_pantalla/simular.py` reproduce el mismo diseño, con las mismas fórmulas y tiempos, en la PC y sin hardware. Necesita Python con `pip install pillow numpy`, y ffmpeg para el video.

```
python tools/simulador_pantalla/simular.py
```

Deja el video y la hoja de escenas en `tools/simulador_pantalla/salida`. Si cambias algo en `cara.h`, cámbialo también en el simulador para que la vista previa siga igual.
