#pragma once
#include <Adafruit_NeoPixel.h>
#include "config.h"

enum Luz : uint8_t { L_APAGADO, L_ARRANQUE, L_CONECTANDO, L_ESPERA, L_PRESENCIA, L_REPOSO, L_LEYENDO, L_EXITO, L_ATRASO, L_REPETIDO, L_ERROR, L_SIN_RED, L_GRABANDO, L_FIESTA };
enum EstadoRed : uint8_t { R_SIN_WIFI, R_SIN_SERVIDOR, R_EN_LINEA, R_BUSCANDO };

Adafruit_NeoPixel tira(LEDS_TOTAL, PIN_LEDS, NEO_GRB + NEO_KHZ800);
volatile Luz luzModo = L_ARRANQUE;
volatile EstadoRed luzRed = R_BUSCANDO;
uint32_t luzInicio = 0;

static inline uint8_t gam(float v) {
  if (v <= 0) return 0;
  if (v >= 1) return 255;
  return (uint8_t)(powf(v, 2.2f) * 255.0f + 0.5f);
}

static inline uint32_t rgb(float r, float g, float b, float k) {
  float m = k * BRILLO_LEDS / 100.0f;
  return tira.Color(gam(r * m), gam(g * m), gam(b * m));
}

void lucesIniciar() {
  tira.begin();
  tira.clear();
  tira.show();
  luzInicio = millis();
}

void lucesModo(Luz m) {
  if (m != luzModo) luzInicio = millis();
  luzModo = m;
}

void lucesRed(EstadoRed e) {
  luzRed = e;
}

static float suave(float t) {
  t = t < 0 ? 0 : (t > 1 ? 1 : t);
  return t * t * (3 - 2 * t);
}

static void cometa(float t, float vel, float r, float g, float b, float base, float largo) {
  float cabeza = fmodf(t * vel, 1.0f) * LEDS_ANILLO;
  for (int i = 0; i < LEDS_ANILLO; i++) {
    float d = cabeza - i;
    while (d < 0) d += LEDS_ANILLO;
    float k = d < largo ? 1.0f - d / largo : 0.0f;
    k = base + (1 - base) * k * k;
    tira.setPixelColor(i, rgb(r, g, b, k));
  }
}

static void llenar(float r, float g, float b, float k) {
  for (int i = 0; i < LEDS_ANILLO; i++) tira.setPixelColor(i, rgb(r, g, b, k));
}

static void barrido(float t, float dur, float r, float g, float b) {
  float p = suave(t / dur) * LEDS_ANILLO;
  float fin = t > dur ? 0.55f + 0.45f * expf(-(t - dur) * 1.6f) : 1.0f;
  for (int i = 0; i < LEDS_ANILLO; i++) {
    int j = (i + LEDS_ANILLO / 2) % LEDS_ANILLO;
    float k = p - i;
    k = k < 0 ? 0 : (k > 1 ? 1 : k);
    tira.setPixelColor(j, rgb(r, g, b, k * fin));
  }
}

void lucesTick() {
  float t = (millis() - luzInicio) / 1000.0f;
  switch (luzModo) {
    case L_APAGADO: llenar(0, 0, 0, 0); break;
    case L_ARRANQUE: barrido(t, 1.2f, 0.12f, 0.42f, 1.0f); break;
    case L_CONECTANDO: cometa(t, 0.9f, 0.12f, 0.42f, 1.0f, 0.04f, 4.0f); break;
    case L_ESPERA: {
      float k = 0.18f + 0.10f * (0.5f + 0.5f * sinf(t * 1.4f));
      cometa(t, 0.08f, 0.10f, 0.55f, 1.0f, k, 5.0f);
      break;
    }
    case L_PRESENCIA: cometa(t, 0.6f, 0.15f, 0.75f, 1.0f, 0.35f, 6.0f); break;
    case L_REPOSO: llenar(0.10f, 0.30f, 1.0f, 0.03f + 0.03f * (0.5f + 0.5f * sinf(t * 0.8f))); break;
    case L_LEYENDO: cometa(t, 1.8f, 1.0f, 1.0f, 1.0f, 0.10f, 5.0f); break;
    case L_EXITO: barrido(t, 0.45f, 0.17f, 0.90f, 0.45f); break;
    case L_ATRASO: barrido(t, 0.55f, 1.0f, 0.62f, 0.08f); break;
    case L_REPETIDO: {
      float k = expf(-fmodf(t, 0.6f) * 6.0f) * (t < 1.2f ? 1.0f : 0.25f) + 0.2f;
      llenar(0.15f, 0.45f, 1.0f, k);
      break;
    }
    case L_ERROR: {
      float k = (t < 1.0f && fmodf(t, 0.33f) < 0.18f) ? 1.0f : 0.25f;
      llenar(1.0f, 0.18f, 0.25f, k);
      break;
    }
    case L_SIN_RED: llenar(0.62f, 0.38f, 1.0f, 0.25f + 0.25f * (0.5f + 0.5f * sinf(t * 3.0f))); break;
    case L_GRABANDO: cometa(t, 1.2f, 0.25f, 0.80f, 1.0f, 0.12f, 7.0f); break;
    case L_FIESTA: {
      for (int i = 0; i < LEDS_ANILLO; i++) {
        float h = fmodf(t * 0.35f + i / (float)LEDS_ANILLO, 1.0f);
        uint32_t c = tira.ColorHSV((uint16_t)(h * 65535), 200, 255);
        float k = BRILLO_LEDS / 100.0f * (0.6f + 0.4f * expf(-t));
        tira.setPixelColor(i, tira.Color(gam(((c >> 16) & 255) / 255.0f * k), gam(((c >> 8) & 255) / 255.0f * k), gam((c & 255) / 255.0f * k)));
      }
      break;
    }
  }
  float pulso = 0.35f + 0.65f * (0.5f + 0.5f * sinf(millis() / 260.0f));
  uint32_t s;
  switch (luzRed) {
    case R_EN_LINEA: s = rgb(0.17f, 0.9f, 0.45f, 0.45f); break;
    case R_SIN_SERVIDOR: s = rgb(1.0f, 0.62f, 0.08f, 0.55f); break;
    case R_SIN_WIFI: s = rgb(1.0f, 0.18f, 0.25f, 0.55f); break;
    default: s = rgb(0.12f, 0.42f, 1.0f, pulso); break;
  }
  if (luzModo == L_REPOSO) s = rgb(0.17f, 0.9f, 0.45f, 0.06f);
  tira.setPixelColor(LEDS_TOTAL - 1, s);
  tira.show();
}
