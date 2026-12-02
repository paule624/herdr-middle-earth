"""Middle-earth: the ground terre.py paints on: the world's size and scale, the seeded random draws
(rnd, one sequence shared by every step, so the order of the steps matters), the noise, the grid of
art pixels with the kind of ground under each, the road and the river's course, and the buildings'
footprints kept clear of trees.
"""
import math, random


WW, WH = 3000, 640
PX = 3
AW, AH = WW // PX, WH // PX
SCALE = 2 * PX
TILES = 6

rnd = random.Random(1234)


def hexc(h):
    h = h.lstrip("#")
    return [int(h[i:i + 2], 16) for i in (0, 2, 4)] + [255]


def h2(x, y, s=0):
    n = (x * 374761393 + y * 668265263 + s * 2147483647) & 0xFFFFFFFF
    n = (n ^ (n >> 13)) * 1274126177 & 0xFFFFFFFF
    return ((n ^ (n >> 16)) & 0xFFFF) / 65535.0


def vnoise(x, y, sc, s=0):
    gx, gy = x / sc, y / sc
    x0, y0 = int(math.floor(gx)), int(math.floor(gy))
    fx, fy = gx - x0, gy - y0
    fx, fy = fx * fx * (3 - 2 * fx), fy * fy * (3 - 2 * fy)
    a, b = h2(x0, y0, s), h2(x0 + 1, y0, s)
    c, d = h2(x0, y0 + 1, s), h2(x0 + 1, y0 + 1, s)
    return (a * (1 - fx) + b * fx) * (1 - fy) + (c * (1 - fx) + d * fx) * fy


img = [[None] * AW for _ in range(AH)]
kind = [[""] * AW for _ in range(AH)]


def put(x, y, c, k=None):
    if 0 <= x < AW and 0 <= y < AH:
        img[y][x] = hexc(c) if isinstance(c, str) else c
        if k:
            kind[y][x] = k


# ------------------------------------------------------------------ the road (logical px), shared with the mod
ROAD = [[150, 336], [320, 362], [500, 348], [690, 320], [860, 330], [1000, 338], [1150, 366],
        [1350, 384], [1550, 366], [1750, 338], [1950, 352], [2150, 388], [2350, 402],
        [2550, 382], [2720, 352], [2860, 342]]
RIVER_X = 1000


def road_samples(step=1.0):
    pts = []
    for i in range(len(ROAD) - 1):
        (x0, y0), (x1, y1) = ROAD[i], ROAD[i + 1]
        p0 = ROAD[max(0, i - 1)]
        p3 = ROAD[min(len(ROAD) - 1, i + 2)]
        n = max(1, int(math.hypot(x1 - x0, y1 - y0) / step))
        for k in range(n):
            t = k / n
            t2, t3 = t * t, t * t * t
            x = 0.5 * ((2 * x0) + (-p0[0] + x1) * t + (2 * p0[0] - 5 * x0 + 4 * x1 - p3[0]) * t2 + (-p0[0] + 3 * x0 - 3 * x1 + p3[0]) * t3)
            y = 0.5 * ((2 * y0) + (-p0[1] + y1) * t + (2 * p0[1] - 5 * y0 + 4 * y1 - p3[1]) * t2 + (-p0[1] + 3 * y0 - 3 * y1 + p3[1]) * t3)
            pts.append((x, y))
    pts.append(tuple(ROAD[-1]))
    return pts


def river_x(yart):
    return RIVER_X / PX + 5 * math.sin(yart / 9.0) + 2 * math.sin(yart / 3.3)


# ------------------------------------------------------------------ buildings' footprints (logical boxes), kept clear of trees
CLEAR = [
    (60, 150, 420, 420),      # the Shire: barn, well, stalls
    (440, 110, 720, 320),     # Bree, the Prancing Pony
    (1120, 60, 1440, 280),    # Rivendell
    (2250, 60, 2520, 280),    # Erebor
    (1460, 330, 1700, 620),   # Isengard
    (1950, 400, 2250, 620),   # Edoras
    (2620, 20, 3000, 380),    # Minas Tirith
    (560, 400, 760, 520),     # the camp fire (west)
    (1060, 400, 1220, 540),   # the camp fire (centre)
    (2480, 280, 2640, 360),   # the camp fire (east)
    (420, 20, 560, 150),      # the Barrow-downs
    (1640, 150, 1780, 240),   # the Doors of Durin
    (2530, 80, 2660, 210),    # Erebor's mine
    (1040, 140, 1170, 250),   # Rivendell's gardens
    (2310, 470, 2540, 610),   # the farms of Rohan
    (480, 520, 700, 630),     # the west battlefield
    (1720, 430, 1900, 560),   # the centre battlefield
    (2580, 430, 2760, 560),   # the east battlefield
]


def clear_of_buildings(x, y, pad=0):
    lx, ly = x * PX, y * PX
    return not any(a - pad <= lx <= c + pad and b - pad <= ly <= d + pad for (a, b, c, d) in CLEAR)
