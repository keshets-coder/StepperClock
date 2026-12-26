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
lbl(40, 74, "Left: the blue box, once. Right: one digit case, built four times. Between them: a 5-pin and a 4-pin plug for each digit.", "t-h2")

BLUE = "#0b3f94"
panel(40, 100, 975, 750, "In the blue box", "Resistors, fuses, diode and level shifter sit on the 50 x 70 mm perfboard. One 74HC595 board for each digit", BLUE)
panel(1165, 100, 495, 750, "In each digit case", "Motor, driver board, light and homing switch", CEDGE)

# --------------------------------------------------------------- 5 V supply
box(65, 200, 165, 104, "USB-C board")
lbl(218, 254, "+", "t-pin", "end"); lbl(218, 288, "\u2212", "t-pin", "end")
pin(230, 250, "r"); pin(230, 284, "r")
wire([(241, 250), (1015, 250)], C5V, 3)
wire([(241, 284), (262, 284)], CGND); gnd(262, 284)
lbl(67, 322, "Leave its pads 1 to 4 open: that is 5 V.", "t-pins", color=CNOTE)
lbl(67, 337, "Charger: 5 V 3 A.", "t-pins", color=CNOTE)
dot(330, 250, C5V)
wire([(330, 250), (330, 266)], C5V)
add(f'<rect x="314" y="266" width="32" height="7" fill="{C5V}"/><rect x="314" y="279" width="32" height="7" fill="{CGND}"/>')
wire([(330, 286), (330, 292)], CGND); gnd(330, 292)
lbl(352, 281, "1000 \u00b5F", "t-pins")
hres(870, 250, "F1 to F4: resettable fuse 0.5 A, one for each digit", C5V, 40, -14)

# ------------------------------------------------------------------- ESP32
EX, EY, EW, EH = 420, 340, 225, 490
box(EX, EY, EW, EH, "", None)
lbl(EX + EW / 2, 560, "ESP32-S3-Zero", "t-title", "middle")
lbl(EX + EW / 2, 578, "Waveshare", "t-sub", "middle")
dot(532, 250, C5V)
wire([(532, 250), (532, 340)], C5V)
add('<path d="M521 280 L543 280 L532 298 Z" fill="#d7263d"/><path d="M521 300 L543 300" stroke="#d7263d" stroke-width="3"/>')
lbl(552, 288, "1N5819", "t-pins"); lbl(552, 302, "stripe towards the ESP32", "t-pins", color=CNOTE)
lbl(532, 358, "5V", "t-pin", "middle")
def esp_r(y, io, fn):
    pin(EX + EW, y, "r"); lbl(EX + EW - 10, y + 5, io, "t-pin", "end"); lbl(EX + EW - 62, y + 5, fn, "t-pins", "end")
def esp_l(y, io, fn):
    pin(EX, y, "l"); lbl(EX + 10, y + 5, io, "t-pin"); lbl(EX + 52, y + 5, fn, "t-pins")

esp_r(385, "IO4", "HOME (4 pins)")
esp_r(425, "IO3", "LED data")
esp_r(605, "IO8", "SER"); esp_r(640, "IO9", "SRCLK"); esp_r(675, "IO10", "RCLK"); esp_r(710, "IO11", "OE")
wire([(656, 385), (1015, 385)]); lbl(672, 379, "IO4 = digit 1, IO5 = digit 2, IO6 = digit 3, IO7 = digit 4", "t-pins")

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

# ------------------------------------------------------- lines to the plugs
wire([(1015, 465), (925, 465)], CLED)
lbl(1006, 482, "to LED IN of the next digit", "t-pins", "end")
wire([(1015, 300), (985, 300)], CGND); gnd(985, 300)

# ----------------------------------------------------------- 74HC595 board
box(790, 572, 150, 262, "", None, "#f3e9f7")
lbl(868, 740, "74HC595", "t-title", "middle"); lbl(868, 756, "purple board", "t-sub", "middle")
lbl(868, 772, "one per digit", "t-sub", "middle")
for y, n in ((605, "SER_IN"), (640, "Clock"), (675, "L_Clock"), (710, "/OE"), (745, "/Reset"), (780, "GND"), (815, "VCC")):
    pin(790, y, "l"); lbl(796, y + 5, n, "t-pins")
