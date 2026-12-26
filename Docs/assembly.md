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
| Diffuser | Not in the published files | 0.4 mm white layer glued to the back of the strip |
| Homing switch | Glued in the corner | Own holder, same corner |
| Homing bump | Square ends | Ramped ends, same place |
| End stops | None, the strip can fall out | A lip at each end of the strip |
| Driver board | Loose | Two screws, resting on two blocks |
| Wires | No way out through the back | 18 x 13 mm opening |
| Front cover | Touches the strip | 0.3 mm of space |
| Backing | Wooden board | Blue box with the controller inside |
| Joining the cases | Keys through holes in the sides | Each case is screwed to the blue box, sides closed |

---

## 1. Print

All v2 files are in **millimetres** and already lie the right way for printing.
(The original files in `Models/` are in metres and need scaling by 1000.)

| File | Qty | Colour | Notes |
|---|---:|---|---|
| `case.stl` | 4 | any | Open side up |
| `light_box.stl` | 4 | **white** | White inside reflects the light |
| `led_cap.stl` | 4 | **black** | Covers the four red lights on the driver board. Solid walls |
| `strip_upper_black.stl` | 4 | **black** | 179 mm long, digits 0 to 4 |
| `strip_upper_white.stl` | 4 | **white** | Its back, with the bump and the top stop |
| `strip_lower_black.stl` | 4 | **black** | 178 mm long, digits 5 to 9 |
| `strip_lower_white.stl` | 4 | **white** | Its back, with the bottom stop |
| `gear.stl` | 4 | any | Print slowly, clean the teeth |
| `cover.stl` | 4 | any | 49.18 mm opening |
| `splice_key.stl` | 4 | any | Joins the strip halves |
| `front_tray.stl` | 1 | **blue** | The box, 250 x 190 x 17 mm. **5 walls, 60% infill:** the digits hang on it. Prints face down. Needs a 256 mm bed |
| `back_panel.stl` | 1 | any | **5 walls, 60% infill:** it carries the clock |
| `usb_insert.stl` | 1 | blue | 4 walls, 60% infill. Holds the USB-C board |
| `board_bar_74hc595.stl` | 4 | any | Hold the shift register boards. Click on, no screws |
| `board_bar_controller.stl` | 1 | any | Holds the ESP32-S3-Zero |
| `board_clip.stl` | 4 | any | Hold the perfboard and the clock module |
| `screw_spacer_m3x16.stl` | 0 to 8 | any | One for each M3 x 16 screw. Not needed with M3 x 12 |

No supports are needed. The front and the back panel are large and flat, so use a
brim and a clean, warm bed. The bed's surface shows on the blue front.

