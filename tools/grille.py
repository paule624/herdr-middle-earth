"""Middle-earth: the grid every pixel-art figure is drawn on (Fig), its colours (hx, shade, the night
tint) and its scale: N art px a side, S device px per art pixel, the dark OUTLINE drawn around it.
"""


N = 24
S = 6
OUTLINE = (34, 24, 18)


def hx(c):
    c = c.lstrip("#")
    return (int(c[0:2], 16), int(c[2:4], 16), int(c[4:6], 16))


def shade(c, k):
    return tuple(max(0, min(255, int(v * k))) for v in c)


class Fig:
    def __init__(self, w=N, h=N):
        self.w, self.h = w, h
        self.g = [[None] * w for _ in range(h)]
        self.glow = set()                  # effect pixels: not outlined

    def px(self, x, y, c, glow=False):
        if 0 <= x < self.w and 0 <= y < self.h and c is not None:
            self.g[y][x] = c
            if glow:
                self.glow.add((x, y))
            else:
                self.glow.discard((x, y))

    def rect(self, x0, y0, x1, y1, c):
        for y in range(y0, y1 + 1):
            for x in range(x0, x1 + 1):
                self.px(x, y, c)

    def outline(self):
        add = []
        for y in range(self.h):
            for x in range(self.w):
                if self.g[y][x] is not None:
                    continue
                for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                    xx, yy = x + dx, y + dy
                    if 0 <= xx < self.w and 0 <= yy < self.h and self.g[yy][xx] is not None and (xx, yy) not in self.glow:
                        add.append((x, y))
                        break
        for x, y in add:
            self.g[y][x] = OUTLINE


def night(c):
    r, g, b = c
    return (int(r * 0.45), int(g * 0.5), int(b * 0.62 + 20))
