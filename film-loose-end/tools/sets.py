"""The places of Loose End, painted once. Characters and the thread are added by the film."""

from __future__ import annotations

import math
import random

from kit import hand, lerp, oval, poly, ribbon, spline, washed, limb
from look import *  # noqa: F401,F403  palette and paint helpers

FLOOR = 900
CHAIR = (600, FLOOR)                 # the knitter's origin
SIDE_X = 1700                        # the side wall, cut through: the room is a doll's house seen from the side
SIDE_W = 44
WIN_TOP, SILL_Y = 360, 640           # the window is a gap in that wall
SILL = (SIDE_X + SIDE_W / 2, SILL_Y - 6)
BALL = (398, FLOOR - 70)             # in a basket beside the chair
WALL, FLOOR_C = "#2E5E6BFF", "#D98A6AFF"


def room_back(g, seed=11):
    """Wall, window and floor: everything behind the chair."""
    rnd = random.Random(seed)
    # wall: one block of pale sage with an unsteady edge, dragged dry where the brush ran out
    wall = [(190, 96), (520, 74), (980, 92), (1420, 70), (1764, 100), (1790, 380), (1770, 640), (1786, 812),
            (1300, 806), (800, 812), (420, 806), (168, 814), (150, 560), (176, 300)]
    patch(g, wall, WALL, seed="wall", wobble=9, wash=WASH_B, k=.2)
    swath(g, (240, 112), (90, 150), WALL, 90, tip=TIP_DRY)
    swath(g, (260, 700), (70, 720), WALL, 130, tip=TIP_DRY)
    # floor: two pulls of warm pink
    floor = [(96, 806), (620, 800), (1300, 804), (1836, 798), (1872, 900), (1850, 1012), (1240, 1004), (600, 1014),
             (70, 1006), (58, 900)]
    patch(g, floor, FLOOR_C, seed="floor", wobble=7, wash=WASH_B, k=.2)
    swath(g, (230, 950), (40, 958), FLOOR_C, 110, tip=TIP_DRY)
    swath(g, (300, 846), (1100, 842), "#E59A7CFF", 40, tip=TIP_DRY, bow=4)
    swath(g, (150, 806), (1800, 802), "#234A55FF", 14, tip=TIP_DRY)

    # light from the window in the side wall: one hard, pale slab across the floor
    g.path(poly([(SIDE_X, WIN_TOP), (SIDE_X, SILL_Y), (1330, FLOOR + 110), (900, FLOOR + 110)]), fill="#FFF3D014")
    g.path(poly([(SIDE_X, WIN_TOP + 90), (SIDE_X, SILL_Y), (1330, FLOOR + 110), (1080, FLOOR + 110)]), fill="#FFF3D012")

    # rug
    patch(g, oval(820, FLOOR + 36, 640, 70, 14), "#F4DDB4FF", seed="rug", wobble=4, wash=WASH_LT)
    patch(g, oval(820, FLOOR + 36, 560, 48, 14), "#E88F74FF", seed="rug2", wobble=4, wash=WASH_LT)

    # picture on the wall: a small boat, for the eye to rest on
    px, py = 280, 330
    patch(g, [(px - 92, py - 70, 1), (px + 92, py - 74, 1), (px + 94, py + 70, 1), (px - 90, py + 72, 1)], WHITE,
          seed="pic", wobble=2, wash=WASH_LT)
    swath(g, (px - 70, py + 30), (px + 70, py + 26), BLUE_LT, 34, tip=TIP_DRY)
    patch(g, [(px - 30, py + 6, 1), (px + 34, py + 4, 1), (px + 20, py + 24), (px - 18, py + 24)], BLUE_DK, seed="boat")
    patch(g, [(px, py - 44, 1), (px + 30, py, 1), (px, py, 1)], OCHRE, seed="sail")
    for a, b in (((px - 98, py - 76), (px + 98, py - 80)), ((px + 98, py - 80), (px + 100, py + 76)),
                 ((px + 100, py + 76), (px - 96, py + 78)), ((px - 96, py + 78), (px - 98, py - 76))):
        swath(g, a, b, PLUM, 9, tip=TIP_INK)


