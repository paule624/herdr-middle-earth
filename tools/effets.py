"""Middle-earth: the effects drawn over a gesture: the star of an impact, sparks and chips that fly
and fall, dust, an arrow in flight, and the ordered dither that thins a light out. Each is a function
of its age in frames, so a loop closes, and draws through the `put` it is given: on a strip frame
(gestes.py) or on the title card (apercu.py).
"""
import math, random

from grille import hx
from pantin import WHITE, line


# ------------------------------------------------------------------ effects (all a function of their age, so a loop closes)
def star(put, x, y, r, c=WHITE):
    for k in range(-r, r + 1):
        put(x + k, y, c)
        put(x, y + k, c)
    if r >= 3:
        for dx, dy in ((1, 1), (-1, 1), (1, -1), (-1, -1)):
            put(x + dx, y + dy, c)


def sparks(put, x, y, age, seed, n=7, arc=(-math.pi, 0), speed=2.4, grav=0.3, cols=("#ffffff", "#ffe08a", "#ff9a3a"), floor=None):
    r = random.Random(seed)
    for _ in range(n):
        a = r.uniform(*arc)
        v = speed * r.uniform(0.5, 1.2)
        life = r.randint(3, 6)
        if age > life:
            continue
        px_ = x + math.cos(a) * v * age
        py_ = y + math.sin(a) * v * age + grav * age * age
        if floor is not None and py_ > floor:
            py_ = floor
        c = hx(cols[min(len(cols) - 1, age * len(cols) // (life + 1))])
        put(round(px_), round(py_), c)
        if 0 < age <= 3 and floor is None:                       # a streak back along its path
            b = age - 0.6
            qx, qy = x + math.cos(a) * v * b, y + math.sin(a) * v * b + grav * b * b
            for sx, sy in line(round(qx), round(qy), round(px_), round(py_)):
                put(sx, sy, c)


def dust(put, x, y, age, seed, n=4):
    r = random.Random(seed)
    for _ in range(n):
        ox = r.uniform(-1, 1) * (2 + age * 1.3)
        oy = -r.uniform(0, 1) * age * 0.8
        rad = 1.6 if age < 2 else (1.2 if age < 4 else 0.6)
        for yy in range(int(y + oy - 2), int(y + oy + 3)):
            for xx in range(int(x + ox - 2), int(x + ox + 3)):
                if math.hypot(xx - x - ox, yy - y - oy) <= rad and (age < 3 or (xx + yy) % 2 == 0):
                    put(xx, yy, hx("#e6dcc2") if age < 3 else hx("#d2c6a8"))


def arrow_flight(put, a, b, s):
    """The arrow a share s of its way from a to b, with a streak of speed behind it."""
    L = math.hypot(b[0] - a[0], b[1] - a[1])
    d = ((b[0] - a[0]) / L, (b[1] - a[1]) / L)
    hx_, hy_ = a[0] + (b[0] - a[0]) * s, a[1] + (b[1] - a[1]) * s
    for k in range(8, 22):
        x, y = round(hx_ - d[0] * k), round(hy_ - d[1] * k)
        if (k < 14 or k % 2 == 0) and k < L * s:
            put(x, y, hx("#f4f6fa") if k < 14 else hx("#d6dde8"))
    for k in range(0, 8):
        if k < L * s + 2:
            put(round(hx_ - d[0] * k), round(hy_ - d[1] * k),
                hx("#8a6238") if 0 < k < 7 else (hx("#dfe4ec") if k == 0 else WHITE))


BAYER = [[0, 8, 2, 10], [12, 4, 14, 6], [3, 11, 1, 9], [15, 7, 13, 5]]


def dither(x, y, f):
    """True for a share f of the pixels, in an ordered pattern."""
    return f > (BAYER[y % 4][x % 4] + 0.5) / 16
