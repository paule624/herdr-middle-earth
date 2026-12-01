#!/usr/bin/env python3
"""Middle-earth: the gestures of the cast, animated frame by frame.

compagnie.py draws each character standing, walking or working in two poses. This file poses the
same figures with a small rig (arm and tool angles per frame) to play a whole gesture: the
wind-up, the smear of the fast swing, the impact with its star and its hit-stop, sparks and chips
that fly and fall, the recoil. The title card (apercu.py) uses the rig as it is; for the map this
file writes each gesture as a strip of frames with what it strikes drawn in, so the blow, the
sparks and the rock stay together to the pixel.

Run: python3 gestes.py <mod>                          writes art/gestes/<id>/<gesture>-<k>[-n].png
                                                      and gestes-data.js
     python3 gestes.py <mod> --sheet F <id> <gesture>  writes instead a contact sheet to file F

Pure Python, no dependencies.
"""
import json, math, os, random, sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import pngio  # noqa: E402
from compagnie import CAST, TRADE, Fig, S, draw, hx, night, shade  # noqa: E402

WHITE = (255, 255, 255)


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


# ------------------------------------------------------------------ gestures for the map
# per frame: right arm, tool angle, left arm, lean, crouch, smear from (the tool's angle one frame earlier)
MINE_SWING = [(60, 60, 20, 0, 0, None), (95, 30, 60, 0, 0, None), (140, 12, 120, -1, 0, None),
              (152, 2, 150, -1, 0, None), (156, -6, 152, -1, 0, None), (110, 40, 100, 0, 0, -6),
              (80, 95, 30, 1, 1, 40), (80, 95, 30, 1, 1, None), (78, 88, 30, 1, 0, None),
              (70, 76, 30, 0, 0, None), (62, 65, 22, 0, 0, None), (60, 60, 20, 0, 0, None)]

OX, OY, SW, SH = 10, 8, 84, 56            # a strip frame: the rig's grid sits at (OX, OY) in it
FEET = (OX + GX + 12, OY + GY + 22)        # the figure's feet point (column 12, row 22 of its own grid)
PX = 3                                     # screen px per art px on the map
STONE = [hx(c) for c in ("#b9b3a4", "#a8a294", "#8c867a", "#6c665c", "#57524a")]


def paste(T, F, x0, y0):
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


# gesture name -> (frames, frames per second, frame k of a character); a hero plays the gesture of
# its trade (compagnie.py) once it stands at its work
GESTURES = {"mine": (24, 10, mine)}


def strip(spec, name):
    """Every frame of a gesture, cut to the box they share: frames, box, the foot of what is struck."""
    n, _fps, fn = GESTURES[name]
    frames = [fn(spec, k) for k in range(n)]
    xs = [x for T, _ in frames for y in range(T.h) for x in range(T.w) if T.g[y][x] is not None]
    ys = [y for T, _ in frames for y in range(T.h) for x in range(T.w) if T.g[y][x] is not None]
    return [T for T, _ in frames], (min(xs), min(ys), max(xs), max(ys)), frames[-1][1]


def save(T, box, path, dark=False):
    """Effect pixels (sparks, the smear, a flash) keep their light at night."""
    x0, y0, x1, y1 = box
    px = []
    for y in range(y0, y1 + 1):
        row = []
        for x in range(x0, x1 + 1):
            c = T.g[y][x]
            if c is None:
                cell = (0, 0, 0, 0)
            else:
                if dark and (x, y) not in T.glow:
                    c = night(c)
                cell = (c[0], c[1], c[2], 255)
            row.extend([cell] * S)
        px.extend([row] * S)
    pngio.write(path, px)


def sheet(path, cid, name, z=4, cols=6):
    """A contact sheet of a gesture on grass, to check the motion frame by frame."""
    frames, (x0, y0, x1, y1), _ = strip(CAST[cid], name)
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
        name = TRADE[cid]
        if name not in GESTURES:
            continue
        n, fps, _fn = GESTURES[name]
        frames, box, foot = strip(spec, name)
        d = os.path.join(out, cid)
        os.makedirs(d, exist_ok=True)
        for k, T in enumerate(frames):
            for dark in (False, True):
                save(T, box, os.path.join(d, f"{name}-{k}{'-n' if dark else ''}.png"), dark)
                files += 1
        x0, y0, x1, y1 = box
        data[cid] = {name: {"n": n, "fps": fps, "w": (x1 - x0 + 1) * PX, "h": (y1 - y0 + 1) * PX,
                            "ax": (FEET[0] - x0) * PX, "ay": (FEET[1] + 1 - y0) * PX + 1,
                            "foot": [(foot[0] - FEET[0]) * PX, (foot[1] - FEET[0]) * PX]}}
    with open(os.path.join(mod, "gestes-data.js"), "w") as f:
        f.write("// Generated by tools/gestes.py: the gestures animated frame by frame (art/gestes/<id>/<gesture>-<k>.png).\n")
        f.write("// n frames at fps; w, h the frame on screen, ax, ay its feet point, foot the span of what is struck.\n")
        f.write(f"export const GESTES = {json.dumps(data)};\n")
    print("gestures written:", len(data), "characters,", files, "frames")


if __name__ == "__main__":
    if "--sheet" in sys.argv:
        i = sys.argv.index("--sheet")
        sheet(sys.argv[i + 1], sys.argv[i + 2], sys.argv[i + 3])
    else:
        main(sys.argv[1])
