#pragma once
#include "pantalla.h"
#include "luces.h"

enum Modo : uint8_t { M_ARRANQUE, M_CONECTANDO, M_ESPERA, M_PRESENCIA, M_REPOSO, M_SIN_LECTOR, M_LEYENDO, M_EXITO, M_REVISION, M_ATRASO, M_REPETIDO, M_DESCONOCIDO, M_SIN_RED, M_ERROR, M_GRABANDO, M_GRABADO, M_NACIO, M_EMERGENCIA };
enum Animo : uint8_t { A_NEUTRO, A_FELIZ, A_GUINO, A_ENOJO, A_TRISTE, A_PREOCUPADO, A_CONFUNDIDO, A_SORPRESA, A_TIMIDO, A_DORMIDO, A_PENSANDO, A_ENFOQUE };
enum Glifo : uint8_t { G_NADA, G_CHECK, G_RELOJ, G_EXCLAM, G_PREGUNTA, G_X, G_NUBE, G_GIRO };
enum Anim : uint8_t { AN_NADA, AN_HOP, AN_SQUISH, AN_SHAKE };
enum { P_ABRE_I, P_ABRE_D, P_FELIZ_I, P_FELIZ_D, P_CERR_I, P_CERR_D, P_ESC, P_ENOJO, P_TRISTE_I, P_TRISTE_D, P_SONRISA, P_PUCHERO, P_BOCA_O, P_PLANA, P_RUBOR, NP };

struct Escena {
  Modo modo;
  char titulo[48];
  char detalle[64];
  char chip[40];
  char codigo[12];
  uint8_t mascota[128];
  bool hayMascota;
  uint8_t indiceMascota;
  uint32_t duracion;
};

struct Rgb {
  float r, g, b;
};

struct Clave {
  float t, a, b, c;
};

struct Chispa {
  float x, y, vx, vy, vida, max, tam;
  bool oro;
};

static const Rgb FONDO_A = { 248, 248, 251 };
static const Rgb FONDO_B = { 235, 235, 241 };
static const Rgb TINTA = { 28, 28, 30 };
static const Rgb GRIS = { 134, 134, 140 };
static const Rgb CAJA = { 229, 229, 234 };
static const Rgb DELTA = { 19, 130, 253 };
static const Rgb AZUL = { 0, 122, 255 };
static const Rgb VERDE = { 52, 199, 89 };
static const Rgb NARANJA = { 255, 149, 0 };
static const Rgb ROJO = { 255, 59, 48 };
static const Rgb INDIGO = { 88, 86, 214 };
static const Rgb TEAL = { 48, 176, 199 };
static const Rgb ROSA = { 255, 45, 85 };
static const Rgb RUBOR = { 255, 143, 163 };
static const Rgb BLANCO = { 255, 255, 255 };
static const Rgb NEGRO = { 0, 0, 0 };
static const Rgb LUNA = { 150, 160, 190 };
static const Rgb DORADO = { 255, 204, 0 };
static const Rgb PALETA_MASCOTA[10] = { { 0, 122, 255 }, { 52, 199, 89 }, { 255, 149, 0 }, { 255, 45, 85 }, { 175, 82, 222 }, { 48, 176, 199 }, { 88, 86, 214 }, { 255, 59, 48 }, { 0, 199, 190 }, { 162, 132, 94 } };

static const int ANCHO = 320, ALTO = 240;
static const float BS = 1.4f, BOX = 160, BOY = 94, U0 = 50, V0 = 53, ORX = 50, ORY = 86;
static const float TAX = 50, TAY = 27, TBX = 76, TBY = 75, TCX = 24, TCY = 75, TR = 11;
static const float OJO_IX = 45, OJO_DX = 57, OJO_Y = 64, OJO_W = 8, OJO_H = 20;
static const float GLOW_X = 160, GLOW_Y = 94, GLOW_R = 112;
static const uint8_t BAYER[4][4] = { { 0, 8, 2, 10 }, { 12, 4, 14, 6 }, { 3, 11, 1, 9 }, { 15, 7, 13, 5 } };
static const Clave HOP[] = { { 0, 0, 1, 1 }, { 0.3f, 0, 1.08f, 0.9f }, { 0.55f, -6, 0.95f, 1.06f }, { 1, 0, 1, 1 } };
static const Clave SQUISH[] = { { 0, 0, 0.7f, 0.7f }, { 0.6f, 0, 1.06f, 0.96f }, { 1, 0, 1, 1 } };
static const Clave SHAKE[] = { { 0, 0, 0, 0 }, { 0.1f, -1, 0, 0 }, { 0.2f, 3, 0, 0 }, { 0.3f, -5, 0, 0 }, { 0.4f, 5, 0, 0 }, { 0.5f, -5, 0, 0 }, { 0.6f, 5, 0, 0 }, { 0.7f, -5, 0, 0 }, { 0.8f, 3, 0, 0 }, { 0.9f, -1, 0, 0 }, { 1, 0, 0, 0 } };

QueueHandle_t colaEscena = nullptr;
volatile Modo modoBase = M_ARRANQUE;
volatile EstadoRed caraRed = R_BUSCANDO;
volatile int caraCola = 0;

LGFX_Sprite capaFondo(&tft);
LGFX_Sprite capaPrevia(&tft);
static uint16_t *px = nullptr, *pxFondo = nullptr, *pxPrevio = nullptr;
static bool capasOk = false, primerCuadro = true;
static Rgb filaBase[240];
static float tablaGlow[1100];
static float glowDibK = -1;
static Rgb glowDibC = { 0, 0, 0 };

static Escena esc, escPrev;
static bool hayPrev = false;
static float escT = 0, prevT = 9, reloj = 0;
static float par[NP], obj[NP];
static Animo animoActual = A_NEUTRO;
static float inclina = 0, inclinaV = 0, inclinaObj = 0;
static float gx = 0, gy = 0, tx = 0, ty = 0;
static bool miradaFija = false;
static float mfx = 0, mfy = 0;
static float parp = -1, proxParp = 1.4f, proxMirada = 1.0f;
static bool doble = false;
static Anim anim = AN_NADA;
static float animT = 0;
static float botAlfa = 0, botEsc = 1;
static float ins = 0, insV = 0, insObj = 0;
static float heroe = 0, heroeV = 0, heroeObj = 0;
static float glowK = 0, glowObj = 0, golpe = 0;
static Rgb glowCol = DELTA, glowColObj = DELTA;
static Chispa chispas[10];
static int nChispas = 0;
static float antojoT = -1, proxAntojo = 18;
static uint8_t antojoTipo = 0;
static float brillo = 0;

static inline float lim(float v, float a, float b) { return v < a ? a : (v > b ? b : v); }
static inline float sale(float t) {
  t = lim(t, 0, 1);
  float u = 1 - t;
  return 1 - u * u * u;
}
static inline Rgb mezcla(const Rgb &a, const Rgb &b, float t) {
  t = lim(t, 0, 1);
  return { a.r + (b.r - a.r) * t, a.g + (b.g - a.g) * t, a.b + (b.b - a.b) * t };
}
static inline float acercar(float x, float o, float tau, float dt) { return x + (o - x) * (1 - expf(-dt / tau)); }
static inline float azar(float a, float b) { return a + (b - a) * (esp_random() & 0xFFFF) / 65535.0f; }
static inline uint16_t c16(const Rgb &c) { return lgfx::color565((uint8_t)lim(c.r, 0, 255), (uint8_t)lim(c.g, 0, 255), (uint8_t)lim(c.b, 0, 255)); }

