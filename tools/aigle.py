#!/usr/bin/env python3
"""Terre du Milieu: draws the great eagle that carries a git push away (two wing beats, facing
right, day and night), in pixel art. Run: python3 aigle.py <mod folder>"""
import os, sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import pngio  # noqa: E402

MOD = sys.argv[1]
OUT = os.path.join(MOD, "art", "effets")
os.makedirs(OUT, exist_ok=True)

C = {
    "o": (40, 26, 16), "b": (110, 72, 38), "B": (142, 98, 52), "d": (80, 52, 28),
    "w": (240, 236, 226), "y": (232, 176, 52), "k": (20, 14, 10), "g": (196, 150, 86),
}

UP = [  # wings raised
    "o.......................o",
    "do.....................od",
    "bdo...................odb",
    "Bbdo.................odbB",
    ".Bbdo...............odbB.",
    "..Bbdoo...........oodbB..",
    "...Bbbdoo..www..oodbbB...",
    "....BBbbdowwkwwodbbBB....",
    "......BBbdowwwyydbB......",
    ".........obbbbbbo........",
    "..........obddbo.........",
    "...........oggo..........",
    "............oo...........",
]
DOWN = [  # wings down
    ".............www.........",
    "............wwkww........",
    "...........owwwwyy.......",
    "......oooodbbbbbdoooo....",
    "...oodbbbbbbbbbbbbbbdoo..",
    "..odbBBBbbbbbbbbbBBBbdo..",
    ".odbB...obbbbbbo...Bbdo..",
    "odbB.....obddbo.....Bbdo.",
    "obB.......oggo.......Bbo.",
    "oB.........oo.........Bo.",
    "o.....................o..",
    ".........................",
    ".........................",
]


def draw(rows, night):
    S = 4  # device px per art pixel
    h, w = len(rows), max(len(r) for r in rows)
    px = [[[0, 0, 0, 0] for _ in range(w * S)] for _ in range(h * S)]
    for y, r in enumerate(rows):
        for x, ch in enumerate(r):
            if ch == ".":
                continue
            c = C[ch]
            if night:
                c = (int(c[0] * 0.45), int(c[1] * 0.5), int(c[2] * 0.7 + 18))
            for dy in range(S):
                for dx in range(S):
                    px[y * S + dy][x * S + dx] = [c[0], c[1], c[2], 255]
    return px


for i, rows in enumerate((UP, DOWN)):
    for night in (False, True):
        pngio.write(os.path.join(OUT, f"aigle-{i}{'-n' if night else ''}.png"), draw(rows, night))
print("eagle written: 25 x 13 art px, logical 50 x 26")
