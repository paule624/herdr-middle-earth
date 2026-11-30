#!/usr/bin/env python3
"""Middle-earth: draws the banners, charges and ornaments of the mod (SVG).

Run: python3 -I gen.py <mod folder>   (writes <mod>/art/*.svg)
Original art, seeded so a rebuild gives the same pictures.
"""
import math, os, random, sys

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


# ---------------------------------------------------------------- parchment
def parchment():
    w, h = 1600, 240
    body = f'''
<defs>
  <linearGradient id="g" x1="0" y1="0" x2="0" y2="1">
    <stop offset="0" stop-color="#efe0ba"/><stop offset="0.55" stop-color="#e8d4a6"/><stop offset="1" stop-color="#dcc28d"/>
  </linearGradient>
  <radialGradient id="v" cx="0.5" cy="0.5" r="0.75">
    <stop offset="0.55" stop-color="#7a5326" stop-opacity="0"/><stop offset="1" stop-color="#7a5326" stop-opacity="0.55"/>
  </radialGradient>
  <filter id="grain" x="0" y="0" width="100%" height="100%">
    <feTurbulence type="fractalNoise" baseFrequency="0.9" numOctaves="2" seed="7"/>
    <feColorMatrix type="matrix" values="0 0 0 0 0.36  0 0 0 0 0.24  0 0 0 0 0.10  0 0 0 0.22 0"/>
  </filter>
  <filter id="stain" x="0" y="0" width="100%" height="100%">
    <feTurbulence type="fractalNoise" baseFrequency="0.006 0.03" numOctaves="3" seed="3"/>
    <feColorMatrix type="matrix" values="0 0 0 0 0.55  0 0 0 0 0.38  0 0 0 0 0.16  0 0 0 1.4 -0.55"/>
  </filter>
</defs>
<rect width="{w}" height="{h}" fill="url(#g)"/>
<rect width="{w}" height="{h}" filter="url(#stain)" opacity="0.5"/>
<rect width="{w}" height="{h}" filter="url(#grain)"/>
<rect width="{w}" height="{h}" fill="url(#v)"/>
'''
    save("parchemin.svg", w, h, body, 'preserveAspectRatio="none"')


# ---------------------------------------------------------------- mountains
def peak(rnd, cx, base, hw, ht, snow=True):
    """One mountain: lit left face, hatched shadow face, snow cap, ink outline."""
    top = (cx + rnd.uniform(-hw * 0.15, hw * 0.15), base - ht)
    L = (cx - hw, base)
    R = (cx + hw, base)
    # a ridge line from the top down to the base, a bit right of centre
    ridge = (cx + hw * rnd.uniform(0.05, 0.3), base)
    mid = ((top[0] + ridge[0]) / 2 + rnd.uniform(-4, 4), (top[1] + ridge[1]) / 2)
    out = []
    out.append(f'<path d="M{f(L[0])},{f(L[1])} L{f(top[0])},{f(top[1])} L{f(mid[0])},{f(mid[1])} L{f(ridge[0])},{f(ridge[1])} Z" fill="#efe1bd"/>')
    out.append(f'<path d="M{f(top[0])},{f(top[1])} L{f(R[0])},{f(R[1])} L{f(ridge[0])},{f(ridge[1])} L{f(mid[0])},{f(mid[1])} Z" fill="#b8956a"/>')
    # hatching on the shadow face
    n = int(hw / 4)
    for i in range(n):
        t = (i + 1) / (n + 1)
        x0 = top[0] + (R[0] - top[0]) * t
        y0 = top[1] + (R[1] - top[1]) * t
        x1 = x0 - rnd.uniform(5, 11)
        y1 = y0 + rnd.uniform(6, 12)
        if y1 > base - 1:
            continue
        out.append(f'<path d="M{f(x0-1)},{f(y0+1)} L{f(x1)},{f(y1)}" stroke="{INK_SOFT}" stroke-width="1" stroke-linecap="round" opacity="0.8"/>')
    if snow and ht > 34:
        s = ht * 0.28
        lx = top[0] - (top[0] - L[0]) * s / ht
        rx = top[0] + (R[0] - top[0]) * s / ht
        y = top[1] + s
        jag = []
        steps = 5
        for i in range(steps + 1):
            x = rx + (lx - rx) * i / steps
            yy = y + (rnd.uniform(-3, 4) if 0 < i < steps else 0)
            jag.append(f"L{f(x)},{f(yy)}")
        out.append(f'<path d="M{f(top[0])},{f(top[1])} L{f(rx)},{f(y)} {" ".join(jag)} Z" fill="{SNOW}"/>')
    out.append(f'<path d="M{f(L[0])},{f(L[1])} L{f(top[0])},{f(top[1])} L{f(R[0])},{f(R[1])}" fill="none" stroke="{INK}" stroke-width="1.8" stroke-linejoin="round" stroke-linecap="round"/>')
    out.append(f'<path d="M{f(top[0])},{f(top[1])} L{f(mid[0])},{f(mid[1])} L{f(ridge[0])},{f(ridge[1]-2)}" fill="none" stroke="{INK}" stroke-width="1.1" stroke-linecap="round" opacity="0.85"/>')
    return out


