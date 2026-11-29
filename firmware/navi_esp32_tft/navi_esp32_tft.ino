#include "config.h"
#include <WiFi.h>
#include <WiFiMulti.h>
#include <WiFiUdp.h>
#include <Preferences.h>
#include <mbedtls/md.h>
#include <Wire.h>
#include <Adafruit_PN532.h>
#include <ArduinoJson.h>
#include <LittleFS.h>
#include <sys/time.h>
#include "pantalla.h"
#include "luces.h"
#include "sonido.h"
#include "camara.h"
#include "cara.h"
#if USE_PRESENCE_SENSOR
#include <Adafruit_VL53L0X.h>
Adafruit_VL53L0X lox;
#endif

#define FIRMWARE "lector-5.0-esp32tft"
#define DISCOVERY_PORT 41234
#define QUEUE_FILE "/cola.csv"
#ifndef SONAR_AL_ACERCARSE
#define SONAR_AL_ACERCARSE 0
#endif

#define JOB_SCAN 1
#define JOB_WRITTEN 2
#define JOB_FOTO 3

struct NetJob {
  uint8_t kind;
  bool ntag;
  uint32_t tap;
  uint32_t presence;
  void *foto;
  char uid[24];
  char data[280];
};

struct NetResult {
  int code;
  uint32_t ms;
  bool ntag;
  char uid[24];
  char body[1400];
};

Adafruit_PN532 nfcSer(PIN_PN532_RESET, &Serial2);
Adafruit_PN532 nfcI2c(255, 255, &Wire);
Adafruit_PN532 *nfc = &nfcI2c;
bool nfcUart = false;
bool nfcOk = false;
bool loxOk = false;
uint32_t sessionId = 0;
String lastUid = "";
unsigned long lastUidAt = 0;
unsigned long lastWifiTry = 0;
unsigned long lastPingFailAt = 0;
unsigned long lastNfcTry = 0;
unsigned long lastNfcCheck = 0;
unsigned long lastActivity = 0;
unsigned long waitingSince = 0;
unsigned long busyUntil = 0;
unsigned long bootAt = 0;
uint32_t presenceCounter = 0;
uint32_t tapCounter = 0;
bool personHere = false;
unsigned long lastSeenPerson = 0;
volatile int lastPingCode = 0;
volatile bool fotoPendiente = false;
bool wifiAlgunaVez = false;

WiFiMulti wifiMulti;
Preferences prefs;
char serverHost[48] = SERVER_HOST;
uint16_t serverPort = SERVER_PORT;
int pingFails = 0;
unsigned long lastDiscoverAt = 0;
volatile bool netWifiUp = false;
QueueHandle_t jobQ = nullptr;
QueueHandle_t resQ = nullptr;
WiFiClient net;
volatile int queueCount = 0;
volatile bool keyBad = false;
bool keyBadShown = false;

String baseUrl();
void addNetworks();
void loadServer();
String hmacHex(const char *msg);
bool discoverServer();
bool timeValid();
void setClock(uint32_t epoch);
int hexNibble(char c);
int hexToBytes(const char *hex, uint8_t *out, int maxLen);
String writeNdef(const char *hex);
void reportWrite(const String &job, const String &uid, const String &err);
void handleWrite(JsonDocument &r, const String &uid, bool ntag);
bool ndefComplete(const uint8_t *m, uint16_t n);
String parseCredential(const uint8_t *m, uint16_t n);
String readCredential(uint8_t uidLen);
void queueOffline(const char *uid, const char *cred, bool ntag);
int countQueue();
void syncQueue();
void ping();
bool netOpen(uint32_t timeoutMs);
int netReadByte(uint32_t start, uint32_t timeoutMs);
bool netReadLine(String &line, uint32_t start, uint32_t timeoutMs);
int netRead(String &out, uint32_t timeoutMs);
int netSend(const char *path, const char *ctype, const uint8_t *data, size_t len, String &out, uint32_t timeoutMs, int tries);
int netPost(const char *path, const String &body, String &out, uint32_t timeoutMs, int tries = 2);
void sendScan(const String &uid, const String &cred, bool ntag);
void netScan(NetJob &j);
void netFoto(NetJob &j);
void netTask(void *arg);
void handleResult(NetResult &r);
void mostrar(const Escena &e, Sonido s);
void primerNombre(const char *full, char *out, size_t n);
void horaCorta(const char *t, char *out, size_t n);
void updatePresence();
void actualizarBase();
void scanI2C();
bool nfcAlive();
bool startNfc();
void tomarFoto();

String baseUrl() {
  return String("http://") + serverHost + ":" + String(serverPort);
}

void addNetworks() {
  wifiMulti.addAP(WIFI_SSID, WIFI_PASS);
  if (strlen(WIFI_SSID_2)) wifiMulti.addAP(WIFI_SSID_2, WIFI_PASS_2);
  if (strlen(WIFI_SSID_3)) wifiMulti.addAP(WIFI_SSID_3, WIFI_PASS_3);
}

void loadServer() {
  prefs.begin("navi", false);
  String fw = prefs.getString("fwhost", "");
  String host = prefs.getString("host", "");
  uint16_t port = prefs.getUShort("port", 0);
  if (fw == SERVER_HOST && host.length() && host.length() < sizeof(serverHost) && port) {
    strncpy(serverHost, host.c_str(), sizeof(serverHost) - 1);
    serverPort = port;
  }
}

String hmacHex(const char *msg) {
  uint8_t out[32];
  const mbedtls_md_info_t *info = mbedtls_md_info_from_type(MBEDTLS_MD_SHA256);
  if (!info || mbedtls_md_hmac(info, (const unsigned char *)TERMINAL_KEY, strlen(TERMINAL_KEY), (const unsigned char *)msg, strlen(msg), out) != 0) return "";
  char hex[65];
  for (int i = 0; i < 32; i++) snprintf(hex + i * 2, 3, "%02x", out[i]);
  return String(hex);
}

