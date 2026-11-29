#pragma once
#include <ESP_I2S.h>
#include "config.h"

enum Sonido : uint8_t { S_INICIO, S_EXITO, S_ATRASO, S_REPETIDO, S_ERROR, S_SIN_RED, S_LEYENDO, S_GRABADO, S_HOLA, S_NACIO };

struct Nota {
  uint16_t hz;
  uint16_t ms;
};

I2SClass i2s;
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

static void tocarNota(const Nota &n, bool grave) {
  const int fs = 22050;
  int total = fs * n.ms / 1000;
  int16_t buf[256];
  float fase = 0;
  float paso = 2.0f * PI * n.hz / fs;
  float vol = VOLUMEN / 100.0f * 9000.0f;
  int ataque = fs / 200;
  int hecho = 0;
  while (hecho < total) {
    int k = min(256, total - hecho);
    for (int i = 0; i < k; i++) {
      int idx = hecho + i;
      float env = idx < ataque ? (float)idx / ataque : expf(-3.2f * (float)(idx - ataque) / total);
      float s = 0;
      if (n.hz) {
        s = sinf(fase) * 0.8f + sinf(fase * 2.0f) * (grave ? 0.35f : 0.12f);
        fase += paso;
        if (fase > 2 * PI) fase -= 2 * PI;
      }
      buf[i] = (int16_t)(s * env * vol);
    }
    i2s.write((uint8_t *)buf, k * 2);
    hecho += k;
  }
}

static void tareaSonido(void *) {
  Sonido s;
  int16_t silencio[128] = { 0 };
  for (;;) {
    if (xQueueReceive(colaSonido, &s, portMAX_DELAY) == pdTRUE) {
      const Nota *m = melodia(s);
      bool grave = s == S_ERROR;
      for (int i = 0; m[i].ms; i++) tocarNota(m[i], grave);
      for (int i = 0; i < 8; i++) i2s.write((uint8_t *)silencio, sizeof(silencio));
    }
  }
}

void sonidoIniciar() {
  i2s.setPins(PIN_I2S_BCLK, PIN_I2S_LRC, PIN_I2S_DIN);
  sonidoOk = i2s.begin(I2S_MODE_STD, 22050, I2S_DATA_BIT_WIDTH_16BIT, I2S_SLOT_MODE_MONO);
  colaSonido = xQueueCreate(4, sizeof(Sonido));
  if (sonidoOk) xTaskCreatePinnedToCore(tareaSonido, "navi-sonido", 4096, nullptr, 2, nullptr, 0);
}

void sonar(Sonido s) {
  if (!sonidoOk || !colaSonido) return;
  xQueueSend(colaSonido, &s, 0);
}
