"""Keyed values with an ease and an arc, and the rotation they share. Angles are in degrees, clockwise."""

from __future__ import annotations

import math
from bisect import bisect_right


EASE = {
    "lin": lambda t: t,
    "io": lambda t: t * t * (3 - 2 * t),
    "io3": lambda t: t * t * t * (t * (6 * t - 15) + 10),
    "in": lambda t: t * t,
    "in3": lambda t: t * t * t,
    "out": lambda t: 1 - (1 - t) ** 2,
    "out3": lambda t: 1 - (1 - t) ** 3,
    "back": lambda t: 1 + 2.3 * (t - 1) ** 3 + 1.3 * (t - 1) ** 2,
    "step": lambda t: 0.0 if t < 1 else 1.0,
}


def rot(p, deg):
    a = math.radians(deg)
    c, s = math.cos(a), math.sin(a)
    return (p[0] * c - p[1] * s, p[0] * s + p[1] * c)


class Chan:
    """A keyed value (a number or a tuple of numbers). The ease belongs to the arriving key."""

    def __init__(self, base):
        self.frames = [-10 ** 9]
        self.values = [base]
        self.eases = ["lin"]
        self.arcs = [0.0]

    def key(self, f, v, ease="io", arc=0.0):
        i = bisect_right(self.frames, f)
        if self.frames[i - 1] == f:
            self.values[i - 1], self.eases[i - 1], self.arcs[i - 1] = v, ease, arc
        else:
            self.frames.insert(i, f); self.values.insert(i, v)
            self.eases.insert(i, ease); self.arcs.insert(i, arc)
        return self

    def keys(self, rows, ease="io"):
        for row in rows:
            self.key(*row) if len(row) > 2 else self.key(row[0], row[1], ease)
        return self

    def at(self, f):
        i = bisect_right(self.frames, f) - 1
        if i + 1 >= len(self.frames):
            v = self.values[i]
        else:
            f0, f1 = self.frames[i], self.frames[i + 1]
            a, b = self.values[i], self.values[i + 1]
            if i == 0:
                v = a if f < f1 else b
            else:
                t = EASE[self.eases[i + 1]]((f - f0) / (f1 - f0))
                if isinstance(a, tuple):
                    v = tuple(x + (y - x) * t for x, y in zip(a, b))
                    arc = self.arcs[i + 1]
                    if arc:  # bow the path sideways so a hand swings instead of sliding
                        dx, dy = b[0] - a[0], b[1] - a[1]
                        k = 4 * t * (1 - t) * arc
                        v = (v[0] - dy * k, v[1] + dx * k) + v[2:]
                else:
                    v = a + (b - a) * t
        return v


def stepped(rows, places=2):
    """Thin per-frame rows to stepped keys, dropping repeats."""
    keys, last = [], None
    for f, v in rows:
        v = round(v, places)
        if v != last:
            keys.append((f, v)); last = v
    if keys[0][0] != 0:
        keys.insert(0, (0, keys[0][1]))
    if len(keys) == 1:
        keys.append((keys[0][0] + 1, keys[0][1]))
    return keys
