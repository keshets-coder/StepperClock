#!/usr/bin/env python3
"""Generate the StepperClock wiring diagram as an SVG.

Power is distributed with net symbols (+5V arrows, ground symbols) rather than
drawn rails, so only signal wires cross the sheet.
"""
import sys

W, H = 1660, 1380
C5V, CGND = "#d7263d", "#1d1d1f"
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
    if sub:
        lbl(x + w / 2, y + 42, sub, "t-sub", "middle")

def wire(pts, color=CSIG, w=2.3, dash=None):
    d = " ".join(("M" if i == 0 else "L") + f"{p[0]:.0f} {p[1]:.0f}" for i, p in enumerate(pts))
    da = f' stroke-dasharray="{dash}"' if dash else ""
    add(f'<path d="{d}" fill="none" stroke="{color}" stroke-width="{w}" '
        f'stroke-linejoin="round" stroke-linecap="round"{da}/>')

def dot(x, y, color=CGND, r=4):
    add(f'<circle cx="{x:.0f}" cy="{y:.0f}" r="{r}" fill="{color}"/>')

def pin(x, y, side="l"):
    px = x - 11 if side == "l" else x
    add(f'<rect x="{px}" y="{y-7}" width="11" height="14" fill="{CEDGE}"/>')

def v5(x, y, label=True):
    """+5 V net symbol, stem rises from (x, y)."""
    wire([(x, y), (x, y - 16)], C5V, 2.3)
    add(f'<path d="M{x-8} {y-16} L{x+8} {y-16} L{x} {y-28} Z" fill="{C5V}"/>')
    if label:
        lbl(x + 13, y - 18, "+5 V", "t-net", color=C5V)

def gnd(x, y, label=False):
    """Ground net symbol, stem drops from (x, y)."""
    wire([(x, y), (x, y + 14)], CGND, 2.3)
    for i, hw in enumerate((11, 7, 3.5)):
        yy = y + 14 + i * 5
        add(f'<path d="M{x-hw} {yy} L{x+hw} {yy}" stroke="{CGND}" stroke-width="2.3" stroke-linecap="round"/>')
    if label:
        lbl(x + 16, y + 22, "GND", "t-net")

def res(x, y, h=26, color=CGND):
    add(f'<rect x="{x-11}" y="{y}" width="22" height="{h}" rx="3" fill="#ffffff" stroke="{color}" stroke-width="2.1"/>')

# --------------------------------------------------------------------- canvas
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
lbl(40, 50, "StepperClock \u2014 Wiring Diagram", "t-h1")
lbl(40, 76, "Arduino Nano \u00b7 4\u00d7 74HC595 \u00b7 4\u00d7 ULN2003 + 28BYJ-48 \u00b7 4\u00d7 WS2812B \u00b7 "
            "NEO-6M GPS \u00b7 DS18B20 \u00b7 4\u00d7 homing switch", "t-h2")

# --------------------------------------------------------------------- supply + legend
box(40, 108, 158, 92, "5 V DC supply", "3 A regulated")
wire([(198, 142), (250, 142)], C5V, 2.6); v5(250, 142)
wire([(198, 176), (250, 176)], C5V if False else CGND, 2.6); gnd(250, 176)
lbl(56, 182, "barrel jack", "t-pins", color=CNOTE)

box(300, 108, 356, 92, "", None, "#fbfcfd")
lbl(318, 132, "NET SYMBOLS", "t-cap")
v5(344, 176, False); lbl(358, 164, "joins the +5 V rail", "t-note")
gnd(500, 150, False); lbl(520, 164, "joins the GND rail", "t-note")
lbl(318, 192, "All +5 V and GND symbols are one common net each.", "t-pins", color=CNOTE)

# bulk cap on the supply
wire([(700, 130), (700, 146)], C5V, 2.2); v5(700, 130, False)
add(f'<rect x="684" y="146" width="32" height="7" fill="{C5V}"/>')
add(f'<rect x="684" y="160" width="32" height="7" fill="{CGND}"/>')
wire([(700, 167), (700, 176)], CGND, 2.2); gnd(700, 176)
lbl(726, 158, "1000 \u00b5F", "t-pins")

# --------------------------------------------------------------------- Arduino Nano
NX, NY, NW, NH = 430, 268, 232, 640
box(NX, NY, NW, NH, "Arduino Nano", "ATmega328P \u00b7 5 V")

L = [("D5", 348, "GPS serial in"), ("D6", 392, "1-Wire"),
     ("A0", 452, "LS1 home"), ("A3", 492, "LS2 home"),
     ("D2", 532, "LS3 home"), ("D8", 572, "LS4 home"),
     ("A5", 632, "SW1 mode"), ("A2", 672, "SW2 timezone")]
