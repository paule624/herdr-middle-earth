"""Middle-earth: the life of the title card's world (apercu.py), frame by frame: stars, the sun's halo,
clouds, an eagle and birds, the beacons catching, the river's glints, the smoke of Bag End, the party
tree in the wind, the grass at the front and a butterfly.
"""
import math, random

import toile
from compagnie import hx
from gestes import dither
from toile import LOOP, TAU, get, put
from paysage import BEACONS, CITY, CROWN, RIVER, SKYSET, STAR, STARS, SUN, SUNK, TREE, WATER


def wind(x, t):
    return math.sin(TAU * (t / 32 - x / 90))


# ------------------------------------------------------------------ the sky's life
CLOUDS = [(14, 68, [(0, 0, 9, 4), (9, -2, 9, 6), (20, 0, 9, 4)], 0.0),
          (70, 62, [(0, 0, 8, 3), (8, -2, 8, 5), (17, -1, 8, 4), (26, 0, 7, 3)], 1.7),
          (286, 50, [(0, 0, 7, 3), (8, -1, 8, 4), (17, 0, 6, 3)], 3.1),
          (4, 30, [(0, 0, 9, 2), (12, 0, 10, 3), (24, 0, 8, 2)], 4.4)]


def clouds(t):
    for cx, cy, blobs, ph in CLOUDS:
        ox = cx + round(2.6 * math.sin(TAU * t / LOOP + ph))
        cells = set()
        for bx, by, rx, ry in blobs:
            for y in range(-ry, 1):
                for x in range(-rx, rx + 1):
                    if (x / rx) ** 2 + (y / ry) ** 2 <= 1:
                        cells.add((ox + bx + x, cy + by + y))
        for x, y in cells:
            if get(x, y) not in SKYSET and get(x, y) != STAR:
                continue
            c = hx("#f8e6cf")
            if (x, y - 1) not in cells:
                c = hx("#fffaf0")
            elif (x, y + 1) not in cells or (x, y + 2) not in cells:
                c = hx("#eec7a6")
            put(x, y, c)


