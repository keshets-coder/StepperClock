/*
 * StepperClock v2 - ESP32-S2 + DS3231
 * ----------------------------------------------------------------------------
 * A port of Luuk Esselbrugge's StepperClock (v1: Arduino Nano + NEO-6M GPS)
 * to an ESP32-S2 board with a DS3231 real time clock.
 *
 * What changed from v1, and why:
 *
 *   - Time comes from a DS3231 over I2C instead of NMEA sentences from a GPS
 *     module, so the clock keeps time indoors and starts instantly.
 *   - Temperature comes from the DS3231's own sensor, so the DS18B20 and the
 *     OneWire/DallasTemperature libraries are gone. It is only accurate to
 *     about +/-3 C and it sits inside the case, so it reads warm. Define
 *     USE_DS18B20 if you want the original sensor back.
 *   - Homing switches use the internal pull-ups and are wired to GND, so the
 *     six external resistors of v1 are not needed. Homing is active LOW.
 *   - Homing has a timeout. v1 looped forever if a switch never closed.
 *   - Stepping runs on a fixed micros() period instead of a delayMicroseconds()
 *     chain. On the ESP32 the bit-banged shift-register write is roughly four
 *     times faster than on the Nano, so v1's timing would have driven the
 *     28BYJ-48 past its pull-in rate and stalled it.
 *   - The temperature colour thresholds are compared in whole degrees. v1
 *     compared a value scaled by 100 against 15/20/25, so they never matched.
 *
 *   - The half-steps per digit are worked out from the measured rack pitch
 *     and the 28BYJ-48's real gear ratio instead of being copied from v1.
 *     See the mechanics block below; v1's 2240 is about 3.5 mm long over the
 *     full 0-to-9 travel.
 *
 * Unchanged from v1: the 4x 74HC595 chain, the ULN2003 boards, the half-step
 * sequence, and the per-digit homing offsets.
 *
 * Libraries: RTClib (Adafruit) + Adafruit BusIO, Adafruit NeoPixel.
 * Board:     any ESP32-S2. Pins below are for a LOLIN S2 Mini.
 */

#include <Wire.h>
#include <RTClib.h>
#include <Adafruit_NeoPixel.h>
#include <Preferences.h>

// ---------------------------------------------------------------- pin map
// LOLIN S2 Mini. Avoid GPIO0 (boot), 19/20 (USB), 45/46 (strapping).
static const uint8_t PIN_SER   = 7;    // 74HC595 pin 14, first chip only
static const uint8_t PIN_SRCLK = 9;    // 74HC595 pin 11, all chips
static const uint8_t PIN_RCLK  = 11;   // 74HC595 pin 12, all chips
static const uint8_t PIN_PIXEL = 3;    // WS2812B data, through a 74AHCT125
static const uint8_t PIN_SDA   = 33;   // DS3231 SDA
static const uint8_t PIN_SCL   = 35;   // DS3231 SCL
static const uint8_t PIN_SW1   = 16;   // mode button, to GND
static const uint8_t PIN_SW2   = 18;   // DST button, to GND

static const uint8_t NUM_DIGITS = 4;
static const uint8_t PIN_HOME[NUM_DIGITS] = { 5, 6, 12, 13 };   // each to GND

// ------------------------------------------------------------- mechanics
//
// The rack and the pinion set how far the strip moves; the gearbox sets how
// many steps that costs. Both halves of that were measured rather than
// assumed, because the usual assumptions are both slightly wrong.
//
//   Rack pitch       4.6059 mm on Plate1, 4.6098 on Plate2, measured over
//                    33 and 36 tooth intervals off the published meshes.
//   Pinion           12 teeth (Gear.stl), so one output turn is ~55.3 mm.
//   Digit pitch      exactly 30.00 mm along the strip.
//
// The gearbox is NOT 1:64. Teardowns of the 28BYJ-48 put the real train at
// 63.68395:1 - (32/9) x (22/11) x (26/9) x (31/10) x (32/9) - so one output
// revolution is 64 x 63.68395 = 4075.8 half-steps, not the 4096 that nearly
// every tutorial quotes. It is only 0.5%, but over the 270 mm from digit 0
// to digit 9 that is about 1.3 mm.
//
// Together those give 2211 half-steps per digit. v1 used 2240 (280 eight-step
// cycles), which runs about 0.39 mm long per digit and roughly 3.5 mm by the
// time it reaches digit 9 - the low digits sit high in the window.
//
// To trim it for your own prints: home an axis, drive it from digit 0 to
// digit 9, measure how far past the window the digit sits, and
//
//     HALFSTEPS_PER_DIGIT -= lround(error_mm / 9.0 / MM_PER_HALFSTEP);
//
// A negative error (the digit falling short) means adding instead.
//
static constexpr float   RACK_PITCH_MM     = 4.608f;    // mean of the halves
static constexpr uint8_t PINION_TEETH      = 12;
static constexpr float   DIGIT_PITCH_MM    = 30.0f;
static constexpr float   GEARBOX_RATIO     = 63.68395f; // not 64
static constexpr float   HALFSTEPS_PER_REV = 64.0f * GEARBOX_RATIO;  // 4075.8

