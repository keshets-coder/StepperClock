/*
 * StepperClock v2 - ESP32-S3-Zero + DS3231
 * ----------------------------------------------------------------------------
 * A port of Luuk Esselbrugge's StepperClock (v1: Arduino Nano + NEO-6M GPS)
 * to an ESP32-S3 board with a DS3231 real time clock and the v2 mechanics.
 *
 *   config.h      pins, number of LEDs, names: change things there
 *   motion.h      step maths, movement and homing, tested by test/motion_test.cpp
 *   web_page.h    the page for setting the time
 *
 * How it works:
 *   - The motors are stepped by a timer interrupt, so Wi-Fi and the web page do
 *     not disturb them. Every strip's position stays known, also in mid-move.
 *   - The motor chips' outputs stay off (PIN_OE) until the sketch is ready.
 *   - The DS3231 holds UTC. The time zone rule adds summer time by itself.
 *   - With Wi-Fi the time comes from the internet and corrects the DS3231.
 *     Without it, the DS3231 runs the clock alone.
 *
 * Lights:  orange = time    blue, green or red in the middle = temperature
 *          purple = setup, the four digits are the code for the setup network
 *          blue on all four = the time is not set
 *          red on one digit = that digit could not find home
 *
 * Buttons: MODE   short press: time / temperature
 *          SETUP  hold 3 s: Wi-Fi setup. Press again to leave it.
 *
 * Libraries: RTClib (Adafruit) + Adafruit BusIO, Adafruit NeoPixel.
 * Board:     Waveshare ESP32-S3-Zero, esp32 core 3.x.
 */

#include <Wire.h>
#include <WiFi.h>
#include <WebServer.h>
#include <DNSServer.h>
#include <ESPmDNS.h>
#include <Preferences.h>
#include <RTClib.h>
#include <Adafruit_NeoPixel.h>
#include <esp_rom_sys.h>
#include <esp_sntp.h>
#include <sys/time.h>
#include <time.h>
#include "soc/gpio_reg.h"

#include "config.h"
#include "motion.h"
#include "web_page.h"

static_assert(PIN_SER < 32 && PIN_SRCLK < 32 && PIN_RCLK < 32, "writeRegisters() needs GPIO 0 to 31");
static_assert(PIXELS_PER_DIGIT == 1 || PIXELS_PER_DIGIT == 2, "one or two pixels per digit");

// --------------------------------------------------------------- globals
RTC_DS3231 rtc;
Adafruit_NeoPixel pixels(NUM_DIGITS * PIXELS_PER_DIGIT, PIN_PIXEL, NEO_GRB + NEO_KHZ800);
Preferences prefs;
WebServer server(80);
DNSServer dns;

motion::Axis  axis[NUM_DIGITS];
motion::Fault fault[NUM_DIGITS] = {};
int16_t       trim[NUM_DIGITS] = {};
uint8_t       homeRetries[NUM_DIGITS] = {};
uint32_t      switchWrongSince[NUM_DIGITS] = {};
uint32_t      lastRetry = 0;
volatile bool timerPaused = true;
hw_timer_t*   stepTimer = nullptr;
portMUX_TYPE  motorLock = portMUX_INITIALIZER_UNLOCKED;

bool rtcPresent = false, timeValid = false, tempMode = false;
volatile bool ntpArrived = false;
float temperature = 0;

String zone;                         // POSIX time zone rule
bool   zoneSet = false;
String wifiSsid, wifiPass;           // saved network
bool   networkUp = false;

bool     setupMode = false;
uint32_t setupStarted = 0;
uint16_t setupPin = 0;
String   trySsid, tryPass;           // network being tried in setup
uint32_t tryStarted = 0;
enum { TRY_NONE, TRY_RUNNING, TRY_OK, TRY_FAILED } tryState = TRY_NONE;
bool     scanStarted = false;
bool     homeRequested = false;