R = [("D12", 348, "SER"), ("D11", 392, "RCLK"), ("D10", 436, "SRCLK"), ("D3", 516, "LED data")]
for nm, y, fn in L:
    pin(NX, y, "l"); lbl(NX + 12, y + 5, nm, "t-pin"); lbl(NX + 54, y + 5, fn, "t-pins")
for nm, y, fn in R:
    pin(NX + NW, y, "r"); lbl(NX + NW - 12, y + 5, nm, "t-pin", "end")
    lbl(NX + NW - 52, y + 5, fn, "t-pins", "end")
# Nano supply pins
pin(NX, 836, "l"); lbl(NX + 12, 841, "5V", "t-pin")
pin(NX, 876, "l"); lbl(NX + 12, 881, "GND", "t-pin")
wire([(NX - 11, 836), (NX - 52, 836)], C5V, 2.3); v5(NX - 52, 836)
wire([(NX - 11, 876), (NX - 52, 876)], CGND, 2.3); gnd(NX - 52, 876)

# --------------------------------------------------------------------- NEO-6M GPS
box(40, 268, 212, 104, "NEO-6M GPS", "time source")
for nm, y in (("VCC", 322), ("GND", 344), ("TX", 366)):
    lbl(58, y, nm, "t-pins"); pin(252, y, "r")
wire([(263, 322), (292, 322)], C5V, 2.3); v5(292, 322, False)
wire([(263, 344), (316, 344)], CGND, 2.3); gnd(316, 344)
wire([(263, 366), (340, 366), (340, 348), (NX - 11, 348)], CSIG)
lbl(40, 392, "RX not connected \u2014 receive-only", "t-pins", color=CNOTE)

# --------------------------------------------------------------------- DS18B20
box(40, 412, 212, 100, "DS18B20", "temperature mode")
for nm, y in (("VDD", 464), ("DQ", 486), ("GND", 508)):
    lbl(58, y, nm, "t-pins"); pin(252, y, "r")
wire([(263, 464), (292, 464)], C5V, 2.3); v5(292, 464, False)
wire([(263, 508), (316, 508)], CGND, 2.3); gnd(316, 508)
wire([(263, 486), (366, 486), (366, 392), (NX - 11, 392)], CSIG)
dot(366, 486, CSIG)
res(366, 430, 26, C5V)
wire([(366, 486), (366, 456)], C5V, 2.3)
wire([(366, 430), (366, 420)], C5V, 2.3); v5(366, 420, False)
lbl(382, 448, "4.7 k\u03a9", "t-pins", color=C5V)

# --------------------------------------------------------------------- switches
lbl(40, 538, "HOMING SWITCHES AND MODE BUTTONS", "t-cap")
sw = [(568, 452, "LS1", "digit 1 home"), (630, 492, "LS2", "digit 2 home"),
      (692, 532, "LS3", "digit 3 home"), (754, 572, "LS4", "digit 4 home"),
      (818, 632, "SW1", "mode: time / temp"), (880, 672, "SW2", "boot: CET / CEST")]
for i, (y, pin_y, nm, note) in enumerate(sw):
    add(f'<rect x="32" y="{y-16}" width="232" height="56" rx="6" fill="#fcfcfd" stroke="#e3e7eb" stroke-width="1.4"/>')
    lbl(40, y + 6, nm, "t-pin")
    lbl(40, y + 22, note, "t-pins", color=CNOTE)
    sx = 150
    v5(sx, y, False)
    wire([(sx, y), (sx, y + 2)], C5V, 2.3)
    add(f'<circle cx="{sx}" cy="{y+6}" r="3.6" fill="{CGND}"/>')
    wire([(sx, y + 6), (sx + 26, y - 8)], CGND, 2.3)         # lever
    add(f'<circle cx="{sx+30}" cy="{y+6}" r="3.6" fill="{CGND}"/>')
    node = sx + 74
    wire([(sx + 30, y + 6), (node, y + 6)], CSIG, 2.3)
    dot(node, y + 6, CSIG)
    res(node, y + 14, 22)
    wire([(node, y + 36), (node, y + 40)], CGND, 2.3); gnd(node, y + 40)
    lbl(node + 16, y + 30, "10 k\u03a9", "t-pins")
    lane = 274 + i * 13
    wire([(node, y + 6), (lane, y + 6), (lane, pin_y), (NX - 11, pin_y)], CSIG)

