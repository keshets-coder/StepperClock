# Assembling the clock (v2)

This guide builds one digit from start to finish, then puts four of them on the
blue box that holds the controller. It uses the v2 parts in
[`Models/v2/`](../Models/v2/).

> [!IMPORTANT]
> Nothing here has been built yet. The fits were checked in the 3D model, not on
> printed parts. **Build and run one digit before you print the other three.**

![Inside one case](assembly-inside.svg)

## What changed from the original

The original clock lights the wrong digit. The notches in its frame point at the
middle digit, but the gear sits right behind that spot, so the LED ended up
lower and lights the digit below. v2 fixes this inside the case. The outside
size stays the same.

| | Original | v2 |
|---|---|---|
| Motor and gear | Upper half, gear behind the middle digit | Lower half, gear 2.5 mm below the digit |
| LED | Loose, low in the case | In the centre of a light box, right behind the middle digit |
| Diffuser | Not in the published files | 0.4 mm white layer printed into the strip |
| Homing switch | Glued in the corner | Own holder, same corner |
| Homing bump | Square ends | Ramped ends, same place |
| End stops | None, the strip can fall out | A lip at each end of the strip |
| Driver board | Loose | Two screws, resting on a ledge |
| Wires | No way out through the back | 18 x 13 mm opening |
| Front cover | Touches the strip | 0.3 mm of space |
| Backing | Wooden board | Blue box with the controller inside |

---

## 1. Print

All v2 files are in **millimetres** and already lie the right way for printing.
(The original files in `Models/` are in metres and need scaling by 1000.)

| File | Qty | Colour | Notes |
|---|---:|---|---|
| `case.stl` | 4 | any | Open side up |
| `light_box.stl` | 4 | **white** | White inside reflects the light |
| `strip_upper.stl` | 4 | **black, then white** | 179 mm long. Digits 0 to 4, has the bump and the top stop |
| `strip_lower.stl` | 4 | **black, then white** | 178 mm long. Digits 5 to 9, has the bottom stop |
| `gear.stl` | 4 | any | Print slowly, clean the teeth |
| `cover.stl` | 4 | any | 49.18 mm opening |
| `splice_key.stl` | 4 | any | Joins the strip halves |
| `key_long.stl` | 3 | any | Optional. Joins cases, upper channel |
| `key_short.stl` | 3 | any | Optional. Joins cases, lower channel |
| `front_tray.stl` | 1 | **blue** | The box, 250 x 190 x 17 mm. Prints face down. Needs a 256 mm bed |
| `back_panel.stl` | 1 | any | **5 walls, 60% infill:** it carries the clock |
| `usb_insert.stl` | 1 | blue | 4 walls, 60% infill. Holds the USB-C socket |
| `board_clip.stl` | 6 | any | Hold the boards in the box |

No supports are needed. The front and the back panel are large and flat, so use a
brim and a clean, warm bed. The bed's surface shows on the blue front.

**The strip colour change.** The strips print face down. Start in black and
change to white at **Z = 2.55 mm** (2.6 mm with 0.2 mm layers). The next 0.4 mm
closes the back of every digit and is the diffuser. The rack and the bump above
it come out white too, which you never see. For more light, go thinner, but not
below 0.2 mm.

**Stop stray light.** The light box walls are thin and will glow. Cover the outside
of the four walls around the LED with **one** layer of thin black or aluminium tape
(0.15 mm at most), so the digits above and below stay dark. Leave the back bare: it
sits 0.2 mm in front of the motor, and the left wall passes 0.3 mm from a motor
screw. Keep the inside white.

## 2. Buy, for each digit