// ================================================================= motors
// Motor m hangs on QB..QE of chip m+1, so on bits (m*8 + 1) .. (m*8 + 4).
static void IRAM_ATTR writeRegisters() {
  uint32_t bits = 0;
  for (uint8_t m = 0; m < NUM_DIGITS; m++) bits |= (uint32_t)axis[m].coils() << (m * 8 + 1);
  REG_WRITE(GPIO_OUT_W1TC_REG, 1UL << PIN_RCLK);
  for (int8_t i = 31; i >= 0; i--) {            // bit 31 first, as in v1
    REG_WRITE(GPIO_OUT_W1TC_REG, 1UL << PIN_SRCLK);
    REG_WRITE((bits >> i) & 1 ? GPIO_OUT_W1TS_REG : GPIO_OUT_W1TC_REG, 1UL << PIN_SER);
    esp_rom_delay_us(1);                        // slow enough for the cables
    REG_WRITE(GPIO_OUT_W1TS_REG, 1UL << PIN_SRCLK);
    esp_rom_delay_us(1);
  }
  REG_WRITE(GPIO_OUT_W1TS_REG, 1UL << PIN_RCLK);
}

static void IRAM_ATTR onStepTimer() {
  portENTER_CRITICAL_ISR(&motorLock);
  if (!timerPaused) {
    bool changed = false;
    for (uint8_t m = 0; m < NUM_DIGITS; m++) changed |= axis[m].tick();
    if (changed) writeRegisters();
  }
  portEXIT_CRITICAL_ISR(&motorLock);
}

static bool switchClosed(uint8_t m) { return digitalRead(PIN_HOME[m]) == LOW; }   // to GND

static bool moving(uint8_t m) { return axis[m].energised || axis[m].pos != axis[m].target; }

static const char* faultText(motion::Fault f) {
  switch (f) {
    case motion::SWITCH_NEVER_CLOSED: return "home switch never closed.";
    case motion::SWITCH_NEVER_OPENED: return "home switch never opened.";
    case motion::SWITCH_UNRELIABLE:   return "loses its place, check the strip and switch.";
    default: return "";
  }
}

// Finds digit 0 for the given motors, all at once. The other motors stand still
// meanwhile and go on afterwards. Takes up to 31 s.
static void findHome(uint8_t mask) {
  motion::Homer homer[NUM_DIGITS];
  timerPaused = true;
  for (uint8_t m = 0; m < NUM_DIGITS; m++) {
    if (mask & (1 << m)) homer[m].begin(&axis[m], switchClosed(m), trim[m]);
  }
  for (bool busy = true; busy;) {
    const uint32_t started = micros();
    busy = false;
    for (uint8_t m = 0; m < NUM_DIGITS; m++) {
      if (!homer[m].busy()) continue;
      homer[m].tick(switchClosed(m));
      busy = true;
    }
    writeRegisters();
    delay(1);                                   // lets Wi-Fi breathe
    while (micros() - started < motion::HOME_PERIOD_US) {}
  }
  for (uint8_t m = 0; m < NUM_DIGITS; m++) {
    if (!(mask & (1 << m))) continue;
    fault[m] = homer[m].result();
    switchWrongSince[m] = 0;
    if (fault[m] != motion::OK)
      Serial.printf("Digit %u: %s GPIO %u\n", m + 1, faultText(fault[m]), PIN_HOME[m]);
  }
  timerPaused = false;
}

static void showDigit(uint8_t m, uint8_t digit) {
  if (digit <= 9 && fault[m] == motion::OK) axis[m].target = motion::digitPosition(digit);
}

