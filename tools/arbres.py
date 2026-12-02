"""Middle-earth: the trees of terre.py: conifers and oaks (green, dark or autumn), the forests sown with
the shared random draws, and the test that keeps a tree off the road, the water, the rock and the
fields.
"""
import math

from terrain import AH, AW, h2, kind, put, rnd


# ------------------------------------------------------------------ 8. trees
def conifer(x, y, big=False):
    h = 12 if big else 9
    for i in range(h):
        w = int((i + 1) * (0.45 if big else 0.5))
        for dx in range(-w, w + 1):
            c = "#2f5a2a" if dx > 0 else ("#4a7f37" if dx < 0 else "#3c6d31")
            if i % 3 == 2 and abs(dx) == w:
                c = "#1f3a1c"
            put(x + dx, y - h + i, c, "tree")
        put(x - w - 1, y - h + i, "#1f3a1c"); put(x + w + 1, y - h + i, "#1f3a1c")
    put(x, y - h - 1, "#1f3a1c")
    put(x, y, "#5a3a20"); put(x, y + 1, "#5a3a20"); put(x + 1, y + 1, "#2a4a22")


def oak(x, y, pal):
    r = 5.0
    for dy in range(-7, 4):
        for dx in range(-6, 7):
            d = math.hypot(dx, dy * 1.1)
            if d < r:
                c = pal[0]
                if dx + dy > 2:
                    c = pal[1]
                if dx + dy < -4 and h2(x + dx, y + dy, 14) > 0.4:
                    c = pal[2]
                put(x + dx, y - 5 + dy, c, "tree")
            elif d < r + 0.9:
                put(x + dx, y - 5 + dy, pal[3])
    for k in range(3):
        put(x, y - k, "#5a3a20")
    put(x + 1, y, "#2a4a22"); put(x - 1, y, "#2a4a22")


GREEN = ("#4f8a36", "#3c6d2c", "#6aa645", "#24421c")
DARK = ("#3a6b2c", "#2c5424", "#4f8a36", "#18301a")     # the Old Forest and Fangorn: older, darker
AUTUMN = ("#c9772f", "#a85a22", "#e3a04a", "#6e3a14")
trees = []


def forest(x0, x1, y0, y1, n, mix=0.5, autumn=0.0, dark=False):
    for _ in range(n):
        x, y = rnd.uniform(x0, x1), rnd.uniform(y0, y1)
        k = "c" if rnd.random() < mix else ("a" if rnd.random() < autumn else ("d" if dark else "o"))
        trees.append((int(x), int(y), k))


def free(x, y):
    for dy in range(-12, 3):
        for dx in range(-7, 8):
            xx, yy = x + dx, y + dy
            if 0 <= xx < AW and 0 <= yy < AH and kind[yy][xx] in ("road", "roadedge", "water", "bridge", "rock", "field", "bank", "hedge"):
                return False
    return True
