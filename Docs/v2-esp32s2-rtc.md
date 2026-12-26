# v2: ESP32-S2 + DS3231

The version to build. It keeps time indoors, sets itself over Wi-Fi, and runs from
its own clock module when there is no Wi-Fi.

![v2 wiring diagram](v2-wiring-diagram.svg)

- Firmware: [`StepperClockESP32/`](../StepperClockESP32/). Settings are in
  [`config.h`](../StepperClockESP32/config.h).
- Mechanical assembly: [assembly.md](assembly.md)
- What is still open: [open-issues.md](open-issues.md)

> [!IMPORTANT]
> The movement code was tested against a simulated strip, and the sketch compiles.
> Neither the wiring nor the firmware has run on real hardware yet. Build **one**
> digit first.

---

## Parts

**Once, for the blue box**

| Qty | Part | Notes |
|---|---|---|
| 1 | LOLIN S2 Mini (ESP32-S2) | |
| 1 | DS3231 module (ZS-042) with a CR2032 cell | **Read the [battery warning](#battery-warning) first** |
| 1 | 3.3 V to 5 V level shifter, 4 channels | The small blue module with four "J1" transistors. A 74AHCT125 also works |
| 1 | USB-C socket, power only | 5 V 3 A, with a 5.1 kΩ resistor on CC1 and on CC2 |
| 4 | Resettable fuse, 0.5 A hold, about 1 A trip | One for each digit |
| 1 | 1N5819 diode | Between +5 V and the ESP32 |
| 1 | 1000 µF capacitor, 10 V or more | 470 µF if your supply switches off when you plug in |
| 5 | 1 x 1 kΩ, 1 x 330 Ω, 3 x 100 Ω resistors | 0.25 W |
| 2 | Push button | |
| 1 | Perfboard, 50 x 70 mm | |

**For each digit**

| Qty | Part | Notes |
|---|---|---|
| 1 | 28BYJ-48 motor, 5 V, with its ULN2003 board | |
| 1 | 74HC595 | |
| 1 | 100 nF capacitor | Close to the 74HC595, from pin 16 to pin 8 |
| 1 or 2 | WS2812B pixels | The same number in all four digits |
| 1 | Lever microswitch | |
| 2 | 6-pin plug with socket, JST-SM or similar | Must fit through the 18 x 13 mm hole in the case. Measure yours |

One 10 kΩ resistor for OE is enough for the whole clock. Fitting one in each digit
does no harm.

## Pins

| GPIO | Connects to |
|---|---|
| IO3 | Level shifter LV1, for the LED data |
| IO5, IO6, IO12, IO13 | Homing switch of digit 1, 2, 3, 4 |
| IO7 | 74HC595 pin 14 (SER), digit 1 only, through 100 Ω |
| IO9 | 74HC595 pin 11 (SRCLK), all digits, through 100 Ω |
| IO11 | 74HC595 pin 12 (RCLK), all digits, through 100 Ω |
| IO14 | 74HC595 pin 13 (OE), all digits, with 10 kΩ to 3.3 V |
| IO16 | MODE button |
| IO18 | SETUP button |
| IO33, IO35 | DS3231 SDA and SCL |

Do not use IO0 (boot), IO19 and IO20 (USB), or IO45 and IO46 (start-up settings).

Switches and buttons go from the pin straight to GND, without resistors.

## The level shifter

| Module | Connects to |
|---|---|
| LV | 3.3 V |
| HV | 5 V |
| GND, both sides | GND |
| LV1 | IO3 |
| HV1 | 330 Ω, then LED IN of digit 1 |
| **HV1 to HV** | **An extra 1 kΩ resistor** |

The module pulls its outputs up through 10 kΩ (marked 103). That is fine for slow
signals such as I2C, but too weak for the fast LED data on a cable. The extra 1 kΩ
is there to make the signal rise fast enough. If the first LED still flickers or shows wrong
colours, use a 74AHCT125 instead: 1A to IO3, 1Y to the 330 Ω, 1OE to GND, 5 V on
pin 14, and all unused inputs to GND.

Only the LED data needs it. The clock module, the shift registers and the switches
all work at 3.3 V.

## Why it is wired this way

- **74HC595 at 3.3 V.** At 5 V the chip needs 3.5 V to see a "high", which the ESP32
  does not reach. At 3.3 V its outputs still drive the ULN2003.
- **OE on a pin, with a resistor to 3.3 V.** Shift registers start up with random
  outputs. The resistor is meant to keep all motors off until the firmware has cleared
  them.
- **A fuse for each digit.** The wires to a digit are thin. The fuse is meant to limit
  the current if one of them is shorted.
- **The diode** lets the USB-C supply feed the ESP32, but keeps a computer on the
  ESP32's own socket from feeding four motors.

## Power

About **1.6 A at peak**, so use a **5 V 3 A** USB-C supply. Take 20 to 22 AWG wire from
the socket to the perfboard, and 24 to 26 AWG for +5 V and GND to each digit.

> [!WARNING]
> Unplug the clock before you connect a computer to the ESP32's own USB socket.
> Before the first power-on, check with a meter that +5 V and GND are not shorted.

### Battery warning

The ZS-042 module can charge its cell through resistor **R5** (marked 201) and the
diode beside it. A CR2032 must never be charged: it can leak or burst. This clock
feeds the module 3.3 V, which is too little to charge either type of cell. So use
a **CR2032, and remove R5 or the diode**, so that nothing can try to charge it.

## Load the firmware

1. Arduino IDE: install the board package **esp32 by Espressif**, 3.x, and choose
   **LOLIN S2 Mini**.
2. Library manager: **RTClib** (Adafruit, brings Adafruit BusIO) and **Adafruit
   NeoPixel**.
3. Two LEDs per digit? Set `PIXELS_PER_DIGIT = 2` in `config.h`.
4. Unplug the clock, connect the ESP32's own USB socket, and upload. If the port does
   not appear, hold **0**, tap **RST**, and let go of **0**.

## First power-on

Leave the strips near the middle of their travel. Hold a hand under them, and be
ready to switch off.

1. The strips must go **down**. Each stops 3.3 mm after its switch clicks, with `0` in
   the middle. This takes up to 30 seconds.
2. **All strips go up?** Switch off, set `MOTOR_REVERSED = true` in `motion.h`, and
   upload again.
3. **A digit lights red?** Its switch was not found. Check the plug, the switch and its
   lever. The other digits carry on.
4. **A motor only hums?** Check the order of IN1 to IN4.

With only digit 1 built, the other three count as not found. That is normal.

## Set the time

**With Wi-Fi.** The clock then sets itself, also for summer time.

1. A new clock starts setup by itself. Later, hold **SETUP** for 3 seconds. The digits
   turn purple and show a code of four numbers.
2. On your phone, join the network **StepperClock-Setup**. The password is `clock-`
   followed by the code, for example `clock-4821`. A digit that is not working counts
   as 0.
3. The page opens by itself, or go to `http://192.168.4.1`.
4. Check the time zone, choose your network and enter its password. The ESP32-S2 only
   sees 2.4 GHz networks. Your phone may lose the setup network for a moment.
5. Choose **Finish setup**, or press SETUP once. It also ends by itself after 10 minutes.

On your own network the page is at `http://stepperclock.local`. There you can also
change the time zone and the height of each digit.

**Without Wi-Fi.** Open setup in the same way and choose **Set the time from this
device**. The clock module keeps the time through power cuts, and summer time still
changes by itself.

**Over USB.** Send this in the serial monitor (115200 baud, line ending *Newline*), in
your local time and after setting the time zone:

```
T 2026-12-22 21:40:00
```

Your Wi-Fi password is stored in the ESP32, not encrypted. Anyone on your network can
open the page and change the clock, but not read the password there.

## Buttons and lights

| Button | Action |
|---|---|
| MODE | Press: time or temperature |
| SETUP | Hold 3 seconds: Wi-Fi setup. Press: leave setup |

| Light | Meaning |
|---|---|
| Orange | Time |
| Blue, green or red on the middle two | Temperature |
| Purple | Setup. The digits show the code |
| Blue on all four | The time is not set |
| Red on one digit | That digit could not find home, or keeps losing its place |

The temperature comes from the clock module. It is only accurate to 3 °C and reads
warm, because it sits inside the box.

## Adjust the height of a digit

If a digit sits too high or too low, use **Up** and **Down** on the web page. Each press
moves it about 0.1 mm, up to 1.5 mm either way, and is saved.

## How the movement works

- One digit is **2208 half-steps**. A timer steps the motors every 1.2 ms, so Wi-Fi
  does not disturb them. `9` to `0` takes about 24 seconds.
- **Homing:** up until the switch opens and 1.5 mm more, down until it closes, then
  3.3 mm further to `0`. If the switch does not react within one full sweep, the motor
  stops after 31 seconds.
- **While running,** the switch must be closed at `0` and open at every other digit. If
  it is not, that strip looks for home again. After three failures in an hour it stops
  and lights red.
- The test is in [`test/motion_test.cpp`](../StepperClockESP32/test/motion_test.cpp). It
  tries 3000 simulated strips with different switches and starting points.

If a motor skips, raise `STEP_PERIOD_US` in `motion.h`.
