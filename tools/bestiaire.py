#!/usr/bin/env python3
"""Middle-earth: draws everything else that lives on the map in the cast's pixel-art style: the foes
(orc, Uruk-hai, goblin, warg, wraith, cave troll), the training dummy, the villagers (farmer, peasant,
merchant, guard), the animals (hen, cat, stag, fish, sparrow, crow) and the effects (rings, "!" and
"?" signs, camp fire, flames, halo, spark, sealed scroll, "z").

Run: python3 bestiaire.py <mod folder>
Writes art/bestiaire/<creature>/<pose>[-g][-n].png (files face left; "-g" faces right; "-n" night),
art/effets/<effect>.png, and bestiaire-data.js (each pose's size and feet anchor, in logical px).
One art pixel = 6 device px = 3 logical px, as for the heroes and the ground.

The hand-drawn creatures are in betes.py.
"""
import json, os, sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from compagnie import Fig, hx, shade, draw, save  # noqa: E402
from gestes import GX, figure, sword  # noqa: E402
from betes import DRAWN, cerf, chat, corbeau, mannequin, moineau, poisson, poule, troll, warg  # noqa: E402, F401

K = 3   # logical px per art pixel


# ------------------------------------------------------------------ foes and villagers built like the heroes
FOE = dict(foe=True, tint=True)
PEOPLE = {
    "orque": dict(body="human", skin="#6f8a4a", hair=("short", "#1a1a1a"), ears=True, eyes="#ff4a1a", fangs=True,
                  tunic="#4a3a2e", cloak=("#2e2a26", False), pants="#2e2a26", boots="#1e1a16", belt="#5a3a22",
                  item=("sword", "#8a8a8e", "#3a2a1e"), **FOE),
    "uruk": dict(body="human", skin="#5e5246", hair=("short", "#141414"), hat=("helm", "#2e2e34"), eyes="#ffb02a", fangs=True,
                 handprint=True, tunic="#26262a", cloak=None, pants="#1e1e22", boots="#141416", belt="#3a2a1e",
                 item=("sword", "#a8a8b0", "#2a2a2a"), shield="#2a2a2e", **FOE),
    "gobelin": dict(body="hobbit", skin="#8a9a6a", ears=True, eyes="#f2d040", fangs=True, tunic="#5a4a3a", cloak=None,
                    pants="#3a3026", belt="#4a3020", item=("sword", "#9a9aa0", "#3a2a1e"), **FOE),
    "spectre": dict(body="robe", skin="#2a2a30", hair=None, hat=("wraith", "#18181e"), robe="#1c1c22",
                    item=("sword", "#d8dce4", "#3a3a40"), **FOE),
    "fermier": dict(body="human", skin="hale", hair=("short", "#7a5a3a"), beard=("stubble", "#5a4030"), hat=("straw", "#d8b860"),
                    tunic="#8a9a5a", cloak=None, pants="#5a4a3a", boots="#3a2a1e", belt="#5a3a22", item=("fork", "#7a5230")),
    "paysanne": dict(body="gown", skin="clair", hair=("long", "#8a5a2a"), robe="#a85a3a", trim="#e8e0c8", item=("basket", "#9a6a3a")),
    "marchand": dict(body="human", skin="hale", hair=("short", "#3a2a1a"), beard=("short", "#3a2a1a"), tunic="#7a3a5a",
                     cloak=("#5a2a40", False), pants="#3a2a22", boots="#2a1e16", belt="#d4a017", item=("purse",)),
    "garde": dict(body="human", skin="hale", hair=("short", "#3a2a1a"), hat=("helm", "#9aa0aa"), tunic="#3a4a6a",
                  cloak=("#2a3448", False), pants="#2a2e3a", boots="#1e1e26", belt="#6b4a2a", item=("spear", "#6b4a2a")),
}
# which hero pose makes each creature pose
POSE_OF = {
    "orque": {"pret": "still", "attaque": "work-b", "touche": "blocked"},
    "uruk": {"pret": "still", "attaque": "work-b", "touche": "blocked"},
    "gobelin": {"pret": "still", "attaque": "work-b", "touche": "blocked"},
    "spectre": {"pret": "still", "attaque": "work-b", "touche": "blocked"},
    "fermier": {"debout": "still", "pas": "walk-a"},
    "paysanne": {"debout": "still", "pas": "walk-a"},
    "marchand": {"debout": "still", "pas": "walk-a"},
    "garde": {"debout": "still", "pas": "walk-a"},
}


