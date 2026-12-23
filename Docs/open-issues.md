# Open issues

The mechanism works. The parts that move — motor, pinion, rack, strip, front
plate — fit each other and have been measured, assembled as solids and run
through their travel. What follows is everything still unresolved, in the order
it will bite you.

Each item says what was measured, why it matters, and what to do. All
coordinates are in millimetres from the centre of a body, the frame the STLs
use: **+X** right looking into the open front, **+Y** up, **+Z** towards you.

---

## 1. The digit does not sit in the middle of the window

**This is the one a builder cannot discover without taking the clock apart.**

The pinion is directly behind the window. It occupies **y +1.49 to +22.06** at
Z 10.808–13.819, and the strip's back face is at Z 13.920 — **0.101 mm** in
front of it. So the pinion sits in the upper half of the opening with nothing
between it and the strip.

If you home an axis so the digit lands in the centre of the window, **the
pinion shadows the top 8.76 mm of it — 43% of the glyph.**

The digit has to live in the band between the pinion's lowest point and the
bottom of the window:

| | |
|---|---|
| Pinion lowest point | y **+1.49** |
| Window bottom (`Bracket2` / `plateCover`) | y **−24.59** |
| Usable band | **26.08 mm** |
| Digit centre | **y −11.55** |
| Margin above and below a 20.5 mm glyph | 2.79 mm |

**Fix.** Set `HOME_OFFSET` per axis so each digit lands centred on **y = −11.55**,
not centred in the window. At 0.013567 mm per half-step that is **73.7
half-steps per millimetre**, so the offsets are worth about 850 half-steps of
strip travel from a switch at the top of the cavity.

The values in the firmware — `{160, 240, 240, 80}` — are inherited from v1 and
amount to only 2.17, 3.26, 3.26 and 1.09 mm of strip. They have never been
checked against a built clock, and they cannot be right until the switch
position is fixed, because they are measured from it. **Treat them as
placeholders.**

This is also why the window wants to be the full 49.18 mm tall. A 39 mm window
would leave the digit only 0.49 mm of room in that band.

---

## 2. The homing switch has nowhere to mount and nothing to press

The firmware drives every axis against a microswitch at power-on and calls that
position zero. The case provides **no boss, clip or pocket for one**, and the
strip is a flat plate with a rack rib — **it has no tab, bump or flag to press a
switch with**.

### Where the switch can go

At the home position (digit 0 showing) the strip's **top end sits at y = +27.95**,
which is inside the cavity — so the end itself can be used as the trigger.

What is free at that height:

| | |
|---|---|
| Motor can at y = +28 | x ±9.18 |
| Free to the right | x **+9.18 to +22.52** (13.3 mm) |
| Free to the left | blocked by the ⌀6 post at (−12.474, +29.851) |
| Depth at x = +15 | Z 10.00 to 13.92 free (3.92 mm), and everything behind Z 8.00 down to the floor at −16.03 |

The pinion ends at x +4.63 and the rack at x −13.23, so **x ≈ +15 is clear of
both**.

### The catch

A lever sitting at y = +28 is held down by the **face** of the strip for almost
the whole of travel and only releases as the strip's end passes it near digit 0.
That is 270 mm of rubbing every time the clock runs, which means friction, wear
and a lever that will eventually take a set.

### Fixes, best first

1. **An optical interrupter** straddling the strip's edge at x ≈ +22, y ≈ +28.
   No contact, no wear, no trigger feature needed on the strip. This is the
   cleanest answer and it costs the same as a microswitch.
2. **A printed flag glued to the back of the strip** at x ≈ +15, tripping a
   switch mounted below it. The flag may protrude up to **3.92 mm** from the
   strip's back face before it fouls the diffuser; **2.9 mm leaves 1.0 mm of
   clearance** over it. Pick the flag's position on the strip and you choose
   where home is.
3. **A lever on the strip's end**, angled so it rides the edge rather than the
   face. Simplest to build, worst for wear.

### Mounting it