for y in (605, 640, 675, 710): wire([(656, y), (779, y)])
for y in (640, 675): hres(728, y, "100 \u03a9", CSIG, 34, -11)
wire([(690, 710), (690, 746)], C3V3); dot(690, 710, C3V3)
add(f'<rect x="680" y="717" width="20" height="20" rx="3" fill="#ffffff" stroke="{C3V3}" stroke-width="2.1"/>')
lbl(662, 760, "10 k\u03a9 to +3.3 V", "t-pins", color=C3V3)
wire([(779, 745), (748, 745), (748, 815)], C3V3); wire([(779, 815), (700, 815)], C3V3); dot(748, 815, C3V3); v33(700, 815)
wire([(779, 780), (766, 780)], CGND); gnd(766, 780)
for y, n in ((640, "B"), (675, "C"), (710, "D"), (745, "E")):
    pin(940, y, "r"); lbl(934, y + 5, n, "t-pin", "end"); wire([(951, y), (1015, y)], CMOT)
pin(940, 800, "r"); lbl(934, 805, "SER_Out", "t-pins", "end"); wire([(951, 800), (985, 800)])
lbl(950, 818, "to SER_IN of", "t-pins"); lbl(950, 832, "next board", "t-pins")

# --------------------------------------------------------- left of the ESP32
box(65, 380, 185, 128, "DS3231 clock module", None)
for nm, y in (("VCC", 422), ("GND", 446), ("SDA", 470), ("SCL", 494)):
    lbl(238, y + 5, nm, "t-pins", "end"); pin(250, y, "r")
wire([(261, 422), (290, 422)], C3V3); v33(290, 422)
wire([(261, 446), (318, 446)], CGND); gnd(318, 446)
wire([(261, 470), (300, 470), (300, 488), (409, 488)]); wire([(261, 494), (280, 494), (280, 518), (409, 518)])
esp_l(488, "IO1", "SDA"); esp_l(518, "IO2", "SCL")

def switch(x0, x1, y, color=CSIG):
    m = (x0 + x1) / 2
    wire([(x0, y), (m - 16, y)], color); wire([(m + 16, y), (x1, y)], color)
    dot(m - 16, y, color, 3.5); dot(m + 16, y, color, 3.5); wire([(m - 16, y), (m + 13, y - 14)], color)
for y, io, nm, what in ((610, "IO12", "MODE", "time / temperature"), (670, "IO13", "SETUP", "hold 3 s for Wi-Fi setup")):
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
PA = [(250, "+5 V fused", C5V), (300, "GND", "#777777"), (385, "HOME", CSIG), (425, "LED IN", CLED), (465, "LED OUT", CLED)]
PB = [(640, "IN1", CMOT), (675, "IN2", CMOT), (710, "IN3", CMOT), (745, "IN4", CMOT)]
plug(228, "Plug A: 5 pins", "socket on the box side", PA)
plug(618, "Plug B: 4 pins", "motor signals", PB)

# --------------------------------------------------------------- digit case
wire([(1165, 250), (1215, 250)], C5V, 3); v5(1215, 250); lbl(1270, 233, "driver board and LED", "t-pins")
wire([(1165, 300), (1215, 300)], CGND); gnd(1215, 300)
switch(1165, 1350, 385); wire([(1350, 385), (1362, 385)], CGND); gnd(1362, 385)
lbl(1378, 389, "homing switch, C and NO", "t-pins")
box(1430, 408, 170, 78, "", None)
lbl(1532, 442, "WS2812B", "t-title", "middle"); lbl(1532, 460, "1 or 2 pixels", "t-sub", "middle")
for y, n in ((425, "DIN"), (465, "DOUT")):
    pin(1430, y, "l"); lbl(1436, y + 5, n, "t-pin"); wire([(1165, y), (1419, y)], CLED)
wire([(1600, 425), (1625, 425)], C5V); v5(1625, 425, False)
wire([(1600, 465), (1625, 465)], CGND); gnd(1625, 465)

box(1320, 600, 180, 190, "", None, "#eaf5ee")
lbl(1420, 690, "ULN2003", "t-title", "middle"); lbl(1420, 707, "driver board", "t-sub", "middle")
for i, y in enumerate((640, 675, 710, 745)):
    pin(1320, y, "l"); lbl(1326, y + 5, f"IN{i+1}", "t-pin"); wire([(1165, y), (1309, y)], CMOT)