# a foe's blade, posed with the heroes' rig (gestes.py) so that it is whole at any angle:
# hero pose, sword arm, blade angle, lean
FOE_POSE = {"pret": ("still", 75, 15, 0), "attaque": ("still", 100, 78, 1), "touche": ("blocked", 50, 60, -1)}


def armed(spec, pose):
    """A sword-bearing foe facing right; returns its grid and the column its feet stand at."""
    hero_pose, a, th, lean = FOE_POSE[pose]
    blade, hilt = spec["item"][1:3]
    F, _ = figure(spec, pose=hero_pose, lean=lean, arm=("a", a), item=sword(th, blade, hilt, n=6 if spec["body"] == "hobbit" else 8))
    return F.g, GX + 12


# ------------------------------------------------------------------ effects
def effects():
    E = {}
    def ring(col, fill=None):
        f = Fig(20, 11)
        for y in range(11):
            for x in range(20):
                d = ((x - 9.5) / 9.5) ** 2 + ((y - 5) / 5) ** 2
                if 0.62 <= d <= 1.0:
                    f.px(x, y, hx(col), glow=True)
                elif fill and d < 0.62:
                    f.px(x, y, hx(fill), glow=True)
        return f.g
    E["ring-selected"] = ring("#f2c25a")
    E["ring-blocked"] = ring("#e0462c", "#e0462c33" if False else None)
    E["ring-done"] = ring("#f2c25a")
    f = Fig(8, 13)                                       # "!": a red sign on a little post
    f.rect(1, 0, 6, 8, hx("#c8341e")); f.rect(3, 1, 4, 5, hx("#fff4d8")); f.rect(3, 7, 4, 7, hx("#fff4d8"))
    f.rect(3, 9, 4, 12, hx("#6b4a2a")); f.outline(); E["m-blocked"] = f.g
    f = Fig(9, 13)                                       # "?": gold
    q = hx("#f2c25a")
    for (x, y) in ((2, 1), (3, 0), (4, 0), (5, 0), (6, 1), (6, 2), (6, 3), (5, 4), (4, 5), (4, 6), (4, 7), (4, 10), (4, 11)):
        f.rect(x, y, x, y, q); f.px(x + 1, y, q)
    f.outline(); E["m-done"] = f.g
    f = Fig(18, 10)                                      # the camp fire: stones and logs
    for x in range(0, 18, 3):
        f.rect(x, 7, x + 1, 8, hx("#8a857c"))
    f.rect(3, 6, 14, 6, hx("#6b4a2a")); f.rect(5, 5, 12, 5, hx("#7a5430"))
    f.outline(); E["feu-camp"] = f.g
    for name, rows in (("flamme-a", [(3, 0), (2, 1), (3, 1), (4, 1), (1, 2), (2, 2), (3, 2), (4, 2), (5, 2), (1, 3), (2, 3), (3, 3), (4, 3), (5, 3), (1, 4), (2, 4), (3, 4), (4, 4), (5, 4), (2, 5), (3, 5), (4, 5)]),
                       ("flamme-b", [(2, 0), (2, 1), (3, 1), (4, 1), (1, 2), (2, 2), (3, 2), (4, 2), (5, 2), (1, 3), (2, 3), (3, 3), (4, 3), (5, 3), (1, 4), (2, 4), (3, 4), (4, 4), (5, 4), (2, 5), (3, 5), (4, 5)])):
        f = Fig(7, 7)
        for (x, y) in rows:
            f.px(x, y, hx("#e8742a") if y < 3 or x in (1, 5) else hx("#f6c24a"), glow=True)
        E[name] = f.g
    f = Fig(22, 12)                                      # the meditation halo
    for y in range(12):
        for x in range(22):
            d = ((x - 10.5) / 10.5) ** 2 + ((y - 5.5) / 5.5) ** 2
            if 0.7 <= d <= 1.0:
                f.px(x, y, hx("#c9a7ff"), glow=True)
    E["halo"] = f.g
    f = Fig(5, 5)
    for (x, y) in ((2, 0), (2, 1), (0, 2), (1, 2), (2, 2), (3, 2), (4, 2), (2, 3), (2, 4)):
        f.px(x, y, hx("#fff2b8"), glow=True)
    E["etincelle"] = f.g
    f = Fig(8, 8)                                        # a scroll with a red wax seal
    f.rect(1, 1, 6, 6, hx("#f2e6c4")); f.rect(0, 1, 0, 6, hx("#d8c8a0")); f.rect(7, 1, 7, 6, hx("#d8c8a0"))
    f.rect(3, 3, 4, 4, hx("#b8312a")); f.outline(); E["sceau"] = f.g
    f = Fig(5, 5)
    for (x, y) in ((0, 0), (1, 0), (2, 0), (3, 0), (4, 0), (3, 1), (2, 2), (1, 3), (0, 4), (1, 4), (2, 4), (3, 4), (4, 4)):
        f.px(x, y, hx("#e8e8f2"), glow=True)
    E["z"] = f.g
    # the quest (quete.js): a rank's badge by the name and its ring at the feet
    chevron = ((0, 2), (1, 1), (2, 0), (3, 1), (4, 2), (0, 3), (1, 2), (2, 1), (3, 2), (4, 3))
    f = Fig(7, 6)
    for (x, y) in chevron:
        f.px(x + 1, y + 1, hx("#c8843c") if y < 3 else hx("#96602a"))
    f.outline(); E["rang-1"] = f.g
    f = Fig(7, 9)
    for dy in (0, 3):
        for (x, y) in chevron:
            f.px(x + 1, y + 1 + dy, hx("#e4eaf2") if y < 3 else hx("#9aa4b4"))
    f.outline(); E["rang-2"] = f.g
    f = Fig(9, 9)                                        # a star
    for (x, y) in ((4, 1), (4, 2), (3, 3), (4, 3), (5, 3), (1, 4), (2, 4), (3, 4), (4, 4), (5, 4), (6, 4), (7, 4), (2, 5), (3, 5), (4, 5), (5, 5), (6, 5),
                   (3, 6), (5, 6), (2, 7), (6, 7), (3, 6), (4, 6)):
        f.px(x, y, hx("#fff2b8") if (x, y) in ((4, 3), (4, 4), (3, 4)) else hx("#f2c25a") if y < 6 else hx("#c8922e"), glow=True)
    f.outline(); E["rang-3"] = f.g
    for k, (col, inner) in enumerate((("#c8843c", None), ("#dfe6f0", None), ("#f2c25a", "#fff2b8")), 1):
        f = Fig(16, 8)
        for y in range(8):
            for x in range(16):
                d = ((x - 7.5) / 8) ** 2 + ((y - 3.5) / 4) ** 2
                if 0.55 <= d <= 1.0:
                    f.px(x, y, hx(col), glow=True)
                elif inner and 0.22 <= d <= 0.36:
                    f.px(x, y, hx(inner), glow=True)
        E[f"aura-{k}"] = f.g
    # the light on a ranked hero's gear (quete.js): it rides the weapon's point through its gesture
    for k, (r, core, mid, rim) in enumerate(((2, "#ffffff", "#cfeaff", "#8fd0ff"), (3, "#ffffff", "#ffe9a8", "#f2c25a"), (4, "#ffffff", "#fff2b8", "#ffb347")), 1):
        n = 2 * r + 1
        f = Fig(n, n)
        for i in range(-r, r + 1):
            col = hx(core) if abs(i) <= 1 and k > 1 or i == 0 else hx(mid) if abs(i) < r else hx(rim)
            f.px(r + i, r, col, glow=True)
            f.px(r, r + i, col, glow=True)
        if k > 1:                                                # the diagonals of a fuller star
            for i in (-1, 1):
                for j in (-1, 1):
                    f.px(r + i, r + j, hx(mid), glow=True)
                    if k > 2:
                        f.px(r + 2 * i, r + 2 * j, hx(rim), glow=True)
        E[f"enchant-{k}"] = f.g
    return E


