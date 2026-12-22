#!/usr/bin/env python3
"""StepperClock v2 wiring diagram: ESP32-S2 + DS3231."""
import sys

W, H = 1680, 1380
C5V, C3V3, CGND = "#d7263d", "#7b2cbf", "#1d1d1f"
CSIG, CMOT, CLED = "#1b6ca8", "#c77914", "#1f8a7a"
CBOX, CEDGE, CNOTE = "#f4f6f8", "#44515e", "#707a86"

o = []
def add(s): o.append(s)
def esc(t): return t.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")

def lbl(x, y, t, cls="t-pins", anchor="start", color=None):
    c = f' fill="{color}"' if color else ""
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
</style>''')
add(f'<rect width="{W}" height="{H}" fill="#ffffff"/>')
lbl(40, 50, "StepperClock v2 \u2014 Wiring Diagram", "t-h1")
lbl(40, 76, "ESP32-S2 \u00b7 DS3231 RTC \u00b7 4\u00d7 74HC595 \u00b7 4\u00d7 ULN2003 + 28BYJ-48 \u00b7 "
            "4\u00d7 WS2812B \u00b7 4\u00d7 homing switch", "t-h2")

# ------------------------------------------------------------- supply/legend
box(40, 108, 158, 92, "5 V DC supply", "3 A regulated")
wire([(198, 142), (250, 142)], C5V, 2.6); v5(250, 142)
wire([(198, 176), (250, 176)], CGND, 2.6); gnd(250, 176)
lbl(56, 182, "barrel jack", "t-pins", color=CNOTE)

box(300, 108, 404, 92, "", None, "#fbfcfd")
lbl(318, 132, "NET SYMBOLS", "t-cap")
v5(344, 176, False);  lbl(356, 166, "5 V rail", "t-note")
v33(452, 176, False); lbl(464, 166, "3.3 V from the ESP32 board", "t-note")
gnd(660, 150, False); lbl(676, 166, "GND", "t-note")

wire([(748, 130), (748, 146)], C5V, 2.2); v5(748, 130, False)
add(f'<rect x="732" y="146" width="32" height="7" fill="{C5V}"/>')
add(f'<rect x="732" y="160" width="32" height="7" fill="{CGND}"/>')
wire([(748, 167), (748, 176)], CGND, 2.2); gnd(748, 176)
lbl(774, 158, "1000 \u00b5F", "t-pins")

# ------------------------------------------------------------------- ESP32
NX, NY, NW, NH = 430, 268, 232, 660
box(NX, NY, NW, NH, "ESP32-S2", "LOLIN S2 Mini \u00b7 3.3 V logic")

L = [("33", 348, "SDA"), ("35", 388, "SCL"),
     ("5", 452, "LS1 home"), ("6", 492, "LS2 home"),
     ("12", 532, "LS3 home"), ("13", 572, "LS4 home"),
     ("16", 632, "SW1 mode"), ("18", 672, "SW2 DST")]
R = [("7", 348, "SER"), ("11", 392, "RCLK"), ("9", 436, "SRCLK"), ("3", 516, "LED data")]
for nm, y, fn in L:
    pin(NX, y, "l"); lbl(NX + 12, y + 5, "IO" + nm, "t-pin"); lbl(NX + 58, y + 5, fn, "t-pins")
for nm, y, fn in R:
    pin(NX + NW, y, "r"); lbl(NX + NW - 12, y + 5, "IO" + nm, "t-pin", "end")
    lbl(NX + NW - 56, y + 5, fn, "t-pins", "end")
for nm, y, col in (("5V", 824, C5V), ("3V3", 862, C3V3), ("GND", 900, CGND)):
    pin(NX, y, "l"); lbl(NX + 12, y + 5, nm, "t-pin")
    wire([(NX - 11, y), (NX - 52, y)], col, 2.3)
    if col is C5V:   v5(NX - 52, y)
    elif col is C3V3:
        add(f'<path d="M{NX-60} {y} L{NX-44} {y} L{NX-52} {y-12} Z" fill="{C3V3}"/>')
        lbl(NX - 68, y + 4, "3.3 V out", "t-pins", "end", color=C3V3)
    else: gnd(NX - 52, y)
lbl(NX + 6, NY + NH + 22, "USB-C is for flashing only \u2014 see note 4", "t-pins", color=CNOTE)

# -------------------------------------------------------------------- DS3231
box(40, 268, 212, 124, "DS3231 RTC", "ZS-042 module")
for nm, y in (("VCC", 322), ("GND", 344), ("SDA", 366), ("SCL", 388)):
    lbl(58, y, nm, "t-pins"); pin(252, y, "r")
wire([(263, 322), (292, 322)], C3V3, 2.3); v33(292, 322, False)
wire([(263, 344), (316, 344)], CGND, 2.3); gnd(316, 344)
wire([(263, 366), (348, 366), (348, 348), (NX - 11, 348)], CSIG)
wire([(263, 388), (NX - 11, 388)], CSIG)
lbl(40, 418, "Pull-ups are on the module. Power it from 3.3 V", "t-pins", color=CNOTE)
lbl(40, 434, "so SDA/SCL stay at 3.3 V.", "t-pins", color=CNOTE)
lbl(40, 456, "CR2032? Disable the charger \u2014 see note 5.", "t-pins", color="#b4303a")

# ------------------------------------------------------------------ switches
lbl(40, 500, "HOMING SWITCHES AND BUTTONS \u2014 NO RESISTORS NEEDED", "t-cap")
sw = [(534, 452, "LS1", "digit 1 home"), (592, 492, "LS2", "digit 2 home"),
      (650, 532, "LS3", "digit 3 home"), (708, 572, "LS4", "digit 4 home"),
      (772, 632, "SW1", "mode: time / temp"), (830, 672, "SW2", "boot: toggle DST")]
for i, (y, pin_y, nm, note) in enumerate(sw):
    add(f'<rect x="32" y="{y-16}" width="248" height="52" rx="6" fill="#fcfcfd" stroke="#e3e7eb" stroke-width="1.4"/>')
    lbl(40, y + 4, nm, "t-pin"); lbl(40, y + 20, note, "t-pins", color=CNOTE)
    sx = 168
    add(f'<circle cx="{sx}" cy="{y+6}" r="3.6" fill="{CGND}"/>')
    wire([(sx, y + 6), (sx + 26, y - 8)], CGND, 2.3)
    add(f'<circle cx="{sx+30}" cy="{y+6}" r="3.6" fill="{CGND}"/>')
    wire([(sx + 30, y + 6), (sx + 50, y + 6)], CGND, 2.3)
    gnd(sx + 50, y + 6)
    lane = 296 + i * 13
    wire([(sx, y + 6), (lane, y + 6), (lane, pin_y), (NX - 11, pin_y)], CSIG)
lbl(40, 900, "Internal pull-ups are enabled in firmware;", "t-pins", color=CNOTE)
lbl(40, 916, "a closed switch pulls the pin to GND.", "t-pins", color=CNOTE)

# ------------------------------------------------------------------ 74HC595
SX, SW_, SH = 800, 206, 196
rows = [250, 470, 690, 910]
B_SRCLK, B_RCLK = 700, 726
wire([(NX + NW + 11, 436), (B_SRCLK, 436), (B_SRCLK, rows[3] + 76)], CSIG)
wire([(NX + NW + 11, 392), (B_RCLK, 392), (B_RCLK, rows[3] + 100)], CSIG)
lbl(B_SRCLK - 7, 462, "SRCLK bus", "t-pins", "end")
lbl(B_RCLK + 8, 384, "RCLK bus", "t-pins")
wire([(NX + NW + 11, 348), (752, 348), (752, rows[0] + 52), (SX - 11, rows[0] + 52)], CSIG)

digits = ["digit 1 \u2014 hours tens", "digit 2 \u2014 hours units",
          "digit 3 \u2014 minutes tens", "digit 4 \u2014 minutes units"]
for i, ry in enumerate(rows):
    box(SX, ry, SW_, SH, f"U{i+1}   74HC595", digits[i])
    ySER, ySCK, yRCK, yOE, yGND, yQH = ry + 52, ry + 76, ry + 100, ry + 124, ry + 148, ry + 172
    for yy, nm in ((ySER, "SER 14"), (ySCK, "SRCLK 11"), (yRCK, "RCLK 12"),
                   (yOE, "OE 13"), (yGND, "GND 8"), (yQH, "QH\u2032 9")):
        pin(SX, yy, "l"); lbl(SX + 12, yy + 5, nm, "t-pins")
    wire([(B_SRCLK, ySCK), (SX - 11, ySCK)], CSIG); dot(B_SRCLK, ySCK, CSIG, 3.6)
    wire([(B_RCLK, yRCK), (SX - 11, yRCK)], CSIG); dot(B_RCLK, yRCK, CSIG, 3.6)
    wire([(SX - 11, yOE), (772, yOE), (772, yGND), (SX - 11, yGND)], CGND, 2.3)
    gnd(772, yGND); dot(772, yOE, CGND, 3.4); dot(772, yGND, CGND, 3.4)
    wire([(SX + 44, ry), (SX + 44, ry - 10)], C3V3, 2.3); v33(SX + 44, ry - 10, False)
    lbl(SX + 58, ry - 16, "VCC 16 + SRCLR 10  \u2192  3.3 V", "t-pins", color=C3V3)
    if i < 3:
        wire([(SX - 11, yQH), (SX - 44, yQH), (SX - 44, rows[i+1] + 52), (SX - 11, rows[i+1] + 52)], CSIG)
    else:
        lbl(SX - 22, yQH + 5, "n/c", "t-pins", "end", color=CNOTE)
    for k, qn in enumerate(("QB 1", "QC 2", "QD 3", "QE 4")):
        qy = ry + 58 + k * 28
        pin(SX + SW_, qy, "r"); lbl(SX + SW_ - 12, qy + 5, qn, "t-pins", "end")
        wire([(SX + SW_ + 11, qy), (1096, qy)], CMOT, 2.3)

# ------------------------------------------------------------ ULN2003 + motor
DX, DW = 1096, 440
for i, ry in enumerate(rows):
    box(DX, ry + 34, DW, 152, f"ULN2003 board  +  28BYJ-48   \u2014   digit {i+1}",
        "motor plugs into the board's 5-pin socket")
    for k in range(4):
        qy = ry + 58 + k * 28
        pin(DX, qy, "l"); lbl(DX + 14, qy + 5, f"IN{k+1}", "t-pins")
    wire([(DX + DW - 70, ry + 34), (DX + DW - 70, ry + 24)], C5V, 2.3)
    v5(DX + DW - 70, ry + 24, False); lbl(DX + DW - 56, ry + 18, "+5 V", "t-pins", color=C5V)
    wire([(DX + DW - 160, ry + 186), (DX + DW - 160, ry + 190)], CGND, 2.3)
    gnd(DX + DW - 160, ry + 190)

# --------------------------------------------------- level shifter + WS2812B
LY = 1190
lbl(40, LY - 26, "WS2812B \u2014 ONE BEHIND EACH DIGIT WINDOW", "t-cap")
AX = 636
box(AX, LY - 6, 186, 104, "74AHCT125", "3.3 V \u2192 5 V buffer")
wire([(NX + NW + 11, 516), (600, 516), (600, LY + 36), (AX, LY + 36)], CSIG, 2.4)
pin(AX, LY + 36, "l"); lbl(AX + 12, LY + 41, "1A", "t-pins")
pin(AX + 186, LY + 36, "r"); lbl(AX + 174, LY + 41, "1Y", "t-pins", "end")
lbl(AX + 12, LY + 74, "1OE \u2192 GND", "t-pins")
wire([(AX + 60, LY - 6), (AX + 60, LY - 16)], C5V, 2.3); v5(AX + 60, LY - 16, False)
wire([(AX + 140, LY + 98), (AX + 140, LY + 102)], CGND, 2.3); gnd(AX + 140, LY + 102)
wire([(AX + 197, LY + 36), (AX + 222, LY + 36)], CLED, 2.4)
res(AX + 234, LY + 24, 24, CLED)
lbl(AX + 234, LY + 16, "330 \u03a9", "t-pins", "middle", color=CLED)
wire([(AX + 245, LY + 36), (AX + 268, LY + 36)], CLED, 2.4)

lx = 904
for i in range(4):
    box(lx, LY, 160, 92, f"WS2812B #{i+1}", f"digit {i+1}")
    lbl(lx + 14, LY + 76, "DIN \u2192 DOUT", "t-pins")
    if i < 3: wire([(lx + 160, LY + 34), (lx + 186, LY + 34)], CLED, 2.4)
    wire([(lx + 36, LY), (lx + 36, LY - 10)], C5V, 2.3); v5(lx + 36, LY - 10, False)
    wire([(lx + 126, LY + 92), (lx + 126, LY + 98)], CGND, 2.3); gnd(lx + 126, LY + 98)
    lx += 186
lbl(lx - 172, LY + 136, "last DOUT not connected", "t-pins", color=CNOTE)

# -------------------------------------------------------------------- notes
nx, ny, nw, nh = 40, 940, 430, 348
add(f'<rect x="{nx}" y="{ny}" width="{nw}" height="{nh}" rx="8" fill="#fbfcfd" stroke="{CEDGE}" stroke-width="1.6"/>')
lbl(nx + 18, ny + 26, "NOTES", "t-cap")
notes = [
 "1  The 74HC595s run from 3.3 V, not 5 V. An HC input at 5 V needs",
 "   3.5 V, which the ESP32's 3.3 V would barely meet. Their 3.3 V",
 "   outputs still drive the ULN2003 inputs comfortably.",
 "   Alternative: 74HCT595 at 5 V, same pinout.",
 "",
 "2  Each 74HC595 uses only QB\u2013QE (IC pins 1\u20134); QA, QF, QG and QH are",
 "   unused. Fit a 100 nF ceramic across VCC/GND at every chip.",
 "",
 "3  WS2812B wants ~3.5 V on DIN at a 5 V supply, so the data line is",
 "   buffered. A 1N4148 in series with the first LED's +5 V is a",
 "   cheaper alternative.",
 "",
 "4  Motors + LEDs draw ~1.6 A peak \u2014 feed them from the 5 V supply,",
 "   never through the ESP32 board. Do not run USB and the 5 V",
 "   supply at the same time on an S2 Mini.",
 "",
 "5  A ZS-042 charges its cell through R5. Correct for a rechargeable",
 "   LIR2032, wrong for a CR2032: fit a LIR2032, or remove R5 (or its",
 "   diode) before fitting a CR2032.",
]
for i, t in enumerate(notes):
    lbl(nx + 18, ny + 50 + i * 15.4, t, "t-note")

add('</svg>')
with open(sys.argv[1], "w", encoding="utf-8") as f:
    f.write("\n".join(o))
print("wrote", sys.argv[1])
