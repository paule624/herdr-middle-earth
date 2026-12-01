#!/usr/bin/env python3
"""Middle-earth: paints the project's animated title card, in pixel art.

Dawn over the Shire: Bag End under the party tree, the road winding to the Misty Mountains where
the beacons catch one after another, the white city far away. In front, the Fellowship at work as
on the layout's map: Bilbo smokes on his doorstep, Sam digs his garden, Frodo holds Sting, Gandalf
raises his staff, Gimli mines a crag, Legolas shoots from its top and Aragorn fights the orcs that
come up the road. Every gesture is animated frame by frame: wind-up, smear, impact, sparks, recoil.

Run: python3 apercu.py <repo>            writes banner.gif (960 x 480, a 96-frame loop) and
                                         banner.png (1280 x 640, one frame, a GitHub social preview)
     python3 apercu.py <repo> --sheet F x0 y0 x1 y1 f0 f1 zoom cols
                                         writes instead a contact sheet of a region over frames
                                         f0..f1 to file F, to check the motion frame by frame

Everything is this project's own: the figures come from compagnie.py and bestiaire.py, posed here
by a small rig (arm and weapon angles per frame), Bag End from village.py; the letters are drawn
here. Pure Python, no dependencies.
"""
import math, os, random, sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import gifio, pngio  # noqa: E402
from compagnie import CAST, Fig, OUTLINE, draw, hx, shade  # noqa: E402
from bestiaire import PEOPLE  # noqa: E402
import village  # noqa: E402

AW, AH = 320, 160          # art pixels
LOOP, DELAY = 96, 8        # frames in the loop, hundredths of a second per frame
WHITE = (255, 255, 255)
TAU = 2 * math.pi
cv = [[(0, 0, 0)] * AW for _ in range(AH)]


# ------------------------------------------------------------------ canvas
def put(x, y, c):
    if c is not None and 0 <= x < AW and 0 <= y < AH:
        cv[y][x] = c


def get(x, y):
    return cv[y][x] if 0 <= x < AW and 0 <= y < AH else None


def rect(x0, y0, x1, y1, c):
    for y in range(y0, y1 + 1):
        for x in range(x0, x1 + 1):
            put(x, y, c)


def line(x0, y0, x1, y1):
    pts = []
    dx, dy = abs(x1 - x0), -abs(y1 - y0)
    sx, sy = (1 if x0 < x1 else -1), (1 if y0 < y1 else -1)
    err = dx + dy
    while True:
        pts.append((x0, y0))
        if x0 == x1 and y0 == y1:
            return pts
        e2 = 2 * err
        if e2 >= dy:
            err += dy
            x0 += sx
        if e2 <= dx:
            err += dx
            y0 += sy


def blit(g, x0, y0, flip=False, white=False, keep=None):
    for y, row in enumerate(g):
        yy = y0 + y
        if not 0 <= yy < AH:
            continue
        n = len(row)
        for x in range(n):
            c = row[n - 1 - x] if flip else row[x]
            if c is None or (keep is not None and not keep(x, y)):
                continue
            if white and c != OUTLINE:
                c = WHITE
            if 0 <= x0 + x < AW:
                cv[yy][x0 + x] = c


def darken(x, y, k):
    c = get(x, y)
    if c is not None:
        put(x, y, shade(c, k))


def disc(cx, cy, r, c):
    for y in range(int(cy - r - 1), int(cy + r + 2)):
        for x in range(int(cx - r - 1), int(cx + r + 2)):
            if math.hypot(x - cx, y - cy) <= r:
                put(x, y, c)


BAYER = [[0, 8, 2, 10], [12, 4, 14, 6], [3, 11, 1, 9], [15, 7, 13, 5]]


def dither(x, y, f):
    """True for a share f of the pixels, in an ordered pattern."""
    return f > (BAYER[y % 4][x % 4] + 0.5) / 16


# ------------------------------------------------------------------ the still world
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
            cv[y][x] = SKY[i + 1] if dither(x, y, f) else SKY[i]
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


def white_city():
    """Minas Tirith, far off against the mountain's dark face: five walled tiers, the prow of rock
    that cuts them, the white tower."""
    cx = CITY
    for i in range(5):
        half, y = 10 - 2 * i, 108 - 4 * i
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
    for y in range(91, 112):
        put(cx, y, hx("#a39d92"))
        put(cx + 1, y, hx("#8a8479"))
    rect(cx - 1, 80, cx - 1, 91, WHITE)
    rect(cx, 80, cx, 91, hx("#dcd6c8"))
    put(cx - 1, 79, WHITE)
    put(cx - 1, 78, hx("#c9c3b6"))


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


