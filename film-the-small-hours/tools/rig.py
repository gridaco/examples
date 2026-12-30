"""Cut-paper puppets for The Small Hours.

A puppet is a set of flat pieces. Each piece has a pivot and turns about it, limbs reach
for hand and foot targets, and loose pieces trail behind on springs. The whole performance
is worked out here, one frame at a time, and written to the drawing as stepped keys: a new
pose every second frame, the way cut-outs are shot under a camera.

Angles are in degrees, clockwise, as the drawing reads them. A limb piece hangs straight
down (+y) at zero. Positions are in the space of the group the puppet is drawn in.
"""

from __future__ import annotations

import math
from bisect import bisect_right

BEAT = 15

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


def on_twos(f: int) -> bool:
    """New drawings fall on every second frame, counted again from each beat."""
    return (f % BEAT) % 2 == 0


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
        self.layers = []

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

    def add(self, fn):
        """Lay a function of the frame over the keyed value (a breath, a sway, a tremor)."""
        self.layers.append(fn)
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
        for fn in self.layers:
            d = fn(f)
            v = tuple(x + y for x, y in zip(v, d)) if isinstance(v, tuple) else v + d
        return v


class Piece:
    def __init__(self, puppet, name, parent, at, angle=0.0):
        self.puppet, self.name, self.parent = puppet, name, parent
        self.at = at if isinstance(at, Chan) else Chan(tuple(at))
        self.rot = Chan(float(angle))
        self.lag = 0
        self.spring = None        # (hertz, damping ratio): the piece trails its keyed angle
        self._state = None
        self.g = puppet.group.group()
        self.world = (0.0, 0.0, 0.0)
        self.track = []           # (frame, x, y, angle)
        self.solved = None        # angle forced by a limb, in world terms

    def local_angle(self, f):
        target = self.rot.at(f - self.lag)
        if not self.spring:
            return target
        hz, zeta = self.spring
        if self._state is None:
            self._state = [target, 0.0]
        x, v = self._state
        w, dt = math.tau * hz, 1 / 24 / 4
        for _ in range(4):
            v += (w * w * (target - x) - 2 * zeta * w * v) * dt
            x += v * dt
        self._state = [x, v]
        return x

    def point(self, local):
        """Where a point of this piece sits right now, in puppet space."""
        x, y, a = self.world
        px, py = rot(local, a)
        return (x + px, y + py)


class Limb:
    def __init__(self, upper, lower, l1, l2, bend, target, tip=None):
        self.upper, self.lower, self.l1, self.l2, self.bend = upper, lower, l1, l2, bend
        self.target, self.tip = target, tip