| Part | Must fit |
|---|---|
| 28BYJ-48 motor, 5 V | |
| ULN2003 driver board | 35 x 32 mm, holes 30 x 27 mm apart. **Do not print the case yet if your board looks different from the drawing**, see [open issues](open-issues.md#still-open-mechanics). The case has 0.4 mm of room on each side |
| Lever microswitch | 12.8 x 5.8 x 6.5 mm body (D2F or KW10 style). **If the lever ends in a curl, cut the curl off**, see [step 4](#4-solder-first-outside-the-case) |
| One or two WS2812B pixels | Cut from a 60 LEDs/m strip: 10 mm wide, 16.7 mm long. See [step 5](#5-fit-the-case-in-this-order) |
| 74HC595, 100 nF capacitor | On a 21 x 20 mm piece of perfboard |
| 2 x M3 x 8 self-tapping screws | Motor. **The upper left head must be 5.5 mm wide or less**, and up to 7 mm high |
| 2 x M2.5 x 6 self-tapping screws | Light box. Heads 5 mm wide or less, no washers |
| 2 x M3 x 6 self-tapping screws | Driver board |
| 4 x M2.5 x 6 self-tapping screws | Front cover. Longer ones hit the bottom of the hole |
| 2 x M4 x 10 button head screws, 2 x M4 nuts | Case to the blue box. Heads up to 2.2 mm high |

**And once, for the box**

| Part | Must fit |
|---|---|
| USB-C socket for panel mounting | Two screw ears 12 to 18 mm apart, flange up to 27 x 10 x 1.6 mm, body up to 11.4 x 9 mm. It must be rated for 5 V 3 A and have the two 5.1 k CC resistors, or a USB-C charger gives no power |
| USB-C power supply, 5 V 3 A | |
| ESP32-S2 board | 34.3 x 25.4 mm |
| DS3231 module | 38 x 22 x 14 mm |
| Perfboard | 50 x 70 mm, for the level shifter, fuses and resistors in the [wiring guide](v2-esp32s2-rtc.md#parts) |
| 1000 uF capacitor | 10 x 20 mm |
| 2 push buttons | 7 mm thread |
| 10 x M3 x 10 countersunk screws | Back panel. They cut their own thread |
| 6 x M2.5 x 6 self-tapping screws | Board clips |
| 2 x M3 x 8 screws and nuts | USB socket |
| 2 wall screws, 4 mm | Heads up to 9 mm wide, with plugs that suit your wall |
| Cable ties, 3 mm | |

Test every screw in a printed case before you fit the electronics.

---

## 3. Join the strip halves

1. Lay both halves face down on a flat surface, `0` at the top and `9` at the
   bottom, with the pocketed ends together.
2. Push the splice key into the pocket. It must sit **below** the surface,
   by about 0.6 mm.
3. Check with a ruler that the strip is straight. Then glue the key and leave it
   clamped flat.

The finished strip is 357 mm long, with a digit every 30 mm. On its back are the
rack along one edge and the homing bump near the other, next to digit `1`.

**The end stops.** Each end has a lip on the back. If the strip goes 2 mm past `0`
or `9`, the lip lands on the case wall and the strip cannot go further. In normal
use the stops never touch.

![End stops](assembly-end-stops.png)

*Shown in orange here. They print in white, as part of the strip.*

## 4. Solder first, outside the case

It is much easier now than later.

- **Switch lever:** some levers end in a curl that sticks out past the switch body. It
  would hit the case and touch the strip. Cut it off level with the end of the body, and
  file the edge smooth. The straight lever that is left may stand at most 4 mm above
  the body, so bend it slightly inwards if needed.
- **Switch:** one wire on *common* (C), one on *normally open* (NO). About 25 cm.
- **LED:** 5V, GND and DIN on the side marked as input, DOUT on the other. Leave the
  wires long. They go through the holes in the light box before the LED is stuck
  down.
- **Shift register:** solder the 74HC595 and its 100 nF capacitor to the small
  perfboard, with wires for the driver, the supply and the two plugs. Do not use
  tall sockets or plugs here. There is little room in front of the chip.

- **Plugs:** each digit gets two 6-pin plugs outside the case, so you can take it off
  the box again. Test that yours fit through the 18 x 13 mm hole. Give plug A its
  socket on the box side and plug B on the digit side, so they cannot be swapped.

The [v2 wiring guide](v2-esp32s2-rtc.md) shows what connects to what.

## 5. Fit the case, in this order

The order matters: each part blocks the screws of the one before.

![Cut through the middle](assembly-side.svg)

1. **Case to the blue box.** Press two M4 nuts into their pockets on the inside of
   the box. Screw the case on from the front with two M4 x 10 screws. The driver
   board covers these screws later, so this comes first. If you test the first digit
   without the box, you have to take its light box and driver board out again for
   this step.
2. **Homing switch.** Lead its wires through the slot in the holder, up the
   right wall and out of the cable opening. Push the switch into the lower right
   corner: **lever towards you, hinge at the top.** Fix it with a small dab of
   glue, away from the lever.
3. **Motor.** Shaft at the lower left, blue lead block at the upper right. The
   ears sit directly on the two posts. **No washers:** they would push the shaft
   into the strip.
4. **Driver board.** Motor socket to the top. Hold the motor cable out of the way and
   lower the board straight in, between the two brackets. Its upper edge rests on the
   ledge, its lower corners on two posts. Fix the lower corners with two screws. Plug
   in the motor and coil the spare cable beside the board, away from the gear.
5. **Light box.** Fit the LED first (see below), then the shift register board on
   the shelf. Lower the box in, beside the upper left motor screw, and fix it with
   its two screws. The motor plug sits behind the window in the shelf. If the box
   does not sit flat, check that the motor is fully down on its posts.
6. **Wires.** Lead everything out of the cable opening. Nothing may stick out in
   front of the light box, because the strip runs there.

**One LED or two?** The light box takes both, and lines on its floor show where
they go. The pixels lie across the box.

| | One LED | Two LEDs |
|---|---|---|
| Position | In the exact centre | 5.5 mm above and below the centre |
| Brightest to dimmest spot (rough simulation, without the white layer) | 3.7 to 1 | 2.0 to 1 |
| Wires | In and out through the two middle holes | In at the upper left, out at the lower right, with a short jumper between the pixels |

Start with one if you like. If the middle of the digit looks too bright, change to
two. All four digits need the same number. For two, set `PIXELS_PER_DIGIT = 2` in
[`config.h`](../StepperClockESP32/config.h).

Thread and solder the wires **before** you stick the pixel down: it has only
0.2 mm of room at each end. Hold the shift register board with two small dabs of glue: nothing else keeps it on
the shelf. Outside the box, keep the wires low and close to the
wall, because the rack passes on the left.

**Leave the gear off for now.** The motor can hardly be turned from its shaft, so
the next two tests only work without the gear.

![All parts, exploded](assembly-exploded.png)

## 6. Check the switch by hand

![How the homing switch works](assembly-homing.svg)

Do this before the motor ever runs, with the gear still off.

1. Lay the strip into the case from the front: digits towards you, `0` at the
   top, rack on the left. Hold it flat against the case.
2. Slide it slowly down until `0` is in the centre.
3. The switch must **click about 3 mm before** `0` is centred, and stay pressed.
4. Slide the strip up to `1`. The switch must click open again, and the lever
   must not touch the strip.

| Problem | Fix |
|---|---|
| No click, or only at the very end | Bend the lever slightly outwards. If you use a shim, 0.2 mm at most: at the end stop the lever has as little as 0.15 mm left |
| The lever rubs on the strip | Bend the lever slightly inwards. Its top may stand at most 4 mm above the switch body |
| The bump catches on the lever | Check that the hinge is at the top. File the bump's ramp smooth |

Then slide the strip a little past `0`, and later past `9`. Both times the end stop
must land on the case about 2 mm further on.

> [!WARNING]
> If the switch does not work, the motor pushes the strip against the end stop and
> stalls there. The stop is meant to keep the strip from falling, but it has only
> been checked by calculation. For the first powered run, hold your hand under the
> strip and be ready to switch off.

## 7. Full-travel test, then the gear

1. Screw on the cover, just tight enough to hold. Press it against the case while
   you turn the screws, because they also bite into the cover. The strip must slide freely
   by hand from `0` to `9` and back, also where the two halves meet. If it rubs,
   find the spot and sand it.
2. Take off the cover and the strip.
3. **Gear.** Press it onto the motor shaft until it is flush with the tip.
   Support the motor from behind if you can, and do not twist the shaft.
4. Lay the strip back in, about at digit `5`, so that its teeth fall into the
   gear. Do not press it in: shift it up or down a little until it drops.
5. Screw the cover back on.

Leave the strip near the middle of its travel before the first powered run.

## 8. The blue box

![The whole clock](assembly-clock.svg)

The box is the backplate of the clock. The four cases sit on its front, 55 mm from
middle to middle, so there are 3 mm between them. The box sets their places, so the
joining keys are optional. If you use them, push them in while you put the cases on.

### Fit the parts

![Inside the blue box](assembly-box.svg)

1. **USB socket.** Lay its flange into the shallow pocket of the insert, and fix its
   ears with two M3 x 8 screws and nuts. Slide the insert into the bottom edge from
   behind.
2. **Buttons.** Seen from the front, both are on the right of the bottom edge. The
   inner one switches between time and temperature, the outer one starts
   the Wi-Fi setup.
3. **Boards.** Lay each board on its four corner pads. Turn two clips over its edges
   and fix them with M2.5 x 6 screws. No metal may touch the boards.
4. **Capacitor.** Lay it between its two ribs. Mind the polarity.
5. **Wires.** Each digit's cable comes through the hole behind its case. Tie the USB
   lead and the digit cables to the four loops, and keep the upper part of the box
   free: the wall screws hook in there.
6. **Back panel.** Do this last, with ten M3 x 10 screws. Their heads must lie
   flush. The window in the panel belongs over the coin cell.

The [v2 wiring guide](v2-esp32s2-rtc.md) shows the connections. The level shifter,
the fuses and the resistors go on the perfboard.

> [!NOTE]
> The USB-C socket on the box only brings in power. You set the time over Wi-Fi. Only new
> firmware needs the controller's own USB socket, with the back panel off. **Unplug
> the power first:** never connect both at once.

### Hang it on the wall

1. Fit two wall screws level with each other, **160 mm apart**. They end up 21 mm
   below the top edge of the box, or 74 mm above the middle of the digits.
2. Leave the underside of each head **5.5 to 6 mm off the wall**.
3. Keep the wall clear for 314 mm above and below the middle of the digits.
4. Hold the box about 11 mm to the left of its final place, and put it over both
   heads. **Slide it 11 mm to the right, then let it down 3.5 mm.**
5. Lift it gently. It should rise about 4 mm and then stop. If it comes off, the
   screws are not in the hooks.
6. Plug in the USB cable. The hooks are meant to keep the box on the wall when you
   push the plug in from below.

To take it off, unplug it, lift it 4 mm, slide it to the left and pull it away.

> [!WARNING]
> The clock weighs roughly 1.5 kg. Use plugs and screws that suit your wall, and do
> not pull at the bottom edge: that puts about nine times the force on the screws.
> The strength was only calculated, never tested. Have someone with experience check
> it before you hang it where it could fall on somebody.

---

## Reference

Millimetres. Origin in the centre of the window: x right, y up, z towards you.

| Quantity | Value |
|---|---|
| Case, outside | 52 x 77 x 36.25 |
| Displayed digit | centre (0, 0), 20.8 tall |
| LED centre | one: (0, 0). Two: (0, 5.5) and (0, -5.5) |
| Light box, inside | 17.0 wide, 21.6 tall |
| Motor shaft | (-5.65, -23.06) |
| Motor posts | (-12.37, -5.03) and (12.38, -29.78), 35.0 apart |
| Gear | 12 teeth, 20.6 diameter, top edge at y -12.8 |
| Rack pitch | 4.6143, so 55.37 of travel per motor turn |
| Digit pitch | 30.00, also across the joint |
| Switch body | x 16.6 to 22.4, y -34.9 to -22.1 |
| Bump on the strip | 12 long flat, 3 high, 5 ramp below, 3 ramp above |
| Switch clicks | 3.3 before digit 0 is centred |
| White layer | 0.4 |
| Travel 0 to 9 | 270 |
| End stops | 2.0 past digit 0 and 2.0 past digit 9 |
| Blue box, outside | 250 x 190 x 17 |
| Digits on the box | 55.00 apart, 3.0 between the cases |
| Wall screws | (-80, 74) and (80, 74) from the middle of the box |

Smallest gaps in the 3D model over the full travel:

| Between | Gap |
|---|---|
| Strip and case | 0.25 |
| Strip and cover | 0.30 |
| Strip and light box | 0.55 |
| Strip and switch body | 0.95 |
| Gear and light box | 0.78 |
| Gear teeth and rack | 0.10 per side |
| Motor and light box | 0.20 |
| Upper left motor screw and light box | 0.32 |

The gear teeth are the tightest fit. If the strip runs stiffly, clean or lightly
sand the teeth first.

The switch heights are typical values for this type, not from a data sheet for
one model. That is why step 6 tests it by hand.