def world():
    """Everything that never moves, painted once."""
    sky()
    mountains(FAR, 1.0, 114, ("#c4bfd8", "#b6b0cd", "#a6a0c2", "#9a94b8"), ("#f6f4fb", "#dcd9ea"))
    mountains(NEAR, 1.3, 116, ("#9a94b6", "#8a84a8", "#6e6990", "#5f5a82"), ("#ffffff", "#cfcce2"))
    white_city()
    hills(H1, 1)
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


# ------------------------------------------------------------------ the rig: a figure, its arms and what it holds
GX, GY, GW, GH = 14, 16, 52, 44


def dirv(th):
    """Unit vector for a tool angle: 0 points up, 90 right, 180 down."""
    r = math.radians(th)
    return math.sin(r), -math.cos(r)


def along(p, d, k):
    return round(p[0] + d[0] * k), round(p[1] + d[1] * k)


def fan(F, hand, th0, th1, r0, r1):
    """The smear of a fast swing: the blade's sweep from angle th0 to th1, bright near its end."""
    steps = max(6, int(abs(th1 - th0) / 4))
    for i in range(steps + 1):
        s = i / steps
        d = dirv(th0 + (th1 - th0) * s)
        for k in range(r0, r1 + 1):
            x, y = along(hand, d, k)
            if not (0 <= x < F.w and 0 <= y < F.h) or (F.g[y][x] is not None and (x, y) not in F.glow):
                continue
            if s < 0.5 and (x + y) % 2:
                continue
            F.px(x, y, WHITE if s > 0.55 else hx("#dfe8f2"), glow=True)


