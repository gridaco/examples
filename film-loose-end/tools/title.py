"""The title: one thread that writes "loose end" in a running hand.

Each letter is a short list of points in its own box: the baseline is y = 0, the small letters are 100 high,
x runs right. The letters are laid end to end and one smooth line is drawn through all of them, so the
thread never leaves the paper.
"""

from __future__ import annotations

from kit import spline

# name: (points, advance). A third value on a point sharpens the turn there.
GLYPHS = {
    "l": ([(0, -8), (24, -56), (46, -140), (52, -200), (40, -232), (22, -212), (18, -150), (20, -60), (30, -14),
           (48, -2), (72, -10)], 78),
    "o": ([(8, -34), (20, -74), (40, -98), (60, -94), (74, -66), (72, -30), (56, -4), (36, -2), (20, -22), (18, -58),
           (34, -90), (52, -98, .5), (66, -88), (86, -80)], 92),
    "o2": ([(6, -76), (18, -86), (34, -96), (54, -98), (70, -80), (74, -46), (62, -12), (42, -2), (22, -14),
            (14, -44), (22, -78), (40, -96), (56, -94, .4), (70, -84), (88, -78)], 92),
    "s": ([(4, -70), (20, -96), (28, -106, .7), (38, -84), (50, -52), (50, -22), (36, -4), (16, -6), (6, -22),
           (22, -10), (46, -2), (66, -8)], 66),
    "e": ([(8, -18), (26, -40), (48, -66), (54, -88), (40, -102), (22, -88), (14, -54), (22, -20), (42, -2),
           (64, -8), (82, -22)], 82),
    " ": ([(14, -18), (40, -6), (70, -4)], 78),
    "n": ([(4, -30), (14, -70), (22, -98, .6), (24, -60), (24, -4, 1), (28, -50), (40, -84), (58, -100), (72, -84),
           (74, -44), (80, -10), (92, -2), (106, -10)], 104),
    "d": ([(6, -16), (30, -30), (62, -86), (44, -102), (20, -88), (6, -52), (14, -16), (36, -2), (58, -18),
           (70, -70), (76, -150), (80, -228, .8), (78, -150), (76, -50), (84, -10), (100, 0)], 104),
}


SLANT = .2                                   # the writing leans to the right


def lettering(text: str = "loose end", at=(0, 0), s: float = 1.0):
    """Points of the whole line of writing, and its width."""
    pts, x, seen_o = [], 0.0, False
    for ch in text:
        name = ch
        if ch == "o":
            name, seen_o = ("o2" if seen_o else "o"), True
        g, adv = GLYPHS[name]
        pts += [(at[0] + (x + p[0] - p[1] * SLANT) * s, at[1] + p[1] * s, *p[2:]) for p in g]
        x += adv
    return pts, x * s


def written(text: str = "loose end", at=(0, 0), s: float = 1.0, lead=None, tail=None) -> str:
    """The writing as one path. `lead` and `tail` are extra points before and after it."""
    pts, _ = lettering(text, at, s)
    return spline(list(lead or []) + pts + list(tail or []), closed=False, k=.19)