lbl(1410, 618, "+", "t-pin", "middle"); wire([(1410, 600), (1410, 588)], C5V); v5(1410, 588)
lbl(1410, 783, "\u2212", "t-pin", "middle"); wire([(1410, 790), (1410, 796)], CGND); gnd(1410, 796)
add(f'<circle cx="1590" cy="692" r="42" fill="{CBOX}" stroke="{CEDGE}" stroke-width="2"/>')
lbl(1590, 690, "28BYJ-48", "t-pin", "middle"); lbl(1590, 706, "motor, 5 V", "t-pins", "middle")
for k in range(5): wire([(1500, 676 + k * 8), (1550, 676 + k * 8)], CMOT, 1.6)
lbl(1183, 832, "Solder the wires to the driver board. Leave its small jumper on.", "t-pins")

# ---------------------------------------------------- how digits are linked
lbl(40, 896, "WHAT DIFFERS FROM DIGIT TO DIGIT", "t-cap")
cols = [40, 190, 350, 520, 690]
rows = [("", "Digit 1", "Digit 2", "Digit 3", "Digit 4"),
        ("Shows", "tens of hours", "hours", "tens of minutes", "minutes"),
        ("SER_IN from", "IO8", "SER_Out of board 1", "SER_Out of board 2", "SER_Out of board 3"),
        ("LED IN from", "level shifter", "LED OUT of digit 1", "LED OUT of digit 2", "LED OUT of digit 3"),
        ("HOME to", "IO4", "IO5", "IO6", "IO7"),
        ("+5 V through", "F1", "F2", "F3", "F4")]
for r, row in enumerate(rows):
    y = 926 + r * 30
    if r: add(f'<path d="M40 {y-20} H850" stroke="#d5dbe1" stroke-width="1"/>')
    for c, t in enumerate(row):
        lbl(cols[c], y, t, "t-pin" if r == 0 or c == 0 else "t-note")
lbl(40, 1118, "Clock, L_Clock, /OE, GND and +3.3 V go to all four 74HC595 boards. SER_Out of board 4 and LED OUT of digit 4 stay open.", "t-note")
lbl(40, 1138, "Digit 1 is on the left, seen from the front.", "t-note")

lbl(40, 1184, "WIRES", "t-cap")
for i, t in enumerate(("USB-C board to perfboard: 20 to 22 AWG. +5 V and GND to each digit: 24 to 26 AWG. Signals: 26 to 28 AWG.",
                       "Plugs: JST-SM pairs or similar, which fit only one way round. Fit their housings after the wires are out of the case.",
                       "With 5 and 4 pins, the two plugs cannot be swapped.")):
    lbl(40, 1206 + i * 20, t, "t-note")

lbl(890, 896, "NOTES", "t-cap")
notes = [
 "1  Level shifter: the 4-channel module with J1 transistors and 10 k\u03a9 resistors (marked 103). Those resistors are too weak for",
 "    the fast LED signal, so add 1 k\u03a9 between HV1 and HV. Channels 2 to 4 stay open. Keep its lead to digit 1 short.",
 "    A 74AHCT125 works as well, without the 1 k\u03a9.",
 "2  The 74HC595 boards run from 3.3 V, not 5 V. Solder 100 nF between VCC and GND on each. Pins A, F, G and H stay empty.",
 "3  One 10 k\u03a9 at /OE serves all four boards. It is meant to keep all motors off until the ESP32 is ready.",
 "4  A resettable fuse for each digit limits the current through its thin wires. Hold 0.5 A, trip about 1 A.",
 "5  The diode keeps a computer on the ESP32's own USB socket from feeding the motors. Still unplug the clock first.",
 "6  Clock module at 3.3 V: a rechargeable LIR2032 would never charge. Use a CR2032 and remove resistor R5 (marked 201)",
 "    or the diode beside it, so that nothing can try to charge the cell.",
 "7  USB-C board: cover pads 1 to 4 with tape. Bridging one gives 9 V or more, which would destroy the clock.",
 "8  Measure 5 V at the USB-C board before you connect it. Connect all grounds.",
]
for i, t in enumerate(notes): lbl(890 if t[0] != " " else 906, 922 + i * 21, t.strip(), "t-note")

lx = 890
for col, t in ((C5V, "+5 V"), (C3V3, "+3.3 V"), (CGND, "GND"), (CSIG, "signal"), (CLED, "LED data"), (CMOT, "motor")):
    wire([(lx, 1190), (lx + 34, 1190)], col, 3); lbl(lx + 42, 1194, t, "t-note"); lx += 120

add("</svg>")
out = sys.argv[1] if len(sys.argv) > 1 else "Docs/v2-wiring-diagram.svg"
open(out, "w", encoding="utf-8", newline="\n").write("\n".join(o) + "\n")
print(out)