def chair_back(g, at=CHAIR, s: float = 1.0):
    """Backrest and base of the armchair, drawn behind the knitter."""
    cx, cy = at
    P = lambda pts: [(cx + p[0] * s, cy + p[1] * s, *p[2:]) for p in pts]
    # shadow on the floor
    patch(g, oval(cx + 10 * s, cy + 6 * s, 300 * s, 34 * s, 12), "#C4755AFF", seed="chair-shadow", wobble=3, wash=None)
    for x in (-196, 150):
        patch(g, P([(x - 16, -34, 1), (x + 18, -34, 1), (x + 12, 4), (x - 10, 4)]), PLUM, seed=("foot", x), wobble=1)
    back = [(-218, -40, .6), (-250, -300), (-236, -470), (-170, -548), (-70, -540), (-22, -470), (-6, -300),
            (4, -40, .6)]
    patch(g, P(back), "#4E9A82FF", seed="back", wobble=2.5)
    seat = [(-226, -236, .5), (170, -232, .5), (192, -200), (190, -36, .7), (-224, -30, .7)]
    patch(g, P(seat), "#6DB296FF", seed="seat", wobble=2.5)
    # a few dry strokes of light along the top of the backrest
    swath(g, (cx - 226 * s, cy - 470 * s), (cx - 120 * s, cy - 546 * s), "#8CCDB2FF", 22 * s, tip=TIP_DRY, bow=-34 * s)


def chair_front(g, at=CHAIR, s: float = 1.0):
    """The near arm of the chair, in front of his hips."""
    cx, cy = at
    P = lambda pts: [(cx + p[0] * s, cy + p[1] * s, *p[2:]) for p in pts]
    arm = [(-236, -262), (-176, -290), (40, -280), (104, -262), (118, -226), (108, -190, .5), (-232, -186, .5)]
    patch(g, P(arm), "#7FC0A5FF", seed="arm", wobble=2.5)
    swath(g, (cx - 200 * s, cy - 272 * s), (cx + 84 * s, cy - 264 * s), "#A9DCC6FF", 12 * s, tip=TIP_DRY, bow=-6 * s)
    # his scissors, in the pocket on the arm, where a knitter keeps them
    for dx, dy in ((40, -246), (64, -252)):
        ring = oval(cx + dx * s, cy + dy * s, 12 * s, 14 * s, 9)
        ink_line(g, ring + ring[:2], 5 * s, OCHRE, tip=None)
    patch(g, P([(18, -236, .5), (88, -240, .5), (84, -200, .5), (22, -198, .5)]), "#6BAE93FF", seed="pocket", wobble=1.5)


def side_table(g):
    """A small table with a mug, left of the chair."""
    x, y = 250, FLOOR
    patch(g, [(x - 78, y - 262, .6), (x + 78, y - 266, .6), (x + 74, y - 240, .6), (x - 74, y - 238, .6)], PLUM,
          seed="top", wobble=1.5)
    for dx in (-52, 50):
        ink_line(g, [(x + dx, y - 240), (x + dx * 1.15, y - 4)], 10, PLUM)
    patch(g, [(x - 28, y - 318, .6), (x + 24, y - 320, .6), (x + 20, y - 266, .5), (x - 24, y - 264, .5)], BLUE_LT,
          seed="mug", wobble=1.2)
    ink_line(g, [(x + 22, y - 308), (x + 46, y - 296), (x + 22, y - 278)], 7, BLUE_LT, tip=None)


def yarn_ball(g, at, r, seed=3, color=RED, dark=RED_DK):
    """A wound ball: a red disc with wraps of thread across it."""
    rnd = random.Random(seed)
    patch(g, oval(at[0], at[1], r, r * .97, 12), color, seed=("ball", seed), wobble=r * .03)
    d = ""
    for i in range(7):
        a = rnd.uniform(0, math.pi)
        off = rnd.uniform(-.55, .55) * r
        c, s_ = math.cos(a), math.sin(a)
        half = math.sqrt(max(r * r - off * off, 0)) * .96
        p0 = (at[0] - s_ * off - c * half, at[1] + c * off - s_ * half)
        p1 = (at[0] - s_ * off + c * half, at[1] + c * off + s_ * half)
        mid = (at[0] - s_ * off * 1.5, at[1] + c * off * 1.5)
        d += f"M{p0[0]:.1f} {p0[1]:.1f}Q{mid[0]:.1f} {mid[1]:.1f} {p1[0]:.1f} {p1[1]:.1f}"
    g.path(d).stroke(dark, width=max(2.2, r * .06), cap="round")