static float bezier(float x1, float y1, float x2, float y2, float t) {
  t = lim(t, 0, 1);
  float s = t;
  for (int i = 0; i < 6; i++) {
    float u = 1 - s;
    float x = 3 * u * u * s * x1 + 3 * u * s * s * x2 + s * s * s - t;
    float dx = 3 * u * u * x1 + 6 * u * s * (x2 - x1) + 3 * s * s * (1 - x2);
    if (fabsf(dx) < 1e-5f) break;
    s = lim(s - x / dx, 0, 1);
  }
  float u = 1 - s;
  return 3 * u * u * s * y1 + 3 * u * s * s * y2 + s * s * s;
}
static inline float resorte(float t) { return bezier(0.32f, 1.25f, 0.5f, 1.0f, t); }

static void claves(const Clave *k, int n, float t, float &a, float &b, float &c) {
  if (t <= k[0].t) {
    a = k[0].a, b = k[0].b, c = k[0].c;
    return;
  }
  for (int i = 1; i < n; i++) {
    if (t <= k[i].t) {
      float f = (t - k[i - 1].t) / (k[i].t - k[i - 1].t);
      f = f * f * (3 - 2 * f);
      a = k[i - 1].a + (k[i].a - k[i - 1].a) * f;
      b = k[i - 1].b + (k[i].b - k[i - 1].b) * f;
      c = k[i - 1].c + (k[i].c - k[i - 1].c) * f;
      return;
    }
  }
  a = k[n - 1].a, b = k[n - 1].b, c = k[n - 1].c;
}

static inline uint16_t empaca(float r, float g, float b) {
  uint16_t c = ((uint16_t)(lim(r, 0, 255) * 0.12157f + 0.5f) << 11) | ((uint16_t)(lim(g, 0, 255) * 0.24706f + 0.5f) << 5) | (uint16_t)(lim(b, 0, 255) * 0.12157f + 0.5f);
  return (uint16_t)((c >> 8) | (c << 8));
}
static inline Rgb desempaca(uint16_t v) {
  uint16_t c = (uint16_t)((v >> 8) | (v << 8));
  return { ((c >> 11) & 31) * (255.0f / 31), ((c >> 5) & 63) * (255.0f / 63), (c & 31) * (255.0f / 31) };
}
static inline void mezclaPx(int i, const Rgb &c, float a) {
  if (a >= 0.999f) {
    px[i] = empaca(c.r, c.g, c.b);
    return;
  }
  Rgb d = desempaca(px[i]);
  px[i] = empaca(d.r + (c.r - d.r) * a, d.g + (c.g - d.g) * a, d.b + (c.b - d.b) * a);
}
static Rgb fondoXY(float x, float y) {
  if (!pxFondo) return FONDO_A;
  return desempaca(pxFondo[(int)lim(y, 0, ALTO - 1) * ANCHO + (int)lim(x, 0, ANCHO - 1)]);
}

static inline float sdCaja(float x, float y, float bx, float by, float r) {
  float qx = fabsf(x) - bx + r, qy = fabsf(y) - by + r;
  float ox = fmaxf(qx, 0), oy = fmaxf(qy, 0);
  return sqrtf(ox * ox + oy * oy) + fminf(fmaxf(qx, qy), 0) - r;
}
static inline float sdCirculo(float x, float y, float r) { return sqrtf(x * x + y * y) - r; }
static inline float sdSegmento(float px0, float py0, float ax, float ay, float bx, float by) {
  float pax = px0 - ax, pay = py0 - ay, bax = bx - ax, bay = by - ay;
  float h = lim((pax * bax + pay * bay) / (bax * bax + bay * bay + 1e-6f), 0, 1);
  float dx = pax - bax * h, dy = pay - bay * h;
  return sqrtf(dx * dx + dy * dy);
}
static inline float sdArco(float x, float y, float sa, float ca, float ra) {
  x = fabsf(x);
  if (ca * x > sa * y) {
    float dx = x - sa * ra, dy = y - ca * ra;
    return sqrtf(dx * dx + dy * dy);
  }
  return fabsf(sqrtf(x * x + y * y) - ra);
}
static inline float sdElipse(float x, float y, float rx, float ry) {
  float a = x / rx, b = y / ry;
  return (sqrtf(a * a + b * b) - 1) * fminf(rx, ry);
}
static float sdTri(float x, float y) {
  const float e0x = TBX - TAX, e0y = TBY - TAY, e1x = TCX - TBX, e1y = TCY - TBY, e2x = TAX - TCX, e2y = TAY - TCY;
  float v0x = x - TAX, v0y = y - TAY, v1x = x - TBX, v1y = y - TBY, v2x = x - TCX, v2y = y - TCY;
  float h0 = lim((v0x * e0x + v0y * e0y) / (e0x * e0x + e0y * e0y), 0, 1);
  float h1 = lim((v1x * e1x + v1y * e1y) / (e1x * e1x + e1y * e1y), 0, 1);
  float h2 = lim((v2x * e2x + v2y * e2y) / (e2x * e2x + e2y * e2y), 0, 1);
  float q0x = v0x - e0x * h0, q0y = v0y - e0y * h0, q1x = v1x - e1x * h1, q1y = v1y - e1y * h1, q2x = v2x - e2x * h2, q2y = v2y - e2y * h2;
  float s = (e0x * e2y - e0y * e2x) > 0 ? 1.0f : -1.0f;
  float d = fminf(fminf(q0x * q0x + q0y * q0y, q1x * q1x + q1y * q1y), q2x * q2x + q2y * q2y);
  float c = fminf(fminf(s * (v0x * e0y - v0y * e0x), s * (v1x * e1y - v1y * e1x)), s * (v2x * e2y - v2y * e2x));
  return -sqrtf(d) * (c > 0 ? 1.0f : (c < 0 ? -1.0f : 0.0f));
}
static float sdEstrella(float x, float y, float r) {
  const float an = PI / 4, en = PI / 2.4f;
  const float acx = cosf(an), acy = sinf(an), ecx = cosf(en), ecy = sinf(en);
  float bn = fmodf(atan2f(x, y) + 4 * PI, 2 * an) - an;
  float ln = sqrtf(x * x + y * y);
  float qx = ln * cosf(bn) - r * acx, qy = ln * fabsf(sinf(bn)) - r * acy;
  float k = lim(-(qx * ecx + qy * ecy), 0, r * acy / ecy);
  qx += ecx * k;
  qy += ecy * k;
  return sqrtf(qx * qx + qy * qy) * (qx > 0 ? 1.0f : (qx < 0 ? -1.0f : 0.0f));
}

template <typename F>
static void pintar(float x0, float y0, float x1, float y1, const Rgb &c, float alfa, float difuso, F sdf) {
  if (alfa <= 0.002f) return;
  int ix0 = (int)fmaxf(0, floorf(x0)), iy0 = (int)fmaxf(0, floorf(y0));
  int ix1 = (int)fminf(ANCHO, ceilf(x1)), iy1 = (int)fminf(ALTO, ceilf(y1));
  for (int y = iy0; y < iy1; y++) {
    float fy = y + 0.5f;
    int fila = y * ANCHO;
    for (int x = ix0; x < ix1; x++) {
      float d = sdf(x + 0.5f, fy);
      float a = difuso > 0 ? 0.5f - d / difuso : 0.5f - d;
      if (a <= 0) continue;
      if (a > 1) a = 1;
      mezclaPx(fila + x, c, a * alfa);
    }
  }
}

static void pintarFondo(float k, const Rgb &gc) {
  for (int y = 0; y < ALTO; y++) {
    const Rgb &b = filaBase[y];
    float dy = (y + 0.5f) - GLOW_Y, dy2 = dy * dy;
    uint16_t *fila = pxFondo + y * ANCHO;
    for (int x = 0; x < ANCHO; x++) {
      float r = b.r, g = b.g, bb = b.b;
      if (k > 0.002f) {
        float dx = (x + 0.5f) - GLOW_X;
        int i = (int)((dx * dx + dy2) * 0.0625f);
        if (i < 1100) {
          float f = tablaGlow[i] * k;
          r += (gc.r - r) * f;
          g += (gc.g - g) * f;
          bb += (gc.b - bb) * f;
        }
      }
      float dd = BAYER[y & 3][x & 3] * 0.0625f;
      int r5 = (int)(r * 0.12157f + dd), g6 = (int)(g * 0.24706f + dd), b5 = (int)(bb * 0.12157f + dd);
      if (r5 > 31) r5 = 31;
      if (g6 > 63) g6 = 63;
      if (b5 > 31) b5 = 31;
      uint16_t c = (uint16_t)((r5 << 11) | (g6 << 5) | b5);
      fila[x] = (uint16_t)((c >> 8) | (c << 8));
    }
  }
}

