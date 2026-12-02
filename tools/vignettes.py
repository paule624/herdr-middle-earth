"""Middle-earth: the vignettes of the old parchment map, in SVG: the parchment, mountain ranges, forests,
buildings, a lake and its serpent, the bridge, camp fires, smoke, a bird, a dragon. The map is pixel
art now (terre.py): gen.py no longer writes them.
"""
import random

from svg import INK, INK_SOFT, SNOW, f, save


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
