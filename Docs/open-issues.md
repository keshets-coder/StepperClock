# Open issues (v2)

What is solved, what is left, and what was wrong in earlier versions of this
page.

## Solved in the v2 mechanics

| Issue | Solution |
|---|---|
| The gear hid the middle digit, so the wrong digit was lit | Motor and gear moved to the lower half |
| No fixed place for the LED | Light box with the LED in the centre of the digit |
| No diffuser in the published files | 0.4 mm white layer inside the strip |
| No holder for the homing switch | Holder in the lower right corner |
| Square bump could catch on the lever | Ramps at both ends |
| Strip could run out of the gear and fall | A stop at each end, 2 mm past `0` and `9` |
| Light box brackets were in the way of the driver board | Moved outwards, the board goes straight in |
| No place for the electronics | Driver and shift register inside each case, controller in the blue box |
| No box for the controller | Blue box, 17 mm deep, which is also the backplate |
| Box could be pushed off its wall screws from below | Hook-shaped holes in the back panel |
| Closed back wall | 18 x 13 mm cable opening |
| Cover touched the strip | 0.3 mm of space |
| Motor shaft barely reached the gear | Post height corrected, no washers |

See the [assembly guide](assembly.md) for all of these.

## Still open: mechanics

1. **Nothing has been printed.** The fits come from the 3D model. Build one digit
   first.
2. **The common green driver board does not fit the case yet.** Its outline is right
   (35 x 32 mm), but on a photo its holes are about 29.3 x 26.5 mm apart, and its motor
   socket and pins sit in other places than in the model. The posts and the light box
   must be changed for it. **Do not print the case and the light box before that.**
3. **The switch heights are typical values.** Levers with a curled tip are too long and
   too high, so the curl must be cut off. Test by hand (step 6 of the guide).
4. **One LED may show a bright middle.** A rough simulation gives a brightest spot
   3.7 times the dimmest with one LED, and 2.0 times with two, before the white
   layer evens it out. The light box takes both. Try one digit first.
5. **Little room for the switch at the top stop.** Its lever has 0.15 to 0.5 mm left
   there. Measure your switch, and test it by hand.
6. **Bought parts for the box vary.** The USB socket, clock module, perfboard and
   buttons use typical sizes. Measure yours before printing the box.
7. **The wall mounting was only calculated,** with factors of 2.2 or more for a good
   print. A weakly printed box could break sooner, so keep to the print settings.

## Solved in the firmware

| Issue | Solution |
|---|---|
| Homing started too close to the switch | Goes up until the switch opens, and 1.5 mm further |
| Offset went the wrong way | Goes 3.3 mm further down after the click |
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

1. **Nothing has run on real hardware.** The sketch compiles for the LOLIN S2 Mini, and
   the movement code passes its test with a simulated strip. Wi-Fi, the web page on the
   clock, and the real motors are untested.
2. **The level shifter is slow for LED data.** The extra 1 k resistor should be enough
   for a short cable. If the LEDs flicker, use a 74AHCT125.
3. **The size of the plugs.** They must fit through the 18 x 13 mm hole. Measure first.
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
