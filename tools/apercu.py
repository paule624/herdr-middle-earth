#!/usr/bin/env python3
"""Middle-earth: paints the project's banner, a pixel-art title card: dawn over the Shire, Bag End
under the party tree, the Fellowship setting out on the road toward the Misty Mountains and the
white city far away, the title in gold.

Run: python3 apercu.py <repo>   (writes banner.png, 1280 x 640, the size of a GitHub social preview)
Everything comes from this project's own scripts: the heroes from compagnie.py, Bag End from
village.py; the title is set in a small pixel font defined here.
"""
import math, os, random, sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import pngio  # noqa: E402
from compagnie import CAST, draw, hx, shade  # noqa: E402
import village  # noqa: E402

AW, AH, Z = 320, 160, 4          # art pixels, and device px per art pixel
INK = (34, 24, 18)
rnd = random.Random(2026)
can = [[(0, 0, 0)] * AW for _ in range(AH)]


def put(x, y, c):
    if 0 <= x < AW and 0 <= y < AH and c is not None:
        can[y][x] = c


def mix(a, b, t):
    return tuple(int(a[i] + (b[i] - a[i]) * t) for i in range(3))


def stamp(grid, x0, y0):
    for y, row in enumerate(grid):
        for x, c in enumerate(row):
            put(x0 + x, y0 + y, c)


# ------------------------------------------------------------------ sky, sun, clouds
SKY = [hx("#5b8cc8"), hx("#86b2dc"), hx("#b9d4e6"), hx("#f2dcb0"), hx("#f6c486")]
HORIZON = 104
for y in range(AH):
    t = min(1, y / HORIZON) * (len(SKY) - 1)
    i = min(len(SKY) - 2, int(t))
    f = t - i
    for x in range(AW):
        # ordered dither between bands, so the gradient stays pixel art
        c = SKY[i + 1] if f > ((x % 2) * 2 + (y % 2)) / 4 + 0.125 else SKY[i]
        can[y][x] = c

SUN = (112, 100)
for y in range(AH):
    for x in range(AW):
        d = math.hypot(x - SUN[0], y - SUN[1])
        if d <= 11:
            put(x, y, hx("#fff2c4") if d <= 8 else hx("#ffe08a"))
        elif d <= 15 and (x + y) % 2 == 0:
            put(x, y, hx("#fbe2a6"))


def cloud(cx, cy, w):
    for k in range(w):
        h = int(3 * math.sin(math.pi * k / (w - 1))) + 1
        for y in range(cy - h, cy + 1):
            put(cx + k, y, hx("#fbf3e2"))
        put(cx + k, cy + 1, hx("#e8d8c4"))


cloud(150, 30, 22)
cloud(168, 26, 12)
cloud(268, 44, 26)
cloud(90, 70, 16)

# ------------------------------------------------------------------ far mountains and the white city
far = hx("#8f8aa8")
peaks = [(150, 82), (170, 70), (188, 76), (204, 62), (222, 74), (246, 58), (262, 72), (282, 66), (304, 76), (322, 70)]
ridge = []
for x in range(AW):
    h = 112
    for px_, py_ in peaks:
        h = min(h, py_ + abs(x - px_) * 1.1)
    ridge.append(int(h))
for x in range(AW):
    px_, py_ = min(peaks, key=lambda p: p[1] + abs(x - p[0]) * 1.1)
    lit = x <= px_
    for y in range(ridge[x], 112):
        c = shade(far, 1.1) if lit else shade(far, 0.84)
        if rnd.random() < 0.06:
            c = shade(c, 0.92)
        if y < py_ + 9 and y < ridge[x] + 5:
            c = hx("#f4f4f8") if lit else hx("#c8c8da")
        put(x, y, c)

# Minas Tirith, far off at the foot of its mountain: white tiers and the tower
for i in range(5):
    x0, x1, y = 286 + 2 * i, 309 - 2 * i, 104 - 3 * i
    for x in range(x0, x1 + 1):
        put(x, y, hx("#f4f0e6"))
        put(x, y + 1, hx("#d8d2c4"))
        if x % 2 == 0:
            put(x, y - 1, hx("#f4f0e6"))
for y in range(82, 92):
    put(297, y, hx("#ffffff"))
    put(298, y, hx("#e0dccf"))

# ------------------------------------------------------------------ the rolling hills
def hills(base, amp, period, phase, col, light, seed):
    r = random.Random(seed)
    for x in range(AW):
        top = int(base - amp * (0.5 + 0.5 * math.sin(x / period + phase)) - amp * 0.3 * math.sin(x / (period * 0.37)))
        for y in range(top, AH):
            c = col
            if y == top:
                c = light
            elif r.random() < 0.05:
                c = shade(col, 0.9)
            put(x, y, c)