// At rest, the switch must be closed at digit 0 and open at all others. If it
// is not, steps were lost, and that strip looks for home again.
static void checkPositions() {
  const uint32_t now = millis();
  if (now - lastRetry > 3600000UL) memset(homeRetries, 0, sizeof homeRetries);
  for (uint8_t m = 0; m < NUM_DIGITS; m++) {
    if (fault[m] != motion::OK || moving(m) ||
        switchClosed(m) == motion::switchShouldBeClosed(axis[m].pos)) {
      switchWrongSince[m] = 0;
      continue;
    }
    if (switchWrongSince[m] == 0) { switchWrongSince[m] = now | 1; continue; }
    if (now - switchWrongSince[m] < 500) continue;
    lastRetry = now;
    if (++homeRetries[m] > 3) {
      fault[m] = motion::SWITCH_UNRELIABLE;
      axis[m].enabled = false;
      Serial.printf("Digit %u: %s\n", m + 1, faultText(fault[m]));
    } else {
      Serial.printf("Digit %u is out of place, finding home again.\n", m + 1);
      findHome(1 << m);
    }
  }
}

// =================================================================== time
static void applyZone() {
  setenv("TZ", zone.c_str(), 1);
  tzset();
}

static bool plausible(uint32_t utc) { return utc > 1767225600UL && utc < 4102444800UL; }  // 2026 to 2099

static void setClock(uint32_t utc, bool alsoRtc) {
  struct timeval tv = { (time_t)utc, 0 };
  settimeofday(&tv, nullptr);
  timeValid = true;
  if (alsoRtc && rtcPresent) rtc.adjust(DateTime(utc));
}

static void readRtc() {
  if (!rtcPresent || rtc.lostPower()) return;
  const DateTime t = rtc.now();
  if (!t.isValid() || !plausible(t.unixtime())) return;
  if (timeValid) {
    // Never jump across a change of minute: the strips would move back and forth.
    const int32_t off = (int32_t)(t.unixtime() - (uint32_t)time(nullptr));
    if (abs(off) < 2 || t.second() < 10 || t.second() > 50) return;
  }
  setClock(t.unixtime(), false);
}

static void onNtp(struct timeval*) { ntpArrived = true; }

static void serviceTime() {
  static uint32_t lastRtc = 0, lastNtp = 0, lastTemp = 0;
  if (ntpArrived) {
    ntpArrived = false;
    lastNtp = millis() | 1;
    const uint32_t utc = time(nullptr);
    if (plausible(utc)) {
      timeValid = true;
      if (rtcPresent) rtc.adjust(DateTime(utc));
      Serial.println(F("Time set from the internet."));
    }
  }
  // The DS3231 is steadier than the ESP32, so follow it while there is no internet.
  if (millis() - lastRtc > 600000UL) {
    lastRtc = millis();
    if (lastNtp == 0 || millis() - lastNtp > 3 * 3600000UL) readRtc();
  }
  if (rtcPresent && (lastTemp == 0 || millis() - lastTemp > 5000)) {
    lastTemp = millis() | 1;
    temperature = rtc.getTemperature();
  }
}

// ================================================================= display
static void showLights(const uint32_t colour[NUM_DIGITS]) {
  static uint32_t shown[NUM_DIGITS];
  static bool any = false;
  if (any && memcmp(shown, colour, sizeof shown) == 0) return;
  memcpy(shown, colour, sizeof shown);
  any = true;
  for (uint8_t m = 0; m < NUM_DIGITS; m++)
    for (uint8_t p = 0; p < PIXELS_PER_DIGIT; p++) pixels.setPixelColor(m * PIXELS_PER_DIGIT + p, colour[m]);
  timerPaused = true;                           // a step now would upset the light signal
  pixels.show();
  timerPaused = false;
}