def sword(th, blade, hilt, n=9, smear=None, aura=None):
    def f(F, hand, ctx):
        d = dirv(th)
        pv = (-d[1], d[0])
        if smear is not None:
            fan(F, hand, smear, th, n // 2, n + 1)
        base, tip = along(hand, d, 1), along(hand, d, n)
        pts = line(*base, *tip)
        if aura:
            for x, y in pts:
                for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                    xx, yy = x + dx, y + dy
                    if 0 <= xx < F.w and 0 <= yy < F.h and F.g[yy][xx] is None and aura(xx, yy):
                        F.px(xx, yy, hx("#8fd0ff"), glow=True)
        for x, y in pts:
            F.px(x, y, hx(blade))
        for k in (-1, 1):
            F.px(round(base[0] + pv[0] * k), round(base[1] + pv[1] * k), hx(hilt))
        F.px(*along(hand, d, -1), hx(hilt))
        return {"tip": tip}
    return f


def pick(th, smear=None, n=9):
    def f(F, hand, ctx):
        d = dirv(th)
        pv = (-d[1], d[0])
        if smear is not None:
            fan(F, hand, smear, th, n - 1, n + 2)
        for x, y in line(*along(hand, d, -2), *along(hand, d, n)):
            F.px(x, y, hx("#7a5230"))
        c = along(hand, d, n)
        for k in range(-3, 4):
            q = (round(c[0] + pv[0] * k - d[0] * (abs(k) // 2)), round(c[1] + pv[1] * k - d[1] * (abs(k) // 2)))
            F.px(q[0], q[1], hx("#e4e8ee") if abs(k) == 3 else hx("#a9aeb8"))
        return {"tip": along(hand, d, n + 1)}
    return f


def spade(th, smear=None, n=6):
    def f(F, hand, ctx):
        d = dirv(th)
        pv = (-d[1], d[0])
        if smear is not None:
            fan(F, hand, smear, th, n, n + 3)
        soil = ctx["ground"]
        for x, y in line(*along(hand, d, -2), *along(hand, d, n)):
            if y <= soil:
                F.px(x, y, hx("#7a5230"))
        for k in range(n + 1, n + 4):
            c = along(hand, d, k)
            for j in (-1, 0, 1):
                x, y = round(c[0] + pv[0] * j), round(c[1] + pv[1] * j)
                if y <= soil:
                    F.px(x, y, hx("#d0d4dc") if j == -1 else hx("#a2a6b0") if j == 0 else hx("#80848e"))
        return {"tip": along(hand, d, n + 3)}
    return f


def staff(th, level, up=11, down=5):
    def f(F, hand, ctx):
        d = dirv(th)
        pv = (-d[1], d[0])
        top = along(hand, d, up)
        for x, y in line(*along(hand, d, -down), *top):
            F.px(x, y, hx("#7a5230"))
        for k in (-1, 1):
            F.px(round(top[0] + pv[0] * k), round(top[1] + pv[1] * k), hx("#5e3e22"))
        gem = along(hand, d, up + 1)
        rays = [(1, 0), (-1, 0), (0, -1), (0, 1)]
        if level >= 1:
            rays += [(1, -1), (-1, -1), (1, 1), (-1, 1)]
        if level >= 2:
            rays += [(2, 0), (-2, 0), (0, -2), (0, 2)]
        if level >= 3:
            rays += [(3, 0), (-3, 0), (0, -3), (0, 3), (2, -2), (-2, -2), (2, 2), (-2, 2)]
        for dx, dy in rays:
            x, y = gem[0] + dx, gem[1] + dy
            if 0 <= x < F.w and 0 <= y < F.h and F.g[y][x] is None:
                F.px(x, y, hx("#cfeaff") if abs(dx) + abs(dy) < 3 else hx("#9fd0ff"), glow=True)
        F.px(gem[0], gem[1], WHITE, glow=True)
        return {"tip": gem}
    return f


def bow(aim, pull, arrow):
    def f(F, hand, ctx):
        d = dirv(aim)
        pv = (-d[1], d[0])
        limb = []
        for k in range(-6, 7):
            bend = -(k * k) / (12 - pull * 0.8)
            limb.append((round(hand[0] + pv[0] * k + d[0] * bend), round(hand[1] + pv[1] * k + d[1] * bend)))
        nock = along(hand, d, -3 - pull)
        cord = line(*limb[0], *limb[-1]) if pull == 0 and not arrow else line(*limb[0], *nock) + line(*nock, *limb[-1])
        for x, y in cord:
            F.px(x, y, hx("#f4efe0"))
        for i, (x, y) in enumerate(limb):
            F.px(x, y, hx("#5e3e22") if i in (0, 12) else hx("#b07a3e") if abs(i - 6) < 2 else hx("#8a5a2e"))
        if arrow:
            head = along(nock, d, 12)
            for x, y in line(*nock, *head):
                F.px(x, y, hx("#8a6238"))
            F.px(head[0], head[1], hx("#e8ecf2"))
            F.px(*along(nock, d, 11), hx("#e8ecf2"))
            F.px(nock[0], nock[1], WHITE)
            F.px(*along(nock, d, 1), WHITE)
        return {"nock": nock, "front": along(hand, d, 6)}
    return f


def figure(spec, pose="still", lean=0, crouch=0, arm=None, arm_l=None, item=None, blink=False):
    """A figure from compagnie.py with its arms re-posed: `arm` and `arm_l` are ("a", degrees) from
    hanging down (90 is level, 180 straight up), ("to", dx, dy) from the shoulder, or
    ("mark", name) for a point the item returned; `item` draws what the right hand holds."""
    rig = {"raw": True, "no_arm_r": arm is not None, "no_arm_l": arm_l is not None, "blink": blink}
    draw(dict(spec, item=(None,)) if item is not None else spec, pose, rig)
    src, info = rig["fig"], rig["info"]
    F = Fig(GW, GH)
    feet, waist = info["feet"], info["bt"] + 5
    for band in (lambda y: y > feet - 3, lambda y: y <= feet - 3):
        for y in range(src.h):
            if not band(y):
                continue
            for x in range(src.w):
                c = src.g[y][x]
                if c is not None:
                    F.px(x + GX + (lean if y < waist else 0), y + GY + (crouch if y <= feet - 3 else 0), c,
                         glow=(x, y) in src.glow)
    sy = GY + info["bt"] + 1 + crouch
    sr, sl = (GX + info["bx1"] + 1 + lean, sy), (GX + info["bx0"] - 1 + lean, sy)
    reach = 4 if (info["small"] or info["wide"]) else 5
    marks = {}

    def hand_of(sh, a, side):
        if a[0] == "a":
            r = math.radians(a[1])
            n = a[2] if len(a) > 2 else reach
            return round(sh[0] + side * n * math.sin(r)), round(sh[1] + n * math.cos(r))
        if a[0] == "mark":
            return marks[a[1]]
        return sh[0] + a[1], sh[1] + a[2]

    def limb(sh, hand, side):
        pts = line(sh[0], sh[1], hand[0], hand[1])
        level = abs(hand[0] - sh[0]) > abs(hand[1] - sh[1])
        for i, (x, y) in enumerate(pts):
            c = info["skin"] if i == len(pts) - 1 else info["sleeve"]
            F.px(x, y, c)
            if level:
                F.px(x, y + 1, c)
            else:
                F.px(x + side, y, c)

    hr = hand_of(sr, arm, 1) if arm is not None else None
    if item is not None:
        marks.update(item(F, hr if hr is not None else (sr[0] + 1, sr[1] + 4), {"ground": GY + feet}) or {})
    if arm_l is not None:
        limb(sl, hand_of(sl, arm_l, -1), -1)
    if arm is not None:
        limb(sr, hr, 1)
        marks["hand"] = hr
    F.outline()
    return F, marks


def place(F, cx, feet_y, flip=False, white=False, keep=None):
    blit(F.g, cx - 12 - GX, feet_y - 22 - GY, flip, white, keep)


def at(pt, cx, feet_y, flip=False):
    """A rig point in the world."""
    return cx - 12 - GX + (GW - 1 - pt[0] if flip else pt[0]), feet_y - 22 - GY + pt[1]


def shadow(cx, feet_y, w=6):
    for x in range(cx - w, cx + w + 1):
        darken(x, feet_y + 1, 0.8)
        if abs(x - cx) < w - 2:
            darken(x, feet_y + 2, 0.8)


# ------------------------------------------------------------------ effects (all a function of their age, so the loop closes)
def star(x, y, r, c=WHITE):
    for k in range(-r, r + 1):
        put(x + k, y, c)
        put(x, y + k, c)
    if r >= 3:
        for dx, dy in ((1, 1), (-1, 1), (1, -1), (-1, -1)):
            put(x + dx, y + dy, c)


def sparks(x, y, age, seed, n=7, arc=(-math.pi, 0), speed=2.4, grav=0.3, cols=("#ffffff", "#ffe08a", "#ff9a3a"), floor=None):
    r = random.Random(seed)
    for _ in range(n):
        a = r.uniform(*arc)
        v = speed * r.uniform(0.5, 1.2)
        life = r.randint(3, 6)
        if age > life:
            continue
        px_ = x + math.cos(a) * v * age
        py_ = y + math.sin(a) * v * age + grav * age * age
        if floor is not None and py_ > floor:
            py_ = floor
        c = hx(cols[min(len(cols) - 1, age * len(cols) // (life + 1))])
        put(round(px_), round(py_), c)
        if 0 < age <= 3 and floor is None:                       # a streak back along its path
            b = age - 0.6
            qx, qy = x + math.cos(a) * v * b, y + math.sin(a) * v * b + grav * b * b
            for sx, sy in line(round(qx), round(qy), round(px_), round(py_)):
                put(sx, sy, c)


def dust(x, y, age, seed, n=4):
    r = random.Random(seed)
    for _ in range(n):
        ox = r.uniform(-1, 1) * (2 + age * 1.3)
        oy = -r.uniform(0, 1) * age * 0.8
        rad = 1.6 if age < 2 else (1.2 if age < 4 else 0.6)
        for yy in range(int(y + oy - 2), int(y + oy + 3)):
            for xx in range(int(x + ox - 2), int(x + ox + 3)):
                if math.hypot(xx - x - ox, yy - y - oy) <= rad and (age < 3 or (xx + yy) % 2 == 0):
                    put(xx, yy, hx("#e6dcc2") if age < 3 else hx("#d2c6a8"))


def arrow_flight(a, b, s):
    """The arrow a share s of its way from a to b, with a streak of speed behind it."""
    L = math.hypot(b[0] - a[0], b[1] - a[1])
    d = ((b[0] - a[0]) / L, (b[1] - a[1]) / L)
    hx_, hy_ = a[0] + (b[0] - a[0]) * s, a[1] + (b[1] - a[1]) * s
    for k in range(8, 22):
        x, y = round(hx_ - d[0] * k), round(hy_ - d[1] * k)
        if (k < 14 or k % 2 == 0) and k < L * s:
            put(x, y, hx("#f4f6fa") if k < 14 else hx("#d6dde8"))
    for k in range(0, 8):
        if k < L * s + 2:
            put(round(hx_ - d[0] * k), round(hy_ - d[1] * k),
                hx("#8a6238") if 0 < k < 7 else (hx("#dfe4ec") if k == 0 else WHITE))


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
    put(CITY, 78, hx("#2f6a35"))
    put(CITY + 1, 78 + flap, hx("#2f6a35"))
    put(CITY + 2, 79 - flap, hx("#2f6a35"))
    for x, y in RIVER:
        if cv[y][x] == WATER and (x - t // 4) % 8 == 0 and (y + x // 8) % 2 == 0:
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


# ------------------------------------------------------------------ the Fellowship at work
ROAD = 149                 # where feet stand on the road
BILBO, SAM, FRODO, GANDALF, GIMLI, LEGOLAS, ARAGORN = (79, 144), (99, 142), (141, 148), (160, 149), (186, 147), (223, 117), (254, 149)
FOE_A, FOE_B = 278, 302    # the foe Aragorn fights, and the next up the road
FOES = ["orque", "uruk", "orque", "gobelin"]

# per frame: right arm, tool angle, left arm, lean, crouch, smear from (the tool's angle one frame earlier)
GIMLI_SWING = [(60, 60, 20, 0, 0, None), (95, 30, 60, 0, 0, None), (140, 12, 120, -1, 0, None),
               (152, 2, 150, -1, 0, None), (156, -6, 152, -1, 0, None), (110, 40, 100, 0, 0, -6),
               (80, 95, 30, 1, 1, 40), (80, 95, 30, 1, 1, None), (78, 88, 30, 1, 0, None),
               (70, 76, 30, 0, 0, None), (62, 65, 22, 0, 0, None), (60, 60, 20, 0, 0, None)]
SAM_DIG = [(80, 140, 0, 0, None), (110, 100, 0, 0, None), (140, 50, -1, 0, None), (160, 20, -1, 0, None),
           (165, 15, -1, 0, None), (100, 90, 0, 0, 15), (60, 140, 1, 1, 90), (60, 140, 1, 1, None),
           (50, 125, 1, 1, None), (55, 110, 1, 0, None), (95, 70, 0, 0, 110), (110, 55, -1, 0, None),
           (100, 80, 0, 0, None), (85, 120, 0, 0, None), (80, 140, 0, 0, None), (80, 140, 0, 0, None)]
ARAGORN_FIGHT = [(75, 15, 0, 0, None), (75, 15, 0, 0, None), (120, -20, -1, 0, None), (165, -50, -1, 0, None),
                 (168, -55, -1, 0, None), (95, 70, 1, 0, -55), (55, 135, 1, 1, 70), (55, 135, 1, 1, None),
                 (70, 80, 0, 0, None), (75, 30, 0, 0, None), (75, 15, 0, 0, None), (110, -5, -1, 0, None),
                 (125, -15, -1, 0, None), (125, -15, -1, 0, None), (100, -70, -1, 0, None), (95, -95, -1, 0, None),
                 (95, -100, -1, 0, None), (90, 60, 1, 0, -100), (80, 110, 1, 1, 60), (80, 110, 1, 1, None),
                 (75, 60, 0, 0, None), (75, 30, 0, 0, None), (75, 15, 0, 0, None), (75, 15, 0, 0, None)]
FOE_GUARD = (75, 15, 0, 0, None)
FOE_REEL = (50, 60, -1, 0, None)
FOE_ATTACK = {9: (120, -20, -1, 0, None), 10: (160, -50, -1, 0, None), 11: (165, -55, -1, 0, None),
              12: (90, 75, 1, 0, -55), 13: (90, 75, 1, 0, None), 14: (75, 20, 0, 0, None)}
FOE_TAUNT = {2: (140, -10, 0, 0, None), 3: (160, -20, 0, 0, None), 4: (140, -10, 0, 0, None)}
# Legolas: bow arm, aim, pull on the string, arrow on it, left arm, lean
LEGOLAS_SHOT = [(40, 150, 0, False, None, 0), (40, 150, 0, False, ("a", 150), 0), (40, 150, 0, False, ("a", 165), 0),
                (55, 125, 0, True, ("mark", "nock"), 0), (66, 114, 1, True, ("mark", "nock"), 0),
                (66, 114, 3, True, ("mark", "nock"), -1), (66, 114, 5, True, ("mark", "nock"), -1),
                (66, 114, 5, True, ("mark", "nock"), -1), (66, 114, 0, False, ("to", 3, 1), -1),
                (66, 114, 0, False, ("to", 1, 3), 0), (66, 114, 0, False, None, 0), (66, 114, 0, False, None, 0),
                (66, 114, 0, False, None, 0), (66, 114, 0, False, None, 0), (60, 120, 0, False, None, 0),
                (54, 130, 0, False, None, 0), (47, 140, 0, False, None, 0), (40, 150, 0, False, None, 0)] + \
               [(40, 150, 0, False, None, 0)] * 6


def blinks(t, ph):
    return (t + ph) % 48 < 2


def breath(t, ph=0):
    return 1 if ((t + ph) // 8) % 2 else 0


def foe(name, cx, row, flash=False, keep=None, rise=0, ash=False):
    """A foe facing west, in one row of a swing table."""
    a, th, lean, crouch, smear = row
    spec = PEOPLE[name]
    F, m = figure(spec, lean=lean, crouch=crouch, arm=("a", a),
                  item=sword(th, spec["item"][1], spec["item"][2], n=8, smear=smear))
    if not ash:
        shadow(cx, ROAD)
    else:
        for row_ in F.g:
            for x, c in enumerate(row_):
                if c is not None and c != OUTLINE:
                    row_[x] = shade(c, 0.55)
    place(F, cx, ROAD - rise, flip=True, white=flash, keep=keep)


def walker(name, cx, t):
    shadow(cx, ROAD)
    blit(draw(PEOPLE[name], "walk-a" if (t // 2) % 2 else "walk-b"), cx - 12, ROAD - 22, flip=True)


def chest(name):
    return ROAD - (7 if PEOPLE[name]["body"] == "hobbit" else 10)


# where Gimli's pick bites the rock, where Sam's spade enters the soil and leaves it, where Legolas looses from
_F, _m = figure(CAST["gimli"], lean=1, crouch=1, arm=("a", 80), arm_l=("a", 40), item=pick(95))
STRIKE = at(_m["tip"], *GIMLI)
_F, _m = figure(CAST["sam"], lean=1, crouch=1, arm=("a", 60), item=spade(140))
DIG = (at(_m["tip"], *SAM)[0], SAM[1] - 1)
_F, _m = figure(CAST["sam"], arm=("a", 95), item=spade(70))
TOSS = at(_m["tip"], *SAM)
_F, _m = figure(CAST["legolas"], lean=-1, arm=("a", 66), item=bow(114, 0, False))
LOOSE_FROM = at(_m["front"], *LEGOLAS)
HEAP = (130, 140)


def fellowship(t):
    late = []                                    # effects drawn over everyone

    # ---- Bilbo on his doorstep, eyes closed, blowing smoke rings
    shadow(BILBO[0], BILBO[1], 5)
    blit(draw(CAST["bilbon"], "idle-b" if (t // 12) % 2 else "idle-a"), BILBO[0] - 12, BILBO[1] - 22)
    for k in (4, 52):
        age = (t - k) % LOOP
        if age < 32:
            rx, ry = BILBO[0] + 6 + 2 * math.sin(age / 7), BILBO[1] - 13 - age * 0.8
            rad = 0.8 + age / 11
            pts = {(round(rx + rad * math.cos(TAU * i / 24)), round(ry + rad * 0.75 * math.sin(TAU * i / 24))) for i in range(24)}
            for x, y in pts:
                if age < 20 or dither(x, y, 1 - (age - 20) / 13):
                    late.append((x, y, hx("#f4efe6") if y <= ry else hx("#d9d2c6")))

    # ---- Sam digs: lift, drive the spade in, lever, toss the earth
    c = t % 16
    a, th, lean, crouch, smear = SAM_DIG[c]
    arm_l = ("a", 150, 5) if c in (14, 15) else None            # wiping his brow between two digs
    F, m = figure(CAST["sam"], lean=lean, crouch=crouch, arm=("a", a), arm_l=arm_l, item=spade(th, smear),
                  blink=c in (14, 15))
    shadow(SAM[0], SAM[1], 5)
    place(F, *SAM)
    if 6 <= c <= 10:
        late.append(("sparks", DIG[0], DIG[1], c - 6, 300 + t // 16, dict(n=7, speed=1.6, grav=0.35,
                     cols=("#7a5430", "#5e3e22"), floor=SAM[1])))
    if 10 <= c <= 14:                                            # the clod flies to the heap
        s = (c - 10) / 4
        x = TOSS[0] + (HEAP[0] - TOSS[0]) * s
        y = TOSS[1] + (HEAP[1] - TOSS[1]) * s - 14 * s * (1 - s)
        late += [(round(x), round(y), hx("#684624")), (round(x) + 1, round(y), hx("#7a5430")),
                 (round(x), round(y) - 1, hx("#7a5430"))]
    if c in (14, 15):
        late.append(("dust", HEAP[0], HEAP[1], c - 14, 77))

    # ---- Frodo, Sting drawn: it shines blue when orcs are near
    F, m = figure(CAST["frodon"], crouch=breath(t, 3), arm=("a", 105), blink=blinks(t, 30),
                  item=sword(8, "#e8f4ff", "#6b4a2a", n=7, aura=lambda x, y: (t // 4) % 2 == 0 or (x + y) % 2 == 0))
    shadow(FRODO[0], FRODO[1], 5)
    place(F, *FRODO)

    # ---- Gandalf: the staff glows, then he raises it and the light bursts
    raise_ = [0, 0.35, 0.75, 1, 1, 1, 1, 1, 1, 1, 1, 1, 0.8, 0.5, 0.2, 0]
    k = raise_[t - 44] if 44 <= t < 60 else 0
    level = 3 if 47 <= t < 56 else (0, 1, 2, 1)[(t // 4) % 4]
    F, m = figure(CAST["gandalf"], crouch=0 if k else breath(t), arm=("a", 35 + 115 * k), blink=blinks(t, 9),
                  item=staff(0, level))
    shadow(*GANDALF)
    place(F, *GANDALF)
    if 47 <= t < 56:
        gx, gy = at(m["tip"], *GANDALF)
        rad = 3 + 3.2 * (t - 47)
        for i in range(160):
            a = TAU * i / 160
            x, y = round(gx + rad * math.cos(a)), round(gy + rad * math.sin(a))
            if dither(x, y, 1 - (t - 47) / 10):
                late.append((x, y, hx("#fff6d0") if t < 51 else hx("#cfeaff")))
        if t == 47:
            late.append(("star", gx, gy, 5))

    # ---- Gimli mines: heave the pick back, bring it down, sparks and chips off the rock
    c = t % 12
    a, th, al, lean, crouch, smear = GIMLI_SWING[c]
    F, m = figure(CAST["gimli"], lean=lean, crouch=crouch, arm=("a", a), arm_l=("a", al), item=pick(th, smear), blink=c in (6, 7))
    shadow(GIMLI[0], GIMLI[1], 7)
    place(F, *GIMLI)
    age = (c - 6) % 12
    if age == 0:
        late.append(("star", STRIKE[0], STRIKE[1], 3))
    if age <= 6:
        late.append(("sparks", STRIKE[0], STRIKE[1], age, 500 + t // 12, dict(n=11, arc=(math.pi * 0.85, math.pi * 1.6), speed=3.0)))
        late.append(("sparks", STRIKE[0] + 1, STRIKE[1] + 1, age, 900 + t // 12, dict(n=4, arc=(math.pi * 0.8, math.pi * 1.3),
                     speed=1.5, grav=0.45, cols=("#b9b3a4", "#8c867a", "#e8c35a"), floor=GIMLI[1] + 1)))
    if 1 <= age <= 3:
        late.append(("dust", STRIKE[0] - 1, STRIKE[1] + 1, age - 1, 21))
    if age in (0, 1):                                            # the gold in the vein flashes
        for x, y in VEIN:
            late.append((x, y, WHITE))

    # ---- the fight on the road, on a 24-frame bar: Aragorn cuts (5), parries (12), Legolas's arrow
    # lands (16), Aragorn fells the foe (17), it breaks up, the next one walks up
    c = t % 24
    k = t // 24
    name_a, name_b, name_c = FOES[k % 4], FOES[(k + 1) % 4], FOES[(k + 2) % 4]
    push = {5: 2, 6: 3, 7: 3, 8: 2, 9: 1, 13: 1, 16: 1, 17: 2}.get(c, 3 if c >= 18 else 0)
    target = (FOE_A - 3, chest(name_a))

    cl = (c - 4) % 24
    a, aim, pull, nocked, arm_l, lean = LEGOLAS_SHOT[cl]
    F, m = figure(CAST["legolas"], lean=lean, arm=("a", a), arm_l=arm_l, item=bow(aim, pull, nocked),
                  blink=cl in (20, 21), crouch=breath(t, 5) if cl >= 18 else 0)
    place(F, *LEGOLAS)
    if 8 <= cl <= 11:
        late.append(("arrow", LOOSE_FROM, target, (0.14, 0.42, 0.7, 0.95)[cl - 8]))
    if cl == 7:
        glint = at(m["front"], *LEGOLAS)
        late.append(("star", glint[0] + 6, glint[1] + 3, 1))    # the arrowhead glints before it flies

    if c >= 20:                                                  # the line moves up, a new one comes
        walker(name_c, FOE_B + (28, 21, 14, 7)[c - 20], t)
        walker(name_b, FOE_B - (5, 11, 17, 23)[c - 20], t)
    else:
        foe(name_b, FOE_B, FOE_TAUNT.get(c, FOE_GUARD))
    if c <= 18:
        row = FOE_ATTACK.get(c, FOE_GUARD)
        if c in (5, 6, 7, 16, 17, 18):
            row = FOE_REEL
        foe(name_a, FOE_A + push, row, flash=c in (5, 16, 17))
    elif c <= 21:                                                # felled: it breaks up and blows away
        stage = c - 18
        foe(name_a, FOE_A + push, FOE_REEL, keep=lambda x, y: y >= GY + stage * 6 + (x * 5) % 3, ash=True)
        late.append(("sparks", FOE_A + 3, ROAD - 10, stage, 700 + k, dict(n=16, arc=(-math.pi, 0), speed=1.5, grav=-0.15,
                     cols=("#4a4038", "#2e2824", "#2e2824"))))
    if 16 <= c <= 18:                                            # the arrow stands in it
        for i in range(5):
            late.append((target[0] + push - i, target[1] - (i + 1) // 2, hx("#8a6238") if i < 4 else WHITE))
        if c == 16:
            late.append(("star", target[0] + push, target[1], 2))

    # ---- Aragorn: a cut, a parry, the killing blow
    a, th, lean, crouch, smear = ARAGORN_FIGHT[c]
    F, m = figure(CAST["aragorn"], lean=lean, crouch=crouch, arm=("a", a), blink=c in (22, 23),
                  item=sword(th, "#dfe6f0", "#6b4a2a", n=10, smear=smear))
    shadow(*ARAGORN)
    place(F, *ARAGORN)
    for c0, y_ in ((5, 13), (17, 11)):                           # the two blows that land
        age = c - c0
        hx_, hy_ = FOE_A - 5, ROAD - y_
        if age == 0:
            late.append(("star", hx_, hy_, 4))
        if 0 <= age <= 5:
            late.append(("sparks", hx_, hy_, age, 100 + c0 + k, dict(n=7, arc=(-math.pi * 0.9, math.pi * 0.2))))
    if c in (12, 13):                                            # blade on blade
        cx_, cy_ = (ARAGORN[0] + FOE_A) // 2 + 1, ROAD - 17
        late.append(("star", cx_, cy_, 3 if c == 12 else 1))
        late.append(("sparks", cx_, cy_, c - 12, 40 + k, dict(n=6, speed=2.0, cols=("#ffffff", "#ffe08a"))))
    if c in (6, 7, 8):
        late.append(("dust", FOE_A + 6, ROAD, c - 6, 11))

    for e in late:
        if e[0] == "sparks":
            sparks(e[1], e[2], e[3], e[4], **e[5])
        elif e[0] == "star":
            star(e[1], e[2], e[3])
        elif e[0] == "dust":
            dust(e[1], e[2], e[3], e[4])
        elif e[0] == "arrow":
            arrow_flight(e[1], e[2], e[3])
        else:
            put(*e)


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


# ------------------------------------------------------------------ frames, palette, files
def render(t):
    global cv
    cv = [row[:] for row in STILL]
    heavens(t)
    far_life(t)
    tree_life(t)
    fellowship(t)
    front(t)
    headline(t)
    for (x, y), c in FRAME.items():
        cv[y][x] = c
    return cv


def palette_of(frames):
    """Every colour used, most used first; past 255, the rarest fold into their nearest neighbour."""
    count = {}
    for f in frames:
        for row in f:
            for c in row:
                count[c] = count.get(c, 0) + 1
    cols = sorted(count, key=lambda c: -count[c])
    keep = cols[:255]
    index = {c: i for i, c in enumerate(keep)}
    for c in cols[255:]:
        near = min(keep, key=lambda k: (k[0] - c[0]) ** 2 + (k[1] - c[1]) ** 2 + (k[2] - c[2]) ** 2)
        index[c] = index[near]
    return keep, index, len(cols)


def save_png(grid, path, z):
    px = []
    for row in grid:
        wide = []
        for r, g, b in row:
            wide.extend([(r, g, b, 255)] * z)
        px.extend([wide] * z)
    pngio.write(path, px)


world()
STILL = [row[:] for row in cv]
title()
frame()

if __name__ == "__main__":
    repo = sys.argv[1]
    if "--sheet" in sys.argv:                        # a contact sheet, to look at the motion frame by frame
        i = sys.argv.index("--sheet")
        out = sys.argv[i + 1]
        x0, y0, x1, y1, f0, f1, z, cols = (int(v) for v in sys.argv[i + 2:i + 10])
        n = f1 - f0
        w, h = (x1 - x0) * z + 2, (y1 - y0) * z + 2
        sheet = [[(20, 14, 10, 255)] * (w * cols) for _ in range(h * ((n + cols - 1) // cols))]
        for j in range(n):
            fr = render((f0 + j) % LOOP)
            ox, oy = (j % cols) * w, (j // cols) * h
            for y in range((y1 - y0) * z):
                src = fr[y0 + y // z]
                row = sheet[oy + y]
                for x in range((x1 - x0) * z):
                    r, g, b = src[x0 + x // z]
                    row[ox + x] = (r, g, b, 255)
        pngio.write(out, sheet)
        sys.exit(0)
    frames = [render(t) for t in range(LOOP)]
    pal, index, n = palette_of(frames)
    rows = [[bytes(index[c] for c in row) for row in f] for f in frames]
    size = gifio.write(os.path.join(repo, "banner.gif"), rows, pal, DELAY, scale=3)
    save_png(frames[54], os.path.join(repo, "banner.png"), 4)
    print(f"banner written: {LOOP} frames, {n} colours, {size // 1024} KB")
