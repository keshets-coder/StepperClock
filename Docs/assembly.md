# Assembling the printed parts

This is the build guide the original project never had. Every dimension in it
was measured off the meshes in `Models/`, so it describes the files as they are
published rather than how they were meant to be — and in one place those two
things differ. That place is [flagged below](#the-one-thing-that-does-not-add-up);
read it before you print four of anything.

The clock is four identical axes. Each one is a box with a stepper in it, a
toothed strip 350 mm long carrying the digits 0 to 9, and a plate on the front
that holds the strip against the box and shows one digit through a window.

---

## The three drawings

| | |
|---|---|
| **[One digit axis, back to front](assembly-stack.svg)** | What goes where through the depth of one box, and where each part lands. |
| **[Inside one Body](assembly-body-map.svg)** | A dimensioned map of the inside of a box: every hole, post and slot. |
| **[The whole clock](assembly-layout.svg)** | All four axes to scale, plus where the electronics mount. |

![One digit axis, back to front](assembly-stack.svg)

---

## What to print

Quantities are for one clock. Sizes are the printed size — **the STLs are
exported in metres, so scale every one of them by 1000 on import**, as the
README says.

| File | Qty | Printed size (mm) | Notes |
|---|---:|---|---|
| `Body.stl` | 4 | 52 × 77 × 36 | Open-fronted shell, 3 mm walls |
| `Plate1.stl` | 4 | 44.5 × 175 × 5.95 | Upper strip half, digits **0–4** |
| `Plate2.stl` | 4 | 44.5 × 175 × 5.95 | Lower strip half, digits **5–9** |
| `PlateConnector.stl` | 4 | 20 × 5.96 × 2 | Biscuit joining the two halves |
| `Gear.stl` | 4 | ⌀20.56 × 3.01 | 12-tooth pinion, double-D bore |
| `plateHolder.stl` **or** `Bracket2.stl` | 4 | 52 × 77 × 3 | Front plate — see below |
| `connectorLarge.stl` | 6 | 32 × 6.5 × 4.5 | Key bridging two adjacent bodies |
| `connectorSmall.stl` | 4 | 17 × 6.5 × 4.5 | Key for the four outermost slots |

`plateHolder` and `Bracket2` have the same footprint, the same 40 × 46.6 mm
window and the same four screw holes. They differ only above and below the
window: `plateHolder` is slotted there, `Bracket2` is solid. Either one holds
the strip in. Pick `Bracket2` for a plain face, `plateHolder` if you want to
see the strip entering and leaving.

### Print settings that matter

- **Body** — mouth up, so the back wall is on the bed. No supports needed; the
  two ⌀6 posts inside print straight up off the back wall.
- **Plate1 / Plate2** — flat, rack rib down on the bed. The rib is only 3 mm
  proud, so it needs no support, and printing it against the bed gives the
  teeth their best finish. The digits are cut all the way through, so they
  bridge nothing.
- **Gear** — flat. This is the part that decides whether the clock works. Print
  it slowly, and if your printer runs fat, clean the tooth flanks before
  fitting. A gear that is 0.2 mm oversized on every flank will bind.
- **Front plate** — flat, either face down.
- **Connectors and PlateConnector** — flat, and print a spare of each. They are
  small and they are the parts you will lose.

---

## Step 1 — join the two strip halves

Each digit strip is two printed halves end to end:

```
   Plate1   digits 0 1 2 3 4   (0 at the top)
   ---------- joint ----------  PlateConnector.stl, 20 × 6 × 2, glued in
   Plate2   digits 5 6 7 8 9   (9 at the bottom)
```

Both halves have a 20 × 3 × 2 mm pocket in the end face. Glue `PlateConnector`
into one, push the other half on, and clamp it flat on a known-flat surface
until the glue sets. **Flat matters more than strong here** — the joint runs
through the rack, so a kink becomes a skipped tooth.

Check afterwards: the digits should be on **30.00 mm centres** right across the
joint, same as everywhere else on the strip. Digit 0 sits 15.5 mm from the top
end of the strip, and the finished strip is 350 mm long with 300 mm of digits
on it.

---

## Step 2 — the motor and the pinion

![Inside one Body](assembly-body-map.svg)

The back wall of the body has two **⌀5.0 mm holes at x = ±17.5, y = +17.0**,
measured from the centre of the body. Those are 35.0 mm apart, which is the
28BYJ-48's mounting-ear spacing exactly.

Here is the part the drawings make obvious and the files do not: the motor can
is 19 mm deep and its ears are on the **front** face, the same face the shaft
comes out of. Rest the can on the back wall and the ears end up 19 mm clear of
it. So you cannot simply bolt the motor flat — you need two M4 screws about
30 mm long with a 19 mm spacer on each, or a pair of printed pillars, or a
tapped standoff. Anything rigid will do, but it has to be rigid: the pinion
pushes the whole strip, and a motor on soft mounts will rock and skip.

With the can sitting on the back wall, the shaft tip lands at Z ≈ +13 and the
flats cover Z ≈ +7 to +13. Push the pinion onto the flats until it sits at
**Z 10.8 to 13.8**, which is the same 3 mm band the rack rib occupies. That is
the whole reason the standoff height is what it is. Check it with a straight
edge across the body's front rim: the pinion's front face should be about 3 mm
behind the rim.

The pinion's bore is a true double-D — 5 mm across the round, 3 mm across the
flats. It is an interference fit on a fresh print. Warm it in your hand, line
the flats up, and press it on against something solid. Do not hammer it; the
28BYJ-48's output shaft is plastic inside and you will strip the gear train.

---

## Step 3 — the strip, and checking the mesh

Drop the strip into the body from the front with the **rack rib facing into the
box** and the rib on the left as you look at the front. Digit 0 is at the top.

The strip is 44.5 mm wide and the body's inner span is 46 mm, so it has 0.75 mm
of side play — that is all the lateral location it gets. Nothing in the box
guides it; the front plate is what holds it against the body's front rim.

**Now turn the motor shaft by hand and watch the rack.** The pinion should pick
up the teeth smoothly and drive the strip. If it spins without biting, stop and
read the next section before you print the other three.

---

## The one thing that does not add up

On the published files, the pinion does not reach the rack.

The numbers:

| | |
|---|---|
| Rack tooth tips, on the strip | x = **−13.23** |
| Rack tooth roots | x = −16.20 |
| Rack pitch, measured over 34 teeth | 4.61 mm |
| Pinion tip radius | 10.28 (⌀20.56, 12 teeth) |
| Pinion centre needed to mesh | x ≈ **−5.65** |
| Where `Gear.stl` sits in the model | x = **−5.649** ✔ |
| Where a motor bolted through both holes puts the shaft | x = **0** |
| Shortfall | **2.95 mm** |

`Gear.stl` and the rack on `Plate1.stl` agree with each other perfectly — the
gear in the model is exactly where a 12-tooth pinion has to be to mesh. What
does not agree is the pair of holes in `Body.stl`. A 28BYJ-48 has its output
shaft 8 mm from the line joining its two mounting holes and centred between
them, so bolting it flat through those holes puts the shaft on the body's
centreline at x = 0 — about 5.7 mm too far from the rack, which leaves the
pinion's tips 2.95 mm short of the rack's.

The firmware agrees with the 12-tooth pinion, by the way, so the pinion is not
the thing that is wrong. 280 drive cycles is 2240 half-steps, 0.547 of a turn;
at 12 teeth × 4.61 mm that is 30.2 mm of travel against a 30.00 mm digit pitch.
A 0.7 % overshoot, which is what you would expect from a printed rack. Nothing
else in the design comes close to fitting.

### What to do about it

Build **one** axis first and turn the shaft by hand. If it meshes on your
prints, carry on and ignore this section — your copy of the files may differ
from the one measured here.

If it does not mesh, you need to move the motor about 6 mm towards the rack.
The tidiest way is to ignore the two holes and remount the motor with its ears
running **vertically** instead of across:

- Shaft at **x = −5.7, y = +9**
- Ears at **(+2.3, +26.5)** and **(+2.3, −8.5)**, ⌀4.5 clearance
- The can then sits at about (−0.7, +9) and its wire tab points left, with
  8 mm of clearance to the wall

Both new holes land in clear wall, the pinion lands on the rack, and y = +9
keeps the pinion over the toothed part of the rack through the full 270 mm of
travel. The teeth run from 3.8 mm to 155.8 mm along each half, so at y = +9 the
pinion stays on them from end to end; mounted higher, it runs off the top of
the rack when the clock shows 0.

Drill the two holes with the body on the bed of a pillar drill, or edit the
back wall in your slicer. Keep the 19 mm standoff either way.

---

## Step 4 — the front plate

The front plate screws on with **four self-tapping M2.5 × 10 screws** into
⌀2.0 mm bores in the body's side walls at **(±24.23, ±29.92)**, 4 mm deep. The
plate has matching ⌀2.0 holes, so the screws cut their own thread through both.
Do not overtighten — 4 mm of thread in PLA is not much.

The plate's 6 mm rails overlap the strip's edges by about 2.25 mm each side.
That overlap is the only thing holding the strip in, so check the strip still
slides freely after you tighten the screws. If it binds, the plate is pulling
the strip against the body rim too hard; a paper shim under the plate at each
screw fixes it.

The window is 40 mm wide and 46.6 mm tall, centred. A digit is 20.6 mm tall on
a 30 mm pitch, so you will see the top and bottom slivers of the neighbouring
digits as well as the lit one. That is a known quirk of the design, not
something you have assembled wrong — the Hackaday write-up mentions it.

---

## Step 5 — electronics into the body

Two ⌀6 mm posts rise 16 mm off the back wall, each with a ⌀2 mm pilot hole.
They are not labelled anywhere in the source files, but only one assignment
makes sense given where they are:

| Post | At | Put this on it |
|---|---|---|
| Top left | **−12.47, +29.85** | The homing microswitch |
| Centre right | **+12.42, +4.96** | The WS2812B |

The **microswitch** goes at the top because that is where the end of the strip
reaches at one limit. When the clock shows 0 the top of the strip is level with
the top of the body; at 9 it is 270 mm higher. So the switch sits in the
strip's path near the top of the box and the strip's edge trips it. Bend or
extend the lever so it is pressed while the strip covers it and releases just
past the digit-0 position — then the firmware's `while (!digitalRead(pin))
step;` homing loop lands on the right spot, and the per-motor calibration
offset trims the last millimetre or two.

The **WS2812B** faces forward from behind the window. +4.96 mm is 5 mm above
the centre of the digit, which is part of why the lit digit is not perfectly
framed. If you want it better, shim the LED down 5 mm; nothing stops you.

Wiring from both leaves the box through the **full-width 7 mm slot along the
bottom edge of the back wall**. The motor's own cable exits through the
**43 × 24 mm rear opening** behind the can. If your slicer puts a thin skin
across that opening — the mesh has a hair of material there — cut it out.

---

## Step 6 — gang the four bodies

![The whole clock](assembly-layout.svg)

Each side wall has **two 7 × 5 mm slots, at y = ±28 and hard against the back**
— four per body, eight faces in total across the four. Stand the bodies side by
side and the slots line up.

- **`connectorLarge.stl`** (32 mm) bridges a joint: 16 mm into each body. You
  need six — two per joint, three joints.
- **`connectorSmall.stl`** (17 mm) suits the four outermost slots, where there
  is only one body to engage.

Push them in dry first and check the four bodies sit square and flush. Four of
them come to **208 mm wide**. Then glue the keys, or leave them dry if you want
to be able to take it apart.

### Clearance

This is the thing that surprises people. The strips are 350 mm long and travel
270 mm, so they sweep a **620 mm tall envelope**:

- Showing **0** — the strip's top is level with the top of the body, and its
  bottom hangs **310 mm below**.
- Showing **9** — the strip's top stands **310 mm above** the body, and its
  bottom is level with the bottom of the body.

Whatever you mount the clock on has to leave that much clear, front and back,
or carry a slot for each strip to pass through. The README's note on the
backing board covers the panel itself.

---

## Order of work

1. Join all four pairs of strip halves and leave them clamped.
2. Build **one** complete axis: standoffs, motor, pinion, strip, front plate.
3. Turn the shaft by hand. Confirm the pinion drives the strip over the full
   travel, including across the joint.
4. Wire that one axis up and run it from the firmware before building the rest.
   A whole clock's worth of mis-meshed pinions is an expensive afternoon.
5. Build the other three, gang them with the keys, mount the lot.
6. Home it, then set the digit offsets — the README's
   [Calibrating the digit offset](../README.md#calibrating-the-digit-offset)
   section covers that.

---

## Measured reference

Everything here came from the meshes, not from the write-ups. Reproduce it with
the scripts in `Docs/tools/`.

| Quantity | Value |
|---|---|
| Digit pitch along the strip | 30.00 mm |
| Digit height | 20.6 mm |
| Strip length, joined | 350 mm (10 digits over 300 mm) |
| Digit 0 from the top end of the strip | 15.5 mm |
| Rack pitch | 4.605 mm, 34 teeth per half |
| Rack teeth, first and last on `Plate1` | y = 3.83 and 155.80 |
| Pinion | 12 teeth, ⌀20.56 tip, ⌀17.6 pitch, 3.01 thick |
| Travel per motor revolution | 55.3 mm |
| Travel per 2240 half-steps (the firmware's digit) | 30.22 mm |
| Body cavity | 46 × 71 × 33 deep |
| Front plate window | 40 × 46.6 mm |
| Total travel, 0 to 9 | 270 mm |
| Swept height | 620 mm |