static void updateDisplay() {
  uint8_t  digit[NUM_DIGITS];
  uint32_t colour[NUM_DIGITS];
  for (uint8_t m = 0; m < NUM_DIGITS; m++) { digit[m] = 255; colour[m] = 0; }   // 255 = leave it

  if (setupMode) {
    digit[0] = setupPin / 1000; digit[1] = setupPin / 100 % 10;
    digit[2] = setupPin / 10 % 10; digit[3] = setupPin % 10;
    for (auto& c : colour) c = pixels.Color(120, 0, 200);
  } else if (tempMode && rtcPresent) {
    const int t = constrain((int)lroundf(temperature), 0, 99);
    digit[1] = t / 10; digit[2] = t % 10;
    colour[1] = colour[2] = temperature < 15 ? pixels.Color(0, 0, 255)
                          : temperature < 20 ? pixels.Color(0, 160, 200)
                          : temperature < 25 ? pixels.Color(0, 255, 0) : pixels.Color(255, 0, 0);
  } else if (timeValid) {
    const time_t now = time(nullptr);
    struct tm t;
    localtime_r(&now, &t);
    digit[0] = t.tm_hour / 10; digit[1] = t.tm_hour % 10;
    digit[2] = t.tm_min / 10;  digit[3] = t.tm_min % 10;
    for (auto& c : colour) c = pixels.Color(255, 60, 10);
  } else {
    for (auto& c : colour) c = pixels.Color(0, 0, 255);
  }
  for (uint8_t m = 0; m < NUM_DIGITS; m++) {
    showDigit(m, digit[m]);
    if (fault[m] != motion::OK) colour[m] = pixels.Color(255, 0, 0);    // only this one
  }
  showLights(colour);
}

// ================================================================= network
static void startServer();

static void startSetup() {
  if (setupMode) return;
  setupMode = true;
  setupStarted = millis();
  tryState = TRY_NONE;
  scanStarted = false;
  // The code is on the display. A digit that found no home counts as 0.
  setupPin = 0;
  for (uint8_t m = 0; m < NUM_DIGITS; m++) setupPin = setupPin * 10 + (fault[m] == motion::OK ? esp_random() % 10 : 0);
  char pass[16];
  snprintf(pass, sizeof pass, "clock-%04u", setupPin);
  WiFi.mode(WIFI_AP_STA);
  WiFi.softAP(SETUP_SSID, pass);
  dns.start(53, "*", WiFi.softAPIP());
  startServer();
  Serial.printf("Setup: join \"%s\", password %s, then open http://%s\n", SETUP_SSID, pass,
                WiFi.softAPIP().toString().c_str());
}

static void stopSetup() {
  if (!setupMode) return;
  setupMode = false;
  tryState = TRY_NONE;
  tryPass = "";
  dns.stop();
  WiFi.softAPdisconnect(true);
  if (wifiSsid.length()) {
    WiFi.mode(WIFI_STA);
    if (WiFi.status() != WL_CONNECTED) WiFi.begin(wifiSsid.c_str(), wifiPass.c_str());
  } else {
    WiFi.disconnect(true);
    WiFi.mode(WIFI_OFF);
  }
  Serial.println(F("Setup finished."));
}

static void serviceNetwork() {
  if (setupMode) {
    dns.processNextRequest();
    if (tryState == TRY_RUNNING) {
      if (millis() - tryStarted > 2000 && WiFi.status() == WL_CONNECTED && WiFi.SSID() == trySsid) {
        tryState = TRY_OK;                      // only a network that works is saved
        wifiSsid = trySsid; wifiPass = tryPass; tryPass = "";
        prefs.putString("ssid", wifiSsid);
        prefs.putString("pass", wifiPass);
      } else if (millis() - tryStarted > 20000) {
        tryState = TRY_FAILED;
        tryPass = "";
        WiFi.disconnect();
      }
    }
    if (millis() - setupStarted > SETUP_TIMEOUT_MS) stopSetup();
  }
  const bool up = WiFi.status() == WL_CONNECTED;
  if (up && !networkUp) {
    Serial.printf("Wi-Fi connected: http://%s.local or http://%s\n", HOST_NAME, WiFi.localIP().toString().c_str());
    MDNS.end();
    if (MDNS.begin(HOST_NAME)) MDNS.addService("http", "tcp", 80);
    configTzTime(zone.c_str(), NTP_1, NTP_2);
  }
  networkUp = up;
}

