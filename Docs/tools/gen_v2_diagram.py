#!/usr/bin/env python3
"""StepperClock v2 wiring diagram: the blue box, one digit case, and the two plugs between them."""
import sys

W, H = 1700, 1270
C5V, C3V3, CGND = "#d7263d", "#7b2cbf", "#1d1d1f"
CSIG, CMOT, CLED = "#1b6ca8", "#c77914", "#1f8a7a"
CBOX, CEDGE, CNOTE = "#f4f6f8", "#44515e", "#707a86"

o = []
def add(s): o.append(s)
def esc(t): return t.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")

def lbl(x, y, t, cls="t-pins", anchor="start", color=None):
    c = f' style="fill:{color}"' if color else ""
    add(f'<text x="{x:.0f}" y="{y:.0f}" text-anchor="{anchor}" class="{cls}"{c}>{esc(t)}</text>')

def box(x, y, w, h, title, sub=None, fill=CBOX):
    add(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="8" fill="{fill}" stroke="{CEDGE}" stroke-width="2"/>')
    lbl(x + w / 2, y + 24, title, "t-title", "middle")
    if sub: lbl(x + w / 2, y + 42, sub, "t-sub", "middle")

def wire(pts, color=CSIG, w=2.3):
    d = " ".join(("M" if i == 0 else "L") + f"{p[0]:.0f} {p[1]:.0f}" for i, p in enumerate(pts))
    add(f'<path d="{d}" fill="none" stroke="{color}" stroke-width="{w}" stroke-linejoin="round" stroke-linecap="round"/>')

def dot(x, y, color=CGND, r=4):
    add(f'<circle cx="{x:.0f}" cy="{y:.0f}" r="{r}" fill="{color}"/>')

def pin(x, y, side="l"):
    add(f'<rect x="{x-11 if side=="l" else x}" y="{y-7}" width="11" height="14" fill="{CEDGE}"/>')

def rail(x, y, color, text, label=True):
    wire([(x, y), (x, y - 16)], color, 2.3)
    add(f'<path d="M{x-8} {y-16} L{x+8} {y-16} L{x} {y-28} Z" fill="{color}"/>')
    if label: lbl(x + 13, y - 18, text, "t-net", color=color)

def v5(x, y, label=True):  rail(x, y, C5V, "+5 V", label)
def v33(x, y, label=True): rail(x, y, C3V3, "+3.3 V", label)

def gnd(x, y, label=False):
    wire([(x, y), (x, y + 14)], CGND, 2.3)
    for i, hw in enumerate((11, 7, 3.5)):
        yy = y + 14 + i * 5
        add(f'<path d="M{x-hw} {yy} L{x+hw} {yy}" stroke="{CGND}" stroke-width="2.3" stroke-linecap="round"/>')
    if label: lbl(x + 16, y + 22, "GND", "t-net")

def res(x, y, h=24, color=CGND):
    add(f'<rect x="{x-11}" y="{y}" width="22" height="{h}" rx="3" fill="#ffffff" stroke="{color}" stroke-width="2.1"/>')

def hres(x, y, text, color=CSIG, w=34, dy=-12):
    """A resistor, fuse or similar lying in a horizontal wire."""
    add(f'<rect x="{x-w/2:.0f}" y="{y-8}" width="{w}" height="16" rx="3" fill="#ffffff" stroke="{color}" stroke-width="2.1"/>')
    lbl(x, y + dy, text, "t-pins", "middle")

def panel(x, y, w, h, title, sub, color):
    add(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="14" fill="#fcfdfe" stroke="{color}" stroke-width="3"/>')
    lbl(x + 22, y + 30, title, "t-panel", color=color)
    lbl(x + 22, y + 50, sub, "t-sub")

# ------------------------------------------------------------------- canvas
add(f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}" '
    f'font-family="Segoe UI, Helvetica, Arial, sans-serif">')
add('''<style>
 .t-h1{font-size:30px;font-weight:700;fill:#14181d}
 .t-h2{font-size:14.5px;fill:#707a86}
 .t-title{font-size:15px;font-weight:700;fill:#14181d}
 .t-sub{font-size:11.5px;fill:#707a86}
 .t-pin{font-size:12.5px;font-weight:700;fill:#14181d}
 .t-pins{font-size:11px;fill:#44515e}
 .t-net{font-size:10.5px;font-weight:700}
 .t-note{font-size:12.5px;fill:#44515e}
 .t-cap{font-size:11.5px;font-weight:700;fill:#707a86;letter-spacing:.09em}
 .t-panel{font-size:18px;font-weight:700}
</style>''')
add(f'<rect width="{W}" height="{H}" fill="#ffffff"/>')
lbl(40, 48, "StepperClock v2 \u2014 Wiring Diagram", "t-h1")
lbl(40, 74, "Left: the blue box, once. Right: one digit case, built four times. Between them: two 6-pin plugs for each digit.", "t-h2")

BLUE = "#0b3f94"
panel(40, 100, 975, 750, "In the blue box", "Resistors, fuses and the level shifter sit on the 50 x 70 mm perfboard", BLUE)
panel(1165, 100, 495, 750, "In each digit case", "The 74HC595 sits on its own small perfboard", CEDGE)

# --------------------------------------------------------------- 5 V supply
box(65, 200, 165, 104, "USB-C socket")
lbl(218, 254, "VBUS", "t-pins", "end"); lbl(218, 288, "GND", "t-pins", "end")
pin(230, 250, "r"); pin(230, 284, "r")
wire([(241, 250), (1015, 250)], C5V, 3)
wire([(241, 284), (262, 284)], CGND); gnd(262, 284)
lbl(67, 322, "5 V 3 A supply. The socket needs a 5.1 k\u03a9", "t-pins", color=CNOTE)
lbl(67, 337, "resistor on CC1 and on CC2.", "t-pins", color=CNOTE)
dot(330, 250, C5V)
wire([(330, 250), (330, 266)], C5V)
add(f'<rect x="314" y="266" width="32" height="7" fill="{C5V}"/><rect x="314" y="279" width="32" height="7" fill="{CGND}"/>')
wire([(330, 286), (330, 292)], CGND); gnd(330, 292)
lbl(352, 281, "1000 \u00b5F", "t-pins")
hres(870, 250, "F1 to F4: resettable fuse 0.5 A, one for each digit", C5V, 40, -14)

# ------------------------------------------------------------------- ESP32
EX, EY, EW, EH = 420, 340, 225, 490
box(EX, EY, EW, EH, "", None)
lbl(EX + EW / 2, 560, "ESP32-S2", "t-title", "middle")
lbl(EX + EW / 2, 578, "LOLIN S2 Mini", "t-sub", "middle")
dot(532, 250, C5V)
wire([(532, 250), (532, 340)], C5V)
add('<path d="M521 280 L543 280 L532 298 Z" fill="#d7263d"/><path d="M521 300 L543 300" stroke="#d7263d" stroke-width="3"/>')
lbl(552, 288, "1N5819", "t-pins"); lbl(552, 302, "stripe towards the ESP32", "t-pins", color=CNOTE)
lbl(532, 358, "VBUS", "t-pin", "middle")
def esp_r(y, io, fn):
    pin(EX + EW, y, "r"); lbl(EX + EW - 10, y + 5, io, "t-pin", "end"); lbl(EX + EW - 62, y + 5, fn, "t-pins", "end")
def esp_l(y, io, fn):
    pin(EX, y, "l"); lbl(EX + 10, y + 5, io, "t-pin"); lbl(EX + 52, y + 5, fn, "t-pins")

esp_r(385, "IO5", "HOME (4 pins)")
esp_r(425, "IO3", "LED data")
esp_r(605, "IO7", "SER"); esp_r(685, "IO9", "SRCLK"); esp_r(725, "IO11", "RCLK"); esp_r(805, "IO14", "OE")
wire([(656, 385), (1015, 385)]); lbl(672, 379, "IO5 = digit 1, IO6 = digit 2, IO12 = digit 3, IO13 = digit 4", "t-pins")

# ----------------------------------------------------------- level shifter
box(712, 402, 120, 112, "", None, "#e8eefb")
lbl(772, 446, "Level shifter", "t-pin", "middle"); lbl(772, 462, "3.3 V to 5 V", "t-pins", "middle")
wire([(656, 425), (701, 425)], CLED)
for y, l, r in ((425, "LV1", "HV1"), (482, "LV", "HV")):
    pin(712, y, "l"); pin(832, y, "r"); lbl(717, y + 5, l, "t-pin"); lbl(827, y + 5, r, "t-pin", "end")
wire([(701, 482), (684, 482)], C3V3); v33(684, 482, False)
wire([(772, 514), (772, 518)], CGND); gnd(772, 518); lbl(772, 505, "GND", "t-pins", "middle")
wire([(843, 425), (1015, 425)], CLED)
hres(945, 425, "330 \u03a9", CLED)
dot(868, 425, CLED)
wire([(868, 425), (868, 482)], CLED); res(868, 441, 26, CLED); lbl(884, 458, "1 k\u03a9", "t-pin")
wire([(843, 482), (868, 482)], C5V); dot(868, 482, C5V)
wire([(868, 482), (868, 512)], C5V); lbl(868, 527, "+5 V", "t-net", "middle", C5V)

# ------------------------------------------------------- signals to the plug
wire([(656, 605), (1015, 605)]); wire([(656, 685), (1015, 685)]); wire([(656, 725), (1015, 725)])
for y in (605, 685, 725): hres(760, y, "100 \u03a9")
wire([(656, 805), (1015, 805)])
wire([(1015, 465), (925, 465)], CLED)
lbl(1006, 482, "to LED IN of the next digit", "t-pins", "end")
wire([(1015, 645), (925, 645)]); lbl(1006, 662, "to SER IN of the next digit", "t-pins", "end")
wire([(1015, 300), (985, 300)], CGND); gnd(985, 300)
wire([(1015, 345), (900, 345)], C3V3); v33(900, 345)
wire([(1015, 765), (985, 765)], CGND); gnd(985, 765)

# --------------------------------------------------------- left of the ESP32
box(65, 380, 185, 128, "DS3231 clock module", None)
for nm, y in (("VCC", 422), ("GND", 446), ("SDA", 470), ("SCL", 494)):
    lbl(238, y + 5, nm, "t-pins", "end"); pin(250, y, "r")
wire([(261, 422), (290, 422)], C3V3); v33(290, 422)
wire([(261, 446), (318, 446)], CGND); gnd(318, 446)
wire([(261, 470), (300, 470), (300, 488), (409, 488)]); wire([(261, 494), (280, 494), (280, 518), (409, 518)])
esp_l(488, "IO33", "SDA"); esp_l(518, "IO35", "SCL")

def switch(x0, x1, y, color=CSIG):
    m = (x0 + x1) / 2
    wire([(x0, y), (m - 16, y)], color); wire([(m + 16, y), (x1, y)], color)
    dot(m - 16, y, color, 3.5); dot(m + 16, y, color, 3.5); wire([(m - 16, y), (m + 13, y - 14)], color)
for y, io, nm, what in ((610, "IO16", "MODE", "time / temperature"), (670, "IO18", "SETUP", "hold 3 s for Wi-Fi setup")):
    esp_l(y, io, nm); switch(110, 409, y); wire([(110, y), (90, y)], CGND); gnd(90, y)
    lbl(122, y + 22, nm + " button: " + what, "t-pins")
esp_l(755, "3V3", "out"); wire([(409, 755), (360, 755)], C3V3); v33(360, 755)
lbl(346, 759, "feeds everything marked +3.3 V", "t-pins", "end", C3V3)
esp_l(795, "GND", ""); wire([(409, 795), (360, 795)], CGND); gnd(360, 795)

# -------------------------------------------------------------------- plugs
def plug(y0, name, sub, rows):
    add(f'<rect x="1015" y="{y0}" width="150" height="{rows[-1][0] - rows[0][0] + 44}" rx="6" fill="#2b2f36"/>')
    lbl(1090, y0 - 24, name, "t-title", "middle"); lbl(1090, y0 - 8, sub, "t-sub", "middle")
    for i, (y, nm, col) in enumerate(rows):
        add(f'<circle cx="1034" cy="{y}" r="10" fill="{col}"/>')
        lbl(1034, y + 4, str(i + 1), "t-net", "middle", "#ffffff")
        lbl(1052, y + 4, nm, "t-pin", color="#ffffff")
PA = [(250, "+5 V fused", C5V), (300, "GND", "#777777"), (345, "+3.3 V", C3V3), (385, "HOME", CSIG), (425, "LED IN", CLED), (465, "LED OUT", CLED)]
PB = [(605, "SER IN", CSIG), (645, "SER OUT", CSIG), (685, "SRCLK", CSIG), (725, "RCLK", CSIG), (765, "GND", "#777777"), (805, "OE", CSIG)]
plug(228, "Plug A: power", "socket on the box side", PA)
plug(583, "Plug B: signals", "socket on the digit side", PB)

# --------------------------------------------------------------- digit case
wire([(1165, 250), (1215, 250)], C5V, 3); v5(1215, 250); lbl(1270, 233, "motor board and LED", "t-pins")
wire([(1165, 300), (1215, 300)], CGND); gnd(1215, 300)
wire([(1165, 345), (1262, 345)], C3V3); v33(1262, 345); lbl(1322, 328, "74HC595", "t-pins")
switch(1165, 1350, 385); wire([(1350, 385), (1362, 385)], CGND); gnd(1362, 385)
lbl(1378, 389, "homing switch, C and NO", "t-pins")
box(1430, 408, 170, 78, "", None)
lbl(1532, 442, "WS2812B", "t-title", "middle"); lbl(1532, 460, "1 or 2 pixels", "t-sub", "middle")
for y, n in ((425, "DIN"), (465, "DOUT")):
    pin(1430, y, "l"); lbl(1436, y + 5, n, "t-pin"); wire([(1165, y), (1419, y)], CLED)
wire([(1600, 425), (1625, 425)], C5V); v5(1625, 425, False)
wire([(1600, 465), (1625, 465)], CGND); gnd(1625, 465)

box(1320, 560, 150, 270, "", None)
lbl(1395, 582, "74HC595", "t-title", "middle")
wire([(1395, 560), (1395, 548)], C3V3); v33(1395, 548, False)
lbl(1408, 532, "+3.3 V to pins 16 and 10, 100 nF to GND", "t-pins")
for y, n in ((605, "14 SER"), (645, "9 QH\u2032"), (685, "11 SRCLK"), (725, "12 RCLK"), (765, "8 GND"), (805, "13 OE")):
    pin(1320, y, "l"); lbl(1326, y + 5, n, "t-pins"); wire([(1165, y), (1309, y)], CGND if y == 765 else CSIG)
wire([(1200, 805), (1200, 838)], C3V3); dot(1200, 805, C3V3)
add(f'<rect x="1190" y="811" width="20" height="20" rx="3" fill="#ffffff" stroke="{C3V3}" stroke-width="2.1"/>')
lbl(1216, 826, "10 k\u03a9 to +3.3 V", "t-pins", color=C3V3)

box(1540, 590, 105, 190, "ULN2003", "board")
for i, (y, q) in enumerate(((650, "QB 1"), (680, "QC 2"), (710, "QD 3"), (740, "QE 4"))):
    pin(1470, y, "r"); lbl(1464, y + 5, q, "t-pins", "end")
    pin(1540, y, "l"); lbl(1546, y + 5, f"IN{i+1}", "t-pin"); wire([(1481, y), (1529, y)], CMOT)
wire([(1592, 590), (1592, 582)], C5V); v5(1592, 582, False)
wire([(1592, 780), (1592, 784)], CGND); gnd(1592, 784)
lbl(1645, 830, "28BYJ-48 plugs into the board", "t-pins", "end", CMOT)

# ---------------------------------------------------- how digits are linked
lbl(40, 896, "WHAT DIFFERS FROM DIGIT TO DIGIT", "t-cap")
cols = [40, 190, 350, 520, 690]
rows = [("", "Digit 1", "Digit 2", "Digit 3", "Digit 4"),
        ("Shows", "tens of hours", "hours", "tens of minutes", "minutes"),
        ("SER IN from", "IO7", "SER OUT of digit 1", "SER OUT of digit 2", "SER OUT of digit 3"),
        ("LED IN from", "level shifter", "LED OUT of digit 1", "LED OUT of digit 2", "LED OUT of digit 3"),
        ("HOME to", "IO5", "IO6", "IO12", "IO13"),
        ("+5 V through", "F1", "F2", "F3", "F4")]
for r, row in enumerate(rows):
    y = 926 + r * 30
    if r: add(f'<path d="M40 {y-20} H850" stroke="#d5dbe1" stroke-width="1"/>')
    for c, t in enumerate(row):
        lbl(cols[c], y, t, "t-pin" if r == 0 or c == 0 else "t-note")
lbl(40, 1118, "SRCLK, RCLK, OE, GND and +3.3 V go to all four digits. SER OUT and LED OUT of digit 4 stay open.", "t-note")
lbl(40, 1138, "Digit 1 is on the left, seen from the front.", "t-note")

lbl(40, 1184, "WIRES", "t-cap")
for i, t in enumerate(("USB-C socket to perfboard: 20 to 22 AWG. +5 V and GND to each digit: 24 to 26 AWG. Signals: 26 to 28 AWG.",
                       "Plugs: 6-pin JST-SM pairs or similar, which fit only one way round. They must pass the 18 x 13 mm hole in the case.",
                       "Give plug A its socket on the box side and plug B on the digit side. Then the two cannot be swapped.")):
    lbl(40, 1206 + i * 20, t, "t-note")

lbl(890, 896, "NOTES", "t-cap")
notes = [
 "1  Level shifter: the 4-channel module with J1 transistors and 10 k\u03a9 resistors (marked 103). Those resistors are too weak for",
 "    the fast LED signal, so add 1 k\u03a9 between HV1 and HV. Channels 2 to 4 stay open. Keep its lead to digit 1 short.",
 "    A 74AHCT125 works as well, without the 1 k\u03a9.",
 "2  The 74HC595s run from 3.3 V, not 5 V: at 5 V they would not read the ESP32's 3.3 V signals reliably.",
 "3  The 10 k\u03a9 at OE is meant to keep all motors off until the ESP32 is ready.",
 "4  A resettable fuse for each digit limits the current through its thin wires. Hold 0.5 A, trip about 1 A.",
 "5  The diode keeps a computer on the ESP32's own USB socket from feeding the motors. Still unplug the clock first.",
 "6  Clock module at 3.3 V: a rechargeable LIR2032 would never charge. Use a CR2032 and remove resistor R5 (marked 201)",
 "    or the diode beside it, so that nothing can try to charge the cell.",
 "7  If the USB-C supply switches off when you plug in, use 470 \u00b5F instead of 1000 \u00b5F.",
 "8  Connect all grounds, and check +5 V against GND with a meter before the first power-on.",
]
for i, t in enumerate(notes): lbl(890 if t[0] != " " else 906, 922 + i * 21, t.strip(), "t-note")

lx = 890
for col, t in ((C5V, "+5 V"), (C3V3, "+3.3 V"), (CGND, "GND"), (CSIG, "signal"), (CLED, "LED data"), (CMOT, "motor")):
    wire([(lx, 1190), (lx + 34, 1190)], col, 3); lbl(lx + 42, 1194, t, "t-note"); lx += 120

add("</svg>")
out = sys.argv[1] if len(sys.argv) > 1 else "Docs/v2-wiring-diagram.svg"
open(out, "w", encoding="utf-8", newline="\n").write("\n".join(o) + "\n")
print(out)