def heavens(t):
    for x, y, ph in STARS:
        if (t + ph) % 24 < 15:
            put(x, y, STAR)
            if (t + ph) % 24 < 3:
                for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                    put(x + dx, y + dy, hx("#9fb6e0"))
    rad = 14.5 + (0, 1, 2, 1)[(t // 6) % 4]
    for i in range(140):
        a = TAU * i / 140
        x, y = round(SUN[0] + rad * math.cos(a)), round(SUN[1] + rad * math.sin(a))
        if (x + y) % 2 == 0 and get(x, y) in SKYSET:
            put(x, y, hx("#fbe0a8"))
    clouds(t)
    # a great eagle wheeling over the Shire
    a = TAU * t / LOOP
    ex, ey = round(128 + 24 * math.cos(a)), round(72 + 4 * math.sin(a))
    amp = math.sin(TAU * t / 12) if (t // 24) % 2 == 0 else 0.3 + 0.1 * math.sin(TAU * t / 24)
    for side in (-1, 1):
        for i in range(1, 10):
            yy = ey - round(amp * 4 * (i / 9) ** 1.4)
            put(ex + side * i, yy, hx("#3f2a18") if i >= 7 else hx("#6b4a2a"))
            if i < 6:
                put(ex + side * i, yy + 1, hx("#6b4a2a"))
    for dy, c in ((-1, "#e8dcc0"), (0, "#6b4a2a"), (1, "#6b4a2a"), (2, "#3f2a18")):
        put(ex, ey + dy, hx(c))
    # small birds over the white city
    for i, (bx, by) in enumerate(((286, 60), (294, 56), (302, 62))):
        bx += round(3 * math.sin(TAU * t / 48 + i))
        up = (t // 4 + i) % 2
        for dx, dy in ((0, 0), (-1, -1 if up else 0), (1, -1 if up else 0), (-2, -2 if up else 1), (2, -2 if up else 1)):
            put(bx + dx, by + dy, hx("#3a3350"))


def far_life(t):
    # the beacons: each catches in turn, burns, and all die down before the loop closes
    for i, (px_, py_) in enumerate(BEACONS):
        lit = 12 + 10 * i
        if lit <= t < 90:
            big = t - lit > 2 and t < 86
            put(px_, py_ - 1, hx("#5a4030"))
            put(px_, py_ - 2, hx("#ffb040") if (t + i) % 4 < 2 else hx("#ff7a2a"))
            if big:
                put(px_, py_ - 3, hx("#ffe890") if (t + i) % 4 < 2 else hx("#ffb040"))
                for dx, dy in ((-1, -2), (1, -2), (0, -4), (-1, -3), (1, -3)):
                    if (t + i + dx) % 3 != 1:
                        put(px_ + dx, py_ + dy, hx("#ff9a3a"))
                for dx, dy in ((-2, -2), (2, -2), (0, -5), (-2, -4), (2, -4)):
                    if (t + i * 3 + dx + dy) % 4 == 0:
                        put(px_ + dx, py_ + dy, hx("#ffd98a"))
    flap = (t // 6) % 2                                                    # the banner on the tower
    put(CITY, 78 + SUNK, hx("#2f6a35"))
    put(CITY + 1, 78 + SUNK + flap, hx("#2f6a35"))
    put(CITY + 2, 79 + SUNK - flap, hx("#2f6a35"))
    for x, y in RIVER:
        if toile.cv[y][x] == WATER and (x - t // 4) % 8 == 0 and (y + x // 8) % 2 == 0:
            put(x, y, hx("#c8e6ff"))


def tree_life(t):
    x, foot, cy = TREE
    for k in range(0, LOOP, 12):                                          # smoke from Bag End's chimney
        age = (t - k) % LOOP
        if age < 40:
            sx_ = CHIMNEY[0] - 0.011 * age * age + 0.8 * math.sin(age / 6 + k)
            sy_ = CHIMNEY[1] - 0.55 * age
            rad = 1.2 + age * 0.05
            for yy in range(int(sy_ - 3), int(sy_ + 4)):
                for xx in range(int(sx_ - 3), int(sx_ + 4)):
                    if math.hypot(xx - sx_, yy - sy_) <= rad and (age < 22 or dither(xx, yy, 1 - (age - 22) / 20)):
                        put(xx, yy, hx("#efe9df") if yy <= sy_ else hx("#d6cfc4"))
    sway = 1 if wind(x, t) > 0.45 else 0
    for (xx, yy), c in CROWN.items():
        put(xx + (sway if yy < cy - 3 else 0), yy, c)
    for k in (0, 48):                                                     # two leaves let go
        age = (t - k) % LOOP
        if age < 44:
            lx = x + 12 + age * 0.15 + 2.5 * math.sin(age / 5)
            ly = cy + 6 + age * 0.75
            put(round(lx), round(ly), hx("#b8d46a") if (age // 3) % 2 else hx("#e8c35a"))


CHIMNEY = (52, 98)
TUFTS = [(random.Random(40 + i).randint(6, 312), random.Random(90 + i).choice((154, 155, 155)), i) for i in range(34)]


def front(t):
    """The grass at the very front, bending as the wind passes, and a butterfly over the garden."""
    for x, y, i in TUFTS:
        w = 1 if wind(x, t) > 0.3 else 0
        c = hx("#74ae4c") if i % 3 else hx("#8cc45a")
        put(x, y, c)
        put(x, y - 1, c)
        put(x + w, y - 2, c)
        put(x + 2, y, c)
        put(x + 2 + w, y - 1, c)
        if i % 9 == 0:
            put(x + 1 + w, y - 3, hx(("#f2d27a", "#f4f0e6", "#e87aa0")[i % 3]))
    bx, by = round(120 + 9 * math.sin(TAU * t / 48)), round(131 + 3 * math.sin(TAU * t / 24 + 1))
    put(bx, by, hx("#3a2a1c"))
    if (t // 2) % 2:
        put(bx - 1, by - 1, hx("#ffe36a"))
        put(bx + 1, by - 1, hx("#ffe36a"))
    else:
        put(bx - 1, by, hx("#ffe36a"))
        put(bx + 1, by, hx("#ffe36a"))
