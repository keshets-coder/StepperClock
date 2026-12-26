// StepperClock v2: everything you may want to change, in one place.
#pragma once
#include <stdint.h>

// ---------------------------------------------------------------- pin map
// LOLIN S2 Mini. Avoid GPIO0 (boot), 19/20 (USB), 45/46 (strapping).
static const uint8_t PIN_SER    = 7;    // 74HC595 pin 14, first chip only
static const uint8_t PIN_SRCLK  = 9;    // 74HC595 pin 11, all chips
static const uint8_t PIN_RCLK   = 11;   // 74HC595 pin 12, all chips
static const uint8_t PIN_OE     = 14;   // 74HC595 pin 13, all chips, 10k to 3.3 V
static const uint8_t PIN_PIXEL  = 3;    // WS2812B data, through a 74AHCT125
static const uint8_t PIN_SDA    = 33;   // DS3231 SDA
static const uint8_t PIN_SCL    = 35;   // DS3231 SCL
static const uint8_t PIN_MODE   = 16;   // button: time / temperature, to GND
static const uint8_t PIN_SETUP  = 18;   // button: hold for Wi-Fi setup, to GND

static const uint8_t NUM_DIGITS = 4;
static const uint8_t PIN_HOME[NUM_DIGITS] = { 5, 6, 12, 13 };   // each to GND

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
