"""Middle-earth: the canvas a place of village.py is drawn on (Place: a grid with a margin for the
outline) and its helpers: stones, thatch, lit windows, arches, a hill's dome.
"""
import random

from grille import Fig, hx, shade


WIN = hx("#f6d46a")
WOOD = hx("#5a3a22")


class Place(Fig):
    """A Fig with a one-pixel margin for the outline and a few drawing helpers."""

    def __init__(self, w, h):
        super().__init__(w + 2, h + 2)

    def p(self, x, y, c, glow=False):
        self.px(x + 1, y + 1, c, glow)

    def r(self, x0, y0, x1, y1, c, glow=False):
        for y in range(y0, y1 + 1):
            for x in range(x0, x1 + 1):
                self.p(x, y, c, glow)

    def get(self, x, y):
        if 0 <= x + 1 < self.w and 0 <= y + 1 < self.h:
            return self.g[y + 1][x + 1]
        return None

    def stones(self, x0, y0, x1, y1, base, seed, h=2, w=4):
        rnd = random.Random(seed)
        dark, light = shade(base, 0.8), shade(base, 1.1)
        for y in range(y0, y1 + 1):
            off = ((y - y0) // h % 2) * (w // 2)
            for x in range(x0, x1 + 1):
                c = base if rnd.random() > 0.18 else light
                if (y - y0) % h == h - 1 or (x + off) % w == 0:
                    c = dark
                self.p(x, y, c)

    def thatch(self, rows, base, seed):
        """rows: (y, x0, x1) from the ridge down; straw streaks, a dark eave, a lit left edge."""
        rnd = random.Random(seed)
        lo, hi = shade(base, 0.78), shade(base, 1.12)
        last = rows[-1][0]
        for y, x0, x1 in rows:
            for x in range(x0, x1 + 1):
                c = base
                if (x + y // 2) % 4 == 0:
                    c = lo
                elif rnd.random() < 0.12:
                    c = hi
                if y == last:
                    c = shade(base, 0.62)
                elif x == x0:
                    c = hi
                self.p(x, y, c)

    def window(self, x0, y0, x1, y1, frame=WOOD, bar=True):
        self.r(x0, y0, x1, y1, frame)
        self.r(x0 + 1, y0 + 1, x1 - 1, y1 - 1, WIN, glow=True)
        if bar:
            mx = (x0 + x1) // 2
            self.r(mx, y0 + 1, mx, y1 - 1, frame)

    def arch(self, x0, y1, w, h, c, glow=False):
        """A round-topped opening, x0 left, y1 bottom, w wide, h high."""
        for y in range(y1 - h + 1, y1 + 1):
            for x in range(x0, x0 + w):
                top = y1 - h + 1
                inset = 0
                if y == top:
                    inset = max(1, w // 3)
                elif y == top + 1 and w > 3:
                    inset = 1
                if x0 + inset <= x < x0 + w - inset:
                    self.p(x, y, c, glow)

    def dome(self, cx, base, half, top, fill):
        """A hill: rows from top to base, half-width growing like a dome."""
        for y in range(top, base + 1):
            t = (y - top) / max(1, base - top)
            hw = int(half * (1 - (1 - t) ** 2.2) ** 0.5) + 1
            for x in range(cx - hw, cx + hw + 1):
                fill(x, y, x - (cx - hw))