// ================================================================ web page
static String jsonText(const String& s) {
  String r = "\"";
  for (size_t i = 0; i < s.length(); i++) {
    const char c = s[i];
    if (c == '"' || c == '\\') { r += '\\'; r += c; }
    else if ((uint8_t)c < 0x20) { char b[8]; snprintf(b, sizeof b, "\\u%04x", c); r += b; }
    else r += c;
  }
  return r + "\"";
}

static void answer(int code, const char* text) { server.send(code, "text/plain; charset=utf-8", text); }

// Other web sites cannot send this header, so they cannot change the clock.
static bool allowed(bool setupOnly = false) {
  if (server.header("X-Clock") != "1") { answer(403, "Not allowed."); return false; }
  if (setupOnly && !setupMode) { answer(403, "Hold the setup button for 3 seconds first."); return false; }
  return true;
}

static String wifiText() {
  if (setupMode && tryState == TRY_RUNNING) return "connecting...";
  if (setupMode && tryState == TRY_FAILED) return "could not connect, check the password";
  if (WiFi.status() == WL_CONNECTED) return "Wi-Fi: " + WiFi.SSID() + " (" + WiFi.localIP().toString() + ")";
  return wifiSsid.length() ? "Wi-Fi: looking for " + wifiSsid : String("no Wi-Fi");
}

static void sendStatus() {
  const time_t now = time(nullptr);
  struct tm t;
  localtime_r(&now, &t);
  char clock[12], date[16];
  strftime(clock, sizeof clock, "%H:%M:%S", &t);
  strftime(date, sizeof date, "%Y-%m-%d", &t);
  String j = "{\"valid\":";
  j += timeValid ? "true" : "false";
  j += ",\"time\":" + jsonText(clock) + ",\"date\":" + jsonText(date);
  j += ",\"rtc\":"; j += rtcPresent ? "true" : "false";
  j += ",\"temp\":" + String(temperature, 1);
  j += ",\"wifi\":" + jsonText(wifiText());
  j += ",\"setup\":"; j += setupMode ? "true" : "false";
  j += ",\"zoneSet\":"; j += zoneSet ? "true" : "false";
  j += ",\"tz\":" + jsonText(zone) + ",\"faults\":[";
  for (uint8_t m = 0; m < NUM_DIGITS; m++) { if (m) j += ','; j += jsonText(faultText(fault[m])); }
  j += "]}";
  server.sendHeader("Cache-Control", "no-store");
  server.send(200, "application/json", j);
}

static void sendScan() {
  if (!setupMode) { server.send(200, "application/json", "[]"); return; }
  if (!scanStarted) { scanStarted = true; WiFi.scanNetworks(true); }
  const int n = WiFi.scanComplete();
  if (n == WIFI_SCAN_RUNNING) { server.send(200, "application/json", "null"); return; }
  String j = "[";
  for (int i = 0; i < n; i++) { if (i) j += ','; j += jsonText(WiFi.SSID(i)); }
  server.send(200, "application/json", j + "]");
}