def range_svg(name, w, h, peaks, seed):
    rnd = random.Random(seed)
    body = []
    # far row first (smaller, paler), then the near row
    for (cx, hw, ht, far) in sorted(peaks, key=lambda p: (not p[3], p[0])):
        base = h - (12 if far else 2)
        g = peak(rnd, cx, base, hw, ht)
        if far:
            body.append(f'<g opacity="0.78">{"".join(g)}</g>')
        else:
            body.extend(g)
    # foothill strokes
    for i in range(int(w / 18)):
        x = rnd.uniform(6, w - 6)
        body.append(f'<path d="M{f(x-6)},{f(h-2)} q6,-6 12,0" fill="none" stroke="{INK_SOFT}" stroke-width="1" opacity="0.7"/>')
    save(name, w, h, "".join(body))


# ---------------------------------------------------------------- trees and forests
def conifer(x, y, s, rnd):
    hgt = 20 * s
    wid = 7 * s
    tiers = 3
    out = [f'<path d="M{f(x)},{f(y)} L{f(x)},{f(y-4*s)}" stroke="{INK}" stroke-width="{f(1.4*s)}"/>']
    for i in range(tiers):
        ty = y - 4 * s - i * hgt * 0.26
        tw = wid * (1 - i * 0.22)
        th = hgt * 0.42
        col = rnd.choice(["#6f7f45", "#677a40", "#7b8a4c"])
        out.append(f'<path d="M{f(x-tw)},{f(ty)} L{f(x)},{f(ty-th)} L{f(x+tw)},{f(ty)} Z" fill="{col}" stroke="{INK}" stroke-width="1.1" stroke-linejoin="round"/>')
        out.append(f'<path d="M{f(x+1)},{f(ty-th+3)} L{f(x+tw-1.5)},{f(ty-0.6)}" stroke="#3f4a25" stroke-width="{f(1.6*s)}" opacity="0.35"/>')
    return out


def leafy(x, y, s, rnd):
    r = 7 * s
    col = rnd.choice(["#8e9c58", "#869652", "#9aa763"])
    out = [f'<path d="M{f(x)},{f(y)} L{f(x)},{f(y-r)}" stroke="{INK}" stroke-width="{f(1.5*s)}"/>']
    blobs = [(-0.55, -1.25, 0.7), (0.5, -1.3, 0.7), (0, -1.75, 0.8), (0, -1.15, 0.75)]
    d = []
    for (dx, dy, rr) in blobs:
        d.append(f'<circle cx="{f(x+dx*r)}" cy="{f(y+dy*r)}" r="{f(rr*r)}"/>')
    out.append(f'<g fill="{col}" stroke="{INK}" stroke-width="1.1">{"".join(d)}</g>')
    out.append(f'<g fill="{col}">{"".join(d)}</g>')  # hide inner outlines
    out.append(f'<path d="M{f(x+0.2*r)},{f(y-2.2*r)} a{f(0.6*r)},{f(0.6*r)} 0 0 1 {f(0.7*r)},{f(0.9*r)}" fill="none" stroke="#56622f" stroke-width="{f(1.8*s)}" opacity="0.4"/>')
    return out


def forest(name, w, h, n, seed, mix=0.55):
    rnd = random.Random(seed)
    pts = []
    tries = 0
    while len(pts) < n and tries < n * 50:
        tries += 1
        x = rnd.uniform(10, w - 10)
        y = rnd.uniform(26, h - 3)
        # an elliptical blob
        if ((x - w / 2) / (w / 2 - 8)) ** 2 + ((y - h * 0.6) / (h * 0.45)) ** 2 > 1:
            continue
        if any(abs(x - a) < 8 and abs(y - b) < 5 for a, b in pts):
            continue
        pts.append((x, y))
    body = []
    for (x, y) in sorted(pts, key=lambda p: p[1]):
        s = rnd.uniform(0.8, 1.15)
        body.extend(conifer(x, y, s, rnd) if rnd.random() < mix else leafy(x, y, s, rnd))
    save(name, w, h, "".join(body))


