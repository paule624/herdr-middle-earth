"""Middle-earth: the Fellowship at work on the title card (apercu.py), posed frame by frame by the rig of
gestes.py: Bilbo smoking, Pippin splitting logs, Sam digging and harvesting, Frodo with Sting,
Gandalf's light, Gimli mining, Legolas shooting and Aragorn fighting the orcs that come up the road.
"""
import math

import gestes
from compagnie import CAST, OUTLINE, draw, hx, shade
from gestes import GX, GY, GW, MINE_SWING, OX, OY, WHITE, bow, dither, figure, pick, spade, staff, sword
from gestes import SPADE_DIG as SAM_DIG, SWORD_FIGHT as ARAGORN_FIGHT
from bestiaire import PEOPLE
from toile import LOOP, TAU, arrow_flight, blit, darken, dust, put, sparks, star
from paysage import VEIN


def place(F, cx, feet_y, flip=False, white=False, keep=None):
    blit(F.g, cx - 12 - GX, feet_y - 22 - GY, flip, white, keep)


def tile(T, cx, feet_y):
    """A whole strip frame of a gesture (the figure and what it works on), the figure's feet at cx, feet_y."""
    blit(T.g, cx - 12 - GX - OX, feet_y - 22 - GY - OY)


def at(pt, cx, feet_y, flip=False):
    """A rig point in the world."""
    return cx - 12 - GX + (GW - 1 - pt[0] if flip else pt[0]), feet_y - 22 - GY + pt[1]


def shadow(cx, feet_y, w=6):
    for x in range(cx - w, cx + w + 1):
        darken(x, feet_y + 1, 0.8)
        if abs(x - cx) < w - 2:
            darken(x, feet_y + 2, 0.8)


# ------------------------------------------------------------------ the Fellowship at work
ROAD = 149                 # where feet stand on the road
BILBO, SAM, FRODO, GANDALF, GIMLI, LEGOLAS, ARAGORN = (79, 144), (99, 142), (141, 148), (160, 149), (186, 147), (223, 117), (254, 149)
PIPPIN = (133, 123)        # up on the grass, by the grove
FOE_A, FOE_B = 278, 302    # the foe Aragorn fights, and the next up the road
FOES = ["orque", "uruk", "orque", "gobelin"]

# per frame: right arm, tool angle, lean, crouch, smear from (the tool's angle one frame earlier)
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

    # ---- Pippin splits logs by the hedge: the axe down on the log, its halves falling, a new one set up
    shadow(PIPPIN[0], PIPPIN[1], 5)
    tile(gestes.bois(CAST["pippin"], t)[0], *PIPPIN)

    # ---- Sam in his garden, a dig then a carrot: lift, drive the spade in, lever, toss the earth;
    # bend to the row, pull, hold it up, toss it in the basket
    c = t % 16
    dig = (t // 16) % 2 == 0
    shadow(SAM[0], SAM[1], 5)
    if not dig:
        tile(gestes.cueille(CAST["sam"], c)[0], *SAM)
    else:
        tile(gestes.harvest_ground(CAST["sam"])[0], *SAM)
        a, th, lean, crouch, smear = SAM_DIG[c]
        F, m = figure(CAST["sam"], lean=lean, crouch=crouch, arm=("a", a), arm_l=gestes.sway(lean, crouch), item=spade(th, smear),
                      blink=c in (14, 15))
        place(F, *SAM)
    if dig and 6 <= c <= 10:
        late.append(("sparks", DIG[0], DIG[1], c - 6, 300 + t // 16, dict(n=7, speed=1.6, grav=0.35,
                     cols=("#7a5430", "#5e3e22"), floor=SAM[1])))
    if dig and 10 <= c <= 14:                                    # the clod flies to the heap
        s = (c - 10) / 4
        x = TOSS[0] + (HEAP[0] - TOSS[0]) * s
        y = TOSS[1] + (HEAP[1] - TOSS[1]) * s - 14 * s * (1 - s)
        late += [(round(x), round(y), hx("#684624")), (round(x) + 1, round(y), hx("#7a5430")),
                 (round(x), round(y) - 1, hx("#7a5430"))]
    if dig and c in (14, 15):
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
    a, th, al, lean, crouch, smear = MINE_SWING[c]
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