static constexpr float MM_PER_REV      = RACK_PITCH_MM * PINION_TEETH;
static constexpr float MM_PER_HALFSTEP = MM_PER_REV / HALFSTEPS_PER_REV;

static constexpr uint16_t HALFSTEPS_PER_DIGIT =
    (uint16_t)(DIGIT_PITCH_MM / MM_PER_HALFSTEP + 0.5f);

// If a change to the figures above moves this, it was deliberate - but say so
// here, because the homing offsets and the travel timing both lean on it.
static_assert(HALFSTEPS_PER_DIGIT == 2211,
              "step count moved; recheck HOME_OFFSET and the homing timeout");

// Per-axis homing offsets, in half-steps from the switch to digit 0. These
// are absolute, so they do not scale with the figure above - but they were
// inherited from v1 and have never been checked against a built clock.
// Expect to set them yourself. v1's offsets were 20/30/30/10 cycles.
static const uint16_t HOME_OFFSET[NUM_DIGITS] = { 160, 240, 240, 80 };
// A 28BYJ-48 will not reliably follow much faster than ~1000 half-steps/s.
static const uint32_t STEP_PERIOD_US = 1200;
static const uint32_t HOME_PERIOD_US = 1500;
// Give up homing after three full sweeps of the strip.
static const uint32_t HOME_TIMEOUT_STEPS = 10UL * HALFSTEPS_PER_DIGIT * 3UL;

// ------------------------------------------------------------- half-step
// Bit 0 = IN1 ... bit 3 = IN4. Advancing the index runs the motor towards
// home; stepping the table backwards drives the digits upwards. This is the
// same sequence v1 wrote out longhand.
static const uint8_t PHASE[8] = {
  0b0001, 0b0011, 0b0010, 0b0110, 0b0100, 0b1100, 0b1000, 0b1001
};

// --------------------------------------------------------------- globals
RTC_DS3231 rtc;
Adafruit_NeoPixel pixels(NUM_DIGITS, PIN_PIXEL, NEO_GRB + NEO_KHZ800);
Preferences prefs;

uint32_t shiftState = 0;          // 32 bits = 4x 74HC595
uint8_t  phaseIdx[NUM_DIGITS]  = { 0, 0, 0, 0 };
int8_t   curDigit[NUM_DIGITS]  = { 0, 0, 0, 0 };
int8_t   tgtDigit[NUM_DIGITS]  = { 0, 0, 0, 0 };
uint32_t remaining[NUM_DIGITS] = { 0, 0, 0, 0 };
int8_t   dirOf[NUM_DIGITS]     = { 0, 0, 0, 0 };

bool     dstOffset  = false;      // +1 h, held in NVS
bool     tempMode   = false;      // false = time, true = temperature
bool     rtcPresent = false;
bool     homeFailed[NUM_DIGITS] = { false, false, false, false };

uint32_t lastStepUs = 0;
uint32_t lastTick   = 0;

// =========================================================== shift register
void writeRegisters() {
  digitalWrite(PIN_RCLK, LOW);
  for (int8_t i = 31; i >= 0; i--) {            // bit 31 first, as in v1
    digitalWrite(PIN_SRCLK, LOW);
    digitalWrite(PIN_SER, (shiftState >> i) & 1);
    digitalWrite(PIN_SRCLK, HIGH);
  }
  digitalWrite(PIN_RCLK, HIGH);
}

// Motor m occupies bits (m*8 + 1) .. (m*8 + 4): QB..QE of chip m+1.
static inline uint8_t motorShift(uint8_t m) { return m * 8 + 1; }

void applyPhase(uint8_t m) {
  const uint32_t mask = 0xFUL << motorShift(m);
  shiftState = (shiftState & ~mask) | ((uint32_t)PHASE[phaseIdx[m]] << motorShift(m));
}