# ------------------------------------------------------------------ outside
GROUND = 900
POSTS = (1930, 2700)                 # the washing line
LINE_Y = 452
POLES = (3000, 3700)                 # the telephone wire
WIRE_Y = 262
TREE = (4350, 600)
NEST = (4236, 396)                   # in the fork of the bough that reaches towards the house
WORLD_END = 5100


def ground(x: float) -> float:
    """The top of the grass: flat by the house, then the hill."""
    u = min(max((x - 3560) / 740, 0), 1)
    return GROUND - 300 * u * u * (3 - 2 * u) + 40 * max(x - 4500, 0) / 600


def wire(x: float, pull: float = 0.0, at: float = 3350) -> float:
    """The telephone wire. `pull` drags it down into a V at x = at."""
    a, b = POLES
    if x < a:
        return lerp_(WIRE_Y - 150, WIRE_Y, (x - 1800) / (a - 1800)) + 60 * 4 * ((x - 1800) / (a - 1800)) * (1 - (x - 1800) / (a - 1800))
    if x > b:
        return WIRE_Y + (x - b) * .1 + 50 * math.sin(min((x - b) / 900, 1) * math.pi)
    u = (x - a) / (b - a)
    sag = 46 * 4 * u * (1 - u)
    ua = (at - a) / (b - a)
    v = u / ua if u < ua else (1 - u) / (1 - ua)
    return WIRE_Y + sag * (1 - min(pull / 60, 1) * .8) + pull * v


def lerp_(a, b, t):
    return a + (b - a) * t


