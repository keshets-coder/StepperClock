# Assembling the printed parts

This is the build guide the original project never had. Every dimension in it
was measured off the meshes in `Models/` and then checked a second time by
assembling them as solids, so it describes the files as they are published
rather than how they were meant to be.

The good news first: **the mechanism works as drawn.** Bolt the stepper to the
two posts inside the box and its pinion meshes with the rack on the strip to
within a quarter of a millimetre. Nothing needs moving, redrilling or
rescaling.

Four things do need attention before you build four of them, and they are
collected in [Before you print four of anything](#before-you-print-four-of-anything).
None is serious. Three are a minute's work with a knife and a washer.

Everything still unresolved — where the homing switch goes, where the pixel
goes, where the electronics live, and why the digit does not sit in the middle
of the window — is in **[Open issues](open-issues.md)**. Read that before you
wire anything.

The clock is four identical axes. Each one is a box with a stepper in it, a
toothed strip 350 mm long carrying the digits 0 to 9, and a plate on the front
that holds the strip against the box and shows one digit through a window.

---

## The three drawings

| | |
|---|---|
| **[One digit axis, back to front](assembly-stack.svg)** | What goes where through the depth of one box, and where each part lands. |
| **[Inside one Body](assembly-body-map.svg)** | A dimensioned map of the inside of a box: every hole, post and channel. |
| **[The whole clock](assembly-layout.svg)** | All four axes to scale, plus where the electronics mount. |

All coordinates below are in millimetres, measured from the centre of a body,
in the same frame the STLs use. **+X** is to the right looking into the open
front, **+Y** is up, and **+Z** is towards you — out of the box, towards the
viewer.

> [!NOTE]
> The STLs are exported in **metres**. Every slicer will open them at 1/1000
> scale. Scale by 1000 on import, or the first body will be 52 µm across.

---

## Before you print four of anything

### 1. The motor shaft barely reaches into the pinion

This is the one that will actually bite you.

The pinion has to sit in the same 3 mm band as the rack rib, **Z 10.81 to
13.82**. The post tops are at **Z +1.73**. So the pinion's far face is
**12.09 mm** above the motor's mounting face — but a 28BYJ-48 only gives you
about **10 mm** of shaft above that face.

Bolt the motor straight down onto the posts and only **0.9 mm** of the 3.0 mm
pinion is actually on the shaft. It will work on the bench and strip itself
under load.

**Put 2 mm of washer under each ear.** That lifts the engagement to **2.9 mm**
and still leaves the shaft tip 0.19 mm clear of the back of the strip. Two
M3 washers, or a 2 mm printed spacer, is all it takes.

**2.2 mm is the most that will fit** — beyond that the shaft fouls the strip.
Measure your own motor's shaft before you commit; they vary, and the figure
above assumes a 10 mm shaft.

### 2. The back of the box is closed

The rear opening is not an opening. It is a **blind pocket**, 42.97 × 24.33 and
2.62 mm deep, with a **0.401 mm skin** left across the outside. The only holes
that go right through the back wall are the two ⌀5 ones.

As printed that skin is one or two layers. **Cut or drill it out** before you
fit anything, or the motor and LED wiring has no way out of the box.

### 3. The front plate lands straight onto the strip

The strip's front face sits at Z 16.896. The front plate's back face sits at
Z 16.887. They overlap by **0.009 mm** — there is no designed clearance at all,
and the body's own front face is only 0.06 mm away as well.

In PLA, on a real printer, that is an interference fit. Expect to sand either
the inner faces of the plate's rails or the front face of the strip until the
strip slides freely with the plate screwed down. Do this before you glue
anything.

Sideways there is more room: the cavity is **45.047** wide and the strip is
**44.500**, so you get **0.55 mm** total, about a quarter of a millimetre a
side. That is enough, but it is not enough to absorb a warped strip — keep the
strips flat.

### 4. There is nowhere to mount the homing switch

The firmware homes every axis against a microswitch at power-on, and **the case
has no mounting point for one.** The two motor posts are the only features
inside the cavity — no switch boss, no LED pocket, no cable clip, no standoff.

You will have to improvise: glue or screw the switch to a side wall at a height
where the end of the strip trips it, and mount the WS2812B behind the window.
Decide where before you close the box up, because afterwards you cannot reach
in.

> [!TIP]
> Build **one** complete axis and run it before printing the other three.
> Everything above is cheap to fix once and tedious to fix four times.

---

## What to print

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
| `plateCover.stl` | 4 | 52 × 77 × 3 | Front plate, drawn for this guide — see below |
| `diffuser.stl` | 4 | 45.3 × 34 × 2 | White light diffuser behind the strip |

> [!NOTE]
> `plateCover.stl` and `diffuser.stl` are **already in millimetres**. Every
> other file in `Models/` is exported in metres and needs scaling by 1000 on
> import. `plateCover` is the same geometry as `Bracket2.stl` to within 0.1 mm,
> so print whichever you prefer; it exists because it is parametric and its
> window height can be changed.

`plateHolder` and `Bracket2` have the same footprint, the same four screw holes
and the same **33.14 mm** window width. They differ in what happens above and
below the window: `Bracket2` has a closed window **49.18 mm** tall and is solid
elsewhere; `plateHolder` is open the full height of the plate, leaving two
rails either side. They occupy the same 3 mm of depth, so they are
**alternatives — print one or the other, not both.** Pick `Bracket2` for a
plain face, `plateHolder` if you want to see the strip entering and leaving.

### Print settings that matter

- **Body** — mouth up, so the back wall is on the bed. No supports needed; the
  two ⌀6 posts inside print straight up off the cavity floor. Remember that the
  rear pocket will print as a closed skin.
- **Plate1 / Plate2** — flat, rack rib down on the bed. The rib is only 3 mm
  proud, so it needs no support, and printing it against the bed gives the
  teeth their best finish. The digits are cut all the way through, so they
  bridge nothing.
- **Gear** — flat. This is the part that decides whether the clock works. The
  designed mesh clearance is only **0.27 mm**, so a printer that runs 0.2 mm
  fat on every flank will leave you almost nothing. Print it slowly and clean
  the flanks before fitting.
- **Front plate** — flat, either face down.
- **Connectors and PlateConnector** — flat, and print a spare of each. They are
  small and they are the parts you will lose.

---

## Step 1 — join the two strip halves

Each digit strip is `Plate1` (digits 0–4) above `Plate2` (digits 5–9), joined
end to end into one 350 mm strip. `PlateConnector.stl` is the biscuit that does
it: a 20 × 5.96 × 2 mm plate that drops into a pocket spanning the joint on the
**back** of the strip.

The pocket is 20 mm wide and about **2.68 mm** deep, so the 2 mm key sits
**recessed by roughly 0.7 mm** when it is fully home.

> [!WARNING]
> In the published files the key is only half-inserted — it stands **0.91 mm
> proud** of the back of the strip as positioned. Proud is the one thing it
> must not be: the back of the strip runs against the inside of the box, and
> 0.9 mm of protrusion will catch on the wall every time the joint passes.
> Press it right down to the bottom of the pocket.

Check the joint with a straightedge across the back before the glue goes off.

> [!NOTE]
> Digit 4 and digit 5 are the pair that meet across the joint, and as the files
> are drawn they land **30.25 mm** apart rather than the 30.00 mm that every
> other pair uses. It is a quarter of a millimetre and you cannot take it out
> without re-cutting the pocket, but it means digits 5 to 9 all sit 0.25 mm low
> relative to 0 to 4. If you are chasing the last tenth, shim the joint rather
> than adjusting the step count, which would move every digit.

---

## Step 2 — the motor goes on the posts

![Inside one Body](assembly-body-map.svg)

Look into the open front of the body and you will see two ⌀6 posts with ⌀2
pilot holes, rising 17.76 mm from the cavity floor to **Z +1.73**:

| Post | At |
|---|---|
| Lower right | **+12.419, +4.957** |
| Upper left | **−12.474, +29.851** |

They are **35.205 mm apart**, which is the 28BYJ-48's mounting-ear pitch of
35 ± 0.2. **These are the motor mount.**

The thing that makes it non-obvious is that the line joining them runs at
**45°**, so the motor sits turned a half-turn off square rather than upright.
That is deliberate, and it is what puts the shaft where the pinion needs it:

- The 28BYJ-48's shaft sits 8 mm off the line between its ears, centred.
- Dropped onto these two posts, that lands the shaft at **−5.684, +11.747**.
- `Gear.stl` sits at **−5.649, +11.776** — **0.045 mm away.**

That is not a coincidence, and it is the check that tells you the motor is on
the right fixings.

> [!NOTE]
> The two **⌀5.0 holes at ±17.5, +17.0** in the back wall are *not* the motor
> mount, even though they are also 35 mm apart. They are the only holes that go
> right through the back wall; use them to screw the body to its backing board.

Fit the motor with **2 mm of washer under each ear** (see
[above](#1-the-motor-shaft-barely-reaches-into-the-pinion)) and an M3 or M4
screw into each ⌀2 pilot hole — they self-tap into PLA. The can is ⌀28 and
sits 17 mm behind the ear plane, so with the washers in it still hangs about
**2.8 mm clear** of the cavity floor. It should not touch the back at any
point; if it does, something is on the wrong fixings.

The motor's wires leave the side of the can. Route them down into the rear
pocket and out through the hole you cut in step 2 of
[Before you print](#2-the-back-of-the-box-is-closed).

---

## Step 3 — the pinion

`Gear.stl` is a 12-tooth pinion, ⌀20.56 over the tips, 3.01 thick, with a true
**double-D bore** — 5 mm on the round, 3 mm across the flats — matching the
28BYJ-48 shaft.

Press it on until it bottoms against the ⌀9 boss at the base of the shaft. With
the 2 mm washers in place it will then be sitting in the Z 10.81–13.82 band,
which is exactly where the rack rib runs.

Turn it by hand. It should spin without wobble; a pinion that is not square on
the shaft will walk the strip sideways and jam it against the cavity wall.

---

## Step 4 — the strip, and checking the mesh

Slide the joined strip into the body with the **rack rib facing the back** and
the rib on the **left** as you look into the open front. The rib runs at
x −19.75 to −13.23, so it passes down the left-hand side of the pinion.

Now the mesh. Measured on the published meshes:

| | |
|---|---|
| Rack tooth tips | x = **−13.230** |
| Rack tooth roots | x = **−16.196** |
| Pinion centre | x = **−5.649** |
| Pinion tip radius | 10.281 → reaches x = −15.930 |
| Pinion root radius | 7.315 → reaches x = −12.964 |
| **Tip-to-root clearance** | **0.266 mm** |
| **Root-to-tip clearance** | **0.266 mm** |

Symmetric, and about right for a printed gear this size. Turn the shaft by hand
and run the strip through its **full 270 mm of travel, including across the
joint**, before you go any further. The pinion should drive it the whole way
with no tight spot.

If it binds, the cause is almost always one of: a fat print on the gear flanks,
the `PlateConnector` standing proud, or a strip that is not flat.

---

## Step 5 — the front plate

The front plate traps the strip against the body and shows one digit.

Four **⌀2.0 bores, 4 mm deep**, sit at **±24.231, ±29.915** in the body's side
walls, opening onto the front face. The plate has four matching ⌀2.0 holes.
**4 × M2.5 × 10 self-tapping screws** go through the plate into those bores and
tap their own thread in the PLA.

Seat the plate dry and work the strip by hand first. As noted
[above](#3-the-front-plate-lands-straight-onto-the-strip), there is no designed
clearance here at all — sand until the strip slides freely with the screws
tight. It wants to be snug, not pinched: the strip has to move 270 mm smoothly
under about 300 g⋅cm of torque.

---

## Step 6 — electronics into the body

There is nothing to mount them on. Plan the following before you close up:

- **Homing microswitch** — glue or screw it to a side wall, positioned so the
  end of the strip trips it at one extreme of travel. The firmware drives each
  axis towards the switch at power-on and calls that position zero, so it must
  trip reliably and repeatably.
- **WS2812B** — behind the window, facing forward, so it lights the digit
  aperture. The window is 33.14 mm wide; centre the pixel on it.
- **Wiring** — down into the rear pocket and out through the hole you cut.

`diffuser.stl` sits at **Z 8.00 to 10.00**, spanning the cavity, and is
retained by four bumps that interfere 0.13 mm a side. If yours prints loose, a
dab of glue is the fix rather than a reprint. That leaves **24 mm** behind it
for the pixel, which wants to be on the cavity floor at **(0, −11.55)** —
centred under the digit, not under the window. [Open issues](open-issues.md)
explains why those are not the same place.

The circuit itself is not in this guide. See
[`v1-wiring-diagram.svg`](v1-wiring-diagram.svg) for the Nano-and-GPS build and
[`v2-wiring-diagram.svg`](v2-wiring-diagram.svg) for the ESP32-S2-and-RTC build.

---

## Step 7 — gang the four bodies

![The whole clock](assembly-layout.svg)

The bodies key together through **two 7 × 5 mm channels at y = ±28**, hard
against the back wall. Each one runs the **full width of the body and opens
through both side walls**, so standing four bodies side by side lines all of
them up into two continuous runs.

- **`connectorLarge.stl`** (32 mm) bridges a joint: 16 mm into each body. You
  need six — two per joint, three joints.
- **`connectorSmall.stl`** (17 mm) suits the four outermost slots, where there
  is only one body to engage.

The keys are 6.5 × 4.5 in a 7 × 5 channel, so they have 0.25 mm all round.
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

## A note on the step count

v1 moves **2240 half-steps** per digit. Two separate things make that too
many.

**The racks.** Measured over 33 and 36 tooth intervals:

| | `Plate1` | `Plate2` |
|---|---|---|
| Rack pitch | 4.6059 mm | 4.6098 mm |
| Travel per motor revolution (12 teeth) | 55.271 mm | 55.318 mm |

**The gearbox.** A 28BYJ-48 is almost universally described as 1:64, and that
is where the familiar 4096 half-steps per revolution comes from. The real gear
train is **63.68395:1** — (32/9) × (22/11) × (26/9) × (31/10) × (32/9) — so a
revolution is **4075.8 half-steps**. It is only 0.5%, but it pushes in the same
direction as the rack error rather than cancelling it.

Putting both in:

| | `Plate1` | `Plate2` |
|---|---|---|
| Travel per half-step | 0.013561 mm | 0.013572 mm |
| **Travel per 2240 half-steps** | **30.376 mm** | **30.402 mm** |
| Half-steps for exactly 30.00 mm | 2212 | 2210 |

The digit pitch is exactly 30.00 mm, so 2240 overshoots by about **0.39 mm per
digit** — roughly **3.5 mm between digit 0 and digit 9**. Against a 20.6 mm
digit that is a sixth of the glyph, and it reads as the low digits sitting high
in the window.

**v2 uses 2211**, computed from the figures above rather than written in by
hand; the constants are at the top of `StepperClockESP32.ino`. The residual is
0.03 mm over the whole travel, which is well under what the printing
tolerances will do. v1 is left as published.

The two halves of the strip still disagree by about 0.04 mm per digit, so if
you want it exact, home an axis, drive it to digit 9, measure the error and
apply the adjustment given in the firmware comment. The README's
[Calibrating the digit offset](../README.md#calibrating-the-digit-offset)
section covers the per-axis offsets, which are a separate matter.

---

## Order of work

1. Join all four pairs of strip halves and leave them clamped.
2. Open the rear skin on all four bodies while you can still reach in.
3. Build **one** complete axis: washers, motor, pinion, strip, front plate.
4. Turn the shaft by hand. Confirm the pinion drives the strip over the full
   travel, including across the joint.
5. Wire that one axis up and run it from the firmware before building the rest.
   A whole clock's worth of under-engaged pinions is an expensive afternoon.
6. Build the other three, gang them with the keys, mount the lot.
7. Home it, then set the digit offsets.

---

## Measured reference

Everything here was taken from the meshes in `Models/`, scaled ×1000, and
confirmed by assembling them as solids and measuring the result. Figures for
the 28BYJ-48 come from the Kiatronics datasheet, not from a part in hand.

| Quantity | Value |
|---|---|
| Body, outside | 52 × 77 × 36 |
| Body cavity | 45.047 wide × 71 × 33 deep |
| Back wall, total | 3.02 thick (Z −19.052 to −16.028) |
| Back wall, outer skin over the rear pocket | **0.401** (Z −19.052 to −18.651) |
| Rear pocket | 42.97 × 24.33, 2.62 deep, **blind** |
| Through-holes in the back wall | 2 × ⌀5.0 at ±17.5, +17.0 |
| Motor posts | ⌀6 with ⌀2 bore, at +12.419, +4.957 and −12.474, +29.851 |
| Motor post separation | **35.205** (28BYJ-48 ears: 35 ± 0.2) |
| Motor post tops | Z **+1.733**, 17.76 tall |
| Shaft position, motor on the posts | −5.684, +11.747 |
| `Gear.stl` centre | −5.649, +11.776 (0.045 away) |
| Front-plate bores | 4 × ⌀2.0, 4 deep, at ±24.231, ±29.915 |
| Key channels | 2 × 7 × 5 at y = ±28, full width, through both side walls |
| Strip, joined | 44.500 wide × 350 long × 5.95 thick |
| Strip side play in the cavity | **0.547** total |
| Rack rib | 6.5 wide, 3 proud, tips at x = −13.230, roots at −16.196 |
| Rack pitch | 4.606 (`Plate1`) / 4.610 (`Plate2`), 34 teeth per half |
| Pinion | 12 teeth, ⌀20.56 tip, ⌀17.6 pitch, 3.011 thick |
| Pinion bore | double-D, ⌀5 round, 3.0 across flats |
| Mesh clearance | **0.266** both ways |
| Pinion band, in depth | Z 10.808 to 13.819 |
| Shaft engagement, no shim | **0.93** of 3.011 |
| Shaft engagement, 2 mm shim | 2.93 of 3.011 |
| Maximum usable shim | **2.19** |
| Digit pitch along the strip | 30.00 |
| Digit height | 20.6 |
| Digit order, top to bottom | 0 1 2 3 4 on `Plate1`, 5 6 7 8 9 on `Plate2` |
| Digit 0 from the top end of the strip | 15.5 |
| Digit spacing across the joint (4 to 5) | **30.25** |
| Front plate window | **33.14** wide (39.14 over y 10–24) |
| `Bracket2` window height | 49.18 |
| Travel per motor revolution | 55.27 to 55.32 |
| Gearbox ratio (28BYJ-48, real) | 63.68395:1 → 4075.8 half-steps/rev |
| Travel per 2240 half-steps (v1) | 30.38 to 30.40 |
| Half-steps for a 30.00 mm digit | **2211** |
| Total travel, 0 to 9 | 270 |
| Swept height | 620 |
| Four bodies ganged | 208 wide |

> [!NOTE]
> These are measurements of the published files, not of a built clock. Check
> them against your own prints before you commit to four of anything —
> printers vary, and several of the clearances here are smaller than a typical
> printer's tolerance.
