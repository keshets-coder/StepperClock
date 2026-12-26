#!/usr/bin/env python3
"""StepperClock v2 assembly diagrams.

Writes four SVGs into Docs/:

  assembly-inside.svg   the open case from the front, strip and cover removed
  assembly-side.svg     a cut through the middle of the case, seen from the side
  assembly-homing.svg   the bump and the homing switch, in three positions
  assembly-clock.svg    all four digits on the blue box
  assembly-box.svg      the open box from behind, with the boards

Coordinates are millimetres in the frame of the 3D model: x right, y up,
z towards the viewer, origin in the middle of the window.
"""
import math
import os

OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")

C_EDGE  = "#44515e"
C_NOTE  = "#707a86"
C_PLA   = "#e8edf2"   # printed parts
C_MOTOR = "#c77914"   # motor
C_GEAR  = "#1f8a7a"   # pinion / drive
C_STRIP = "#1b6ca8"   # digit strip
C_ELEC  = "#7b2cbf"   # electronics
C_WARN  = "#d7263d"   # the mismatch
C_DIM   = "#8b96a2"

STYLE = """<style>
 .h1{font-size:28px;font-weight:700;fill:#14181d}
 .h2{font-size:14px;fill:#707a86}
 .t{font-size:13px;font-weight:700;fill:#14181d}
 .s{font-size:11.5px;fill:#44515e}
 .n{font-size:12px;fill:#44515e}
 .d{font-size:10.5px;fill:#8b96a2}
 .cap{font-size:11px;font-weight:700;fill:#707a86;letter-spacing:.09em}
 .bn{font-size:12px;font-weight:700}
 .w{font-size:11.5px;font-weight:700;fill:#d7263d}
</style>"""


class Svg:
    def __init__(self, w, h, title, sub):
        self.w, self.h = w, h
        self.o = [
            f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" '
            f'width="{w}" height="{h}" '
            f'font-family="Segoe UI, Helvetica, Arial, sans-serif">',
            STYLE,
            f'<rect width="{w}" height="{h}" fill="#ffffff"/>',
        ]
        self.text(40, 48, title, "h1")
        self.text(40, 72, sub, "h2")

    def add(self, s):
        self.o.append(s)

    @staticmethod
    def esc(t):
        return t.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")

    def text(self, x, y, t, cls="n", anchor="start", color=None, rot=None):
        c = f' style="fill:{color}"' if color else ""
        r = f' transform="rotate({rot} {x:.1f} {y:.1f})"' if rot is not None else ""
        self.add(f'<text x="{x:.1f}" y="{y:.1f}" text-anchor="{anchor}" '
                 f'class="{cls}"{c}{r}>{self.esc(t)}</text>')

    def rect(self, x, y, w, h, fill="none", stroke=C_EDGE, sw=1.8, rx=0, dash=None):
        d = f' stroke-dasharray="{dash}"' if dash else ""
        self.add(f'<rect x="{x:.1f}" y="{y:.1f}" width="{w:.1f}" height="{h:.1f}" '
                 f'rx="{rx}" fill="{fill}" stroke="{stroke}" stroke-width="{sw}"{d}/>')

    def circle(self, x, y, r, fill="none", stroke=C_EDGE, sw=1.8, dash=None):
        d = f' stroke-dasharray="{dash}"' if dash else ""
        self.add(f'<circle cx="{x:.1f}" cy="{y:.1f}" r="{r:.1f}" fill="{fill}" '
                 f'stroke="{stroke}" stroke-width="{sw}"{d}/>')

    def path(self, pts, stroke=C_EDGE, sw=1.8, fill="none", dash=None, close=False):
        d = " ".join(("M" if i == 0 else "L") + f"{p[0]:.1f} {p[1]:.1f}"
                     for i, p in enumerate(pts))
        if close:
            d += " Z"
        da = f' stroke-dasharray="{dash}"' if dash else ""
        self.add(f'<path d="{d}" fill="{fill}" stroke="{stroke}" stroke-width="{sw}" '
                 f'stroke-linejoin="round" stroke-linecap="round"{da}/>')

    def arrow(self, x1, y1, x2, y2, color=C_EDGE, sw=1.6):
        a = math.atan2(y2 - y1, x2 - x1)
        self.path([(x1, y1), (x2, y2)], color, sw)
        self.add(f'<path d="M{x2:.1f} {y2:.1f} '
                 f'L{x2 - 10*math.cos(a - .32):.1f} {y2 - 10*math.sin(a - .32):.1f} '
                 f'L{x2 - 10*math.cos(a + .32):.1f} {y2 - 10*math.sin(a + .32):.1f} Z" '
                 f'fill="{color}" stroke="none"/>')

    def dim_v(self, y1, y2, x, label, color=C_DIM):
        self.path([(x - 5, y1), (x + 5, y1)], color, 1.2)
        self.path([(x - 5, y2), (x + 5, y2)], color, 1.2)
        self.path([(x, y1), (x, y2)], color, 1.2)
        self.text(x - 5, (y1 + y2) / 2, label, "d", "middle", color, rot=-90)

    def save(self, name):
        self.o.append("</svg>")
        p = os.path.join(OUT, name)
        with open(p, "w", encoding="utf-8") as f:
            f.write("\n".join(self.o))
        print(name, os.path.getsize(p), "bytes")