static void prepararFondo() {
  float dc = fabsf(glowCol.r - glowDibC.r) + fabsf(glowCol.g - glowDibC.g) + fabsf(glowCol.b - glowDibC.b);
  if (fabsf(glowK - glowDibK) > 0.003f || dc > 1.5f) {
    pintarFondo(glowK, glowCol);
    glowDibK = glowK;
    glowDibC = glowCol;
  }
}

static void animo(Animo a) {
  for (int i = 0; i < NP; i++) obj[i] = 0;
  obj[P_ABRE_I] = obj[P_ABRE_D] = obj[P_ESC] = 1;
  inclinaObj = 0;
  miradaFija = false;
  switch (a) {
    case A_FELIZ:
      obj[P_FELIZ_I] = obj[P_FELIZ_D] = 1;
      obj[P_SONRISA] = 1;
      obj[P_RUBOR] = 0.85f;
      break;
    case A_GUINO:
      obj[P_FELIZ_D] = 1;
      obj[P_SONRISA] = 1;
      obj[P_RUBOR] = 0.85f;
      break;
    case A_ENOJO:
      obj[P_ABRE_I] = obj[P_ABRE_D] = 0.62f;
      obj[P_ENOJO] = 1;
      obj[P_PUCHERO] = 1;
      break;
    case A_TRISTE:
      obj[P_ABRE_I] = obj[P_ABRE_D] = 0.78f;
      obj[P_TRISTE_I] = obj[P_TRISTE_D] = 1;
      obj[P_PUCHERO] = 1;
      miradaFija = true, mfx = 0, mfy = 0.6f;
      break;
    case A_PREOCUPADO:
      obj[P_TRISTE_I] = obj[P_TRISTE_D] = 1;
      obj[P_PLANA] = 1;
      miradaFija = true, mfx = 0, mfy = 0.6f;
      break;
    case A_CONFUNDIDO:
      obj[P_ABRE_I] = 0.6f;
      obj[P_TRISTE_D] = 1;
      obj[P_PLANA] = 1;
      inclinaObj = 7;
      break;
    case A_SORPRESA:
      obj[P_ESC] = 1.18f;
      obj[P_BOCA_O] = 1;
      break;
    case A_TIMIDO:
      obj[P_CERR_I] = obj[P_CERR_D] = 1;
      obj[P_RUBOR] = 0.85f;
      inclinaObj = -6;
      miradaFija = true, mfx = -0.9f, mfy = 0.3f;
      break;
    case A_DORMIDO:
      obj[P_CERR_I] = obj[P_CERR_D] = 1;
      break;
    case A_PENSANDO:
      obj[P_ABRE_I] = 0.85f;
      miradaFija = true, mfx = 0.7f, mfy = -0.8f;
      break;
    case A_ENFOQUE:
      obj[P_ABRE_I] = obj[P_ABRE_D] = 0.82f;
      miradaFija = true, mfx = 0, mfy = 0.9f;
      break;
    default: break;
  }
  animoActual = a;
}

static void animar(Anim a) {
  anim = a;
  animT = 0;
}

static void copiar(char *dst, size_t n, const char *s) {
  strncpy(dst, s, n - 1);
  dst[n - 1] = 0;
}

static void textosBase(Modo m) {
  if (esc.titulo[0] || esc.chip[0] || esc.detalle[0]) return;
  switch (m) {
    case M_ARRANQUE: copiar(esc.titulo, sizeof(esc.titulo), "N.A.V.I"); break;
    case M_CONECTANDO: copiar(esc.chip, sizeof(esc.chip), "Conectando al WiFi"); break;
    case M_ESPERA: copiar(esc.titulo, sizeof(esc.titulo), "Acerca tu llavero"); break;
    case M_PRESENCIA:
      copiar(esc.titulo, sizeof(esc.titulo), "¡Hola!");
      copiar(esc.detalle, sizeof(esc.detalle), "Acerca tu llavero abajo");
      break;
    case M_REPOSO: copiar(esc.detalle, sizeof(esc.detalle), "Acércate para despertarme"); break;
    case M_SIN_LECTOR:
      copiar(esc.titulo, sizeof(esc.titulo), "Lector sin respuesta");
      copiar(esc.chip, sizeof(esc.chip), "Revisa los cables");
      break;
    case M_LEYENDO: copiar(esc.chip, sizeof(esc.chip), "Leyendo tu llavero"); break;
    default: break;
  }
}

static bool esBase(Modo m) { return m <= M_SIN_LECTOR; }

static void entrarModo(Modo m) {
  escT = 0;
  nChispas = 0;
  insObj = 0;
  heroeObj = 0;
  antojoT = -1;
  proxAntojo = azar(18, 30);
  textosBase(m);
  Animo a = A_NEUTRO;
  Rgb col = DELTA;
  float k = 0.3f;
  Luz luz = L_ESPERA;
  switch (m) {
    case M_ARRANQUE: luz = L_ARRANQUE; break;
    case M_CONECTANDO: k = 0.18f, luz = L_CONECTANDO; break;
    case M_ESPERA: break;
    case M_PRESENCIA: a = A_SORPRESA, k = 0.45f, luz = L_PRESENCIA; break;
    case M_REPOSO: a = A_DORMIDO, k = 0, luz = L_REPOSO; break;
    case M_SIN_LECTOR: a = A_TRISTE, col = GRIS, luz = L_ERROR; break;
    case M_LEYENDO: a = A_ENFOQUE, k = 0.42f, luz = L_LEYENDO; break;
    case M_EXITO: a = A_FELIZ, col = VERDE, k = 0.55f, luz = L_EXITO; break;
    case M_ATRASO: a = A_PREOCUPADO, col = NARANJA, k = 0.48f, luz = L_ATRASO; break;
    case M_REVISION: a = A_PENSANDO, col = NARANJA, k = 0.42f, luz = L_ATRASO; break;
    case M_REPETIDO: a = A_GUINO, col = AZUL, k = 0.45f, luz = L_REPETIDO; break;
    case M_DESCONOCIDO: a = A_CONFUNDIDO, col = ROJO, k = 0.42f, luz = L_ERROR; break;
    case M_SIN_RED: a = A_PENSANDO, col = INDIGO, k = 0.42f, luz = L_SIN_RED; break;
    case M_ERROR: a = A_TRISTE, col = ROJO, k = 0.42f, luz = L_ERROR; break;
    case M_GRABANDO: a = A_ENFOQUE, col = TEAL, k = 0.42f, luz = L_GRABANDO; break;
    case M_GRABADO: a = A_FELIZ, col = VERDE, k = 0.52f, luz = L_EXITO; break;
    case M_NACIO: a = A_FELIZ, col = ROSA, k = 0.55f, luz = L_FIESTA; break;
    case M_EMERGENCIA: col = ROJO, k = 0.5f, luz = L_ERROR; break;
  }
  animo(a);
  glowColObj = col;
  glowObj = k;
  lucesModo(luz);
  if (m == M_ARRANQUE) {
    botAlfa = 0;
    anim = AN_NADA;
  }
  if (m == M_EXITO || m == M_REPETIDO || m == M_GRABADO || m == M_NACIO || m == M_PRESENCIA) animar(AN_HOP);
  if (m == M_DESCONOCIDO || m == M_ERROR) animar(AN_SHAKE);
  golpe = (m == M_EXITO || m == M_GRABADO || m == M_NACIO || m == M_REPETIDO || m == M_ATRASO || m == M_DESCONOCIDO || m == M_ERROR || m == M_EMERGENCIA) ? 0.25f : 0;
}