# ---------------------------------------------------------------- buildings (map vignettes)
STONE = "#d6c49a"
STONE_D = "#a88d5f"
ROOF = "#a4432c"
ROOF_D = "#7c2f1f"
SLATE = "#4f5b6b"
WIN = "#2b1d12"


def auberge():
    w, h = 96, 78
    b = f'''
<path d="M6,74 Q48,68 90,74" stroke="{INK_SOFT}" stroke-width="1.2" fill="none"/>
<rect x="16" y="40" width="52" height="33" fill="#e7d6ad" stroke="{INK}" stroke-width="1.6"/>
<path d="M16,40 L68,40 M16,52 L68,52 M30,40 L30,73 M54,40 L54,73 M16,40 L30,52 M54,52 L68,40" stroke="#6b4a2c" stroke-width="2.2"/>
<path d="M10,42 L28,18 L58,18 L74,42 Z" fill="{ROOF}" stroke="{INK}" stroke-width="1.6" stroke-linejoin="round"/>
<path d="M28,18 L22,42 M38,18 L36,42 M48,18 L50,42 M58,18 L64,42" stroke="{ROOF_D}" stroke-width="1.2" opacity="0.8"/>
<rect x="52" y="8" width="8" height="16" fill="{STONE}" stroke="{INK}" stroke-width="1.4"/>
<rect x="36" y="58" width="12" height="15" rx="5" fill="{WIN}" stroke="{INK}" stroke-width="1.2"/>
<rect x="20" y="56" width="7" height="7" fill="#f2c25a" stroke="{INK}" stroke-width="1.1"/>
<rect x="57" y="56" width="7" height="7" fill="#f2c25a" stroke="{INK}" stroke-width="1.1"/>
<path d="M68,48 L84,48 M80,48 L80,74" stroke="{INK}" stroke-width="1.8"/>
<rect x="72" y="50" width="12" height="9" fill="#c98b3a" stroke="{INK}" stroke-width="1.1"/>
<circle cx="78" cy="54.5" r="2.2" fill="{INK}"/>
'''
    save("auberge.svg", w, h, b)


def tour():
    w, h = 56, 112
    b = f'''
<path d="M4,108 Q28,103 52,108" stroke="{INK_SOFT}" stroke-width="1.2" fill="none"/>
<path d="M16,106 L19,38 L37,38 L40,106 Z" fill="{STONE}" stroke="{INK}" stroke-width="1.6" stroke-linejoin="round"/>
<path d="M30,40 L33,106 L40,106 L37,38 Z" fill="{STONE_D}" opacity="0.7"/>
<path d="M17,60 L39,60 M17.5,82 L39.5,82 M24,38 L23,60 M31,60 L32,82 M24,82 L23,106" stroke="{INK_SOFT}" stroke-width="0.9" opacity="0.8"/>
<path d="M13,38 L43,38 L43,32 L13,32 Z" fill="{STONE}" stroke="{INK}" stroke-width="1.5"/>
<path d="M14,32 L28,4 L42,32 Z" fill="{SLATE}" stroke="{INK}" stroke-width="1.6" stroke-linejoin="round"/>
<path d="M28,4 L33,32 L42,32 Z" fill="#36404d"/>
<path d="M28,4 L28,-2" stroke="{INK}" stroke-width="1.4"/>
<circle cx="28" cy="2" r="2.4" fill="#f2c25a" stroke="{INK}" stroke-width="0.9"/>
<path d="M25,50 Q28,44 31,50 L31,56 L25,56 Z" fill="#f2c25a" stroke="{INK}" stroke-width="1.1"/>
<path d="M25,72 Q28,66 31,72 L31,77 L25,77 Z" fill="{WIN}" stroke="{INK}" stroke-width="1.1"/>
<path d="M23,106 L23,96 Q28,89 33,96 L33,106" fill="{WIN}" stroke="{INK}" stroke-width="1.2"/>
'''
    save("tour.svg", w, h, b)


