"""Connect drawings by following one cut edge from one scene into the next."""

from common import CUT
from cutouts import (STRING, WINE, edge)
from rig import EASE

STRING_OPEN = CUT["foot"] - 8


def ease(t):
    return EASE["io3"](min(1, max(0, t)))


def part_string(layer, f):
    """Both edges of the string pull apart, first at the bridge, then the neck."""
    i = f - STRING_OPEN
    top = (39, 57, 97, 165, 319, 643, 984, 1130)[i]
    foot = (60, 160, 380, 739, 1050, 1360, 1600, 1800)[i]
    lip = (41, 46, 51, 48, 39, 26, 17, 6)[i]
    for k in (-1, 1):
        def panel(offset, color):
            x1, x2 = 898+k*(top+offset), 1022+k*(foot+offset)
            layer.path(edge([(x1,-40), (x2,1120), (960+3000*k,1120),
                             (960+3000*k,-40)], 89+k, f, 1.4), fill=color)
        panel(-lip, STRING)
        panel(0, WINE)
