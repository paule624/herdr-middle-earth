"""Middle-earth: the creatures of bestiaire.py drawn by hand rather than built like the heroes: the
cave troll, the warg, the training dummy and the animals (hen, cat, stag, fish, sparrow, crow).
"""
from grille import Fig, hx, shade


# ------------------------------------------------------------------ hand-drawn creatures
def troll(pose):
    """A cave troll, 32 x 32: grey hide, small head, a club."""
    f = Fig(32, 32)
    hide, hide2 = hx("#8a8478"), hx("#6a645a")
    lean = 1 if pose == "attaque" else 0
    f.rect(9, 12, 23, 25, hide)                       # the bulk
    f.rect(10, 26, 13, 30, hide2); f.rect(19, 26, 22, 30, hide2)   # legs
    f.rect(9, 30, 14, 31, hx("#5a544a")); f.rect(18, 30, 23, 31, hx("#5a544a"))
    f.rect(12, 6 + lean, 20, 12 + lean, hide)         # head
    f.px(14, 9 + lean, hx("#ffcf3a"), glow=True); f.px(18, 9 + lean, hx("#ffcf3a"), glow=True)
    f.rect(14, 11 + lean, 18, 11 + lean, hx("#3a2a1e"))
    f.px(14, 12 + lean, hx("#f4f0e0")); f.px(18, 12 + lean, hx("#f4f0e0"))
    f.rect(10, 20, 22, 21, hx("#5a3a22"))             # a rope belt
    f.rect(12, 22, 20, 24, hx("#6b4a2a"))             # loincloth
    f.rect(6, 13, 8, 22, hide); f.rect(24, 13, 26, 22, hide)        # arms
    # the club, in the left hand (it faces left)
    if pose == "attaque":
        f.rect(0, 8, 7, 10, hx("#6b4a2a")); f.rect(0, 6, 3, 12, hx("#5a3a22"))
        f.px(1, 5, hx("#9a9aa2")); f.px(0, 13, hx("#9a9aa2"))
    else:
        f.rect(4, 4, 6, 20, hx("#6b4a2a")); f.rect(2, 1, 8, 6, hx("#5a3a22"))
        f.px(2, 0, hx("#9a9aa2")); f.px(8, 2, hx("#9a9aa2"))
    f.outline()
    if pose == "touche":
        f.g = [[(None if c is None else shade(c, 1.45)) for c in row] for row in f.g]
    return f.g


def warg(pose):
    """A warg, 26 x 18, facing left."""
    f = Fig(26, 18)
    fur, fur2, belly = hx("#6a6058"), hx("#4a4038"), hx("#9a9088")
    low = 2 if pose == "attaque" else 0
    f.rect(8, 6, 22, 12, fur)                          # body
    f.rect(8, 11, 22, 12, belly)
    f.rect(22, 4, 25, 7, fur2)                         # tail, raised
    f.rect(2, 3 + low, 9, 9 + low, fur)                # head
    f.rect(0, 6 + low, 3, 8 + low, fur2)               # snout
    f.px(4, 1 + low, fur2); f.px(7, 1 + low, fur2); f.px(4, 2 + low, fur); f.px(7, 2 + low, fur)   # ears
    f.px(4, 5 + low, hx("#ffcf3a"), glow=True)
    if pose == "attaque":
        f.rect(0, 9 + low, 3, 9 + low, hx("#3a1a14")); f.px(1, 9 + low, hx("#f4f0e0"))   # open jaws
    for x, lift in ((9, low), (12, 0), (18, 0), (21, low)):                              # legs
        f.rect(x, 13, x + 1, 16 - lift, fur2)
    f.outline()
    if pose == "touche":
        f.g = [[(None if c is None else shade(c, 1.45)) for c in row] for row in f.g]
    return f.g


def mannequin(pose):
    """The training dummy, 16 x 24: a straw figure on a post, a target on its chest."""
    if pose == "abattu":
        f = Fig(24, 10)
        f.rect(2, 5, 21, 6, hx("#7a5230"))
        f.rect(4, 2, 12, 8, hx("#d8b860"))
        f.rect(13, 3, 17, 7, hx("#e8c870"))
        f.px(7, 5, hx("#c94a2a")); f.px(8, 5, hx("#f2f2f2"))
        f.outline()
        return f.g
    f = Fig(16, 24)
    tilt = 1 if pose == "touche" else 0
    f.rect(7, 12, 8, 23, hx("#7a5230"))               # post
    f.rect(4, 21, 11, 22, hx("#6b4a2a"))
    f.rect(4 + tilt, 7, 11 + tilt, 14, hx("#d8b860"))  # straw body
    f.rect(1 + tilt, 8, 14 + tilt, 9, hx("#c9a850"))   # arms
    f.rect(5 + tilt, 2, 10 + tilt, 6, hx("#e8c870"))   # head sack
    f.px(6 + tilt, 4, hx("#3a2a1e")); f.px(9 + tilt, 4, hx("#3a2a1e"))
    for (dx, dy, c) in ((0, 0, "#c94a2a"), (-1, 0, "#f2f2f2"), (1, 0, "#f2f2f2"), (0, -1, "#f2f2f2"), (0, 1, "#f2f2f2"),
                        (-2, 0, "#c94a2a"), (2, 0, "#c94a2a"), (0, -2, "#c94a2a"), (0, 2, "#c94a2a")):
        f.px(7 + tilt + dx, 11 + dy, hx(c))           # the target
    if pose == "touche":
        f.px(13, 5, hx("#e8c870"), glow=True); f.px(14, 3, hx("#e8c870"), glow=True)    # straw flying
    f.outline()
    return f.g