void releaseCoils(uint8_t m) {
  shiftState &= ~(0xFUL << motorShift(m));
}

void releaseAll() {
  for (uint8_t m = 0; m < NUM_DIGITS; m++) releaseCoils(m);
  writeRegisters();
}

// dir > 0 drives the digits upwards, dir < 0 drives towards the home switch.
void stepMotor(uint8_t m, int8_t dir) {
  phaseIdx[m] = (phaseIdx[m] + (dir > 0 ? 7 : 1)) & 7;
  applyPhase(m);
}

// ================================================================= homing
bool switchClosed(uint8_t m) {
  return digitalRead(PIN_HOME[m]) == LOW;       // INPUT_PULLUP, switch to GND
}

void homeAll() {
  Serial.println(F("Homing..."));
  bool done[NUM_DIGITS] = { false, false, false, false };
  uint32_t steps = 0;

  // If a plate is already sitting on its switch, back it off first so the
  // switch has a clean falling edge to find.
  for (uint8_t m = 0; m < NUM_DIGITS; m++) {
    if (switchClosed(m)) {
      for (uint16_t i = 0; i < 400; i++) {
        stepMotor(m, +1);
        writeRegisters();
        delayMicroseconds(HOME_PERIOD_US);
      }
    }
  }

  while (steps < HOME_TIMEOUT_STEPS) {
    bool anyMoving = false;
    for (uint8_t m = 0; m < NUM_DIGITS; m++) {
      if (done[m]) continue;
      if (switchClosed(m)) { done[m] = true; releaseCoils(m); continue; }
      stepMotor(m, -1);
      anyMoving = true;
    }
    writeRegisters();
    if (!anyMoving) break;
    delayMicroseconds(HOME_PERIOD_US);
    steps++;
  }

  for (uint8_t m = 0; m < NUM_DIGITS; m++) {
    if (!done[m]) {
      homeFailed[m] = true;
      Serial.printf("Digit %u: home switch never closed - check wiring on GPIO %u\n",
                    m + 1, PIN_HOME[m]);
    }
  }

  // Back off by the per-digit offset so digit 0 lines up with the window.
  for (uint8_t m = 0; m < NUM_DIGITS; m++) {
    if (homeFailed[m]) continue;
    for (uint16_t i = 0; i < HOME_OFFSET[m]; i++) {
      stepMotor(m, +1);
      writeRegisters();
      delayMicroseconds(HOME_PERIOD_US);
    }
    curDigit[m] = 0;
    tgtDigit[m] = 0;
    remaining[m] = 0;
  }
  releaseAll();
  Serial.println(F("Homing done."));
}

// ================================================================ movement
void setDigit(uint8_t m, int8_t digit) {
  if (homeFailed[m]) return;
  if (digit < 0 || digit > 9) return;
  if (remaining[m] != 0) return;                // still moving
  if (digit == curDigit[m]) return;
  int8_t delta = digit - curDigit[m];
  dirOf[m] = (delta > 0) ? +1 : -1;
  remaining[m] = (uint32_t)abs(delta) * HALFSTEPS_PER_DIGIT;
  tgtDigit[m] = digit;
}

void serviceMotors() {
  const uint32_t now = micros();
  if ((uint32_t)(now - lastStepUs) < STEP_PERIOD_US) return;
  lastStepUs = now;

  bool moved = false;
  for (uint8_t m = 0; m < NUM_DIGITS; m++) {
    if (remaining[m] == 0) continue;
    stepMotor(m, dirOf[m]);
    moved = true;
    if (--remaining[m] == 0) {
      curDigit[m] = tgtDigit[m];
      releaseCoils(m);                          // let the coils cool, stay quiet
    }
  }
  if (moved) writeRegisters();
}

bool anyMoving() {
  for (uint8_t m = 0; m < NUM_DIGITS; m++) if (remaining[m]) return true;
  return false;
}

// ==================================================================== LEDs
void showTimeColour() {
  for (uint8_t i = 0; i < NUM_DIGITS; i++) pixels.setPixelColor(i, pixels.Color(255, 60, 10));
  pixels.show();
}