def outside(g):
    """Everything beyond the side wall: sky, far hills, the garden, the lane of poles, the hill and its tree."""
    patch(g, [(SIDE_X + 20, -900, 1), (WORLD_END, -900, 1), (WORLD_END, 1000, 1), (SIDE_X + 20, 1000, 1)], SKY, seed="sky",
          wobble=0, wash=WASH_LT)
    patch(g, oval(2560, 120, 120, 120, 12), "#FBF0D0FF", seed="sun", wobble=3, wash=None)
    far = [(SIDE_X, 1000, 1), (SIDE_X, 760)] + [(x, 742 - 60 * math.sin(x / 410 + 1) - 34 * math.sin(x / 173)) for x in
                                                 range(SIDE_X + 100, WORLD_END, 140)] + [(WORLD_END, 720), (WORLD_END, 1000, 1)]
    patch(g, far, "#A9CDB4FF", seed="far", wobble=3, wash=WASH_LT, k=.16)
    for i, x in enumerate((2240, 2330, 2860, 3180, 3940, 4700)):          # trees on the far hills
        y = 742 - 60 * math.sin(x / 410 + 1) - 34 * math.sin(x / 173)
        patch(g, oval(x, y - 34, 26 + i % 3 * 6, 38 + i % 2 * 10, 8), "#8FBEA4FF", seed=("fartree", i), wobble=2, wash=None)
    # a hedge behind the washing, so that the clothes have something dark to hang against
    hedge = [(SIDE_X + 30, 1000, 1), (SIDE_X + 30, 690)] + [(x, 640 + 22 * math.sin(x / 47) + 14 * math.sin(x / 19)) for x in
                                                           range(SIDE_X + 80, 2900, 60)] + [(2930, 700), (2950, 1000, 1)]
    patch(g, hedge, GREEN, seed="hedge", wobble=5, wash=WASH_B, k=.2)
    for i in range(16):
        x = SIDE_X + 110 + i * 74
        swath(g, (x, 720 + (i * 37) % 90), (x + 40, 700 + (i * 37) % 90), "#3F8572FF", 22, tip=TIP_DRY)
    grass = [(SIDE_X + 20, 1700, 1)] + [(x, ground(x) - 6 + 5 * math.sin(x / 90)) for x in range(SIDE_X + 20, WORLD_END + 1, 120)] + [
        (WORLD_END, 1700, 1)]
    patch(g, grass, SAGE, seed="grass", wobble=3, wash=WASH_B, k=.16)
    for i in range(26):
        x = SIDE_X + 140 + i * 128
        y = ground(x) + 40 + (i * 53) % 70
        swath(g, (x, y), (x + 150, y - 4 + (ground(x + 150) - ground(x))), "#7FAE93FF" if i % 2 else "#9CC2ADFF", 30, tip=TIP_DRY)
    rnd = random.Random(3)
    for j in range(40):                              # tufts
        gx = SIDE_X + 60 + j * 82 + rnd.uniform(-20, 20)
        gy = ground(gx) + rnd.uniform(24, 90)
        for a_ in (-16, 4, 22):
            swath(g, (gx, gy), (gx + a_ + rnd.uniform(-6, 6), gy - rnd.uniform(26, 50)), "#5E957EFF" if j % 3 else GREEN, 9,
                  tip=TIP_INK, widths=(1, .6, .1))
    for px_, sc_ in ((1830, .9), (2800, 1.0)):       # pots
        patch(g, [(px_ - 44 * sc_, 868, 1), (px_ + 44 * sc_, 866, 1), (px_ + 32 * sc_, 946, 1), (px_ - 32 * sc_, 948, 1)],
              "#C96F52FF", seed=("pot", px_), wobble=2)
        for j, a_ in enumerate((-70, -40, -10, 22, 55)):
            tip_ = (px_ + 120 * sc_ * math.sin(math.radians(a_)), 870 - 130 * sc_ * math.cos(math.radians(a_)))
            swath(g, (px_, 870), tip_, GREEN_DK if j % 2 else "#3F8572FF", 30 * sc_, tip=TIP_INK, widths=(.3, 1, .1))
    for x in POSTS:                                  # the posts of the washing line
        swath(g, (x, GROUND + 40), (x + 4, LINE_Y - 30), PLUM, 20, tip=TIP_INK)
        swath(g, (x - 44, LINE_Y - 6), (x + 48, LINE_Y - 12), PLUM, 16, tip=TIP_INK)
    # the lane: a pale track, and the poles
    swath(g, (2960, 1010), (3760, 1000), "#C9DCC4FF", 46, tip=TIP_DRY)
    for x in POLES:
        swath(g, (x + 6, ground(x) + 60), (x, WIRE_Y - 40), INK, 22, tip=TIP_INK)
        swath(g, (x - 70, WIRE_Y + 2), (x + 70, WIRE_Y - 2), INK, 13, tip=TIP_INK)
        swath(g, (x - 50, WIRE_Y + 44), (x + 50, WIRE_Y + 40), INK, 13, tip=TIP_INK)
    # the hill's things: a few sheep, a far house
    for i, x in enumerate((3900, 3990, 4640, 4760)):
        y = ground(x) + 70 + (i % 2) * 40
        patch(g, oval(x, y - 14, 24, 15, 8), WHITE, seed=("sheep", i), wobble=2.5, wash=WASH_LT)
        patch(g, oval(x + (22 if i % 2 else -22), y - 20, 8, 9, 6), INK, seed=("sheephead", i), wobble=1, wash=None)
        for lx in (-10, 8):
            ink_line(g, [(x + lx, y - 4), (x + lx, y + 6)], 4, INK, tip=None)


def tree(g, at=TREE):
    """The tree on the hill, with a bough that reaches towards the house."""
    tx, ty = at
    ink_line(g, [(tx + 6, ty + 20), (tx, ty - 120), (tx - 8, ty - 250)], 34, BARK, tip=None)
    ink_line(g, [(tx - 2, ty - 150), (tx - 60, ty - 196), (NEST[0] - 6, NEST[1] + 16), (NEST[0] - 70, NEST[1] - 6)], 17, BARK, tip=None)
    ink_line(g, [(tx - 4, ty - 190), (tx + 70, ty - 260), (tx + 110, ty - 330)], 16, BARK, tip=None)
    for cx_, cy_, r in ((-60, -330, 120), (96, -372, 140), (-2, -450, 120), (170, -280, 84), (-150, -300, 60)):
        patch(g, oval(tx + cx_, ty + cy_, r, r * .9, 10), AUTUMN[0], seed=("tree", cx_), wobble=5)
    for cx_, cy_, r in ((40, -420, 60), (-70, -380, 44), (140, -330, 50)):
        patch(g, oval(tx + cx_, ty + cy_, r, r * .8, 9), AUTUMN[2], seed=("tree2", cx_), wobble=4, wash=None)


