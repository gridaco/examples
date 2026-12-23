"""Drawing and timing helpers for Loose End.

Nothing here knows about the story. The film is animated the way a cel film is:
Python works out every drawing, and each shape holds a drawing until the next one.
"""

from __future__ import annotations

import math
import random

from nothing import paint

Pt = tuple[float, float]


# ------------------------------------------------------------------ easing
def clamp(t: float, a: float = 0.0, b: float = 1.0) -> float:
    return a if t < a else b if t > b else t


def lerp(a, b, t):
    if isinstance(a, (tuple, list)):
        return tuple(lerp(x, y, t) for x, y in zip(a, b))
    return a + (b - a) * t


EASE = {
    "lin": lambda t: t,
    "in": lambda t: t * t * t,
    "out": lambda t: 1 - (1 - t) ** 3,
    "io": lambda t: t * t * (3 - 2 * t),
    "io2": lambda t: 4 * t ** 3 if t < .5 else 1 - (-2 * t + 2) ** 3 / 2,
    "snap": lambda t: 1 - (1 - t) ** 5,                      # leaves hard, lands soft
    "slow": lambda t: t ** 5,                                 # creeps, then goes
    "back": lambda t: 1 + 2.4 * (t - 1) ** 3 + 1.4 * (t - 1) ** 2,   # overshoots, comes back
    "hold": lambda t: 0.0,
}


class Tr:
    """A value keyed at frames. Each key names the ease of the stretch that follows it.

    Tr((0, 10), (12, 40, "out"), (30, 40))   # (frame, value[, ease])
    """

    def __init__(self, *keys):
        self.k = [(k[0], k[1], k[2] if len(k) > 2 else "io") for k in keys]

    def __call__(self, f: float):
        k = self.k
        if f <= k[0][0]:
            return k[0][1]
        for (f0, v0, e), (f1, v1, _) in zip(k, k[1:]):
            if f < f1:
                return lerp(v0, v1, EASE[e]((f - f0) / (f1 - f0)))
        return k[-1][1]


class Poses:
    """Poses keyed at frames: (frame, pose[, ease]). Numbers and points move; anything else takes the next
    pose's value as soon as the move starts. Two keys with the same pose make a hold."""

    def __init__(self, *keys):
        self.k = [(k[0], k[1], k[2] if len(k) > 2 else "io") for k in keys]

    def __call__(self, f: float) -> dict:
        k = self.k
        if f <= k[0][0]:
            return dict(k[0][1])
        for (f0, a, e), (f1, b, _) in zip(k, k[1:]):
            if f < f1:
                t = EASE[e]((f - f0) / (f1 - f0))
                out = {}
                for name, va in a.items():
                    vb = b.get(name, va)
                    if isinstance(va, bool) or isinstance(vb, bool) or isinstance(va, str) or isinstance(vb, str):
                        out[name] = vb if f > f0 else va
                    elif isinstance(va, (int, float)) and isinstance(vb, (int, float)):
                        out[name] = va + (vb - va) * t
                    elif isinstance(va, tuple) and isinstance(vb, tuple) and len(va) == len(vb) == 2:
                        out[name] = lerp(va, vb, t)
                    else:
                        out[name] = vb if f > f0 else va
                return out
        return dict(k[-1][1])


def settle(f: float, f0: float, amp: float, period: float = 9, decay: float = .22) -> float:
    """A damped wobble that starts at f0: follow-through for anything that was moved."""
    t = f - f0
    return 0.0 if t < 0 else amp * math.exp(-decay * t) * math.sin(t / period * math.tau)


def twos(f0: int, f1: int, step: int = 2) -> list[int]:
    """The frames that get a new drawing."""
    fs = list(range(f0, f1, step))
    return fs


# ------------------------------------------------------------------ geometry
def rot(p: Pt, deg: float, o: Pt = (0, 0)) -> Pt:
    a = math.radians(deg)
    c, s = math.cos(a), math.sin(a)
    x, y = p[0] - o[0], p[1] - o[1]
    return (o[0] + x * c - y * s, o[1] + x * s + y * c)


