#!/usr/bin/env python3
"""Middle-earth: draws the banners, charges and ornaments of the mod (SVG).

Run: python3 -I gen.py <mod folder>   (writes <mod>/art/*.svg)
Original art, seeded so a rebuild gives the same pictures.

The shared helpers are in svg.py, the banners and ornaments in blasons.py, the old map's vignettes
in vignettes.py.
"""
import os, sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from svg import OUT  # noqa: E402
from blasons import banners, ornaments  # noqa: E402


# the map itself is pixel art now (terre.py, compagnie.py, bestiaire.py, village.py):
# this script draws only the banners, charges and ornaments.
banners(); ornaments()
print("art written to", OUT)