def swatch_key_h(s, x, y, items, title="KEY"):
    s.text(x, y, title, "cap")
    cx = x + 52
    for col, txt in items:
        s.add(f'<rect x="{cx}" y="{y-10}" width="13" height="13" rx="2" '
              f'fill="{col}" stroke="{C_EDGE}" stroke-width="1.2"/>')
        s.text(cx + 20, y + 1, txt, "s")
        cx += 30 + len(txt) * 6.3


def swatch_key(s, x, y, items, title="KEY"):
    s.text(x, y, title, "cap")
    for i, (col, txt) in enumerate(items):
        yy = y + 22 + i * 20
        s.add(f'<rect x="{x}" y="{yy-10}" width="13" height="13" rx="2" '
              f'fill="{col}" stroke="{C_EDGE}" stroke-width="1.2"/>')
        s.text(x + 21, yy + 1, txt, "s")


C_CASE  = "#cfd5db"
C_WHITE = "#fbfbf7"
C_BLACK = "#2a2c2f"
C_PCB   = "#1d7a45"
C_LEAD  = "#2a6fb8"
C_LOGIC = "#b48a45"
C_SW    = "#3a3d42"


def poly(s, m, pts, fill, stroke=C_EDGE, sw=1.4, dash=None):
    s.path([m(*q) for q in pts], stroke, sw, fill, dash, True)


def box(s, m, x0, y0, x1, y1, fill, stroke=C_EDGE, sw=1.4, rx=0, dash=None):
    (a, b), (c, d) = m(x0, y1), m(x1, y0)
    s.rect(min(a, c), min(b, d), abs(c - a), abs(d - b), fill, stroke, sw, rx, dash)


def call(s, pt, tx, ty, title, lines, side="r"):
    """Numberless callout: a leader from the text to a dot on the part."""
    anchor = "start" if side == "r" else "end"
    ex = tx - 8 if side == "r" else tx + 8
    s.path([(ex, ty - 4), pt], C_EDGE, 1.1)
    s.circle(pt[0], pt[1], 3, C_EDGE, "#ffffff", 1.2)
    s.text(tx, ty, title, "t", anchor)
    for i, l in enumerate(lines):
        s.text(tx, ty + 16 + i * 15, l, "s", anchor)