# ------------------------------------------------------------------ output
def crop(grid):
    """Trims empty rows and columns (keeps the feet at the bottom); returns grid, (left, top)."""
    rows = [y for y, r in enumerate(grid) if any(c is not None for c in r)]
    cols = [x for x in range(len(grid[0])) if any(r[x] is not None for r in grid)]
    if not rows:
        return grid, (0, 0)
    y0, y1, x0, x1 = rows[0], rows[-1], cols[0], cols[-1]
    return [r[x0:x1 + 1] for r in grid[y0:y1 + 1]], (x0, y0)


def mirror(grid):
    return [r[::-1] for r in grid]


def main(mod):
    out = os.path.join(mod, "art", "bestiaire")
    fx = os.path.join(mod, "art", "effets")
    os.makedirs(fx, exist_ok=True)
    data = {}
    def write(sp, pose, grid, faces_right, feet=None):
        d = os.path.join(out, sp)
        os.makedirs(d, exist_ok=True)
        g, (x0, _y0) = crop(grid)
        if feet is not None:                            # keep the feet in the middle whatever the blade does,
            e, w = feet - x0, len(g[0])                 # so that the body stays put from pose to pose
            half = max(e, w - e)
            g = [[None] * (half - e) + r + [None] * (half - (w - e)) for r in g]
        left = mirror(g) if faces_right else g          # base files face left
        for m in (False, True):
            for n in (False, True):
                save(mirror(left) if m else left, os.path.join(d, f"{pose}{'-g' if m else ''}{'-n' if n else ''}.png"), False, n)
        h, w = len(g), len(g[0])
        data.setdefault(sp, {})[pose] = {"w": w * K, "h": h * K, "ax": w * K // 2, "ay": h * K - 2}
    for sp, spec in PEOPLE.items():
        for pose, hero_pose in POSE_OF[sp].items():
            if spec.get("foe") and spec["item"][0] == "sword":
                grid, feet = armed(spec, pose)
                write(sp, pose, grid, True, feet)
            else:
                write(sp, pose, draw(spec, hero_pose), faces_right=True)    # their weapons strike right: turn them left
    for sp, (fn, poses) in DRAWN.items():
        for pose in poses:
            write(sp, pose, fn(pose), faces_right=False)
    for name, grid in effects().items():
        g, _ = crop(grid)
        save(g, os.path.join(fx, f"{name}.png"))
        data.setdefault("_effets", {})[name] = {"w": len(g[0]) * K, "h": len(g) * K}
    with open(os.path.join(mod, "data", "bestiaire-data.js"), "w") as f:
        f.write("// Generated by tools/bestiaire.py: each creature pose's size and feet anchor (logical px);\n")
        f.write("// files face left, \"-g\" right, \"-n\" night. _effets: the effects' sizes.\n")
        f.write(f"export const CREATURES = {json.dumps(data)};\n")
    print("bestiary written:", len(data) - 1, "creatures,", len(data["_effets"]), "effects")


if __name__ == "__main__":
    main(sys.argv[1])
