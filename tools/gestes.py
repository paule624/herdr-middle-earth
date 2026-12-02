#!/usr/bin/env python3
"""Middle-earth: the gestures of the cast, animated frame by frame.

compagnie.py draws each character standing, walking or working in two poses. This file poses the
same figures with a small rig (arm and tool angles per frame) to play a whole gesture: the
wind-up, the smear of the fast swing, the impact with its star and its hit-stop, sparks and chips
that fly and fall, the recoil. The title card (apercu.py) uses the rig as it is; for the map this
file writes each gesture as a strip of frames with what it strikes drawn in, so the blow, the
sparks and the rock stay together to the pixel.

Run: python3 gestes.py <mod>                          writes art/gestes/<id>/<gesture>[-n].png (a strip of its frames)
                                                      and gestes-data.js
     python3 gestes.py <mod> --sheet F <id> <gesture>  writes instead a contact sheet to file F

Gestures: mine (the pick on a block of ore), hache and pelle (a blow from over the head), epee
(cut, parry, cut), tir (an archer's shot), baton and lumiere (the light raised, a ring of it
bursting), beche (digging, the clod tossed on a heap), cueille (the harvest: a carrot pulled from
the row and tossed in a basket), ecrit (Bilbo at his book), guet (a long look from the
forest's edge), bois (splitting logs on a block). And the master strokes of the quest, one per kind of gear:
tranche (sword), salve (bow), fracas (axe), foudre (staff), etoiles (elven light), moisson (spade),
anneau (Bilbo).

Pure Python, no dependencies.
"""
import json, math, os, random, sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import pngio  # noqa: E402
from compagnie import CAST, Fig, S, draw, hx, night, shade  # noqa: E402

WHITE = (255, 255, 255)
TAU = 2 * math.pi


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
        return {"nock": nock, "front": along(hand, d, 6), "horn": min(limb[0], limb[-1], key=lambda q: q[1])}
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
    F.marks = marks                    # kept with the figure: the frame it is pasted in knows its points (strip)
    return F, marks


# ------------------------------------------------------------------ effects (all a function of their age, so a loop closes)
def star(put, x, y, r, c=WHITE):
    for k in range(-r, r + 1):
        put(x + k, y, c)
        put(x, y + k, c)
    if r >= 3:
        for dx, dy in ((1, 1), (-1, 1), (1, -1), (-1, -1)):
            put(x + dx, y + dy, c)


def sparks(put, x, y, age, seed, n=7, arc=(-math.pi, 0), speed=2.4, grav=0.3, cols=("#ffffff", "#ffe08a", "#ff9a3a"), floor=None):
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


def dust(put, x, y, age, seed, n=4):
    r = random.Random(seed)
    for _ in range(n):
        ox = r.uniform(-1, 1) * (2 + age * 1.3)
        oy = -r.uniform(0, 1) * age * 0.8
        rad = 1.6 if age < 2 else (1.2 if age < 4 else 0.6)
        for yy in range(int(y + oy - 2), int(y + oy + 3)):
            for xx in range(int(x + ox - 2), int(x + ox + 3)):
                if math.hypot(xx - x - ox, yy - y - oy) <= rad and (age < 3 or (xx + yy) % 2 == 0):
                    put(xx, yy, hx("#e6dcc2") if age < 3 else hx("#d2c6a8"))


def arrow_flight(put, a, b, s):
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


BAYER = [[0, 8, 2, 10], [12, 4, 14, 6], [3, 11, 1, 9], [15, 7, 13, 5]]


def dither(x, y, f):
    """True for a share f of the pixels, in an ordered pattern."""
    return f > (BAYER[y % 4][x % 4] + 0.5) / 16


# ------------------------------------------------------------------ the still world


# ------------------------------------------------------------------ gestures for the map
# per frame: right arm, tool angle, left arm, lean, crouch, smear from (the tool's angle one frame earlier)
MINE_SWING = [(60, 60, 20, 0, 0, None), (95, 30, 60, 0, 0, None), (140, 12, 120, -1, 0, None),
              (152, 2, 150, -1, 0, None), (156, -6, 152, -1, 0, None), (110, 40, 100, 0, 0, -6),
              (80, 95, 30, 1, 1, 40), (80, 95, 30, 1, 1, None), (78, 88, 30, 1, 0, None),
              (70, 76, 30, 0, 0, None), (62, 65, 22, 0, 0, None), (60, 60, 20, 0, 0, None)]
# the spade and the sword: right arm, tool angle, lean, crouch, smear from
SPADE_DIG = [(80, 140, 0, 0, None), (110, 100, 0, 0, None), (140, 50, -1, 0, None), (160, 20, -1, 0, None),
             (165, 15, -1, 0, None), (100, 90, 0, 0, 15), (60, 140, 1, 1, 90), (60, 140, 1, 1, None),
             (50, 125, 1, 1, None), (55, 110, 1, 0, None), (95, 70, 0, 0, 110), (110, 55, -1, 0, None),
             (100, 80, 0, 0, None), (85, 120, 0, 0, None), (80, 140, 0, 0, None), (80, 140, 0, 0, None)]
SWORD_FIGHT = [(75, 15, 0, 0, None), (75, 15, 0, 0, None), (120, -20, -1, 0, None), (165, -50, -1, 0, None),
               (168, -55, -1, 0, None), (95, 70, 1, 0, -55), (55, 135, 1, 1, 70), (55, 135, 1, 1, None),
               (70, 80, 0, 0, None), (75, 30, 0, 0, None), (75, 15, 0, 0, None), (110, -5, -1, 0, None),
               (125, -15, -1, 0, None), (125, -15, -1, 0, None), (100, -70, -1, 0, None), (95, -95, -1, 0, None),
               (95, -100, -1, 0, None), (90, 60, 1, 0, -100), (80, 110, 1, 1, 60), (80, 110, 1, 1, None),
               (75, 60, 0, 0, None), (75, 30, 0, 0, None), (75, 15, 0, 0, None), (75, 15, 0, 0, None)]

OX, OY, SW, SH = 10, 8, 84, 56            # a strip frame: the rig's grid sits at (OX, OY) in it
FEET = (OX + GX + 12, OY + GY + 22)        # the figure's feet point (column 12, row 22 of its own grid)
PX = 3                                     # screen px per art px on the map
STONE = [hx(c) for c in ("#b9b3a4", "#a8a294", "#8c867a", "#6c665c", "#57524a")]


def paste(T, F, x0, y0):
    if getattr(F, "marks", None) is not None and getattr(T, "marks", None) is None:
        T.marks = {k: (p[0] + x0, p[1] + y0) for k, p in F.marks.items()}
    for y in range(F.h):
        for x in range(F.w):
            c = F.g[y][x]
            if c is not None:
                T.px(x + x0, y + y0, c, glow=(x, y) in F.glow)


def ore(tip, shake=0, flash=False):
    """The block of ore a miner works: lit from the west like the crag of the title card, with
    gold in the face the pick bites. It is knocked a pixel back on the blow (`shake`) and its gold
    flashes (`flash`). Returns the block and its foot (left, right)."""
    B = Fig(SW, SH)
    base, top = FEET[1], FEET[1] - 11
    left = tip[0] - round((base - tip[1]) * 0.3) + shake

    def span(y):
        xl = left + round((base - y) * 0.3) + max(0, top + 2 - y)
        xr = left + 14 - round((base - y) * 0.12) - (1 if y == top else 0)
        return xl, xr

    r = random.Random(11)
    for y in range(top, base + 1):
        xl, xr = span(y)
        for x in range(xl, xr + 1):
            c = STONE[1] if x - xl < 2 else STONE[3] if xr - x < 4 else STONE[2]
            if y - top < 2 and xr - x >= 4:
                c = STONE[0]
            if r.random() < 0.06:
                c = shade(c, 0.86)
            if (x * 3 + y * 5) % 23 == 0 or ((x - y) % 9 == 0 and y % 3 == 0 and x - xl > 2):
                c = STONE[4]
            B.px(x, y, c)
    for y in range(top + 3, base, 2):                      # the vein, down the western face
        x = span(y)[0] + 1 + y % 2
        B.px(x, y, WHITE if flash else hx("#e8c35a"), glow=flash)
        B.px(x + 1, y, hx("#fff3b0") if flash else hx("#b8862a"), glow=flash)
    for x, y in ((left - 5, base), (left + 19, base)):     # rubble at its foot
        B.px(x, y, STONE[2])
        B.px(x + 1, y, STONE[3])
    B.outline()
    return B, (left - 1, left + 16)


