#!/usr/bin/env python3
"""Middle-earth: draws the Fellowship, an original chibi pixel-art cast (24 x 24, front-facing),
one figure per character built from parts (body, hair, beard, headgear, cloak, item), with simple
two-frame animations. Every pose is saved at 6 device px per art pixel (shown at 72 x 72 logical px,
3 px per art pixel like the map), plus a mirrored copy ("-g") and a night copy ("-n").

Run: python3 compagnie.py <mod folder>   (writes art/compagnie/<id>/<pose>[-g][-n].png and
compagnie-data.js)
Poses: still, walk-a, walk-b, work-a, work-b, idle-a, idle-b, blocked, done.
"""
import json, os, sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import pngio  # noqa: E402

N = 24
S = 6
OUTLINE = (34, 24, 18)


def hx(c):
    c = c.lstrip("#")
    return (int(c[0:2], 16), int(c[2:4], 16), int(c[4:6], 16))


def shade(c, k):
    return tuple(max(0, min(255, int(v * k))) for v in c)


class Fig:
    def __init__(self, w=N, h=N):
        self.w, self.h = w, h
        self.g = [[None] * w for _ in range(h)]
        self.glow = set()                  # effect pixels: not outlined

    def px(self, x, y, c, glow=False):
        if 0 <= x < self.w and 0 <= y < self.h and c is not None:
            self.g[y][x] = c
            if glow:
                self.glow.add((x, y))
            else:
                self.glow.discard((x, y))

    def rect(self, x0, y0, x1, y1, c):
        for y in range(y0, y1 + 1):
            for x in range(x0, x1 + 1):
                self.px(x, y, c)

    def outline(self):
        add = []
        for y in range(self.h):
            for x in range(self.w):
                if self.g[y][x] is not None:
                    continue
                for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                    xx, yy = x + dx, y + dy
                    if 0 <= xx < self.w and 0 <= yy < self.h and self.g[yy][xx] is not None and (xx, yy) not in self.glow:
                        add.append((x, y))
                        break
        for x, y in add:
            self.g[y][x] = OUTLINE


# ------------------------------------------------------------------ the cast
SKIN = {"clair": "#f3cfa6", "hale": "#d9a477", "pale": "#f6e2cf"}
C = lambda **k: {key: hx(v) for key, v in k.items()}   # noqa: E731