class X:
    """Place local points: scale about the origin, shear, turn clockwise, then move."""

    def __init__(self, at: Pt = (0, 0), turn: float = 0, sx: float = 1, sy: float = 1, parent: "X | None" = None,
                 skew: float = 0):
        self.at, self.turn, self.sx, self.sy, self.parent, self.skew = at, turn, sx, sy, parent, skew
        a = math.radians(turn)
        self.c, self.s = math.cos(a), math.sin(a)
        self.k = math.tan(math.radians(skew))

    def __call__(self, p):
        x, y = p[0] * self.sx, p[1] * self.sy
        x += y * self.k
        q = (self.at[0] + x * self.c - y * self.s, self.at[1] + x * self.s + y * self.c)
        if self.parent:
            q = self.parent(q)
        return (q[0], q[1], *p[2:]) if len(p) > 2 else q

    def pts(self, pts):
        return [self(p) for p in pts]

    def child(self, at: Pt = (0, 0), turn: float = 0, sx: float = 1, sy: float = 1, skew: float = 0) -> "X":
        return X(at, turn, sx, sy, self, skew)


def spline(pts, closed: bool = True, k: float = 1 / 6) -> str:
    """A smooth path through points. A third value on a point sharpens it: 1 is a corner."""
    m = len(pts)
    P = [(p[0], p[1]) for p in pts]
    sharp = [p[2] if len(p) > 2 else 0 for p in pts]

    def tan(i):
        if closed:
            a, b = P[(i - 1) % m], P[(i + 1) % m]
        else:
            a, b = P[max(i - 1, 0)], P[min(i + 1, m - 1)]
        s = (1 - sharp[i]) * k
        return ((b[0] - a[0]) * s, (b[1] - a[1]) * s)

    d = [f"M{P[0][0]:.1f} {P[0][1]:.1f}"]
    for i in range(m if closed else m - 1):
        j = (i + 1) % m
        t0, t1 = tan(i), tan(j)
        d.append(f"C{P[i][0] + t0[0]:.1f} {P[i][1] + t0[1]:.1f} {P[j][0] - t1[0]:.1f} {P[j][1] - t1[1]:.1f} "
                 f"{P[j][0]:.1f} {P[j][1]:.1f}")
    if closed:
        d.append("Z")
    return "".join(d)


def poly(pts, closed: bool = True) -> str:
    return "M" + "L".join(f"{p[0]:.1f} {p[1]:.1f}" for p in pts) + ("Z" if closed else "")


def oval(cx: float, cy: float, rx: float, ry: float, n: int = 8, turn: float = 0, start: float = 0):
    return [rot((cx + rx * math.cos(math.tau * (i / n) + start), cy + ry * math.sin(math.tau * (i / n) + start)),
                turn, (cx, cy)) for i in range(n)]


def hand(pts, amp: float, seed) -> list:
    """The same shape as a hand would repaint it: every point lands a little off."""
    rnd = random.Random(repr(seed))
    return [(p[0] + rnd.uniform(-amp, amp), p[1] + rnd.uniform(-amp, amp), *p[2:]) for p in pts]


def path_len(pts) -> float:
    return sum(math.dist(a, b) for a, b in zip(pts, pts[1:]))


def resample(pts, count: int):
    """Points at even distances along a polyline."""
    total = path_len(pts)
    if total == 0:
        return [pts[0]] * count
    out, acc, i = [pts[0]], 0.0, 0
    for j in range(1, count):
        want = total * j / (count - 1)
        while i < len(pts) - 2 and acc + math.dist(pts[i], pts[i + 1]) < want:
            acc += math.dist(pts[i], pts[i + 1])
            i += 1
        seg = math.dist(pts[i], pts[i + 1]) or 1
        out.append(lerp(pts[i], pts[i + 1], clamp((want - acc) / seg)))
    return out