# --------------------------------------------------------------------- 74HC595 chain
SX, SW_, SH = 800, 206, 196
rows = [250, 470, 690, 910]
B_SRCLK, B_RCLK = 700, 726
wire([(NX + NW + 11, 436), (B_SRCLK, 436), (B_SRCLK, rows[3] + 76)], CSIG)
wire([(NX + NW + 11, 392), (B_RCLK, 392), (B_RCLK, rows[3] + 100)], CSIG)
lbl(B_SRCLK - 7, 452, "SRCLK bus", "t-pins", "end")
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
    # OE 13 and GND 8 share one ground symbol
    wire([(SX - 11, yOE), (772, yOE), (772, yGND), (SX - 11, yGND)], CGND, 2.3)
    gnd(772, yGND); dot(772, yOE, CGND, 3.4); dot(772, yGND, CGND, 3.4)
    # VCC 16 + SRCLR 10 to +5 V
    wire([(SX + 44, ry), (SX + 44, ry - 10)], C5V, 2.3); v5(SX + 44, ry - 10, False)
    lbl(SX + 58, ry - 16, "VCC 16 + SRCLR 10", "t-pins", color=C5V)
    # daisy chain QH' -> next SER
    if i < 3:
        wire([(SX - 11, yQH), (SX - 44, yQH), (SX - 44, rows[i+1] + 52), (SX - 11, rows[i+1] + 52)], CSIG)
    else:
        lbl(SX - 22, yQH + 5, "n/c", "t-pins", "end", color=CNOTE)
    # outputs
    for k, qn in enumerate(("QB 1", "QC 2", "QD 3", "QE 4")):
        qy = ry + 58 + k * 28
        pin(SX + SW_, qy, "r"); lbl(SX + SW_ - 12, qy + 5, qn, "t-pins", "end")
        wire([(SX + SW_ + 11, qy), (1096, qy)], CMOT, 2.3)

# --------------------------------------------------------------------- ULN2003 + motors
DX, DW = 1096, 420
for i, ry in enumerate(rows):
    box(DX, ry + 34, DW, 152, f"ULN2003 board  +  28BYJ-48   \u2014   digit {i+1}",
        "motor plugs into the board's 5-pin socket")
    for k in range(4):
        qy = ry + 58 + k * 28
        pin(DX, qy, "l"); lbl(DX + 14, qy + 5, f"IN{k+1}", "t-pins")
    wire([(DX + DW - 70, ry + 34), (DX + DW - 70, ry + 24)], C5V, 2.3)
    v5(DX + DW - 70, ry + 24, False); lbl(DX + DW - 56, ry + 18, "+5 V", "t-pins", color=C5V)
    wire([(DX + DW - 150, ry + 186), (DX + DW - 150, ry + 190)], CGND, 2.3)
    gnd(DX + DW - 150, ry + 190)

# --------------------------------------------------------------------- WS2812B chain
LY = 1176
lbl(40, LY - 26, "WS2812B \u2014 ONE BEHIND EACH DIGIT WINDOW", "t-cap")
wire([(NX + NW + 11, 516), (676, 516), (676, LY + 34), (740, LY + 34)], CLED, 2.4)
res(715, LY + 22, 24, CLED)
lbl(715, LY + 14, "330 \u03a9", "t-pins", "middle", color=CLED)
lx = 740
for i in range(4):
    box(lx, LY, 184, 92, f"WS2812B #{i+1}", f"behind digit {i+1}")
    lbl(lx + 14, LY + 76, "DIN \u2192 DOUT", "t-pins")
    if i < 3:
        wire([(lx + 184, LY + 34), (lx + 210, LY + 34)], CLED, 2.4)
    wire([(lx + 40, LY), (lx + 40, LY - 10)], C5V, 2.3); v5(lx + 40, LY - 10, False)
    wire([(lx + 146, LY + 92), (lx + 146, LY + 98)], CGND, 2.3); gnd(lx + 146, LY + 98)
    lx += 210
lbl(lx - 210, LY + 136, "last DOUT not connected", "t-pins", color=CNOTE)

# --------------------------------------------------------------------- notes
nx, ny, nw, nh = 40, 968, 348, 300
add(f'<rect x="{nx}" y="{ny}" width="{nw}" height="{nh}" rx="8" fill="#fbfcfd" stroke="{CEDGE}" stroke-width="1.6"/>')
lbl(nx + 18, ny + 26, "NOTES", "t-cap")
notes = [
 "Switches are ACTIVE-HIGH to match the stock firmware,",
 "which uses pinMode(.., INPUT) and homes while the pin",
 "reads LOW. The 10 k\u03a9 pull-downs are required \u2014 without",
 "them the inputs float and homing hangs or is skipped.",
 "",
 "Each 74HC595 uses only QB\u2013QE (IC pins 1\u20134). QA, QF, QG",
 "and QH are unused, so two chips would be enough; four",
 "match the register offsets in the stock firmware.",
 "",
 "Fit a 100 nF ceramic across VCC/GND at every 74HC595.",
 "",
 "Motors + LEDs draw ~1.6 A peak. Feed them from the 5 V",
 "supply directly \u2014 never through the Nano's regulator or",
 "the USB port.",
]
for i, t in enumerate(notes):
    lbl(nx + 18, ny + 52 + i * 17.5, t, "t-note")

add('</svg>')
with open(sys.argv[1], "w", encoding="utf-8") as f:
    f.write("\n".join(o))
print("wrote", sys.argv[1])