static void cambiar(const Escena &nueva) {
  escPrev = esc;
  hayPrev = esc.titulo[0] || esc.chip[0] || esc.detalle[0] || esc.modo == M_ARRANQUE;
  prevT = 0;
  esc = nueva;
  entrarModo(esc.modo);
}

static void volverBase() {
  Escena e = {};
  e.modo = modoBase;
  cambiar(e);
}

static void actualizar(float dt) {
  reloj += dt;
  escT += dt;
  prevT += dt;
  float t = escT;
  Modo m = esc.modo;
  if (esBase(m) && m != modoBase && !(m == M_ARRANQUE && t < 2.4f)) {
    volverBase();
    m = esc.modo, t = 0;
  } else if (!esBase(m) && esc.duracion && t * 1000 > esc.duracion) {
    volverBase();
    m = esc.modo, t = 0;
  }
  float vis = 1;
  if (m == M_ARRANQUE) {
    vis = t > 0.15f ? 1 : 0;
    if (t >= 0.15f && t < 0.15f + dt * 1.5f) animar(AN_SQUISH);
    if (t >= 1.25f && t < 1.25f + dt * 1.5f) parp = 0;
  }
  if (m == M_PRESENCIA) {
    if (t > 0.5f && animoActual == A_SORPRESA) animo(A_FELIZ);
    if (t > 2.4f && animoActual == A_FELIZ) {
      animo(A_NEUTRO);
      miradaFija = true, mfx = 0, mfy = -0.2f;
    }
  }
  if (m == M_CONECTANDO) miradaFija = true, mfx = sinf(t * 1.3f) * 0.8f, mfy = 0.1f;
  if (m == M_NACIO && esc.hayMascota && t > 0.65f) {
    vis = 0;
    if (heroeObj == 0) {
      heroeObj = 1;
      for (int i = 0; i < 9 && nChispas < 10; i++) {
        float a = i * 2 * PI / 9 + azar(-0.2f, 0.2f), v = azar(70, 120);
        chispas[nChispas++] = { 160, 86, cosf(a) * v * 0.8f, sinf(a) * v * 0.8f, azar(0.8f, 1.1f), 1.0f, azar(4, 7.5f), (esp_random() & 1) != 0 };
      }
    }
  }
  if (m == M_EMERGENCIA) {
    vis = 0;
    heroeObj = 1;
  }
  if ((m == M_EXITO || m == M_ATRASO || m == M_REVISION) && esc.hayMascota && t > 0.55f) insObj = 1;
  if (m == M_ESPERA) {
    if (antojoT < 0 && t > proxAntojo) {
      antojoT = 0;
      antojoTipo = esp_random() % 3;
      if (antojoTipo == 0) {
        animo(A_NEUTRO);
        miradaFija = true, mfx = 0, mfy = 0.95f;
      } else if (antojoTipo == 1) {
        animo(A_GUINO);
        animar(AN_HOP);
      } else {
        animo(A_PENSANDO);
      }
    }
    if (antojoT >= 0) {
      antojoT += dt;
      if (antojoT > (antojoTipo != 2 ? 1.3f : 1.8f)) {
        antojoT = -1;
        proxAntojo = t + azar(18, 30);
        animo(A_NEUTRO);
      }
    }
  }
  botAlfa = acercar(botAlfa, vis, 0.10f, dt);
  botEsc = acercar(botEsc, vis > 0.5f ? 1.0f : 0.86f, 0.12f, dt);
  for (int i = 0; i < NP; i++) par[i] = acercar(par[i], obj[i], 0.085f, dt);
  float a = 200 * (inclinaObj - inclina) - 20 * inclinaV;
  inclinaV += a * dt;
  inclina += inclinaV * dt;
  a = 260 * (insObj - ins) - 22 * insV;
  insV += a * dt;
  ins += insV * dt;
  a = 220 * (heroeObj - heroe) - 20 * heroeV;
  heroeV += a * dt;
  heroe += heroeV * dt;
  if (miradaFija) {
    tx = mfx, ty = mfy;
  } else if (m == M_ESPERA || m == M_ARRANQUE) {
    if (reloj > proxMirada) {
      proxMirada = reloj + azar(1.4f, 4.0f);
      if ((esp_random() % 100) < 45) tx = 0, ty = 0;
      else tx = azar(-0.8f, 0.8f), ty = azar(-0.5f, 0.5f);
    }
  } else {
    tx = 0, ty = 0;
  }
  gx = acercar(gx, tx, 0.095f, dt);
  gy = acercar(gy, ty, 0.095f, dt);
  bool puede = animoActual != A_FELIZ && animoActual != A_TIMIDO && animoActual != A_DORMIDO;
  if (parp < 0 && reloj > proxParp && puede) parp = 0;
  if (parp >= 0) {
    parp += dt;
    if (parp > 0.28f) {
      parp = -1;
      if (!doble && (esp_random() % 100) < 18) {
        doble = true;
        proxParp = reloj + 0.1f;
      } else {
        doble = false;
        proxParp = reloj + azar(2.2f, 5.6f);
      }
    }
  }
  if (anim != AN_NADA) {
    animT += dt;
    float dur = anim == AN_HOP ? 0.5f : 0.42f;
    if (animT > dur) anim = AN_NADA;
  }
  golpe = fmaxf(0, golpe - dt * 0.6f);
  glowK = acercar(glowK, glowObj + golpe, 0.22f, dt);
  glowCol = mezcla(glowCol, glowColObj, 1 - expf(-dt / 0.18f));
  for (int i = 0; i < nChispas;) {
    Chispa &c = chispas[i];
    c.vida -= dt;
    if (c.vida <= 0) {
      chispas[i] = chispas[--nChispas];
      continue;
    }
    c.vx *= 1 - 3.0f * dt;
    c.vy *= 1 - 3.0f * dt;
    c.x += c.vx * dt;
    c.y += c.vy * dt;
    i++;
  }
  float objBr = m == M_REPOSO ? 22 : 255;
  brillo += (objBr - brillo) * lim(dt * (objBr > brillo ? 6 : 1.5f), 0, 1);
}

static float parpadeo() {
  if (parp < 0) return 0;
  if (parp < 0.08f) return (parp / 0.08f) * (parp / 0.08f);
  if (parp < 0.14f) return 1;
  return 1 - sale((parp - 0.14f) / 0.14f);
}

static void cuerpo(float &dy, float &sx, float &sy, float &shx) {
  dy = 0, sx = 1, sy = 1, shx = 0;
  float z;
  if (anim == AN_HOP) claves(HOP, 4, resorte(animT / 0.5f), dy, sx, sy);
  else if (anim == AN_SQUISH) claves(SQUISH, 3, resorte(animT / 0.42f), dy, sx, sy);
  else if (anim == AN_SHAKE) claves(SHAKE, 11, bezier(0.36f, 0.07f, 0.19f, 0.97f, animT / 0.42f), shx, z, z);
  if (animoActual == A_DORMIDO) {
    float b = 0.5f - 0.5f * cosf(reloj * 2 * PI / 3.2f);
    sx *= 1 + 0.03f * b;
    sy *= 1 - 0.03f * b;
  } else {
    float b = 0.5f - 0.5f * cosf(reloj * 2 * PI / 4.2f);
    sx *= 1 + 0.008f * b;
    sy *= 1 - 0.008f * b;
  }
}

static inline float cubre(float d, float ppu) { return lim(0.5f - d * ppu, 0, 1); }

