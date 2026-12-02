"""Middle-earth: the heraldry of gen.py, in SVG: the banners and their charges (mono, tinted by the mod),
the flourish, sun, moon and crest of the top bar; and the compass rose and the heroes' medallions,
which gen.py no longer writes.
"""
import math

from svg import INK, f, save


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
