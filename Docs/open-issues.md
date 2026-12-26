# Open issues (v2)

What is solved, what is left, and what was wrong in earlier versions of this
page.

## Solved in the v2 mechanics

| Issue | Solution |
|---|---|
| The gear hid the middle digit, so the wrong digit was lit | Motor and gear moved to the lower half |
| No fixed place for the LED | Light box with the LED in the centre of the digit |
| No diffuser in the published files | 0.4 mm white layer on the back of the strip |
| No holder for the homing switch | Holder in the lower right corner |
| Square bump could catch on the lever | Ramps at both ends |
| Strip could run out of the gear and fall | A stop at each end, 2 mm past `0` and `9` |
| Light box brackets were in the way of the driver board | Moved outwards, the board goes straight in |
| No place for the electronics | Driver board inside each case, everything else in the blue box |
| Common green driver board did not fit | Posts and light box made for it |
| No box for the controller | Blue box, 17 mm deep, which is also the backplate |
| Box could be pushed off its wall screws from below | Hook-shaped holes in the back panel |
| Holes in the sides of the case | Closed. The blue box holds the digits together |
| Screws that nobody had | Fits common self-tapping sets (M2.3, M2.6, M3), M3 cap screws and M3 brass inserts |
| A digit could not be taken off | Screwed on from inside the box, the digit stays complete |
| Small boards had no place | Seats in the blue box for the four 74HC595 boards, the ESP32-S3-Zero and the USB-C board |
| Light box had too few holes for the LED wires | Three on each side, one for each wire |
| Red lights of the driver board could shine through a digit | A black cap over all four |
| Closed back wall | 18 x 13 mm cable opening |
| Cover touched the strip | 0.3 mm of space |
| Motor shaft barely reached the gear | Post height corrected, no washers |

See the [assembly guide](assembly.md) for all of these.

## Still open: mechanics

1. **Nothing has been printed.** The fits come from the 3D model. Build one digit
   first.
2. **The driver board's parts were placed from a photo,** to about 0.5 mm. Its
   screws hold in printed slots: try one before you build four cases. The cap for the red
   lights stands on its two long sides: check that they touch bare board, and that the parts just
   below the lights are less than 1 mm high.
3. **The click point of the switch is an estimate.** It
   depends on how high the switch sits. Test it by hand before you glue it (step 6 of
   the guide).
4. **The glued strips are untested.** The bars inside the digits are thin until the white
   layer supports them, and too much glue makes the strip rub on the cover.
5. **One LED may show a bright middle.** A rough simulation gives a brightest spot
   3.7 times the dimmest with one LED, and 2.0 times with two, before the white
   layer evens it out. The light box takes both. Try one digit first.
6. **Little room for the switch at the top stop.** The
   lever stays pressed there. Check by hand that the strip still reaches the stop.
7. **Some box parts were not measured.** The clock module, perfboard, buttons, fuses and
   the plug of the USB cable (up to 14 x 8 mm) use typical sizes, and so does the
   thickness of the ESP32-S3-Zero. Measure yours before printing the box.
8. **The strength was only calculated,** with factors of 2.0 or more for a good print.
   The threads and brass inserts in the plastic were not calculated. A poor print could break when somebody pulls hard on a digit or on the USB cable, so
   keep to the print settings, and do not pull on either.

## Solved in the firmware

| Issue | Solution |
|---|---|
| Homing started too close to the switch | Goes up until the switch opens, and 1.5 mm further |
| Offset went the wrong way | Goes 4.2 mm further down after the click |
| 2211 half-steps per digit | 2208 |
| Mode button lost the position during a move | The position is always tracked |
| 100 seconds of pushing with a broken switch | Stops after 31 seconds |
| One failed digit darkened the others | Only the failed digit lights red |
| Always four LEDs | One or two per digit, set in `config.h` |
| Unset time was not shown | Blue on all four digits. The web page also reports a missing clock module |
| Time could only be set inside the closed box | Wi-Fi, or a phone without Wi-Fi |

## Solved in the wiring

| Issue | Solution |
|---|---|
| Motors could switch on at random during start-up | OE has its own pin and a 10 k resistor |
| Diagram showed everything in one place | Blue box, digit case and the two plugs between them |
| No fuse | One resettable fuse for each digit |
| No protection when a computer is connected | Diode in front of the ESP32 |
| LED data at 3.3 V | 4-channel level shifter module, with an extra 1 k resistor |

## Still open: electronics and firmware

1. **Nothing has run on real hardware.** The sketch compiles for the ESP32-S3-Zero, and
   the movement code passes its test with a simulated strip. Wi-Fi, the web page on the
   clock, and the real motors are untested.
2. **The level shifter is slow for LED data.** The extra 1 k resistor should be enough
   for a short cable. If the LEDs flicker, use a 74AHCT125.
3. **Nine wires in a small gap.** They leave the case through about 18 x 3 mm. Use thin,
   soft wire.
4. **Motor direction.** If all strips go up while homing, change `MOTOR_REVERSED` in
   `motion.h`.

## Corrections

Earlier versions of this page and the guide said the following. All of it was
wrong:

- *"The strip has no bump."* The original strip has one, and the case has a slot
  for it.
- *"Home the digit to y = -11.55."* The digit belongs in the centre. The motor
  had to move instead.
- *"Digits 4 and 5 are 30.25 mm apart."* They are 30.00 mm apart, like the rest.
- *"Put 2 mm washers under the motor."* Not in v2: the shaft would hit the strip.
- *"The electronics cannot go behind the cases"* and *"the board needs slots."*
  The strips run well in front of the board.
- *"The strip sags."* It hangs vertically, so it does not sag.
