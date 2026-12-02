"""Middle-earth: the strip frame a gesture of the map is drawn in (gestes.py): its size, where the rig's
figure stands in it and where its feet are, how a drawing is pasted in it, and the swings several
gestures share, key-framed (the miner's swing, the spade's dig, the sword fight).
"""
from grille import Fig
from pantin import GX, GY


# ------------------------------------------------------------------ gestures for the map
# per frame: right arm, tool angle, left arm, lean, crouch, smear from (the tool's angle one frame earlier)
MINE_SWING = [(60, 60, 20, 0, 0, None), (95, 30, 60, 0, 0, None), (140, 12, 120, -1, 0, None),
              (152, 2, 150, -1, 0, None), (156, -6, 152, -1, 0, None), (110, 40, 100, 0, 0, -6),
              (80, 95, 30, 1, 1, 40), (80, 95, 30, 1, 1, None), (78, 88, 30, 1, 0, None),
              (70, 76, 30, 0, 0, None), (62, 65, 22, 0, 0, None), (60, 60, 20, 0, 0, None)]
# the spade and the sword: right arm, tool angle, lean, crouch, smear from
SPADE_DIG = [(80, 140, 0, 0, None), (110, 100, 0, 0, None), (140, 50, -1, 0, None), (160, 20, -1, 0, None),
             (165, 15, -1, 0, None), (100, 90, 0, 0, 15), (60, 140, 1, 1, 90), (60, 140, 1, 1, None),
             (50, 125, 1, 1, None), (55, 110, 1, 0, None), (95, 70, 0, 0, 110), (110, 55, -1, 0, None),
             (100, 80, 0, 0, None), (85, 120, 0, 0, None), (80, 140, 0, 0, None), (80, 140, 0, 0, None)]
SWORD_FIGHT = [(75, 15, 0, 0, None), (75, 15, 0, 0, None), (120, -20, -1, 0, None), (165, -50, -1, 0, None),
               (168, -55, -1, 0, None), (95, 70, 1, 0, -55), (55, 135, 1, 1, 70), (55, 135, 1, 1, None),
               (70, 80, 0, 0, None), (75, 30, 0, 0, None), (75, 15, 0, 0, None), (110, -5, -1, 0, None),
               (125, -15, -1, 0, None), (125, -15, -1, 0, None), (100, -70, -1, 0, None), (95, -95, -1, 0, None),
               (95, -100, -1, 0, None), (90, 60, 1, 0, -100), (80, 110, 1, 1, 60), (80, 110, 1, 1, None),
               (75, 60, 0, 0, None), (75, 30, 0, 0, None), (75, 15, 0, 0, None), (75, 15, 0, 0, None)]

OX, OY, SW, SH = 10, 8, 84, 56            # a strip frame: the rig's grid sits at (OX, OY) in it
FEET = (OX + GX + 12, OY + GY + 22)        # the figure's feet point (column 12, row 22 of its own grid)
PX = 3                                     # screen px per art px on the map


def paste(T, F, x0, y0):
    if getattr(F, "marks", None) is not None and getattr(T, "marks", None) is None:
        T.marks = {k: (p[0] + x0, p[1] + y0) for k, p in F.marks.items()}
    for y in range(F.h):
        for x in range(F.w):
            c = F.g[y][x]
            if c is not None:
                T.px(x + x0, y + y0, c, glow=(x, y) in F.glow)


def _puts(T):
    def lit(x, y, col):
        T.px(x, y, col, glow=True)

    def matt(x, y, col):
        T.px(x, y, col)
    return lit, matt


def _on(F):
    T = Fig(SW, SH)
    paste(T, F, OX, OY)
    return T


def _pt(p):
    return p[0] + OX, p[1] + OY