CAST = {
    "gandalf": dict(body="robe", skin="clair", hair=("long", "#d9d9dc"), beard=("wizard", "#e8e8ea"), hat=("wizard", "#8a8d96"),
                    robe="#8a8d96", item=("staff", "#7a5230", "#e8f4ff"), pipe=True),
    "aragorn": dict(body="human", skin="hale", hair=("shoulder", "#3a281c"), beard=("stubble", "#5a4030"), tunic="#4a3a2c",
                    cloak=("#3f4a3a", False), pants="#3a3028", boots="#2a1e16", belt="#6b4a2a", item=("sword", "#c8ccd4", "#6b4a2a")),
    "legolas": dict(body="human", girth=-1, skin="pale", hair=("long", "#ecd27a"), ears=True, tunic="#5f8a3e", cloak=("#4a6a32", False),
                    pants="#5a4a32", boots="#4a3a26", belt="#6b4a2a", item=("bow", "#8a5a2e")),
    "gimli": dict(body="dwarf", skin="hale", hair=("short", "#b8481e"), beard=("dwarf", "#c4512a"), hat=("helm", "#9a9aa2"),
                  tunic="#7a7a84", cloak=None, pants="#5a4030", boots="#3a2a1c", belt="#6b4a2a", item=("axe", "#b8bcc4", "#6b4a2a")),
    "frodon": dict(body="hobbit", girth=-1, skin="clair", hair=("curly", "#3e2818"), tunic="#ece4cc", vest="#6a8a4a", cloak=("#5f7a48", True),
                   pants="#6b5235", belt="#5a4030", item=("sword", "#dfe8f4", "#6b4a2a"), ring=True),
    "sam": dict(body="hobbit", girth=1, skin="hale", hair=("curly", "#a8743a"), tunic="#ece4cc", vest="#b0602a", cloak=None,
                pants="#6b5235", belt="#5a4030", item=("spade", "#9a9aa2", "#7a5230"), pack=True),
    "boromir": dict(body="human", girth=1, skin="hale", hair=("shoulder", "#7a4a24"), beard=("short", "#7a4a24"), tunic="#8a2a24",
                    cloak=("#4a3424", False), pants="#3a2a22", boots="#2a1e16", belt="#6b4a2a", item=("sword", "#c8ccd4", "#6b4a2a"),
                    shield="#7a2a24", horn=True),
    "merry": dict(body="hobbit", skin="clair", hair=("curly", "#7a4a22"), tunic="#ece4cc", vest="#c9a03a", cloak=("#5a6a3a", False),
                  pants="#6b5235", belt="#5a4030", item=("sword", "#dfe8f4", "#6b4a2a")),
    "pippin": dict(body="hobbit", tall=-1, girth=-1, skin="clair", hair=("curly", "#b88a4a"), tunic="#ece4cc", vest="#2e2e36", cloak=("#26262c", False),
                   pants="#3a3a42", belt="#5a4030", item=("sword", "#dfe8f4", "#6b4a2a"), tree=True),
    "galadriel": dict(body="gown", girth=-1, skin="pale", hair=("waist", "#f2d27a"), ears=True, robe="#f2f0ea", circlet="#e8eef8",
                      item=("light",)),
    "elrond": dict(body="robe", skin="clair", hair=("long", "#2a1e18"), ears=True, robe="#7a2a3a", circlet="#d4a017",
                   item=("light",)),
    "arwen": dict(body="gown", skin="pale", hair=("waist", "#241a16"), ears=True, robe="#4a5a8a", circlet="#dfe8f4",
                  item=("light",)),
    "bilbon": dict(body="hobbit", girth=1, skin="clair", hair=("curly", "#b8b0a4"), tunic="#ece4cc", vest="#a8302a", cloak=None,
                   pants="#6b5235", belt="#5a4030", item=("book", "#7a3a22"), pipe=True),
    "eowyn": dict(body="gown", girth=-1, skin="clair", hair=("waist", "#ecd27a"), robe="#e8e4d8", trim="#4a7a3a",
                  item=("sword", "#c8ccd4", "#6b4a2a"), shield="#3f6a3a"),
    "faramir": dict(body="human", skin="hale", hair=("short", "#6a4a2a"), beard=("stubble", "#7a5a3a"), tunic="#3f5a2e",
                    cloak=("#4a6a3a", True), pants="#3a3028", boots="#2a1e16", belt="#6b4a2a", item=("bow", "#7a5230")),
    "theoden": dict(body="human", skin="hale", hair=("shoulder", "#bdb8ae"), beard=("short", "#cfcac0"), tunic="#3a5a2a",
                    cloak=("#8a6a2a", False), pants="#3a3028", boots="#2a1e16", belt="#6b4a2a", circlet="#d4a017",
                    item=("sword", "#d0d4dc", "#d4a017")),
    "thorin": dict(body="dwarf", skin="hale", hair=("shoulder", "#1e1a1a"), beard=("dwarf-short", "#2a2424"), tunic="#2e4a7a",
                   cloak=("#2a3a5a", False), pants="#3a2a22", boots="#2a1e16", belt="#6b4a2a", item=("axe", "#c8ccd4", "#3a2a22")),
    "saroumane": dict(body="robe", skin="pale", hair=("long", "#f0f0f2"), beard=("wizard", "#f4f4f6"), robe="#ececf0",
                      item=("staff", "#2a2a30", "#ffffff")),
    "radagast": dict(body="robe", skin="hale", hair=("long", "#8a7a6a"), beard=("wizard", "#a89a8a"), hat=("wizard", "#6a4e2e"),
                     robe="#6a4e2e", item=("staff", "#5a3a20", "#a8e07a"), bird=True),
    "eomer": dict(body="human", skin="hale", hair=("shoulder", "#b8843a"), beard=("short", "#9a6a2a"), tunic="#4a6a3a",
                  cloak=("#3a4a2a", False), pants="#3a3028", boots="#2a1e16", belt="#6b4a2a", hat=("helmet", "#b8bcc4"),
                  item=("sword", "#c8ccd4", "#6b4a2a")),
    "haldir": dict(body="human", skin="pale", hair=("long", "#e2d6b0"), ears=True, tunic="#7a8478", cloak=("#8a948a", False),
                   pants="#5a5a52", boots="#3a3a32", belt="#6b4a2a", item=("bow", "#8a6a3a")),
    "balin": dict(body="dwarf", skin="hale", hair=("short", "#e6e6e8"), beard=("dwarf", "#f0f0f2"), hat=("hood", "#8a2a24"),
                  tunic="#8a2a24", cloak=None, pants="#5a4030", boots="#3a2a1c", belt="#6b4a2a", item=("axe", "#b8bcc4", "#6b4a2a")),
    "glorfindel": dict(body="human", skin="pale", hair=("long", "#f4d860"), ears=True, tunic="#f0ece0", cloak=("#e0c870", False),
                       pants="#d8d0c0", boots="#a89870", belt="#d4a017", item=("sword", "#f0f4fa", "#d4a017")),
    "celeborn": dict(body="robe", skin="pale", hair=("long", "#e4e8ee"), ears=True, robe="#9aa2b0", circlet="#e8eef8",
                     item=("light",)),
}


