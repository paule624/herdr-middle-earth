"""Middle-earth: the title on the title card (apercu.py): the gold letters drawn here, the One Ring
between the words, the ribbon and its small letters, the shine and the fire-writing; and the frame
around the card.
"""
import math

from compagnie import hx
from gestes import WHITE, dither
from toile import AW, AH, put, star


# ------------------------------------------------------------------ the title
TH = 22            # cap height


def _glyph(w, build):
    m = set()

    def box(x0, y0, x1, y1):
        m.update((x, y) for y in range(y0, y1 + 1) for x in range(x0, x1 + 1))

    def diag(xa, ya, xb, yb, th):
        for y in range(ya, yb + 1):
            x = round(xa + (xb - xa) * (y - ya) / (yb - ya))
            m.update((x + k, y) for k in range(th))

    def bowl(cx, cy, rxo, ryo, rxi, ryi, xmin):
        for y in range(TH):
            for x in range(xmin, w):
                o = ((x - cx) / rxo) ** 2 + ((y - cy) / ryo) ** 2
                i = ((x - cx) / rxi) ** 2 + ((y - cy) / ryi) ** 2
                if o <= 1 < i:
                    m.add((x, y))

    build(box, diag, bowl)
    return w, m


def _m_(box, diag, bowl):
    box(2, 0, 3, 21), box(15, 0, 18, 21), diag(3, 0, 9, 17, 4), diag(15, 0, 11, 17, 2)
    box(0, 0, 4, 1), box(15, 0, 19, 1), box(0, 20, 5, 21), box(13, 20, 19, 21)


def _a_(box, diag, bowl):
    box(7, 0, 9, 1), diag(7, 0, 2, 21, 2), diag(8, 0, 12, 21, 4), box(6, 13, 11, 14)
    box(0, 20, 5, 21), box(10, 20, 16, 21)


def _r_(box, diag, bowl):
    box(2, 0, 5, 21), box(0, 0, 6, 1), box(0, 20, 7, 21), bowl(5.5, 5.5, 8.5, 6.2, 4.5, 4.2, 6)
    diag(7, 11, 11, 21, 4), box(10, 20, 15, 21)


GLYPHS = {
    "M": _glyph(20, _m_),
    "I": _glyph(8, lambda box, diag, bowl: (box(2, 0, 5, 21), box(0, 0, 7, 1), box(0, 20, 7, 21))),
    "D": _glyph(15, lambda box, diag, bowl: (box(2, 0, 5, 21), box(0, 0, 6, 1), box(0, 20, 6, 21),
                                              bowl(5.5, 10.5, 9.4, 11.2, 5.4, 9.2, 6))),
    "L": _glyph(13, lambda box, diag, bowl: (box(2, 0, 5, 21), box(0, 0, 7, 1), box(0, 20, 12, 21), box(11, 16, 12, 21))),
    "E": _glyph(13, lambda box, diag, bowl: (box(2, 0, 5, 21), box(0, 0, 12, 1), box(11, 0, 12, 5), box(2, 10, 9, 11),
                                              box(9, 8, 9, 13), box(0, 20, 12, 21), box(11, 16, 12, 21))),
    "A": _glyph(17, _a_),
    "R": _glyph(16, _r_),
    "T": _glyph(14, lambda box, diag, bowl: (box(0, 0, 13, 1), box(0, 0, 1, 5), box(12, 0, 13, 5), box(5, 0, 8, 21),
                                              box(3, 20, 10, 21))),
    "H": _glyph(16, lambda box, diag, bowl: (box(2, 0, 5, 21), box(10, 0, 13, 21), box(0, 0, 7, 1), box(8, 0, 15, 1),
                                              box(0, 20, 7, 21), box(8, 20, 15, 21), box(2, 10, 13, 11))),
}
GOLD = [hx(c) for c in ("#fff3b0", "#ffd95a", "#f4b93a", "#dc962a", "#b8741e")]
RAMP = (0, 0, 0, 1, 1, 1, 1, 1, 1, 2, 2, 2, 2, 2, 3, 3, 3, 3, 3, 4, 4, 4)
INK = hx("#3a2010")
NIGHT = hx("#1b1326")
SMALL = {
    "A": "01110 10001 10001 11111 10001 10001 10001", "C": "01110 10001 10000 10000 10000 10001 01110",
    "D": "11110 10001 10001 10001 10001 10001 11110", "E": "11111 10000 10000 11110 10000 10000 11111",
    "F": "11111 10000 10000 11110 10000 10000 10000", "G": "01110 10001 10000 10111 10001 10001 01110",
    "H": "10001 10001 10001 11111 10001 10001 10001", "I": "01110 00100 00100 00100 00100 00100 01110",
    "L": "10000 10000 10000 10000 10000 10000 11111", "N": "10001 11001 10101 10011 10001 10001 10001",
    "O": "01110 10001 10001 10001 10001 10001 01110", "R": "11110 10001 10001 11110 10100 10010 10001",
    "S": "01111 10000 10000 01110 00001 00001 11110", "T": "11111 00100 00100 00100 00100 00100 00100",
    "U": "10001 10001 10001 10001 10001 10001 01110", "Y": "10001 10001 01010 00100 00100 00100 00100",
    " ": "00000 00000 00000 00000 00000 00000 00000",
}
TITLE = {}          # the letters, the ring between them, the ribbon: (x, y) -> colour
LETTERS = set()     # the gold of the letters, for the shine that crosses them
RING = [0, 0]
BAND = []           # the ring's band, for the fire-writing