hills(112, 8, 22, 1.0, hx("#8fb860"), hx("#a8cc74"), 1)
hills(122, 7, 15, 3.0, hx("#76a64a"), hx("#94c062"), 2)
hills(134, 5, 30, 0.2, hx("#5f9a3c"), hx("#7cb452"), 3)

# hedges and little trees on the middle hills
def tree(x, y, size, col):
    trunk = hx("#6b4a2a")
    cy = y - size - size * 3 // 4
    for k in range(0, y - cy + 1):
        put(x, y - k, trunk)
        if size > 6:
            put(x + 1, y - k, shade(trunk, 0.8))
            put(x - 1, y - k, shade(trunk, 1.15))
    blobs = [(x, cy, size)]
    if size > 6:
        blobs += [(x - size * 2 // 3, cy + size // 4, size * 2 // 3), (x + size * 2 // 3, cy + size // 4, size * 2 // 3),
                  (x, cy - size // 2, size * 2 // 3)]
    for yy in range(cy - size - 2, cy + size + 2):
        for xx in range(x - size - 4, x + size + 5):
            d = min(math.hypot(xx - bx, (yy - by) * 1.1) - br + size for bx, by, br in blobs)
            if d <= size:
                c = col
                if xx < x and yy < cy:
                    c = shade(col, 1.18)
                elif xx > x and yy > cy:
                    c = shade(col, 0.82)
                put(xx, yy, c)
    leaf = (col, shade(col, 1.18), shade(col, 0.82))
    edge = []
    for yy in range(cy - size - 3, cy + size + 3):
        for xx in range(x - size - 6, x + size + 7):
            if 0 <= yy < AH and 0 <= xx < AW and can[yy][xx] not in leaf:
                if any(0 <= yy + dy < AH and 0 <= xx + dx < AW and can[yy + dy][xx + dx] in leaf
                       for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1))):
                    edge.append((xx, yy))
    for xx, yy in edge:
        put(xx, yy, INK)


for x, y, s in ((128, 112, 3), (186, 117, 2), (214, 120, 3), (300, 124, 4), (262, 128, 2)):
    tree(x, y, s, hx("#4f8a36"))

# ------------------------------------------------------------------ the road, from Bag End's door to the hills
ROAD, EDGE = hx("#dcc08a"), hx("#b89a62")


def road_y(x):
    if x < 196:
        return 150
    t = (x - 196) / 124
    return int(150 - 34 * (1 - (1 - t) ** 2))


for x in range(30, AW):
    y = road_y(x)
    w = 6 if x < 196 else max(1, int(6 - 5 * (x - 196) / 124))
    for k in range(-w, w + 1):
        put(x, y + k // 1 - 0, ROAD if abs(k) < w else EDGE)
for x in range(0, AW, 7):
    put(x + rnd.randint(0, 3), 157 + rnd.randint(0, 2), hx("#4f8a36"))

# ------------------------------------------------------------------ Bag End under the party tree
tree(60, 116, 13, hx("#3f7a32"))
bag = village.smial()
bag.outline()
stamp(bag.g, 0, 150 - bag.h + 2)

# ------------------------------------------------------------------ the Fellowship on the road
FELLOWSHIP = ["gandalf", "aragorn", "legolas", "gimli", "boromir", "frodon", "sam", "merry", "pippin"]
x = 248
for i, cid in enumerate(FELLOWSHIP):
    g = draw(CAST[cid], "walk-a" if i % 2 else "walk-b")
    g = [row[::-1] for row in g]                  # facing east, toward the road's end
    stamp(g, x - 12, 154 - 24)
    x -= 20 if CAST[cid]["body"] != "hobbit" else 17

# ------------------------------------------------------------------ the title
FONT = {
    "A": ["01110", "10001", "10001", "11111", "10001", "10001", "10001"],
    "C": ["01111", "10000", "10000", "10000", "10000", "10000", "01111"],
    "D": ["11100", "10010", "10001", "10001", "10001", "10010", "11100"],
    "E": ["11111", "10000", "10000", "11110", "10000", "10000", "11111"],
    "F": ["11111", "10000", "10000", "11110", "10000", "10000", "10000"],
    "G": ["01111", "10000", "10000", "10011", "10001", "10001", "01111"],
    "H": ["10001", "10001", "10001", "11111", "10001", "10001", "10001"],
    "I": ["11111", "00100", "00100", "00100", "00100", "00100", "11111"],
    "L": ["10000", "10000", "10000", "10000", "10000", "10000", "11111"],
    "M": ["10001", "11011", "10101", "10101", "10001", "10001", "10001"],
    "N": ["10001", "11001", "10101", "10011", "10001", "10001", "10001"],
    "O": ["01110", "10001", "10001", "10001", "10001", "10001", "01110"],
    "R": ["11110", "10001", "10001", "11110", "10100", "10010", "10001"],
    "S": ["01111", "10000", "10000", "01110", "00001", "00001", "11110"],
    "T": ["11111", "00100", "00100", "00100", "00100", "00100", "00100"],
    "U": ["10001", "10001", "10001", "10001", "10001", "10001", "01110"],
    "Y": ["10001", "10001", "01010", "00100", "00100", "00100", "00100"],
    "-": ["00000", "00000", "00000", "11111", "00000", "00000", "00000"],
    " ": ["00000"] * 7,
}


def text(s, x0, y0, scale, fill_top, fill_bottom, gap=1, bold=0, outline=True):
    """Pixel letters, filled with a two-colour gradient, a dark outline and a drop shadow."""
    cells = set()
    x = x0
    for ch in s:
        for r, row in enumerate(FONT[ch]):
            for c, bit in enumerate(row):
                if bit == "1":
                    for dy in range(scale):
                        for dx in range(scale + bold):
                            cells.add((x + c * scale + dx, y0 + r * scale + dy))
        x += (5 + gap) * scale + bold
    h = 7 * scale
    for cx, cy in cells if outline else ():
        for dx, dy in ((1, 1), (2, 2)) if scale > 1 else ((1, 1),):
            if (cx + dx, cy + dy) not in cells:
                put(cx + dx, cy + dy, shade(INK, 1.0))
    for cx, cy in cells if outline else ():
        for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            if (cx + dx, cy + dy) not in cells:
                put(cx + dx, cy + dy, INK)
    for cx, cy in cells:
        t = (cy - y0) / max(1, h - 1)
        c = fill_top if t < 0.5 else fill_bottom
        if scale > 1 and (cy - y0) % scale == 0 and t < 0.15:
            c = shade(fill_top, 1.12)
        put(cx, cy, c)
    return x - x0


tw = text("MIDDLE-EARTH", 14, 12, 3, hx("#ffe08a"), hx("#d89a2a"), bold=1)

# the subtitle on a parchment ribbon with folded ends
SUB = "A HERDR LAYOUT FOR YOUR CODING AGENTS"
sw = len(SUB) * 6 - 1
rx0, ry0 = 14 + (tw - sw) // 2 - 6, 41
PARCH, PARCH_LO = hx("#f2e4c2"), hx("#d8c49a")
for y in range(ry0, ry0 + 11):
    for x in range(rx0, rx0 + sw + 12):
        put(x, y, PARCH if y < ry0 + 9 else PARCH_LO)
for k, (x, d) in enumerate(((rx0 - 1, -1), (rx0 + sw + 12, 1))):
    for i in range(5):
        for y in range(ry0 + 3 + i // 2, ry0 + 13 - i // 2):
            put(x + d * i, y, PARCH_LO if i < 4 else None)
for x in range(rx0 - 5, rx0 + sw + 17):
    for y in range(ry0 - 1, ry0 + 14):
        c = can[y][x]
        if c in (PARCH, PARCH_LO):
            for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                if can[y + dy][x + dx] not in (PARCH, PARCH_LO, INK):
                    put(x + dx, y + dy, INK)
text(SUB, rx0 + 6, ry0 + 2, 1, hx("#3a2616"), hx("#3a2616"), outline=False)

# birds over the mountains
for bx, by in ((206, 58), (214, 54), (222, 60)):
    for x, y in ((0, 0), (1, 1), (2, 0), (-1, -1), (3, -1)):
        put(bx + x, by + y, hx("#4a4058"))

# a frame of leather and gold, like the layout's
for y in range(AH):
    for x in range(AW):
        e = min(x, y, AW - 1 - x, AH - 1 - y)
        if e < 2:
            put(x, y, hx("#2a1d14"))
        elif e == 2:
            put(x, y, hx("#c9a03a"))
        elif e == 3:
            put(x, y, hx("#5a3a22"))

# ------------------------------------------------------------------ out
px = []
for y in range(AH):
    line = []
    for x in range(AW):
        r, g, b = can[y][x]
        line.extend([[r, g, b, 255]] * Z)
    for _ in range(Z):
        px.append([list(p) for p in line])
pngio.write(os.path.join(sys.argv[1], "banner.png"), px)
print("banner written:", AW * Z, "x", AH * Z)