static float sdOjo(float x, float y, float abre, float feliz, float cerr, float e) {
  float hw = OJO_W * 0.5f * e;
  float hh = fmaxf(OJO_H * 0.5f * e * abre * (1 - 0.6f * feliz) * (1 - 0.7f * cerr), 0.35f);
  float d = sdCaja(x, y, hw, hh, fminf(hw, hh));
  if (feliz > 0.002f) {
    float dh = sdArco(x, -(y - 2.5f * e), 1.0f, 0.0f, 5.0f * e) - 1.5f * e;
    d += (dh - d) * feliz;
  }
  if (cerr > 0.002f) {
    float dc = sdArco(x, y + 4.43f * e, 0.749f, 0.663f, 6.68f * e) - 1.5f * e;
    d += (dc - d) * cerr;
  }
  return d;
}

static void dibujarBot() {
  if (botAlfa < 0.01f) return;
  float dy, sx, sy, shx;
  cuerpo(dy, sx, sy, shx);
  float s = BS * botEsc;
  float ang = inclina * PI / 180;
  float ca = cosf(-ang), sa = sinf(-ang);
  float ppu = s * fminf(sx, sy);
  float b = parpadeo();
  float abreI = par[P_ABRE_I] * (1 - 0.92f * b), abreD = par[P_ABRE_D] * (1 - 0.92f * b);
  float e = par[P_ESC];
  float bw = OJO_W * 0.62f;
  float pesos = par[P_SONRISA] + par[P_PUCHERO] + par[P_BOCA_O] + par[P_PLANA];
  float ofx = gx * 5, ofy = gy * 3.6f;
  int x0 = 92, x1 = 228, y0 = 14, y1 = 158;
  for (int y = y0; y < y1; y++) {
    float v = V0 + (y + 0.5f - BOY) / s;
    int fila = y * ANCHO;
    for (int x = x0; x < x1; x++) {
      float u = U0 + (x + 0.5f - BOX) / s;
      float qx = u - ORX - shx, qy = v - ORY - dy;
      float bu = (qx * ca - qy * sa) / sx + ORX;
      float bv = (qx * sa + qy * ca) / sy + ORY;
      if (bu < 10 || bu > 90 || bv < 13 || bv > 89) continue;
      float cov = cubre(sdTri(bu, bv) - TR, ppu);
      if (cov <= 0) continue;
      Rgb c = DELTA;
      float fu = bu - ofx, fv = bv - ofy;
      if (par[P_RUBOR] > 0.01f && fv > 71 && fv < 79) {
        if (fabsf(fu - 37.8f) < 6) c = mezcla(c, RUBOR, cubre(sdElipse(fu - 37.8f, fv - 75, 4.4f, 2.56f), ppu) * par[P_RUBOR]);
        if (fabsf(fu - 64.2f) < 6) c = mezcla(c, RUBOR, cubre(sdElipse(fu - 64.2f, fv - 75, 4.4f, 2.56f), ppu) * par[P_RUBOR]);
      }
      for (int lado = 0; lado < 2; lado++) {
        float ex = lado == 0 ? OJO_IX : OJO_DX;
        float ox = fu - ex, oy = fv - OJO_Y;
        if (fabsf(ox) > 11 * e || oy < -19 || oy > 13 * e) continue;
        float abre = lado == 0 ? abreI : abreD;
        float d = sdOjo(ox, oy, abre, par[lado == 0 ? P_FELIZ_I : P_FELIZ_D], par[lado == 0 ? P_CERR_I : P_CERR_D], e);
        c = mezcla(c, BLANCO, cubre(d, ppu));
        float dr = lado == 0 ? 1.0f : -1.0f;
        float by = -OJO_H * 0.5f * abre - 3.4f;
        if (par[P_ENOJO] > 0.01f) c = mezcla(c, BLANCO, cubre(sdSegmento(ox, oy, -bw * dr, by - 1.3f, bw * 0.8f * dr, by + 1.5f) - 1.1f, ppu) * par[P_ENOJO]);
        float tr = par[lado == 0 ? P_TRISTE_I : P_TRISTE_D];
        if (tr > 0.01f) c = mezcla(c, BLANCO, cubre(sdSegmento(ox, oy, -bw * dr, by + 1.5f, bw * 0.8f * dr, by - 1.2f) - 1.1f, ppu) * tr);
      }
      if (pesos > 0.01f && fabsf(fu - 51) < 9 && fv > 70 && fv < 89) {
        const float mx = 51, my = 78.5f;
        float d = 0;
        if (par[P_SONRISA] > 0.001f) d += par[P_SONRISA] * (sdArco(fu - mx, fv - (my + 2.25f - 6.68f), 0.7485f, 0.663f, 6.68f) - 1.2f);
        if (par[P_PUCHERO] > 0.001f) d += par[P_PUCHERO] * (sdArco(fu - mx, -(fv - (my + 0.5f + 6.06f)), 0.7426f, 0.6697f, 6.06f) - 1.2f);
        if (par[P_BOCA_O] > 0.001f) d += par[P_BOCA_O] * sdElipse(fu - mx, fv - (my + 1), 2.6f, 3.2f);
        if (par[P_PLANA] > 0.001f) d += par[P_PLANA] * (sdSegmento(fu, fv, mx - 4, my + 1, mx + 4, my + 1) - 1.2f);
        c = mezcla(c, BLANCO, cubre(d / pesos, ppu) * fminf(1, pesos));
      }
      mezclaPx(fila + x, c, cov * botAlfa);
    }
  }
}

static void dibujarSombra() {
  if (botAlfa < 0.01f) return;
  float dy, sx, sy, shx;
  cuerpo(dy, sx, sy, shx);
  float alto = -dy;
  float rx = 38 * sx * botEsc * (1 - alto * 0.025f), ry = 4.0f;
  float cx = BOX + shx * BS, cy = 145;
  float al = 0.11f * botAlfa * (1 - alto * 0.05f);
  pintar(cx - rx - 12, cy - 14, cx + rx + 12, cy + 14, NEGRO, al, 6.0f, [=](float X, float Y) { return sdElipse(X - cx, Y - cy, rx, ry); });
}

static void dibujarInsignia(float cx, float cy, float lado, float escala, float alfa, uint8_t idx, const uint8_t *bmp) {
  if (escala < 0.02f || alfa < 0.01f) return;
  float L = lado * escala, h = L / 2, r = L * 0.225f;
  pintar(cx - h - 16, cy - h - 10, cx + h + 16, cy + h + 22, NEGRO, 0.16f * alfa, L * 0.14f, [=](float X, float Y) { return sdCaja(X - cx, Y - (cy + L * 0.07f), h, h, r); });
  Rgb mc = PALETA_MASCOTA[idx % 10];
  float p = L / 38.0f;
  float ox = cx - 16 * p, oy = cy - 16 * p;
  float hp = p * 0.5f - (p >= 2.5f ? 0.32f : 0.0f);
  int ix0 = (int)fmaxf(0, floorf(cx - h - 1)), ix1 = (int)fminf(ANCHO, ceilf(cx + h + 1));
  int iy0 = (int)fmaxf(0, floorf(cy - h - 1)), iy1 = (int)fminf(ALTO, ceilf(cy + h + 1));
  for (int y = iy0; y < iy1; y++) {
    float Y = y + 0.5f;
    for (int x = ix0; x < ix1; x++) {
      float X = x + 0.5f;
      float cov = lim(0.5f - sdCaja(X - cx, Y - cy, h, h, r), 0, 1);
      if (cov <= 0) continue;
      Rgb c = mc;
      if (bmp) {
        int gxi = (int)floorf((X - ox) / p), gyi = (int)floorf((Y - oy) / p);
        if (gxi >= 0 && gxi < 32 && gyi >= 0 && gyi < 32 && (bmp[gyi * 4 + gxi / 8] & (0x80 >> (gxi % 8)))) {
          float fx = X - ox - gxi * p - p / 2, fy = Y - oy - gyi * p - p / 2;
          c = mezcla(c, BLANCO, lim(0.5f - sdCaja(fx, fy, hp, hp, p >= 2.5f ? p * 0.2f : 0.0f), 0, 1) * 0.97f);
        }
      }
      mezclaPx(y * ANCHO + x, c, cov * alfa);
    }
  }
}

