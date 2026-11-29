#pragma once
#include "config.h"

bool camaraOk = false;
static uint32_t disparoHasta = 0;

bool camaraIniciar() {
  pinMode(PIN_CAM_DISPARO, OUTPUT);
  digitalWrite(PIN_CAM_DISPARO, LOW);
  return true;
}

void camaraDisparar() {
  digitalWrite(PIN_CAM_DISPARO, HIGH);
  disparoHasta = (millis() + 80) | 1;
}

void camaraTick() {
  if (disparoHasta && (int32_t)(millis() - disparoHasta) >= 0) {
    digitalWrite(PIN_CAM_DISPARO, LOW);
    disparoHasta = 0;
  }
}