# ------------------------------------------------------------------ the parts
def draw(spec, pose, rig=None):
    """One figure in one pose, as a grid. `rig` (used by tools/apercu.py to animate a figure frame by
    frame) may ask to leave an arm out ("no_arm_r", "no_arm_l"), to close the eyes ("blink") and to
    skip the outline ("raw"); it gets back the Fig ("fig") and the figure's measures ("info")."""
    rig = rig if rig is not None else {}
    f = Fig()
    body = spec["body"]
    skin = hx(SKIN.get(spec["skin"], spec["skin"]))
    skin2 = shade(skin, 0.82)
    small = body == "hobbit"
    wide = body == "dwarf"
    # vertical layout per body: head top, head bottom, body top, feet row
    tall = spec.get("tall", 0)                  # a build of its own: rows taller (+) or shorter (-) than its people
    short = min(0, tall)                        # a shorter one has a shorter chest and shorter arms
    ht = {"human": 4, "robe": 4, "gown": 4, "hobbit": 7, "dwarf": 6}[body] - tall
    hb = ht + 7
    feet = 22
    bob = 1 if pose in ("walk-b", "idle-b") else 0
    ht += bob
    hb += bob
    x0, x1 = (7, 16) if wide else (8, 15)      # head span
    bx0, bx1 = (6, 17) if wide else (8, 15)    # body span
    lx, rx = (bx0 + 1, bx1 - 2) if not wide else (bx0 + 2, bx1 - 3)     # the legs stand where its people's do
    girth = spec.get("girth", 0)               # and stouter (+) or slimmer (-) by a column a side
    bx0, bx1 = bx0 - girth, bx1 + girth
    bt = hb + 1
    item = spec.get("item", (None,))
    kind = item[0]

    # ---- behind: cloak, long hair, pack, shield on the back
    cloak = spec.get("cloak")
    if cloak:
        cc = hx(cloak[0])
        f.rect(bx0 - 1, bt, bx1 + 1, feet - (2 if small else 1), cc)
        f.rect(bx0 - 1, bt, bx0 - 1, feet - 2, shade(cc, 0.8))
        f.rect(bx1 + 1, bt, bx1 + 1, feet - 2, shade(cc, 0.8))
    hair = spec.get("hair")
    hcol = hx(hair[1]) if hair else None
    if hair and hair[0] in ("long", "waist"):
        bottom = {"long": bt + 4, "waist": bt + 7}[hair[0]]
        f.rect(x0 - 1, ht + 2, x1 + 1, bt - 1, shade(hcol, 0.86))
        f.rect(max(x0, bx0) - 1, bt, min(x1, bx1) + 1, bottom, shade(hcol, 0.86))    # no wider than the back it falls on
    if spec.get("pack"):
        f.rect(bx1, bt, bx1 + 2, bt + 4, hx("#7a5a3a"))
        f.rect(bx1 + 1, bt - 1, bx1 + 3, bt + 1, hx("#3a3a3e"))          # Sam's pan on the pack
    if kind == "staff" and pose not in ("work-a", "work-b", "blocked"):
        _staff(f, item, 18, 2 + bob, feet, glow=False)

    # ---- body
    if body in ("robe", "gown"):
        rc = hx(spec["robe"])
        for y in range(bt, feet + 1):
            spread = (y - bt) // 4
            f.rect(bx0 - spread, y, bx1 + spread, y, rc)
            f.px(bx1 + spread, y, shade(rc, 0.8))
        f.rect(11, bt, 12, feet, shade(rc, 0.9))
        if spec.get("trim"):
            f.rect(bx0 - 2, feet, bx1 + 2, feet, hx(spec["trim"]))
        if body == "robe":
            f.rect(bx0, bt + 4, bx1, bt + 4, shade(rc, 0.7))             # a cord belt
    else:
        tc = hx(spec["tunic"])
        f.rect(bx0, bt, bx1, feet - 4 if not small else feet - 3, tc)
        if spec.get("vest"):
            vc = hx(spec["vest"])
            vw = 2 + min(0, girth)                                       # a slim one's vest still shows the shirt
            f.rect(bx0, bt, bx0 + vw, feet - 3, vc)
            f.rect(bx1 - vw, bt, bx1, feet - 3, vc)
            f.px(bx0 + vw + 1, bt + 2, hx("#d4a017"))
        belt_y = feet - 5 if not small else feet - 4
        f.rect(bx0, belt_y, bx1, belt_y, hx(spec["belt"]))
        f.px((bx0 + bx1) // 2, belt_y, hx("#d4a017"))
        # legs: walking lifts one foot
        pc = hx(spec["pants"])
        lift_l = 1 if pose == "walk-a" else 0
        lift_r = 1 if pose == "walk-b" else 0
        top = belt_y + 1
        f.rect(lx, top, lx + 1, feet - 1 - lift_l, pc)
        f.rect(rx, top, rx + 1, feet - 1 - lift_r, pc)
        if small:   # bare hobbit feet, wide and hairy
            f.rect(lx - 1, feet - lift_l, lx + 1, feet - lift_l, skin)
            f.rect(rx, feet - lift_r, rx + 2, feet - lift_r, skin)
            fur = hx(hair[1]) if hair else skin2
            f.px(lx, feet - 1 - lift_l, fur)
            f.px(rx + 1, feet - 1 - lift_r, fur)
        else:
            bc = hx(spec["boots"])
            f.rect(lx, feet - 1 - lift_l, lx + 1, feet - lift_l, bc)
            f.rect(rx, feet - 1 - lift_r, rx + 1, feet - lift_r, bc)
        if spec.get("horn"):
            f.rect(bx0 + 1, belt_y + 1, bx0 + 2, belt_y + 1, hx("#efe6d0"))
        if spec.get("tree"):   # a white tree on black livery
            ty = bt + 2 + short
            f.px(12, ty, hx("#f2f2f2")); f.px(11, ty - 1, hx("#f2f2f2")); f.px(13, ty - 1, hx("#f2f2f2"))

    # ---- arms (pose decides where the hands are)
    sleeve = hx(spec.get("tunic") or spec.get("robe"))
    if spec.get("cloak") and body not in ("robe", "gown"):
        sleeve = hx(spec["cloak"][0])
    if body in ("robe", "gown"):
        sleeve = shade(sleeve, 0.78)     # darker sleeves, so a robe's gestures show
    ax_l, ax_r = (bx0 - 2, bx0 - 1), (bx1 + 1, bx1 + 2)
    swing = {"walk-a": (1, -1), "walk-b": (-1, 1)}.get(pose, (0, 0))
    up_l = pose == "blocked"
    up_r = pose in ("blocked", "done") or (pose == "work-a" and kind in ("sword", "axe", "staff", "spade", "light"))
    hand_y = bt + 4 + short

    def arm(xs, up, dy, side):
        if up:
            f.rect(xs[0], bt - 3, xs[1], bt + 1, sleeve)
            f.rect(xs[0], bt - 4, xs[1], bt - 4, skin)
            return (xs[0] if side < 0 else xs[1], bt - 4)
        f.rect(xs[0], bt, xs[1], hand_y - 1 + dy, sleeve)
        f.rect(xs[0], hand_y + dy, xs[1], hand_y + dy, skin)
        return (xs[0] if side < 0 else xs[1], hand_y + dy)
    hl = (ax_l[0], hand_y) if rig.get("no_arm_l") else arm(ax_l, up_l, swing[0], -1)
    hr = (ax_r[1], hand_y) if rig.get("no_arm_r") else arm(ax_r, up_r, swing[1], 1)

    if spec.get("shield"):
        sc = hx(spec["shield"])
        sx = hl[0] - 2
        f.rect(sx, bt + 1, sx + 2, bt + 5, sc)
        f.px(sx + 1, bt + 3, hx("#d4a017"))

    # ---- head
    f.rect(x0, ht, x1, hb, skin)
    f.rect(x0, hb, x1, hb, skin2)
    ey = ht + 4
    closed = pose in ("idle-a", "idle-b") or bool(rig.get("blink"))
    if closed:
        for x in (x0 + 2, x0 + 3, x1 - 3, x1 - 2):
            f.px(x, ey, hx("#3a2418"))
    else:
        eye = hx(spec.get("eyes", "#1e1410"))
        f.px(x0 + 2, ey, eye, glow="eyes" in spec); f.px(x1 - 2, ey, eye, glow="eyes" in spec)
        f.px(x0 + 2, ey - 1, hx("#fefefe")) if False else None
    if not spec.get("foe"):
        f.px(x0 + 1, ey + 1, hx("#f0a090")); f.px(x1 - 1, ey + 1, hx("#f0a090"))   # blush
    if spec.get("fangs"):
        f.px(x0 + 3, ey + 2, hx("#f4f0e0")); f.px(x1 - 3, ey + 2, hx("#f4f0e0"))
    if spec.get("handprint"):   # the White Hand
        for (dx, dy) in ((0, 0), (1, -1), (2, -1), (3, -1), (1, 0), (2, 0), (3, 0), (2, 1)):
            f.px(x0 + 3 + dx, ey - 2 + dy, hx("#f2f2f2"))
    if spec.get("ears"):
        f.px(x0 - 1, ey - 1, skin); f.px(x0 - 2, ey - 2, skin)
        f.px(x1 + 1, ey - 1, skin); f.px(x1 + 2, ey - 2, skin)
    if pose == "done":
        f.px(x0 + 3, ey + 2, hx("#8a3a2a")); f.px(x1 - 3, ey + 2, hx("#8a3a2a"))   # a smile
        f.px(x0 + 4, ey + 3, hx("#8a3a2a")); f.px(x1 - 4, ey + 3, hx("#8a3a2a"))
    if pose == "blocked":
        f.rect(x0 + 4, ey + 2, x1 - 4, ey + 3, hx("#5a2418"))                  # an open mouth

    # ---- hair (front)
    if hair:
        st = hair[0]
        f.rect(x0, ht - 1, x1, ht + 1, hcol)
        f.rect(x0 + 1, ht - 2, x1 - 1, ht - 2, hcol)
        f.px(x0 + 3, ht, shade(hcol, 1.18)); f.px(x0 + 4, ht - 1, shade(hcol, 1.18))
        if st == "short":
            f.px(x0, ht + 2, hcol); f.px(x1, ht + 2, hcol)
        elif st == "curly":
            for x in range(x0 - 1, x1 + 2, 2):
                f.px(x, ht - 2 + (x % 3 == 0), hcol)
            f.rect(x0 - 1, ht, x0, ht + 3, hcol); f.rect(x1, ht, x1 + 1, ht + 3, hcol)
            f.px(x0 + 2, ht + 2, hcol); f.px(x1 - 3, ht + 2, hcol)
        elif st == "shoulder":
            f.rect(x0 - 1, ht, x0, hb + 2, hcol); f.rect(x1, ht, x1 + 1, hb + 2, hcol)
            f.px(x0 + 2, ht + 2, hcol)
        elif st in ("long", "waist"):
            f.rect(x0 - 1, ht, x0, hb + 1, hcol); f.rect(x1, ht, x1 + 1, hb + 1, hcol)
            f.rect(x0 + 1, ht + 2, x0 + 2, ht + 2, hcol)
    if spec.get("circlet"):
        f.rect(x0, ht + 1, x1, ht + 1, hx(spec["circlet"]))
        f.px(12, ht + 1, hx("#9fd8ff"))

    # ---- beard
    beard = spec.get("beard")
    if beard:
        st, bc = beard[0], hx(beard[1])
        if st == "stubble":
            for x in range(x0 + 1, x1):
                if x % 2 == 0:
                    f.px(x, hb - 1, shade(skin, 0.72))
            f.rect(x0, hb - 2, x0, hb, shade(skin, 0.72)); f.rect(x1, hb - 2, x1, hb, shade(skin, 0.72))
        elif st == "short":
            f.rect(x0, ey + 2, x1, hb + 1, bc)
            f.rect(x0 + 1, hb + 2, x1 - 1, hb + 2, bc)
            f.rect(x0 + 4, ey + 2, x1 - 4, ey + 2, hx("#7a3a2a"))
        elif st == "wizard":
            f.rect(x0 + 1, ey + 2, x1 - 1, hb + 1, bc)
            for i, y in enumerate(range(hb + 2, min(feet - 3, hb + 9))):
                f.rect(x0 + 2 + i // 3, y, x1 - 2 - i // 3, y, bc)
            f.rect(x0 + 1, ey + 1, x0 + 3, ey + 1, bc); f.rect(x1 - 3, ey + 1, x1 - 1, ey + 1, bc)   # moustache
        elif st in ("dwarf", "dwarf-short"):
            low = hb + (7 if st == "dwarf" else 4)
            f.rect(x0, ey + 1, x1, hb + 1, bc)
            f.rect(x0 + 1, hb + 2, x1 - 1, low - 2, bc)
            f.rect(x0 + 2, low - 1, x0 + 3, low, bc); f.rect(x1 - 3, low - 1, x1 - 2, low, bc)   # two braids
            f.px(x0 + 2, low - 2, hx("#d4a017")); f.px(x1 - 2, low - 2, hx("#d4a017"))
            f.rect(x0 + 3, ey + 2, x1 - 3, ey + 2, shade(bc, 0.75))

    # ---- headgear
    hat = spec.get("hat")
    if hat:
        k, c = hat[0], hx(hat[1])
        if k == "wizard":
            f.rect(x0 - 3, ht - 1, x1 + 3, ht - 1, c)                        # brim
            f.rect(x0 - 2, ht - 1, x1 + 2, ht - 1, c)
            cone = [(x0 + 1, x1 - 1), (x0 + 2, x1 - 2), (x0 + 3, x1 - 3), (x0 + 4, x1 - 2)]
            for i, (a, b) in enumerate(cone):
                f.rect(a, ht - 2 - i, b, ht - 2 - i, c)
            f.px(x1 - 1, max(0, ht - 6), c)                                  # the bent tip
            f.rect(x0 + 1, ht - 2, x1 - 1, ht - 2, shade(c, 0.75))           # band
        elif k == "helm":
            f.rect(x0, ht - 2, x1, ht + 1, c)
            f.rect(x0 + 1, ht - 3, x1 - 1, ht - 3, c)
            f.rect(x0 - 1, ht + 1, x1 + 1, ht + 1, shade(c, 0.8))
            f.rect(11, ht + 2, 12, ey, shade(c, 0.8))                        # nose guard
            f.px(x0 + 2, ht - 2, shade(c, 1.25))
        elif k == "helmet":
            f.rect(x0, ht - 2, x1, ht + 1, c)
            f.rect(x0 + 1, ht - 3, x1 - 1, ht - 3, c)
            f.rect(12, ht - 5, 13, ht - 3, hx("#e8e0c8"))                     # a horse-tail crest
        elif k == "straw":
            f.rect(x0 - 3, ht - 1, x1 + 3, ht - 1, c)
            f.rect(x0 + 1, ht - 3, x1 - 1, ht - 2, c)
            f.rect(x0 + 1, ht - 2, x1 - 1, ht - 2, shade(c, 0.7))
        elif k == "wraith":   # a deep hood: the face is a shadow with two eyes
            f.rect(x0 - 1, ht - 3, x1 + 1, hb, c)
            f.rect(x0 + 1, ht + 1, x1 - 1, hb, hx("#050508"))
            f.px(x0 + 2, ey, hx("#cfe6ff"), glow=True); f.px(x1 - 2, ey, hx("#cfe6ff"), glow=True)
        elif k == "hood":
            f.rect(x0 - 1, ht - 2, x1 + 1, ht + 1, c)
            f.rect(x0 - 1, ht, x0, hb, c); f.rect(x1, ht, x1 + 1, hb, c)
    if cloak and cloak[1] and not hat:                                        # a hood, down on the shoulders
        f.rect(x0 - 1, hb + 1, x1 + 1, hb + 1, hx(cloak[0]))
    if spec.get("ring"):
        f.px(12, bt, hx("#f2c230"))
    if spec.get("bird"):
        f.px(x0 + 1, ht - 3, hx("#5a3a2a")); f.px(x0 + 2, ht - 3, hx("#8a6a4a"))

    # ---- items in the hands
    if kind == "staff" and pose in ("work-a", "work-b", "blocked"):
        _staff(f, item, hr[0] + 1, max(0, hr[1] - 6), hr[1] + 10, glow=pose != "blocked", burst=pose == "work-b")
    elif kind == "sword":
        blade, hilt = hx(item[1]), hx(item[2])
        if pose == "work-a" or pose == "done":
            f.rect(hr[0] + 1, max(0, hr[1] - 7), hr[0] + 1, hr[1] - 1, blade)
            f.rect(hr[0], hr[1], hr[0] + 2, hr[1], hilt)
        elif pose == "work-b":
            for i in range(6):
                f.px(hr[0] + 1 + i, hr[1] - 1 + (i // 3), blade)
            f.px(hr[0], hr[1], hilt)
            f.px(hr[0] + 7, hr[1] - 2, hx("#ffffff"), glow=True)
        else:   # sheathed at the hip
            f.rect(bx0 - 1, feet - 6, bx0 - 1, feet - 2, hx("#4a3424"))
            f.px(bx0 - 1, feet - 7, hilt)
    elif kind == "axe":
        head, haft = hx(item[1]), hx(item[2])
        if pose in ("work-a", "done"):
            f.rect(hr[0] + 1, hr[1] - 6, hr[0] + 1, hr[1] + 1, haft)
            f.rect(hr[0] + 2, hr[1] - 7, hr[0] + 4, hr[1] - 4, head)
        elif pose == "work-b":
            f.rect(hr[0] + 1, hr[1], hr[0] + 6, hr[1], haft)
            f.rect(hr[0] + 5, hr[1] + 1, hr[0] + 7, hr[1] + 3, head)
            f.px(hr[0] + 8, hr[1] + 3, hx("#ffd66b"), glow=True); f.px(hr[0] + 7, hr[1] + 5, hx("#ff9a3c"), glow=True)
        else:
            f.rect(hr[0] + 1, hr[1] - 5, hr[0] + 1, hr[1] + 3, haft)
            f.rect(hr[0] + 2, hr[1] - 5, hr[0] + 3, hr[1] - 2, head)
    elif kind == "bow":
        wood = hx(item[1])
        if pose in ("work-a", "work-b"):
            bx = hr[0] + 3                                                     # the bow held out to the right
            for y in range(bt - 3, bt + 6):
                f.px(bx + (1 if bt - 1 <= y <= bt + 3 else 0), y, wood)
            f.rect(bx - 1, bt - 3, bx - 1, bt + 5, hx("#e8e0c8"))              # string
            if pose == "work-a":
                f.rect(bx - 3, bt + 1, bx + 2, bt + 1, hx("#7a5230"))          # arrow nocked
                f.px(bx + 3, bt + 1, hx("#c8ccd4"))
            else:
                f.rect(bx + 3, bt + 1, bx + 6, bt + 1, hx("#7a5230"), )
                f.px(bx + 7, bt + 1, hx("#c8ccd4"), glow=True)
        else:
            bx = hl[0] - 1                                                     # carried on the left
            for y in range(bt - 4, bt + 7):
                f.px(bx - (1 if bt - 2 <= y <= bt + 4 else 0), y, wood)
            f.rect(bx + 1, bt - 4, bx + 1, bt + 6, hx("#e8e0c8"))
    elif kind == "light":
        if pose in ("work-a", "work-b", "done"):
            gx, gy = hr[0], hr[1] - 1
            f.px(gx, gy, hx("#ffffff"), glow=True)
            for dx, dy in ((1, 0), (-1, 0), (0, -1), (0, 1)):
                f.px(gx + dx, gy + dy, hx("#cfeaff"), glow=True)
            if pose == "work-b":
                for dx, dy in ((2, 0), (-2, 0), (0, -2), (1, -1), (-1, -1), (1, 1), (-1, 1)):
                    f.px(gx + dx, gy + dy, hx("#9fd0ff"), glow=True)
    elif kind == "spade":
        metal, haft = hx(item[1]), hx(item[2])
        if pose in ("work-a", "done"):
            f.rect(hr[0] + 1, hr[1] - 5, hr[0] + 1, hr[1] + 2, haft)
            f.rect(hr[0], hr[1] - 7, hr[0] + 2, hr[1] - 6, metal)
        else:
            f.rect(hr[0] + 1, hr[1] - 2, hr[0] + 1, feet - 2, haft)
            f.rect(hr[0], feet - 1, hr[0] + 2, feet, metal)
            if pose == "work-b":
                f.px(hr[0] + 3, feet - 2, hx("#7a5430"), glow=True); f.px(hr[0] + 4, feet - 3, hx("#5e3e22"), glow=True)
    elif kind == "fork":
        haft = hx(item[1])
        f.rect(hr[0] + 1, hr[1] - 9, hr[0] + 1, feet, haft)
        f.rect(hr[0], hr[1] - 10, hr[0] + 2, hr[1] - 10, hx("#9a9aa2"))
        for x in (hr[0], hr[0] + 2):
            f.rect(x, hr[1] - 13, x, hr[1] - 11, hx("#9a9aa2"))
    elif kind == "spear":
        haft = hx(item[1])
        f.rect(hr[0] + 1, max(0, hr[1] - 14), hr[0] + 1, feet, haft)
        f.rect(hr[0] + 1, max(0, hr[1] - 17), hr[0] + 1, max(0, hr[1] - 15), hx("#c8ccd4"))
        f.px(hr[0], max(0, hr[1] - 15), hx("#c8ccd4")); f.px(hr[0] + 2, max(0, hr[1] - 15), hx("#c8ccd4"))
    elif kind == "basket":
        f.rect(hr[0] - 1, hr[1] + 1, hr[0] + 2, hr[1] + 3, hx(item[1]))
        f.px(hr[0], hr[1] + 1, hx("#c94a2a")); f.px(hr[0] + 1, hr[1] + 1, hx("#e8c050"))
    elif kind == "purse":
        f.rect(hr[0], hr[1] + 1, hr[0] + 1, hr[1] + 2, hx("#d4a017"))
    elif kind == "book":
        bc = hx(item[1])
        if pose in ("work-a", "work-b"):
            f.rect(hl[0], hl[1] - 1, hr[0], hl[1], hx("#f2ead2"))
            f.rect(hl[0], hl[1] + 1, hr[0], hl[1] + 1, bc)
            if pose == "work-b":
                f.px(hr[0] + 1, hl[1] - 2, hx("#2a1e16"))                      # the quill
                f.px(hr[0] + 2, hl[1] - 3, hx("#f2f2f2"))

    # ---- the pipe (idle), with a puff on the second frame
    if spec.get("pipe") and pose in ("idle-a", "idle-b"):
        px_, py_ = x1 + 1, ey + 3
        f.px(px_, py_, hx("#6b4a2a")); f.px(px_ + 1, py_, hx("#6b4a2a")); f.px(px_ + 1, py_ - 1, hx("#4a3420"))
        if pose == "idle-b":
            f.px(px_ + 2, py_ - 3, hx("#d8d4cc"), glow=True); f.px(px_ + 3, py_ - 4, hx("#c4beb4"), glow=True)
            f.px(px_ + 2, py_ - 5, hx("#e8e4dc"), glow=True)
        else:
            f.px(px_ + 1, py_ - 2, hx("#ff9a3c"), glow=True)

    rig["fig"] = f
    rig["info"] = dict(bt=bt, hb=hb, ht=ht, x0=x0, x1=x1, bx0=bx0, bx1=bx1, feet=feet, skin=skin, sleeve=sleeve,
                       small=small, wide=wide)
    if not rig.get("raw"):
        f.outline()
    if spec.get("tint") and pose == "blocked":
        f.g = [[(None if c is None else shade(c, 1.45)) for c in row] for row in f.g]
    return f.g


def _staff(f, item, x, top, bottom, glow, burst=False):
    wood, light = hx(item[1]), hx(item[2])
    f.rect(x, top + 2, x, bottom, wood)
    f.rect(x - 1, top, x + 1, top + 1, wood)
    f.px(x, top, light, glow=glow)
    if glow:
        for dx, dy in ((1, 0), (-1, 0), (0, -1)):
            f.px(x + dx, top + dy, light, glow=True)
    if burst:
        for dx, dy in ((2, -1), (-2, -1), (0, -3), (3, 1), (-3, 1), (2, -3), (-2, -3)):
            f.px(x + dx, top + dy, shade(light, 0.85), glow=True)


# each one's trade (what it does for commands and thinking), chosen so its gesture fits
TRADE = {
    "gandalf": "palantir", "saroumane": "palantir", "radagast": "champ", "elrond": "palantir", "galadriel": "palantir",
    "arwen": "palantir", "celeborn": "palantir", "bilbon": "palantir", "sam": "champ",
    "gimli": "mine", "thorin": "mine", "balin": "mine",
}
for _cid in CAST:
    TRADE.setdefault(_cid, "chasse")     # swords and bows: drill at a target

# ------------------------------------------------------------------ output
POSES = ["still", "walk-a", "walk-b", "work-a", "work-b", "idle-a", "idle-b", "blocked", "done"]


def night(c):
    r, g, b = c
    return (int(r * 0.45), int(g * 0.5), int(b * 0.62 + 20))


def save(grid, path, mirror=False, dark=False, glow=()):
    px = []
    for y in range(len(grid)):
        row = grid[y][::-1] if mirror else grid[y]
        line = []
        for x, c in enumerate(row):
            if c is None:
                cell = [0, 0, 0, 0]
            else:
                c2 = night(c) if dark else c
                cell = [c2[0], c2[1], c2[2], 255]
            line.extend([cell] * S)
        for _ in range(S):
            px.append([list(p) for p in line])
    pngio.write(path, px)


def main(mod):
    out = os.path.join(mod, "art", "compagnie")
    data = {}
    for cid, spec in CAST.items():
        d = os.path.join(out, cid)
        os.makedirs(d, exist_ok=True)
        for pose in POSES:
            g = draw(spec, pose)
            for mirror in (False, True):
                for dark in (False, True):
                    save(g, os.path.join(d, f"{pose}{'-g' if mirror else ''}{'-n' if dark else ''}.png"), mirror, dark)
        data[cid] = {"small": spec["body"] == "hobbit", "item": spec["item"][0], "trade": TRADE[cid]}

    with open(os.path.join(mod, "data", "compagnie-data.js"), "w") as f:
        f.write("// Generated by tools/compagnie.py: the Fellowship's sprites (art/compagnie/<id>/<pose>.png).\n")
        f.write(f"export const POSES = {json.dumps(POSES)};\n")
        f.write(f"export const COMPAGNIE = {json.dumps(data)};\n")
    print("cast written:", len(CAST), "characters,", len(POSES), "poses each")


if __name__ == "__main__":
    main(sys.argv[1])