def house_shell(g):
    """What the room is cut out of: the side wall with its window, the ceiling, the roof."""
    x0, x1 = SIDE_X, SIDE_X + SIDE_W
    roof = [(-200, 40, 1), (760, -430, 1), (x1 + 110, 66, 1), (x1 + 96, 100, 1), (-200, 110, 1)]
    patch(g, roof, "#C96F52FF", seed="roof", wobble=3, wash=WASH_B, k=.04)
    patch(g, [(1040, -292, 1), (1130, -296, 1), (1136, -90, 1), (1036, -90, 1)], "#B85C44FF", seed="chimney", wobble=2, k=.04)
    patch(g, [(-200, 82, 1), (x1 + 4, 80, 1), (x1 + 4, 112, 1), (-200, 112, 1)], WHITE, seed="ceiling", wobble=1.5, wash=WASH_LT, k=.04)
    for a, b in ((104, WIN_TOP), (SILL_Y, GROUND + 124)):       # the wall above and below the window
        patch(g, [(x0, a, 1), (x1, a, 1), (x1 + 2, b, 1), (x0 - 2, b, 1)], WHITE, seed=("side", a), wobble=1.5, wash=WASH_LT, k=.04)
        swath(g, (x0 + 2, a), (x0, b), "#1B2F5A66", 5, tip=TIP_INK)
    patch(g, [(x0 - 26, SILL_Y - 8, 1), (x1 + 34, SILL_Y - 10, 1), (x1 + 32, SILL_Y + 12, 1), (x0 - 24, SILL_Y + 14, 1)], WHITE,
          seed="sill", wobble=1.5, wash=WASH_LT, k=.04)
    swath(g, (x0 - 22, SILL_Y + 16), (x1 + 30, SILL_Y + 14), BLUE_DK, 6, tip=TIP_INK)
    patch(g, [(x0 - 10, WIN_TOP - 12, 1), (x1 + 14, WIN_TOP - 14, 1), (x1 + 12, WIN_TOP + 6, 1), (x0 - 8, WIN_TOP + 8, 1)], BLUE_DK,
          seed="lintel", wobble=1.2, k=.04)
    # the sash, pushed up, seen edge on
    swath(g, (x0 + 18, WIN_TOP + 6), (x0 + 19, WIN_TOP + 104), BLUE_DK, 12, tip=TIP_INK)
    g.path(poly([(x0 + 24, WIN_TOP + 8), (x0 + 30, WIN_TOP + 8), (x0 + 30, WIN_TOP + 100), (x0 + 24, WIN_TOP + 100)]), fill="#9FC3C899")


def curtain(g):
    x = SIDE_X
    cur = [(x - 150, WIN_TOP - 60, 1), (x - 6, WIN_TOP - 64, 1), (x - 4, 470), (x - 44, 610), (x - 20, 770, 1),
           (x - 110, 776, 1), (x - 92, 620), (x - 140, 470)]
    patch(g, cur, OCHRE, seed="curtain", wash=WASH_B, wobble=2.5)
    for dx in (-112, -76, -40):
        ink_line(g, [(x + dx, WIN_TOP - 40), (x + dx - 8, 440), (x + dx + 22, 600)], 3, OCHRE_DK)
    swath(g, (x - 170, WIN_TOP - 66), (x + 10, WIN_TOP - 70), PLUM, 12, tip=TIP_INK)


def basket(g, at=BALL):
    """A low basket for the ball of yarn."""
    x, y = at
    patch(g, [(x - 62, y - 6, .6), (x + 62, y - 8, .6), (x + 48, y + 44, .4), (x - 46, y + 46, .4)], OCHRE_DK, seed="basket", wobble=2)
    for i in range(5):
        ink_line(g, [(x - 50 + i * 25, y + 2), (x - 42 + i * 21, y + 40)], 3, "#8E5E1CFF")
    ink_line(g, [(x - 60, y + 10), (x, y + 16), (x + 60, y + 8)], 3, "#8E5E1CFF")
