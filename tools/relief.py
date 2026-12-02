"""Middle-earth: what terre.py lays on the grass: hedged fields, lakes, mountains, the barrow mound,
the mines' mouths and the Doors of Durin.
"""
import math

from terrain import AW, h2, put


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