The post at **(−12.474, +29.851)** is at the right height for all of this, and
the motor already needs a **2 mm shim** under each ear. Make the shim and the
switch bracket one printed part: it sits between the ear and the post, takes the
motor screw, and carries an arm up to the switch. At x ≈ −12.5 the arm can rise
to Z 13.9 without touching the strip, because the rack stops at x −13.23.

---

## 3. The LED has no mount, and only one position works

The WS2812B has to sit behind the diffuser and inside the digit's area.

| | |
|---|---|
| Diffuser | Z **8.00 to 10.00**, spanning the cavity |
| Depth behind it | **24 mm**, down to the floor at Z −16.03 |
| Throw, floor to diffuser | 24 mm for a 20.5 mm digit → needs ±23° |
| A WS2812B | roughly 120° total, so it covers it with room to spare |

**Fix.** Mount the pixel on the cavity floor at **(0, −11.55)**, facing forward,
centred under the digit rather than under the window. The case has no boss for
it, so it needs glue or a printed carrier — the same insert that carries the
switch could carry it.

Do not mount it higher up the cavity: above y ≈ +3.4 the motor can is in the
way, and anything in front of Z 8.00 fouls the diffuser.

---

## 4. There is no route for wiring between the cases

Each axis needs **five wires to the motor, three to the pixel and two to the
switch — ten per case, forty across the clock.** They all have to reach the
electronics.

Two problems:

- **The rear pocket does not go through.** It stops 0.401 mm short of the
  outside. Cut or drill that skin open before you fit anything.
- **The only side-to-side route is the two 7 × 5 key channels at y = ±28**, and
  those are full of `connectorLarge` keys holding the cases together. You cannot
  use them for both.

**Fix.** Take every case's loom straight out of the back through its own opened
rear pocket, and run it on the backing board. Do not try to daisy-chain the
pixels through the key channels.

---

## 5. Nothing in the design accounts for the electronics

There is no board, no mount and no space allocated. Four ULN2003 boards are
about 35 × 32 each; add four 74HC595s, the MCU, the DS3231 and a 5 V supply and
you need roughly 150 × 100 mm of board area. **None of it fits in the cases** —
the cavity is taken by the motor, the diffuser and the pixel.

It also cannot go directly behind the cases, because that is where the strips
are: they sweep a **620 mm tall by 208 mm wide** envelope.

**Fix.** Put the electronics on the **back face** of the backing board and run
the strips in slots on the front. Budget **1.6 A at 5 V** — four motors at about
200 mA each, four pixels at full white, and the logic.

---

## 6. The strip is unsupported for most of its length

At digit 0 the strip hangs **287 mm below the case**; at digit 9 it stands
**262 mm above** it. That is a 44.5 × 5.95 mm PLA plate cantilevered nearly 300
mm with only the pinion and the front plate holding it.

It will sag under its own weight, and a sagging strip pulls the rack out of
mesh and can buckle when the motor pushes it back up.

**Fix.** Run a guide channel for each strip the full 620 mm of its sweep, front
and back, on whatever you mount the clock to. The README's note on the backing
board covers the panel; this is the part that actually needs engineering.

---

## 7. Smaller things, already documented

These are covered in the [assembly guide](assembly.md) but belong on the list:

- **Shaft engagement.** Bolted straight to the posts, only 0.93 mm of the
  3.011 mm pinion is on the shaft. 2 mm of washer under each ear takes it to
  2.93; 2.19 mm is the most that fits.
- **The front plate lands on the strip.** 0.009 mm of overlap — no designed
  clearance at all. Expect to sand.
- **The splice key sits 0.91 mm proud** as published and must be pressed home.
- **Digits 5–9 sit 0.25 mm low.** Digit 4 and digit 5 are 30.25 mm apart across
  the joint rather than 30.00, and it cannot be taken out without re-cutting the
  pocket.
- **The web between each screw hole and the plate edge is 0.769 mm**, set by the
  case's own bore positions. It passes a 0.7 mm minimum, but only just.

---

## What this list is not

Everything here comes from measuring the published meshes and assembling them as
solids. **Nothing has been built.** The figures are facts about the files; they
are not facts about a printed clock, and several of the clearances are smaller
than a typical printer's tolerance. Check them against your own prints, and have
someone qualified look over the electrical side before it is left running
unattended.