// Only once, and only after WiFi.mode() has started the network.
static void startServer() {
  static bool started = false;
  if (started) return;
  started = true;
  static const char* wanted[] = { "X-Clock" };
  server.collectHeaders(wanted, 1);
  server.on("/", HTTP_GET, [] { server.send_P(200, "text/html; charset=utf-8", WEB_PAGE); });
  server.on("/status", HTTP_GET, sendStatus);
  server.on("/scan", HTTP_GET, sendScan);
  server.on("/time", HTTP_POST, [] {
    if (!allowed()) return;
    const uint32_t utc = strtoul(server.arg("epoch").c_str(), nullptr, 10);
    if (!plausible(utc)) return answer(400, "That time makes no sense.");
    setClock(utc, true);
    answer(200, rtcPresent ? "Time set." : "Time set, but there is no clock module to keep it.");
  });
  server.on("/zone", HTTP_POST, [] {
    if (!allowed()) return;
    const String z = server.arg("tz");
    bool good = z.length() >= 4 && z.length() < 48 && (isAlpha(z[0]) || z[0] == '<');
    for (char c : z) good = good && c > ' ' && c < 127;
    if (!good) return answer(400, "That is not a time zone.");
    zone = z; zoneSet = true;
    prefs.putString("tz", zone);
    applyZone();
    answer(200, "Time zone saved.");
  });
  server.on("/wifi", HTTP_POST, [] {
    if (!allowed(true)) return;
    const String s = server.arg("ssid"), p = server.arg("pass");
    if (s.length() < 1 || s.length() > 32 || p.length() > 63) return answer(400, "Check the name and password.");
    trySsid = s; tryPass = p;
    tryState = TRY_RUNNING; tryStarted = millis(); setupStarted = millis();
    answer(200, "Connecting. This can take 20 seconds.");
    WiFi.disconnect();
    WiFi.begin(trySsid.c_str(), tryPass.c_str());
  });
  server.on("/trim", HTTP_POST, [] {
    if (!allowed()) return;
    const int m = server.arg("digit").toInt(), change = server.arg("change").toInt();
    if (m < 0 || m >= NUM_DIGITS || abs(change) > 40) return answer(400, "No such digit.");
    if (fault[m] != motion::OK) return answer(409, "That digit has not found home.");
    const int wanted = trim[m] + change;
    if (wanted < motion::TRIM_MIN || wanted > motion::TRIM_MAX) return answer(409, "That is as far as it goes.");
    trim[m] = wanted;
    portENTER_CRITICAL(&motorLock);             // the zero moves, so the strip follows
    axis[m].pos = axis[m].pos + change;
    portEXIT_CRITICAL(&motorLock);
    char key[] = "trim0"; key[4] += m;
    prefs.putShort(key, trim[m]);
    answer(200, "Moved and saved.");
  });
  server.on("/home", HTTP_POST, [] {
    if (!allowed()) return;
    homeRequested = true;                       // after the answer has gone out
    answer(200, "Finding home. The page answers again in about half a minute.");
  });
  server.on("/finish", HTTP_POST, [] {
    if (!allowed(true)) return;
    answer(200, "Setup finished. You can close this page.");
    setupStarted = millis() - SETUP_TIMEOUT_MS + 1000;    // ends in a second
  });
  // Phones ask for all kinds of pages to see if there is internet: show ours.
  server.onNotFound([] {
    if (!setupMode) return answer(404, "Not found.");
    server.sendHeader("Location", "http://" + WiFi.softAPIP().toString() + "/");
    server.send(302, "text/plain", "");
  });
  server.begin();
}

// ================================================================= buttons
struct Button {
  uint8_t pin;
  bool down = false, held = false;
  uint32_t changed = 0;
  enum Event { NONE, SHORT_PRESS, HELD };
  Event poll() {
    const bool now = digitalRead(pin) == LOW;
    if (now != down) {
      if (millis() - changed < 30) return NONE;          // bounce
      down = now; changed = millis();
      if (down) { held = false; return NONE; }
      return held ? NONE : SHORT_PRESS;
    }
    if (down && !held && millis() - changed > SETUP_HOLD_MS) { held = true; return HELD; }
    return NONE;
  }
};
Button modeButton{ PIN_MODE }, setupButton{ PIN_SETUP };

