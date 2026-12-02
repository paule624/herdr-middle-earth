"""Middle-earth: draws one figure of the cast in one pose from its parts, as a grid (compagnie.py
saves it; the rig of pantin.py asks for it without its arms and poses them itself).
"""
from grille import Fig, hx, shade
from distribution import SKIN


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
