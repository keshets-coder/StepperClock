#!/usr/bin/env python3
"""StepperClock assembly diagrams.

Writes three SVGs into Docs/:

  assembly-stack.svg     the depth stack of one digit axis, exploded
  assembly-body-map.svg  the inside of one Body, dimensioned
  assembly-layout.svg    all four axes and where the electronics go

Every dimension in here was measured off the meshes in Models/.  Those are
exported in metres, so each figure below is the raw STL value x1000.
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
        c = f' fill="{color}"' if color else ""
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


# ===================================================================== 1 ===
def stack():
    W, H = 1500, 1000
    s = Svg(W, H, "One digit axis \u2014 what goes where, back to front",
            "Exploded along the depth axis.  Heights are to scale, the gaps "
            "between parts are not.  Z is measured from the model origin.")

    SY = 4.9
    CY = 345
    def my(v):
        return CY - v * SY

    cols = [140, 330, 530, 700, 870, 1070, 1280]
    names = ["Body", "washers", "motor", "pinion", "strip", "front plate",
             "screws"]

    def head(x, t, sub):
        s.text(x, 118, t, "t", "middle")
        s.text(x, 134, sub, "d", "middle")

    NOTE_Y = 660

    def note(x, lines, color=C_NOTE):
        for i, ln in enumerate(lines):
            s.text(x, NOTE_Y + i * 16, ln, "s", "middle", color)

    # 1 Body -----------------------------------------------------------------
    x = cols[0]
    s.rect(x - 38, my(38.5), 76, 77 * SY, C_PLA, C_EDGE, 2)
    s.rect(x - 38, my(38.5), 76, 3 * SY, "#cdd7e0", C_EDGE, 1.2)
    s.rect(x - 38, my(-35.5), 76, 3 * SY, "#cdd7e0", C_EDGE, 1.2)
    head(x, "Body.stl", "52 \u00d7 77 \u00d7 36, 3 mm walls")
    s.text(x, my(4), "open", "s", "middle", C_NOTE)
    s.text(x, my(0), "front", "s", "middle", C_NOTE)
    note(x, ["An open-fronted shell with", "two motor posts moulded in.",
             "Print it mouth-up,", "no supports."])
    s.dim_v(my(38.5), my(-38.5), x - 52, "77")

    # 2 washers --------------------------------------------------------------
    x = cols[1]
    for yv in (26, 8):
        s.rect(x - 26, my(yv) - 5, 52, 10, "#dfe6ec", C_EDGE, 1.5, rx=2)
        s.circle(x, my(yv), 4, "#ffffff", C_EDGE, 1.3)
    head(x, "2\u00d7 M3 washer, 2 mm", "or a 2 mm printed shim")
    note(x, ["The posts are 1.0 mm too", "short for the shaft to fill",
             "the pinion. 2 mm of washer", "under each ear fixes it."],
         C_WARN)

    # 3 motor ----------------------------------------------------------------
    x = cols[2]
    s.rect(x - 48, my(31.4), 96, 28 * SY, "#f7e3c6", C_MOTOR, 2, rx=4)
    s.rect(x - 56, my(21), 8, 3 * SY, "#f7e3c6", C_MOTOR, 1.4)
    s.rect(x - 56, my(0), 8, 3 * SY, "#f7e3c6", C_MOTOR, 1.4)
    s.rect(x + 48, my(20), 22, 4 * SY, "#f7e3c6", C_MOTOR, 1.6, rx=2)
    head(x, "28BYJ-48", "can \u230028, 17 deep behind the ears")
    s.text(x, my(-3.5), "hangs 0.8 mm clear", "s", "middle", C_MOTOR)
    s.text(x, my(-7.5), "of the cavity floor", "s", "middle", C_MOTOR)
    s.text(x + 74, my(22), "shaft", "s", "start", C_MOTOR)
    s.text(x - 60, my(11), "ears, 35 apart,", "s", "end", C_NOTE)
    s.text(x - 60, my(7), "at 45\u00b0 to the case", "s", "end", C_NOTE)
    note(x, ["Bolts to the two posts, not", "to the back wall. Wires leave",
             "the side of the can and exit", "through the rear pocket."],
         C_MOTOR)

    # 4 pinion ---------------------------------------------------------------
    x = cols[3]
    s.rect(x - 9, my(36), 18, 20.6 * SY, "#d8efe9", C_GEAR, 2, rx=2)
    for i in range(7):
        yy = my(36) + 6 + i * 14
        s.path([(x - 9, yy), (x - 15, yy)], C_GEAR, 1.4)
    head(x, "Gear.stl", "12 teeth, \u230020.56")
    note(x, ["Double-D bore: 5 mm on", "the round, 3 across the",
             "flats. Press it fully home", "against the shaft boss."], C_GEAR)

    # 5 strip ----------------------------------------------------------------
    x = cols[4]
    s.rect(x - 8, my(38.5), 16, 77 * SY, "#d7e6f2", C_STRIP, 2)
    s.rect(x - 24, my(38.5), 16, 77 * SY, "#bcd6ea", C_STRIP, 1.6)
    for i in range(14):
        yy = my(38.5) + 8 + i * 26
        s.path([(x - 24, yy), (x - 30, yy)], C_STRIP, 1.3)
    head(x, "Plate2 + Plate1", "44.5 wide, 5.95 thick")
    s.text(x - 38, my(30), "rack rib,", "s", "end", C_STRIP)
    s.text(x - 38, my(26), "3 mm proud", "s", "end", C_STRIP)
    s.text(x + 16, my(30), "3 mm face sheet,", "s", "start", C_STRIP)
    s.text(x + 16, my(26), "digits cut through", "s", "start", C_STRIP)
    note(x, ["Two halves joined by", "PlateConnector.stl.",
             "Digits 0-4 on Plate1,", "5-9 on Plate2."], C_STRIP)

    # 6 front plate ----------------------------------------------------------
    x = cols[5]
    s.rect(x - 8, my(38.5), 16, 77 * SY, C_PLA, C_EDGE, 2)
    s.rect(x - 8, my(24.59), 16, 49.18 * SY, "#ffffff", C_EDGE, 1.2, dash="4 3")
    head(x, "plateHolder.stl", "or Bracket2.stl, 3 mm")
    note(x, ["Window 33.1 wide. It lands",
             "0.01 mm onto the strip, so", "expect to sand the rails or",
             "the strip's front face."])

    # 7 screws ---------------------------------------------------------------
    x = cols[6]
    for yv in (29.9, -29.9):
        s.path([(x - 30, my(yv)), (x + 4, my(yv))], C_EDGE, 2.4)
        s.circle(x + 8, my(yv), 5, "#dfe6ec", C_EDGE, 1.5)
    head(x, "4\u00d7 M2.5 \u00d7 10", "self-tapping")
    note(x, ["Into the \u23002.0 bores at", "\u00b124.23, \u00b129.92. They",
             "self-tap into the PLA."])

    # assembly line ----------------------------------------------------------
    ly = 566
    s.path([(100, ly), (1400, ly)], C_NOTE, 1.3, dash="7 5")
    for i, c in enumerate(cols):
        s.circle(c, ly, 3.4, C_NOTE, C_NOTE, 0)
        s.text(c, ly + 19, names[i], "d", "middle")
    s.arrow(100, ly + 46, 1400, ly + 46, C_NOTE, 1.7)
    s.text(750, ly + 38, "back of the clock   \u2192   front of the clock",
           "cap", "middle", C_NOTE)

    # depth ruler ------------------------------------------------------------
    ry = 890
    s.text(40, 752, "WHERE EACH PART ENDS UP IN DEPTH \u2014 Z in mm, "
                    "from the model origin", "cap")
    x0, x1 = 90, 1400
    lo, hi = -21, 22
    def mz(v):
        return x0 + (v - lo) / (hi - lo) * (x1 - x0)

    s.rect(mz(-19.05), ry - 96, mz(-18.65) - mz(-19.05), 24, C_WARN, C_WARN, 1)
    s.text(mz(-18.85), ry - 103, "0.4 skin", "d", "middle", C_WARN)
    s.rect(mz(-18.65), ry - 96, mz(-16.03) - mz(-18.65), 24,
           "#ffffff", C_NOTE, 1.3, dash="3 3")
    s.rect(mz(-16.03), ry - 96, mz(1.73) - mz(-16.03), 24, C_PLA, C_EDGE, 1.1,
           dash="3 3")
    s.text((mz(-16.03) + mz(1.73)) / 2, ry - 103, "posts, 17.8 tall",
           "d", "middle")
    s.rect(mz(-15.27), ry - 68, mz(1.73) - mz(-15.27), 24, "#f7e3c6",
           C_MOTOR, 1.4)
    s.text((mz(-15.27) + mz(1.73)) / 2, ry - 51, "motor can, 17 deep",
           "d", "middle")
    s.rect(mz(10.81), ry - 96, mz(13.82) - mz(10.81), 24, "#d8efe9", C_GEAR, 1.4)
    s.text(mz(12.3), ry - 103, "pinion", "d", "middle")
    s.rect(mz(10.94), ry - 68, mz(16.9) - mz(10.94), 24, "#d7e6f2", C_STRIP, 1.4)
    s.text((mz(10.94) + mz(16.9)) / 2, ry - 51, "strip, 5.95", "d", "middle")
    s.rect(mz(16.89), ry - 96, mz(19.89) - mz(16.89), 24, C_PLA, C_EDGE, 1.4)
    s.text(mz(18.4), ry - 103, "plate", "d", "middle")

    s.path([(x0, ry), (x1, ry)], C_EDGE, 1.6)
    for v, t in [(-19.05, "back face"), (-16.03, "cavity floor"),
                 (1.73, "post tops"), (10.81, "pinion back"),
                 (13.82, "pinion front"), (16.90, "strip front"),
                 (19.89, "plate face")]:
        s.path([(mz(v), ry - 7), (mz(v), ry + 7)], C_EDGE, 1.4)
        s.text(mz(v), ry - 12, f"{v:g}", "d", "middle")
        s.text(mz(v), ry + 22, t, "d", "middle")

    s.text(40, 958, "The pinion has to sit in the same 3 mm band as the rack "
                    "rib, Z 10.8 to 13.8.  Bolted straight onto the posts a "
                    "28BYJ-48 shaft tip reaches only Z 11.7, so just 0.9 mm "
                    "of the 3 mm pinion", "s")
    s.text(40, 974, "is on the shaft.  Two millimetres of washer under each "
                    "ear takes that to 2.9 mm and still stops 0.2 mm short of "
                    "the strip.  2.2 mm is the most that will fit.", "s")
    s.save("assembly-stack.svg")


# ===================================================================== 2 ===
def body_map():
    W, H = 1340, 1000
    s = Svg(W, H, "Inside one Body \u2014 looking into the open front",
            "Coordinates in mm from the centre of the body.  Measured from "
            "Body.stl, Gear.stl, Plate1.stl and plateHolder.stl.")

    S, OX, OY = 6.6, 330, 450
    def P(x, y):
        return OX + x * S, OY - y * S

    top, bot = 140, 742

    # strip envelope + rack
    a = P(-22.25, 0); b = P(22.25, 0)
    s.rect(a[0], top, b[0] - a[0], bot - top, "#f3f8fc", C_STRIP, 1.3, dash="6 4")
    r0, r1 = P(-19.75, 0)[0], P(-13.23, 0)[0]
    s.rect(r0, top, r1 - r0, bot - top, "#cfe2f0", C_STRIP, 1.2)
    for i in range(20):
        yy = top + 10 + i * 31
        s.path([(r1, yy), (r1 + 5, yy)], C_STRIP, 1.1)
    s.text(P(0, 0)[0], top - 10, "digit strip, 44.5 wide", "s", "middle", C_STRIP)

    # body
    s.rect(P(-26, 38.5)[0], P(-26, 38.5)[1], 52 * S, 77 * S, "none", C_EDGE, 2.4, rx=5)
    s.rect(P(-22.52, 35.5)[0], P(-22.52, 35.5)[1], 45.04 * S, 71 * S,
           "none", C_EDGE, 1.6)

    # rear pocket + cable slot
    o = P(-21.49, 1.33)
    s.rect(o[0], o[1], 42.97 * S, 24.33 * S, "#fdf2f3", C_WARN, 1.4, dash="5 4")
    s.text(P(0, -8.0)[0], P(0, -8.0)[1], "rear pocket 43 \u00d7 24",
           "d", "middle", C_WARN)
    s.text(P(0, -12.0)[0], P(0, -12.0)[1], "does NOT go through",
           "d", "middle", C_WARN)

    # key channels, right across the body and out through both side walls
    for sy in (28, -28):
        q = P(-26, sy + 3.5)
        s.rect(q[0], q[1], 52 * S, 7 * S, "#ffffff", C_EDGE, 1.5, dash="3 3")
        lx = 2.0 if sy > 0 else -20.5
        s.text(P(lx, sy)[0], P(0, sy)[1] + 4, "key channel, 7 wide",
               "d", "start", C_EDGE)

    # motor, bolted to the posts at 45 degrees
    POSTS = ((12.419, 4.957), (-12.474, 29.851))
    c = P(0.01, 17.43)
    s.circle(c[0], c[1], 14 * S, "#fdf1e1", C_MOTOR, 1.6, dash="6 4")
    s.path([P(*POSTS[0]), P(*POSTS[1])], C_MOTOR, 1.4, dash="5 4")
    s.path([(P(14.0, 17.43)[0], P(0, 17.43)[1]), (515, P(0, 17.43)[1])],
           C_MOTOR, 1.1, dash="3 3")
    s.text(522, P(0, 17.43)[1] - 4, "28BYJ-48 can \u230028",
           "d", "start", C_MOTOR)
    s.text(522, P(0, 17.43)[1] + 12,
           "2.6 mm in front of the key channels", "d", "start", C_MOTOR)

    # front plate bores
    for sx in (-24.231, 24.231):
        for sy in (-29.915, 29.915):
            p = P(sx, sy)
            s.circle(p[0], p[1], 1 * S, "#ffffff", C_EDGE, 1.6)

    # back-wall through holes
    for hx in (-17.5, 17.5):
        p = P(hx, 17.0)
        s.circle(p[0], p[1], 2.5 * S, "#ffffff", C_NOTE, 1.6, dash="4 3")

    # motor posts
    for px, py in POSTS:
        p = P(px, py)
        s.circle(p[0], p[1], 3 * S, "#f7e3c6", C_MOTOR, 2.0)
        s.circle(p[0], p[1], 1 * S, "#ffffff", C_MOTOR, 1.4)


    # pinion, in mesh
    g = P(-5.649, 11.776)
    s.circle(g[0], g[1], 10.281 * S, "#d8efe9", C_GEAR, 2.2)
    s.circle(g[0], g[1], 8.81 * S, "none", C_GEAR, 1.1, dash="4 3")
    s.circle(g[0], g[1], 2.5 * S, "#ffffff", C_GEAR, 1.6)

    # balloons
    KX = 700
    tags = [
        (12.419, 4.957, C_MOTOR,
         ["\u23006 posts with \u23002 pilot holes, at +12.42, +4.96 and",
          "\u221212.47, +29.85.  35.2 apart \u2014 the 28BYJ-48 ear pitch."]),
        (-12.474, 29.851, C_MOTOR,
         ["The ear line runs at 45\u00b0, so the motor sits turned,",
          "not square to the case.  Tops at Z +1.73."]),
        (-5.649, 11.776, C_GEAR,
         ["The shaft lands at \u22125.68, +11.75.  Gear.stl's centre is",
          "\u22125.65, +11.78 \u2014 0.04 mm out, and in mesh by 0.27 mm."]),
        (-17.5, 17.0, C_NOTE,
         ["2\u00d7 \u23005.0 right through the back wall, 35.0 apart.",
          "Not the motor mount \u2014 they take mounting screws."]),
        (-24.231, 29.915, C_EDGE,
         ["4\u00d7 \u23002.0, 4 mm deep, at \u00b124.23, \u00b129.92.",
          "The front plate screws into these."]),
        (-10.0, -10.8, C_WARN,
         ["The rear pocket stops 0.40 mm short of the outside.",
          "Cut or drill it open or the wiring has no way out."]),
        (-24.5, -28.0, C_EDGE,
         ["Two 7 \u00d7 5 channels at y = \u00b128 run the full width and "
          "open",
          "through both side walls.  The connector keys live here."]),
        (-16.5, -24.0, C_STRIP,
         ["Rack rib: 6.5 wide, 3 proud of the back of the strip, tips at",
          "x = \u221213.23.  Pitch 4.60 mm, 12 teeth per turn of the pinion."]),
    ]
    for i, (px, py, col, lines) in enumerate(tags, 1):
        by = 186 + (i - 1) * 64
        p = P(px, py)
        s.path([(p[0], p[1]), (120, by)], col, 1.1, dash="3 3")
        s.circle(120, by, 12, "#ffffff", col, 1.8)
        s.text(120, by + 4, str(i), "bn", "middle", col)
        s.circle(KX + 12, by, 12, "#ffffff", col, 1.8)
        s.text(KX + 12, by + 4, str(i), "bn", "middle", col)
        for j, ln in enumerate(lines):
            s.text(KX + 34, by - 4 + j * 16, ln, "s")

    # what the case does not give you
    s.rect(KX, 700, 600, 132, "#fdf2f3", C_WARN, 1.7, rx=6)
    s.text(KX + 18, 726, "WHAT THE CASE DOES NOT GIVE YOU", "cap",
           color=C_WARN)
    for i, ln in enumerate([
        "There is no boss, clip or pocket anywhere inside for the homing",
        "microswitch, the WS2812B or the cabling \u2014 the two motor posts "
        "are the only",
        "features in the cavity.  Plan on gluing the switch to a side wall "
        "where the",
        "end of the strip will trip it, and the pixel behind the window.",
    ]):
        s.text(KX + 18, 750 + i * 17, ln, "s")

    swatch_key_h(s, 60, 952, [
        (C_PLA, "printed part"),
        ("#f7e3c6", "28BYJ-48 and its posts"),
        ("#d8efe9", "pinion"),
        ("#cfe2f0", "rack rib on the strip"),
        ("#fdf2f3", "needs work before it fits"),
    ])
    s.save("assembly-body-map.svg")


# ===================================================================== 3 ===
def layout():
    W, H = 1500, 890
    s = Svg(W, H, "The whole clock \u2014 four axes and where the electronics go",
            "Front elevation to scale, strips drawn at the digit-0 end of "
            "travel.  Bodies butt together on 52 mm centres.")

    S, OX, OY = 1.04, 430, 470
    def P(x, y):
        return OX + x * S, OY - y * S

    labels = ["hour tens", "hour units", "min tens", "min units"]
    centres = [(i - 1.5) * 52 for i in range(4)]

    for cx in centres:                                   # strips first
        a = P(cx - 22.25, 39.5); b = P(cx + 22.25, -310.5)
        s.rect(a[0], a[1], b[0] - a[0], b[1] - a[1], "#eaf2f8", C_STRIP, 1.2)
    for i, cx in enumerate(centres):                     # then the bodies
        c = P(cx - 26, 38.5)
        s.rect(c[0], c[1], 52 * S, 77 * S, "#ffffff", C_EDGE, 2.2, rx=3)
        wn = P(cx - 20, 23.3)
        s.rect(wn[0], wn[1], 40 * S, 46.6 * S, "none", C_EDGE, 1.3)
        s.text(P(cx, 44)[0], P(cx, 44)[1], labels[i], "d", "middle", C_NOTE)
    for cx in centres:                                   # digits over the top
        for d in range(10):
            p = P(cx, -30 * d)
            hidden = abs(-30 * d) < 23.3 or abs(-30 * d) > 38.5
            if -30 * d < 38.5 and -30 * d > -38.5 and abs(-30 * d) > 23.3:
                s.text(p[0], p[1] + 4, str(d), "s", "middle", "#b9ccdb")
            else:
                s.text(p[0], p[1] + 4, str(d), "t" if d == 0 else "s",
                       "middle", C_STRIP)
    for cx in centres:                                   # switch and LED
        sw = P(cx - 12.5, 29.9)
        s.rect(sw[0] - 7, sw[1] - 5, 14, 10, "#efe4fa", C_ELEC, 1.4)
        ld = P(cx + 12.4, 5)
        s.circle(ld[0], ld[1], 5, "#efe4fa", C_ELEC, 1.4)
    for j in range(3):                                   # connector keys
        jx = (j - 1) * 52
        for yv in (28, -28):
            k = P(jx - 16, yv)
            s.rect(k[0], k[1] - 3, 32 * S, 6, "#dfe6ec", C_EDGE, 1.3)
    s.text(P(0, 0)[0], P(0, 34)[1], "", "s", "middle")

    # travel + envelope
    s.dim_v(P(0, 39.5)[1], P(0, 309.5)[1], P(-26, 0)[0] - 40,
            "270 mm of travel")
    for yv, txt in ((309.5, "top of the strip when the clock shows 9"),
                    (39.5, "top of the strip at 0 \u2014 level with the body top"),
                    (-40.5, "bottom of the strip when it shows 9"),
                    (-310.5, "bottom of the strip at 0")):
        yy = P(0, yv)[1]
        s.path([(P(-120, 0)[0], yy), (P(120, 0)[0], yy)], C_DIM, 1.1, dash="5 4")
        s.text(P(120, 0)[0] + 10, yy + 4, txt, "d")
    s.text(P(-120, 0)[0] - 10, P(0, 332)[1], "you need 620 mm of clear height",
           "s", "end", C_NOTE)
    s.text(P(-120, 0)[0] - 10, P(0, 318)[1], "for the strips to sweep through",
           "s", "end", C_NOTE)
    s.text(P(-120, 0)[0] - 10, P(0, 10)[1],
           "greyed digits are behind the body", "d", "end", C_NOTE)
    s.text(P(-120, 0)[0] - 10, P(0, -2)[1],
           "at this moment, not visible", "d", "end", C_NOTE)
    s.text(P(-120, 0)[0] - 10, P(0, -26)[1],
           "connectorLarge.stl keys,", "d", "end", C_NOTE)
    s.text(P(-120, 0)[0] - 10, P(0, -38)[1],
           "two per joint", "d", "end", C_NOTE)

    # electronics
    bx, by = 960, 150
    s.rect(bx, by, 500, 620, "#fbfcfd", C_EDGE, 1.6, rx=8)
    s.text(bx + 20, by + 30, "ON THE BACKING BOARD, BEHIND THE BODIES", "cap")
    items = [
        (C_EDGE, "5 V 3 A supply",
         "barrel jack, 1000 \u00b5F across the rail"),
        (C_EDGE, "ESP32-S2 (v2) or Arduino Nano (v1)",
         "with the DS3231 on I\u00b2C, or the GPS on v1"),
        (C_ELEC, "4\u00d7 74HC595",
         "daisy-chained, 100 nF across each one"),
        (C_ELEC, "4\u00d7 ULN2003 board",
         "one per motor, mounted as close to it as the wires allow"),
        (C_ELEC, "4\u00d7 homing microswitch",
         "on the \u23006 post at the top of each body"),
        (C_ELEC, "4\u00d7 WS2812B",
         "on the \u23006 post behind each window"),
        (C_EDGE, "2\u00d7 pushbutton",
         "SW1 mode, SW2 held at power-on for summer time"),
    ]
    for i, (col, t, sub) in enumerate(items):
        yy = by + 62 + i * 78
        s.rect(bx + 20, yy, 460, 60, "#ffffff", col, 1.5, rx=5)
        s.text(bx + 34, yy + 25, t, "t")
        s.text(bx + 34, yy + 44, sub, "s", color=C_NOTE)

    s.text(bx, by + 648, "The case has no cable exit as published: open the "
                         "0.4 mm skin behind the rear", "s")
    s.text(bx, by + 666, "pocket to get the wiring out.  The circuit itself "
                         "is in Docs/v1-wiring-diagram.svg and", "s")
    s.text(bx, by + 684, "Docs/v2-wiring-diagram.svg \u2014 this drawing only "
                         "says where the parts sit.", "s")

    s.text(40, 850, "Four bodies side by side come to 208 mm wide.  Gang them "
                    "with connectorLarge.stl through the side-wall slots, then "
                    "screw the lot to a backing board.", "s")
    s.save("assembly-layout.svg")


if __name__ == "__main__":
    stack()
    body_map()
    layout()