# ================================================================= inside ===
def inside():
    s = Svg(1240, 900, "Inside one case, seen from the front",
            "Strip and cover removed. To scale. The dashed 0 shows where the "
            "displayed digit sits: dead centre, over the LED, clear of the gear.")
    k, ox, oy = 9.2, 620, 480
    m = lambda x, y: (ox + x * k, oy - y * k)
    box(s, m, -26, -38.5, 26, 38.5, C_CASE, rx=7 * k, sw=2)
    box(s, m, -22.52, -35.2, 22.52, 35.2, "#eef1f4")
    for x0, x1 in ((-20.17, -12.97), (15.98, 22.48)):      # strip slots
        for y0, y1 in ((35.2, 38.5), (-38.5, -35.2)):
            box(s, m, x0, y0, x1, y1, "#9aa5b0", sw=1)
    for x in (-24.231, 24.231):
        for y in (-29.915, 29.915):
            s.circle(*m(x, y), 1.0 * k, "#ffffff", sw=1.2)
    box(s, m, -9, -1, 9, 12, "#ffffff", dash="5 4")        # cable opening
    box(s, m, -17.5, 2.2, 17.5, 34.2, C_PCB)               # driver board
    for x in (-15, 15):
        s.circle(*m(x, 4.7), 1.05 * k, "#ffffff", sw=1.2)
    box(s, m, -9.2, 13.5, 0.8, 34.5, C_SW)                 # its chip, motor socket, pins and lights
    box(s, m, 0.95, 18.55, 7.25, 34.45, "#e8e6dc")
    box(s, m, -12.25, 19.7, -9.75, 29.9, "#1c1d1f")
    box(s, m, -9.9, 4.85, 0.5, 7.35, "#1c1d1f")
    box(s, m, 7.7, 10.9, 15.7, 32.6, "#2b2d30")            # cap over its red lights
    # motor
    s.circle(*m(0.008, -17.407), 14 * k, "#b7bdc4")
    c = math.cos(math.radians(45))
    for px, py in ((-12.366, -5.032), (12.382, -29.781)):
        s.circle(*m(px, py), 3.5 * k, "#b7bdc4")
        s.circle(*m(px, py), 2.6 * k, "#e9ecef", sw=1.2)
        s.path([m(px - 1.5, py), m(px + 1.5, py)], C_EDGE, 1.4)
        s.path([m(px, py - 1.5), m(px, py + 1.5)], C_EDGE, 1.4)
    poly(s, m, [(3.4, -3.5), (13.8, -13.9), (17.2, -10.6), (6.8, -0.2)], C_LEAD)
    # light box
    box(s, m, -22.15, 26.5, -12.2, 34.5, C_WHITE)
    box(s, m, 12.2, 26.5, 22.15, 34.5, C_WHITE)
    box(s, m, -12.2, 10.8, -11, 34.5, C_WHITE)             # open frame
    box(s, m, 11, 10.8, 12.2, 34.5, C_WHITE)
    box(s, m, -12.2, 33.3, 12.2, 34.5, C_WHITE)
    poly(s, m, [(-11, 21), (11, 21), (11, 28.6), (7, 24.5), (-7, 24.5), (-11, 28.6)], C_WHITE)
    poly(s, m, [(-12.2, 10.8), (-9.5, 10.8), (-9.5, -12), (9.9, -12), (9.9, 10.8), (12.2, 10.8), (12.2, 16.1), (11, 16.1), (7, 12), (-7, 12), (-11, 16.1), (-12.2, 16.1)], C_WHITE, sw=2)
    for x in (-19.9, 19.9):
        s.circle(*m(x, 30.5), 1.4 * k, "#e9ecef", sw=1.2)
    box(s, m, -8.3, -10.8, 8.7, 10.8, "#f3f1e6", sw=1.4)
    box(s, m, -8.13, -5, 8.53, 5, "#d9dbd6")
    box(s, m, -2.3, -2.5, 2.7, 2.5, "#ffd9a8", C_WARN, 1.8)
    for y in (3, 0, -3):                                   # wire holes
        box(s, m, -9.5, y - 1, -8.3, y + 1, C_SW, sw=0.8)
        box(s, m, 8.7, y - 1, 9.9, y + 1, C_SW, sw=0.8)
    # gear
    g = []
    for i in range(48):
        r = 10.28 if i % 4 in (0, 1) else 7.32
        a = math.radians(i * 7.5 - 3.75)
        g.append((-5.649 + r * math.cos(a), -23.064 + r * math.sin(a)))
    poly(s, m, g, C_GEAR)
    s.circle(*m(-5.649, -23.064), 2.5 * k, "#d8b25a", sw=1.2)
    # switch
    box(s, m, 16.7, -35.0, 22.4, -22.2, C_SW)
    box(s, m, 17.7, -31.2, 21.4, -23.0, "#d9dde1")
    # digit outline
    x, y = m(0, 0)
    s.add(f'<ellipse cx="{x}" cy="{y}" rx="{7.4*k:.1f}" ry="{10.25*k:.1f}" fill="none" '
          f'stroke="{C_WARN}" stroke-width="2.2" stroke-dasharray="7 5"/>')
    s.path([m(-26, 0), m(-22.6, 0)], C_WARN, 2)
    s.path([m(22.6, 0), m(26, 0)], C_WARN, 2)
    R, Lx = 900, 340
    call(s, m(19.9, 30.5), R, 170, "Light box", ["White print, lifts out in one piece.", "2 screws into the top brackets."])
    call(s, m(4.1, 29.5), R, 235, "Motor socket", ["Seen through the open frame of the", "light box. The bar below it keeps", "the wires off the strip."])
    call(s, m(2.7, 1.2), R, 372, "LED (WS2812B)", ["One pixel from a 60/m strip, in the", "exact centre. Or two, see the guide."])
    call(s, m(9, 17.5), R, 312, "Black cap", ["Covers the four red lights."])
    call(s, m(7.2, -2), R, 447, "Displayed digit (dashed)", ["Centred on the notches of the cover."], "r")
    call(s, m(10, -20), R, 530, "Motor (28BYJ-48)", ["Lower half, shaft at the bottom left,", "blue lead block at the top right."])
    call(s, m(12.382, -29.781), R, 625, "Motor screw", ["Lower right post."])
    call(s, m(19.5, -28), R, 715, "Homing switch", ["Lower right corner, lever facing you,", "hinge at the top. The bump on the", "strip slides down onto it."])
    call(s, m(-19, 37), Lx, 170, "Slot for the rack", ["Left side, top and bottom."], "l")
    call(s, m(-11, 26), Lx, 235, "IN1 to IN4", ["IN1 at the top. Solder the wires."], "l")
    call(s, m(-15.5, 13), Lx, 295, "Driver board (ULN2003)", ["Behind the light box.", "Motor socket at the top right."], "l")
    call(s, m(-15, 4.7), Lx, 355, "Driver screws", ["Two M2.6 x 6, lower corners. The upper", "corners rest on two blocks."], "l")
    call(s, m(-12.366, -5.032), Lx, 485, "Motor screw", ["Upper left post. Head at most", "5.2 mm wide: the light box passes", "right beside it."], "l")
    call(s, m(-8.9, 0), Lx, 422, "Wire holes", ["Three on each side, one per wire."], "l")
    call(s, m(-9, -24), Lx, 620, "Gear", ["On the motor shaft, flush with its tip.", "Meshes with the rack on the left."], "l")
    call(s, m(18.5, 37), R, 120, "Slot for the homing bump", [], "r")
    s.text(620, 870, "52 mm wide, 77 mm tall. The cable opening (18 x 13 mm) is in the back wall, behind the LED.", "s", "middle")
    s.save("assembly-inside.svg")


