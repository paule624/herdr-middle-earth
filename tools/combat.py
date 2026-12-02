"""Middle-earth: the gestures of the gear in a fight, each a loop on the map: the axe's and the spade's
blow from over the head, sword work (cut, parry, cut), an archer's shot, and the light raised by a
wizard's staff or an elf's hand (also their gesture at the palantir).
"""
import math

from grille import hx
from pantin import TAU, WHITE, along, axe, bow, dirv, figure, orb, spade, staff, sword
from cadre import FEET, MINE_SWING, SWORD_FIGHT, _on, _pt, _puts
from effets import dither, dust, sparks, star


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