bool discoverServer() {
  if (WiFi.status() != WL_CONNECTED) return false;
  WiFiUDP udp;
  if (!udp.begin(0)) return false;
  char nonce[24];
  snprintf(nonce, sizeof(nonce), "%08lx%08lx", (unsigned long)esp_random(), (unsigned long)esp_random());
  String query = String("NAVI?") + nonce;
  String proof = hmacHex(nonce);
  IPAddress targets[2] = { IPAddress(255, 255, 255, 255), WiFi.broadcastIP() };
  for (int round = 0; round < 3; round++) {
    for (int t = 0; t < 2; t++) {
      udp.beginPacket(targets[t], DISCOVERY_PORT);
      udp.print(query);
      udp.endPacket();
    }
    uint32_t start = millis();
    while (millis() - start < 700) {
      int n = udp.parsePacket();
      if (n > 0) {
        char buf[320];
        int len = udp.read(buf, sizeof(buf) - 1);
        if (len <= 0) continue;
        buf[len] = 0;
        JsonDocument d;
        if (deserializeJson(d, buf)) continue;
        const char *p = d["proof"] | "";
        uint16_t port = d["port"] | 0;
        if (!proof.length() || proof != p || !port) continue;
        String ip = udp.remoteIP().toString();
        udp.stop();
        bool changed = ip != serverHost || port != serverPort;
        strncpy(serverHost, ip.c_str(), sizeof(serverHost) - 1);
        serverHost[sizeof(serverHost) - 1] = 0;
        serverPort = port;
        prefs.putString("fwhost", SERVER_HOST);
        prefs.putString("host", ip);
        prefs.putUShort("port", port);
        if (changed) Serial.println("Servidor encontrado en la red: " + baseUrl());
        return true;
      }
      delay(10);
    }
  }
  udp.stop();
  return false;
}

bool timeValid() {
  return time(nullptr) > 1700000000;
}

void setClock(uint32_t epoch) {
  if (epoch < 1700000000) return;
  struct timeval tv = { (time_t)epoch, 0 };
  settimeofday(&tv, nullptr);
}

int hexNibble(char c) {
  if (c >= '0' && c <= '9') return c - '0';
  if (c >= 'A' && c <= 'F') return c - 'A' + 10;
  if (c >= 'a' && c <= 'f') return c - 'a' + 10;
  return -1;
}

int hexToBytes(const char *hex, uint8_t *out, int maxLen) {
  int n = 0;
  for (int i = 0; hex[i] && hex[i + 1] && n < maxLen; i += 2) {
    int hi = hexNibble(hex[i]);
    int lo = hexNibble(hex[i + 1]);
    if (hi < 0 || lo < 0) return -1;
    out[n++] = (hi << 4) | lo;
  }
  return n;
}

String writeNdef(const char *hex) {
  uint8_t data[144];
  int n = hexToBytes(hex, data, sizeof(data));
  if (n <= 0) return "Datos inválidos";
  while (n % 4) data[n++] = 0x00;
  for (int i = 0; i < n; i += 4) {
    uint8_t page = 4 + i / 4;
    if (page > 39) return "Datos muy grandes";
    if (!nfc->ntag2xx_WritePage(page, data + i)) return "Se movió el llavero";
  }
  return "";
}

void reportWrite(const String &job, const String &uid, const String &err) {
  JsonDocument doc;
  doc["job"] = job;
  doc["uid"] = uid;
  doc["ok"] = err.length() == 0;
  if (err.length()) doc["error"] = err;
  doc["terminal_id"] = TERMINAL_ID;
  NetJob j = {};
  j.kind = JOB_WRITTEN;
  serializeJson(doc, j.data, sizeof(j.data));
  if (jobQ) xQueueSend(jobQ, &j, pdMS_TO_TICKS(50));
}

void handleWrite(JsonDocument &r, const String &uid, bool ntag) {
  String job = r["job"] | "";
  const char *ndef = r["ndef"] | "";
  String expected = r["cred"] | "";
  char nombre[24];
  primerNombre(r["student_name"] | "", nombre, sizeof(nombre));
  mostrar(escenaNueva(M_GRABANDO, "Grabando llavero", nombre, "No lo retires", 8000), S_LEYENDO);
  delay(250);
  String err = ntag ? writeNdef(ndef) : String("No es un llavero NTAG");
  if (!err.length() && readCredential(7) != expected) err = "No se pudo verificar";
  reportWrite(job, uid, err);
  if (err.length()) {
    mostrar(escenaNueva(M_ERROR, "No se grabó", err.c_str(), "Vuelve a acercarlo", 3200), S_ERROR);
  } else {
    mostrar(escenaNueva(M_GRABADO, "¡Llavero listo!", nombre[0] ? nombre : "Ya puede marcar", "Grabado", 2800), S_GRABADO);
  }
  lastUid = "";
  busyUntil = millis() + 1200;
}

bool ndefComplete(const uint8_t *m, uint16_t n) {
  uint16_t i = 0;
  while (i < n) {
    uint8_t t = m[i];
    if (t == 0x00) {
      i++;
      continue;
    }
    if (t == 0xFE) return true;
    if (i + 1 >= n) return false;
    uint16_t len = m[i + 1];
    uint16_t hdr = 2;
    if (len == 0xFF) {
      if (i + 3 >= n) return false;
      len = ((uint16_t)m[i + 2] << 8) | m[i + 3];
      hdr = 4;
    }
    if (t == 0x03) return i + hdr + len <= n;
    i += hdr + len;
  }
  return false;
}