# =================================================================== side ===
def side():
    s = Svg(1240, 900, "Cut through the middle, seen from the side",
            "Front of the clock on the right. To scale. Shown with digit 0 in the window.")
    k, ox, oy = 9.2, 590, 480
    m = lambda z, y: (ox + z * k, oy - y * k)
    for y0, y1 in ((35.2, 38.5), (-38.5, -35.2)):
        box(s, m, -19.05, y0, 13.65, y1, C_CASE)
    box(s, m, -19.05, -35.2, -16.03, -1, C_CASE)
    box(s, m, -19.05, 12, -16.03, 35.2, C_CASE)
    # motor, shaft, gear
    box(s, m, -15.8, -31.4, 3.2, -3.4, "#b7bdc4")
    box(s, m, 3.2, -27.5, 4.7, -18.5, "#b7bdc4")
    box(s, m, 4.7, -25.5, 13.2, -20.5, "#d8b25a")
    box(s, m, 10.35, -33.35, 13.36, -12.78, C_GEAR)
    # driver
    box(s, m, -11.5, 2.2, -9.9, 34.2, C_PCB)
    box(s, m, -9.9, 13.5, -1.9, 34, C_SW)
    box(s, m, -9.9, 18.55, -3.9, 34.45, "#e8e6dc")
    box(s, m, -9.9, 4.85, -1.4, 7.35, "#1c1d1f")
    # light box
    poly(s, m, [(1.5, 34.5), (13.4, 34.5), (13.4, 10.8), (3.4, 10.8), (3.4, 24.6), (1.5, 26.5)], "#eceee9", sw=1.0)
    box(s, m, 1.5, 33.3, 13.4, 34.5, C_WHITE)
    box(s, m, 12.2, 21, 13.4, 24.5, C_WHITE)
    poly(s, m, [(3.4, 12), (13.4, 12), (13.4, 10.8), (4.6, 10.8),
                (4.6, -10.8), (13.4, -10.8), (13.4, -12), (3.4, -12)], C_WHITE, sw=1.8)
    box(s, m, 4.6, -5, 4.95, 5, "#d9dbd6", sw=1)
    box(s, m, 4.9, -2.5, 6.5, 2.5, "#ffd9a8", C_WARN, 1.6)
    for tx, ty in ((13.6, 9.6), (13.6, 0), (13.6, -9.6)):
        s.path([m(6.5, 0), m(tx, ty)], "#e89b3c", 1.3, dash="6 4")
    # strip and cover
    box(s, m, 13.95, -44, 14.35, 43.5, "#ffffff", C_EDGE, 1.1)
    box(s, m, 14.35, -44, 16.9, 43.5, C_BLACK)
    poly(s, m, [(13.95, 40.5), (9.0, 40.5), (9.0, 42.9), (13.95, 43.5)], C_WHITE, C_WARN, 1.8)
    box(s, m, 14.35, -10.25, 16.9, 10.25, "#f6c98a", C_WARN, 1.6)
    box(s, m, 17.2, 24.59, 20.2, 38.5, "#e4e8ec")
    box(s, m, 17.2, -38.5, 20.2, -24.59, "#e4e8ec")
    R, Lx = 880, 370
    call(s, m(10.5, 41.6), Lx, 100, "End stop", ["Lands on the case 2 mm past digit 0."], "l")
    call(s, m(18.7, 32), R, 150, "Front cover", ["Unchanged: 49.18 mm opening."])
    call(s, m(15.6, 20), R, 250, "Strip, black front", ["2.4 mm of black.", "The digits are cut through it."])
    call(s, m(14.15, 14), R, 350, "White layer = the diffuser", ["0.4 mm, glued to the black layer.", "Closes the back of every digit."])
    call(s, m(15.6, 0), R, 450, "Displayed digit", ["Centred at y = 0."])
    call(s, m(12.6, -15), R, 550, "Gear", ["Behind the solid part of the strip,", "2.5 mm below the digit."])
    call(s, m(-3, 16), Lx, 270, "Driver chip", [], "l")
    call(s, m(-6, 31), Lx, 150, "Motor socket", ["12 mm of room for its wires."], "l")
    call(s, m(-10.7, 24), Lx, 215, "Driver board", [], "l")
    call(s, m(5.7, 1.2), Lx, 330, "LED", ["In the centre of the light box,", "right behind the digit."], "l")
    call(s, m(-17.5, 5.5), Lx, 430, "Cable opening", ["Right through the back wall."], "l")
    call(s, m(-6, -17), Lx, 560, "Motor", ["Ears screw straight to the posts,", "no washers."], "l")
    s.text(590, 880, "Case depth 36.25 mm, plus the 3 mm cover.", "s", "middle")
    s.save("assembly-side.svg")


