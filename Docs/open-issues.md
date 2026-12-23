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
| No place for the electronics | Driver and shift register inside each case, controller behind the board |
| Closed back wall | 18 x 13 mm cable opening |
| Cover touched the strip | 0.3 mm of space |
| Motor shaft barely reached the gear | Post height corrected, no washers |

See the [assembly guide](assembly.md) for all of these.

## Still open: mechanics

1. **Nothing has been printed.** The fits come from the 3D model. Build one digit
   first.
2. **Driver boards vary.** The holes assume 30 x 27 mm. Measure yours before
   printing the case.
3. **The switch heights are typical values.** Test by hand (step 6 of the guide).
4. **One LED may show a bright middle.** A rough simulation gives a brightest spot
   3.7 times the dimmest with one LED, and 2.0 times with two, before the white
   layer evens it out. The light box takes both. Try one digit first.
5. **Little room for the switch at the top stop.** Its lever has 0.15 to 0.5 mm left
   there. Measure your switch, and test it by hand.
6. **No box for the controller yet.**
7. **The driver board is hard to fit.** The light box brackets overhang it, so it has
   to go in tilted, with about 0.15 mm to spare. Moving the brackets outwards would
   let it drop straight in. That changes `case.stl` and `light_box.stl`.

## Still open: firmware (on hold)

The v2 firmware has **not** been changed to match the new mechanics. Before the
first powered run:

1. **Homing can start in the wrong place.** The bump holds the switch for more
   than 12 mm, and the switch is pressed whenever `0` is shown. The firmware
   backs off only 5.4 mm (400 half-steps), so after a restart at `0` it takes
   the wrong spot as home.
2. **The offset goes the wrong way.** The switch now clicks 3.3 mm *before* digit
   0, so the strip must move further **down** (about 243 half-steps). The
   firmware can only move up.
3. **Steps per digit** should be 2208, not 2211. The rack pitch is 4.6143 mm.
4. **The mode button loses the position** when pressed while a strip is moving.
5. **The homing time limit is too long.** With a broken switch the motor would push
   against the end stop for three full sweeps before giving up.
6. **One failed digit turns off the light** of the other three.
7. **The number of LEDs is fixed at four.** With two LEDs per digit it must be eight.

## Still open: electronics

1. **Motors can switch on at random during start-up,** because the shift
   registers' output-enable pin is tied to ground. A pull-up resistor and one
   ESP32 pin would keep them off until the firmware is ready.
2. **The wiring diagram** still shows all parts in one place. It should show what
   sits in each case and the cable between cases.
3. Unused inputs of the 74AHCT125 should be tied to ground.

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