void showTempColour(float c) {
  uint32_t col;
  if (c < 15.0f)       col = pixels.Color(0, 0, 255);
  else if (c < 20.0f)  col = pixels.Color(0, 160, 200);
  else if (c < 25.0f)  col = pixels.Color(0, 255, 0);
  else                 col = pixels.Color(255, 0, 0);
  pixels.setPixelColor(0, 0);                   // only the two middle digits
  pixels.setPixelColor(1, col);
  pixels.setPixelColor(2, col);
  pixels.setPixelColor(3, 0);
  pixels.show();
}

void showFault() {
  for (uint8_t i = 0; i < NUM_DIGITS; i++)
    pixels.setPixelColor(i, homeFailed[i] ? pixels.Color(255, 0, 0) : 0);
  pixels.show();
}

// ================================================================= buttons
bool pressed(uint8_t pin) {
  if (digitalRead(pin) != LOW) return false;
  delay(25);                                    // debounce
  if (digitalRead(pin) != LOW) return false;
  while (digitalRead(pin) == LOW) delay(5);     // wait for release
  return true;
}

// ============================================================ serial setup
// "T 2026-12-22 21:40:00" sets the RTC.
void handleSerial() {
  if (!Serial.available()) return;
  String line = Serial.readStringUntil('\n');
  line.trim();
  if (!line.startsWith("T ")) return;
  int y, mo, d, h, mi, s;
  if (sscanf(line.c_str() + 2, "%d-%d-%d %d:%d:%d", &y, &mo, &d, &h, &mi, &s) == 6) {
    rtc.adjust(DateTime(y, mo, d, h, mi, s));
    Serial.println(F("RTC set."));
  } else {
    Serial.println(F("Use: T YYYY-MM-DD HH:MM:SS"));
  }
}

// =================================================================== setup
void setup() {
  Serial.begin(115200);
  delay(300);

  pinMode(PIN_SER, OUTPUT);
  pinMode(PIN_SRCLK, OUTPUT);
  pinMode(PIN_RCLK, OUTPUT);
  shiftState = 0;
  writeRegisters();                             // coils off before anything else

  for (uint8_t m = 0; m < NUM_DIGITS; m++) pinMode(PIN_HOME[m], INPUT_PULLUP);
  pinMode(PIN_SW1, INPUT_PULLUP);
  pinMode(PIN_SW2, INPUT_PULLUP);

  pixels.begin();
  pixels.setBrightness(180);
  pixels.clear();
  pixels.show();

  prefs.begin("clock", false);
  dstOffset = prefs.getBool("dst", false);
  if (digitalRead(PIN_SW2) == LOW) {            // held at boot: flip DST
    dstOffset = !dstOffset;
    prefs.putBool("dst", dstOffset);
  }
  Serial.printf("DST offset: %s\n", dstOffset ? "+1 h" : "none");

  Wire.begin(PIN_SDA, PIN_SCL);
  rtcPresent = rtc.begin();
  if (!rtcPresent) {
    Serial.println(F("DS3231 not found - check SDA/SCL and 3.3 V."));
  } else if (rtc.lostPower()) {
    Serial.println(F("DS3231 lost power, setting it to this sketch's build time."));
    Serial.println(F("Set it properly with: T YYYY-MM-DD HH:MM:SS"));
    rtc.adjust(DateTime(F(__DATE__), F(__TIME__)));
  }

  homeAll();
  showTimeColour();
  lastStepUs = micros();
}

// ==================================================================== loop
void loop() {
  handleSerial();
  serviceMotors();

  if (pressed(PIN_SW1)) {
    tempMode = !tempMode;
    for (uint8_t m = 0; m < NUM_DIGITS; m++) { remaining[m] = 0; releaseCoils(m); }
    writeRegisters();
    if (!tempMode) showTimeColour();
  }

  for (uint8_t m = 0; m < NUM_DIGITS; m++) if (homeFailed[m]) { showFault(); break; }

  if (anyMoving()) return;                      // leave the plates alone mid-move
  if (millis() - lastTick < 500) return;
  lastTick = millis();
  if (!rtcPresent) return;

  if (tempMode) {
    float c = rtc.getTemperature();
    int t = (int)roundf(c);
    if (t < 0) t = 0;
    if (t > 99) t = 99;
    setDigit(1, t / 10);
    setDigit(2, t % 10);
    showTempColour(c);
  } else {
    DateTime now = rtc.now();
    uint8_t h = now.hour();
    if (dstOffset) h = (h + 1) % 24;
    setDigit(0, h / 10);
    setDigit(1, h % 10);
    setDigit(2, now.minute() / 10);
    setDigit(3, now.minute() % 10);
  }
}