class Puppet:
    def __init__(self, parent, name=""):
        self.group = parent.group()
        self.pieces: dict[str, Piece] = {}
        self.limbs: list[Limb] = []
        self.name = name

    def piece(self, name, parent=None, at=(0, 0), angle=0.0, lag=0, spring=None):
        p = Piece(self, name, self.pieces[parent] if parent else None, at, angle)
        p.lag, p.spring = lag, spring
        self.pieces[name] = p
        return p

    def limb(self, name, parent, at, l1, l2, bend, target, tip=False):
        """Two pieces that reach `target(frame)`. `bend` picks the side the joint folds to.

        With `tip`, a third piece sits at the end and keeps its own keyed angle (a hand or a foot).
        """
        upper = self.piece(name + "1", parent, at)
        lower = self.piece(name + "2", name + "1", (0, l1))
        end = self.piece(name + "3", name + "2", (0, l2)) if tip else None
        self.limbs.append(Limb(upper, lower, l1, l2, bend, target, end))
        return upper, lower, end

    def __getitem__(self, name):
        return self.pieces[name]

    # ------------------------------------------------------------ solving
    def _place(self, p, f):
        at = p.at.at(f)
        if p.parent is None:
            x, y, a = at[0], at[1], 0.0
        else:
            x, y = p.parent.point(at)
            a = p.parent.world[2]
        own = p.solved if p.solved is not None else p.local_angle(f)
        p.world = (x, y, a + own if p.solved is None else own)

    def pose(self, f):
        limb_of = {}
        for limb in self.limbs:
            limb_of[limb.upper.name] = limb
        for p in self.pieces.values():
            p.solved = None
        for p in self.pieces.values():      # pieces are made parents first
            if p.name in limb_of:
                limb = limb_of[p.name]
                self._place(p, f)
                sx, sy, _ = p.world
                tx, ty = limb.target(f)
                dx, dy = tx - sx, ty - sy
                reach = limb.l1 + limb.l2
                d = max(1e-6, min(math.hypot(dx, dy), reach * 0.9995))
                d = max(d, abs(limb.l1 - limb.l2) + 1e-3)
                base = math.atan2(dy, dx)
                inner = math.acos(max(-1, min(1, (limb.l1 ** 2 + d * d - limb.l2 ** 2) / (2 * limb.l1 * d))))
                a1 = base + limb.bend * inner
                ex, ey = sx + limb.l1 * math.cos(a1), sy + limb.l1 * math.sin(a1)
                hx, hy = sx + d * math.cos(base), sy + d * math.sin(base)
                a2 = math.atan2(hy - ey, hx - ex)
                p.solved = math.degrees(a1) - 90
                limb.lower.solved = math.degrees(a2) - 90
                self._place(p, f)
            else:
                self._place(p, f)
        return {name: p.world for name, p in self.pieces.items()}

    def run(self, start, end):
        """Work through the frames in order (springs need the past) and remember every pose."""
        for p in self.pieces.values():
            p._state, p.track = None, []
        for f in range(start, end + 1):
            self.pose(f)
            for p in self.pieces.values():
                p.track.append((f,) + p.world)

    def bake(self, start, end, twos=True, ones=()):
        """Write the performance as stepped keys. `ones` lists (first, last) spans shot on ones.

        A number for `twos` is a single frame instead: the puppet holds that pose, with no keys.
        """
        if twos is not True and twos is not False:
            return self.hold_pose(twos)
        self.run(start, end)
        single = lambda f: any(a <= f <= b for a, b in ones)
        for p in self.pieces.values():
            rows = [r for r in p.track if not twos or on_twos(r[0]) or single(r[0]) or r[0] in (start, end)]
            for i, prop in ((1, p.g.x), (2, p.g.y), (3, p.g.rotation)):
                keys, last = [], None
                for r in rows:
                    v = round(r[i], 2)
                    if v != last:
                        keys.append((r[0], v)); last = v
                if keys and keys[0][0] != 0:
                    keys.insert(0, (0, keys[0][1]))
                if len(keys) == 1:
                    keys.append((max(1, end), keys[0][1]))
                prop.hold(keys, fill="freeze")
            p.g.transform(at=(rows[0][1], rows[0][2]), rotation=rows[0][3])


    def hold_pose(self, f, run_in=36):
        """Set the puppet in its pose at one frame, with no keys: for a still."""
        self.run(max(0, f - run_in), f)
        for p in self.pieces.values():
            _, x, y, a = p.track[-1]
            p.g.transform(at=(x, y), rotation=a)


# ---------------------------------------------------------------- paper shapes
def taper(g, length, r0, r1, fill, x=0.0):
    """A limb piece: round at both ends, wider at one. It hangs from its pivot."""
    d = (f"M{x - r0:.2f} 0 A{r0:.2f} {r0:.2f} 0 0 1 {x + r0:.2f} 0 L{x + r1:.2f} {length:.2f} "
         f"A{r1:.2f} {r1:.2f} 0 0 1 {x - r1:.2f} {length:.2f} Z")
    return g.path(d, fill=fill)


def path_fn(rows):
    """A keyed point as a function of the frame: rows of (frame, (x, y), ease, arc)."""
    c = Chan(tuple(rows[0][1]))
    for row in rows:
        c.key(row[0], tuple(row[1]), *(row[2:] or ("io",)))
    return c.at


def spring_track(target, start, end, hz, zeta, x0=None):
    """A value that chases `target(frame)` on a spring: per-frame (frame, value) rows."""
    x = target(start) if x0 is None else x0
    v, out = 0.0, []
    w, dt = math.tau * hz, 1 / 24 / 4
    for f in range(start, end + 1):
        t = target(f)
        for _ in range(4):
            v += (w * w * (t - x) - 2 * zeta * w * v) * dt
            x += v * dt
        out.append((f, x))
    return out


def stepped(rows, twos=True, places=2):
    """Thin per-frame rows to stepped keys on twos, dropping repeats."""
    keys, last = [], None
    for f, v in rows:
        if twos and not on_twos(f) and (f, v) != rows[-1]:
            continue
        v = round(v, places)
        if v != last:
            keys.append((f, v)); last = v
    if keys[0][0] != 0:
        keys.insert(0, (0, keys[0][1]))
    if len(keys) == 1:
        keys.append((keys[0][0] + 1, keys[0][1]))
    return keys