String parseCredential(const uint8_t *m, uint16_t n) {
  uint16_t i = 0;
  while (i < n) {
    uint8_t t = m[i++];
    if (t == 0x00) continue;
    if (t == 0xFE || i >= n) break;
    uint16_t len = m[i++];
    if (len == 0xFF) {
      if (i + 1 >= n) break;
      len = ((uint16_t)m[i] << 8) | m[i + 1];
      i += 2;
    }
    if (t != 0x03) {
      i += len;
      continue;
    }
    uint16_t end = i + len;
    if (end > n) end = n;
    while (i + 2 < end) {
      uint8_t h = m[i++];
      uint8_t typeLen = m[i++];
      uint32_t payLen = 0;
      if (h & 0x10) {
        payLen = m[i++];
      } else {
        if (i + 3 >= end) break;
        payLen = ((uint32_t)m[i] << 24) | ((uint32_t)m[i + 1] << 16) | ((uint32_t)m[i + 2] << 8) | m[i + 3];
        i += 4;
      }
      uint8_t idLen = (h & 0x08) ? m[i++] : 0;
      if ((uint32_t)i + typeLen + idLen + payLen > end) break;
      bool isText = (h & 0x07) == 0x01 && typeLen == 1 && m[i] == 'T';
      i += typeLen + idLen;
      if (isText && payLen > 1) {
        uint8_t langLen = m[i] & 0x3F;
        String txt = "";
        for (uint32_t k = 1 + langLen; k < payLen; k++) txt += (char)m[i + k];
        if (txt.startsWith("NAVI1.")) return txt;
      }
      i += payLen;
      if (h & 0x40) break;
    }
    break;
  }
  return "";
}

String readCredential(uint8_t uidLen) {
  if (uidLen != 7) return "";
  uint8_t mem[144];
  uint8_t page[4];
  uint16_t n = 0;
  for (uint8_t p = 4; p < 40 && n + 4 <= sizeof(mem); p++) {
    if (!nfc->ntag2xx_ReadPage(p, page)) break;
    memcpy(mem + n, page, 4);
    n += 4;
    if (ndefComplete(mem, n)) break;
  }
  return parseCredential(mem, n);
}

void queueOffline(const char *uid, const char *cred, bool ntag) {
  File f = LittleFS.open(QUEUE_FILE, "a");
  if (!f) return;
  uint32_t epoch = timeValid() ? (uint32_t)time(nullptr) : 0;
  f.printf("%s,%lu,%lu,%lu,%s,%d\n", uid, (unsigned long)epoch, (unsigned long)sessionId, (unsigned long)millis(), cred, ntag ? 1 : 0);
  f.close();
  queueCount = queueCount + 1;
}

int countQueue() {
  int n = 0;
  File f = LittleFS.open(QUEUE_FILE, "r");
  if (!f) return 0;
  while (f.available())
    if (f.read() == '\n') n++;
  f.close();
  return n;
}

void syncQueue() {
  if (WiFi.status() != WL_CONNECTED || queueCount <= 0 || !LittleFS.exists(QUEUE_FILE)) return;
  File f = LittleFS.open(QUEUE_FILE, "r");
  if (!f) return;
  JsonDocument doc;
  doc["terminal_id"] = TERMINAL_ID;
  JsonArray recs = doc["records"].to<JsonArray>();
  String rest = "";
  int count = 0;
  while (f.available()) {
    String line = f.readStringUntil('\n');
    line.trim();
    if (!line.length()) continue;
    if (count >= 50) {
      rest += line + "\n";
      continue;
    }
    int c1 = line.indexOf(','), c2 = line.indexOf(',', c1 + 1), c3 = line.indexOf(',', c2 + 1);
    if (c1 < 0 || c2 < 0 || c3 < 0) continue;
    int c4 = line.indexOf(',', c3 + 1);
    int c5 = c4 < 0 ? -1 : line.indexOf(',', c4 + 1);
    String uid = line.substring(0, c1);
    uint32_t epoch = line.substring(c1 + 1, c2).toInt();
    uint32_t sess = line.substring(c2 + 1, c3).toInt();
    uint32_t ms = line.substring(c3 + 1, c4 < 0 ? line.length() : c4).toInt();
    String cred = c4 < 0 ? "" : line.substring(c4 + 1, c5 < 0 ? line.length() : c5);
    bool ntag = c5 >= 0 && line.substring(c5 + 1).toInt() == 1;
    if (!epoch && sess == sessionId && timeValid()) epoch = (uint32_t)time(nullptr) - (millis() - ms) / 1000;
    if (!epoch) {
      if (sess == sessionId) rest += line + "\n";
      continue;
    }
    JsonObject r = recs.add<JsonObject>();
    r["uid"] = uid;
    r["ts"] = epoch;
    if (cred.length()) r["cred"] = cred;
    if (ntag) r["ntag"] = true;
    count++;
  }
  f.close();
  if (!count) {
    queueCount = countQueue();
    return;
  }
  String body;
  serializeJson(doc, body);
  String out;
  int code = netPost("/api/attendance/batch", body, out, 6000);
  if (code == 200) {
    if (rest.length()) {
      File w = LittleFS.open(QUEUE_FILE, "w");
      w.print(rest);
      w.close();
    } else {
      LittleFS.remove(QUEUE_FILE);
    }
    queueCount = countQueue();
    Serial.printf("Cola sincronizada: %d registros\n", count);
  }
}

