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

The rig is in pantin.py, the effects in effets.py, the strip frame in cadre.py, the gestures of work
in travaux.py and of a fight in combat.py, the master strokes in coups.py, the light of a new level in
niveau.py. This file holds the harvest (its tables, HARVEST, TOSS and SWING, are read from here when
it plays) and writes the strips.

Pure Python, no dependencies.
"""
import json, os, sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import pngio  # noqa: E402
from compagnie import CAST, Fig, S, draw, hx, night, shade  # noqa: E402
from pantin import (GH, GW, GX, GY, TAU, WHITE, along, axe, bow, dirv, fan, figure, line, orb, pick, spade,  # noqa: E402, F401
                    staff, sword)
from effets import BAYER, arrow_flight, dither, dust, sparks, star  # noqa: E402, F401
from cadre import FEET, MINE_SWING, OX, OY, PX, SH, SPADE_DIG, SW, SWORD_FIGHT, _on, _pt, _puts, paste  # noqa: E402, F401
from travaux import (BARK, BARK_D, HEAP, RING, STONE, WOOD, WOOD_L, beche, bois, ecrit, guet, mine, ore, sway,  # noqa: E402, F401
                     wood_axe)
from combat import BOW_SHOT, MARK, RAISE, baton, cast, chop, epee, hache, lumiere, pelle, tir  # noqa: E402, F401
from coups import (BLOOM, GUARD, POWER, REACH, SKILL, SLASH, VOLLEY, _arrow, _bolt, _gather, _stuck, anneau,  # noqa: E402, F401
                   etoiles, foudre, fracas, moisson, salve, tranche)
from niveau import GOLD, LEVEL_FPS, LEVEL_N, LFEET, LH, LW, PALE, level_up  # noqa: E402, F401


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
