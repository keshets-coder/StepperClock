# v1 — Arduino Nano + NEO-6M GPS

The original design, documented as it was built. For a clock that works indoors and
starts instantly, build [v2](v2-esp32s2-rtc.md) instead.

![v1 wiring diagram](v1-wiring-diagram.svg)

Firmware: [`../ArduinoCode/ArduinoCode.ino`](../ArduinoCode/ArduinoCode.ino) (unchanged from upstream).

---

## Parts

Everything in the [common BOM](../README.md#bill-of-materials), plus:

| Qty | Part | Notes |
|---|---|---|
| 1 | Arduino Nano | ATmega328P, 5 V |
| 1 | NEO-6M GPS module | Needs a view of the sky |
| 1 | DS18B20 | Temperature mode |
| 1 | 4.7 kΩ resistor | DS18B20 data pull-up |
| **6** | **10 kΩ resistor** | **Pull-downs: 4 homing switches + 2 buttons** |

The 10 kΩ pull-downs are not optional — see [Switch wiring](#switch-wiring) below.

## Pin map

| Nano | Connects to | Notes |
|---|---|---|
| D2 | LS3 switch | Homing, digit 3 |
| D3 | WS2812B DIN | Through 330 Ω |
| D5 | GPS TX | SoftwareSerial receive |
| D6 | DS18B20 DQ | 4.7 kΩ pull-up to 5 V |
| D8 | LS4 switch | Homing, digit 4 |
| D10 | 74HC595 pin 11 (SRCLK) | All four chips |
| D11 | 74HC595 pin 12 (RCLK) | All four chips |
| D12 | 74HC595 pin 14 (SER) | U1 only |
| A0 | LS1 switch | Homing, digit 1 |
| A2 | SW2 button | Held at boot → UTC+2 (CEST) |
| A3 | LS2 switch | Homing, digit 2 |
| A5 | SW1 button | Toggles time / temperature |

The shift register to motor mapping is in the
[main README](../README.md#shift-register--motor-mapping).

## Switch wiring

The firmware uses `pinMode(pin, INPUT)` — a plain input, with **no internal
pull-up** — and homes with `while(!digitalRead(pin))`, so it drives the motor for
as long as the pin reads **LOW** and stops when it reads **HIGH**.

That means every switch must be wired **active HIGH**:

```
+5 V ──o/o── ┬── Nano pin
   (switch)  │
           [10 kΩ]
             │
            GND
```

All six inputs — LS1–LS4, SW1, SW2 — are wired this way.

Without the pull-down the pin floats. A floating input reads back whatever charge
happens to be on it, so homing either exits immediately (the strip never moves and
every digit is wrong by an unknown amount) or never exits at all (the motor grinds
against the end stop until you cut the power). This is the single most likely
reason for a v1 build not working.

## Power

| Load | Current |
|---|---|
| 4 × 28BYJ-48, two phases energised | ~800 mA |
| 4 × WS2812B at full white | ~240 mA |
| NEO-6M during acquisition | ~50 mA |
| Nano + logic | ~30 mA |
| **Peak** | **~1.6 A** |

Use a **5 V 3 A** supply. Feed the ULN2003 boards and the LEDs from it directly and
take the Nano's 5 V pin from the same rail — never power the motors through the
Nano's regulator or the USB port.

Do not leave USB connected while the external supply is on unless you know your
Nano clone has the protection diode fitted.

## Libraries

`FastLED`, `SoftwareSerial`, `OneWire`, `DallasTemperature`.

## Setting the time

There is no time setting. The clock reads `$GPRMC` sentences from the GPS and
applies a fixed offset: UTC+1 by default, or UTC+2 if **SW2 is held down at power-on**.
It needs a sky view to get a fix, which can take several minutes from cold, and it
will show nothing useful until it does.

---

## Known issues in the v1 firmware

These are all in the upstream sketch. None of them are fixed in this fork — v1 is
kept as-built — but they are worth knowing before you debug your own wiring.

**1. SoftwareSerial TX is assigned to D0.**

```cpp
SoftwareSerial SoftSerial(RX_GPS, 0);   // D0 is the hardware UART RX
```

D0 is the ATmega's own RXD, used by `Serial.begin(9600)` and by every USB upload.
Only the RX half of `SoftSerial` is ever used, so the TX pin is a placeholder — but
it should be an unused pin such as D4 or D7, not D0.

**2. Floating inputs.** As above — the sketch never enables pull-ups and the design
needs external pull-downs that the parts list does not mention.

**3. `calibrate()` can loop forever.**

```cpp
while(!digitalRead(motor[0])) counterclockwise(motor[1], 500);
```

No timeout and no step limit. A disconnected switch means the motor drives into the
end stop indefinitely.

**4. The temperature colour thresholds never match.** `currentTemp` holds degrees
× 100, but `BackgroundTemp()` compares it against `15`, `20` and `25`. At any
ordinary room temperature the value is in the thousands, so the LEDs are always red.
The thresholds should be `1500`, `2000` and `2500`.

**5. `currentTime != tmpTime` compares pointers.** Both are arrays, so the
comparison is between two addresses and is always true. Harmless — the `itemCount`
test next to it is doing the real work — but it is not testing what it looks like.

**6. The 74HC595 outputs are undefined at power-up.** OE (pin 13) is tied low, so
the outputs are live from the moment power appears, holding whatever the registers
powered up with, until `clearRegisters()` runs. That can briefly energise motor
coils. Pulling OE high through 10 kΩ and driving it low from the controller after
initialisation would avoid it.

**7. Four shift registers for sixteen outputs.** Two would be enough. The offsets
0/8/16/24 in `MOTORS[]` are what make the fourth chip necessary.

**8. In temperature mode the outer digits keep showing the old time.** `showTemp()`
only drives `MOTORS[1]` and `MOTORS[2]`.