# ================================================================= homing ===
def homing():
    s = Svg(1240, 760, "How the homing switch works",
            "Lower right corner of the case, seen from the side. The strip moves "
            "down until the bump on its back presses the lever.")
    k = 10.5
    states = [("1  Bump still above the switch", "Any digit from 1 up: lever free,", "switch open.", -1.3, 21.4, "#1f8a7a"),
              ("2  Switch clicks", "About 4.2 mm before digit 0 is centred.", "This is the home signal.", -27.1, 11, C_WARN),
              ("3  Digit 0 centred", "The flat of the bump keeps the", "lever pressed.", -31.3, 4.7, "#1f8a7a")]
    for i, (t, l1, l2, yb, ang, col) in enumerate(states):
        ox, oy = 110 + i * 400, 255
        m = lambda z, y, ox=ox, oy=oy: (ox + z * k, oy - (y + 8) * k)
        s.text(ox, 118, t, "t", "start", col)
        s.text(ox, 138, l1, "s"); s.text(ox, 154, l2, "s")
        box(s, m, 0, -38.5, 10.65, -35.2, C_CASE)
        box(s, m, 0, -35.2, 3.62, -21.5, C_CASE)
        box(s, m, 3.62, -35.0, 10.22, -22.2, C_SW)
        top = 4 if i else 8.0
        # strip, clipped to the drawing
        box(s, m, 13.95, -42, 14.35, 0.5, "#ffffff", sw=1)
        box(s, m, 14.35, -42, 16.9, 0.5, C_BLACK)
        b = [(13.95, yb - 5), (10.97, yb), (10.97, yb + 12), (13.95, yb + 15)]
        if i == 0:                                   # only the lower end is in view
            b = [(13.95, -6.3), (10.97, -1.3), (10.97, 0.5), (13.95, 0.5)]
        poly(s, m, b, C_WHITE, C_WARN, 2)
        a = math.radians(ang)
        z0, y0 = 10.4, -24.2
        s.path([m(z0, y0), m(z0 + 7 * math.sin(a), y0 - 7 * math.cos(a))], "#7d8790", 4)
        s.circle(*m(z0, y0), 3.2, "#ffffff", C_EDGE, 1.4)
        s.circle(*m(10.35, -26.7), 3, C_WARN if i else "#ffffff", C_EDGE, 1.2)
        s.arrow(ox + 19.5 * k, 330, ox + 19.5 * k, 400)
        s.text(ox + 20.6 * k, 370, "strip", "s")
        if i == 0:
            bx, by = m(11.2, -2.2)
            s.path([(ox + 52, 205), (bx, by)], C_EDGE, 1.1)
            s.text(ox + 48, 210, "bump", "t", "end")
            x, y = m(6.5, -28.5); s.text(x, y, "switch", "bn", "middle", "#ffffff")
            x, y = m(12.9, -19.2); s.text(x - 14, y, "lever", "s", "end")
    s.text(110, 640, "The bump: on the back of the upper strip half, right-hand edge (seen from the front), next to digit 1. "
           "Flat 12 mm long, 3 mm proud, with a 5 mm ramp below and a 3 mm ramp above.", "s")
    s.text(110, 662, "The switch: KW10 lever type, lever cut 9 mm from the hinged end of the body. Its front must be level with the "
           "printed finger beside it: put thin card under it if it sits lower.", "s")
    s.text(110, 684, "It should click 3 to 6 mm before digit 0. If not, use card under the switch, or bend the lever slightly. Final trimming is done on the web page of the clock.", "s")
    s.save("assembly-homing.svg")