def bezier(p0: Pt, p1: Pt, p2: Pt, p3: Pt, count: int = 16):
    out = []
    for i in range(count + 1):
        t = i / count
        u = 1 - t
        out.append((u ** 3 * p0[0] + 3 * u * u * t * p1[0] + 3 * u * t * t * p2[0] + t ** 3 * p3[0],
                    u ** 3 * p0[1] + 3 * u * u * t * p1[1] + 3 * u * t * t * p2[1] + t ** 3 * p3[1]))
    return out


def limb(a: Pt, b: Pt, bend: float, count: int = 8):
    """A soft arc from a to b that bows sideways by `bend` (positive is to the right of travel)."""
    mx, my = (a[0] + b[0]) / 2, (a[1] + b[1]) / 2
    dx, dy = b[0] - a[0], b[1] - a[1]
    L = math.hypot(dx, dy) or 1
    c = (mx - dy / L * bend * 1.33, my + dx / L * bend * 1.33)
    return bezier(a, lerp(a, c, .75), lerp(b, c, .75), b, count)


def two_bone(a: Pt, b: Pt, l1: float, l2: float, side: float = 1) -> Pt:
    """The elbow or knee between a and b for bones of length l1 and l2."""
    d = min(math.dist(a, b), l1 + l2 - .01) or .01
    x = (l1 * l1 - l2 * l2 + d * d) / (2 * d)
    h = math.sqrt(max(l1 * l1 - x * x, 0))
    ux, uy = (b[0] - a[0]) / (math.dist(a, b) or 1), (b[1] - a[1]) / (math.dist(a, b) or 1)
    return (a[0] + ux * x - uy * h * side, a[1] + uy * x + ux * h * side)


def ribbon(center, widths) -> list:
    """Outline of a band of varying width along a centre line: tapered limbs, tails, smears."""
    m = len(center)
    left, right = [], []
    for i, p in enumerate(center):
        a, b = center[max(i - 1, 0)], center[min(i + 1, m - 1)]
        dx, dy = b[0] - a[0], b[1] - a[1]
        L = math.hypot(dx, dy) or 1
        w = widths[i] if isinstance(widths, (list, tuple)) else widths
        left.append((p[0] - dy / L * w / 2, p[1] + dx / L * w / 2))
        right.append((p[0] + dy / L * w / 2, p[1] - dx / L * w / 2))
    return left + right[::-1]


# ------------------------------------------------------------------ rope
class Rope:
    """A thread as a chain of points. Pin points each step; the rest hang, lag and whip."""

    def __init__(self, pts, slack: float = 1.0, gravity: float = .9, drag: float = .965):
        self.p = [list(p) for p in pts]
        self.q = [list(p) for p in pts]
        self.rest = [math.dist(a, b) * slack for a, b in zip(pts, pts[1:])]
        self.g, self.drag = gravity, drag

    def length(self, total: float):
        """Pay the thread out or take it in: the whole chain becomes `total` long."""
        r = total / len(self.rest)
        self.rest = [r] * len(self.rest)

    def step(self, pins: dict[int, Pt], iters: int = 30, wind: float = 0.0):
        for i, (p, q) in enumerate(zip(self.p, self.q)):
            vx, vy = (p[0] - q[0]) * self.drag, (p[1] - q[1]) * self.drag
            q[0], q[1] = p[0], p[1]
            p[0] += vx + wind
            p[1] += vy + self.g
        for _ in range(iters):
            for i, pos in pins.items():
                self.p[i][0], self.p[i][1] = pos
            for i, r in enumerate(self.rest):
                a, b = self.p[i], self.p[i + 1]
                dx, dy = b[0] - a[0], b[1] - a[1]
                d = math.hypot(dx, dy) or 1e-6
                if d <= r:
                    continue                      # thread goes slack, it does not push
                k = (d - r) / d / 2
                a[0] += dx * k
                a[1] += dy * k
                b[0] -= dx * k
                b[1] -= dy * k
        for i, pos in pins.items():
            self.p[i][0], self.p[i][1] = pos
        return [tuple(p) for p in self.p]