void ping() {
  static unsigned long lastCamPing = 0;
  if (WiFi.status() != WL_CONNECTED) return;
  String body = String("{\"terminal_id\":\"") + TERMINAL_ID + "\",\"kind\":\"LECTOR\",\"firmware\":\"" + FIRMWARE + "\",\"ip\":\"" + WiFi.localIP().toString() + "\",\"rssi\":" + String(WiFi.RSSI()) + "}";
  String out;
  uint32_t t0 = millis();
  int code = netPost("/api/terminal/ping", body, out, 2500, 1);
  if (code <= 0) {
    lastPingFailAt = millis();
    pingFails++;
  } else {
    pingFails = 0;
  }
  if (code != lastPingCode) {
    if (code == 200) Serial.printf("Servidor conectado (%lu ms). En la app: Lector -> Hardware conectado -> En linea\n", (unsigned long)(millis() - t0));
    else if (code < 0) Serial.println("No llego al servidor " + baseUrl() + ": revisa que INICIAR_NAVI este abierto, que la PC y el lector esten en el mismo WiFi y el Firewall de Windows");
    else if (code != 401) Serial.printf("El servidor respondio %d\n", code);
  }
  lastPingCode = code;
  if (code == 200) {
    keyBad = false;
    JsonDocument doc;
    if (!deserializeJson(doc, out)) setClock(doc["server_time"] | 0);
    if (camaraOk && (!lastCamPing || millis() - lastCamPing > 60000)) {
      lastCamPing = millis();
      String cam = String("{\"terminal_id\":\"") + TERMINAL_ID + "\",\"kind\":\"CAMARA\",\"firmware\":\"" + FIRMWARE + "\",\"ip\":\"" + WiFi.localIP().toString() + "\",\"rssi\":" + String(WiFi.RSSI()) + "}";
      netPost("/api/terminal/ping", cam, out, 2500, 1);
    }
  } else if (code == 401) {
    if (!keyBad) Serial.println("Clave de terminal incorrecta: abre INICIAR_NAVI en la PC y vuelve a subir el programa");
    keyBad = true;
  }
}

bool netOpen(uint32_t timeoutMs) {
  if (net.connected()) return true;
  net.stop();
  if (!net.connect(serverHost, serverPort, (int32_t)timeoutMs)) return false;
  net.setNoDelay(true);
  return true;
}

int netReadByte(uint32_t start, uint32_t timeoutMs) {
  while (!net.available()) {
    if (!net.connected()) return -1;
    if (millis() - start > timeoutMs) return -2;
    delay(1);
  }
  return net.read();
}

bool netReadLine(String &line, uint32_t start, uint32_t timeoutMs) {
  line = "";
  for (;;) {
    int c = netReadByte(start, timeoutMs);
    if (c < 0) return false;
    if (c == '\r') continue;
    if (c == '\n') return true;
    if (line.length() < 400) line += (char)c;
  }
}

int netRead(String &out, uint32_t timeoutMs) {
  uint32_t start = millis();
  String line;
  if (!netReadLine(line, start, timeoutMs)) return -2;
  int sp = line.indexOf(' ');
  int code = sp > 0 ? line.substring(sp + 1).toInt() : 0;
  if (code <= 0) return -4;
  long len = -1;
  bool chunked = false;
  bool close = false;
  for (;;) {
    if (!netReadLine(line, start, timeoutMs)) return -2;
    if (!line.length()) break;
    line.toLowerCase();
    if (line.startsWith("content-length:")) len = line.substring(15).toInt();
    else if (line.startsWith("transfer-encoding:") && line.indexOf("chunked") > 0) chunked = true;
    else if (line.startsWith("connection:") && line.indexOf("close") > 0) close = true;
  }
  out = "";
  if (chunked) {
    for (;;) {
      if (!netReadLine(line, start, timeoutMs)) return -2;
      long n = strtol(line.c_str(), nullptr, 16);
      if (n <= 0) {
        netReadLine(line, start, timeoutMs);
        break;
      }
      for (long i = 0; i < n; i++) {
        int c = netReadByte(start, timeoutMs);
        if (c < 0) return -2;
        if (out.length() < 4000) out += (char)c;
      }
      netReadLine(line, start, timeoutMs);
    }
  } else if (len >= 0) {
    out.reserve(len);
    for (long i = 0; i < len; i++) {
      int c = netReadByte(start, timeoutMs);
      if (c < 0) return -2;
      out += (char)c;
    }
  } else {
    close = true;
    for (;;) {
      int c = netReadByte(start, timeoutMs);
      if (c < 0) break;
      if (out.length() < 4000) out += (char)c;
    }
  }
  if (close) net.stop();
  return code;
}

int netSend(const char *path, const char *ctype, const uint8_t *data, size_t len, String &out, uint32_t timeoutMs, int tries) {
  for (int attempt = 0; attempt < tries; attempt++) {
    if (WiFi.status() != WL_CONNECTED) return -1;
    bool reused = net.connected();
    if (!netOpen(attempt ? 2500 : 1500)) {
      net.stop();
      continue;
    }
    while (net.available()) net.read();
    String req;
    req.reserve(300);
    req += "POST ";
    req += path;
    req += " HTTP/1.1\r\nHost: ";
    req += serverHost;
    req += ":";
    req += String(serverPort);
    req += "\r\nX-Terminal-Key: ";
    req += TERMINAL_KEY;
    req += "\r\nX-Terminal-Id: ";
    req += TERMINAL_ID;
    req += "\r\nContent-Type: ";
    req += ctype;
    req += "\r\nConnection: keep-alive\r\nContent-Length: ";
    req += String((unsigned long)len);
    req += "\r\n\r\n";
    bool ok = net.write((const uint8_t *)req.c_str(), req.length()) == req.length();
    size_t sent = 0;
    while (ok && sent < len) {
      size_t k = min((size_t)4096, len - sent);
      size_t w = net.write(data + sent, k);
      if (!w) ok = false;
      sent += w;
    }
    if (!ok) {
      net.stop();
      continue;
    }
    int code = netRead(out, timeoutMs);
    if (code > 0) return code;
    net.stop();
    if (!reused) return -1;
  }
  return -1;
}

