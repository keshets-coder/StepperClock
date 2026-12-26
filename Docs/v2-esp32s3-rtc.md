# v2: ESP32-S3-Zero + DS3231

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
| 1 | Waveshare ESP32-S3-Zero | |
| 4 | 74HC595 board, 31.2 x 26 mm | The purple boards with SER_IN on one side and SER_Out on the other |
| 4 | 100 nF capacitor | One on each 74HC595 board, between VCC and GND |
| 1 | DS3231 module (ZS-042) with a CR2032 cell | **Read the [battery warning](#battery-warning) first** |
| 1 | 3.3 V to 5 V level shifter, 4 channels | The small blue module with four "J1" transistors. A 74AHCT125 also works |
| 1 | USB-C board that gives 5 V with no pad bridged | See [the USB-C board](#the-usb-c-board) |
| 4 | Resettable fuse, 0.5 A hold, about 1 A trip | One for each digit |
| 1 | 1N5819 diode | Between +5 V and the ESP32 |
| 1 | 1000 µF capacitor, 10 V or more | |
| 5 | 1 x 1 kΩ, 1 x 330 Ω, 2 x 100 Ω, 1 x 10 kΩ resistors | 0.25 W |
| 2 | Push button | |
| 1 | Perfboard, 50 x 70 mm | For the level shifter, fuses, diode and resistors |

**For each digit**

| Qty | Part | Notes |
|---|---|---|
| 1 | 28BYJ-48 motor, 5 V, with its ULN2003 board | |
| 1 or 2 | WS2812B pixels | The same number in all four digits |
| 1 | Lever microswitch | |
| 1 | 5-pin plug with socket, JST-SM or similar | +5 V, GND, HOME, LED IN, LED OUT |
| 1 | 4-pin plug with socket, JST-SM or similar | IN1 to IN4 |

The plugs have different sizes, so they cannot be swapped. Fit their housings after the
wires are out of the case: the gap for the wires is only about 18 x 3 mm.

## Pins

Everything is on the holes 1 to 13 along the two edges of the ESP32-S3-Zero. TX, RX and
the small pads stay free.

| Pin | Connects to |
|---|---|
| 1, 2 | DS3231 SDA and SCL |
| 3 | Level shifter LV1, for the LED data |
| 4, 5, 6, 7 | Homing switch of digit 1, 2, 3, 4 |
| 8 | SER_IN of the first 74HC595 board |
| 9 | Clock of all four boards, through 100 Ω |
| 10 | L_Clock of all four boards, through 100 Ω |
| 11 | /OE of all four boards, with one 10 kΩ resistor to 3.3 V |
| 12 | MODE button |
| 13 | SETUP button |
| 5V | +5 V, through the 1N5819 diode |
| 3V3 | Everything marked +3.3 V |
| GND | GND |

Switches and buttons go from the pin straight to GND, without resistors.

## The 74HC595 boards

| Pin on the board | Connects to |
|---|---|
| VCC and /Reset | 3.3 V, **not 5 V** |
| GND | GND |
| SER_IN | Pin 8 on the first board. On the others, SER_Out of the board before |
| Clock, L_Clock, /OE | Pins 9, 10 and 11, on every board |
| B, C, D, E | IN1, IN2, IN3, IN4 of that digit's driver board |
| A, F, G, H | Nothing |

The pins on the left and right side are joined on the board, apart from SER. So you can
run the supply and the clocks from one board to the next.

## The USB-C board

The board used here asks the charger for a fixed voltage. With none of its pads 1 to 4
bridged it is marked 5 V.

> [!WARNING]
> Bridging any of the four pads gives 9 V or more, which would destroy the clock. Cover
> them with heat-resistant tape before you solder. Before you connect the clock, plug in
> your charger and measure between + and −: it must be 4.75 to 5.25 V.

Many similar boards have no 5 V setting. Do not use those. A plain USB-C socket with a
5.1 kΩ resistor on CC1 and on CC2 also works, but needs another holder.

## The level shifter

| Module | Connects to |
|---|---|
| LV | 3.3 V |
| HV | 5 V |
| GND, both sides | GND |
| LV1 | Pin 3 |
| HV1 | 330 Ω, then LED IN of digit 1 |
| **HV1 to HV** | **An extra 1 kΩ resistor** |

The module pulls its outputs up through 10 kΩ (marked 103). That is fine for slow
signals such as I2C, but too weak for the fast LED data on a cable. The extra 1 kΩ
is there to make the signal rise fast enough. If the first LED still flickers or shows wrong
colours, use a 74AHCT125 instead: 1A to pin 3, 1Y to the 330 Ω, 1OE to GND, 5 V on
pin 14, and all unused inputs to GND.

Only the LED data needs it. The clock module, the shift registers and the switches
all work at 3.3 V.

## Why it is wired this way

- **74HC595 at 3.3 V.** At 5 V the chip needs 3.5 V to see a "high", which the ESP32
  does not reach. At 3.3 V its outputs still drive the ULN2003.
- **/OE on a pin, with a resistor to 3.3 V.** Shift registers start up with random
  outputs. The resistor is meant to keep all motors off until the firmware has cleared
  them.
- **74HC595 boards in the blue box.** The fast signals stay on short wires, and only
  nine slow wires go to each digit.
- **A fuse for each digit.** The wires to a digit are thin. The fuse is meant to limit
  the current if one of them is shorted.
- **The diode** lets the USB-C supply feed the ESP32, but keeps a computer on the
  ESP32's own socket from feeding four motors.

## Power

About **1.6 A at peak**, so use a **5 V 3 A** USB-C supply. Take 20 to 22 AWG wire from
the USB-C board to the perfboard, and 24 to 26 AWG for +5 V and GND to each digit.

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
   **Waveshare ESP32-S3-Zero**.
2. Library manager: **RTClib** (Adafruit, brings Adafruit BusIO) and **Adafruit
   NeoPixel**.
3. Two LEDs per digit? Set `PIXELS_PER_DIGIT = 2` in `config.h`.
4. Unplug the clock, connect the ESP32's own USB socket, and upload. If the port does
   not appear, hold the button **B**, tap **R**, and let go of **B**.

## First power-on

Leave the strips near the middle of their travel. Hold a hand under them, and be
ready to switch off.

1. The strips must go **down**. Each stops about 4 mm after its switch clicks, with `0` in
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
4. Check the time zone, choose your network and enter its password. The ESP32-S3 only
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
moves it about 0.1 mm, up to 1.2 mm up or 1.9 mm down, and is saved.

## How the movement works

- One digit is **2208 half-steps**. A timer steps the motors every 1.2 ms, so Wi-Fi
  does not disturb them. `9` to `0` takes about 24 seconds.
- **Homing:** up until the switch opens and 1.5 mm more, down until it closes, then
  4.2 mm further to `0`. If the switch does not react within one full sweep, the motor
  stops after 31 seconds.
- **While running,** the switch must be closed at `0` and open at every other digit. If
  it is not, that strip looks for home again. After three failures in an hour it stops
  and lights red.
- The test is in [`test/motion_test.cpp`](../StepperClockESP32/test/motion_test.cpp). It
  tries 3000 simulated strips with different switches and starting points.

If a motor skips, raise `STEP_PERIOD_US` in `motion.h`.
