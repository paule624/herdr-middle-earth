#!/usr/bin/env python3
"""Middle-earth: draws the places on the map in the cast's pixel-art style, front-facing, with the
same dark outline, the same grain (one art pixel = 3 logical px) and the same night tint, windows
and fires staying lit.

Bag End, the Prancing Pony, a barn, a well, two market stalls and a signpost in the Shire and Bree;
Rivendell's house by its waterfall; Orthanc; Meduseld, the golden hall of Edoras; the forge gate of
Erebor; and Minas Tirith, the white city.

Run: python3 village.py <mod folder>
Writes art/village/<place>.png and <place>-n.png (night), and village-data.js (each place's size in
logical px).
"""
import json, os, random, sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import pngio  # noqa: E402
from compagnie import Fig, hx, shade, night, S  # noqa: E402

K = 3   # logical px per art pixel
WIN = hx("#f6d46a")
WOOD = hx("#5a3a22")


class Place(Fig):
    """A Fig with a one-pixel margin for the outline and a few drawing helpers."""

    def __init__(self, w, h):
        super().__init__(w + 2, h + 2)

    def p(self, x, y, c, glow=False):
        self.px(x + 1, y + 1, c, glow)

    def r(self, x0, y0, x1, y1, c, glow=False):
        for y in range(y0, y1 + 1):
            for x in range(x0, x1 + 1):
                self.p(x, y, c, glow)

    def get(self, x, y):
        if 0 <= x + 1 < self.w and 0 <= y + 1 < self.h:
            return self.g[y + 1][x + 1]
        return None

    def stones(self, x0, y0, x1, y1, base, seed, h=2, w=4):
        rnd = random.Random(seed)
        dark, light = shade(base, 0.8), shade(base, 1.1)
        for y in range(y0, y1 + 1):
            off = ((y - y0) // h % 2) * (w // 2)
            for x in range(x0, x1 + 1):
                c = base if rnd.random() > 0.18 else light
                if (y - y0) % h == h - 1 or (x + off) % w == 0:
                    c = dark
                self.p(x, y, c)

    def thatch(self, rows, base, seed):
        """rows: (y, x0, x1) from the ridge down; straw streaks, a dark eave, a lit left edge."""
        rnd = random.Random(seed)
        lo, hi = shade(base, 0.78), shade(base, 1.12)
        last = rows[-1][0]
        for y, x0, x1 in rows:
            for x in range(x0, x1 + 1):
                c = base
                if (x + y // 2) % 4 == 0:
                    c = lo
                elif rnd.random() < 0.12:
                    c = hi
                if y == last:
                    c = shade(base, 0.62)
                elif x == x0:
                    c = hi
                self.p(x, y, c)

    def window(self, x0, y0, x1, y1, frame=WOOD, bar=True):
        self.r(x0, y0, x1, y1, frame)
        self.r(x0 + 1, y0 + 1, x1 - 1, y1 - 1, WIN, glow=True)
        if bar:
            mx = (x0 + x1) // 2
            self.r(mx, y0 + 1, mx, y1 - 1, frame)

    def arch(self, x0, y1, w, h, c, glow=False):
        """A round-topped opening, x0 left, y1 bottom, w wide, h high."""
        for y in range(y1 - h + 1, y1 + 1):
            for x in range(x0, x0 + w):
                top = y1 - h + 1
                inset = 0
                if y == top:
                    inset = max(1, w // 3)
                elif y == top + 1 and w > 3:
                    inset = 1
                if x0 + inset <= x < x0 + w - inset:
                    self.p(x, y, c, glow)

    def dome(self, cx, base, half, top, fill):
        """A hill: rows from top to base, half-width growing like a dome."""
        for y in range(top, base + 1):
            t = (y - top) / max(1, base - top)
            hw = int(half * (1 - (1 - t) ** 2.2) ** 0.5) + 1
            for x in range(cx - hw, cx + hw + 1):
                fill(x, y, x - (cx - hw))


# ------------------------------------------------------------------ the Shire and Bree
def smial():
    """Bag End: a hobbit hole in a grassy hill, the round green door with its knob in the middle."""
    f = Place(66, 42)
    cx, base = 33, 40
    grass, dark, light = hx("#8cb84e"), hx("#6a9a3a"), hx("#b4d46a")
    rnd = random.Random(4)
    f.r(46, 0, 48, 6, hx("#8e8478"))
    f.r(45, 0, 49, 0, hx("#6e665c"))

    def fill(x, y, i):
        c = grass
        roll = rnd.random()
        if roll < 0.10:
            c = dark
        elif roll < 0.16:
            c = light
        if i <= 1 and y < base - 4:
            c = light
        f.p(x, y, c)
    f.dome(cx, base, 31, 3, fill)
    for x in range(cx - 20, cx + 21, 5):
        f.p(x + rnd.randint(0, 2), 5 + abs(x - cx) // 6, dark)
    ring, door = hx("#b8843a"), hx("#3f7a3a")
    rad, cy = 10, base - 9
    for y in range(cy - rad, base):
        for x in range(cx - rad, cx + rad + 1):
            d2 = (x - cx) ** 2 + (y - cy) ** 2
            if d2 <= rad * rad:
                f.p(x, y, ring if d2 > (rad - 2) ** 2 else door)
    for y in range(cy - rad + 3, base):
        for x in (cx - 4, cx, cx + 4):
            if f.get(x, y) == door:
                f.p(x, y, shade(door, 0.8))
    f.p(cx, cy, hx("#f2d27a"))
    f.p(cx + 1, cy, hx("#c9a03a"))
    f.r(cx - 7, base, cx + 7, base, hx("#a89c8a"))
    for wx in (cx - 19, cx + 19):
        wy = base - 9
        for y in range(wy - 4, wy + 5):
            for x in range(wx - 4, wx + 5):
                d2 = (x - wx) ** 2 + (y - wy) ** 2
                if d2 <= 18:
                    if d2 > 8:
                        f.p(x, y, ring)
                    else:
                        f.p(x, y, WIN, glow=True)
        f.r(wx, wy - 2, wx, wy + 2, ring)
        f.r(wx - 2, wy, wx + 2, wy, ring)
    fence = hx("#7a5230")
    for x in (cx + 26, cx + 29, cx + 32):
        f.r(x, base - 6, x, base, fence)
    f.r(cx + 26, base - 5, cx + 32, base - 5, fence)
    f.r(cx + 26, base - 2, cx + 32, base - 2, fence)
    for x, c in ((cx - 26, "#d8485a"), (cx - 24, "#f2d27a"), (cx - 13, "#e87aa0"), (cx + 12, "#f2d27a"), (cx + 14, "#d8485a")):
        f.p(x, base - 1, hx(c))
        f.p(x, base, dark)
    return f


def taverne():
    """The Prancing Pony: thatch, timber and stone, a rearing white pony on its sign."""
    f = Place(60, 50)
    f.stones(40, 0, 45, 13, hx("#8e8478"), 3, 2, 3)
    f.r(39, 0, 46, 0, hx("#6e665c"))
    rows = [(y, int(12 - 12 * (y - 3) / 16), int(43 + 12 * (y - 3) / 16)) for y in range(3, 20)]
    f.thatch(rows, hx("#c9a24a"), 7)
    f.r(3, 20, 52, 30, hx("#efe4c8"))
    for x in (3, 17, 27, 38, 52):
        f.r(x, 20, x, 30, WOOD)
    f.r(3, 30, 52, 30, WOOD)
    for i in range(9):
        f.p(4 + i, 29 - i, WOOD)
        f.p(51 - i, 29 - i, WOOD)
    f.window(20, 22, 24, 27)
    f.window(30, 22, 34, 27)
    f.stones(3, 31, 52, 45, hx("#a89c8a"), 11)
    door = hx("#6b4428")
    f.arch(24, 45, 8, 13, door)
    f.r(27, 34, 28, 45, shade(door, 0.8))
    f.p(30, 40, hx("#e8c35a"))
    f.r(23, 46, 32, 46, hx("#7a6e60"))
    for wx in (8, 41):
        f.window(wx, 35, wx + 6, 40)
        f.r(wx - 1, 41, wx + 7, 42, hx("#7a5230"))
        for k, c in enumerate(("#d8485a", "#f2d27a", "#d8485a", "#e87aa0", "#d8485a")):
            f.p(wx + k + 1, 40 if k % 2 else 41, hx(c))
    f.r(53, 28, 58, 28, WOOD)
    f.p(54, 29, hx("#3a2a1c"))
    f.p(57, 29, hx("#3a2a1c"))
    f.r(53, 30, 58, 36, hx("#3a5a3a"))
    pony = hx("#f2ede0")
    for x, y in ((56, 31), (57, 31), (56, 32), (55, 33), (56, 33), (54, 33), (55, 34), (54, 35), (56, 34)):
        f.p(x, y, pony)
    for bx in (34, 37):
        f.r(bx, 42, bx + 2, 46, hx("#8a5a30"))
        f.r(bx, 43, bx + 2, 43, hx("#5a5a62"))
        f.p(bx, 44, shade(hx("#8a5a30"), 1.15))
    return f


def grange():
    """A Shire barn: red planks, a gambrel roof, the hay loft, a pitchfork and a bale."""
    f = Place(48, 41)
    ox = 2
    roof = hx("#6a4a3a")
    for y in range(0, 16):
        if y < 7:
            x0, x1 = 16 - 2 * y, 31 + 2 * y
        else:
            x0, x1 = 4 - (y - 7) // 3, 43 + (y - 7) // 3
        for x in range(x0, x1 + 1):
            c = roof if (x + y) % 3 else shade(roof, 0.82)
            if y == 15:
                c = shade(roof, 0.6)
            elif x == x0:
                c = shade(roof, 1.25)
            f.p(x + ox - 2, y, c)
    red = hx("#a4442e")
    f.r(2, 16, 41, 38, red)
    for x in range(3, 41, 3):
        f.r(x, 16, x, 38, shade(red, 0.82))
    f.r(2, 16, 3, 38, shade(red, 1.15))
    white = hx("#efe8d8")
    f.r(18, 7, 25, 14, white)
    f.r(19, 8, 24, 14, hx("#2e2018"))
    f.r(19, 12, 24, 14, hx("#e8c35a"))
    f.p(20, 11, hx("#e8c35a"))
    f.p(23, 11, hx("#d4a83a"))
    f.r(12, 21, 31, 38, white)
    f.r(13, 22, 21, 38, shade(red, 0.9))
    f.r(22, 22, 30, 38, shade(red, 0.9))
    f.r(21, 22, 22, 38, white)
    for i in range(17):
        y = 22 + i
        f.p(13 + i * 8 // 16, y, white)
        f.p(21 - i * 8 // 16, y, white)
        f.p(22 + i * 8 // 16, y, white)
        f.p(30 - i * 8 // 16, y, white)
    f.r(39, 34, 46, 39, hx("#e0b84a"))
    f.r(39, 36, 46, 36, hx("#b88a2a"))
    f.r(46, 28, 46, 39, hx("#7a5230"))
    for x in (45, 46, 47):
        f.p(x, 27 if x != 46 else 28, hx("#9a9aa2"))
    return f


def puits():
    """A stone well under a little shingled roof, a bucket on its rope."""
    f = Place(20, 22)
    f.thatch([(y, 9 - 2 * y, 10 + 2 * y) for y in range(0, 5)], hx("#8a5a30"), 2)
    f.r(2, 5, 3, 13, WOOD)
    f.r(16, 5, 17, 13, WOOD)
    f.r(3, 6, 16, 6, shade(WOOD, 0.85))
    f.r(9, 7, 9, 10, hx("#c8b080"))
    f.r(8, 10, 10, 12, hx("#7a7a84"))
    f.p(8, 10, hx("#a8a8b0"))
    f.stones(1, 14, 18, 21, hx("#9a9286"), 5, 2, 3)
    f.r(1, 13, 18, 13, hx("#c8bfb0"))
    f.r(3, 13, 16, 13, hx("#2a3a4a"))
    return f


def etal(stripe, goods):
    """A market stall: a scalloped striped awning on four posts, goods on the counter."""
    f = Place(32, 26)
    cream = hx("#f2e8d0")
    col = hx(stripe)
    for y in range(0, 7):
        x0, x1 = 3 - y // 3, 28 + y // 3
        for x in range(x0, x1 + 1):
            c = col if (x // 3) % 2 == 0 else cream
            if y == 0:
                c = shade(c, 1.08)
            f.p(x, y, c)
    for x in range(1, 31):
        if (x // 3) % 2 == 0 or x % 3 == 1:
            f.p(x, 7, col if (x // 3) % 2 == 0 else cream)
    for x in (2, 29):
        f.r(x, 8, x, 25, WOOD)
    f.r(1, 16, 30, 17, hx("#8a5a30"))
    f.r(2, 18, 29, 25, hx("#7a4a28"))
    for x in range(4, 29, 4):
        f.r(x, 18, x, 25, shade(hx("#7a4a28"), 0.82))
    rnd = random.Random(len(goods))
    for i, (c, kind) in enumerate(goods):
        x = 4 + i * 6
        if kind == "round":
            f.r(x, 13, x + 3, 15, hx(c))
            f.r(x + 1, 12, x + 2, 12, hx(c))
            f.p(x + 1, 13, shade(hx(c), 1.25))
            f.p(x + 2, 11, hx("#4a7a2a"))
        elif kind == "pot":
            f.r(x, 12, x + 3, 15, hx(c))
            f.r(x + 1, 11, x + 2, 11, shade(hx(c), 0.8))
            f.p(x, 13, shade(hx(c), 1.2))
        elif kind == "cloth":
            f.r(x, 13, x + 4, 15, hx(c))
            f.r(x, 14, x + 4, 14, shade(hx(c), 0.8))
        elif kind == "bread":
            f.r(x, 14, x + 4, 15, hx(c))
            f.r(x + 1, 13, x + 3, 13, hx(c))
            for k in (1, 3):
                f.p(x + k, 14, shade(hx(c), 0.8))
        rnd.random()
    return f


def panneau():
    """A signpost at the crossroads: three boards pointing east and west."""
    f = Place(18, 24)
    f.r(8, 1, 9, 23, WOOD)
    f.p(8, 1, shade(WOOD, 1.2))
    board = hx("#b8864a")
    ink = hx("#4a2e1a")
    for y, right in ((3, True), (8, False), (13, True)):
        if right:
            f.r(6, y, 15, y + 3, board)
            f.r(16, y + 1, 16, y + 2, board)
            f.r(7, y + 1, 13, y + 1, ink)
            f.r(7, y + 2, 11, y + 2, ink)
        else:
            f.r(2, y, 11, y + 3, board)
            f.r(1, y + 1, 1, y + 2, board)
            f.r(4, y + 1, 10, y + 1, ink)
            f.r(6, y + 2, 10, y + 2, ink)
        f.r(6 if right else 2, y + 3, 15 if right else 11, y + 3, shade(board, 0.75))
    f.r(5, 22, 12, 23, hx("#6a9a3a"))
    f.p(6, 21, hx("#8cb84e"))
    f.p(11, 21, hx("#8cb84e"))
    return f


# ------------------------------------------------------------------ the far places
def temple():
    """Rivendell: an elven house of pale stone, arched windows, sweeping roofs, a waterfall beside."""
    f = Place(70, 58)
    rock = hx("#8a8478")
    for y in range(4, 58):
        for x in range(0, 12 - (y < 10) * (10 - y)):
            f.p(x, y, rock if (x * 7 + y * 3) % 11 else shade(rock, 0.8))
    rnd = random.Random(3)
    for y in range(6, 58):
        for x in range(3, 9):
            c = hx("#8ac4e0") if (y + x * 3 + rnd.randint(0, 2)) % 5 else hx("#e8f6ff")
            f.p(x, y, c)
    f.r(1, 54, 11, 57, hx("#cfe8f4"))
    stone = hx("#efe6d2")
    roof = hx("#4f7f86")
    # the tower and its spire
    f.r(55, 12, 65, 57, stone)
    f.r(64, 12, 65, 57, shade(stone, 0.85))
    for y in range(0, 12):
        hw = y // 2
        f.r(60 - hw, y, 60 + hw, y, roof if y < 11 else shade(roof, 0.65))
        f.p(60 - hw, y, shade(roof, 1.25))
    f.p(60, 0, hx("#e8c35a"))
    for y in (17, 30):
        f.arch(58, y + 6, 5, 7, WIN, glow=True)
        f.r(60, y + 2, 60, y + 6, shade(stone, 0.7))
    # the hall, its sweeping roof with up-turned eaves
    f.r(13, 30, 54, 57, stone)
    f.r(13, 30, 14, 57, shade(stone, 1.04))
    f.r(53, 30, 54, 57, shade(stone, 0.85))
    for y in range(14, 30):
        t = (y - 14) / 15
        x0, x1 = int(28 - 18 * t), int(40 + 18 * t)
        for x in range(x0, x1 + 1):
            c = roof if (x + y) % 4 else shade(roof, 0.85)
            if y == 29:
                c = shade(roof, 0.6)
            elif x == x0:
                c = shade(roof, 1.25)
            f.p(x, y, c)
    f.p(8, 27, roof)
    f.p(9, 28, roof)
    f.p(60, 27, shade(roof, 0.8))
    f.p(59, 28, shade(roof, 0.8))
    f.r(33, 11, 35, 13, roof)
    f.p(34, 10, hx("#e8c35a"))
    for wx in (17, 26, 42):
        f.arch(wx, 44, 6, 11, WIN, glow=True)
        f.r(wx + 2, 36, wx + 3, 44, shade(stone, 0.75))
    for x in (15, 24, 40, 50):
        f.r(x, 32, x, 57, shade(stone, 0.88))
    door = hx("#7a5a3a")
    f.arch(32, 57, 6, 12, door)
    f.r(34, 47, 35, 57, shade(door, 0.8))
    f.r(13, 47, 54, 47, shade(stone, 0.8))
    f.r(29, 57, 41, 57, shade(stone, 0.75))
    for x, y in ((45, 52), (47, 51), (49, 52), (19, 52), (21, 51)):
        f.p(x, y, hx("#d8a03a"))
        f.p(x, y + 1, hx("#c8782a"))
    return f


def tour():
    """Orthanc: a black, many-sided tower ending in four horns."""
    f = Place(28, 74)
    black = hx("#2a2a33")
    for y in range(8, 66):
        hw = 7 + (y - 8) // 22
        for x in range(13 - hw, 14 + hw + 1):
            i = x - (13 - hw)
            c = black
            if i % 4 == 1:
                c = hx("#4a4a58")
            elif i % 4 == 3:
                c = hx("#1e1e26")
            if i == 0:
                c = hx("#5a5a6a")
            f.p(x, y, c)
    # the horns
    horns = [((5, 8), (4, 4), (3, 0)), ((10, 8), (10, 4), (9, 1)), ((17, 8), (17, 4), (18, 1)), ((22, 8), (23, 4), (24, 0))]
    for pts in horns:
        for (x0, y0), (x1, y1) in zip(pts, pts[1:]):
            for k in range(0, 5):
                x = round(x0 + (x1 - x0) * k / 4)
                y = round(y0 + (y1 - y0) * k / 4)
                f.r(x, y, x + 1, y, hx("#3a3a46"))
    f.r(5, 8, 23, 9, hx("#3a3a46"))
    f.r(12, 30, 15, 33, hx("#c8402a"), glow=True)
    f.r(13, 30, 14, 33, hx("#ffb04a"), glow=True)
    f.r(11, 46, 16, 47, hx("#1a1a20"))
    # foot, stair and door
    f.r(2, 66, 25, 73, hx("#3a3a44"))
    f.stones(2, 66, 25, 73, hx("#3a3a44"), 8, 2, 4)
    f.r(11, 58, 16, 65, hx("#141418"))
    f.r(12, 57, 15, 57, hx("#141418"))
    for k, y in enumerate(range(66, 74)):
        f.r(11 - k // 2, y, 16 + k // 2, y, hx("#55555f") if y % 2 else hx("#46464f"))
    return f


def caserne():
    """Meduseld, the golden hall of Edoras: a thatched gable of gold, crossed horse heads, a green banner."""
    f = Place(66, 62)
    gold = hx("#d4a83a")
    for y in range(8, 36):
        t = (y - 8) / 27
        hw = int(2 + 29 * t)
        rows_y = y
        for x in range(33 - hw, 33 + hw + 1):
            c = gold
            if (x + y // 2) % 4 == 0:
                c = shade(gold, 0.8)
            if y == 35:
                c = shade(gold, 0.6)
            elif x == 33 - hw:
                c = shade(gold, 1.12)
            f.p(x, rows_y, c)
    # the crossed gable boards and their horse heads
    trim = hx("#8a5a2a")
    for k in range(0, 28):
        f.p(33 - k, 8 + k, trim)
        f.p(33 + k, 8 + k, trim)
    for k in range(1, 7):
        f.p(33 + k, 8 - k, trim)
        f.p(33 - k, 8 - k, trim)
    for hx_, d in ((39, 1), (27, -1)):
        f.r(min(hx_, hx_ + 2 * d), 1, max(hx_, hx_ + 2 * d), 2, hx("#e8c35a"))
        f.p(hx_ + 2 * d, 3, hx("#e8c35a"))
    # the gable's face: carved wood, a sun disc
    face = hx("#7a4a2a")
    for y in range(20, 36):
        hw = int(2 + 29 * (y - 8) / 27) - 6
        if hw > 0:
            f.r(33 - hw, y, 33 + hw, y, face)
    for y in range(24, 30):
        for x in range(30, 37):
            if (x - 33) ** 2 + (y - 27) ** 2 <= 9:
                f.p(x, y, hx("#e8c35a"))
    f.r(14, 32, 52, 33, hx("#3f6a3a"))
    for x in range(15, 52, 3):
        f.p(x, 32, hx("#e8c35a"))
    # walls and doors
    f.r(6, 36, 60, 54, hx("#6a4428"))
    for x in (6, 16, 26, 40, 50, 60):
        f.r(x, 36, x + 1, 54, hx("#4a2e1a"))
        f.p(x, 37, hx("#e8c35a"))
    f.r(6, 38, 60, 39, hx("#3f6a3a"))
    for x in range(7, 60, 4):
        f.p(x, 38, hx("#e8c35a"))
    door = hx("#8a5a2a")
    f.r(27, 42, 38, 54, door)
    f.r(32, 42, 33, 54, shade(door, 0.7))
    for x, y in ((29, 45), (35, 45), (29, 50), (35, 50)):
        f.p(x, y, hx("#e8c35a"))
    f.window(10, 42, 13, 47, hx("#4a2e1a"), bar=False)
    f.window(53, 42, 56, 47, hx("#4a2e1a"), bar=False)
    # the stair and its stone
    for k, y in enumerate(range(55, 62)):
        f.r(20 - k, y, 45 + k, y, hx("#b8ae9c") if y % 2 else hx("#9a9080"))
    # banner: a white horse on green
    f.r(1, 10, 1, 61, WOOD)
    f.r(2, 11, 6, 22, hx("#2f6a35"))
    for x, y in ((3, 14), (4, 14), (4, 15), (5, 15), (3, 16), (5, 17), (3, 17)):
        f.p(x, y, hx("#f2ede0"))
    f.p(2, 23, hx("#2f6a35"))
    f.p(6, 23, hx("#2f6a35"))
    return f


def atelier():
    """Erebor: a dwarven gate cut in the mountain, its forge glowing, an anvil before it."""
    f = Place(66, 50)
    rock = hx("#7a7068")
    rnd = random.Random(9)
    for y in range(0, 50):
        t = y / 49
        hw = int(2 + 31 * (t ** 0.7))
        peak = 33 + int(3 * (1 - t))
        for x in range(peak - hw, peak + hw + 1):
            if 0 <= x < 66:
                c = rock
                roll = rnd.random()
                if roll < 0.12:
                    c = shade(rock, 0.82)
                elif roll < 0.18:
                    c = shade(rock, 1.15)
                if x <= peak - hw + 1:
                    c = shade(rock, 1.2)
                f.p(x, y, c)
    for y in range(0, 7):
        hw = int(2 + 31 * ((y / 49) ** 0.7)) - 1
        f.r(36 - hw, y, 36 + hw - (y % 2), y, hx("#eef0f4"))
    frame = hx("#b8ae9c")
    # stepped dwarven lintel and pillars
    f.r(18, 18, 47, 20, frame)
    f.r(20, 16, 45, 17, shade(frame, 1.1))
    f.r(24, 14, 41, 15, frame)
    for x in range(22, 44, 3):
        f.p(x, 19, hx("#e8c35a"))
    f.r(19, 21, 22, 49, frame)
    f.r(43, 21, 46, 49, frame)
    f.r(22, 21, 22, 49, shade(frame, 0.8))
    f.r(43, 21, 43, 49, shade(frame, 1.1))
    # the gate, the forge glowing within
    f.r(23, 21, 42, 49, hx("#2a1e18"))
    for y in range(36, 50):
        for x in range(25, 41):
            d = abs(x - 32.5) + (49 - y) * 0.9
            if d < 6:
                f.p(x, y, hx("#ffe08a"), glow=True)
            elif d < 10:
                f.p(x, y, hx("#ff9a3a"), glow=True)
            elif d < 13:
                f.p(x, y, hx("#c8502a"), glow=True)
    # anvil, hammer and an ore cart
    f.r(50, 45, 56, 46, hx("#4a4a52"))
    f.r(52, 47, 54, 49, hx("#3a3a42"))
    f.r(49, 45, 49, 45, hx("#4a4a52"))
    f.r(57, 41, 57, 44, WOOD)
    f.r(56, 40, 58, 40, hx("#8a8a94"))
    f.r(6, 44, 14, 48, hx("#6a4428"))
    f.r(7, 42, 13, 43, hx("#8a8a94"))
    f.p(9, 42, hx("#e8c35a"))
    f.p(12, 42, hx("#c8ccd4"))
    f.p(7, 49, hx("#2a2420"))
    f.p(13, 49, hx("#2a2420"))
    return f


def hotel():
    """Minas Tirith: seven white tiers against the grey mountain, the great gate, the white tower."""
    f = Place(100, 92)
    mount = hx("#8a8696")
    for y in range(6, 92):
        t = (y - 6) / 85
        x0 = max(0, int(40 - 52 * t ** 0.8))
        x1 = min(99, int(44 + 70 * t ** 0.8))
        for x in range(x0, x1 + 1):
            c = mount if (x * 3 + y * 5) % 13 else shade(mount, 0.85)
            if x <= x0 + 1:
                c = shade(mount, 1.15)
            f.p(x, y, c)
    for y in range(6, 16):
        t = (y - 6) / 85
        x0, x1 = int(40 - 52 * t ** 0.8), int(44 + 70 * t ** 0.8)
        f.r(x0, y, x1 - (y % 3), y, hx("#eef0f4"))
    white, roofc = hx("#eeeae0"), hx("#6a7488")
    for i in range(7):
        x0, x1 = 3 + 6 * i, 96 - 6 * i
        top = 84 - 9 * i
        # houses behind the wall
        for x in range(x0 + 1, x1, 5):
            f.r(x, top - 3, x + 3, top - 1, hx("#e2dccc"))
            f.r(x, top - 4, x + 3, top - 4, roofc)
            f.p(x + 1, top - 2, WIN if i % 2 else hx("#8a8494"), glow=bool(i % 2))
        f.r(x0, top, x1, top + 5, white)
        f.r(x0, top + 4, x1, top + 5, shade(white, 0.86))
        f.r(x0, top, x0, top + 5, shade(white, 1.04))
        for x in range(x0, x1 + 1, 2):
            f.p(x, top - 1, white)
    # the prow of rock splitting the tiers
    for y in range(30, 90):
        hw = (y - 30) // 12
        f.r(49 - hw, y, 50 + hw, y, shade(white, 0.94))
        f.p(50 + hw, y, shade(white, 0.8))
    # the citadel and the White Tower
    f.r(40, 22, 59, 27, white)
    f.r(47, 4, 52, 22, white)
    f.r(52, 4, 52, 22, shade(white, 0.82))
    f.r(48, 2, 51, 3, white)
    f.r(49, 0, 50, 1, white)
    f.p(50, 8, WIN, glow=True)
    f.p(49, 13, WIN, glow=True)
    f.r(51, 0, 51, 0, hx("#c8ccd4"))
    for x in range(41, 59, 2):
        f.p(x, 21, white)
    # the great gate
    f.r(44, 81, 55, 89, hx("#d8d2c2"))
    f.arch(46, 89, 8, 8, hx("#2a2a30"))
    f.r(49, 83, 50, 89, hx("#4a4a54"))
    f.r(0, 90, 99, 91, hx("#b8ae9c"))
    return f


PLACES = {
    "smial": smial, "taverne": taverne, "grange": grange, "puits": puits, "panneau": panneau,
    "etal1": lambda: etal("#b8402e", [("#c83a2a", "round"), ("#e8a030", "round"), ("#d8a04a", "bread"), ("#c83a2a", "round")]),
    "etal2": lambda: etal("#3a5a8a", [("#8a5a3a", "pot"), ("#5a7aaa", "cloth"), ("#a84a6a", "cloth"), ("#b8784a", "pot")]),
    "temple": temple, "tour": tour, "caserne": caserne, "atelier": atelier, "hotel": hotel,
}


def save(f, path, dark=False):
    px = []
    for y in range(f.h):
        line = []
        for x in range(f.w):
            c = f.g[y][x]
            if c is None:
                cell = [0, 0, 0, 0]
            else:
                if dark and (x, y) not in f.glow:
                    c = night(c)
                cell = [c[0], c[1], c[2], 255]
            line.extend([cell] * S)
        for _ in range(S):
            px.append([list(p) for p in line])
    pngio.write(path, px)


def main(mod):
    out = os.path.join(mod, "art", "village")
    os.makedirs(out, exist_ok=True)
    sizes = {}
    for name, fn in PLACES.items():
        f = fn()
        f.outline()
        save(f, os.path.join(out, f"{name}.png"))
        save(f, os.path.join(out, f"{name}-n.png"), dark=True)
        sizes[name] = [f.w * K, f.h * K]
    with open(os.path.join(mod, "data", "village-data.js"), "w") as fh:
        fh.write("// Generated by tools/village.py: the places' sprites (art/village/<place>[-n].png), size in logical px.\n")
        fh.write(f"export const VILLAGE = {json.dumps(sizes)};\n")
    print("places written:", len(PLACES))


if __name__ == "__main__":
    main(sys.argv[1])