int netPost(const char *path, const String &body, String &out, uint32_t timeoutMs, int tries) {
  return netSend(path, "application/json", (const uint8_t *)body.c_str(), body.length(), out, timeoutMs, tries);
}

void sendScan(const String &uid, const String &cred, bool ntag) {
  NetJob j = {};
  j.kind = JOB_SCAN;
  j.ntag = ntag;
  j.tap = ++tapCounter;
  j.presence = presenceCounter;
  strncpy(j.uid, uid.c_str(), sizeof(j.uid) - 1);
  strncpy(j.data, cred.c_str(), sizeof(j.data) - 1);
  if (!jobQ || xQueueSend(jobQ, &j, 0) != pdTRUE) {
    mostrar(escenaNueva(M_ERROR, "Estoy ocupado", "Acerca tu llavero otra vez", "", 2200), S_ERROR);
    lastUid = "";
    return;
  }
  waitingSince = millis();
}

void netScan(NetJob &j) {
  static NetResult r;
  memset(&r, 0, sizeof(r));
  strncpy(r.uid, j.uid, sizeof(r.uid) - 1);
  r.ntag = j.ntag;
  if (WiFi.status() != WL_CONNECTED) {
    queueOffline(j.uid, j.data, j.ntag);
    r.code = -2;
    xQueueSend(resQ, &r, pdMS_TO_TICKS(200));
    return;
  }
  if (lastPingCode < 0 && millis() - lastPingFailAt < 6000) {
    queueOffline(j.uid, j.data, j.ntag);
    r.code = -1;
    xQueueSend(resQ, &r, pdMS_TO_TICKS(200));
    return;
  }
  JsonDocument doc;
  doc["uid"] = j.uid;
  doc["terminal_id"] = TERMINAL_ID;
  doc["tap"] = String(sessionId) + "-" + String(j.tap);
  if (j.data[0]) doc["cred"] = j.data;
  if (j.ntag) doc["ntag"] = true;
  if (loxOk) doc["presence_id"] = String(sessionId) + "-" + String(j.presence);
  String body;
  serializeJson(doc, body);
  String out;
  uint32_t t0 = millis();
  int code = netPost("/api/attendance/scan", body, out, 3500);
  r.ms = millis() - t0;
  if (code <= 0) {
    queueOffline(j.uid, j.data, j.ntag);
    r.code = -1;
    Serial.printf("Servidor no respondio en %lu ms: guardado en la cola\n", (unsigned long)r.ms);
  } else {
    r.code = code;
    strncpy(r.body, out.c_str(), sizeof(r.body) - 1);
    Serial.printf("Servidor respondio en %lu ms\n", (unsigned long)r.ms);
  }
  xQueueSend(resQ, &r, pdMS_TO_TICKS(200));
}

void netFoto(NetJob &j) {
#if USAR_CAMARA
  camera_fb_t *fb = (camera_fb_t *)j.foto;
  if (fb && WiFi.status() == WL_CONNECTED && lastPingCode == 200) {
    String out;
    uint32_t t0 = millis();
    int code = netSend("/api/camera/snapshot", "image/jpeg", fb->buf, fb->len, out, 4000, 1);
    Serial.printf("Foto %u bytes enviada (%d) en %lu ms\n", (unsigned)fb->len, code, (unsigned long)(millis() - t0));
  }
  camaraSoltar(fb);
#endif
  fotoPendiente = false;
}

void netTask(void *arg) {
  unsigned long lastPingAt = 0;
  unsigned long lastSyncAt = 0;
  bool wasUp = false;
  queueCount = countQueue();
  NetJob j;
  for (;;) {
    if (xQueueReceive(jobQ, &j, pdMS_TO_TICKS(150)) == pdTRUE) {
      if (j.kind == JOB_SCAN) netScan(j);
      else if (j.kind == JOB_FOTO) netFoto(j);
      else if (j.kind == JOB_WRITTEN && WiFi.status() == WL_CONNECTED) {
        String out;
        netPost("/api/terminal/written", String(j.data), out, 2500);
      }
      continue;
    }
    bool up = WiFi.status() == WL_CONNECTED;
    netWifiUp = up;
    if (!up) {
      if (wasUp) net.stop();
      wasUp = false;
      if (millis() - lastWifiTry > 12000) {
        while (xQueueReceive(jobQ, &j, 0) == pdTRUE) {
          if (j.kind == JOB_SCAN) netScan(j);
          else if (j.kind == JOB_FOTO) netFoto(j);
        }
        lastWifiTry = millis();
        if (wifiMulti.run(5000) == WL_CONNECTED) {
          WiFi.setSleep(false);
          Serial.printf("WiFi OK (%s), IP del lector: %s\n", WiFi.SSID().c_str(), WiFi.localIP().toString().c_str());
        }
      }
      continue;
    }
    unsigned long now = millis();
    if (!wasUp) {
      wasUp = true;
      lastPingAt = 0;
      lastSyncAt = 0;
      pingFails = 0;
    }
    if (pingFails >= 2 && (!lastDiscoverAt || now - lastDiscoverAt > 8000)) {
      lastDiscoverAt = now ? now : 1;
      if (discoverServer()) {
        net.stop();
        pingFails = 0;
        lastPingAt = 0;
      } else {
        pingFails = 2;
      }
      continue;
    }
    if (!lastPingAt || now - lastPingAt > (lastPingCode == 200 ? 20000UL : 5000UL)) {
      lastPingAt = now ? now : 1;
      ping();
      continue;
    }
    if (queueCount > 0 && lastPingCode == 200 && (!lastSyncAt || now - lastSyncAt > 2000)) {
      lastSyncAt = now ? now : 1;
      syncQueue();
    }
  }
}