def citadelle():
    w, h = 170, 118
    t = []
    # hill
    t.append(f'<path d="M2,116 Q40,88 85,86 Q132,88 168,116 Z" fill="#cdb98a" stroke="{INK}" stroke-width="1.5"/>')
    for i in range(14):
        x = 14 + i * 11
        t.append(f'<path d="M{x},{112 - abs(7 - i) * 1.2:.1f} l5,-5" stroke="{INK_SOFT}" stroke-width="1" opacity="0.7"/>')
    # wall with crenels
    t.append(f'<path d="M28,92 L28,70 L142,70 L142,92 Q85,98 28,92 Z" fill="{STONE}" stroke="{INK}" stroke-width="1.6"/>')
    cren = "".join(f'<rect x="{28 + i * 12}" y="65" width="7" height="6" fill="{STONE}" stroke="{INK}" stroke-width="1.2"/>' for i in range(10))
    t.append(cren)
    # gate
    t.append(f'<path d="M76,93 L76,80 Q85,70 94,80 L94,93 Z" fill="{WIN}" stroke="{INK}" stroke-width="1.4"/>')
    t.append(f'<path d="M79,93 L79,80 M85,93 L85,76 M91,93 L91,80" stroke="#5b4026" stroke-width="1"/>')
    # towers
    def tower(x, top, wdt, roof):
        s = [f'<rect x="{x}" y="{top}" width="{wdt}" height="{92 - top}" fill="{STONE}" stroke="{INK}" stroke-width="1.6"/>',
             f'<rect x="{x + wdt * 0.62:.1f}" y="{top}" width="{wdt * 0.38:.1f}" height="{92 - top}" fill="{STONE_D}" opacity="0.55"/>',
             f'<path d="M{x - 3},{top} L{x + wdt / 2:.1f},{top - roof} L{x + wdt + 3},{top} Z" fill="{SLATE}" stroke="{INK}" stroke-width="1.5" stroke-linejoin="round"/>',
             f'<rect x="{x + wdt / 2 - 2.5:.1f}" y="{top + 10}" width="5" height="8" rx="2.5" fill="#f2c25a" stroke="{INK}" stroke-width="1"/>']
        return "".join(s)
    t.append(tower(20, 52, 18, 22))
    t.append(tower(132, 52, 18, 22))
    t.append(tower(52, 40, 20, 26))
    t.append(tower(98, 40, 20, 26))
    # keep
    t.append(f'<rect x="72" y="26" width="26" height="46" fill="{STONE}" stroke="{INK}" stroke-width="1.6"/>')
    t.append(f'<rect x="88" y="26" width="10" height="46" fill="{STONE_D}" opacity="0.55"/>')
    t.append(f'<path d="M68,26 L85,-2 L102,26 Z" fill="{SLATE}" stroke="{INK}" stroke-width="1.6" stroke-linejoin="round"/>')
    t.append(f'<path d="M85,-2 L92,26 L102,26 Z" fill="#36404d"/>')
    t.append(f'<rect x="81" y="36" width="8" height="12" rx="4" fill="#f2c25a" stroke="{INK}" stroke-width="1.1"/>')
    # pennants
    for (x, y) in [(29, 30), (85, 0), (141, 30), (62, 14), (108, 14)]:
        t.append(f'<path d="M{x},{y} L{x},{y - 14}" stroke="{INK}" stroke-width="1.2"/>')
        t.append(f'<path d="M{x},{y - 14} L{x + 11},{y - 11} L{x},{y - 8} Z" fill="#b8312a" stroke="{INK}" stroke-width="0.8"/>')
    save("citadelle.svg", w, h + 4, f'<g transform="translate(0,16)">{"".join(t)}</g>', 'overflow="visible"')