# ================================================================== clock ===
def clock():
    s = Svg(1240, 1000, "The whole clock",
            "Four cases on the blue box, 3 mm apart, showing 12:34. To scale. "
            "The strips run in front of the box.")
    k, oy = 1.32, 520
    x0 = 620 - 108.5 * k
    top, bot = oy - 313.5 * k, oy + 313.5 * k
    s.rect(620 - 125 * k, oy - 95 * k, 250 * k, 190 * k, "#0b3f94", "#08306f", 2, 4)
    s.rect(x0, top, 217 * k, bot - top, "none", C_DIM, 1.3, 0, "6 5")
    for i, d in enumerate((1, 2, 3, 4)):
        cx = x0 + (26 + 55 * i) * k
        ys = oy - (43.5 + 30 * d) * k
        s.rect(cx - 26 * k, oy - 38.5 * k, 52 * k, 77 * k, C_CASE, C_EDGE, 1.6, 9)
        s.rect(cx - 22.25 * k, ys, 44.5 * k, 357 * k, C_BLACK, C_EDGE, 1.2)
        for n in range(10):
            y = oy + (n - d) * 30 * k
            lit = n == d
            s.add(f'<text x="{cx:.1f}" y="{y + 10.5 * k:.1f}" text-anchor="middle" '
                  f'font-size="{28 * k:.0f}" font-weight="700" fill="{"#ff9a3c" if lit else "#c9ccd0"}">{n}</text>')
        w, h, wy = 19.57, 24.59, 38.5
        s.add(f'<path fill-rule="evenodd" fill="#e4e8ec" stroke="{C_EDGE}" stroke-width="1.4" d="'
              f'M{cx-26*k:.1f} {oy-wy*k:.1f}h{52*k:.1f}v{77*k:.1f}h{-52*k:.1f}Z '
              f'M{cx-w*k:.1f} {oy-h*k:.1f}V{oy-4.5*k:.1f}L{cx-16.57*k:.1f} {oy:.1f}L{cx-w*k:.1f} {oy+4.5*k:.1f}V{oy+h*k:.1f}'
              f'H{cx+w*k:.1f}V{oy+4.5*k:.1f}L{cx+16.57*k:.1f} {oy:.1f}L{cx+w*k:.1f} {oy-4.5*k:.1f}V{oy-h*k:.1f}Z"/>')
    s.rect(620 - 6 * k, oy + 93 * k, 12 * k, 5 * k, "#25272b", "#25272b", 1, 2)
    s.dim_v(top, bot, x0 - 90, "strips sweep 627 mm between 0 and 9")
    s.dim_v(oy - 38.5 * k, oy + 38.5 * k, x0 - 30, "77")
    R = 890
    call(s, (620 + 108 * k, top + 60), R, 170, "Keep this area clear", ["Dashed outline. Nothing may stick out", "of the wall here by more than about", "40 mm."])
    call(s, (620 + 96 * k, oy), R, 420, "Four identical cases", ["55 mm from middle to middle, so there", "are 3 mm between them. 217 mm in all."])
    call(s, (620 + 118 * k, oy + 20 * k), R, 540, "Blue box", ["250 x 190 mm and 17 mm deep. It holds", "the controller and hangs on two wall", "screws. No screws show from the front."])
    call(s, (620 + 3 * k, oy + 96 * k), R, 690, "USB-C power", ["In the middle of the bottom edge."])
    s.save("assembly-clock.svg")