static void dibujarCruz(float cx, float cy, float lado, float escala) {
  if (escala < 0.02f) return;
  float L = lado * escala * (1 + 0.03f * sinf(reloj * 2 * PI / 1.6f)), h = L / 2, r = L * 0.225f;
  pintar(cx - h - 16, cy - h - 10, cx + h + 16, cy + h + 22, NEGRO, 0.16f, L * 0.14f, [=](float X, float Y) { return sdCaja(X - cx, Y - (cy + L * 0.07f), h, h, r); });
  pintar(cx - h - 1, cy - h - 1, cx + h + 1, cy + h + 1, ROJO, 1, 0, [=](float X, float Y) { return sdCaja(X - cx, Y - cy, h, h, r); });
  float a = L * 0.11f, b = L * 0.31f, rr = L * 0.04f;
  pintar(cx - b - 1, cy - b - 1, cx + b + 1, cy + b + 1, BLANCO, 1, 0, [=](float X, float Y) { return fminf(sdCaja(X - cx, Y - cy, a, b, rr), sdCaja(X - cx, Y - cy, b, a, rr)); });
}

static void dibujarTexto(const char *s, lgfx::VLWfont *f, float x, float y, const Rgb &col, float k, uint8_t datum = 4) {
  if (!s || !s[0] || k <= 0.003f) return;
  lienzo.setFont(f);
  lienzo.setTextDatum(datum == 4 ? textdatum_t::middle_center : textdatum_t::middle_left);
  lienzo.setTextColor(c16(mezcla(fondoXY(x, y), col, k)));
  lienzo.drawString(s, (int)x, (int)y);
}

static lgfx::VLWfont *ajustar(const char *s, lgfx::VLWfont *f) {
  if (f == &letra30 && lienzo.textWidth(s, f) > 290) f = &letra22;
  if (f == &letra22 && lienzo.textWidth(s, f) > 296) f = &letra17;
  return f;
}

static void recortar(char *dst, size_t n, const char *s, lgfx::VLWfont *f, int maximo) {
  copiar(dst, n, s);
  if (lienzo.textWidth(dst, f) <= maximo) return;
  size_t len = strlen(dst);
  if (len > n - 4) len = n - 4;
  while (len > 0) {
    do len--;
    while (len > 0 && ((uint8_t)dst[len] & 0xC0) == 0x80);
    memcpy(dst + len, "\xE2\x80\xA6", 4);
    if (lienzo.textWidth(dst, f) <= maximo) break;
  }
}

static void texto(const char *s, lgfx::VLWfont *f, float x, float y, const Rgb &col, float k) {
  if (!s || !s[0] || k <= 0.003f) return;
  f = ajustar(s, f);
  char corto[72];
  recortar(corto, sizeof(corto), s, f, 300);
  dibujarTexto(corto, f, x, y, col, k);
}

static void estilo(Modo m, Glifo &g, Rgb &c) {
  g = G_NADA, c = GRIS;
  switch (m) {
    case M_EXITO:
    case M_GRABADO: g = G_CHECK, c = VERDE; break;
    case M_REPETIDO: g = G_CHECK, c = AZUL; break;
    case M_ATRASO: g = G_RELOJ, c = NARANJA; break;
    case M_REVISION:
    case M_SIN_LECTOR: g = G_EXCLAM, c = NARANJA; break;
    case M_DESCONOCIDO: g = G_PREGUNTA, c = ROJO; break;
    case M_ERROR: g = G_X, c = ROJO; break;
    case M_EMERGENCIA: g = G_EXCLAM, c = ROJO; break;
    case M_SIN_RED: g = G_NUBE, c = INDIGO; break;
    case M_GRABANDO: g = G_GIRO, c = TEAL; break;
    case M_LEYENDO:
    case M_CONECTANDO: g = G_GIRO, c = GRIS; break;
    default: break;
  }
}

static void glifo(Glifo tipo, float cx, float cy, const Rgb &color, float alfa, float prog) {
  float R = 9.0f * (0.6f + 0.4f * sale(alfa));
  if (tipo == G_GIRO) {
    int cabeza = (int)(reloj * 10) % 8;
    for (int i = 0; i < 8; i++) {
      float a = i * PI / 4;
      float k = 0.22f + 0.78f * (1 - (((cabeza - i) % 8 + 8) % 8) / 8.0f);
      float xa = cx + sinf(a) * R * 0.45f, ya = cy - cosf(a) * R * 0.45f, xb = cx + sinf(a) * R * 0.95f, yb = cy - cosf(a) * R * 0.95f;
      pintar(fminf(xa, xb) - 3, fminf(ya, yb) - 3, fmaxf(xa, xb) + 3, fmaxf(ya, yb) + 3, GRIS, alfa * k, 0, [=](float X, float Y) { return sdSegmento(X, Y, xa, ya, xb, yb) - R * 0.1f; });
    }
    return;
  }
  if (tipo == G_NUBE) {
    pintar(cx - R - 2, cy - R - 2, cx + R + 2, cy + R + 2, color, alfa, 0, [=](float X, float Y) {
      float d = fminf(sdCirculo(X - (cx - 0.38f * R), Y - (cy + 0.12f * R), 0.42f * R), sdCirculo(X - (cx + 0.08f * R), Y - (cy - 0.12f * R), 0.56f * R));
      d = fminf(d, sdCirculo(X - (cx + 0.52f * R), Y - (cy + 0.16f * R), 0.36f * R));
      return fminf(d, sdCaja(X - (cx + 0.06f * R), Y - (cy + 0.34f * R), 0.62f * R, 0.2f * R, 0.18f * R));
    });
    Rgb fx = fondoXY(cx, cy);
    pintar(cx - R - 2, cy - R - 2, cx + R + 2, cy + R + 2, fx, alfa, 0, [=](float X, float Y) { return sdSegmento(X, Y, cx - 0.72f * R, cy - 0.72f * R, cx + 0.72f * R, cy + 0.72f * R) - 0.26f * R; });
    pintar(cx - R - 2, cy - R - 2, cx + R + 2, cy + R + 2, color, alfa, 0, [=](float X, float Y) { return sdSegmento(X, Y, cx - 0.72f * R, cy - 0.72f * R, cx + 0.72f * R, cy + 0.72f * R) - 0.11f * R; });
    return;
  }
  pintar(cx - R - 2, cy - R - 2, cx + R + 2, cy + R + 2, color, alfa, 0, [=](float X, float Y) { return sdCirculo(X - cx, Y - cy, R); });
  float w = 0.1f * R;
  if (tipo == G_CHECK) {
    const float ax = -0.42f, ay = 0.02f, bx = -0.12f, by = 0.32f, qx = 0.42f, qy = -0.28f;
    const float l1 = 0.42426f, l2 = 0.80722f;
    float p = lim(prog, 0, 1) * (l1 + l2);
    if (p > 0) {
      float k = fminf(p / l1, 1);
      float ex = ax + (bx - ax) * k, ey = ay + (by - ay) * k;
      pintar(cx - R, cy - R, cx + R, cy + R, BLANCO, alfa, 0, [=](float X, float Y) { return sdSegmento(X, Y, cx + ax * R, cy + ay * R, cx + ex * R, cy + ey * R) - w; });
    }
    if (p > l1) {
      float k = fminf((p - l1) / l2, 1);
      float ex = bx + (qx - bx) * k, ey = by + (qy - by) * k;
      pintar(cx - R, cy - R, cx + R, cy + R, BLANCO, alfa, 0, [=](float X, float Y) { return sdSegmento(X, Y, cx + bx * R, cy + by * R, cx + ex * R, cy + ey * R) - w; });
    }
  } else if (tipo == G_RELOJ) {
    pintar(cx - R, cy - R, cx + R, cy + R, BLANCO, alfa, 0, [=](float X, float Y) { return fminf(sdSegmento(X, Y, cx, cy, cx, cy - 0.52f * R), sdSegmento(X, Y, cx, cy, cx + 0.36f * R, cy + 0.14f * R)) - w * 0.9f; });
  } else if (tipo == G_EXCLAM) {
    pintar(cx - R, cy - R, cx + R, cy + R, BLANCO, alfa, 0, [=](float X, float Y) { return fminf(sdSegmento(X, Y, cx, cy - 0.5f * R, cx, cy + 0.1f * R) - w, sdCirculo(X - cx, Y - (cy + 0.44f * R), 0.12f * R)); });
  } else if (tipo == G_X) {
    pintar(cx - R, cy - R, cx + R, cy + R, BLANCO, alfa, 0, [=](float X, float Y) { return fminf(sdSegmento(X, Y, cx - 0.32f * R, cy - 0.32f * R, cx + 0.32f * R, cy + 0.32f * R), sdSegmento(X, Y, cx - 0.32f * R, cy + 0.32f * R, cx + 0.32f * R, cy - 0.32f * R)) - w; });
  } else if (tipo == G_PREGUNTA) {
    lienzo.setFont(&letra17);
    lienzo.setTextDatum(textdatum_t::middle_center);
    lienzo.setTextColor(c16(mezcla(color, BLANCO, alfa)));
    lienzo.drawString("?", (int)cx, (int)cy);
  }
}