void mostrar(const Escena &e, Sonido s) {
  caraMostrar(e);
  sonar(s);
  lastActivity = millis();
}

void primerNombre(const char *full, char *out, size_t n) {
  size_t i = 0;
  while (*full == ' ') full++;
  while (full[i] && full[i] != ' ' && i < n - 1) {
    out[i] = full[i];
    i++;
  }
  out[i] = 0;
  bool hayMinuscula = false;
  for (size_t k = 0; k < i; k++)
    if (out[k] >= 'a' && out[k] <= 'z') hayMinuscula = true;
  for (size_t k = 1; k < i && !hayMinuscula; k++) {
    if (out[k] >= 'A' && out[k] <= 'Z') out[k] += 32;
    else if ((uint8_t)out[k - 1] == 0xC3 && (uint8_t)out[k] >= 0x80 && (uint8_t)out[k] <= 0x9E && (uint8_t)out[k] != 0x97 && k >= 2) out[k] += 0x20;
  }
  if (out[0] >= 'a' && out[0] <= 'z') out[0] -= 32;
}

void horaCorta(const char *t, char *out, size_t n) {
  snprintf(out, n, "%.5s", t ? t : "");
}

void handleResult(NetResult &r) {
  waitingSince = 0;
  String uid = String(r.uid);
  busyUntil = millis() + 900;
  if (r.code == -2) {
    mostrar(escenaNueva(M_SIN_RED, "Guardado", "Se enviará al volver el WiFi", "Sin WiFi", 2600), S_SIN_RED);
    return;
  }
  if (r.code <= 0) {
    mostrar(escenaNueva(M_SIN_RED, "Guardado", "El servidor no respondió", "En la cola", 2600), S_SIN_RED);
    return;
  }
  if (r.code == 401) {
    mostrar(escenaNueva(M_ERROR, "Clave incorrecta", "", "Abre INICIAR_NAVI", 4000), S_ERROR);
    return;
  }
  JsonDocument doc;
  if (deserializeJson(doc, r.body)) {
    mostrar(escenaNueva(M_ERROR, "Algo salió mal", "", "Respuesta inválida", 2600), S_ERROR);
    return;
  }
  String status = doc["status"] | "ERROR";
  if (status == "REPETIDO") {
    caraVolver();
    return;
  }
  if (status == "GRABAR") {
    handleWrite(doc, uid, r.ntag);
    return;
  }
  char nombre[24], hora[8], tmp[64], chipTxt[40];
  primerNombre(doc["student_name"] | "", nombre, sizeof(nombre));
  horaCorta(doc["time"] | "", hora, sizeof(hora));
  bool review = doc["review"] | false;
  bool gone = doc["mascot_gone"] | false;
  const char *l1 = doc["display"]["line1"] | "";
  const char *l2 = doc["display"]["line2"] | "";
  const char *l3 = doc["display"]["line3"] | "";
  const char *bmp = doc["mascot"] | "";
  const char *mascotName = doc["mascot_name"] | "";
  if (status == "GRABADO") {
    mostrar(escenaNueva(M_GRABADO, "¡Llavero listo!", nombre[0] ? nombre : "Ya puede marcar", "Grabado", 2600), S_GRABADO);
    return;
  }
  if (status == "ERROR_GRABAR") {
    mostrar(escenaNueva(M_ERROR, "No se grabó", l2[0] ? l2 : "Inténtalo otra vez", "Vuelve a acercarlo", 3000), S_ERROR);
    return;
  }
  if (status == "EMERGENCIA") {
    mostrar(escenaNueva(M_EMERGENCIA, "Ficha médica", nombre[0] ? nombre : "Abierta en la app", "Emergencia", 4500), S_ERROR);
    return;
  }
  if (status == "DESCONOCIDO") {
    mostrar(escenaNueva(M_DESCONOCIDO, "Llavero no registrado", "", "Avisa a tu docente", 2800), S_ERROR);
    return;
  }
  Escena e = {};
  Sonido s = S_EXITO;
  bool nacio = strncmp(l1, "NACIO", 5) == 0;
  if (status == "A_TIEMPO" && !review) {
    snprintf(tmp, sizeof(tmp), "¡Hola, %s!", nombre);
    snprintf(chipTxt, sizeof(chipTxt), "A tiempo · %s", hora);
    e = escenaNueva(M_EXITO, tmp, "", chipTxt, 2600);
  } else if (status == "A_TIEMPO" || status == "TARDE") {
    snprintf(tmp, sizeof(tmp), "Hola, %s", nombre);
    if (review) snprintf(chipTxt, sizeof(chipTxt), "En revisión · %s", hora);
    else snprintf(chipTxt, sizeof(chipTxt), "Atraso · %s", hora);
    e = escenaNueva(status == "TARDE" && !review ? M_ATRASO : M_REVISION, tmp, review ? "Tu docente lo revisará" : "", chipTxt, 2900);
    s = S_ATRASO;
  } else if (status == "DUPLICADO") {
    snprintf(chipTxt, sizeof(chipTxt), "%s · %s", nombre, hora);
    e = escenaNueva(M_REPETIDO, "¡Ya marcaste!", "", chipTxt, 2400);
    s = S_REPETIDO;
  } else {
    snprintf(tmp, sizeof(tmp), "Código %d", r.code);
    mostrar(escenaNueva(M_ERROR, "Algo salió mal", l1[0] ? l1 : "Error del servidor", tmp, 2600), S_ERROR);
    return;
  }
  if (strlen(bmp) == 256 && hexToBytes(bmp, e.mascota, sizeof(e.mascota)) == 128) {
    e.hayMascota = true;
    e.indiceMascota = doc["mascot_index"] | 0;
  }
  if (nacio) {
    e.modo = M_NACIO;
    snprintf(e.titulo, sizeof(e.titulo), "¡Nació %s!", mascotName[0] ? mascotName : "tu mascota");
    snprintf(e.detalle, sizeof(e.detalle), "%s", l3[0] ? "" : "Ábrela en la app");
    e.chip[0] = 0;
    e.duracion = 7000;
    s = S_NACIO;
  } else if (gone) {
    snprintf(e.detalle, sizeof(e.detalle), "Elige mascota en la app");
  } else if (strcmp(l2, "ME SALVASTE!") == 0) {
    snprintf(e.detalle, sizeof(e.detalle), "¡Me salvaste!");
  } else if (e.hayMascota && !e.detalle[0] && mascotName[0] && e.modo == M_EXITO) {
    snprintf(e.detalle, sizeof(e.detalle), "%s está feliz", mascotName);
  }
  if (l3[0]) {
    strncpy(e.codigo, l3, sizeof(e.codigo) - 1);
    e.duracion = 7000;
  }
  mostrar(e, s);
}

