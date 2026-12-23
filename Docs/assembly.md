# Assembling the clock (v2)

This guide builds one digit from start to finish, then joins four of them. It
uses the v2 parts in [`Models/v2/`](../Models/v2/).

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
| `key_long.stl` | 3 | any | Joins cases, upper channel |
| `key_short.stl` | 3 | any | Joins cases, lower channel |

No supports are needed.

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
| ULN2003 driver board | 35 x 32 mm, holes 30 x 27 mm apart. **Measure yours first**, they vary |
| Lever microswitch | 12.8 x 5.8 x 6.5 mm body (D2F or KW10 style) |
| One or two WS2812B pixels | Cut from a 60 LEDs/m strip: 10 mm wide, 16.7 mm long. See [step 5](#5-fit-the-case-in-this-order) |
| 74HC595, 100 nF capacitor | On a 21 x 20 mm piece of perfboard |
| 2 x M3 x 8 self-tapping screws | Motor. **The upper left head must be 5.5 mm wide or less**, and up to 7 mm high |
| 2 x M3 x 6 self-tapping screws, with thin washers | Light box. Without a washer they touch the bottom of the hole |
| 2 x M2.5 x 6 self-tapping screws | Driver board |
| 4 x M2.5 x 6 self-tapping screws | Front cover. Longer ones hit the bottom of the hole |
| 2 wood screws, up to 4.5 mm | Case to the backing board |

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

- **Switch:** one wire on *common* (C), one on *normally open* (NO). About 25 cm.
- **LED:** 5V, GND and DIN on the side marked as input, DOUT on the other. Leave the
  wires long. They go through the holes in the light box before the LED is stuck
  down.
- **Shift register:** solder the 74HC595 and its 100 nF capacitor to the small
  perfboard, with wires for the driver, the supply and the chain. Do not use
  tall sockets or plugs here. There is little room in front of the chip.

The [v2 wiring guide](v2-esp32s2-rtc.md) shows what connects to what.

## 5. Fit the case, in this order

The order matters: each part blocks the screws of the one before.

![Cut through the middle](assembly-side.svg)

1. **Case to the board.** Drill a hole of about 20 mm in the backing board
   behind the cable opening. Screw the case on through its two 5 mm holes. The
   driver board covers these screws later.
2. **Homing switch.** Lead its wires through the slot in the holder, up the
   right wall and out of the cable opening. Push the switch into the lower right
   corner: **lever towards you, hinge at the top.** Fix it with a small dab of
   glue, away from the lever.
3. **Motor.** Shaft at the lower left, blue lead block at the upper right. The
   ears sit directly on the two posts. **No washers:** they would push the shaft
   into the strip.
4. **Driver board.** The motor socket goes to the top. The board does not go
   straight in, because the two light box brackets are in the way. Tilt it steeply,
   slide its upper edge in under the brackets, then swing the lower edge down until
   the board rests on the ledge and the two posts. Fix the lower edge with two
   screws. Do not force it: there is very little room while it swings. Plug in the
   motor and coil the spare cable beside the board, away from the gear.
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
two. All four digits need the same number, and the firmware has to be told.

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

## 8. Join the four digits

![The whole clock](assembly-clock.svg)

- The cases join through the channels in their side walls: **long key above,
  short key below.** A long key does not fit below, because the motor is there.
- Joined tightly, the four cases are 208 mm wide. The keys also allow a small
  gap, as in the original photos.
- The strips reach **314 mm above and below** the centre. Keep that area free.
- The strips run about 29 mm in front of the backing board, so the board needs
  **no slots**, and the electronics can sit on its back.
- Put the controller (ESP32-S2, clock module, level shifter) on the back of the
  board, near the cable holes.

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