static void bloque(const Escena &e, float t, float salida, float espera) {
  bool sal = salida >= 0;
  auto ent = [&](float d) { return sal ? 1 - sale(salida / 0.14f) : sale((t - d - espera) / 0.32f); };
  auto mov = [&](float d) { return sal ? -6 * sale(salida / 0.14f) : (1 - sale((t - d - espera) / 0.32f)) * 10; };
  Modo m = e.modo;
  if (m == M_ARRANQUE) {
    texto("N.A.V.I", &letra30, 160, 172 + mov(0.7f), TINTA, ent(0.7f));
    float k = ent(0.95f);
    if (k > 0.003f) {
      float w1 = lienzo.textWidth("Toca. ", &letra22), w2 = lienzo.textWidth("Listo.", &letra22);
      float x0 = 160 - (w1 + w2) / 2, yy = 200 + mov(0.95f);
      dibujarTexto("Toca. ", &letra22, x0, yy, TINTA, k, 3);
      dibujarTexto("Listo.", &letra22, x0 + w1, yy, DELTA, k, 3);
    }
    return;
  }
  bool hT = e.titulo[0], hC = e.chip[0], hD = e.detalle[0];
  if (e.codigo[0]) {
    texto(e.titulo, &letra30, 160, 158 + mov(0.06f), TINTA, ent(0.06f));
    texto("Código de la app", &letra17, 160, 181 + mov(0.14f), GRIS, ent(0.14f));
    int n = strlen(e.codigo);
    if (n > 6) n = 6;
    const float bw = 28, bh = 34, gap = 6;
    float x0 = 160 - (n * bw + (n - 1) * gap) / 2;
    for (int i = 0; i < n; i++) {
      float k = ent(0.22f + i * 0.05f);
      if (k <= 0.003f) continue;
      float bx = x0 + i * (bw + gap), yy = 193 + mov(0.22f + i * 0.05f);
      pintar(bx - 1, yy - 1, bx + bw + 1, yy + bh + 1, CAJA, k, 0, [=](float X, float Y) { return sdCaja(X - (bx + bw / 2), Y - (yy + bh / 2), bw / 2, bh / 2, 8); });
      char dig[2] = { e.codigo[i], 0 };
      lienzo.setFont(&letra30);
      lienzo.setTextDatum(textdatum_t::middle_center);
      lienzo.setTextColor(c16(mezcla(CAJA, TINTA, k)));
      lienzo.drawString(dig, (int)(bx + bw / 2), (int)(yy + bh / 2));
    }
    return;
  }
  bool ola = m == M_ESPERA || m == M_PRESENCIA;
  float yT = 0, yC = 0, yD = 0;
  if (ola) {
    if (m == M_ESPERA) yT = 178;
    else yT = 170, yD = 195;
  } else if (hT && hC && hD) yT = 168, yC = 194, yD = 216;
  else if (hT && (hC || hD)) yT = 174, yC = 202, yD = 202;
  else if (hC && hD) yC = 182, yD = 206;
  else if (hT) yT = 182;
  else if (hC) yC = 188;
  else yD = 194;
  if (hT) texto(e.titulo, &letra30, 160, yT + mov(0.06f), TINTA, ent(0.06f));
  if (hC) {
    Glifo g;
    Rgb color;
    estilo(m, g, color);
    float k = ent(0.12f);
    float gw = g != G_NADA ? 25 : 0;
    char corto[48];
    recortar(corto, sizeof(corto), e.chip, &letra17, (int)(296 - gw));
    float tw = lienzo.textWidth(corto, &letra17);
    float x0 = 160 - (tw + gw) / 2, yy = yC + mov(0.12f);
    Rgb tc = g == G_GIRO ? GRIS : color;
    if (g != G_NADA) glifo(g, x0 + 9, yy, color, k, sal ? 1.0f : (t - 0.3f - espera) / 0.38f);
    dibujarTexto(corto, &letra17, x0 + gw, yy, tc, k, 3);
  }
  if (hD) texto(e.detalle, &letra17, 160, yD + mov(0.18f), GRIS, ent(0.18f));
  if (ola && !sal) {
    float k = ent(0.3f);
    for (int i = 0; i < 3; i++) {
      float f = fmaxf(0, sinf(reloj * 2 * PI * 0.7f - i * 0.75f));
      float a = (0.22f + 0.78f * f * f) * k, r = 6 + i * 5.5f, yo = m == M_ESPERA ? 204.0f : 212.0f;
      pintar(160 - r - 3, yo - 3, 160 + r + 3, yo + r + 3, DELTA, a, 0, [=](float X, float Y) { return sdArco(X - 160, Y - yo, 0.766f, 0.643f, r) - 1.25f; });
    }
  }
}

static void barraEstado() {
  char hhmm[8] = "--:--";
  time_t ahora = time(nullptr);
  if (ahora > 1700000000) {
    struct tm tt;
    localtime_r(&ahora, &tt);
    strftime(hhmm, sizeof(hhmm), "%H:%M", &tt);
  }
  dibujarTexto(hhmm, &letra17, 18, 14, TINTA, 1, 3);
  const float cx = 302, cy = 19;
  EstadoRed r = caraRed;
  const float radios[3] = { 0, 5, 9.5f };
  for (int i = 0; i < 3; i++) {
    float al = 1;
    Rgb col = TINTA;
    if (r == R_BUSCANDO) al = 0.25f + 0.75f * fmaxf(0, sinf(reloj * 5 - i * 1.1f));
    else if (r == R_SIN_WIFI) al = 0.3f;
    else if (r == R_SIN_SERVIDOR) col = NARANJA;
    float rr = radios[i];
    if (i == 0) pintar(cx - 4, cy - 4, cx + 4, cy + 4, col, al, 0, [=](float X, float Y) { return sdCirculo(X - cx, Y - cy, 1.7f); });
    else pintar(cx - rr - 3, cy - rr - 3, cx + rr + 3, cy + 3, col, al, 0, [=](float X, float Y) { return sdArco(X - cx, -(Y - cy), 0.707f, 0.707f, rr) - 1.15f; });
  }
  if (r == R_SIN_WIFI) {
    Rgb fx = fondoXY(cx, cy - 5);
    pintar(cx - 12, cy - 15, cx + 12, cy + 4, fx, 1, 0, [=](float X, float Y) { return sdSegmento(X, Y, cx - 8, cy - 12, cx + 8, cy + 2) - 2.2f; });
    pintar(cx - 12, cy - 15, cx + 12, cy + 4, TINTA, 0.55f, 0, [=](float X, float Y) { return sdSegmento(X, Y, cx - 8, cy - 12, cx + 8, cy + 2) - 0.9f; });
  }
  int cola = caraCola;
  if (cola > 0) {
    char n[8];
    snprintf(n, sizeof(n), "%d", cola > 99 ? 99 : cola);
    float tw = lienzo.textWidth(n, &letra17) + 14;
    const float x1 = 284;
    pintar(x1 - tw - 1, 4, x1 + 1, 25, NARANJA, 1, 0, [=](float X, float Y) { return sdCaja(X - (x1 - tw / 2), Y - 14.5f, tw / 2, 9.5f, 9.5f); });
    lienzo.setFont(&letra17);
    lienzo.setTextDatum(textdatum_t::middle_center);
    lienzo.setTextColor(c16(BLANCO));
    lienzo.drawString(n, (int)(x1 - tw / 2), 14);
  }
}