**The strip layers.** Each half of the strip is a black front and a white back, which
you glue together in [step 3](#3-glue-the-strips). Print all four in 0.2 mm layers.

- **Black:** front face down. The bars inside the digits are only 0.6 to 0.9 mm wide, so
  take the print off the bed gently.
- **White:** flat side down. The sheet is only 0.4 mm thick. It closes the back of every
  digit and is the diffuser. Let the bed cool before you peel it off.

The older strips in one piece, with a colour change, are in
[`Models/v2/backup/`](../Models/v2/backup/). They still fit. Change them to white at
**Z = 2.55 mm** (2.6 mm with 0.2 mm layers), and skip the gluing of the layers.

**Stop stray light.** The light box is white and its walls are only 1.2 mm thick, so they
will probably glow and could faintly light the digits above and below. Put **one** layer
of thin black or aluminium tape (0.15 mm at most) on the outside:

| Place | Tape |
|---|---|
| The four walls around the LED | Yes |
| The two right-hand wire holes you do not use | Yes, tape over them |
| The wire holes you use | No |
| The back, behind the LED | No, it sits 0.2 mm in front of the motor |
| The inside | No, keep it white |

The left wall passes 0.27 mm from a motor screw, so the tape just fits. If it rubs,
leave that spot bare.

## 2. Buy, for each digit

| Part | Must fit |
|---|---|
| 28BYJ-48 motor, 5 V | |
| ULN2003 driver board | 35 x 32 mm, holes 29.4 to 30 mm apart the long way. Made for the common green board with the motor socket beside the chip. The case has 0.4 mm of room on each side |
| Lever microswitch | KW10 type, body 12.5 to 13.1 x 5.2 to 5.9 x 6.25 to 6.6 mm, pins 5.08 mm apart. **The lever must be cut shorter**, see [step 4](#4-solder-first-outside-the-case) |
| One or two WS2812B pixels | Cut from a 60 LEDs/m strip: 10 mm wide, 16.7 mm long. See [step 5](#5-fit-the-case-in-this-order) |
| A 5-pin and a 4-pin plug with sockets | The wires leave through a gap of about 18 x 3 mm, so fit the housings of the plugs afterwards |
| 2 x M3 x 6 self-tapping screws | Motor. **The upper left head must be 5.2 mm wide or less** |
| 4 x M2.6 x 6 self-tapping screws | Two for the light box, two for the driver board. Heads 5 mm wide or less, no washers |
| 4 x M2.3 x 8 self-tapping screws | Front cover. Heads up to 4.5 mm wide |
| 2 x M3 brass inserts, 4.2 mm wide, 4 mm long | Pressed into the back wall of the case with a soldering iron |
| 2 x M3 x 12 cap screws, or M3 x 16 with a printed spacer | Case to the blue box, from inside the box |

**And once, for the box**

| Part | Must fit |
|---|---|
| USB-C power board | 12.3 to 12.9 x 9.4 to 10.5 mm, 4.2 mm thick with its socket, set to 5 V (all four pads open). **Measure 5 V at its output before you connect anything** |
| USB-C cable | Plug body up to 14 x 8 mm, or it does not fit the recess |
| USB-C power supply, 5 V 3 A | |
| Waveshare ESP32-S3-Zero | 23.5 x 18 mm, without pin headers |
| 4 x 74HC595 boards | 31.3 x 26 mm, without pin headers |
| DS3231 module | 38 x 22 x 14 mm |
| Perfboard | 50 x 70 mm, for the level shifter, fuses and resistors in the [wiring guide](v2-esp32s3-rtc.md#parts) |
| 1000 uF capacitor | 10 x 20 mm |
| 2 push buttons | 7 mm thread |
| 10 x M2.6 x 8 self-tapping screws | Back panel. Heads up to 5.2 mm wide and 2 mm high |
| 4 x M2.6 x 6 self-tapping screws | Board clips. Not longer |
| 2 wall screws, 4 mm | Heads up to 9 mm wide, with plugs that suit your wall |
| Cable ties, 3 mm | |

Test every screw in a printed case before you fit the electronics.

---

## 3. Glue the strips

![The two layers of the upper half, seen from behind](assembly-strip-layers.png)

**First the layers.** Glue each half by itself.

1. Cut 12 pins of about 20 mm from 1.75 mm filament, as straight as you can.
2. Lay the black layer face down on a flat board. The six guide holes are now on top.
3. **Try it dry.** Put a pin in every hole and lower the white layer over them, rack up.
   If the holes do not match, it is the wrong white layer, or it is turned round.
4. Take the white layer off. Spread a **very thin** film of slow epoxy on the black, and
   stay 1 mm away from the digits and the holes. Superglue sets too fast to line up the
   layers.
5. Lower the white layer over the pins. Cover it with baking paper and press it flat,
   with an even weight beside the pins and the rack. The glue may be 0.2 mm thick at most.
6. When it has set, pull out the pins, or cut them level. **Nothing may stick out behind
   the strip.** It passes the case with only 0.3 mm of space.

**Then the halves.**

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

*Shown in orange here. They print in white, as part of the white layer.*

## 4. Solder first, outside the case

It is much easier now than later.

- **Brass inserts:** press the two inserts into the two round holes on the inside of the
  back wall, before anything else goes in. Set the soldering iron to about 220 °C for PLA,
  hold it straight, and push slowly until the insert is level with the plastic. The holes
  are 30 mm deep in the case and 5 mm from the side wall, so use a slim iron.
- **Switch lever:** cut the lever **9 mm from the hinged end of the body**. That is about
  4 mm short of the other end, and the curl goes with it. File the edge smooth. Left at
  full length, it would rub on the strip.
- **Switch:** one wire on *common* (C), one on *normally open* (NO). About 25 cm.
- **LED:** 5V, DIN and GND on the side marked as input, DOUT on the other. Leave the
  wires long. Each wire has its own hole in the light box, and goes through it before you
  solder it. See [the LED](#the-led-and-its-wires) in step 5.
- **Driver board:** solder long wires to IN1, IN2, IN3, IN4, + and −, close to the
  board. Push-on jumper wires are too tall for the case. Read + and − on the board
  itself, and leave the small jumper on. Also solder three tails of about 12 cm to the
  supply pins: one red to +, two black to −.
- **Plugs:** each digit has a 5-pin and a 4-pin plug outside the case, so you can take it
  off the box again. Fit their housings only after the wires are out of the case.

The [v2 wiring guide](v2-esp32s3-rtc.md) shows what connects to what.

## 5. Fit the case, in this order

The order matters: each part blocks the screws of the one before. The finished digit goes
onto the blue box last, from inside the box.

![Cut through the middle](assembly-side.svg)

1. **Homing switch.** Lead its wires through the slot in the holder, up the
   right wall and out of the cable opening. Push the switch into the lower right
   corner, against the outer and the lower wall: **lever towards you, hinge at the top.**
   Its front must be **level with the printed finger beside it**. If it sits lower, put
   thin card under it. Do not glue it yet: first do the test in
   [step 6](#6-check-the-switch-by-hand).
2. **Motor.** Shaft at the lower left, blue lead block at the upper right. The
   ears sit directly on the two posts. **No washers:** they would push the shaft
   into the strip.
3. **Driver board.** Motor socket at the top right, IN1 to IN4 on the left. Lead its six
   long wires out through the cable opening first. Lower the board straight in, between
   the two brackets. Its upper corners rest on two blocks, its lower corners on two
   posts. Fix the lower corners with two M2.6 x 6 screws, only finger-tight. Plug in the motor and coil the spare cable beside the board, away
   from the gear.
4. **Join the tails.** Fit the LED into the light box first (see [below](#the-led-and-its-wires)). Then solder the
   red tail to the LED's 5V, one black tail to its GND, and the other black tail to *C* of
   the switch. Cover each joint with heat-shrink tube.
5. **Cap for the red lights.** Keep the case on its back. Set the black cap over the four
   lights of the driver board. It fits either way round. Its two long sides must stand on
   bare board, not on solder or parts: file them a little if needed. Lead the motor cable
   to the left of it. The light box holds it in place. If it rattles later, fix its right
   side to the board with a bit of black tape.
6. **Light box.** Lower it in, beside the upper left motor screw, and fix it with its two
   screws. Keep the motor's wires behind the bar across its front, and keep the LED's
   wires in front of the head of the motor screw, not beside it. If the box does not
   sit flat, check the cap, and that the motor is fully down on its posts.
7. **Wires.** Nine wires leave through the gap below the driver board: +5 V, GND, HOME
   (*NO* of the switch), LED IN, LED OUT, and IN1 to IN4. Nothing may stick out in front
   of the light box, because the strip runs there. Now fit the plugs.

![The cap for the red lights](assembly-led-cap.png)

### The LED and its wires

![The three wire holes on each side of the light box](assembly-light-box.png)

There are three holes on each side, in line with the pads of the LED. The input side, with
DIN, goes on the left.

| | Left holes | Right holes |
|---|---|---|
| One LED | 5V, DIN and GND, one wire each | DOUT through the middle hole |
| Two LEDs | 5V, DIN and GND of the upper LED | DOUT of the lower LED through the lowest hole |

The 5V and GND pads on the right stay empty. **Go by the letters on your strip:** some have
5V on top, others GND. With two LEDs, join 5V to 5V, GND to GND, and the upper DOUT to the
lower DIN inside the box.

**One LED or two?** The light box takes both, and lines on its floor show where
they go. The pixels lie across the box.

| | One LED | Two LEDs |
|---|---|---|
| Position | In the exact centre | 5.5 mm above and below the centre |
| Brightest to dimmest spot (rough simulation, without the white layer) | 3.7 to 1 | 2.0 to 1 |

Start with one if you like. If the middle of the digit looks too bright, change to
two. All four digits need the same number. For two, set `PIXELS_PER_DIGIT = 2` in
[`config.h`](../StepperClockESP32/config.h).

Thread and solder the wires **before** you stick the pixel down: it has only
0.2 mm of room at each end. Outside the box, keep the wires low and
close to the wall, because the rack passes on the left.

**Leave the gear off for now.** The motor can hardly be turned from its shaft, so
the next two tests only work without the gear.

![All parts, exploded](assembly-exploded.png)

## 6. Check the switch by hand

![How the homing switch works](assembly-homing.svg)

Do this before the motor ever runs, with the gear still off.

1. Lay the strip into the case from the front: digits towards you, `0` at the
   top, rack on the left. Hold it flat against the case.
2. Slide it slowly down until `0` is in the centre.
3. The switch must **click 3 to 6 mm before** `0` is centred, about 4 mm is ideal, and
   stay pressed.
4. Slide the strip up to `1`. The switch must click open again, and the lever
   must not touch the strip.

| Problem | Fix |
|---|---|
| No click, or less than 3 mm before `0` | Put thin card under the switch, until its front is level with the finger. If that is not enough, bend the lever slightly outwards |
| Click more than 6 mm before `0` | Bend the lever slightly inwards |
| The lever rubs on the strip | Check that it is cut 9 mm from the hinged end. Then bend it slightly inwards |
| The bump catches on the lever | Check that the hinge is at the top. File the bump's ramp smooth |

When the click is right, fix the switch with a small dab of glue, away from the lever.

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
middle to middle, so there are 3 mm between them. The box holds them in place, so the
cases have no holes in their sides and need no joining keys.

### Mount the digits

Do this before the boards go in, or later with the back panel off. The digits stay
complete.

1. Lead the nine wires of the digit through its hole in the box. Hold the digit flat on
   the front, with the two inserts over the two screw holes.
2. From inside the box, put in two **M3 x 12** screws. With **M3 x 16** screws, put a
   printed spacer under each head. **Never use M3 x 16 without the spacer, or a longer
   screw:** it would hit the driver board.
3. Tighten them until they are snug, not more. Then fit the plugs to the wires.

![The insert and the screw hole in the case](assembly-inserts.png)

### Fit the parts

![Inside the blue box](assembly-box.svg)

![The same in the 3D model](assembly-box-3d.png)

Solder the wires to all small boards first, and load the firmware once over USB. Left
and right are meant as you see them from behind, as in the drawing.

1. **USB-C board.** Solder two thick wires (20 AWG) to + and −. Tilt the board into the
   insert with the socket facing out, then slide the insert into the bottom edge from
   behind. The block on the back panel keeps it there.
2. **Buttons.** Seen from the front, both are on the right of the bottom edge. The
   inner one switches between time and temperature, the outer one starts
   the Wi-Fi setup.
3. **Shift register boards.** One above each cable hole, text upright, `SER_IN` on the
   left. Push the lower edge under the two lips. Drop a plastic bar over the two studs
   above the board and slide it sideways until it clicks. To take it off, push the
   small finger aside. Digit 1 is on the **right** when you look from behind.
4. **Controller.** USB socket towards the middle of the box. Push the other end under
   its lip, then slide the bar over the back of the USB socket until it clicks. If
   the board rattles, put a bit of foam tape under it. The bar covers the BOOT button
   and the first solder holes, so solder those wires first.
5. **Perfboard and clock module.** Lay each on its corner pads. Turn two clips over its
   edges and fix them with M2.6 x 6 screws. No metal may touch the boards. Parts on the
   perfboard may be at most 7 mm high, so lay the fuses flat.
6. **Capacitor.** Lay it between its two ribs. Mind the polarity.
7. **Wires.** Each digit's cable comes through the hole behind its case. Tie the USB
   lead and the digit cables to the four loops, and keep the upper part of the box
   free: the wall screws hook in there.
8. **Back panel.** Do this last, with ten M2.6 x 8 screws. Their heads must not stick
   out of the panel. The window in the panel belongs over the coin cell.

The [v2 wiring guide](v2-esp32s3-rtc.md) shows the connections. The level shifter,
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
| LED centre | one: (0.2, 0). Two: (0.2, 5.5) and (0.2, -5.5) |
| Wire holes in the light box | 2.0 wide, at y 3, 0 and -3 on both sides |
| Cap for the red lights | 8.0 x 21.7 x 11.0 |
| Light box, inside | 17.0 wide, 21.6 tall |
| Motor shaft | (-5.65, -23.06) |
| Motor posts | (-12.37, -5.03) and (12.38, -29.78), 35.0 apart |
| Gear | 12 teeth, 20.6 diameter, top edge at y -12.8 |
| Rack pitch | 4.6143, so 55.37 of travel per motor turn |
| Digit pitch | 30.00, also across the joint |
| Switch pocket | 6.0 x 13.3, front of the switch at z 10.22 |
| Bump on the strip | 12 long flat, 3 high, 5 ramp below, 3 ramp above |
| Switch clicks | about 4.2 before digit 0 is centred |
| Driver board screws | (-15, 4.7) and (15, 4.7), M2.6 |
| Strip | black 2.4, glue up to 0.2, white 0.4 |
| Guide holes | 2.0 wide, 6 in each half, 1.4 deep in the black |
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
| Upper left motor screw and light box | 0.27 |
| Cap for the red lights and light box | 0.40 |

The gear teeth are the tightest fit. If the strip runs stiffly, clean or lightly
sand the teeth first.

The switch was measured from photos, and its click point is estimated from a similar
switch. That is why step 6 tests it by hand.
