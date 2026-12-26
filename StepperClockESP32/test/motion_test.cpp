// Tests the homing and movement code against a simulated strip.
// Not part of the sketch: the Arduino IDE ignores this folder.
//   c++ -std=c++17 -O2 motion_test.cpp -o motion_test && ./motion_test
#include "../motion.h"
#include <cstdio>
#include <cstdlib>
#include <random>
using namespace motion;

static int failures = 0;
#define CHECK(c, ...) do { if (!(c)) { failures++; if (failures < 20) { printf("FAIL line %d: ", __LINE__); printf(__VA_ARGS__); printf("\n"); } } } while (0)

// A strip with its two end stops and its switch. It follows the coils, not the
// code's own idea of where it is.
struct Strip {
  double mm = 0;                 // true place, 0 = digit 0 centred
  double closesAt = 4.2, opensAt = 6.3;
  bool closed = false, brokenOpen = false, brokenClosed = false;
  int index = 0; long pushes = 0; int idle = 0;
  static int find(uint8_t c) { for (int i = 0; i < 8; i++) if (PHASE[i] == c) return i; return -1; }
  void place(double at, int phase) { mm = at; index = phase; closed = at <= closesAt; }
  void coils(uint8_t c) {
    if (!c) return;
    int n = find(c); CHECK(n >= 0, "coil pattern %d is not in the table", c);
    int d = (n - index) & 7; index = n;
    CHECK(d == 0 || d == 1 || d == 7, "coils jumped by %d", d);
    double w = mm + (d == 7 ? 1 : d == 1 ? -1 : 0) * MM_PER_REV / HALFSTEPS_PER_REV;
    if (w < -2.0) { w = -2.0; pushes++; }
    if (w > 272.0) { w = 272.0; pushes++; }
    mm = w;
    if (mm <= closesAt) closed = true;
    if (mm >= opensAt) closed = false;
  }
  bool reads() const { return brokenOpen ? false : brokenClosed ? true : closed; }
};

static long home(Axis& a, Strip& s, int16_t trim, Fault& f) {
  Homer h; h.begin(&a, s.reads(), trim); long n = 0;
  while (h.busy() && n < 100000) { h.tick(s.reads()); s.coils(a.coils()); n++; }
  CHECK(!h.busy(), "homing never ended"); f = h.result(); return n;
}

int main() {
  std::mt19937 rng(1);
  auto u = [&](double a, double b) { return std::uniform_real_distribution<double>(a, b)(rng); };
  double worst = 0; long longest = 0;

  for (int i = 0; i < 3000; i++) {                 // from anywhere, with any switch
    Axis a; Strip s; s.closesAt = u(3.0, 6.0); s.opensAt = s.closesAt + u(0.05, 2.7);
    a.phase = rng() & 7;
    s.place(i % 5 == 0 ? u(-2, 4) : u(-2, 272), a.phase);
    if (s.mm > s.closesAt && s.mm < s.opensAt) s.closed = rng() & 1;
    Fault f; long n = home(a, s, 0, f);
    double e = std::fabs(s.mm - (s.closesAt - 4.2));
    CHECK(f == OK && a.enabled, "fault %d", f);
    CHECK(e < 0.03, "digit 0 is %.3f mm off", e);
    CHECK(s.pushes == 0, "pushed on an end stop %ld times", s.pushes);
    CHECK(s.reads(), "switch is open at digit 0");
    if (e > worst) worst = e; if (n > longest) longest = n;

    for (int k = 0; k < 6; k++) {                  // new targets, also in mid-move
      int d = rng() % 10; a.target = digitPosition(d);
      long run = (rng() & 1) ? 100000 : rng() % 9000;
      for (long t = 0; t < run && (a.energised || a.pos != a.target); t++) { a.tick(); s.coils(a.coils()); }
      if (a.pos == a.target && !a.energised) {
        double off = std::fabs(s.mm - 30.0 * d - (s.closesAt - 4.2));
        CHECK(off < 0.05, "digit %d is %.3f mm off", d, off);
        if (off > worst) worst = off;
        CHECK(s.reads() == switchShouldBeClosed(a.pos), "switch check wrong at digit %d", d);
      }
    }
    CHECK(s.pushes == 0, "pushed on an end stop while moving");
  }
  printf("3000 strips: worst error %.3f mm, longest homing %.1f s\n", worst, longest * HOME_PERIOD_US / 1e6);

  for (double c = 3.0; c < 6.01; c += 0.25) {     // the trim can centre digit 0 for any switch
    const int16_t trim = steps(c - 4.2);
    CHECK(trim >= TRIM_MIN && trim <= TRIM_MAX, "a switch at %.2f mm needs trim %d", c, trim);
    Axis a; Strip s; s.closesAt = c; s.opensAt = c + 1.7; s.place(100, 0); Fault f; home(a, s, trim, f);
    CHECK(f == OK && s.pushes == 0 && s.reads(), "trim %d", trim);
    CHECK(std::fabs(s.mm) < 0.03, "digit 0 is %.3f mm off after trimming", s.mm);
  }
  { Axis a; Strip s; s.brokenOpen = true; s.place(272, 0); Fault f; long n = home(a, s, 0, f);
    CHECK(f == SWITCH_NEVER_CLOSED && !a.enabled && !a.energised, "broken switch not found");
    printf("dead switch, from the top: gives up after %.1f s, %.1f mm of it pushing\n", n * HOME_PERIOD_US / 1e6, s.pushes * 0.013586);
    Axis b; Strip t; t.brokenOpen = true; t.place(0, 0); n = home(b, t, 0, f);
    printf("dead switch, from digit 0: gives up after %.1f s\n", n * HOME_PERIOD_US / 1e6); }
  { Axis a; Strip s; s.brokenClosed = true; s.place(60, 0); Fault f; long n = home(a, s, 0, f);
    CHECK(f == SWITCH_NEVER_OPENED && s.pushes == 0, "stuck switch not found");
    printf("stuck switch: gives up after %.1f s\n", n * HOME_PERIOD_US / 1e6); }
  { Axis a; a.target = 500; for (int i = 0; i < 1000; i++) CHECK(!a.tick() && a.pos == 0, "moved before homing"); }

  printf(failures ? "%d checks FAILED\n" : "all checks passed\n", failures);
  return failures != 0;
}