def mine(spec, k):
    """Frame k of the mining swing: heave the pick back, bring it down, sparks and chips off the
    ore. Twelve frames a swing; the second swing throws its sparks another way."""
    c, swing = k % 12, k // 12
    a, th, al, lean, crouch, smear = MINE_SWING[c]
    F, _ = figure(spec, lean=lean, crouch=crouch, arm=("a", a), arm_l=("a", al), item=pick(th, smear), blink=c in (6, 7))
    _, m = figure(spec, lean=1, crouch=1, arm=("a", 80), arm_l=("a", 40), item=pick(95))      # where the pick bites
    tip = (m["tip"][0] + OX, m["tip"][1] + OY)
    age = (c - 6) % 12
    T = Fig(SW, SH)
    B, foot = ore(tip, shake=1 if age == 0 else 0, flash=age in (0, 1))
    paste(T, B, 0, 0)
    paste(T, F, OX, OY)

    def lit(x, y, col):
        T.px(x, y, col, glow=True)

    def matt(x, y, col):
        T.px(x, y, col)

    if age == 0:
        star(lit, tip[0], tip[1], 3)
    if age <= 6:
        sparks(lit, tip[0], tip[1], age, 500 + swing, n=11, arc=(math.pi * 0.85, math.pi * 1.6), speed=3.0)
        sparks(matt, tip[0] + 1, tip[1] + 1, age, 900 + swing, n=4, arc=(math.pi * 0.8, math.pi * 1.3), speed=1.5, grav=0.45,
               cols=("#b9b3a4", "#8c867a", "#e8c35a"), floor=FEET[1] + 1)
    if 1 <= age <= 3:
        dust(matt, tip[0] - 1, tip[1] + 1, age - 1, 21)
    return T, foot


def axe(th, head, haft, smear=None, n=7):
    def f(F, hand, ctx):
        d = dirv(th)
        pv = (-d[1], d[0])                       # the side the swing goes to: the edge leads
        if smear is not None:
            fan(F, hand, smear, th, n - 2, n + 2)
        for x, y in line(*along(hand, d, -2), *along(hand, d, n)):
            F.px(x, y, hx(haft))
        for k in range(n - 3, n + 1):
            for j in range(1, 4 if n - 3 < k < n else 3):
                c = along(hand, d, k)
                F.px(round(c[0] + pv[0] * j), round(c[1] + pv[1] * j), shade(hx(head), 1.18) if j >= 2 else hx(head))
        tip = along(hand, d, n - 1)
        return {"tip": (round(tip[0] + pv[0] * 3), round(tip[1] + pv[1] * 3))}
    return f


def orb(level):
    """The light an elf holds: a star over the open hand, brighter with `level`."""
    def f(F, hand, ctx):
        gem = (hand[0], hand[1] - 2)
        rays = [(1, 0), (-1, 0), (0, -1), (0, 1)]
        if level >= 1:
            rays += [(2, 0), (-2, 0), (0, -2), (1, -1), (-1, -1), (1, 1), (-1, 1)]
        if level >= 2:
            rays += [(3, 0), (-3, 0), (0, -3), (0, 2), (2, -2), (-2, -2)]
        if level >= 3:
            rays += [(4, 0), (-4, 0), (0, -4), (0, -5), (2, 2), (-2, 2), (3, -3), (-3, -3)]
        for dx, dy in rays:
            x, y = gem[0] + dx, gem[1] + dy
            if 0 <= x < F.w and 0 <= y < F.h and F.g[y][x] is None:
                F.px(x, y, hx("#cfeaff") if abs(dx) + abs(dy) < 3 else hx("#9fd0ff"), glow=True)
        F.px(gem[0], gem[1], WHITE, glow=True)
        return {"tip": gem}
    return f


def _puts(T):
    def lit(x, y, col):
        T.px(x, y, col, glow=True)

    def matt(x, y, col):
        T.px(x, y, col)
    return lit, matt


def _on(F):
    T = Fig(SW, SH)
    paste(T, F, OX, OY)
    return T


def _pt(p):
    return p[0] + OX, p[1] + OY


def chop(spec, k, tool):
    """A two-handed blow brought down from over the head (the miners' swing, with what `tool`
    makes of an angle and a smear): the axe in a fight, Sam's spade when it comes to that."""
    c, swing = k % 12, k // 12
    a, th, al, lean, crouch, smear = MINE_SWING[c]
    F, _ = figure(spec, lean=lean, crouch=crouch, arm=("a", a), arm_l=("a", al), item=tool(th, smear), blink=c in (6, 7))
    _, m = figure(spec, lean=1, crouch=1, arm=("a", 80), arm_l=("a", 40), item=tool(95, None))
    tip = _pt(m["tip"])
    age = (c - 6) % 12
    T = _on(F)
    lit, matt = _puts(T)
    if age == 0:
        star(lit, tip[0], tip[1], 3)
    if age <= 5:
        sparks(lit, tip[0], tip[1], age, 520 + swing, n=8, arc=(-math.pi * 0.95, math.pi * 0.15), speed=2.4)
    if 1 <= age <= 3:
        dust(matt, tip[0] + 1, FEET[1], age - 1, 23, n=3)
    return T, None


def hache(spec, k):
    _kind, head, haft = spec["item"]
    return chop(spec, k, lambda th, smear: axe(th, head, haft, smear))


def pelle(spec, k):
    return chop(spec, k, lambda th, smear: spade(th, smear))


def epee(spec, k):
    """Sword work on a 24-frame bar: a cut that lands (5), a parry, steel on steel (12), a second
    blow from the other side (17), back on guard."""
    c = k % 24
    blade, hilt = spec["item"][1:3] if spec["item"][0] == "sword" else ("#dfe8f4", "#6b4a2a")     # Bilbo draws Sting
    n = 7 if spec["body"] == "hobbit" else 10

    def pose(row, blink=False):
        a, th, lean, crouch, smear = row
        return figure(spec, lean=lean, crouch=crouch, arm=("a", a), blink=blink, item=sword(th, blade, hilt, n=n, smear=smear))

    F, _ = pose(SWORD_FIGHT[c], blink=c in (22, 23))
    T = _on(F)
    lit, matt = _puts(T)
    for c0, land in ((5, 6), (17, 18)):                          # the two blows: where the blade ends
        age = c - c0
        if not 0 <= age <= 5:
            continue
        tip = _pt(pose(SWORD_FIGHT[land])[1]["tip"])
        if age == 0:
            star(lit, tip[0], tip[1] - 2, 3)
        sparks(lit, tip[0], tip[1] - 2, age, 100 + c0, n=7, arc=(-math.pi * 0.9, math.pi * 0.2))
        if 1 <= age <= 3:
            dust(matt, tip[0] + 2, FEET[1], age - 1, 11, n=3)
    if c in (12, 13):                                            # blade on blade
        m = pose(SWORD_FIGHT[12])[1]
        d = dirv(SWORD_FIGHT[12][1])
        x, y = _pt(along(m["hand"], d, n - 3))
        star(lit, x + 2, y, 2 if c == 12 else 1)
        sparks(lit, x + 2, y, c - 12, 40, n=5, speed=2.0, cols=("#ffffff", "#ffe08a"))
    return T, None