def ruines():
    w, h = 84, 64
    b = f'''
<path d="M4,60 Q42,55 80,60" stroke="{INK_SOFT}" stroke-width="1.2" fill="none"/>
<path d="M10,60 L10,26 L14,22 L18,28 L18,60 Z" fill="{STONE}" stroke="{INK}" stroke-width="1.5" stroke-linejoin="round"/>
<path d="M30,60 L30,14 Q41,0 52,14 L52,22 L48,26 L50,32 L46,36 L46,60" fill="none" stroke="{INK}" stroke-width="1.6" stroke-linejoin="round"/>
<path d="M30,60 L30,14 Q41,0 52,14 L52,22 L48,26 L50,32 L46,36 L46,60 L40,60 L40,26 Q41,20 36,24 L36,60 Z" fill="{STONE}" stroke="{INK}" stroke-width="1.5" stroke-linejoin="round"/>
<path d="M62,60 L62,40 L68,36 L72,42 L72,60 Z" fill="{STONE_D}" stroke="{INK}" stroke-width="1.4" stroke-linejoin="round"/>
<path d="M20,60 l4,-4 l5,3 l3,-2 l2,3" fill="none" stroke="{INK}" stroke-width="1.2"/>
<path d="M54,58 q3,-6 6,0 M74,58 q3,-5 6,0" fill="none" stroke="#56622f" stroke-width="1.4"/>
<path d="M33,30 q3,-2 4,2 M44,44 q3,-3 5,1" fill="none" stroke="#56622f" stroke-width="1.2"/>
'''
    save("ruines.svg", w, h, b)


def lac():
    w, h = 180, 62
    rnd = random.Random(11)
    b = [f'<path d="M14,30 C20,8 70,4 100,10 C140,4 172,18 166,34 C160,54 110,58 80,54 C40,60 8,50 14,30 Z" fill="#9fb6b0" stroke="{INK}" stroke-width="1.6"/>',
         f'<path d="M22,30 C28,14 70,12 98,16 C134,12 160,22 156,34 C150,48 110,50 80,48 C46,52 18,44 22,30 Z" fill="#b5c8c0" opacity="0.8"/>']
    for i in range(9):
        x = rnd.uniform(34, 140)
        y = rnd.uniform(22, 44)
        b.append(f'<path d="M{f(x)},{f(y)} q4,-3 8,0 q4,3 8,0" fill="none" stroke="#5f7d7a" stroke-width="1.1" stroke-linecap="round"/>')
    for x in (16, 24, 160, 168):
        b.append(f'<path d="M{x},38 l0,-12 M{x+3},38 l1,-9 M{x-3},38 l-1,-8" stroke="#56622f" stroke-width="1.2" stroke-linecap="round"/>')
    save("lac.svg", w, h, "".join(b))


def serpent():
    """A small lake serpent, three coils and a head: an old-map ornament."""
    w, h = 70, 34
    b = f'''
<g fill="#5f7a5a" stroke="{INK}" stroke-width="1.3" stroke-linejoin="round">
<path d="M6,28 Q12,12 18,28 Z"/><path d="M24,28 Q31,10 38,28 Z"/>
<path d="M44,28 Q46,10 54,8 Q64,6 66,13 Q60,12 58,16 Q55,20 52,28 Z"/>
</g>
<circle cx="59" cy="11" r="1.3" fill="#f2c25a"/>
<path d="M66,13 l3,2" stroke="#b8312a" stroke-width="1.2"/>
<path d="M2,29 q6,3 12,0 q6,-3 12,0 q6,3 12,0 q6,-3 12,0 q6,3 16,0" fill="none" stroke="#5f7d7a" stroke-width="1.1"/>
'''
    save("serpent.svg", w, h, b)


def pont():
    w, h = 70, 30
    b = f'''
<path d="M2,24 L68,24 L68,14 L2,14 Z" fill="{STONE}" stroke="{INK}" stroke-width="1.4"/>
<path d="M10,24 Q20,10 30,24 Z M40,24 Q50,10 60,24 Z" fill="#7fa3a4" stroke="{INK}" stroke-width="1.2"/>
<path d="M2,14 L68,14 M2,11 L68,11" stroke="{INK}" stroke-width="1.2"/>
'''
    save("pont.svg", w, h, b)


def feu(name, seed):
    rnd = random.Random(seed)
    w, h = 34, 34
    j = lambda a: a + rnd.uniform(-1.6, 1.6)
    b = f'''
<path d="M5,30 L29,24 M5,24 L29,30" stroke="#6b4a2c" stroke-width="3.2" stroke-linecap="round"/>
<path d="M17,{j(4)} C{j(25)},{j(13)} {j(26)},22 17,28 C{j(8)},22 {j(9)},{j(14)} {j(13)},{j(10)} C{j(13)},{j(15)} {j(15)},16 17,{j(4)} Z" fill="#e8742a" stroke="{INK}" stroke-width="1.1"/>
<path d="M17,{j(13)} C{j(22)},{j(19)} 21,25 17,27 C13,25 {j(12)},21 17,{j(13)} Z" fill="#f6c24a"/>
'''
    save(name, w, h, b)