void updatePresence() {
#if USE_PRESENCE_SENSOR
  static unsigned long lastRead = 0;
  if (!loxOk || millis() - lastRead < 40) return;
  lastRead = millis();
  if (!lox.isRangeComplete()) return;
  uint16_t mm = lox.readRange();
  bool near = mm > 30 && mm < PRESENCE_MM;
  if (near) {
    if (!personHere) {
      presenceCounter++;
#if SONAR_AL_ACERCARSE
      if (modoBase == M_ESPERA || modoBase == M_REPOSO) sonar(S_HOLA);
#endif
    }
    personHere = true;
    lastSeenPerson = millis();
    lastActivity = millis();
  } else if (personHere && millis() - lastSeenPerson > 700) {
    personHere = false;
  }
#endif
}

void actualizarBase() {
  bool up = netWifiUp;
  if (up) wifiAlgunaVez = true;
  EstadoRed red = !up ? R_SIN_WIFI : (lastPingCode == 200 ? R_EN_LINEA : (lastPingCode == 0 ? R_BUSCANDO : R_SIN_SERVIDOR));
  caraEstado(red, queueCount);
  Modo m;
  if (!nfcOk) m = M_SIN_LECTOR;
  else if (!wifiAlgunaVez && millis() - bootAt < 15000) m = M_CONECTANDO;
  else if (personHere) m = M_PRESENCIA;
  else if (loxOk && millis() - lastActivity > REPOSO_MS) m = M_REPOSO;
  else m = M_ESPERA;
  caraBase(m);
}

void scanI2C() {
  if (nfcUart) return;
  String found = "";
  for (uint8_t a = 1; a < 127; a++) {
    Wire.beginTransmission(a);
    if (Wire.endTransmission() == 0) {
      char b[8];
      snprintf(b, sizeof(b), " 0x%02X", a);
      found += b;
      if (a == 0x24) found += " (PN532)";
      if (a == 0x29) found += " (VL53L0X)";
    }
  }
  Serial.println("Modulos I2C encontrados:" + (found.length() ? found : String(" ninguno")));
  if (!nfcOk && found.indexOf("0x24") < 0) Serial.println("El PN532 no responde en I2C (0x24): pon el switch 1 en ON y el 2 en OFF, revisa SDA al GPIO 16 y SCL al GPIO 17, VCC a 3V3 y GND, y desconecta y conecta el USB");
}

void nfcFlush() {
  if (!nfcUart) return;
  delay(2);
  while (Serial2.available()) Serial2.read();
}

bool nfcAlive() {
  for (int i = 0; i < 4; i++) {
    delay(i ? 250 : 120);
    nfcFlush();
    if (nfc->getFirmwareVersion()) return true;
  }
  return false;
}

void busNfc(bool uart) {
  if (uart) {
    Wire.end();
    Serial2.begin(115200, SERIAL_8N1, PIN_PN532_RX, PIN_PN532_TX);
  } else {
    Serial2.end();
    pinMode(PIN_PN532_RX, INPUT);
    pinMode(PIN_PN532_TX, INPUT);
    Wire.begin(PIN_SDA, PIN_SCL);
    Wire.setClock(100000);
    Wire.setTimeOut(250);
  }
}

uint32_t probarNfc(bool uart) {
  nfcUart = uart;
  nfc = uart ? &nfcSer : &nfcI2c;
  busNfc(uart);
  nfc->begin();
  if (uart) Serial2.setTimeout(80);
  uint32_t v = 0;
  for (int i = 0; i < 3 && !v; i++) {
    delay(100);
    nfcFlush();
    v = nfc->getFirmwareVersion();
  }
  return v;
}

bool startNfc() {
  Preferences np;
  np.begin("navi-nfc", false);
  bool primero = np.getBool("uart", false);
  uint32_t v = probarNfc(primero);
  if (!v) v = probarNfc(!primero);
  nfcOk = v != 0;
  if (nfcOk) {
    if (nfcUart != primero) np.putBool("uart", nfcUart);
    nfcFlush();
    nfc->SAMConfig();
    nfc->setPassiveActivationRetries(nfcUart ? 0x02 : 0x10);
    Serial.printf("PN532 v%d.%d listo por %s\n", (int)((v >> 16) & 0xFF), (int)((v >> 8) & 0xFF), nfcUart ? "UART (GPIO 16 y 17)" : "I2C (GPIO 16 y 17)");
  } else {
    nfcUart = primero;
    nfc = primero ? &nfcSer : &nfcI2c;
    busNfc(primero);
  }
  np.end();
  return nfcOk;
}

