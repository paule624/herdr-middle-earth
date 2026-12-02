"""Middle-earth: the canvas of the title card (apercu.py): its size and its loop, the grid of colours
`cv` (render() puts a fresh copy of the still world in it each frame: read it as toile.cv), the
drawing helpers, and the effects of gestes.py drawn straight on it.
"""
import math

import gestes
from compagnie import OUTLINE, shade
from gestes import WHITE


AW, AH = 320, 160          # art pixels
LOOP, DELAY = 96, 8        # frames in the loop, hundredths of a second per frame
TAU = 2 * math.pi
cv = [[(0, 0, 0)] * AW for _ in range(AH)]


# ------------------------------------------------------------------ canvas
def put(x, y, c):
    if c is not None and 0 <= x < AW and 0 <= y < AH:
        cv[y][x] = c


def get(x, y):
    return cv[y][x] if 0 <= x < AW and 0 <= y < AH else None


def rect(x0, y0, x1, y1, c):
    for y in range(y0, y1 + 1):
        for x in range(x0, x1 + 1):
            put(x, y, c)


def blit(g, x0, y0, flip=False, white=False, keep=None):
    for y, row in enumerate(g):
        yy = y0 + y
        if not 0 <= yy < AH:
            continue
        n = len(row)
        for x in range(n):
            c = row[n - 1 - x] if flip else row[x]
            if c is None or (keep is not None and not keep(x, y)):
                continue
            if white and c != OUTLINE:
                c = WHITE
            if 0 <= x0 + x < AW:
                cv[yy][x0 + x] = c


def darken(x, y, k):
    c = get(x, y)
    if c is not None:
        put(x, y, shade(c, k))


def disc(cx, cy, r, c):
    for y in range(int(cy - r - 1), int(cy + r + 2)):
        for x in range(int(cx - r - 1), int(cx + r + 2)):
            if math.hypot(x - cx, y - cy) <= r:
                put(x, y, c)


# ------------------------------------------------------------------ effects (all a function of their age, so the loop closes)
def star(x, y, r, c=WHITE):
    gestes.star(put, x, y, r, c)


def sparks(x, y, age, seed, **how):
    gestes.sparks(put, x, y, age, seed, **how)


def dust(x, y, age, seed, n=4):
    gestes.dust(put, x, y, age, seed, n)


def arrow_flight(a, b, s):
    gestes.arrow_flight(put, a, b, s)
