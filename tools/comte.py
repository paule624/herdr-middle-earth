"""Middle-earth: the places of the Shire and Bree (village.py): Bag End, the Prancing Pony, a barn, a
well, a market stall and a signpost.
"""
import random

from grille import hx, shade
from lieu import WIN, WOOD, Place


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
