// StepperClock v2: everything you may want to change, in one place.
#pragma once
#include <stdint.h>

// ---------------------------------------------------------------- pin map
// Waveshare ESP32-S3-Zero: only the holes 1 to 13 on its two edges are used.
// On another board, avoid GPIO0 (boot), 19/20 (USB) and 45/46 (start-up settings).
static const uint8_t PIN_SDA    = 1;    // DS3231 SDA
static const uint8_t PIN_SCL    = 2;    // DS3231 SCL
static const uint8_t PIN_PIXEL  = 3;    // WS2812B data, through the level shifter

static const uint8_t NUM_DIGITS = 4;
static const uint8_t PIN_HOME[NUM_DIGITS] = { 4, 5, 6, 7 };     // switches, each to GND

static const uint8_t PIN_SER    = 8;    // 74HC595 boards: SER_IN, first board only
static const uint8_t PIN_SRCLK  = 9;    // 74HC595 boards: Clock, all boards
static const uint8_t PIN_RCLK   = 10;   // 74HC595 boards: L_Clock, all boards
static const uint8_t PIN_OE     = 11;   // 74HC595 boards: /OE, all boards, 10k to 3.3 V
static const uint8_t PIN_MODE   = 12;   // button: time / temperature, to GND
static const uint8_t PIN_SETUP  = 13;   // button: hold for Wi-Fi setup, to GND

// ------------------------------------------------------------------ light
// 1 or 2 pixels behind each digit, the same number in all four.
static const uint8_t PIXELS_PER_DIGIT = 1;
static const uint8_t BRIGHTNESS       = 180;     // 0 to 255

// ------------------------------------------------------------------ setup
static const char     SETUP_SSID[]     = "StepperClock-Setup";
static const uint32_t SETUP_TIMEOUT_MS = 10UL * 60UL * 1000UL;
static const uint32_t SETUP_HOLD_MS    = 3000;
static const char     HOST_NAME[]      = "stepperclock";       // .local
static const char     NTP_1[]          = "pool.ntp.org";
static const char     NTP_2[]          = "time.google.com";
