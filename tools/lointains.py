"""Middle-earth: the far places (village.py): Rivendell's house by its waterfall, Orthanc, Meduseld the
golden hall of Edoras, the forge gate of Erebor, and Minas Tirith.
"""
import random

from grille import hx, shade
from lieu import WIN, WOOD, Place


# ------------------------------------------------------------------ the far places
FALL_FRAMES, FALL_STEP, FALL_FPS = 4, 2, 8     # frames, art px the water falls from one to the next, frames a second
FALL_BOX = (1, 6, 11, 57)                       # what the frames redraw, in the temple's art px: the fall and its pool
_STREAK = [0, 5, 2, 7, 3, 6]                    # where each column's streaks are


def waterfall(f, k):
    """Rivendell's waterfall at frame k: light streaks falling down the stream, foam and spray where
    it lands. Frame 0 is drawn into the temple; village.py writes all of them as a strip the map plays."""
    base, mid, white = hx("#8ac4e0"), hx("#b8e0f2"), hx("#e8f6ff")
    for y in range(6, 54):
        for i, x in enumerate(range(3, 9)):
            v = (y - FALL_STEP * k + _STREAK[i]) % (FALL_FRAMES * FALL_STEP)
            c = white if v == 0 else mid if v == 1 else base
            if x in (3, 8) and c is base:
                c = shade(base, 0.9)
            if y < 8:
                c = mid if (x + k) % 2 else white       # the lip, where it curls over the rock
            f.p(x, y, c)
    rnd = random.Random(k)
    f.r(1, 54, 11, 57, hx("#cfe8f4"))
    for _ in range(9):                                   # foam where it lands
        f.p(rnd.randint(1, 11), rnd.randint(54, 56), white)
    for _ in range(4):                                   # spray, over the rock's foot
        f.p(rnd.choice((1, 2, 9, 10)), rnd.randint(51, 53), white)


def temple():
    """Rivendell: an elven house of pale stone, arched windows, sweeping roofs, a waterfall beside."""
    f = Place(70, 58)
    rock = hx("#8a8478")
    for y in range(4, 58):
        for x in range(0, 12 - (y < 10) * (10 - y)):
            f.p(x, y, rock if (x * 7 + y * 3) % 11 else shade(rock, 0.8))
    waterfall(f, 0)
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