void tomarFoto() {
  camaraDisparar();
#if USAR_CAMARA
  if (!camaraOk || fotoPendiente || !jobQ) return;
  camera_fb_t *fb = camaraFoto();
  if (!fb) return;
  NetJob j = {};
  j.kind = JOB_FOTO;
  j.foto = fb;
  fotoPendiente = true;
  if (xQueueSend(jobQ, &j, 0) != pdTRUE) {
    camaraSoltar(fb);
    fotoPendiente = false;
  }
#endif
}

void setup() {
  Serial.begin(115200);
  delay(200);
  bootAt = millis();
  Serial.println();
  Serial.println("N.A.V.I lector " FIRMWARE " iniciando");
  lucesIniciar();
  if (!pantallaIniciar()) Serial.println("Pantalla: no hubo memoria para las franjas de dibujo");
  caraIniciar();
  sonidoIniciar();
  sonar(S_INICIO);
  sessionId = esp_random() % 100000;
  Serial.println("Preparando la memoria (la primera vez tarda hasta 30 s)...");
  LittleFS.begin(true);
  startNfc();
  scanI2C();
  if (!nfcOk) Serial.println("PN532 no detectado. En I2C: switch 1 ON y 2 OFF, SDA al GPIO 16 y SCL al GPIO 17. En UART: los dos switches en OFF, TXD al GPIO 16 y RXD al GPIO 17.");
#if USE_PRESENCE_SENSOR
  loxOk = lox.begin();
  if (loxOk) lox.startRangeContinuous(40);
  else Serial.println("VL53L0X no detectado: el lector funciona igual, pero no se despierta solo");
#endif
  camaraIniciar();
  Serial.println("Disparo de la ESP32-CAM en GPIO 13");
  configTime(ZONA_HORARIA_S, 0, "pool.ntp.org", "time.google.com");
  loadServer();
  lastActivity = millis();
  caraBase(M_CONECTANDO);
  WiFi.mode(WIFI_STA);
  WiFi.setSleep(false);
  WiFi.setAutoReconnect(true);
  addNetworks();
  Serial.printf("Conectando al WiFi \"%s\"%s...\n", WIFI_SSID, strlen(WIFI_SSID_2) ? " (o a las otras redes guardadas)" : "");
  wifiMulti.run(12000);
  lastWifiTry = millis();
  if (WiFi.status() == WL_CONNECTED) {
    netWifiUp = true;
    wifiAlgunaVez = true;
    Serial.printf("WiFi OK (%s), IP del lector: %s\n", WiFi.SSID().c_str(), WiFi.localIP().toString().c_str());
    Serial.println("Servidor: " + baseUrl());
    WiFi.setSleep(false);
  } else {
    Serial.println("WiFi no conectado: revisa WIFI_SSID y WIFI_PASS en mis_datos.h. El ESP32 solo usa redes de 2.4 GHz.");
  }
  jobQ = xQueueCreate(8, sizeof(NetJob));
  resQ = xQueueCreate(3, sizeof(NetResult));
  xTaskCreatePinnedToCore(netTask, "navi-red", 10240, nullptr, 1, nullptr, 0);
  actualizarBase();
}

void loop() {
  camaraTick();
  updatePresence();
  actualizarBase();
  if (resQ) {
    static NetResult res;
    if (xQueueReceive(resQ, &res, 0) == pdTRUE) handleResult(res);
  }
  if (waitingSince && millis() - waitingSince > 9000) {
    waitingSince = 0;
    mostrar(escenaNueva(M_SIN_RED, "Guardado", "El servidor no respondió", "En la cola", 2600), S_SIN_RED);
  }
  if (keyBad != keyBadShown) {
    keyBadShown = keyBad;
    if (keyBadShown) mostrar(escenaNueva(M_ERROR, "Clave incorrecta", "", "Abre INICIAR_NAVI", 4000), S_ERROR);
  }
  if (!nfcOk) {
    if (millis() - lastNfcTry > 5000) {
      lastNfcTry = millis();
      if (startNfc()) {
        lastNfcCheck = millis();
        sonar(S_HOLA);
      }
    }
    delay(20);
    return;
  }
  if (!waitingSince && millis() - lastNfcCheck > 30000) {
    lastNfcCheck = millis();
    if (!nfcAlive()) {
      nfcOk = false;
      lastNfcTry = millis();
      Serial.println("El PN532 dejo de responder (cable flojo o le falta corriente). Lo sigo buscando cada 5 s.");
      sonar(S_ERROR);
      return;
    }
  }
  if (millis() < busyUntil) {
    delay(10);
    return;
  }
  uint8_t uid[7];
  uint8_t len = 0;
  if (nfc->readPassiveTargetID(PN532_MIFARE_ISO14443A, uid, &len, nfcUart ? 150 : 60)) {
    String hex = "";
    for (uint8_t i = 0; i < len; i++) {
      if (uid[i] < 0x10) hex += "0";
      hex += String(uid[i], HEX);
    }
    hex.toUpperCase();
    if (hex == lastUid && millis() - lastUidAt < 3000) {
      lastUidAt = millis();
      return;
    }
    lastUid = hex;
    lastUidAt = millis();
    lastNfcCheck = millis();
    Serial.println("Llavero: " + hex);
    mostrar(escenaNueva(M_LEYENDO, "", "", "", 9500), S_LEYENDO);
    String cred = readCredential(len);
    if (cred.length()) Serial.println("Credencial firmada encontrada");
    sendScan(hex, cred, len == 7);
    tomarFoto();
  }
}