// ============================================================ serial line
// "T 2026-12-22 21:40:00" sets the clock, in local time.
static void serviceSerial() {
  static char line[40];
  static uint8_t n = 0;
  while (Serial.available()) {
    const char c = Serial.read();
    if (c != '\n' && c != '\r') { if (n < sizeof line - 1) line[n++] = c; continue; }
    line[n] = 0;
    if (n) {
      struct tm t = {};
      if (sscanf(line, "T %d-%d-%d %d:%d:%d", &t.tm_year, &t.tm_mon, &t.tm_mday, &t.tm_hour, &t.tm_min, &t.tm_sec) == 6) {
        t.tm_year -= 1900; t.tm_mon -= 1; t.tm_isdst = -1;
        const time_t utc = mktime(&t);
        if (utc > 0 && plausible(utc)) { setClock(utc, true); Serial.println(F("Time set.")); }
        else Serial.println(F("That time makes no sense."));
      } else Serial.println(F("Use: T YYYY-MM-DD HH:MM:SS"));
    }
    n = 0;
  }
}

// =================================================================== setup
void setup() {
  // A resistor holds OE high, so the motors stay off until the registers are clear.
  pinMode(PIN_SER, OUTPUT);
  pinMode(PIN_SRCLK, OUTPUT);
  pinMode(PIN_RCLK, OUTPUT);
  writeRegisters();                             // all zeros
  pinMode(PIN_OE, OUTPUT);
  digitalWrite(PIN_OE, LOW);

  Serial.begin(115200);
  for (uint8_t pin : PIN_HOME) pinMode(pin, INPUT_PULLUP);
  pinMode(PIN_MODE, INPUT_PULLUP);
  pinMode(PIN_SETUP, INPUT_PULLUP);

  pixels.begin();
  pixels.setBrightness(BRIGHTNESS);
  pixels.clear();
  pixels.show();
  delay(300);

  prefs.begin("clock2", false);
  zoneSet = prefs.isKey("tz");
  zone = zoneSet ? prefs.getString("tz") : String("UTC0");
  if (prefs.isKey("ssid")) { wifiSsid = prefs.getString("ssid"); wifiPass = prefs.getString("pass"); }
  for (uint8_t m = 0; m < NUM_DIGITS; m++) {
    char key[] = "trim0"; key[4] += m;
    trim[m] = constrain(prefs.getShort(key, 0), motion::TRIM_MIN, motion::TRIM_MAX);
  }
  applyZone();

  Wire.begin(PIN_SDA, PIN_SCL);
  rtcPresent = rtc.begin();
  if (!rtcPresent) Serial.println(F("DS3231 not found - check SDA, SCL and 3.3 V."));
  readRtc();
  if (!timeValid) Serial.println(F("The time is not set."));

  Serial.println(F("Finding home..."));
  findHome((1 << NUM_DIGITS) - 1);
  stepTimer = timerBegin(1000000);
  timerAttachInterrupt(stepTimer, &onStepTimer);
  timerAlarm(stepTimer, motion::STEP_PERIOD_US, true, 0);

  WiFi.persistent(false);
  WiFi.setHostname(HOST_NAME);
  sntp_set_time_sync_notification_cb(onNtp);
  if (wifiSsid.length()) {
    WiFi.mode(WIFI_STA);
    startServer();
    WiFi.begin(wifiSsid.c_str(), wifiPass.c_str());
  } else if (!timeValid) {
    startSetup();                               // first start: nothing is known yet
  }
}

// ==================================================================== loop
void loop() {
  serviceSerial();
  serviceNetwork();
  serviceTime();
  server.handleClient();

  if (modeButton.poll() == Button::SHORT_PRESS) tempMode = !tempMode;
  switch (setupButton.poll()) {
    case Button::HELD:        startSetup(); break;
    case Button::SHORT_PRESS: stopSetup();  break;
    default: break;
  }
  if (homeRequested) {
    homeRequested = false;
    delay(200);
    memset(homeRetries, 0, sizeof homeRetries);
    findHome((1 << NUM_DIGITS) - 1);
  }
  static uint32_t lastTick = 0;
  if (millis() - lastTick >= 200) {
    lastTick = millis();
    updateDisplay();
    checkPositions();
  }
  delay(1);
}