def title():
    word, gap, ring_w = "MIDDLE EARTH", 3, 22
    total = sum(GLYPHS[ch][0] + gap for ch in word if ch != " ") - 2 * gap + ring_w + 10
    x, y0 = (AW - total) // 2, 12
    gold = {}
    for ch in word:
        if ch == " ":
            RING[:] = [x + 2 + ring_w // 2, y0 + 11]
            x += ring_w + 10 - gap
            continue
        w, m = GLYPHS[ch]
        for gx, gy in m:
            gold[(x + gx, y0 + gy)] = GOLD[RAMP[gy]]
        x += w + gap
    for (px_, py_) in list(gold):                    # a bevel: lit edges up and left, dark edges down and right
        if (px_ - 1, py_) not in gold or (px_, py_ - 1) not in gold:
            gold[(px_, py_)] = hx("#fffbe0") if py_ - y0 < 12 else GOLD[1]
        elif (px_ + 1, py_) not in gold or (px_, py_ + 1) not in gold:
            gold[(px_, py_)] = GOLD[4] if py_ - y0 < 14 else hx("#8f5814")
    LETTERS.update(gold)
    # the One Ring, standing where the hyphen would be
    rx, ry = RING
    for yy in range(ry - 12, ry + 13):
        for xx in range(rx - 12, rx + 13):
            dx, dy = xx - rx + 0.0, yy - ry + 0.0
            d = math.hypot(dx, dy)
            if 6.3 <= d <= 10.3:
                k = (-dx - dy) / (d * 1.414)
                if d < 7.4:
                    k = -k * 0.9
                gold[(xx, yy)] = GOLD[0] if k > 0.55 else GOLD[1] if k > 0.15 else GOLD[2] if k > -0.3 else GOLD[4]
                if 7.8 <= d <= 9.0:
                    BAND.append((xx, yy))
    shape = set(gold)
    for (px_, py_) in shape:
        for dx, dy in ((2, 2), (1, 2), (2, 1)):
            TITLE.setdefault((px_ + dx, py_ + dy), NIGHT)
    for (px_, py_) in shape:
        for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1), (1, 1), (-1, -1), (1, -1), (-1, 1)):
            if (px_ + dx, py_ + dy) not in shape:
                TITLE[(px_ + dx, py_ + dy)] = INK
    TITLE.update(gold)
    # the ribbon and what it says
    text = "A HERDR LAYOUT FOR YOUR CODING AGENTS"
    tw = len(text) * 6 - 1
    bx0, by0 = (AW - tw) // 2 - 7, 40
    bx1 = bx0 + tw + 13
    parch, lo, fold = hx("#f2e4c2"), hx("#d8c49a"), hx("#b89e6e")
    cells = {}
    for i in range(7):                               # the swallow-tailed ends, behind and a little lower
        for yy in range(by0 + 3, by0 + 14):
            notch = max(0, 4 - abs(yy - (by0 + 8)))
            if i <= 6 - notch:
                cells[(bx0 - 1 - i, yy)] = fold
                cells[(bx1 + 1 + i, yy)] = fold
    for yy in range(by0, by0 + 11):
        for xx in range(bx0, bx1 + 1):
            cells[(xx, yy)] = hx("#fbf3dc") if yy == by0 else (lo if yy >= by0 + 9 else parch)
    for xx in (bx0, bx0 + 1, bx1 - 1, bx1):          # the fold's shadow
        for yy in range(by0 + 1, by0 + 11):
            cells[(xx, yy)] = lo
    for (px_, py_) in list(cells):
        for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            if (px_ + dx, py_ + dy) not in cells:
                TITLE[(px_ + dx, py_ + dy)] = INK
    TITLE.update(cells)
    for i, ch in enumerate(text):
        for r, rowbits in enumerate(SMALL[ch].split()):
            for c_, bit in enumerate(rowbits):
                if bit == "1":
                    TITLE[(bx0 + 7 + i * 6 + c_, by0 + 2 + r)] = hx("#4a2e1a")


def headline(t):
    for (x, y), c in TITLE.items():
        put(x, y, c)
    if 4 <= t < 30:                                  # a shine crosses the gold once per loop
        bx = 30 + (t - 4) * 11
        for (x, y) in LETTERS:
            k = x + (y - 12) * 0.7 - bx
            if 0 <= k < 7:
                put(x, y, WHITE if 2 <= k < 5 else hx("#fffbe0"))
    rx, ry = RING
    if 60 <= t < 88:                                 # the fire-writing wakes on the Ring, and fades
        heat = min(1, (t - 60) / 6, (88 - t) / 6)
        for x, y in BAND:
            if (x * 3 + y * 5) % 4 < 2 and dither(x, y, heat):
                put(x, y, hx("#ff7a2a") if (x + y + t // 3) % 3 else hx("#ffd060"))
    tw = (t - 16) % 48                               # and it glints
    if tw < 6:
        star(rx - 6, ry - 7, (1, 2, 3, 3, 2, 1)[tw])


FRAME = {}


def frame():
    for y in range(AH):
        for x in range(AW):
            e = min(x, y, AW - 1 - x, AH - 1 - y)
            if e < 2:
                FRAME[(x, y)] = hx("#2a1d14")
            elif e == 2:
                FRAME[(x, y)] = hx("#e8c860") if (x == 2 or y == 2) else hx("#c9a03a")
            elif e == 3:
                FRAME[(x, y)] = hx("#5a3a22")
    for cx_, cy_ in ((3, 3), (AW - 4, 3), (3, AH - 4), (AW - 4, AH - 4)):       # gold studs in the corners
        for dy in range(-2, 3):
            for dx in range(-2, 3):
                FRAME[(cx_ + dx, cy_ + dy)] = hx("#2a1d14") if max(abs(dx), abs(dy)) == 2 else hx("#c9a03a")
        FRAME[(cx_ - 1, cy_ - 1)] = hx("#fff3b0")
