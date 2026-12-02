"""Middle-earth: the rig that poses the cast frame by frame (gestes.py, apercu.py).

A figure of compagnie.py is drawn without its arms, then given new ones at any angle, with what its
right hand holds drawn at an angle too: the sword, the pick, the spade, the staff, the bow, the axe, the
elves' light. A fast swing leaves a smear behind the blade.
"""
import math

from grille import Fig, hx, shade
from dessin import draw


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