def open_box():
    s = Svg(1240, 860, "Inside the blue box",
            "Seen from behind with the back panel off, so left and right are swapped. To scale.")
    k = 2.55
    ox, oy = 620, 455

    def m(x, y):
        return ox - x * k, oy - y * k

    def b(x, y, w, h, fill, rx=2):
        box(s, m, x + w / 2, y - h / 2, x - w / 2, y + h / 2, fill, C_EDGE, 1.3, rx)

    b(0, 0, 250, 190, "#0b3f94", 6)
    b(0, 0, 244, 184, "#dfe7f5", 4)
    for x in (-117, -40, 40, 117):
        for y in (87, 0, -87):
            if y or abs(x) > 100:
                s.circle(*m(x, y), 4.5 * k, "#ffffff", C_EDGE, 1.2)
                s.circle(*m(x, y), 1.25 * k, C_EDGE, C_EDGE, 1)
    for i in range(4):
        d = (i - 1.5) * 55
        for x in (d - 17.5, d + 17.5):
            s.circle(*m(x, 17), 6.5 * k, "#ffffff", C_EDGE, 1.2)
            s.circle(*m(x, 17), 2.75 * k, "#3a3d42", C_EDGE, 1)
        b(d, 5.5, 20, 15, "#ffffff", 7)
        b(d, 37, 31.2, 26, "#7a4bb0")
        b(d, 55.5, 32, 10, "#e0b04a", 3)                   # plastic bar
        s.text(*m(d, 38), "74HC595", "t", "middle", "#ffffff")
        s.text(*m(d, 31), f"digit {i + 1}", "s", "middle", "#ffffff")
    for sx in (-80, 80):
        px, py = m(sx, 74)
        s.circle(px, py, 6.5 * k, "none", "#d7263d", 1.8, "5 4")
        s.circle(px, py, 2 * k, "#d7263d", "#d7263d", 1)
    b(-100, -69.8, 23.5, 18, "#5b5fc7")
    b(-94, -69.8, 10.4, 39, "#e0b04a", 3)
    b(-86, -24, 38, 22, "#4a78c4")
    b(74, -36, 70, 50, "#d8ad66")
    b(22.1, -46, 10, 20, "#39456b", 4)
    b(0, -88, 36, 9, "#25272b")
    b(0, -85.75, 10.4, 12.5, "#2f7a45")
    for x in (66, 88):
        b(x, -89, 9, 12, "#25272b")
    ce = "middle"
    s.text(*m(-76, -69), "ESP32-", "t", "end")
    s.text(*m(-76, -75), "S3-Zero", "t", "end")
    s.text(*m(-86, -26), "DS3231", "t", ce, "#ffffff")
    s.text(*m(74, -30), "Perfboard 50 x 70", "t", ce)
    s.text(*m(74, -38), "Level shifter, fuses", "s", ce)
    L, R = 270, 965
    call(s, m(80, 74), L, 160, "Wall screw", ["Red: 160 mm apart, 21 mm below", "the top edge. They hook into", "the back panel."], "l")
    call(s, m(100, 17), L, 330, "Digit screws", ["M3 x 12, two for each digit.", "M3 x 16 needs a spacer."], "l")
    call(s, m(108, -40), L, 480, "Perfboard", ["Two clips hold it."], "l")
    call(s, m(88, -94), L, 690, "Buttons", ["Outer: Wi-Fi setup.", "Inner: time or temperature."], "l")
    call(s, m(-92.5, 5.5), R, 330, "Cable hole", ["One behind each digit."])
    call(s, m(-104, -24), R, 480, "Clock module", ["The panel has a window here", "for changing the coin cell."])
    call(s, m(-108, -70), R, 640, "Controller", ["Its own USB socket faces the", "middle. Use it with the back off."])
    call(s, m(-98, 38), R, 230, "Shift register board", ["One for each digit. Digit 1 is on", "this side when seen from behind."])
    call(s, m(-96, 57), R, 150, "Plastic bar", ["Slides on and clicks."])
    s.path([m(0, -96), (ox, 745)], C_EDGE, 1.1)
    s.text(ox, 765, "USB-C power board, in its own small insert", "t", ce)
    s.text(*m(16, -48), "Capacitor", "t")
    s.text(*m(16, -54), "1000 \u00b5F, lying down", "s")
    s.save("assembly-box.svg")


if __name__ == "__main__":
    inside()
    side()
    homing()
    clock()
    open_box()