def fumee():
    save("fumee.svg", 14, 14, '<circle cx="7" cy="7" r="6" fill="#efe6d4" stroke="#8a7a62" stroke-width="1" opacity="0.85"/>')


def oiseau():
    save("oiseau.svg", 16, 8, f'<path d="M1,6 Q4,1 8,5 Q12,1 15,6" fill="none" stroke="{INK}" stroke-width="1.4" stroke-linecap="round"/>')


def dragon():
    """A wyvern in flight, ink silhouette with a wash: original drawing."""
    w, h = 96, 54
    b = f'''
<g stroke="{INK}" stroke-width="1.4" stroke-linejoin="round" stroke-linecap="round">
<path d="M40,30 L22,6 L30,10 L34,4 L38,12 L44,6 L46,16 L52,26 Z" fill="#8c3a2c"/>
<path d="M50,28 L70,4 L68,14 L76,10 L72,20 L82,18 L62,32 Z" fill="#7a3125"/>
<path d="M14,34 Q30,26 48,28 Q62,26 70,30 Q78,28 84,24 L90,22 L86,28 L92,30 L84,32 Q76,36 66,36 Q52,40 40,38 Q26,40 14,34 Z" fill="#9b4532"/>
<path d="M14,34 Q6,36 2,44 Q8,40 14,42 Q10,38 18,36" fill="#9b4532"/>
</g>
<circle cx="85" cy="26" r="1.2" fill="#f2c25a"/>
<path d="M44,36 l-3,8 M56,36 l2,8" stroke="{INK}" stroke-width="1.6" stroke-linecap="round"/>
'''
    save("dragon.svg", w, h, b)


# ---------------------------------------------------------------- compass rose
def rose():
    S = 120
    c = S / 2
    out = [f'<circle cx="{c}" cy="{c}" r="54" fill="none" stroke="{INK}" stroke-width="1.4"/>',
           f'<circle cx="{c}" cy="{c}" r="50" fill="none" stroke="{INK}" stroke-width="0.8"/>']
    for i in range(32):
        a = i * math.pi / 16
        r0 = 50
        r1 = 46 if i % 2 else 43
        out.append(f'<path d="M{f(c+r0*math.cos(a))},{f(c+r0*math.sin(a))} L{f(c+r1*math.cos(a))},{f(c+r1*math.sin(a))}" stroke="{INK}" stroke-width="0.9"/>')

    def point(angle, length, width, light, dark):
        a = angle
        tip = (c + length * math.cos(a), c + length * math.sin(a))
        l = (c + width * math.cos(a - math.pi / 2), c + width * math.sin(a - math.pi / 2))
        r = (c + width * math.cos(a + math.pi / 2), c + width * math.sin(a + math.pi / 2))
        return (f'<path d="M{f(c)},{f(c)} L{f(tip[0])},{f(tip[1])} L{f(l[0])},{f(l[1])} Z" fill="{light}" stroke="{INK}" stroke-width="1"/>'
                f'<path d="M{f(c)},{f(c)} L{f(tip[0])},{f(tip[1])} L{f(r[0])},{f(r[1])} Z" fill="{dark}" stroke="{INK}" stroke-width="1"/>')
    for i in range(8):
        out.append(point(i * math.pi / 4 + math.pi / 8, 30, 5, "#efe1bd", "#b8956a"))
    for i in range(4):
        out.append(point(i * math.pi / 2 + math.pi / 4, 38, 7, "#e9d9b4", "#8a6334"))
    for i in range(4):
        out.append(point(i * math.pi / 2 - math.pi / 2, 52, 9, "#f2c25a" if i == 0 else "#efe1bd", "#b8312a" if i == 0 else "#6b4c2c"))
    out.append(f'<circle cx="{c}" cy="{c}" r="5" fill="#f2c25a" stroke="{INK}" stroke-width="1.2"/>')
    out.append(f'<path d="M{c-4},{c-62} L{c-4},{c-70} L{c+4},{c-62} L{c+4},{c-70}" fill="none" stroke="{INK}" stroke-width="1.6" stroke-linejoin="round"/>')
    save("rose.svg", S, S + 20, f'<g transform="translate(0,18)">{"".join(out)}</g>', 'overflow="visible"')


