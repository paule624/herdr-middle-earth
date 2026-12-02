#!/usr/bin/env python3
"""Middle-earth: paints the project's animated title card, in pixel art.

Dawn over the Shire: Bag End under the party tree, the road winding to the Misty Mountains where
the beacons catch one after another, the white city far away. In front, the Fellowship at work as
on the layout's map: Bilbo smokes on his doorstep, Sam digs his garden and pulls a carrot from it,
Pippin splits logs by the grove, Frodo holds Sting, Gandalf raises his staff, Gimli mines a crag,
Legolas shoots from its top and Aragorn fights the orcs that come up the road. Every gesture is animated frame by frame: wind-up, smear, impact, sparks, recoil.

Run: python3 apercu.py <repo>            writes banner.gif (960 x 480, a 96-frame loop) and
                                         banner.png (1280 x 640, one frame, a GitHub social preview)
     python3 apercu.py <repo> --sheet F x0 y0 x1 y1 f0 f1 zoom cols
                                         writes instead a contact sheet of a region over frames
                                         f0..f1 to file F, to check the motion frame by frame

Everything is this project's own: the figures come from compagnie.py and bestiaire.py, posed here
by a small rig (arm and weapon angles per frame), Bag End from village.py; the letters are drawn
in titre.py. The canvas is in toile.py, the still world in paysage.py, its life in vie.py, the
Fellowship in communaute.py, the title and the frame in titre.py; this file renders the frames and
writes the files. Pure Python, no dependencies.
"""
import os, sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import gifio, pngio  # noqa: E402
import gestes  # noqa: E402
import village  # noqa: E402
import toile  # noqa: E402
from toile import DELAY, LOOP, cv  # noqa: E402
from paysage import fall, world  # noqa: E402
from vie import far_life, front, heavens, tree_life  # noqa: E402
from communaute import fellowship  # noqa: E402
from titre import FRAME, frame, headline, title  # noqa: E402


# ------------------------------------------------------------------ frames, palette, files
def render(t):
    global cv
    cv = toile.cv = [row[:] for row in STILL]         # the canvas the other modules draw on, a fresh copy
    heavens(t)
    far_life(t)
    fall(t, STILL)
    tree_life(t)
    fellowship(t)
    front(t)
    headline(t)
    for (x, y), c in FRAME.items():
        cv[y][x] = c
    return cv


def palette_of(frames):
    """Every colour used, most used first; past 255, the rarest fold into their nearest neighbour."""
    count = {}
    for f in frames:
        for row in f:
            for c in row:
                count[c] = count.get(c, 0) + 1
    cols = sorted(count, key=lambda c: -count[c])
    keep = cols[:255]
    index = {c: i for i, c in enumerate(keep)}
    for c in cols[255:]:
        near = min(keep, key=lambda k: (k[0] - c[0]) ** 2 + (k[1] - c[1]) ** 2 + (k[2] - c[2]) ** 2)
        index[c] = index[near]
    return keep, index, len(cols)


def save_png(grid, path, z):
    px = []
    for row in grid:
        wide = []
        for r, g, b in row:
            wide.extend([(r, g, b, 255)] * z)
        px.extend([wide] * z)
    pngio.write(path, px)


world()
STILL = [row[:] for row in cv]
title()
frame()

if __name__ == "__main__":
    repo = sys.argv[1]
    if "--sheet" in sys.argv:                        # a contact sheet, to look at the motion frame by frame
        i = sys.argv.index("--sheet")
        out = sys.argv[i + 1]
        x0, y0, x1, y1, f0, f1, z, cols = (int(v) for v in sys.argv[i + 2:i + 10])
        n = f1 - f0
        w, h = (x1 - x0) * z + 2, (y1 - y0) * z + 2
        sheet = [[(20, 14, 10, 255)] * (w * cols) for _ in range(h * ((n + cols - 1) // cols))]
        for j in range(n):
            fr = render((f0 + j) % LOOP)
            ox, oy = (j % cols) * w, (j // cols) * h
            for y in range((y1 - y0) * z):
                src = fr[y0 + y // z]
                row = sheet[oy + y]
                for x in range((x1 - x0) * z):
                    r, g, b = src[x0 + x // z]
                    row[ox + x] = (r, g, b, 255)
        pngio.write(out, sheet)
        sys.exit(0)
    frames = [render(t) for t in range(LOOP)]
    pal, index, n = palette_of(frames)
    rows = [[bytes(index[c] for c in row) for row in f] for f in frames]
    size = gifio.write(os.path.join(repo, "banner.gif"), rows, pal, DELAY, scale=3)
    save_png(frames[54], os.path.join(repo, "banner.png"), 4)
    print(f"banner written: {LOOP} frames, {n} colours, {size // 1024} KB")
