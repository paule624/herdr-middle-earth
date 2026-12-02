#!/usr/bin/env python3
"""Middle-earth: paints the map's ground in pixel art and writes terre-data.js (world size,
tiles, road, bridge) for the mod. Pure Python (zlib PNG writer), no dependencies.

Run: python3 -I terre.py <mod folder>
The world is 3000 x 640 logical px; one art pixel is 3 logical px, saved at 2x (6 device px),
in 6 tiles of 500 px, plus a small minimap.

West to east: the Shire's fields, Bree, the Old Forest and Lake Evendim to the north, the
Brandywine and its bridge, Rivendell's valley under the Misty Mountains, Fangorn to the south,
the plains, Erebor's foothills, and Minas Tirith at the road's end.

The grid, the noise and the road are in terrain.py, the fields, lakes and mountains in relief.py, the
trees in arbres.py. This file paints them in order (they share one sequence of random draws) and
writes the tiles.
"""
import json, math, os, struct, sys, zlib

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from terrain import (AH, AW, PX, SCALE, TILES, WH, WW, clear_of_buildings, h2, img, kind, put, river_x, rnd,  # noqa: E402
                     road_samples, vnoise)
from relief import cave, doors, field, lake, mound, mountain  # noqa: E402
from arbres import AUTUMN, DARK, GREEN, conifer, forest, free, oak, trees  # noqa: E402, F401

MOD = sys.argv[1]
OUT = os.path.join(MOD, "art", "terre")
os.makedirs(OUT, exist_ok=True)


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
mound(160, 36, 22, 20)          # the Barrow-downs (logical ~480, 108)
cave(160, 36, 10, 9, frame=False)
doors(567, 66)                  # the Doors of Durin, at the mountains' foot (~1700, 198)
cave(865, 50, 10, 12)           # Erebor's mine (~2595, 150)

# ------------------------------------------------------------------ 8. trees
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