# the bow, held level: bow arm, aim, pull on the string, arrow on it, left arm, lean
BOW_SHOT = [(40, 150, 0, False, None, 0), (40, 150, 0, False, ("a", 150), 0), (40, 150, 0, False, ("a", 165), 0),
            (70, 112, 0, True, ("mark", "nock"), 0), (90, 90, 1, True, ("mark", "nock"), 0),
            (90, 90, 3, True, ("mark", "nock"), -1), (90, 90, 5, True, ("mark", "nock"), -1),
            (90, 90, 5, True, ("mark", "nock"), -1), (90, 90, 0, False, ("to", 3, 1), -1),
            (90, 90, 0, False, ("to", 1, 3), 0), (90, 90, 0, False, None, 0), (90, 90, 0, False, None, 0),
            (90, 90, 0, False, None, 0), (90, 90, 0, False, None, 0), (78, 105, 0, False, None, 0),
            (66, 120, 0, False, None, 0), (53, 135, 0, False, None, 0), (40, 150, 0, False, None, 0)] + \
           [(40, 150, 0, False, None, 0)] * 6
MARK = (FEET[0] + 27, FEET[1] - 8)      # where an archer's arrow lands: in its target, which stands 84 px away


def tir(spec, k):
    """An archer's shot: nock, raise, draw (the arrowhead glints), loose; the arrow flies and
    stands in its mark."""
    c = k % 24
    a, aim, pull, nocked, arm_l, lean = BOW_SHOT[c]
    F, m = figure(spec, lean=lean, arm=("a", a), arm_l=arm_l, item=bow(aim, pull, nocked), blink=c in (20, 21),
                  crouch=(c // 3) % 2 if c >= 18 else 0)
    T = _on(F)
    lit, matt = _puts(T)
    front = _pt(figure(spec, lean=-1, arm=("a", 90), item=bow(90, 0, False))[1]["front"])
    if c == 7:
        g = _pt(m["front"])
        star(lit, g[0] + 7, g[1], 1)
    if 8 <= c <= 10:                                             # in flight: head, shaft, fletching, a streak of speed
        x = round(front[0] + (MARK[0] - front[0]) * (0.3, 0.62, 0.92)[c - 8])
        y = round(front[1] + (MARK[1] - front[1]) * (0.3, 0.62, 0.92)[c - 8])
        for i, col in enumerate(("#dfe4ec", "#8a6238", "#8a6238", "#8a6238", "#8a6238", "#ffffff", "#f4f6fa", "#f4f6fa", "#d6dde8")):
            if x - i > front[0] - 2:
                (lit if i >= 6 else matt)(x - i, y, hx(col))
    if 11 <= c <= 19:                                            # it stands in the mark, quivering at first
        dy = (0, -1, 0, 0, 0, 0, 0, 0, 0)[c - 11]
        for i in range(6):
            T.px(MARK[0] - i, MARK[1] + (dy if i > 2 else 0), hx("#8a6238") if 0 < i < 5 else (WHITE if i >= 5 else hx("#dfe4ec")))
        if c == 11:
            star(lit, MARK[0], MARK[1], 2)
        if c <= 14:
            sparks(matt, MARK[0], MARK[1], c - 11, 61, n=4, speed=1.4, cols=("#e8dcc0", "#c8b890"))
    return T, None


RAISE = [0, 0.35, 0.75, 1, 1, 1, 1, 1, 1, 1, 1, 1, 0.8, 0.5, 0.2, 0]


def cast(spec, k, held):
    """A wizard's or an elf's working, 32 frames: the light breathes in the hand, then the arm
    goes up and it bursts in a ring that spreads and thins out."""
    j = k - 16
    up = RAISE[j] if j >= 0 else 0
    level = 3 if 3 <= j < 12 else (0, 1, 2, 1)[(k // 4) % 4]
    F, m = figure(spec, crouch=0 if up else (k // 8) % 2, arm=("a", 35 + 115 * up), blink=k in (9, 10), item=held(level))
    T = _on(F)
    lit, _matt = _puts(T)
    if 3 <= j < 12:
        gx, gy = _pt(m["tip"])
        rad = 3 + 2.1 * (j - 3)
        for i in range(120):
            a = TAU * i / 120
            x, y = round(gx + rad * math.cos(a)), round(gy + rad * 0.9 * math.sin(a))
            if dither(x, y, 1 - (j - 3) / 10) and 0 <= x < T.w and 0 <= y < T.h and T.g[y][x] is None:
                lit(x, y, hx("#fff6d0") if j < 7 else hx("#cfeaff"))
        if j == 3:
            star(lit, gx, gy, 4)
    return T, None


def baton(spec, k):
    return cast(spec, k, lambda level: staff(0, level))


def lumiere(spec, k):
    return cast(spec, k, orb)


HEAP = (FEET[0] + 22, FEET[1])


def sway(lean, crouch):
    """The other arm of a hero that bends: it swings out a little behind, the more the lower it
    bends, and hangs again when the hero stands (never raised: a straight arm up read as a salute)."""
    return ("a", min(40, 14 * lean + 10 * crouch)) if lean > 0 or crouch > 0 else None


def beche(spec, k):
    """Digging, 16 frames: lift the spade, drive it in, lever, toss the clod on the heap, a breath, eyes shut."""
    c = k % 16
    a, th, lean, crouch, smear = SPADE_DIG[c]
    F, _ = figure(spec, lean=lean, crouch=crouch, arm=("a", a), arm_l=sway(lean, crouch), item=spade(th, smear), blink=c in (14, 15))
    dig = _pt(figure(spec, lean=1, crouch=1, arm=("a", 60), item=spade(140))[1]["tip"])
    toss = _pt(figure(spec, arm=("a", 95), item=spade(70))[1]["tip"])
    T = Fig(SW, SH)
    H = Fig(SW, SH)                                              # the heap the clods land on
    for dx, dy, col in ((-3, 0, "#5e3e22"), (-2, 0, "#684624"), (-1, 0, "#7a5430"), (0, 0, "#684624"), (1, 0, "#5e3e22"), (2, 0, "#684624"),
                        (3, 0, "#5e3e22"), (-2, -1, "#7a5430"), (-1, -1, "#8a6238"), (0, -1, "#7a5430"), (1, -1, "#684624"), (2, -1, "#5e3e22"),
                        (-1, -2, "#8a6238"), (0, -2, "#7a5430"), (1, -2, "#684624")):
        H.px(HEAP[0] + dx, HEAP[1] + dy, hx(col))
    H.outline()
    paste(T, H, 0, 0)
    paste(T, F, OX, OY)
    lit, matt = _puts(T)
    if 6 <= c <= 10:
        sparks(matt, dig[0], FEET[1] - 1, c - 6, 300, n=7, speed=1.6, grav=0.35, cols=("#7a5430", "#5e3e22"), floor=FEET[1])
    if 10 <= c <= 14:                                            # the clod flies to the heap
        s = (c - 10) / 4
        x = round(toss[0] + (HEAP[0] - toss[0]) * s)
        y = round(toss[1] + (HEAP[1] - 3 - toss[1]) * s - 9 * s * (1 - s))
        matt(x, y, hx("#684624")); matt(x + 1, y, hx("#7a5430")); matt(x, y - 1, hx("#7a5430"))
    if c in (14, 15):
        dust(matt, HEAP[0], HEAP[1] - 3, c - 14, 77, n=3)
    return T, (HEAP[0] - 4, HEAP[0] + 5)


BASKET = (FEET[0] + 23, FEET[1])
LEAF, LEAF_D, ROOT, ROOT_D = hx("#4f9a3a"), hx("#2f6e2a"), hx("#f08a2c"), hx("#c8641c")
WICKER = [hx(c) for c in ("#d6ab6a", "#b98a4a", "#8a6230")]
EARTH = ("#7a5430", "#5e3e22")
# the harvest: right arm, lean, crouch, a carrot in the hand (bend, grip, pull, a look at it, the arm
# swung back low, then forward: an underhand toss)
HARVEST = [(("a", 15), 0, 0, False), (("a", 30), 1, 0, False), (("a", 28, 6), 1, 1, False), (("a", 24, 5), 2, 2, False),
           (("a", 24, 5), 2, 2, False), (("a", 38, 5), 1, 1, True), (("a", 60), 0, 0, True), (("a", 85), -1, 0, True),
           (("a", 20), 0, 0, True), (("a", -20), 0, 1, True), (("a", 50), 1, 0, False), (("a", 80), 1, 0, False),
           (("a", 60), 0, 0, False), (("a", 30), 0, 0, False), (("a", 15), 0, 0, False), (("a", 15), 0, 0, False)]

TOSS = 50                                  # the arm's angle when the carrot leaves the hand
# frame -> the other arm's angle while the carrot is tossed: back a little, then forward across the body (below 0)
SWING = {9: 25, 10: -25, 11: -40, 12: -20}


def carrot(put, x, y):
    """A carrot hanging from the point it is held by: the leaves over the hand, the root under."""
    put(x, y - 2, LEAF); put(x - 1, y - 1, LEAF_D); put(x + 1, y - 1, LEAF); put(x, y - 1, LEAF)
    put(x, y, ROOT); put(x, y + 1, ROOT); put(x, y + 2, ROOT_D)


def bare_hand(pulled):
    """What the right hand holds at the harvest: nothing (the hero's own gear is laid down), or the
    carrot it pulled; what is still in the earth does not show."""
    def item(F, hand, ctx):
        if pulled:
            carrot(lambda x, y, c: F.px(x, y, c) if y < ctx["ground"] else None, hand[0], hand[1] + 1)
        return {}
    return item


def harvest_ground(spec, c=None):
    """What a hero harvests from, on a strip frame: the row (three tufts, a hole where the one in its
    reach grew while frame `c` of the harvest has it out) and the basket, a few carrots already in.
    Returns the frame and where the hand grips."""
    grip = _pt(figure(spec, lean=2, crouch=2, arm=("a", 24, 5), item=bare_hand(False))[1]["hand"])
    T = Fig(SW, SH)
    R = Fig(SW, SH)
    gy = FEET[1]
    for i, x in enumerate((grip[0] - 7, grip[0], grip[0] + 7)):
        if i == 1 and c is not None and 5 <= c <= 13:
            R.px(x - 1, gy, hx(EARTH[1])); R.px(x, gy, hx(EARTH[0])); R.px(x + 1, gy, hx(EARTH[1]))
            continue
        for dx, dy, col in ((-1, -1, LEAF_D), (0, -1, LEAF), (1, -1, LEAF_D), (-2, -2, LEAF), (0, -2, LEAF), (2, -2, LEAF),
                            (-1, -3, LEAF), (1, -3, LEAF), (0, 0, LEAF_D)):
            R.px(x + dx, gy + dy, col)
    R.outline()
    B = Fig(SW, SH)                                              # the basket, a few carrots already in
    for dy, x0, x1 in ((0, -3, 3), (-1, -4, 4), (-2, -4, 4), (-3, -5, 5)):
        for dx in range(x0, x1 + 1):
            B.px(BASKET[0] + dx, BASKET[1] + dy, WICKER[0] if dy == -3 else WICKER[1] if (dx + dy) % 2 else WICKER[2])
    for dx, col in ((-3, ROOT), (-1, ROOT_D), (1, ROOT), (3, ROOT_D)):
        B.px(BASKET[0] + dx, BASKET[1] - 4, col)
    for dx in (-2, 2):
        B.px(BASKET[0] + dx, BASKET[1] - 5, LEAF)
    B.outline()
    paste(T, R, 0, 0)
    paste(T, B, 0, 0)
    return T, grip


def cueille(spec, k):
    """The harvest, 16 frames: bend to the row, grip the leaves, pull the carrot out in a burst of
    earth, look at it, toss it underhand in the basket (the arm swung back low, then forward, the
    other arm swinging with it), a breath, eyes shut (no hand raised to the brow: a straight arm
    up there read as a salute)."""
    c = k % 16
    arm, lean, crouch, pulled = HARVEST[c]
    arm_l = ("a", SWING[c]) if c in SWING else sway(lean, crouch)
    F, _ = figure(spec, lean=lean, crouch=crouch, arm=arm, arm_l=arm_l, item=bare_hand(pulled), blink=c in (14, 15))
    toss = _pt(figure(spec, arm=("a", TOSS), item=bare_hand(False))[1]["hand"])
    T, grip = harvest_ground(spec, c)
    gy = FEET[1]
    paste(T, F, OX, OY)
    lit, matt = _puts(T)
    if 5 <= c <= 8:                                              # the earth it comes out of
        sparks(matt, grip[0], gy - 1, c - 5, 411, n=6, speed=1.5, grav=0.35, cols=EARTH, floor=gy)
    if 10 <= c <= 12:                                            # the carrot flies to the basket
        s = (c - 9) / 4
        x = round(toss[0] + (BASKET[0] - toss[0]) * s)
        y = round(toss[1] + (BASKET[1] - 6 - toss[1]) * s - 10 * s * (1 - s))
        carrot(matt, x, y)
    if c == 13:                                                  # it lands: one more in the basket, a puff either side
        matt(BASKET[0], BASKET[1] - 6, LEAF); matt(BASKET[0], BASKET[1] - 5, ROOT)
        for dx in (-7, 7):
            matt(BASKET[0] + dx, BASKET[1] - 3, hx("#e8e2d0")); matt(BASKET[0] + dx + (1 if dx > 0 else -1), BASKET[1] - 4, hx("#e8e2d0"))
    return T, (BASKET[0] - 6, BASKET[0] + 6)


def ecrit(spec, k):
    """Bilbo at his book, 16 frames: the quill scratches along, stops, he thinks, eyes shut."""
    c = k % 16
    writing = c < 10 and c % 4 < 2
    F, _ = figure(spec, pose="work-b" if writing else "work-a", crouch=1 if 10 <= c < 13 else 0, blink=c in (12, 13, 14))
    return _on(F), None


def guet(spec, k):
    """Scouting, 16 slow frames: a lean forward to look far, a breath, a blink (the arms down: a hand
    raised to the brow read as a salute)."""
    c = k % 16
    F, _ = figure(spec, lean=1 if 4 <= c <= 8 else 0, crouch=1 if c in (12, 13) else 0, blink=c in (0, 14))
    return _on(F), None


BARK, BARK_D, WOOD, WOOD_L, RING = hx("#6b4a2a"), hx("#4e3520"), hx("#d9b077"), hx("#ecd0a0"), hx("#b98a4a")


def wood_axe(spec):
    """The axe a hero splits logs with: its own if it bears one, a woodcutter's otherwise."""
    head, haft = spec["item"][1:3] if spec["item"][0] == "axe" else ("#b8c4cc", "#7a5430")
    return lambda th, smear: axe(th, head, haft, smear)


def bois(spec, k):
    """Splitting logs, 16 frames: the axe raised and brought down on a log stood on the block (the
    miners' swing), its halves falling either side in a burst of chips; then a new log is set up."""
    c = k % 16
    tool = wood_axe(spec)
    if c < 12:
        a, th, al, lean, crouch, smear = MINE_SWING[c]
        F, _ = figure(spec, lean=lean, crouch=crouch, arm=("a", a), arm_l=("a", al), item=tool(th, smear), blink=c in (6, 7))
    else:                                                        # a new log: it bends to the block, the axe at rest
        F, _ = figure(spec, lean=1, crouch=1 if c in (13, 14) else 0, arm=("a", 30), arm_l=("a", 70 if c in (13, 14) else 30, 5),
                      item=tool(25, None))
    tip = _pt(figure(spec, lean=1, crouch=1, arm=("a", 80), arm_l=("a", 40), item=tool(95, None))[1]["tip"])
    gy = FEET[1]
    bx = tip[0] + 1                                              # the block stands under the blow
    top = min(gy - 4, tip[1] + 5)                                # its top, the log's foot
    T = Fig(SW, SH)
    B = Fig(SW, SH)
    for y in range(top, gy + 1):                                 # the block: a stump, rings on its top
        for dx in range(-4, 5):
            B.px(bx + dx, y, RING if y == top and abs(dx) < 4 else WOOD if y == top else BARK_D if dx in (-4, 4) or (dx + y) % 3 == 0 else BARK)
    for i, (dx, dy) in enumerate(((6, 0), (9, 0), (7, -3))):     # split wood at its foot (no more: the next hero stands close)
        for ex in range(3):
            for ey in range(3):
                B.px(bx + dx + ex, gy - 2 + dy + ey, WOOD_L if ey == 0 else WOOD if (ex + i) % 2 else RING)
    B.outline()
    L = Fig(SW, SH)                                              # the log, whole until the blow
    age = c - 6
    if c < 6 or c >= 13:
        for y in range(top - 6, top):
            for dx in range(-2, 2):
                L.px(bx + dx, y, WOOD_L if y == top - 6 else BARK_D if dx == -2 else BARK)
    elif 0 <= age <= 5:                                          # its two halves fall either side, white wood showing
        for side in (-1, 1):
            fall = min(age, 4)
            x0 = bx + side * (2 + fall * 2) - (1 if side < 0 else 0)
            y0 = top - 5 + fall * (1 if age < 3 else 2) - (2 if age == 1 else 0)
            y0 = min(y0, gy - 3) if abs(x0 - bx) > 5 else min(y0, top - 3)
            for ey in range(3 if age >= 3 else 5):
                for ex in range(2 if age < 3 else 4):
                    L.px(x0 + (ex if age >= 3 else ex * side), y0 + ey, WOOD_L if (ex == 0) == (side > 0) or ey == 0 else BARK)
    L.outline()
    paste(T, B, 0, 0)
    paste(T, L, 0, 0)
    paste(T, F, OX, OY)
    lit, matt = _puts(T)
    if age == 0:
        star(lit, tip[0], tip[1], 3)
    if 0 <= age <= 5:                                            # chips of white wood
        sparks(matt, tip[0], tip[1], age, 733, n=7, arc=(-math.pi * 0.95, math.pi * 0.05), speed=2.0, grav=0.4,
               cols=("#ecd0a0", "#d9b077"), floor=gy)
    return T, (bx - 5, bx + 12)


# ------------------------------------------------------------------ the skills (core/quete.js)
# One master stroke per kind of gear, 20 frames at 10 a second, played now and then in place of the
# hero's gesture once it has the level for it. Melee blows land 17 px from the feet (core/activite.js).
REACH = FEET[0] + 17
GUARD = SWORD_FIGHT[0]
SLASH = [GUARD, (110, -20, -1, 0, None), (150, -50, -1, 1, None), (165, -60, -1, 1, None), (165, -60, -1, 1, None),
         (165, -62, -1, 1, None), (100, 60, 1, 1, -60), (60, 120, 1, 1, 60), (55, 125, 1, 1, None), (55, 125, 1, 1, None),
         (55, 125, 1, 1, None), (55, 125, 1, 1, None), (60, 110, 1, 0, None), (65, 90, 0, 0, None), (70, 60, 0, 0, None),
         (75, 30, 0, 0, None), GUARD, GUARD, GUARD, GUARD]


def _gather(lit, at, k, col="#cfeaff"):
    """Motes of light drawn in to a point, frame k of 4."""
    for i in range(7):
        a = TAU * i / 7 + 0.5
        r = 9 - 2.2 * k + (i % 2)
        if r > 1:
            lit(round(at[0] + r * math.cos(a)), round(at[1] + r * math.sin(a)), hx(col) if i % 2 else WHITE)


def tranche(spec, k):
    """The sword's stroke: the blade is raised and takes light, comes down, and a crescent of it
    flies at the foe."""
    a, th, lean, crouch, smear = SLASH[k]
    blade, hilt = spec["item"][1:3] if spec["item"][0] == "sword" else ("#dfe8f4", "#6b4a2a")
    n = 7 if spec["body"] == "hobbit" else 10
    F, m = figure(spec, lean=lean, crouch=crouch, arm=("a", a), blink=k in (17, 18),
                  item=sword(th, blade, hilt, n=n, smear=smear, aura=(lambda x, y: True) if 3 <= k <= 7 else None))
    T = _on(F)
    lit, matt = _puts(T)
    tip = _pt(m["tip"])
    if 2 <= k <= 5:
        _gather(lit, tip, k - 2)
        star(lit, tip[0], tip[1], (1, 2, 2, 3)[k - 2])
    cy = FEET[1] - 10
    if 6 <= k <= 8:                                              # the crescent, on its way
        cx = FEET[0] + 9 + 4 * (k - 6)
        for i in range(-10, 11):
            ang = math.radians(i * 6.5)
            for t, col in ((0, WHITE), (1, WHITE), (2, hx("#cfeaff")), (3, hx("#8fd0ff"))):
                x, y = round(cx + (8 - t) * math.cos(ang) - 5), round(cy + 8 * math.sin(ang))
                if t < 2 or dither(x, y, 0.6):
                    lit(x, y, col)
    if k == 9:
        star(lit, REACH + 1, cy, 4)
    if 9 <= k <= 14:
        sparks(lit, REACH + 1, cy, k - 9, 311, n=12, arc=(-math.pi, math.pi), speed=2.6, cols=("#ffffff", "#cfeaff", "#8fd0ff"))
    if 10 <= k <= 12:
        dust(matt, REACH, FEET[1], k - 10, 31, n=4)
    return T, None


def _arrow(lit, matt, x, y, x_min):
    for i, col in enumerate(("#dfe4ec", "#8a6238", "#8a6238", "#8a6238", "#8a6238", "#ffffff", "#f4f6fa", "#f4f6fa", "#d6dde8")):
        if x - i > x_min:
            (lit if i >= 6 else matt)(x - i, y, hx(col))


def _stuck(T, x, y, shake=0):
    for i in range(6):
        T.px(x - i, y + (shake if i > 2 else 0), hx("#8a6238") if 0 < i < 5 else (WHITE if i >= 5 else hx("#dfe4ec")))


VOLLEY = [(40, 150, 0, False, None, 0), (40, 150, 0, False, ("a", 150), 0), (70, 112, 0, True, ("mark", "nock"), 0),
          (90, 90, 2, True, ("mark", "nock"), 0), (90, 90, 5, True, ("mark", "nock"), -1), (90, 90, 5, True, ("mark", "nock"), -1),
          (90, 90, 0, False, ("to", 3, 1), -1), (90, 90, 3, True, ("mark", "nock"), -1), (90, 90, 5, True, ("mark", "nock"), -1),
          (90, 90, 0, False, ("to", 3, 1), -1), (90, 90, 3, True, ("mark", "nock"), -1), (90, 90, 5, True, ("mark", "nock"), -1),
          (90, 90, 0, False, ("to", 3, 1), -1), (90, 90, 0, False, ("to", 1, 3), 0), (90, 90, 0, False, None, 0),
          (78, 105, 0, False, None, 0), (66, 120, 0, False, None, 0), (53, 135, 0, False, None, 0),
          (40, 150, 0, False, None, 0), (40, 150, 0, False, None, 0)]


def salve(spec, k):
    """The bow's stroke: three arrows loosed one on the other, each standing in the mark."""
    a, aim, pull, nocked, arm_l, lean = VOLLEY[k]
    F, m = figure(spec, lean=lean, arm=("a", a), arm_l=arm_l, item=bow(aim, pull, nocked), blink=k in (17, 18))
    T = _on(F)
    lit, matt = _puts(T)
    front = _pt(figure(spec, lean=-1, arm=("a", 90), item=bow(90, 0, False))[1]["front"])
    if k in (5, 8, 11):
        g = _pt(m["front"])
        star(lit, g[0] + 7, g[1], 1)
    for i, loosed in enumerate((6, 9, 12)):
        mark = (MARK[0] + (0, 1, -1)[i], MARK[1] + (-4, 0, 3)[i])
        age = k - loosed
        if 0 <= age <= 1:
            f = (0.45, 0.85)[age]
            _arrow(lit, matt, round(front[0] + (mark[0] - front[0]) * f), round(front[1] + (mark[1] - front[1]) * f), front[0] - 2)
        elif 2 <= age and k <= 17:
            _stuck(T, mark[0], mark[1], -1 if age == 3 else 0)
            if age == 2:
                star(lit, mark[0], mark[1], 2)
            if age <= 5:
                sparks(matt, mark[0], mark[1], age - 2, 61 + i, n=3, speed=1.4, cols=("#e8dcc0", "#c8b890"))
    return T, None


def fracas(spec, k):
    """The axe's stroke: brought down on the ground, which splits open towards the foe."""
    c = (0, 1, 2, 3, 4, 5, 6, 7, 7, 8, 8, 8, 8, 8, 9, 10, 11, 11, 11, 11)[k]
    a, th, al, lean, crouch, smear = MINE_SWING[c]
    _kind, head, haft = spec["item"]
    tool = lambda t, sm: axe(t, head, haft, sm)                  # noqa: E731
    F, _ = figure(spec, lean=lean, crouch=crouch, arm=("a", a), arm_l=("a", al), item=tool(th, smear if k <= 6 else None), blink=k in (6, 7))
    tip = _pt(figure(spec, lean=1, crouch=1, arm=("a", 80), arm_l=("a", 40), item=tool(95, None))[1]["tip"])
    T = _on(F)
    lit, matt = _puts(T)
    age = k - 6
    gy = FEET[1]
    if age >= 0:
        rnd = random.Random(5)
        reach = min(24, 5 * (age + 1))
        fade = 1 if k < 14 else 1 - (k - 13) / 6
        y = gy
        for i in range(reach):                                   # the crack: a dark seam with a pale lip
            x = tip[0] + 1 + i
            y = max(gy - 1, min(gy + 1, y + rnd.choice((-1, 0, 0, 1))))
            if dither(x, y, fade):
                matt(x, y, hx("#2a1e16"))
                if i % 3 == 0:
                    matt(x, y - 1, hx("#5a4632"))
                if i % 4 == 1:
                    matt(x, y + 1, hx("#2a1e16"))
        head_x = tip[0] + reach
        if age <= 5:
            sparks(matt, head_x, gy - 1, age % 3, 800 + age, n=5, arc=(-math.pi * 0.9, -math.pi * 0.1), speed=2.2, grav=0.4,
                   cols=("#b9b3a4", "#8c867a", "#6a645a"), floor=gy)
            dust(matt, head_x - 2, gy, age % 3, 40 + age, n=3)
    if age == 0:
        star(lit, tip[0], tip[1], 4)
    if 0 <= age <= 5:
        sparks(lit, tip[0], tip[1], age, 521, n=9, arc=(-math.pi * 0.95, math.pi * 0.1), speed=2.6)
    return T, None


POWER = [0, 0.35, 0.75, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 0.8, 0.5, 0.2, 0, 0, 0, 0]


def _bolt(lit, tx, gy, seed, f=1.0, wide=True):
    rnd = random.Random(seed)
    x = tx + rnd.choice((-9, -6, 7, 10))
    for y in range(0, gy + 1):
        want = tx + (x - tx) * (1 - y / gy) * 0.9
        x = round(want + rnd.choice((-2, -1, -1, 0, 1, 1, 2)) * (1 if y < gy - 3 else 0))
        if not dither(x, y, f):
            continue
        lit(x, y, WHITE)
        if wide:
            lit(x - 1, y, hx("#9fd0ff")); lit(x + 1, y, hx("#cfeaff"))
        if y % 9 == 4 and wide:                                  # a short fork
            for j in range(1, 4):
                lit(x + j * rnd.choice((-1, 1)), y + j, hx("#cfeaff"))


def foudre(spec, k):
    """The staff's stroke: lifted, it takes light, and lightning falls on the foe, twice."""
    up = POWER[k]
    level = 3 if up == 1 else (0, 1, 2, 1)[(k // 2) % 4]
    F, m = figure(spec, arm=("a", 35 + 115 * up), blink=k in (17, 18), item=staff(0, level))
    T = _on(F)
    lit, matt = _puts(T)
    gem = _pt(m["tip"])
    gy = FEET[1]
    if 3 <= k <= 6:
        _gather(lit, gem, k - 3)
    if k in (6, 8):
        star(lit, gem[0], gem[1], 3)
    if 8 <= k <= 17:                                             # the scorched ground
        f = 1 if k < 13 else 1 - (k - 12) / 6
        for dx in range(-4, 5):
            for dy in (0, 1):
                if abs(dx) + dy * 2 <= 4 and dither(REACH + dx, gy + dy, f):
                    matt(REACH + dx, gy + dy, hx("#2a2218") if abs(dx) < 3 else hx("#4a3e2a"))
    for first, seed in ((7, 3), (9, 8)):
        age = k - first
        if age in (0, 1):
            _bolt(lit, REACH, gy, seed)
        elif age == 2:
            _bolt(lit, REACH, gy, seed, wide=False)
        elif age == 3:
            _bolt(lit, REACH, gy, seed, f=0.4, wide=False)
        if age == 0:
            star(lit, REACH, gy - 1, 4)
        if 0 <= age <= 5:
            sparks(lit, REACH, gy - 1, age, 700 + seed, n=8, arc=(-math.pi * 0.95, -math.pi * 0.05), speed=2.4, cols=("#ffffff", "#cfeaff", "#9fd0ff"))
    return T, None


def etoiles(spec, k):
    """The elven light's stroke: lifted high, it calls stars down on the foe."""
    up = POWER[k]
    F, m = figure(spec, arm=("a", 35 + 115 * up), blink=k in (17, 18), item=orb(3 if up == 1 else (0, 1, 2, 1)[(k // 2) % 4]))
    T = _on(F)
    lit, _matt = _puts(T)
    gem = _pt(m["tip"])
    if 2 <= k <= 5:
        _gather(lit, gem, k - 2, "#fff6d0")
    if k == 5:
        star(lit, gem[0], gem[1], 3)
    for i, born in enumerate((5, 6, 7, 8, 9, 10)):
        land = (REACH + (-5, 2, -1, 5, -3, 1)[i], FEET[1] - (2, 9, 14, 4, 11, 0)[i])
        age = k - born
        if 0 <= age <= 4:
            f = age / 4
            x, y = round(land[0] + 16 * (1 - f)), round(land[1] - 34 * (1 - f))
            for j in range(5):                                   # its trail
                if j == 0 or dither(x + j, y - 2 * j, 1 - j / 5):
                    lit(x + j, y - 2 * j, WHITE if j < 2 else hx("#fff6d0") if j < 4 else hx("#cfeaff"))
            if age == 4:
                star(lit, land[0], land[1], 2 + (i % 2), hx("#fff6d0"))
        elif 5 <= age <= 8:
            sparks(lit, land[0], land[1], age - 5, 900 + i, n=4, speed=1.6, cols=("#ffffff", "#fff6d0", "#cfeaff"))
    return T, None


BLOOM = (("#e0524a", 8), ("#f2c84a", 13), ("#ffffff", 18), ("#e88ab8", -9), ("#6aa8e8", 23), ("#f2c84a", -14))


def moisson(spec, k):
    """The gardener's stroke: the spade goes in, and flowers come up all around."""
    c = (0, 1, 2, 3, 4, 5, 6, 7, 8, 8, 8, 8, 8, 8, 9, 11, 12, 13, 14, 15)[k]
    a, th, lean, crouch, smear = SPADE_DIG[c]
    F, _ = figure(spec, lean=lean, crouch=crouch, arm=("a", a), item=spade(th, smear if k <= 6 else None), blink=k in (17, 18))
    T = _on(F)
    lit, matt = _puts(T)
    gy = FEET[1]
    if k == 6:
        dig = _pt(figure(spec, lean=1, crouch=1, arm=("a", 60), item=spade(140))[1]["tip"])
        star(lit, dig[0], gy - 1, 3, hx("#d8f0a0"))
    for i, (col, dx) in enumerate(BLOOM):
        age = k - 7 - i
        if age < 0:
            continue
        x = FEET[0] + dx
        fade = 1 if k < 17 else 1 - (k - 16) / 4
        tall = min(5, age + 1)
        for j in range(tall):
            if dither(x, gy - j, fade):
                matt(x, gy - j, hx("#4f9a3a") if j % 2 else hx("#3c7a2c"))
        if age >= 2 and dither(x + 1, gy - 2, fade):
            matt(x + 1, gy - 2, hx("#6ab84a"))
        if age >= 4:
            top = gy - 5
            for ex, ey in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                if dither(x + ex, top + ey, fade):
                    matt(x + ex, top + ey, hx(col))
            if dither(x, top, fade):
                matt(x, top, hx("#f6e27a") if col != "#f2c84a" else hx("#c8742a"))
        if age == 4:
            star(lit, x, gy - 6, 2)
    return T, None


def anneau(spec, k):
    """Bilbo's stroke: a glint of gold at his hand, and he is gone; then he is back."""
    arm = ("a", (35, 70, 110, 130, 130, 130)[k]) if k < 6 else ("a", 130) if k < 16 else ("a", (100, 70, 35, 35)[k - 16])
    F, m = figure(spec, arm=arm, blink=k in (18, 19))
    hand = _pt(m["hand"])
    seen = (1, 1, 1, 1, 1, 0.75, 0.5, 0.25, 0.08, 0, 0, 0, 0, 0, 0.3, 0.65, 1, 1, 1, 1)[k]
    T = Fig(SW, SH)
    T.marks = {}
    for y in range(F.h):
        for x in range(F.w):
            c = F.g[y][x]
            if c is None:
                continue
            if dither(x, y, seen):
                T.px(x + OX, y + OY, c, glow=(x, y) in F.glow)
            elif 8 <= k <= 14 and (x * 3 + y * 5 + k * 7) % 23 == 0:
                T.px(x + OX, y + OY, hx("#f2c25a"), glow=True)   # where he stands, the air shimmers
    lit, _matt = _puts(T)
    if 2 <= k <= 5:
        lit(hand[0] + 1, hand[1] - 1, hx("#f2c25a"))
        star(lit, hand[0] + 1, hand[1] - 1, (1, 2, 3, 2)[k - 2], hx("#fff2b8"))
    if k in (9, 14):
        star(lit, FEET[0], FEET[1] - 12, 4 if k == 14 else 2, hx("#fff2b8"))
    if 14 <= k <= 17:
        sparks(lit, FEET[0], FEET[1] - 12, k - 14, 77, n=8, arc=(-math.pi, math.pi), speed=2.0, cols=("#ffffff", "#fff2b8", "#f2c25a"))
    return T, None


# what each kind of gear's master stroke is
SKILL = {"sword": "tranche", "bow": "salve", "axe": "fracas", "staff": "foudre", "light": "etoiles", "spade": "moisson", "book": "anneau"}


# ------------------------------------------------------------------ a new level (core/quete.js)
LW, LH, LFEET = 44, 60, (22, 52)      # the canvas of the level-up light and where the hero's feet are in it
LEVEL_N, LEVEL_FPS = 30, 10
GOLD, PALE = "#f2c25a", "#fff2b8"


def level_up(k):
    """The light of a new level, frame k of 30: it gathers in a ring at the feet, a column of it
    rises, the ring spreads over the ground, sparks climb and a star bursts over the head. Returns
    what goes behind the hero and what goes in front."""
    back, front = Fig(LW, LH), Fig(LW, LH)
    fx, fy = LFEET
    rnd = random.Random(7)

    def put(F, x, y, col):
        if 0 <= x < LW and 0 <= y < LH:
            F.px(x, y, hx(col), glow=True)

    def ring(F, rad, f, col):
        for i in range(96):
            a = TAU * i / 96
            x, y = round(fx + rad * math.cos(a)), round(fy + rad * 0.42 * math.sin(a))
            if dither(x, y, f):
                put(F, x, y, col)

    if k < 6:                                                    # it gathers
        ring(back, 15 - 2.2 * k, 0.35 + 0.13 * k, GOLD)
        for i in range(10):
            a = TAU * i / 10 + 0.3
            r = 17 - 2.6 * k + (i % 3)
            if r > 2:
                put(front, round(fx + r * math.cos(a)), round(fy + r * 0.42 * math.sin(a)) - (i % 2), PALE)
    if 5 <= k < 20:                                              # the column
        top = fy - min(48, 14 * (k - 4))
        half = (2, 4, 5, 5, 5, 4, 4, 3, 3, 3, 2, 2, 2, 1, 1)[k - 5]
        fade = 1 if k < 11 else 1 - (k - 10) / 10
        for y in range(top, fy + 1):
            for dx in range(-half, half + 1):
                edge = abs(dx) / (half + 0.5)
                if dither(fx + dx, y, fade * (1 - 0.7 * edge)):
                    put(back, fx + dx, y, "#ffffff" if abs(dx) <= half // 3 and k < 12 else PALE if edge < 0.6 else GOLD)
    if 6 <= k < 22:                                              # the ring spreads over the ground
        ring(back, 3 + 1.3 * (k - 6), 1 - (k - 6) / 16, GOLD if k % 2 else PALE)
    if k == 6:
        star(lambda x, y, c: put(front, x, y, "#ffffff"), fx, fy - 2, 3)
    if 8 <= k < 28:                                              # sparks climb around the hero
        for i in range(14):
            born = 8 + rnd.randrange(10)
            x0, sway, speed = rnd.uniform(-9, 9), rnd.uniform(0, TAU), rnd.uniform(1.6, 2.6)
            age = k - born
            if 0 <= age < 10:
                x = round(fx + x0 + 1.5 * math.sin(sway + age * 0.9))
                y = round(fy - 4 - age * speed)
                put(front, x, y, "#ffffff" if age < 3 else PALE if age < 7 else GOLD)
                if age in (1, 2, 5):
                    for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                        put(front, x + dx, y + dy, PALE if age < 3 else GOLD)
    if 10 <= k < 26:                                             # the star over the head
        r = (1, 2, 3, 5, 5, 4, 4, 4, 3, 3, 3, 2, 2, 1, 1, 1)[k - 10]
        star(lambda x, y, c: put(front, x, y, "#ffffff" if k < 18 else PALE), fx, fy - 40, r)
        if k < 16:
            for i in range(8):
                a = TAU * i / 8 + 0.4
                rr = 3 + 1.4 * (k - 10)
                put(front, round(fx + rr * math.cos(a)), round(fy - 40 + rr * math.sin(a)), GOLD)
    return back, front


# gesture name -> (frames, frames per second, frame k of a character)
GESTURES = {"mine": (24, 10, mine), "hache": (12, 10, hache), "pelle": (12, 10, pelle), "epee": (24, 10, epee),
            "tir": (24, 10, tir), "baton": (32, 10, baton), "lumiere": (32, 10, lumiere), "beche": (16, 10, beche),
            "cueille": (16, 8, cueille), "bois": (16, 10, bois),
            "ecrit": (16, 6, ecrit), "guet": (16, 4, guet),
            "tranche": (20, 10, tranche), "salve": (20, 10, salve), "fracas": (20, 10, fracas), "foudre": (20, 10, foudre),
            "etoiles": (20, 10, etoiles), "moisson": (20, 10, moisson), "anneau": (20, 10, anneau)}
# what a hero plays once it stands at its work, by what it holds: scene (core/activite.js) -> gesture
PLAYS = {
    "sword": {"chasse": "epee", "combat": "epee", "test": "epee"},
    "bow": {"chasse": "tir", "combat": "tir", "test": "tir"},
    "axe": {"mine": "mine", "combat": "hache", "test": "hache"},
    "staff": {"palantir": "baton", "champ": "baton", "combat": "baton", "test": "baton"},
    "light": {"palantir": "lumiere", "combat": "lumiere", "test": "lumiere"},
    "spade": {"champ": "beche", "combat": "pelle", "test": "pelle"},
    "book": {"palantir": "ecrit", "combat": "epee", "test": "epee"},
}
for _plays in PLAYS.values():
    _plays["foret"] = "guet"            # reading and searching: everyone scouts the forest's edge


# any hero may be sent to the mine or the fields, whatever it bears (core/metiers.js): where its gear has
# no gesture of its own there, it takes up the pick or the spade
for _plays in PLAYS.values():
    _plays.setdefault("mine", "mine")
    _plays.setdefault("champ", "beche")


# a scene may have a second gesture, played each time the hero's work brings it back there (core/metiers.js)
SECOND = {"champ": "cueille", "foret": "bois"}


def strip(spec, name):
    """Every frame of a gesture, cut to the box they share: frames, box, the foot of what is struck,
    and where the point of the gear is on each frame (its tip, the upper horn of a bow), or None: the
    light of an enchanted weapon rides there (core/quete.js)."""
    n, _fps, fn = GESTURES[name]
    frames = [fn(spec, k) for k in range(n)]
    xs = [x for T, _ in frames for y in range(T.h) for x in range(T.w) if T.g[y][x] is not None]
    ys = [y for T, _ in frames for y in range(T.h) for x in range(T.w) if T.g[y][x] is not None]
    tips = [getattr(T, "marks", {}).get("tip") or getattr(T, "marks", {}).get("horn") for T, _ in frames]
    tips = [p if p and p[1] <= FEET[1] else None for p in tips]              # not a spade's blade in the ground
    return [T for T, _ in frames], (min(xs), min(ys), max(xs), max(ys)), frames[-1][1], tips


GAP = 2                                    # clear screen px between two frames of a strip: none bleeds into the next


def save(frames, box, path, dark=False):
    """A gesture's frames side by side in one image, a strip, GAP apart: a few hundred files instead of
    thousands, each a few times lighter. Effect pixels (sparks, the smear, a flash) keep their light at night."""
    x0, y0, x1, y1 = box
    clear = (0, 0, 0, 0)
    px = []
    for y in range(y0, y1 + 1):
        row = []
        for k, T in enumerate(frames):
            if k:
                row.extend([clear] * (GAP * S // PX))          # the file holds S px an art px, the screen PX
            for x in range(x0, x1 + 1):
                c = T.g[y][x]
                if c is None:
                    cell = clear
                else:
                    if dark and (x, y) not in T.glow:
                        c = night(c)
                    cell = (c[0], c[1], c[2], 255)
                row.extend([cell] * S)
        px.extend([row] * S)
    pngio.write(path, px)


def sheet(path, cid, name, z=4, cols=6):
    """A contact sheet of a gesture on grass, to check the motion frame by frame."""
    frames, (x0, y0, x1, y1), _, tips = strip(CAST[cid], name)
    if "--tips" in sys.argv:                                     # to check where the gear's point is found
        for T, p in zip(frames, tips):
            if p:
                T.px(p[0], p[1], (255, 0, 255))
    w, h = (x1 - x0 + 1) * z + 2, (y1 - y0 + 1) * z + 2
    out = [[(20, 14, 10, 255)] * (w * cols) for _ in range(h * ((len(frames) + cols - 1) // cols))]
    for j, T in enumerate(frames):
        ox, oy = (j % cols) * w, (j // cols) * h
        for y in range(h - 2):
            for x in range(w - 2):
                c = T.g[y0 + y // z][x0 + x // z]
                out[oy + y][ox + x] = (c[0], c[1], c[2], 255) if c is not None else (95, 154, 62, 255)
    pngio.write(path, out)


def main(mod):
    out = os.path.join(mod, "art", "gestes")
    data, files = {}, 0
    for cid, spec in CAST.items():
        plays = PLAYS.get(spec["item"][0], {})
        d = os.path.join(out, cid)
        made = {}
        skill = SKILL[spec["item"][0]]
        for name in sorted(set(plays.values()) | {skill} | {SECOND[sc] for sc in plays if sc in SECOND}):
            n, fps, _fn = GESTURES[name]
            frames, box, foot, tips = strip(spec, name)
            os.makedirs(d, exist_ok=True)
            for dark in (False, True):
                save(frames, box, os.path.join(d, f"{name}{'-n' if dark else ''}.png"), dark)
                files += 1
            x0, y0, x1, y1 = box
            made[name] = {"name": name, "n": n, "fps": fps, "w": (x1 - x0 + 1) * PX, "h": (y1 - y0 + 1) * PX,
                          "ax": (FEET[0] - x0) * PX, "ay": (FEET[1] + 1 - y0) * PX + 1}
            if any(tips):                                        # x, y per frame on screen, -1 where there is none
                made[name]["tip"] = [v for p in tips for v in (((p[0] - x0) * PX + 1, (p[1] - y0) * PX + 1) if p else (-1, -1))]
            if foot:
                made[name]["foot"] = [(foot[0] - FEET[0]) * PX, (foot[1] - FEET[0]) * PX]
        data[cid] = {scene: made[name] for scene, name in plays.items()}
        data[cid].update({f"{scene}2": made[SECOND[scene]] for scene in plays if scene in SECOND})
        data[cid]["special"] = made[skill]
    fxdir = os.path.join(mod, "art", "effets", "niveau")
    os.makedirs(fxdir, exist_ok=True)
    layers = list(zip(*(level_up(k) for k in range(LEVEL_N))))         # (under, over) per frame, as two strips
    for layer, frames in zip(("dessous", "dessus"), layers):
        save(frames, (0, 0, LW - 1, LH - 1), os.path.join(fxdir, f"{layer}.png"))
        files += 1
    level = {"n": LEVEL_N, "fps": LEVEL_FPS, "w": LW * PX, "h": LH * PX, "ax": LFEET[0] * PX, "ay": LFEET[1] * PX}
    with open(os.path.join(mod, "data", "gestes-data.js"), "w") as f:
        f.write("// Generated by tools/gestes.py: the gestures animated frame by frame, each a strip of its frames side by side,\n")
        f.write(f"// GAP px apart (art/gestes/<id>/<gesture>.png, <gesture>-n.png at night).\n")
        f.write(f"export const GAP = {GAP};\n")
        f.write("// Per hero and scene: the strip <name>, n frames at fps; w, h a frame on screen, ax, ay its feet\n")
        f.write("// point, foot the span of what stands beside the hero (the ore, the heap), tip the point of the gear\n")
        f.write("// on each frame (x, y pairs; -1: none), where an enchanted weapon's light rides. <scene>2 is the scene's second\n")
        f.write("// gesture, played every other time the hero comes back to it (the harvest in the fields, logs split at the forest's edge). \"special\" is not a scene:\n")
        f.write("// it is the hero's master stroke, played now and then in place of its gesture (core/quete.js).\n")
        f.write(f"export const GESTES = {json.dumps(data)};\n")
        f.write("// The light of a new level (two strips: art/effets/niveau/dessous.png behind the hero, dessus.png in front).\n")
        f.write(f"export const NIVEAU = {json.dumps(level)};\n")
    print("gestures written:", len(data), "characters,", files, "strips")


if __name__ == "__main__":
    if "--sheet" in sys.argv:
        i = sys.argv.index("--sheet")
        sheet(sys.argv[i + 1], sys.argv[i + 2], sys.argv[i + 3])
    else:
        main(sys.argv[1])
