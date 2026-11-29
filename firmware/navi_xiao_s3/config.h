#pragma once

#if __has_include("mis_datos.h")
#include "mis_datos.h"
#endif

#ifndef WIFI_SSID
#define WIFI_SSID "TU_RED_WIFI"
#endif
#ifndef WIFI_PASS
#define WIFI_PASS "TU_CONTRASENA_WIFI"
#endif
#ifndef WIFI_SSID_2
#define WIFI_SSID_2 ""
#define WIFI_PASS_2 ""
#endif
#ifndef WIFI_SSID_3
#define WIFI_SSID_3 ""
#define WIFI_PASS_3 ""
#endif
#ifndef TERMINAL_ID
#define TERMINAL_ID "ESP32-AULA-1"
#endif

#if __has_include("servidor.h")
#include "servidor.h"
#else
#define SERVER_HOST "192.168.1.100"
#define SERVER_PORT 3000
#define TERMINAL_KEY "ABRE_INICIAR_NAVI_PARA_CREAR_SERVIDOR_H"
#endif
#ifndef SERVER_HOSTS
#define SERVER_HOSTS SERVER_HOST
#endif

#define PIN_LEDS 1
#define PIN_I2S_BCLK 2
#define PIN_I2S_LRC 3
#define PIN_I2S_DIN 4
#define PIN_SDA 5
#define PIN_SCL 6
#define PIN_TFT_CS 43
#define PIN_TFT_DC 44
#define PIN_TFT_SCK 7
#define PIN_TFT_BL 8
#define PIN_TFT_MOSI 9

#define LEDS_ANILLO 12
#define LEDS_TOTAL 13
#define BRILLO_LEDS 90
#define VOLUMEN 60

#define TFT_SPI_HZ 40000000
#define TFT_INVERTIR true
#define TFT_ROTACION 1

#define USE_PRESENCE_SENSOR 1
#define PRESENCE_MM 650
#define REPOSO_MS 90000UL

#define USAR_CAMARA 1
#define ZONA_HORARIA_S (-5 * 3600)