# ---------------------------------------------------------------- hero medallions
GOLD = "#d9a441"
GOLD_D = "#6b4a1c"
IVORY = "#f3e6c4"
CLASSES = {
    "mage": "#34477e",
    "guerrier": "#8a2f2a",
    "rodeur": "#3c6436",
    "pretre": "#d9ceb0",
    "artificier": "#6e4b2a",
    "voleur": "#3a3242",
}


def emblem(cls):
    e = IVORY if cls != "pretre" else "#6b4a1c"
    k = f'stroke="{INK}" stroke-width="0.9" stroke-linejoin="round"'
    if cls == "mage":
        return (f'<path d="M18,38 L28,14" stroke="{e}" stroke-width="3" stroke-linecap="round"/>'
                f'<path d="M28,7 L29.8,11.6 L34.6,11.8 L30.8,14.8 L32.2,19.4 L28,16.8 L23.8,19.4 L25.2,14.8 L21.4,11.8 L26.2,11.6 Z" fill="#f2c25a" {k}/>')
    if cls == "guerrier":
        return (f'<path d="M24,6 L27,10 L27,29 L21,29 L21,10 Z" fill="{e}" {k}/>'
                f'<path d="M15,29 L33,29 L33,32 L15,32 Z" fill="#f2c25a" {k}/>'
                f'<path d="M22.5,32 L25.5,32 L25.5,39 L22.5,39 Z" fill="#6b4a2c" {k}/><circle cx="24" cy="41" r="2.2" fill="#f2c25a" {k}/>')
    if cls == "rodeur":
        return (f'<path d="M16,8 Q34,24 16,40" fill="none" stroke="{e}" stroke-width="2.6" stroke-linecap="round"/>'
                f'<path d="M16,8 L16,40" stroke="{e}" stroke-width="0.9"/>'
                f'<path d="M12,24 L36,24" stroke="{e}" stroke-width="1.8"/><path d="M36,24 L31,21 L31,27 Z" fill="{e}"/>'
                f'<path d="M12,24 l-3,-3 M12,24 l-3,3" stroke="{e}" stroke-width="1.4"/>')
    if cls == "pretre":
        rays = "".join(f'<path d="M{f(24+8*math.cos(i*math.pi/6))},{f(24+8*math.sin(i*math.pi/6))} L{f(24+(15 if i%2==0 else 12)*math.cos(i*math.pi/6))},{f(24+(15 if i%2==0 else 12)*math.sin(i*math.pi/6))}" stroke="{e}" stroke-width="2" stroke-linecap="round"/>' for i in range(12))
        return rays + f'<circle cx="24" cy="24" r="6.5" fill="#f2c25a" stroke="{e}" stroke-width="1.6"/>'
    if cls == "artificier":
        teeth = "".join(f'<rect x="22.4" y="7" width="3.2" height="5" fill="{e}" transform="rotate({i*45} 24 24)"/>' for i in range(8))
        return (teeth + f'<circle cx="24" cy="24" r="10" fill="{e}"/><circle cx="24" cy="24" r="4" fill="{CLASSES[cls]}"/>'
                f'<path d="M14,36 L30,20" stroke="#f2c25a" stroke-width="3" stroke-linecap="round"/>'
                f'<path d="M27,15 L35,23 L31,27 L23,19 Z" fill="#f2c25a" {k}/>')
    if cls == "voleur":
        return (f'<path d="M30,10 A12,12 0 1 0 34,32 A9,9 0 1 1 30,10 Z" fill="#f2c25a" {k}/>'
                f'<path d="M14,36 L26,20 L28,22 L17,38 Z" fill="{e}" {k}/><path d="M12,32 L20,40" stroke="#6b4a2c" stroke-width="2.4" stroke-linecap="round"/>')
    return ""


def medallion(cls):
    col = CLASSES[cls]
    b = f'''
<circle cx="24" cy="24" r="22.5" fill="{GOLD}" stroke="{GOLD_D}" stroke-width="1.5"/>
<circle cx="24" cy="24" r="19.5" fill="{col}" stroke="{GOLD_D}" stroke-width="1.2"/>
<path d="M8,18 A17,17 0 0 1 30,7" fill="none" stroke="#ffffff" stroke-width="2" opacity="0.18" stroke-linecap="round"/>
{emblem(cls)}
'''
    save(f"heros-{cls}.svg", 48, 48, b)


# ---------------------------------------------------------------- banners and charges (mono, tinted by svg())
def mono(name, w, h, d):
    save(name, w, h, f'<path d="{d}" fill="#000"/>')


