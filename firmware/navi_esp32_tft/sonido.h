#pragma once
#include "config.h"

enum Sonido : uint8_t { S_INICIO, S_EXITO, S_ATRASO, S_REPETIDO, S_ERROR, S_SIN_RED, S_LEYENDO, S_GRABADO, S_HOLA, S_NACIO };

struct Nota {
  uint16_t hz;
  uint16_t ms;
};

QueueHandle_t colaSonido = nullptr;
bool sonidoOk = false;

static const Nota melInicio[] = { { 523, 90 }, { 659, 90 }, { 784, 90 }, { 1047, 220 }, { 0, 0 } };
static const Nota melExito[] = { { 1319, 70 }, { 1568, 70 }, { 2093, 180 }, { 0, 0 } };
static const Nota melAtraso[] = { { 988, 120 }, { 740, 200 }, { 0, 0 } };
static const Nota melRepetido[] = { { 1175, 90 }, { 0, 40 }, { 1175, 90 }, { 0, 0 } };
static const Nota melError[] = { { 196, 160 }, { 0, 60 }, { 165, 260 }, { 0, 0 } };
static const Nota melSinRed[] = { { 880, 110 }, { 659, 110 }, { 523, 180 }, { 0, 0 } };
static const Nota melLeyendo[] = { { 1760, 35 }, { 0, 0 } };
static const Nota melGrabado[] = { { 1047, 80 }, { 1319, 80 }, { 1568, 80 }, { 2093, 240 }, { 0, 0 } };
static const Nota melHola[] = { { 1568, 45 }, { 2093, 70 }, { 0, 0 } };
static const Nota melNacio[] = { { 784, 100 }, { 988, 100 }, { 1175, 100 }, { 1568, 100 }, { 1976, 100 }, { 2349, 320 }, { 0, 0 } };

static const Nota *melodia(Sonido s) {
  switch (s) {
    case S_INICIO: return melInicio;
    case S_EXITO: return melExito;
    case S_ATRASO: return melAtraso;
    case S_REPETIDO: return melRepetido;
    case S_ERROR: return melError;
    case S_SIN_RED: return melSinRed;
    case S_LEYENDO: return melLeyendo;
    case S_GRABADO: return melGrabado;
    case S_HOLA: return melHola;
    default: return melNacio;
  }
}

static void silencio() {
  ledcWrite(PIN_BUZZER, 0);
}

static void tocarNota(const Nota &n) {
  if (!n.hz) {
    silencio();
    vTaskDelay(pdMS_TO_TICKS(n.ms));
    return;
  }
  ledcChangeFrequency(PIN_BUZZER, n.hz, 10);
  uint32_t pico = 512UL * VOLUMEN / 100;
  uint32_t t0 = millis();
  uint32_t ataque = 5;
  for (;;) {
    uint32_t e = millis() - t0;
    if (e >= n.ms) break;
    float env = e < ataque ? (float)e / ataque : expf(-1.6f * (float)(e - ataque) / n.ms);
    ledcWrite(PIN_BUZZER, (uint32_t)(pico * (0.35f + 0.65f * env)));
    vTaskDelay(pdMS_TO_TICKS(5));
  }
}

static void tareaSonido(void *) {
  Sonido s;
  for (;;) {
    if (xQueueReceive(colaSonido, &s, portMAX_DELAY) == pdTRUE) {
      const Nota *m = melodia(s);
      for (int i = 0; m[i].ms; i++) tocarNota(m[i]);
      silencio();
    }
  }
}

void sonidoIniciar() {
  sonidoOk = ledcAttachChannel(PIN_BUZZER, 2000, 10, 2);
  silencio();
  colaSonido = xQueueCreate(4, sizeof(Sonido));
  if (sonidoOk) xTaskCreatePinnedToCore(tareaSonido, "navi-sonido", 3072, nullptr, 2, nullptr, 0);
}

void sonar(Sonido s) {
  if (!sonidoOk || !colaSonido) return;
  xQueueSend(colaSonido, &s, 0);
}
