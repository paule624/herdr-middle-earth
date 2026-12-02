"""Middle-earth: what the drawings of gen.py share: the mod's art folder (from the command line, made
on import), the ink and parchment colours, the writing of an SVG file and its numbers.
"""
import os, sys


OUT = os.path.join(sys.argv[1], "art")
os.makedirs(OUT, exist_ok=True)

INK = "#3a2716"
INK_SOFT = "#6b4c2c"
PARCH = "#ecdcb4"
SNOW = "#f8f2e2"


def save(name, w, h, body, extra=""):
    svg = (f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" '
           f'viewBox="0 0 {w} {h}" {extra}>{body}</svg>')
    with open(os.path.join(OUT, name), "w") as f:
        f.write(svg)


def f(x):
    return f"{x:.1f}"