def poule(pose):
    f = Fig(10, 10)
    body = hx("#f2ede0")
    if pose == "picore":
        f.rect(3, 4, 8, 8, body); f.rect(1, 6, 3, 8, body)
        f.px(0, 8, hx("#e8a020")); f.px(1, 5, hx("#c94a2a")); f.px(2, 7, hx("#1a1a1a"))
    else:
        f.rect(3, 4, 8, 8, body); f.rect(1, 1, 3, 4, body)
        f.px(0, 3, hx("#e8a020")); f.px(2, 0, hx("#c94a2a")); f.px(1, 2, hx("#1a1a1a"))
    f.rect(8, 3, 9, 5, shade(body, 0.85))
    f.px(5, 9, hx("#e8a020")); f.px(7, 9, hx("#e8a020"))
    f.outline()
    return f.g


def chat(pose):
    f = Fig(12, 10)
    fur = hx("#d8843a")
    f.rect(4, 4, 9, 9, fur)
    f.rect(1, 1, 5, 5, fur)
    f.px(1, 0, fur); f.px(5, 0, fur)
    f.px(2, 3, hx("#2a6a2a")); f.px(4, 3, hx("#2a6a2a"))
    f.px(5, 6, shade(fur, 0.75)); f.px(7, 6, shade(fur, 0.75)); f.px(6, 8, shade(fur, 0.75))
    f.rect(10, 6, 11, 9, fur)                          # tail
    f.outline()
    return f.g


def cerf(pose):
    f = Fig(22, 22)
    hide, hide2 = hx("#9a6a3a"), hx("#7a5028")
    f.rect(6, 10, 17, 15, hide)
    f.rect(6, 14, 17, 15, hx("#c9a070"))
    for x in (7, 9, 15, 17):
        f.rect(x, 16, x, 20, hide2)
    if pose == "broute":
        f.rect(1, 13, 5, 16, hide); f.rect(4, 11, 6, 13, hide)
        f.px(1, 16, hx("#3a2a1e"))
        antl = [(2, 12), (1, 11), (3, 11), (0, 10), (4, 10)]
    else:
        f.rect(3, 4, 6, 8, hide); f.rect(5, 8, 7, 11, hide)
        f.px(3, 7, hx("#3a2a1e")); f.px(4, 5, hx("#1a1a1a"))
        antl = [(4, 3), (3, 2), (5, 2), (2, 1), (6, 1), (3, 0), (5, 0)]
    for (x, y) in antl:
        f.px(x, y, hx("#e0d0b0"))
    f.px(18, 10, hx("#f2ede0"))                        # white tail
    f.outline()
    return f.g


def poisson(pose):
    f = Fig(10, 7)
    f.rect(2, 2, 7, 4, hx("#8ab0c8")); f.rect(3, 1, 6, 1, hx("#a8c8dc"))
    f.rect(8, 1, 9, 2, hx("#6a90a8")); f.rect(8, 4, 9, 5, hx("#6a90a8"))
    f.px(3, 3, hx("#1a1a1a"))
    f.outline()
    return f.g


def moineau(pose):
    f = Fig(8, 6)
    c = hx("#8a6a4a")
    f.rect(3, 2, 5, 3, c); f.px(2, 2, hx("#e8a020"))
    if pose == "vol0":
        f.px(4, 1, c); f.px(5, 0, c); f.px(3, 1, c); f.px(2, 0, c)
    else:
        f.px(6, 3, c); f.px(7, 4, c); f.px(1, 3, c); f.px(0, 4, c)
    f.outline()
    return f.g


def corbeau(pose):
    f = Fig(12, 10)
    c, c2 = hx("#26242a"), hx("#3a3842")
    if pose in ("vol0", "vol2"):
        f.rect(4, 4, 8, 6, c); f.px(3, 5, hx("#6a6a70")); f.rect(9, 5, 11, 6, c2)
        if pose == "vol0":
            f.rect(5, 1, 6, 3, c2); f.px(7, 0, c2); f.px(4, 0, c2)
        else:
            f.rect(5, 7, 6, 9, c2); f.px(7, 9, c2)
    else:
        f.rect(4, 3, 8, 7, c); f.rect(2, 2, 5, 4, c)
        f.px(3, 3, hx("#f2d040"))
        beak = hx("#6a6a70")
        f.px(1, 3, beak)
        if pose == "croasse":
            f.px(0, 2, beak); f.px(0, 4, beak)
        f.rect(9, 6, 11, 7, c2)
        f.px(5, 8, hx("#3a3a3a")); f.px(7, 8, hx("#3a3a3a"))
    f.outline()
    return f.g


DRAWN = {
    "troll": (troll, ["pret", "attaque", "touche"]),
    "loup": (warg, ["pret", "attaque", "touche"]),
    "mannequin": (mannequin, ["pret", "touche", "abattu"]),
    "poule": (poule, ["debout", "picore"]),
    "chat": (chat, ["assis"]),
    "cerf": (cerf, ["broute", "alerte"]),
    "poisson": (poisson, ["saut"]),
    "moineau": (moineau, ["vol0", "vol1"]),
    "corbeau": (corbeau, ["vol0", "vol2", "perche", "croasse"]),
}
