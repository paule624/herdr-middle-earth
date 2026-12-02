"""Middle-earth: the gestures of work on the map, each a strip of frames with what it works on drawn in:
mining a block of ore, digging (the clod tossed on a heap), splitting logs on a block, Bilbo at his
book, the scout's long look. The harvest stays in gestes.py, where its tables can be tuned from
outside.
"""
import math, random

from grille import Fig, hx, shade
from pantin import WHITE, axe, figure, pick, spade
from cadre import FEET, MINE_SWING, OX, OY, SH, SPADE_DIG, SW, _on, _pt, _puts, paste
from effets import dust, sparks, star


STONE = [hx(c) for c in ("#b9b3a4", "#a8a294", "#8c867a", "#6c665c", "#57524a")]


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
