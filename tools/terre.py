#!/usr/bin/env python3
"""Middle-earth: paints the map's ground in pixel art and writes terre-data.js (world size,
tiles, road, bridge) for the mod. Pure Python (zlib PNG writer), no dependencies.

Run: python3 -I terre.py <mod folder>
The world is 3000 x 640 logical px; one art pixel is 3 logical px, saved at 2x (6 device px),
in 6 tiles of 500 px, plus a small minimap.

West to east: the Shire's fields, Bree, the Old Forest and Lake Evendim to the north, the
Brandywine and its bridge, Rivendell's valley under the Misty Mountains, Fangorn to the south,
the plains, Erebor's foothills, and Minas Tirith at the road's end.
"""
import json, math, os, random, struct, sys, zlib

MOD = sys.argv[1]
OUT = os.path.join(MOD, "art", "terre")
os.makedirs(OUT, exist_ok=True)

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


# ------------------------------------------------------------------ 1. grass (greener in the west, drier in the east plains)
GRASS = ["#4c7a32", "#568a37", "#62973d", "#6ea545", "#7bb14c"]
DRY = ["#6d7d3a", "#7a8a40", "#879646", "#94a24e", "#a2ae58"]
for y in range(AH):
    for x in range(AW):
        n = vnoise(x, y, 16, 1) * 0.65 + vnoise(x, y, 5, 2) * 0.35 + (h2(x, y, 3) - 0.5) * 0.18
        i = max(0, min(4, int(n * 5.2)))
        dry = max(0.0, min(1.0, (x - 600) / 160)) * (1 if 500 < y * 1 + 0 else 1)
        dry *= max(0.0, min(1.0, (y - 120) / 30))      # the plains of Rohan, south-east
        dry *= 1 if x < 880 else max(0.0, 1 - (x - 880) / 40)
        pal = DRY if h2(x, y, 4) < dry * 0.85 else GRASS
        put(x, y, pal[i], "grass")
for _ in range(9000):
    x, y = rnd.randrange(AW), rnd.randrange(1, AH)
    if kind[y][x] == "grass":
        put(x, y, "#8fc25a"); put(x, y - 1, "#7bb14c")
for _ in range(1200):
    x, y = rnd.randrange(AW), rnd.randrange(AH)
    put(x, y, rnd.choice(["#f4f0e0", "#f2d65a", "#e58fb0", "#9fc2f0"]))

