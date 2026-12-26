"""Roof-light performance. Coordinates in the turning cab, from the top of its sign."""

import math

from cutouts import place
from rat_motion import TAXI
from rig import Chan
from taxi import ROOF, plane
from transitions import ease


# Nose breaks away first. Swing it back through straight ahead while the
# rear wheels are still slipping, then check the second turn.
HEADING = Chan(0).keys([
    (288, 0), (302, -14), (307, -12), (321, 10), (332, 12),
    (346, -2), (356, 0),
])

# The two wrists curl over the *same* part of the rim from 299 to 343.
# Carry the weight around this pivot. The head can turn towards the van
# without rotating the body or dragging the feet with it.
#         grip  reach  back  chest  hip   swing  nod   look
LOAD = Chan((25, 13, 33, -22, -29, 0, 3, 0)).keys([
    (227, (25,   13,   33,    -22,  -29,    0,    3,     0)),
    (228, (25,    9,   35,    -14,  -25,   -1,    8,     0)),
    (230, (25,    6,   28,    -14,  -16,   -2,    6,     0)),
    (234, (25,   11,   29,    -26,  -22,    0,   -5,     0), "out"),
    (239, (25,   13,   29,    -22,  -21,    0,   -1,     0)),
    (252, (25,   14,   28,    -22,  -22,    1,    3,    -4)),
    (262, (25,   15,   28,    -19,  -20,   -2,    6,   -17)),
    (269, (25,    8,   32,    -35,  -22,   -3,  -18,   -38), "out"),
    (278, (25,   10,   31,    -33,  -22,   -2,  -16,   -32)),
    (287, (25,   12,   27,    -30,  -21,    0,    1,    -9)),
    (291, (25,    6,   27,    -19,  -18,    1,    6,     0)),
    (295, (40,   11,   33,    -22,  -20,   -1,    7,    -4)),
    (299, (51,   16,   39,    -21,  -21,   -8,   -9,    -7)),
    (304, (51,   24,   44,    -20,  -23,  -18,  -13,    -8)),
    (311, (51,   31,   51,    -18,  -19,  -34,  -17,   -10), "out"),
    (315, (51,   30,   49,    -18,  -18,  -37,  -14,    -9)),
    (318, (51,   28,   48,    -23,  -21,  -30,  -18,   -12)),
    (322, (51,   25,   43,    -24,  -24,    6,  -12,    26)),
    (327, (51,   24,   39,    -22,  -20,   16,  -10,    36), "out"),
    (331, (51,   19,   38,    -24,  -22,   10,   -9,    34)),
    (337, (51,   22,   43,    -20,  -20,  -13,   -8,   -20)),
    (341, (51,   15,   32,    -22,  -22,  -10,   -5,   -17)),
    (344, (51,    9,   26,    -18,  -18,   -4,    4,   -14)),
    (348, (51,   13,   28,    -28,  -22,   -2,   -9,   -11), "out"),
    (354, (51,   16,   28,    -23,  -22,    0,    7,    -8)),
    (360, (51,   13,   28,    -26,  -22,    0,  -10,     0)),
    (372, (51,   16,   34,    -17,  -21,    0,    5,     0)),
])

# Back feet in the hip frame. Two failed attempts to get a toe back on
# the light before the near foot actually sticks. The far foot trails.
KICK = Chan((4, -10, 19)).keys([
    (227, (  4, -10,  19)), (230, (-8, -2, 0)),
    (293, ( -8,  -2,   0)), (296, (-2, -9, 39)), (300, (6, -2, 0)),
    (305, (-19,   3,  88)), (309, (-29, -8, 155)), (312, (-12,  7, 65)),
    (315, (  5,   8,  37)), (318, (-22,  5, 109)), (321, (-20, -7, 148)),
    (326, ( -7,  -2,   0)), (332, (  0, -2, 0)), (336, (-14, -7, 55)),
    (340, (  3,  -2,   0)), (343, ( -6, -2, 0)), (347, (-8, -2, 0)),
], ease="lin")


def wrist(f, side):
    """Reach with one hand first, keep both planted during the skid."""
    t = f - (2 if side < 0 else 0)
    curl = ease((t - 293) / 6)
    lifted = ease((t - 259) / 10) * (1 - ease((t - 281) / 10))
    lift = -2 - 21 * lifted - 9 * math.sin(math.pi * curl)
    return 25 + 26 * curl, lift, side * (5 + 10 * curl), curl, lifted


def shadow(g, f, cab, x, z):
    grip, reach, back, _, _, swing, *_ = LOAD.at(f)
    angle = math.radians(swing)
    perch = plane(g, cab(x, ROOF[1], z), cab.u, cab.w)
    perch.mask().path("M-65 0 Q-69 -31 -48 -31 L33 -32 Q61 -32 60 2 "
                      "Q60 30 37 31 L-41 31 Q-65 31 -65 0 Z")
    contact = ease((f - TAXI.land + 6) / 6)
    dark = perch.group(opacity=contact)
    cast = place(dark, (grip, 4), swing)
    length = reach + back
    cast.path(f"M8 5 Q9 -10 {-reach} -9 Q{-length-13} -15 {-length-16} 0 "
              f"Q{-length-17} 13 {-length} 14 Q-4 15 8 5 Z", fill="#8632195C")
    cast.ellipse(at=(-length, 1), rx=15, ry=9, fill="#7B221637")
    for side in (-1, 1):
        u, h, v, _, _ = wrist(f, side)
        dark.ellipse(at=(u+2, v+1), rx=10, ry=3.5,
                     fill="#6B182995").transform(opacity=ease((h+12)/10))
    # Once the hips clear the lip their shadow falls on the lower panel.
    over = ease((-length * math.sin(angle) - 18) / 25)
    if over:
        gold = plane(g, cab(x, -211, z), cab.u, cab.w)
        lower = place(gold, (grip - length * math.cos(angle) - 11, 49), swing)
        lower.path("M-30 -3 Q-25 -15 7 -17 L39 -14 Q29 5 -8 11 Q-28 12 -30 -3 Z",
                   fill="#97381C68").transform(opacity=over)
