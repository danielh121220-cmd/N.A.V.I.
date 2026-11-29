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

#define PIN_SDA 16
#define PIN_SCL 17
#define PIN_PN532_RX 16
#define PIN_PN532_TX 17
#define PIN_PN532_RESET 255
#define PIN_TFT_SCK 18
#define PIN_TFT_MOSI 21
#define PIN_TFT_CS 25
#define PIN_TFT_DC 26
#define PIN_TFT_RST 27
#define PIN_TFT_BL 14
#define PIN_LED_VERDE 33
#define PIN_LED_AMARILLO 32
#define PIN_LED_ROJO 12
#define PIN_BUZZER 23
#define PIN_CAM_DISPARO 13

#define BRILLO_LEDS 90
#define VOLUMEN 60

#define TFT_SPI_HZ 27000000
#define TFT_INVERTIR true
#define TFT_ROTACION 0
#define TFT_FRANJA 32

#define USE_PRESENCE_SENSOR 0
#define PRESENCE_MM 650
#define REPOSO_MS 90000UL

#define USAR_CAMARA 0
#define ZONA_HORARIA_S (-5 * 3600)