static void dibujar() {
  prepararFondo();
  memcpy(px, pxFondo, ANCHO * ALTO * 2);
  float t = escT;
  Modo m = esc.modo;
  dibujarSombra();
  dibujarBot();
  if (esc.hayMascota && (m == M_EXITO || m == M_ATRASO || m == M_REVISION)) dibujarInsignia(210, 128, 46, ins, lim(ins * 1.4f, 0, 1), esc.indiceMascota, esc.mascota);
  if (m == M_NACIO && esc.hayMascota) dibujarInsignia(160, 84, 96, heroe, lim(heroe * 1.4f, 0, 1), esc.indiceMascota, esc.mascota);
  if (m == M_EMERGENCIA) dibujarCruz(160, 84, 84, heroe);
  for (int i = 0; i < nChispas; i++) {
    const Chispa &c = chispas[i];
    float k = c.vida / c.max;
    float a = sale(fminf(1, (1 - k) * 6)) * suave(k * 2.2f);
    Rgb col = mezcla(c.oro ? DORADO : BLANCO, ROSA, 0.15f);
    float cx = c.x, cy = c.y, r = c.tam * (0.6f + 0.4f * k);
    pintar(cx - r - 2, cy - r - 2, cx + r + 2, cy + r + 2, col, a, 0, [=](float X, float Y) { return sdEstrella(X - cx, Y - cy, r); });
  }
  if (m == M_REPOSO) {
    float f = sinf(reloj * 1.2f) * 3;
    float cx = 196, cy = 50 + f, k = sale(t / 0.8f);
    pintar(cx - 12, cy - 12, cx + 12, cy + 12, LUNA, k, 0, [=](float X, float Y) { return fmaxf(sdCirculo(X - cx, Y - cy, 8.5f), -sdCirculo(X - (cx + 4.5f), Y - (cy - 3.5f), 7.2f)); });
  }
  if (hayPrev && prevT < 0.15f) bloque(escPrev, 9, prevT, 0);
  bloque(esc, t, -1, hayPrev ? 0.1f : 0.0f);
  barraEstado();
}

static void enviar() {
  int y0 = 0, y1 = ALTO - 1;
  if (!primerCuadro) {
    y0 = -1;
    for (int y = 0; y < ALTO; y++) {
      if (memcmp(px + y * ANCHO, pxPrevio + y * ANCHO, ANCHO * 2)) {
        y0 = y;
        break;
      }
    }
    if (y0 < 0) return;
    for (int y = ALTO - 1; y >= y0; y--) {
      if (memcmp(px + y * ANCHO, pxPrevio + y * ANCHO, ANCHO * 2)) {
        y1 = y;
        break;
      }
    }
  }
  primerCuadro = false;
  int h = y1 - y0 + 1;
  tft.startWrite();
  tft.pushImage(0, y0, ANCHO, h, (const lgfx::swap565_t *)(px + y0 * ANCHO));
  tft.endWrite();
  memcpy(pxPrevio + y0 * ANCHO, px + y0 * ANCHO, h * ANCHO * 2);
}

static void tareaCara(void *) {
  TickType_t ultimo = xTaskGetTickCount();
  uint32_t antes = micros();
  uint8_t brilloAplicado = 255;
  for (;;) {
    Escena nueva;
    if (xQueueReceive(colaEscena, &nueva, 0) == pdTRUE) cambiar(nueva);
    uint32_t ahora = micros();
    float dt = lim((ahora - antes) / 1000000.0f, 0.001f, 0.05f);
    antes = ahora;
    actualizar(dt);
    if (capasOk) {
      dibujar();
      enviar();
    }
    uint8_t b = (uint8_t)lim(brillo, 0, 255);
    if (b != brilloAplicado) {
      tft.setBrightness(b);
      brilloAplicado = b;
    }
    lucesTick();
    TickType_t gastado = xTaskGetTickCount() - ultimo;
    TickType_t espera = gastado + pdMS_TO_TICKS(5) < pdMS_TO_TICKS(33) ? pdMS_TO_TICKS(33) - gastado : pdMS_TO_TICKS(5);
    vTaskDelay(espera);
    ultimo = xTaskGetTickCount();
  }
}

void caraIniciar() {
  for (int y = 0; y < ALTO; y++) filaBase[y] = mezcla(FONDO_A, FONDO_B, (y + 0.5f) / (ALTO - 1.0f));
  for (int i = 0; i < 1100; i++) {
    float f = lim(1 - sqrtf(i * 16.0f + 8) / GLOW_R, 0, 1);
    tablaGlow[i] = powf(f, 1.8f);
  }
  for (int i = 0; i < NP; i++) par[i] = obj[i] = 0;
  par[P_ABRE_I] = par[P_ABRE_D] = par[P_ESC] = 1;
  capaFondo.setPsram(true);
  capaFondo.setColorDepth(16);
  capaPrevia.setPsram(true);
  capaPrevia.setColorDepth(16);
  capasOk = lienzoOk && capaFondo.createSprite(ANCHO, ALTO) != nullptr && capaPrevia.createSprite(ANCHO, ALTO) != nullptr;
  if (capasOk) {
    px = (uint16_t *)lienzo.getBuffer();
    pxFondo = (uint16_t *)capaFondo.getBuffer();
    pxPrevio = (uint16_t *)capaPrevia.getBuffer();
    pintarFondo(0, DELTA);
    glowDibK = 0;
    glowDibC = DELTA;
  }
  esc = {};
  esc.modo = M_ARRANQUE;
  entrarModo(M_ARRANQUE);
  colaEscena = xQueueCreate(1, sizeof(Escena));
  xTaskCreatePinnedToCore(tareaCara, "navi-cara", 8192, nullptr, 1, nullptr, 1);
}

void caraBase(Modo m) {
  modoBase = m;
}

void caraEstado(EstadoRed r, int cola) {
  caraRed = r;
  caraCola = cola;
  lucesRed(r);
}

void caraMostrar(const Escena &e) {
  if (colaEscena) xQueueOverwrite(colaEscena, &e);
}

void caraVolver() {
  Escena e = {};
  e.modo = modoBase;
  caraMostrar(e);
}

Escena escenaNueva(Modo m, const char *titulo, const char *detalle, const char *chipTxt, uint32_t ms) {
  Escena e = {};
  e.modo = m;
  if (titulo) strncpy(e.titulo, titulo, sizeof(e.titulo) - 1);
  if (detalle) strncpy(e.detalle, detalle, sizeof(e.detalle) - 1);
  if (chipTxt) strncpy(e.chip, chipTxt, sizeof(e.chip) - 1);
  e.duracion = ms;
  return e;
}
