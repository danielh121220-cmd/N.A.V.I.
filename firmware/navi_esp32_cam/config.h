#pragma once

#if __has_include("mis_datos.h")
#include "mis_datos.h"
#endif

#ifndef WIFI_SSID
#define WIFI_SSID "NAVI"
#endif
#ifndef WIFI_PASS
#define WIFI_PASS "12122008"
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
#define SERVER_HOST "192.168.137.1"
#define SERVER_PORT 3000
#define TERMINAL_KEY "ABRE_INICIAR_NAVI_PARA_CREAR_SERVIDOR_H"
#endif
#ifndef SERVER_HOSTS
#define SERVER_HOSTS SERVER_HOST
#endif

#define PIN_TRIGGER 13
#define USE_FLASH 0