# ------------------------------------------------------------------ 2. the Shire's fields, hedged
def field(x0, y0, x1, y1, ripe):
    for y in range(y0, y1):
        for x in range(x0, x1):
            row = (y // 2) % 2
            if ripe:
                c = "#c9a94a" if row else "#a98a36"
            else:
                c = "#8fae47" if row else "#7a9a3c"
            if h2(x, y, 9) > 0.93:
                c = "#e6c860" if ripe else "#a6c45a"
            put(x, y, c, "field")
    for x in range(x0 - 1, x1 + 1):
        for yy in (y0 - 1, y1):
            put(x, yy, "#3f6a2a" if h2(x, yy, 15) > 0.3 else "#56852f", "hedge")
    for y in range(y0 - 1, y1 + 1):
        for xx in (x0 - 1, x1):
            put(xx, y, "#3f6a2a" if h2(xx, y, 16) > 0.3 else "#56852f", "hedge")


field(16, 142, 56, 170, True)
field(60, 142, 104, 170, False)
field(16, 174, 60, 200, False)
field(64, 174, 112, 200, True)
field(118, 150, 150, 186, True)
field(350, 52, 384, 78, False)      # Rivendell's gardens
field(776, 160, 812, 182, True)     # the farms of Rohan
field(816, 160, 842, 198, False)
field(776, 186, 812, 200, False)

# ------------------------------------------------------------------ 3. lakes: Lake Evendim (north-west), a pond near Fangorn
def lake(cx, cy, rx, ry, seed):
    for y in range(cy - ry - 3, cy + ry + 4):
        for x in range(cx - rx - 4, cx + rx + 5):
            d = ((x - cx) / rx) ** 2 + ((y - cy) / ry) ** 2
            wob = 0.12 * math.sin(x * 0.4 + seed) + 0.08 * math.sin(y * 0.9)
            if d < 1 + wob:
                c = "#3a78a0" if d > 0.55 else "#4a8ab4"
                if h2(x, y, 4) > 0.92 and d < 0.85:
                    c = "#8cc4e0"
                put(x, y, c, "water")
            elif d < 1.22 + wob:
                put(x, y, "#cdb27a" if h2(x, y, 5) > 0.4 else "#b89a62", "bank")


lake(98, 38, 42, 16, 1)
lake(452, 188, 16, 7, 2)

# ------------------------------------------------------------------ 4. the Brandywine
for y in range(AH):
    xc = river_x(y)
    for x in range(int(xc) - 10, int(xc) + 11):
        d = abs(x - xc)
        if d < 5.6:
            c = "#3f7fa8" if d > 3.4 else "#4b8fb8"
            if (int(x + y * 0.5) % 7 == 0 and h2(x, y, 6) > 0.4):
                c = "#8cc4e0"
            put(x, y, c, "water")
        elif d < 6.8:
            put(x, y, "#cdb27a" if h2(x, y, 7) > 0.5 else "#a88c58", "bank")
        elif d < 8.5 and kind[y][x] == "grass":
            put(x, y, "#3f6a2a")

# ------------------------------------------------------------------ 5. the road
road = road_samples(0.6)
for (lx, ly) in road:
    ax, ay = lx / PX, ly / PX
    for dy in range(-4, 5):
        for dx in range(-4, 5):
            x, y = int(round(ax + dx)), int(round(ay + dy))
            if not (0 <= x < AW and 0 <= y < AH) or kind[y][x] == "water":
                continue
            d = math.hypot(dx, dy * 1.25)
            if d <= 2.7:
                n = h2(x, y, 8)
                put(x, y, "#b8915c" if n > 0.55 else ("#a8824f" if n > 0.15 else "#c9a26a"), "road")
            elif d <= 3.7 and kind[y][x] != "road":
                put(x, y, "#7d5c36", "roadedge")
for (lx, ly) in road[::23]:
    x, y = int(lx / PX + rnd.uniform(-1.5, 1.5)), int(ly / PX + rnd.uniform(-1, 1))
    if 0 <= y < AH and 0 <= x < AW and kind[y][x] == "road":
        put(x, y, "#8a6a42")

# ------------------------------------------------------------------ 6. the bridge
by = None
for (lx, ly) in road:
    if abs(lx / PX - river_x(ly / PX)) < 0.8:
        by = ly / PX
        break
bx = river_x(by)
for y in range(int(by) - 4, int(by) + 5):
    for x in range(int(bx) - 10, int(bx) + 11):
        edge = y in (int(by) - 4, int(by) + 4)
        put(x, y, "#5e3e22" if edge else ("#9a6a3a" if (x % 3) else "#7e5530"), "bridge")
for x in range(int(bx) - 10, int(bx) + 11, 3):
    put(x, int(by) - 5, "#4a2f18"); put(x, int(by) + 5, "#4a2f18")

# ------------------------------------------------------------------ 7. the Misty Mountains (north band) and Erebor's foothills
ROCK_L, ROCK, ROCK_D, ROCK_DD, OUT_ = "#b2a898", "#958b7c", "#6f665c", "#564e46", "#2f2924"
SNOW, SNOW_D = "#f2f5f7", "#c9d3dc"


def mountain(px_, base, hw, ht, seed=0):
    top = base - ht
    for y in range(max(0, top), base + 1):
        t = (y - top) / max(1, ht)
        half = hw * t
        for x in range(int(px_ - half), int(px_ + half) + 1):
            if not (0 <= x < AW):
                continue
            right = x > px_ + (y - top) * 0.15 + 1.5 * math.sin(y * 0.7 + seed)
            n = h2(x, y, 11)
            c = (ROCK_D if n > 0.25 else ROCK_DD) if right else (ROCK_L if n > 0.35 else ROCK)
            if t < 0.3:
                c = SNOW_D if right else SNOW
                if 0.22 < t and h2(x, y, 12) > 0.5:
                    c = ROCK_L if not right else ROCK_D
            put(x, y, c, "rock")
        if 0 <= int(px_ - half) < AW:
            put(int(px_ - half), y, OUT_)
        if 0 <= int(px_ + half) < AW:
            put(int(px_ + half), y, OUT_)
    put(int(px_), top, OUT_)


peaks = []
x = 480
while x < 760:                      # back row
    peaks.append((x, rnd.randint(40, 50), rnd.randint(18, 26), rnd.randint(32, 46), x))
    x += rnd.randint(18, 26)
x = 490
while x < 750:                      # front row
    peaks.append((x, rnd.randint(56, 66), rnd.randint(16, 22), rnd.randint(24, 34), x))
    x += rnd.randint(22, 30)
x = 770
while x < 840:                      # Erebor's foothills, lower
    peaks.append((x, rnd.randint(40, 50), rnd.randint(14, 20), rnd.randint(18, 28), x))
    x += rnd.randint(20, 26)
for (px_, base, hw, ht, s) in sorted(peaks, key=lambda p: p[1]):
    mountain(px_, base, hw, ht, s)

# ------------------------------------------------------------------ 7b. the three mines
def mound(cx, base, hw, ht):
    """A grassy barrow mound."""
    for y in range(base - ht, base + 1):
        t = (y - (base - ht)) / ht
        half = hw * math.sqrt(max(0.0, t)) * 1.0
        for x in range(int(cx - half), int(cx + half) + 1):
            right = x > cx
            n = h2(x, y, 17)
            c = ("#4c7a32" if n > 0.4 else "#426d2b") if right else ("#6ea545" if n > 0.4 else "#62973d")
            put(x, y, c, "rock")
        put(int(cx - half), y, "#2f4a22"); put(int(cx + half), y, "#2f4a22")
    for k in range(3):                      # standing stones on top
        sx = int(cx - 8 + k * 8)
        for yy in range(base - ht - 4, base - ht + 2):
            put(sx, yy, "#9a958c" if k % 2 else "#b2ab9e")
        put(sx, base - ht - 5, "#5a554c")


def cave(cx, base, w, h, frame=True):
    """A dark mine entrance with a timber frame, a rail and a heap of ore."""
    for y in range(base - h, base + 1):
        t = (y - (base - h)) / h
        half = w / 2 * min(1.0, math.sqrt(t * 1.6))
        for x in range(int(cx - half), int(cx + half) + 1):
            put(x, y, "#120d0a" if t > 0.25 else "#1d1612", "cave")
    if frame:
        for y in range(base - h - 1, base + 1):
            put(int(cx - w / 2) - 1, y, "#7a5430"); put(int(cx - w / 2) - 2, y, "#5e3e22")
            put(int(cx + w / 2) + 1, y, "#7a5430"); put(int(cx + w / 2) + 2, y, "#5e3e22")
        for x in range(int(cx - w / 2) - 3, int(cx + w / 2) + 4):
            put(x, base - h - 1, "#7a5430"); put(x, base - h - 2, "#5e3e22")
    for y in range(base + 1, base + 7):     # the rail, out of the mouth
        put(int(cx - 2), y, "#6b6258"); put(int(cx + 2), y, "#6b6258")
        if y % 2 == 0:
            for x in range(int(cx - 3), int(cx + 4)):
                put(x, y, "#5e3e22")
    for (dx, dy) in [(7, 3), (8, 2), (9, 3), (10, 4), (8, 4), (9, 4), (7, 4), (11, 5), (6, 5)]:   # the ore heap
        c = "#8a857c" if (dx + dy) % 3 else ("#d9a441" if dx % 2 else "#b8c4cc")
        put(int(cx + w / 2) + dx, base + dy, c, "rock")


def doors(cx, base):
    """The Doors of Durin: a tall arch cut into the rock, two pillars, a faint silver line."""
    w, h = 14, 18
    for y in range(base - h, base + 1):
        for x in range(cx - w // 2 - 3, cx + w // 2 + 4):
            put(x, y, "#6f665c" if h2(x, y, 18) > 0.4 else "#5f574e", "rock")
    for y in range(base - h + 3, base + 1):
        t = (y - (base - h + 3)) / (h - 3)
        half = (w / 2 - 1) * min(1.0, math.sqrt(t * 2.2))
        for x in range(int(cx - half), int(cx + half) + 1):
            put(x, y, "#141015", "cave")
        put(int(cx - half) - 1, y, "#c9d3dc" if y % 3 else "#9fb0c2")
        put(int(cx + half) + 1, y, "#c9d3dc" if y % 3 else "#9fb0c2")
    for side in (-1, 1):
        px_ = cx + side * (w // 2 + 2)
        for y in range(base - h + 2, base + 1):
            put(px_, y, "#b2a898"); put(px_ + side, y, "#8a8178")
    put(cx, base - h + 6, "#e6eef5"); put(cx - 1, base - h + 7, "#e6eef5"); put(cx + 1, base - h + 7, "#e6eef5")
    for y in range(base + 1, base + 5):     # steps
        for x in range(cx - w // 2 + y - base, cx + w // 2 - y + base + 1):
            put(x, y, "#9a958c" if y % 2 else "#857f75", "rock")


mound(160, 36, 22, 20)          # the Barrow-downs (logical ~480, 108)
cave(160, 36, 10, 9, frame=False)
doors(567, 66)                  # the Doors of Durin, at the mountains' foot (~1700, 198)
cave(865, 50, 10, 12)           # Erebor's mine (~2595, 150)

# ------------------------------------------------------------------ 8. trees
def conifer(x, y, big=False):
    h = 12 if big else 9
    for i in range(h):
        w = int((i + 1) * (0.45 if big else 0.5))
        for dx in range(-w, w + 1):
            c = "#2f5a2a" if dx > 0 else ("#4a7f37" if dx < 0 else "#3c6d31")
            if i % 3 == 2 and abs(dx) == w:
                c = "#1f3a1c"
            put(x + dx, y - h + i, c, "tree")
        put(x - w - 1, y - h + i, "#1f3a1c"); put(x + w + 1, y - h + i, "#1f3a1c")
    put(x, y - h - 1, "#1f3a1c")
    put(x, y, "#5a3a20"); put(x, y + 1, "#5a3a20"); put(x + 1, y + 1, "#2a4a22")


def oak(x, y, pal):
    r = 5.0
    for dy in range(-7, 4):
        for dx in range(-6, 7):
            d = math.hypot(dx, dy * 1.1)
            if d < r:
                c = pal[0]
                if dx + dy > 2:
                    c = pal[1]
                if dx + dy < -4 and h2(x + dx, y + dy, 14) > 0.4:
                    c = pal[2]
                put(x + dx, y - 5 + dy, c, "tree")
            elif d < r + 0.9:
                put(x + dx, y - 5 + dy, pal[3])
    for k in range(3):
        put(x, y - k, "#5a3a20")
    put(x + 1, y, "#2a4a22"); put(x - 1, y, "#2a4a22")


GREEN = ("#4f8a36", "#3c6d2c", "#6aa645", "#24421c")
DARK = ("#3a6b2c", "#2c5424", "#4f8a36", "#18301a")     # the Old Forest and Fangorn: older, darker
AUTUMN = ("#c9772f", "#a85a22", "#e3a04a", "#6e3a14")
trees = []


def forest(x0, x1, y0, y1, n, mix=0.5, autumn=0.0, dark=False):
    for _ in range(n):
        x, y = rnd.uniform(x0, x1), rnd.uniform(y0, y1)
        k = "c" if rnd.random() < mix else ("a" if rnd.random() < autumn else ("d" if dark else "o"))
        trees.append((int(x), int(y), k))


forest(190, 300, 8, 80, 150, 0.35, 0.05, dark=True)   # the Old Forest
forest(160, 200, 50, 100, 30, 0.4, dark=True)
forest(250, 330, 150, 210, 90, 0.5, 0.15)            # south woods past Bree
forest(420, 480, 120, 205, 110, 0.3, 0.1, dark=True) # Fangorn
forest(470, 500, 90, 130, 18, 0.9)                   # pines under the mountains
forest(840, 900, 10, 90, 60, 0.85)                   # pines by Erebor
forest(560, 640, 140, 210, 30, 0.3, 0.3)             # copses on the plains
forest(760, 860, 150, 210, 40, 0.4, 0.2)
forest(360, 400, 10, 60, 30, 0.6)
for _ in range(90):
    trees.append((rnd.randrange(6, AW - 6), rnd.randrange(8, AH - 2), rnd.choice("coa")))


def free(x, y):
    for dy in range(-12, 3):
        for dx in range(-7, 8):
            xx, yy = x + dx, y + dy
            if 0 <= xx < AW and 0 <= yy < AH and kind[yy][xx] in ("road", "roadedge", "water", "bridge", "rock", "field", "bank", "hedge"):
                return False
    return True


for (x, y, k) in sorted(trees, key=lambda t: t[1]):
    if free(x, y) and clear_of_buildings(x, y, 10):
        if k == "c":
            conifer(x, y, rnd.random() < 0.4)
        else:
            oak(x, y, {"a": AUTUMN, "d": DARK}.get(k, GREEN))

for _ in range(120):
    x, y = rnd.randrange(AW - 1), rnd.randrange(AH - 1)
    if kind[y][x] == "grass" and clear_of_buildings(x, y):
        put(x, y, "#9a958c"); put(x + 1, y, "#7a756c"); put(x, y + 1, "#5a554c"); put(x + 1, y + 1, "#5a554c")


# ------------------------------------------------------------------ PNG
def png(path, rows, w, h):
    raw = bytearray()
    for r in rows:
        raw.append(0)
        raw.extend(r)

    def chunk(t, d):
        c = struct.pack(">I", len(d)) + t + d
        return c + struct.pack(">I", zlib.crc32(t + d) & 0xFFFFFFFF)
    data = (b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", struct.pack(">IIBBBBB", w, h, 8, 6, 0, 0, 0))
            + chunk(b"IDAT", zlib.compress(bytes(raw), 9)) + chunk(b"IEND", b""))
    open(path, "wb").write(data)


for f in os.listdir(OUT):
    if f.endswith(".png"):
        os.remove(os.path.join(OUT, f))
tw = AW // TILES
for t in range(TILES):
    rows = []
    for y in range(AH):
        line = bytearray()
        for x in range(t * tw, min(AW, (t + 1) * tw + 1)):      # one art px of overlap hides the seam
            line.extend(bytes(img[y][x]) * SCALE)
        for _ in range(SCALE):
            rows.append(bytes(line))
    png(os.path.join(OUT, f"jour-{t}.png"), rows, len(rows[0]) // 4, AH * SCALE)

# the minimap: one device px per 2 art px, averaged
MS = 2
mrows = []
for y in range(0, AH - MS + 1, MS):
    line = bytearray()
    for x in range(0, AW - MS + 1, MS):
        acc = [0, 0, 0]
        for dy in range(MS):
            for dx in range(MS):
                c = img[y + dy][x + dx]
                acc[0] += c[0]; acc[1] += c[1]; acc[2] += c[2]
        line.extend(bytes([a // (MS * MS) for a in acc] + [255]))
    mrows.append(bytes(line))
png(os.path.join(OUT, "minicarte.png"), mrows, AW // MS, len(mrows))

with open(os.path.join(MOD, "data", "terre-data.js"), "w") as f:
    f.write("// Generated by tools/terre.py: the world's size, its tiles, the road and the bridge (world px).\n")
    f.write(f"export const WORLD = {json.dumps({'w': WW, 'h': WH, 'tiles': TILES, 'tile': WW // TILES, 'mini': [AW // MS, len(mrows)]})};\n")
    f.write(f"export const ROAD = {json.dumps([[round(x), round(y)] for (x, y) in road_samples(6)])};\n")
    f.write(f"export const BRIDGE = {json.dumps([round(bx * PX), round(by * PX)])};\n")
print("terrain written", OUT)
