"""Middle-earth: the still world of the title card (apercu.py), painted once: the dawn sky, the Misty
Mountains and the white city, the hills, Rivendell by its waterfall, the Old Forest, the river and the road, Sam's garden,
Gimli's crag, the party tree and Bag End.
"""
import math, random

import toile, village
from compagnie import OUTLINE, Fig, hx, shade
from gestes import WHITE, dither, line
from toile import AW, AH, blit, disc, put, rect


SKY = [hx(c) for c in ("#2c4a8c", "#4672b6", "#79a5d6", "#b3d1e4", "#efe0b9", "#f8ca8e", "#f3a970")]
SKYSET = set(SKY)
HORIZON = 112
SUN = (116, 101)
STAR = hx("#e4ecff")
rnd = random.Random(2026)
STARS = []
while len(STARS) < 16:
    sx_, sy_ = rnd.randint(8, 311), rnd.randint(7, 44)
    if not (40 < sx_ < 280 and sy_ > 8):
        STARS.append((sx_, sy_, rnd.randint(0, 23)))


def sky():
    n = len(SKY) - 1
    for y in range(AH):
        t = min(0.999, y / HORIZON) * n
        i = int(t)
        f = min(1, max(0, (t - i - 0.3) / 0.4))       # flat bands, a dithered seam between them
        for x in range(AW):
            toile.cv[y][x] = SKY[i + 1] if dither(x, y, f) else SKY[i]
    disc(SUN[0], SUN[1], 12, hx("#ffcf70"))
    disc(SUN[0], SUN[1], 10.5, hx("#ffe69a"))
    disc(SUN[0], SUN[1], 7, hx("#fff6d0"))


