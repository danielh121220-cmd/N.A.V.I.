#pragma once
#include "config.h"

enum Luz : uint8_t { L_APAGADO, L_ARRANQUE, L_CONECTANDO, L_ESPERA, L_PRESENCIA, L_REPOSO, L_LEYENDO, L_EXITO, L_ATRASO, L_REPETIDO, L_ERROR, L_SIN_RED, L_GRABANDO, L_FIESTA };
enum EstadoRed : uint8_t { R_SIN_WIFI, R_SIN_SERVIDOR, R_EN_LINEA, R_BUSCANDO };

static const uint8_t PINES_LED[3] = { PIN_LED_VERDE, PIN_LED_AMARILLO, PIN_LED_ROJO };
static const uint8_t CANALES_LED[3] = { 0, 1, 4 };
volatile Luz luzModo = L_ARRANQUE;
volatile EstadoRed luzRed = R_BUSCANDO;
uint32_t luzInicio = 0;
static uint8_t luzHecha[3] = { 255, 255, 255 };

static float suave(float t) {
  t = t < 0 ? 0 : (t > 1 ? 1 : t);
  return t * t * (3 - 2 * t);
}

static inline float onda(float t, float vel) { return 0.5f + 0.5f * sinf(t * vel); }

static void led(int i, float k) {
  if (k < 0) k = 0;
  if (k > 1) k = 1;
  uint8_t d = (uint8_t)(powf(k * BRILLO_LEDS / 100.0f, 2.2f) * 255.0f + 0.5f);
  if (d == luzHecha[i]) return;
  luzHecha[i] = d;
  ledcWrite(PINES_LED[i], d);
}

static void tres(float v, float a, float r) {
  led(0, v);
  led(1, a);
  led(2, r);
}

void lucesIniciar() {
  for (int i = 0; i < 3; i++) {
    ledcAttachChannel(PINES_LED[i], 5000, 8, CANALES_LED[i]);
    ledcWrite(PINES_LED[i], 0);
    luzHecha[i] = 0;
  }
  luzInicio = millis();
}

void lucesModo(Luz m) {
  if (m != luzModo) luzInicio = millis();
  luzModo = m;
}

void lucesRed(EstadoRed e) {
  luzRed = e;
}

static void estadoRed(float t, float k) {
  switch (luzRed) {
    case R_EN_LINEA: tres(k * (0.55f + 0.45f * onda(t, 1.4f)), 0, 0); break;
    case R_SIN_SERVIDOR: tres(0, k * (0.5f + 0.5f * onda(t, 2.2f)), 0); break;
    case R_SIN_WIFI: tres(0, 0, k * (0.4f + 0.6f * onda(t, 2.2f))); break;
    default: tres(0, k * onda(t, 5.0f), 0); break;
  }
}

static void carrera(float t, float vel) {
  float p = fmodf(t * vel, 3.0f);
  for (int i = 0; i < 3; i++) {
    float d = fabsf(p - i);
    if (d > 1.5f) d = 3 - d;
    led(i, 1 - d);
  }
}

void lucesTick() {
  float t = (millis() - luzInicio) / 1000.0f;
  switch (luzModo) {
    case L_APAGADO: tres(0, 0, 0); break;
    case L_ARRANQUE:
      if (t < 1.2f) {
        float p = suave(t / 1.2f) * 3;
        tres(p > 0 ? 1 : 0, p > 1 ? 1 : 0, p > 2 ? 1 : 0);
      } else {
        float k = expf(-(t - 1.2f) * 3);
        tres(k, k, k);
      }
      break;
    case L_CONECTANDO: tres(0, 0.25f + 0.75f * onda(t, 3.0f), 0); break;
    case L_ESPERA: estadoRed(t, 0.35f); break;
    case L_PRESENCIA: estadoRed(t, 0.9f); break;
    case L_REPOSO: tres(0.05f + 0.05f * onda(t, 0.8f), 0, 0); break;
    case L_LEYENDO: carrera(t, 6.0f); break;
    case L_EXITO: tres(t < 0.15f ? t / 0.15f : 0.45f + 0.55f * expf(-(t - 0.15f) * 1.6f), 0, 0); break;
    case L_ATRASO: tres(0, t < 0.2f ? t / 0.2f : 0.45f + 0.55f * expf(-(t - 0.2f) * 1.6f), 0); break;
    case L_REPETIDO: tres(expf(-fmodf(t, 0.6f) * 6.0f) * (t < 1.2f ? 1.0f : 0.25f) + 0.2f, 0, 0); break;
    case L_ERROR: tres(0, 0, (t < 1.0f && fmodf(t, 0.33f) < 0.18f) ? 1.0f : 0.25f); break;
    case L_SIN_RED: tres(0, 0.25f + 0.5f * onda(t, 3.0f), 0); break;
    case L_GRABANDO: carrera(t, 4.0f); break;
    case L_FIESTA: {
      float k = 0.6f + 0.4f * expf(-t);
      for (int i = 0; i < 3; i++) led(i, k * onda(t * 7 - i * 2.1f, 1.0f));
      break;
    }
  }
}