# ------------------------------------------------------------------ cels
class Part:
    """One painted shape. `draw` gives it a new outline from a frame on; it holds until the next."""

    def __init__(self, fill=None, stroke=None, width: float = 0, tip: str | None = None, cap: str = "round",
                 join: str = "round", widths=None, blend: str | None = None, rule: str | None = None):
        self.fill, self.stroke, self.width, self.tip, self.cap, self.join = fill, stroke, width, tip, cap, join
        self.widths, self.blend, self.rule = widths, blend, rule
        self.events: dict[int, str | None] = {}       # frame -> outline, or None for "not there"
        self.wkeys: dict[int, float] = {}

    def draw(self, f: int, d: str, width: float | None = None):
        self.events[f] = d
        if width is not None:
            self.wkeys[f] = width

    def hide(self, f: int):
        self.events[f] = None

    @property
    def keys(self):
        return [(f, d) for f, d in sorted(self.events.items()) if d is not None]

    def emit(self, parent):
        """Drawings may have been made in any order; they are laid out in time here."""
        ev = sorted(self.events.items())
        keys, vis = [], []
        for f, d in ev:
            on = 0 if d is None else 1
            if d is not None and (not keys or keys[-1][1] != d):
                keys.append((f, d))
            if not vis or vis[-1][1] != on:
                vis.append((f, on))
        if not keys:
            return None
        if vis[0][0] > 0:
            vis.insert(0, (0, 0))
        while len(vis) > 1 and vis[0][1] == vis[1][1]:
            vis.pop(1)
        kw = {}
        if self.fill is not None:
            kw["fill"] = self.fill
        if self.rule:
            kw["fill_rule"] = self.rule
        sh = parent.path(keys[0][1], **kw)
        if self.stroke is not None:
            wk = []
            for f, w in sorted(self.wkeys.items()):
                if not wk or wk[-1][1] != w:
                    wk.append((f, w))
            st = sh.stroke(self.stroke, width=wk[0][1] if wk else self.width, cap=self.cap, join=self.join)
            if self.tip:
                if self.widths:
                    st.brush(self.tip, type="stretch", widths=self.widths)
                else:
                    st.brush(self.tip, type="stretch")
            if len(wk) > 1:
                st.width.hold(wk, fill="freeze")
        if self.blend:
            sh.transform(blend_mode=self.blend)
        if len(keys) > 1:
            sh.d.hold(keys, fill="freeze")
        sh.transform(opacity=vis[0][1])
        if len(vis) > 1:
            sh.opacity.hold(vis, fill="freeze")
        return sh


class Cels:
    """An ordered stack of parts, bottom first. Emit once every drawing has been made."""

    def __init__(self):
        self.parts: list[Part] = []

    def part(self, *a, **kw) -> Part:
        p = Part(*a, **kw)
        self.parts.append(p)
        return p

    def emit(self, parent):
        for p in self.parts:
            p.emit(parent)

    def hide(self, f: int):
        for p in self.parts:
            p.hide(f)


def washed(color: str, wash: str = "../art/wash.png"):
    """A flat colour with gouache mottle multiplied over it."""
    return [color, paint.image(wash, blend_mode="multiply")]


# ------------------------------------------------------------------ colour
def rgb(color: str) -> tuple[int, int, int]:
    return tuple(int(color[i:i + 2], 16) for i in (1, 3, 5))


def alpha(color: str, a: float) -> str:
    return color[:7] + f"{round(a * 255):02X}"


def mix(a: str, b: str, t: float) -> str:
    return "#" + "".join(f"{round(x + (y - x) * t):02X}" for x, y in zip(rgb(a), rgb(b))) + "FF"