def mountains(peaks, slope, base, cols, snow):
    lit, mid, dark, deep = (hx(c) for c in cols)
    for x in range(AW):
        px_, py_ = min(peaks, key=lambda p: p[1] + abs(x - p[0]) * slope)
        top = int(py_ + abs(x - px_) * slope) + (1 if (x * 7) % 5 == 0 else 0)
        left = x <= px_
        for y in range(top, base):
            c = lit if left else dark
            if left and (px_ - x + (y - py_) // 3) % 7 == 0:
                c = mid
            if not left and (x - px_ + (y - py_) // 2) % 6 == 0:
                c = deep
            if y - py_ < 6 + (x % 3) and y - top < 6:
                c = hx(snow[0]) if left else hx(snow[1])
            put(x, y, c)


FAR = [(150, 82), (172, 69), (196, 76), (222, 64), (246, 72), (270, 65), (292, 74), (312, 67)]
NEAR = [(160, 94), (184, 80), (206, 88), (228, 76), (254, 86), (276, 78), (300, 87)]
BEACONS = [NEAR[i] for i in (5, 4, 3, 2, 1)]          # they catch from Gondor westward


CITY = 305
SUNK = 4            # how far the city's foot goes down behind the near hill, or it would float over it


def white_city():
    """Minas Tirith, far off against the mountain's dark face: five walled tiers, the prow of rock
    that cuts them, the white tower. Its lowest wall stands behind the hills, which hide its foot."""
    cx = CITY
    for i in range(5):
        half, y = 10 - 2 * i, 108 + SUNK - 4 * i
        for x in range(cx - half, cx + half + 1):
            lit = x < cx
            if (x + i) % 2 == 0:
                put(x, y - 1, hx("#fbf8f0") if lit else hx("#dcd6c8"))
            put(x, y, hx("#fbf8f0") if lit else hx("#dcd6c8"))
            put(x, y + 1, hx("#ece7db") if lit else hx("#c9c3b6"))
            put(x, y + 2, hx("#ece7db") if lit else hx("#c9c3b6"))
            put(x, y + 3, hx("#b4aea2"))
        for x in range(cx - half + 2, cx + half - 1, 3):
            if x not in (cx, cx + 1):
                put(x, y + 2, hx("#6e6880"))
    for y in range(91 + SUNK, 112 + SUNK):
        put(cx, y, hx("#a39d92"))
        put(cx + 1, y, hx("#8a8479"))
    rect(cx - 1, 80 + SUNK, cx - 1, 91 + SUNK, WHITE)
    rect(cx, 80 + SUNK, cx, 91 + SUNK, hx("#dcd6c8"))
    put(cx - 1, 79 + SUNK, WHITE)
    put(cx - 1, 78 + SUNK, hx("#c9c3b6"))


def hill_top(x, base, amp, per, ph):
    return int(base - amp * (0.5 + 0.5 * math.sin(x / per + ph)) - amp * 0.35 * math.sin(x / (per * 0.41) + ph * 2))


H1 = (114, 7, 26, 0.6, hx("#a3c873"), hx("#bcdc8a"))
H2 = (122, 6, 17, 2.4, hx("#86b458"), hx("#a0cc6c"))
H3 = (133, 5, 31, 4.0, hx("#6ea446"), hx("#88bc58"))


def hills(h, seed):
    base, amp, per, ph, col, rim = h
    r = random.Random(seed)
    for x in range(AW):
        top = hill_top(x, base, amp, per, ph)
        for y in range(top, AH):
            put(x, y, rim if y == top else (shade(col, 0.93) if r.random() < 0.05 else col))


def bush(x, y, r, col):
    """A far tree: a round crown lit from the sun's side, a stub of trunk."""
    put(x, y, hx("#5a3e24"))
    put(x, y - 1, hx("#5a3e24"))
    for yy in range(y - 2 * r - 1, y):
        for xx in range(x - r, x + r + 1):
            if math.hypot(xx - x, yy - (y - r - 1)) <= r:
                c = col
                if xx < x and yy < y - r - 1:
                    c = shade(col, 1.2)
                elif xx > x and yy > y - r - 1:
                    c = shade(col, 0.8)
                put(xx, yy, c)


RIVER = set()
WATER = hx("#4f8fd0")


def river():
    for x in range(126, AW):
        y = 126 + round(2.5 * math.sin(x / 19.0))
        put(x, y, hx("#8cc0ec"))
        put(x, y + 1, WATER)
        put(x, y + 2, WATER)
        RIVER.update(((x, y + 1), (x, y + 2)))


def far_road():
    pts = [(129, 143), (134, 139), (146, 135), (160, 133), (176, 131), (190, 129), (204, 126), (222, 122),
           (244, 119), (262, 116)]
    for i, ((xa, ya), (xb, yb)) in enumerate(zip(pts, pts[1:])):
        w = max(0, 2 - i // 2)
        for x, y in line(xa, ya, xb, yb):
            for k in range(-w // 2, w // 2 + 1):
                put(x, y + k, hx("#e6d3a2") if i < 5 else hx("#d9d0ae"))


ROAD_TOP, ROAD_BOT = 143, 152


def ground():
    r = random.Random(5)
    for y in range(137, AH):
        for x in range(AW):
            if y < ROAD_TOP:
                c = hx("#5f9a3c") if r.random() > 0.08 else hx("#548c35")
                if y == 137 and r.random() < 0.5:
                    c = hx("#74ae4c")
            elif y <= ROAD_BOT:
                c = hx("#dcc08a")
                roll = r.random()
                if y == ROAD_TOP:
                    c = hx("#b89a62")
                elif y == ROAD_TOP + 1:
                    c = hx("#ecd9a8")
                elif y >= ROAD_BOT - 1:
                    c = hx("#c4a66c") if y == ROAD_BOT - 1 else hx("#a98a55")
                elif roll < 0.04:
                    c = hx("#c2a672")
                elif roll < 0.07:
                    c = hx("#eedcae")
            else:
                c = hx("#4e8a34") if r.random() > 0.1 else hx("#447a2c")
                if y == ROAD_BOT + 1:
                    c = hx("#3f7029")
            put(x, y, c)
    for x, y, c in ((20, 139, "#f4f0e6"), (46, 140, "#f2d27a"), (133, 139, "#e87aa0"), (176, 140, "#f4f0e6"),
                    (248, 140, "#f2d27a"), (292, 139, "#f4f0e6"), (150, 141, "#f2d27a")):
        put(x, y, hx(c))
    # Sam's garden: a tilled plot, furrows and sprouts, a hedge behind
    for y in range(134, 143):
        for x in range(110 - (y - 134) // 4, 133 + (y - 134) // 4):
            put(x, y, hx("#6a4826") if y % 2 == 0 else (hx("#8a6238") if (x + y) % 5 else hx("#7a5430")))
    for y in (135, 137, 139, 141):
        for x in range(113 + y % 4, 132, 5):
            if x < 124 or y < 139:                    # the near corner is the one being dug
                put(x, y, hx("#9ad65e"))
                put(x, y - 1, hx("#6fb040"))
    for x in range(109, 134):
        put(x, 133, hx("#4f7f34") if x % 3 else hx("#3f6a2a"))
        if x % 4 == 1:
            put(x, 132, hx("#4f7f34"))


ROCK = (206, 240, 144, 118)        # left foot, right foot, base, top
VEIN = []


def rock_left(y):
    return round(ROCK[0] + (ROCK[2] - y) * 0.3)


def rock_right(y):
    return round(ROCK[1] - (ROCK[2] - y) * 0.12)


def rock():
    """The crag Gimli mines: lit from the west, gold in its western face, moss on top."""
    base, top = ROCK[2], ROCK[3]
    r = random.Random(11)
    for y in range(top, base + 1):
        xl, xr = rock_left(y), rock_right(y)
        for x in range(xl, xr + 1):
            c = hx("#8c867a")
            if x - xl < 3:
                c = hx("#a8a294")
            elif xr - x < 5:
                c = hx("#6c665c")
            if y - top < 2:
                c = hx("#b9b3a4")
            if r.random() < 0.06:
                c = shade(c, 0.86)
            if (x * 3 + y * 5) % 23 == 0 or ((x - y) % 17 == 0 and y % 3):
                c = hx("#57524a")
            put(x, y, c)
        put(xl - 1, y, OUTLINE)
        put(xr + 1, y, OUTLINE)
    for x in range(rock_left(top), rock_right(top) + 1):
        put(x, top - 1, OUTLINE)
        if x % 5 < 3:
            put(x, top, hx("#6ea446"))
    for y in (123, 127, 130, 133, 137, 140, 142):
        x = rock_left(y) + 2 + y % 3
        VEIN.append((x, y))
        put(x, y, hx("#e8c35a"))
        put(x + 1, y, hx("#b8862a"))
    for x, y in ((201, 145), (199, 146), (243, 145)):          # rubble
        put(x, y, hx("#8c867a"))
        put(x + 1, y, hx("#6c665c"))
        put(x, y + 1, OUTLINE)
        put(x + 1, y + 1, OUTLINE)


TREE = (69, 119, 86)                # trunk x, trunk foot, crown centre
CROWN = {}


def party_tree():
    x, foot, cy = TREE
    rect(x - 1, cy + 6, x + 1, foot, hx("#6b4a2a"))
    rect(x + 1, cy + 6, x + 1, foot, hx("#4f361e"))
    rect(x - 1, cy + 6, x - 1, foot, hx("#8a6238"))
    for yy in range(cy + 6, foot + 1):
        put(x - 2, yy, OUTLINE)
        put(x + 2, yy, OUTLINE)
    blobs = [(0, 0, 11), (-9, 4, 7), (9, 4, 7), (-4, -7, 7), (5, -6, 7), (0, 6, 8)]
    base, light, dark, shine = hx("#3f7d33"), hx("#58a043"), hx("#2f6428"), hx("#7fc05a")
    r = random.Random(8)
    for yy in range(cy - 16, cy + 16):
        for xx in range(x - 18, x + 19):
            for bx, by, br in blobs:
                dx, dy = xx - (x + bx), yy - (cy + by)
                if dx * dx + dy * dy <= br * br:
                    k = (-dx - dy) / (br * 1.5)
                    c = light if k > 0.35 else (dark if k < -0.35 else base)
                    roll = r.random()
                    if roll < 0.07 and k > 0:
                        c = shine
                    elif roll < 0.12:
                        c = shade(c, 0.9)
                    CROWN[(xx, yy)] = c
    for (xx, yy) in list(CROWN):
        for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            CROWN.setdefault((xx + dx, yy + dy), OUTLINE)


RIVENDELL = (156, 116)           # where Rivendell stands (left, foot), at half size behind the Old Forest
FALLS = []                       # its frames, by the fall's frame number (village.py)


def rivendell(k):
    """Rivendell's house by its waterfall (village.py) at half size, the fall at its frame k: a grid."""
    f = village.temple()
    village.waterfall(f, k)
    g = [[f.g[y][x] for x in range(1, f.w - 1, 2)] for y in range(1, f.h - 1, 2)]
    h = Fig(len(g[0]) + 2, len(g) + 2)
    for y, row in enumerate(g):
        for x, c in enumerate(row):
            h.px(x + 1, y + 1, c)
    h.outline()
    return h.g


def fall(t, still):
    """The waterfall, falling: what differs from its first frame, where the still world shows that frame."""
    g0, g = FALLS[0], FALLS[(t // 2) % len(FALLS)]
    x0, y0 = RIVENDELL[0], RIVENDELL[1] - len(g0)
    for y, row in enumerate(g):
        for x, c in enumerate(row):
            yy, xx = y0 + y, x0 + x
            if c != g0[y][x] and g0[y][x] is not None and 0 <= yy < AH and still[yy][xx] == g0[y][x]:
                put(xx, yy, c)


def world():
    """Everything that never moves, painted once."""
    sky()
    mountains(FAR, 1.0, 114, ("#c4bfd8", "#b6b0cd", "#a6a0c2", "#9a94b8"), ("#f6f4fb", "#dcd9ea"))
    mountains(NEAR, 1.3, 116, ("#9a94b6", "#8a84a8", "#6e6990", "#5f5a82"), ("#ffffff", "#cfcce2"))
    white_city()
    hills(H1, 1)
    FALLS.extend(rivendell(k) for k in range(village.FALL_FRAMES))
    blit(FALLS[0], RIVENDELL[0], RIVENDELL[1] - len(FALLS[0]))
    hills(H2, 2)
    for x, r_ in ((143, 3), (150, 4), (157, 3), (164, 4), (171, 3), (178, 3), (154, 2), (168, 2)):
        bush(x, hill_top(x, *H2[:4]) + 2, r_, hx("#356b2e"))                 # the Old Forest
    river()
    hills(H3, 3)
    for x, r_, c in ((14, 3, "#4f8a36"), (92, 2, "#4f8a36"), (246, 3, "#4f8a36"), (270, 2, "#5a9440"),
                     (306, 3, "#4f8a36"), (188, 2, "#5a9440")):
        bush(x, hill_top(x, *H3[:4]) + 1, r_, hx(c))
    far_road()
    ground()
    rock()
    party_tree()
    bag = village.smial()
    bag.outline()
    blit(bag.g, 4, 99)
