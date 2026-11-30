#!/usr/bin/env python3
"""Terre du Milieu: draws the top bar's emblem, a plain gold ring in pixel art with a warm glow
(no inscription). Run: python3 anneau.py <mod folder>   (writes art/anneau.png, 22 x 22 art px)"""
import math, os, sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import pngio  # noqa: E402

MOD = sys.argv[1]
N, S = 22, 4                          # art px, device px per art px
cx, cy = 10.5, 11.5
px = [[[0, 0, 0, 0] for _ in range(N * S)] for _ in range(N * S)]


def put(x, y, c, a=255):
    for dy in range(S):
        for dx in range(S):
            px[y * S + dy][x * S + dx] = [c[0], c[1], c[2], a]


for y in range(N):
    for x in range(N):
        # the ring seen a little from above: an ellipse band
        dx, dy = (x - cx) / 8.6, (y - cy) / 6.4
        r = math.hypot(dx, dy)
        if 0.72 <= r <= 1.0:
            ang = math.atan2(dy, dx)
            light = 0.5 + 0.5 * math.cos(ang + 2.3)          # lit from the upper left
            inner = r < 0.8
            if inner:
                c = (122, 78, 18)
            elif light > 0.82:
                c = (255, 238, 160)
            elif light > 0.55:
                c = (242, 194, 90)
            elif light > 0.3:
                c = (217, 164, 65)
            else:
                c = (160, 108, 30)
            put(x, y, c)
        elif 0.6 <= r < 0.72 or 1.0 < r <= 1.12:
            put(x, y, (70, 40, 12))                          # dark outline
        elif 1.12 < r <= 1.45:
            put(x, y, (255, 150, 40), int(70 * (1.45 - r) / 0.33))   # the glow
# two sparkles
for (x, y) in [(5, 6), (16, 17)]:
    put(x, y, (255, 250, 220))
pngio.write(os.path.join(MOD, "art", "anneau.png"), px)
print("ring written")
