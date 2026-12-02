"""Middle-earth: the master strokes of the quest (core/quete.js), one per kind of gear, 20 frames each:
tranche (sword), salve (bow), fracas (axe), foudre (staff), etoiles (elven light), moisson (spade),
anneau (Bilbo).
"""
import math, random

from grille import Fig, hx
from pantin import TAU, WHITE, axe, bow, figure, orb, spade, staff, sword
from cadre import FEET, MINE_SWING, OX, OY, SH, SPADE_DIG, SW, SWORD_FIGHT, _on, _pt, _puts
from effets import dither, dust, sparks, star
from combat import MARK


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
