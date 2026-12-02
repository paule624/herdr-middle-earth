"""Middle-earth: the light of a new level (core/quete.js), 30 frames in two layers: what goes behind
the hero and what goes in front.
"""
import math, random

from grille import Fig, hx
from pantin import TAU
from effets import dither, star


# ------------------------------------------------------------------ a new level (core/quete.js)
LW, LH, LFEET = 44, 60, (22, 52)      # the canvas of the level-up light and where the hero's feet are in it
LEVEL_N, LEVEL_FPS = 30, 10
GOLD, PALE = "#f2c25a", "#fff2b8"


def level_up(k):
    """The light of a new level, frame k of 30: it gathers in a ring at the feet, a column of it
    rises, the ring spreads over the ground, sparks climb and a star bursts over the head. Returns
    what goes behind the hero and what goes in front."""
    back, front = Fig(LW, LH), Fig(LW, LH)
    fx, fy = LFEET
    rnd = random.Random(7)

    def put(F, x, y, col):
        if 0 <= x < LW and 0 <= y < LH:
            F.px(x, y, hx(col), glow=True)

    def ring(F, rad, f, col):
        for i in range(96):
            a = TAU * i / 96
            x, y = round(fx + rad * math.cos(a)), round(fy + rad * 0.42 * math.sin(a))
            if dither(x, y, f):
                put(F, x, y, col)

    if k < 6:                                                    # it gathers
        ring(back, 15 - 2.2 * k, 0.35 + 0.13 * k, GOLD)
        for i in range(10):
            a = TAU * i / 10 + 0.3
            r = 17 - 2.6 * k + (i % 3)
            if r > 2:
                put(front, round(fx + r * math.cos(a)), round(fy + r * 0.42 * math.sin(a)) - (i % 2), PALE)
    if 5 <= k < 20:                                              # the column
        top = fy - min(48, 14 * (k - 4))
        half = (2, 4, 5, 5, 5, 4, 4, 3, 3, 3, 2, 2, 2, 1, 1)[k - 5]
        fade = 1 if k < 11 else 1 - (k - 10) / 10
        for y in range(top, fy + 1):
            for dx in range(-half, half + 1):
                edge = abs(dx) / (half + 0.5)
                if dither(fx + dx, y, fade * (1 - 0.7 * edge)):
                    put(back, fx + dx, y, "#ffffff" if abs(dx) <= half // 3 and k < 12 else PALE if edge < 0.6 else GOLD)
    if 6 <= k < 22:                                              # the ring spreads over the ground
        ring(back, 3 + 1.3 * (k - 6), 1 - (k - 6) / 16, GOLD if k % 2 else PALE)
    if k == 6:
        star(lambda x, y, c: put(front, x, y, "#ffffff"), fx, fy - 2, 3)
    if 8 <= k < 28:                                              # sparks climb around the hero
        for i in range(14):
            born = 8 + rnd.randrange(10)
            x0, sway, speed = rnd.uniform(-9, 9), rnd.uniform(0, TAU), rnd.uniform(1.6, 2.6)
            age = k - born
            if 0 <= age < 10:
                x = round(fx + x0 + 1.5 * math.sin(sway + age * 0.9))
                y = round(fy - 4 - age * speed)
                put(front, x, y, "#ffffff" if age < 3 else PALE if age < 7 else GOLD)
                if age in (1, 2, 5):
                    for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                        put(front, x + dx, y + dy, PALE if age < 3 else GOLD)
    if 10 <= k < 26:                                             # the star over the head
        r = (1, 2, 3, 5, 5, 4, 4, 4, 3, 3, 3, 2, 2, 1, 1, 1)[k - 10]
        star(lambda x, y, c: put(front, x, y, "#ffffff" if k < 18 else PALE), fx, fy - 40, r)
        if k < 16:
            for i in range(8):
                a = TAU * i / 8 + 0.4
                rr = 3 + 1.4 * (k - 10)
                put(front, round(fx + rr * math.cos(a)), round(fy - 40 + rr * math.sin(a)), GOLD)
    return back, front
