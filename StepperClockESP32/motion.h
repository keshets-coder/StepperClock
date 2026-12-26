// StepperClock v2: how the four digit strips move and find their zero.
//
// Nothing in this file touches the hardware, so it can be tested on a computer
// against a simulated strip: see test/motion_test.cpp.
//
// Positions are in half-steps. 0 is digit 0 in the middle of the window, and
// larger numbers move the strip up, towards digit 9.
#pragma once
#include <stdint.h>

#ifndef IRAM_ATTR
#define IRAM_ATTR
#endif
#ifndef DRAM_ATTR
#define DRAM_ATTR
#endif

namespace motion {

// ------------------------------------------------------------- mechanics
// The gear has 12 teeth and the v2 rack has a tooth every 4.6143 mm. The
// 28BYJ-48's gearbox is 63.684:1, not 64:1, so a turn is 4075.8 half-steps.
constexpr double MM_PER_REV        = 12 * 4.6143;
constexpr double HALFSTEPS_PER_REV = 64 * 63.68395;
constexpr int32_t steps(double mm) {
  return (int32_t)(mm * HALFSTEPS_PER_REV / MM_PER_REV + (mm < 0 ? -0.5 : 0.5));
}
constexpr int32_t digitPosition(uint8_t digit) { return steps(30.0 * digit); }
static_assert(digitPosition(1) == 2208, "step count moved; check the mechanics");

// If all strips run UP while the clock looks for home, set this to true.
constexpr bool MOTOR_REVERSED = false;

constexpr uint32_t STEP_PERIOD_US = 1200;   // a 28BYJ-48 follows up to about 1000/s
constexpr uint32_t HOME_PERIOD_US = 1500;
constexpr uint8_t  TURNAROUND     = 50;     // steps to hold still before reversing

// ---------------------------------------------------------------- homing
// Coming down, the switch closes about 4.2 mm before digit 0 is centred, and it stays
// closed at digit 0. The end stops are 2 mm beyond digit 0 and digit 9.
constexpr int32_t HOME_TO_ZERO = steps(4.2);
constexpr int32_t CLEARANCE    = steps(1.5);    // go on this far once it has opened
constexpr int32_t BACKOFF_MAX  = steps(12.0);   // it should open within 8 mm
constexpr int32_t SEEK_MAX     = steps(279.0);  // one whole sweep and a little more
constexpr uint8_t DEBOUNCE     = 3;             // equal readings in a row
// Fine adjustment, in half-steps. Positive is down. The limits are 1.2 mm up and
// 1.9 mm down: enough for a switch that closes 3 to 6 mm before digit 0.
constexpr int16_t TRIM_MIN = -90, TRIM_MAX = 140;

enum Fault : uint8_t { OK = 0, SWITCH_NEVER_CLOSED, SWITCH_NEVER_OPENED, SWITCH_UNRELIABLE };

// ------------------------------------------------------------- one motor
static DRAM_ATTR const uint8_t PHASE[8] = {
  0b0001, 0b0011, 0b0010, 0b0110, 0b0100, 0b1100, 0b1000, 0b1001
};

struct Axis {
  volatile int32_t pos = 0;
  volatile int32_t target = 0;
  volatile bool    enabled = false;   // homed, and no fault
  volatile bool    energised = false;
  int8_t  dir = 0;
  uint8_t wait = 0;
  uint8_t phase = 0;

  // One half-step. Up is +1, down (towards the switch) is -1.
  inline __attribute__((always_inline)) void step(int8_t d) {
    phase = (phase + ((d > 0) != MOTOR_REVERSED ? 7 : 1)) & 7;
    pos = pos + d;
    energised = true;
  }
  inline __attribute__((always_inline)) uint8_t coils() const {
    return energised ? PHASE[phase] : 0;
  }
  // Call once every STEP_PERIOD_US. A new target may be set at any time, also in
  // the middle of a move: the position always stays known.
  // Returns true if the coils changed.
  inline __attribute__((always_inline)) bool tick() {
    if (!enabled) return false;
    const int32_t todo = target - pos;
    if (todo == 0) {
      if (!energised) return false;
      energised = false;                      // cool and quiet; the gearbox holds
      dir = 0;
      return true;
    }
    const int8_t d = todo > 0 ? 1 : -1;
    if (dir != 0 && d != dir) wait = TURNAROUND;
    dir = d;
    if (wait) { wait--; return false; }
    step(d);
    return true;
  }
};

// ----------------------------------------------------- finding digit 0
// Up until the switch is open, a little further, down until it closes, and then
// a fixed way down to digit 0. Call tick() once every HOME_PERIOD_US.
class Homer {
 public:
  void begin(Axis* axis, bool switchClosed, int16_t trim) {
    a = axis;
    a->enabled = false;
    a->wait = 0;
    a->dir = 0;
    way = HOME_TO_ZERO + trim;
    count = 0; same = 0; hold = 0;
    fault = OK;
    state = switchClosed ? BACK_OFF : SEEK;
  }
  bool busy() const { return state != IDLE; }
  Fault result() const { return fault; }

  void tick(bool closed) {
    if (state == IDLE) return;
    if (hold) { hold--; return; }
    switch (state) {
      case BACK_OFF:
        same = closed ? 0 : same + 1;
        if (same >= DEBOUNCE) { count = 0; same = 0; state = CLEAR; break; }
        if (count++ >= BACKOFF_MAX) { finish(SWITCH_NEVER_OPENED); break; }
        a->step(+1);
        break;
      case CLEAR:
        if (count++ >= CLEARANCE) { count = 0; hold = TURNAROUND; state = SEEK; break; }
        a->step(+1);
        break;
      case SEEK:
        same = closed ? same + 1 : 0;
        if (same >= DEBOUNCE) { count = DEBOUNCE - 1; state = SETTLE; break; }
        if (count++ >= SEEK_MAX) { finish(SWITCH_NEVER_CLOSED); break; }
        a->step(-1);
        break;
      case SETTLE:
        if (count++ >= way) { finish(OK); break; }
        a->step(-1);
        break;
      default: break;
    }
  }

 private:
  enum State : uint8_t { IDLE, BACK_OFF, CLEAR, SEEK, SETTLE };
  void finish(Fault f) {
    fault = f;
    a->energised = false;
    if (f == OK) { a->pos = 0; a->target = 0; a->enabled = true; }
    state = IDLE;
  }
  Axis* a = nullptr;
  State state = IDLE;
  Fault fault = OK;
  int32_t count = 0, way = 0;
  uint8_t same = 0, hold = 0;
};

// At rest, the switch is closed at digit 0 and open everywhere else.
constexpr bool switchShouldBeClosed(int32_t pos) { return pos < steps(15.0); }

}  // namespace motion
