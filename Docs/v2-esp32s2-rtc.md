# v2 — ESP32-S2 + DS3231

The version to build. Keeps time indoors, starts showing the time the moment it is
switched on, needs six fewer resistors and one fewer sensor than
[v1](v1-nano-gps.md).

![v2 wiring diagram](v2-wiring-diagram.svg)

Firmware: [`../StepperClockESP32/StepperClockESP32.ino`](../StepperClockESP32/StepperClockESP32.ino).

---

## Parts

Everything in the [common BOM](../README.md#bill-of-materials), plus:

| Qty | Part | Notes |
|---|---|---|
| 1 | ESP32-S2 board | LOLIN S2 Mini assumed below; any S2 works |
| 1 | DS3231 RTC module | ZS-042, the same board as in the WordClock |
| 1 | LIR2032 cell | Or a CR2032 — **read the warning below** |
| 1 | 74AHCT125 | 3.3 V → 5 V buffer for the LED data line |

Not needed in v2: the 6 × 10 kΩ pull-downs, the DS18B20, the 4.7 kΩ pull-up.

## Pin map

| GPIO | Connects to | Notes |
|---|---|---|
| IO3 | 74AHCT125 1A | LED data, buffered to 5 V |
| IO5 | LS1 switch | Homing, digit 1 |
| IO6 | LS2 switch | Homing, digit 2 |
| IO7 | 74HC595 pin 14 (SER) | U1 only |
| IO9 | 74HC595 pin 11 (SRCLK) | All four chips |
| IO11 | 74HC595 pin 12 (RCLK) | All four chips |
| IO12 | LS3 switch | Homing, digit 3 |
| IO13 | LS4 switch | Homing, digit 4 |
| IO16 | SW1 button | Toggles time / temperature |
| IO18 | SW2 button | Held at boot → toggle DST |
| IO33 | DS3231 SDA | |
| IO35 | DS3231 SCL | |

Avoided deliberately: **IO0** (boot strapping / onboard button), **IO19/IO20** (USB
D−/D+), **IO45/IO46** (strapping), **IO15** (onboard LED on the S2 Mini). On another
S2 board, change the constants at the top of the sketch to suit.

The shift register to motor mapping is in the
[main README](../README.md#shift-register--motor-mapping).

## Three things that are different because the ESP32 is 3.3 V

**1. Power the 74HC595s from 3.3 V, not 5 V.** An HC-family input running at 5 V
needs 0.7 × VCC = **3.5 V** to read a reliable HIGH. A 3.3 V output does not clear
that, and the failure is intermittent rather than obvious. Running the chips at
3.3 V solves it: their outputs are then 3.3 V, which still drives a ULN2003 input
comfortably (about 0.7 mA of base current, good for well over the ~200 mA each
motor phase draws).

Take 3.3 V from the ESP32 board's own regulator — four HC595s and the RTC are a
negligible load.

The alternative is **74HCT595 at 5 V**. HCT inputs are TTL-threshold (2.0 V), so
3.3 V drives them properly. Same pinout, drop-in.

**2. The WS2812B data line needs buffering.** A WS2812B running on 5 V wants about
3.5 V on DIN. Driving it from 3.3 V works on some LEDs, in some weather, and not on
others — it is the classic intermittent NeoPixel fault. The diagram uses one gate of
a **74AHCT125** powered from 5 V: 3.3 V in, 5 V out. Tie 1OE to GND.

Cheaper alternative: put a **1N4148 in series with the first LED's +5 V**. That drops
its supply to ~4.4 V and its input threshold to ~3.1 V, which 3.3 V clears. The rest
of the chain is driven by the first LED at 5 V levels, so only the first one needs it.

**3. The stepper timing had to change.** v1 used `delayMicroseconds(400)` between
half-steps, but on a Nano the bit-banged 32-bit shift register write itself took
roughly another 400 µs, giving a real step period near 800 µs. On an ESP32-S2 that
write is about four times faster, so the same code would step at well over
2000 half-steps/s — far past what a 28BYJ-48 can follow, and it would simply buzz
and stall.

v2 instead steps on a fixed `micros()` period, `STEP_PERIOD_US = 1200`, so the rate
is the same whatever the CPU is doing. It is also genuinely non-blocking: all four
motors advance from one timer check, so they move together instead of taking turns.

If your motors stall or skip, raise `STEP_PERIOD_US`. Lower it for faster changes
— but a 28BYJ-48 will not follow much beyond about 1000 half-steps/s under load.

## Switch wiring

Switches go **straight to GND** — no resistors. The firmware enables
`INPUT_PULLUP` on all six pins and treats LOW as pressed.

```
GPIO ──o/o── GND
    (switch)
```

## Power

Same budget as v1, about **1.6 A peak**, so a **5 V 3 A** supply. Feed the ULN2003
boards and the LEDs from the 5 V rail directly, and the ESP32 board's 5 V pin from
the same rail. Its on-board regulator makes the 3.3 V for the shift registers and
the RTC.

> The LOLIN S2 Mini has no isolation diode on its 5 V pin. **Do not have USB and the
> external 5 V supply connected at the same time** — unplug one before the other goes
> on. Flash it over USB with the external supply off; the motors won't run on USB
> current anyway.

## Battery warning — ZS-042 modules

The ZS-042 board has a charging circuit (resistor **R5** and a diode) that trickle-
charges the backup cell from VCC. That is correct for a **rechargeable LIR2032**, and
wrong for a standard **CR2032**, which is not rechargeable — charging one makes it
leak, vent or worse.

Either fit a LIR2032, or **remove R5 (or the diode next to it) before fitting a
CR2032**. If you reused the module from the WordClock build, check which way it was
set up there.

## Libraries

Install through the Arduino IDE library manager:

- **RTClib** (Adafruit) — pulls in **Adafruit BusIO**
- **Adafruit NeoPixel**

FastLED is not used. Adafruit NeoPixel is better behaved on the S2, and both
libraries were already installed for the WordClock.

Board support: **esp32 by Espressif**, core 3.x. Select **LOLIN S2 Mini**. Enable
**USB CDC On Boot** if you want the serial monitor over the native USB port.

## Setting the time

On first run — or any time the cell has gone flat — the sketch detects
`rtc.lostPower()` and falls back to the sketch's build time, which is close but not
right. Set it properly over the serial monitor at **115200 baud**:

```
T 2026-12-22 21:40:00
```

The RTC holds **local standard time**. Daylight saving is a separate flag: hold
**SW2 while powering on** to toggle it, and it is stored in NVS so it survives a
power cut. The serial monitor prints the current setting at every boot.

## Temperature mode

Press **SW1** to switch between time and temperature. Temperature comes from the
DS3231's own sensor, which costs nothing extra — but it is specified to only
**±3 °C**, it is there to compensate the crystal rather than to measure a room, and
it sits inside a case with four motors and four LEDs, so it reads warm.

If you want a real thermometer, keep the v1 DS18B20 on a spare GPIO with its 4.7 kΩ
pull-up and swap `rtc.getTemperature()` for a `DallasTemperature` read.

## What the firmware does at power-on

1. Shift registers cleared **before anything else**, so no coil is energised.
2. Pull-ups enabled, NeoPixels cleared, DST flag read from NVS.
3. DS3231 started. If it is missing, that is reported over serial and the clock
   stops updating rather than showing nonsense.
4. **Homing.** Any strip already resting on its switch is backed off first so the
   switch has a clean edge to find; then all four run down together until each
   switch closes.
5. Each axis backs off by its own `HOME_OFFSET[]` and is declared digit 0.
6. If a switch never closes, that axis gives up after three full strip lengths and
   its LED turns **red** — a visible fault indication instead of v1's silent
   infinite loop. The other three digits carry on working.