def banners():
    mono("banniere.svg", 28, 40, "M2,2 L26,2 L26,38 L14,30 L2,38 Z")
    mono("banniere-bord.svg", 28, 40, "M2,2 L26,2 L26,38 L14,30 L2,38 Z M4.5,4.5 L4.5,33.4 L14,27 L23.5,33.4 L23.5,4.5 Z")
    charges = {
        "etoile": "M12,1 L14.9,8.6 L23,9 L16.7,14 L18.8,22 L12,17.6 L5.2,22 L7.3,14 L1,9 L9.1,8.6 Z",
        "tour": "M5,22 L5,8 L3,8 L3,3 L6,3 L6,5 L9,5 L9,3 L15,3 L15,5 L18,5 L18,3 L21,3 L21,8 L19,8 L19,22 Z",
        "epee": "M11,1 L13,3 L13,15 L17,15 L17,17 L13,17 L13,21 L11,23 L11,17 L7,17 L7,15 L11,15 Z",
        "lune": "M15,2 A10,10 0 1 0 22,17 A8,8 0 1 1 15,2 Z",
        "chene": "M12,1 C17,1 20,5 19,9 C22,10 22,15 18,16 L13,16 L13,23 L11,23 L11,16 L6,16 C2,15 2,10 5,9 C4,5 7,1 12,1 Z",
        "couronne": "M2,19 L2,7 L7,12 L12,4 L17,12 L22,7 L22,19 Z",
        "cle": "M7,2 A6,6 0 1 1 7,14 A6,6 0 1 1 7,2 Z M7,5 A3,3 0 1 0 7,11 A3,3 0 1 0 7,5 Z M12,7 L23,7 L23,10 L21,10 L21,13 L18,13 L18,10 L12,10 Z",
        "coupe": "M4,2 L20,2 C20,9 16,12 13,13 L13,18 L17,20 L17,22 L7,22 L7,20 L11,18 L11,13 C8,12 4,9 4,2 Z",
    }
    for k, d in charges.items():
        save(f"charge-{k}.svg", 24, 24, f'<path d="{d}" fill="#000" fill-rule="evenodd"/>')


def ornaments():
    # a horizontal flourish for headings (mono)
    save("fleuron.svg", 80, 12,
         '<path d="M0,6 L30,6 M50,6 L80,6" stroke="#000" stroke-width="1"/>'
         '<path d="M40,1 L45,6 L40,11 L35,6 Z" fill="#000"/>'
         '<path d="M30,6 Q34,1 36,6 M50,6 Q46,1 44,6" fill="none" stroke="#000" stroke-width="1"/>')
    save("soleil.svg", 24, 24, '<circle cx="12" cy="12" r="5" fill="#f2c25a" stroke="#6b4a1c"/>' + "".join(
        f'<path d="M{f(12+7*math.cos(i*math.pi/4))},{f(12+7*math.sin(i*math.pi/4))} L{f(12+10.5*math.cos(i*math.pi/4))},{f(12+10.5*math.sin(i*math.pi/4))}" stroke="#f2c25a" stroke-width="1.8" stroke-linecap="round"/>' for i in range(8)))
    save("lune.svg", 24, 24, '<path d="M14,3 A9,9 0 1 0 21,16 A7,7 0 1 1 14,3 Z" fill="#e9e2cc" stroke="#6b6a80"/>')
    # the crest of the top bar: a small compass shield
    save("blason.svg", 40, 46, f'''
<path d="M3,3 L37,3 L37,22 Q37,38 20,44 Q3,38 3,22 Z" fill="#2c3a5e" stroke="{GOLD}" stroke-width="2"/>
<path d="M6,6 L34,6 L34,22 Q34,35 20,40.5 Q6,35 6,22 Z" fill="none" stroke="#1b2440" stroke-width="1"/>
<path d="M20,9 L23,21 L20,34 L17,21 Z" fill="#f2c25a" stroke="#6b4a1c" stroke-width="0.8"/>
<path d="M9,21 L20,18 L31,21 L20,24 Z" fill="#e9d9b4" stroke="#6b4a1c" stroke-width="0.8"/>
<circle cx="20" cy="21" r="2.2" fill="#b8312a"/>''')


# the map itself is pixel art now (terre.py, heroes and village from World of Codecraft, MIT):
# this script draws only the banners, charges and ornaments.
banners(); ornaments()
print("art written to", OUT)
