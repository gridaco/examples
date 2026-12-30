"""Shared stagecraft for Loose End: the clock, drawings on twos, cameras, the brush reveal, thread and yarn."""

from __future__ import annotations

import math
import random

from kit import Tr, bezier, clamp, hand, lerp, oval, poly, resample, ribbon, rot, spline, washed  # noqa: F401
from look import *  # noqa: F401,F403

BEAT, BAR = 12, 48


def drawings(f0: int, f1: int, step: int = 2):
    """Frames that get a new drawing: every second frame."""
    return range(f0, f1, step)


def on_twos(prop, fn, f0: int, f1: int, step: int = 2):
    """Key a property with one held value per drawing."""
    keys, last = [], None
    for f in drawings(f0, f1, step):
        v = fn(f)
        if v != last:
            keys.append((f, v))
            last = v
    if len(keys) == 1:
        keys.append((keys[0][0] + 1, keys[0][1]))
    prop.hold(keys, fill="freeze")


def camera(scene, name: str, cx, cy, zoom, f0: int, f1: int):
    """A camera whose move is stepped on twos, like the drawings."""
    cam = scene.camera(name, center=(cx(f0), cy(f0)), zoom=zoom(f0))
    for prop, fn in ((cam.center_x, cx), (cam.center_y, cy), (cam.zoom, zoom)):
        if any(fn(f) != fn(f0) for f in drawings(f0, f1)):
            on_twos(prop, lambda f, fn=fn: round(fn(f), 3), f0, f1)
    return cam


def paint_in(group, f0: int, dur: int, *, rows: int = 4, box=(-200, -60, W + 200, H + 80), width: float | None = None,
             angle: float = -6, bow: float = 60, flip: bool = False):
    """Reveal a group the way a wide brush would paint it: one sweeping back-and-forth pull, top to bottom.

    The strokes are bowed and tilted so that no two worlds arrive on the same straight bands.
    """
    x0, y0, x1, y1 = box
    pitch = (y1 - y0) / rows
    pts = []
    for i in range(rows):                      # each pull is an arc, drawn as short straight pieces: a curved
        y = y0 + pitch * (i + .5)              # brushed path this wide cannot be rendered under a very close camera
        arc = [(lerp(x0, x1, j / 14), y - 30 + 60 * j / 14 - bow * math.sin(math.pi * j / 14) * (1 if i % 2 else -1))
               for j in range(15)]
        pts += arc[::-1] if (i % 2) != flip else arc
    last = pts[-1]
    pts.append((last[0] + (500 if last[0] > W / 2 else -500), last[1] + 60))     # the ragged end lands off the page
    pts = [rot(p_, angle, (W / 2, H / 2)) for p_ in pts]
    p = group.mask(mode="alpha").path(poly(pts, False))
    st = p.stroke("#000000FF", width=width or pitch * 1.62, join="round", end=0)
    st.brush(TIP_FULL, type="stretch-progressive", slice=(0, 21))      # the tip's last 21 px are its ragged end
    ease = lambda t: t * t * (3 - 2 * t)
    keys = [(0, 0)] if f0 > 0 else []
    keys += [(f, round(ease((f - f0) / dur), 4)) for f in range(f0, f0 + dur + 1, 2)]
    st.end.hold(keys, fill="freeze")


def kinky(a, b, f, amp: float = 7.0, reach: float = 500.0):
    """Yarn that has just come out of a stitch: it keeps the kinks for a while, most of all near a."""
    L = math.dist(a, b) or 1
    count = max(8, int(L / 17))
    nx_, ny_ = -(b[1] - a[1]) / L, (b[0] - a[0]) / L
    pts = []
    for i in range(count + 1):
        u = i / count
        j = i - f // 2                                   # each kink is carried one step along per drawing
        k = amp * math.exp(-u * L / reach) * random.Random(j).uniform(.25, 1) * (1 if j % 2 else -1)
        k *= 0 if i in (0, count) else 1
        x, y = lerp(a, b, u)
        pts.append((x + nx_ * k, y + ny_ * k + math.sin(math.pi * u) * 8))
    return spline(pts, closed=False, k=.2)



def ball_draw(disc, wraps, f: int, at, r: float, ang: float, seed: int = 3):
    """The ball of yarn at a size and a turn."""
    if r < 2:
        disc.hide(f)
        wraps.hide(f)
        return
    rnd = random.Random(seed)
    disc.draw(f, spline(hand(oval(at[0], at[1], r, r * .97, 12), r * .02, ("ball", f // 6))))
    d = ""
    a0 = rnd.uniform(0, math.pi) + math.radians(ang)
    for fam, (turn, offs, bulge) in enumerate(((0, (-.5, -.2, .1, .4), .5), (1.15, (-.3, .05, .38), -.45),
                                              (2.2, (-.12, .2), .4))):       # three layers of winding
        if r <= 16 and fam:
            break
        c, s_ = math.cos(a0 + turn), math.sin(a0 + turn)
        for off in offs:
            half = math.sqrt(max(1 - off * off, 0)) * r * .97
            px, py = at[0] - s_ * off * r, at[1] + c * off * r
            p0, p1 = (px - c * half, py - s_ * half), (px + c * half, py + s_ * half)
            mid = (px - s_ * bulge * r * (1 - abs(off)), py + c * bulge * r * (1 - abs(off)))
            d += f"M{p0[0]:.1f} {p0[1]:.1f}Q{mid[0]:.1f} {mid[1]:.1f} {p1[0]:.1f} {p1[1]:.1f}"
    wraps.draw(f, d, width=max(2.0, r * .06))



def taut(a, b, f, sag: float = 0.0, buzz: float = 0.0):
    """A pulled thread from a to b: nearly straight, humming when it has just been plucked."""
    pts = []
    for i in range(9):
        u = i / 8
        x, y = lerp(a, b, u)
        y += math.sin(math.pi * u) * (sag + buzz * (1 if (f // 2) % 2 else -1))
        pts.append((x, y))
    return spline(pts, closed=False)


def panel(g, color, seed, wash=WASH_B):
    """A world is a painted panel that nearly fills the page; the next one is painted over it."""
    pts = [(64, 70), (640, 46), (1300, 66), (1858, 50), (1876, 540), (1860, 1030), (1280, 1044), (620, 1030),
           (50, 1040), (40, 520)]
    return patch(g, pts, color, seed=seed, wobble=9, wash=wash, k=.2)



def running(pts, f, amp: float = 5.0, count: int = 28, pin: bool = True):
    """Thread that is being pulled along its own length: small kinks travel down it."""
    c = resample(pts, count)
    out = []
    for i, q in enumerate(c):
        a, b = c[max(i - 1, 0)], c[min(i + 1, count - 1)]
        L = math.dist(a, b) or 1
        k = amp * random.Random(i - f // 2).uniform(-1, 1) * (0 if pin and i in (0, count - 1) else 1)
        out.append((q[0] - (b[1] - a[1]) / L * k, q[1] + (b[0] - a[0]) / L * k))
    return spline(out, closed=False, k=.2)


def note(at, s: float = 1.0, lean: float = 0.0) -> str:
    """A hummed note: a head, a stem, a flag."""
    x, y = at
    q = lambda px, py: rot((x + px * s, y + py * s), lean, (x, y))
    head = [q(*v) for v in oval(0, 0, 10, 7.5, 8, turn=-20)]
    stem = [q(7, -2), q(10, -2), q(10, -44), (*q(26, -30), 1), q(24, -24), q(10, -34), q(7, -34)]
    return spline(head) + poly([v[:2] for v in stem])


def worn_scarf(wrap, tail, f, k, long_: float = 1.0, wind: float = 1.0, s: float = 1.0, front: bool = False):
    """The scarf round his neck: a wrap over the collar and a tail that streams out behind him.

    `long_` is 1 for the scarf he dreams of, and next to nothing for the one he ends up with."""
    tx = k.tx
    band = [(-86, -246), (-30, -226), (34, -230), (86, -250)]
    wrap.draw(f, spline(hand(ribbon([tx(q) for q in band], [38 * s, 50 * s, 50 * s, 36 * s]), 1.0, ("wrap", f // 6)), k=.2))
    n0 = tx((-84, -244))
    if front:                                    # a short end, hanging on his chest
        c = [tx((44, -232)), tx((50, -196)), tx((46, -158))]
        tail.draw(f, spline(hand(ribbon(c, [40 * s, 44 * s, 42 * s]), .8, ("tail", f // 6)), k=.2))
        return c[-1]
    ln = 46 + 434 * long_
    count = max(3, int(ln / 30))
    c = []
    for i in range(count + 1):
        u = i / count
        wave = math.sin(f * .42 - u * (4.5 if long_ > .3 else 1.5)) * 30 * u * wind
        c.append((n0[0] - (ln * u * (.94 if wind else .3)) * s, n0[1] + (ln * u * (.12 if wind else .95) + wave + 18 * u) * s))
    out = ribbon(c, [44 * s] * len(c))
    d = spline(hand(out, .8, ("tail", f // 6)), k=.2)
    tail.draw(f, d)
    return c[-1]


def scissors_draw(parts, f, hand_n, fn, open_: float, sc: float = 1.0, aim: float = -70):
    """Scissors in a hand at hand_n that points along fn. Returns where the blades cross and the way they point.

    parts: steel, edge, fingers, rings. `open_` is the angle between the blades."""
    steel, edge, fing, rings = parts
    u0 = (math.cos(math.radians(aim)), math.sin(math.radians(aim)))
    n0 = (-u0[1], u0[0])
    mid = (hand_n[0] + fn[0] * 42 * sc, hand_n[1] + fn[1] * 42 * sc - 4 * sc)
    piv = (mid[0] + u0[0] * 42 * sc, mid[1] + u0[1] * 42 * sc)
    d = e = g_ = fg = ""
    for sgn in (1, -1):                                       # +1: the thumb's blade and ring
        a = math.radians(aim + sgn * open_ / 2)
        ux2, uy2 = math.cos(a), math.sin(a)
        px2, py2 = -uy2 * sgn, ux2 * sgn
        tip = (piv[0] + 88 * sc * ux2, piv[1] + 88 * sc * uy2)
        heel = (piv[0] - 38 * sc * ux2, piv[1] - 38 * sc * uy2)
        P = lambda along, side: (piv[0] + along * sc * ux2 + px2 * side * sc, piv[1] + along * sc * uy2 + py2 * side * sc)
        d += spline([P(-38, 3), P(0, 9), P(46, 7), (*tip, 1), (*P(0, -3), 1), P(-38, -3)], k=.16)
        g_ += poly([P(6, 0), P(80, 0)], False)
        g_ += spline(oval(piv[0], piv[1], 2.6 * sc, 2.6 * sc, 6)) if sgn > 0 else ""
        ring = (heel[0] - n0[0] * sgn * 9 * sc - u0[0] * 7 * sc, heel[1] - n0[1] * sgn * 9 * sc - u0[1] * 7 * sc)
        e += spline(oval(ring[0], ring[1], (12 if sgn > 0 else 16) * sc, (11 if sgn > 0 else 14) * sc, 8))
        base = ((hand_n[0] + (fn[0] * 10 + fn[1] * 15) * sc, hand_n[1] + (fn[1] * 10 - fn[0] * 15) * sc) if sgn > 0 else
                (hand_n[0] + (fn[0] * 22 - fn[1] * 5) * sc, hand_n[1] + (fn[1] * 22 + fn[0] * 5) * sc))
        away = (ring[0] - base[0], ring[1] - base[1])
        L_ = math.hypot(*away) or 1
        r_ = (13 if sgn > 0 else 17) * sc
        out = (ring[0] + away[0] / L_ * r_, ring[1] + away[1] / L_ * r_)
        fg += spline(ribbon([base, ring, out], [v * sc for v in ((16, 13, 9) if sgn > 0 else (27, 23, 15))]), k=.2)
    steel.draw(f, d)
    edge.draw(f, g_)
    fing.draw(f, fg)
    rings.draw(f, e)
    return (piv[0] + u0[0] * 40 * sc, piv[1] + u0[1] * 40 * sc), u0


def plied(pts, count: int | None = None, w: float = 7.0) -> str:
    """The twist of the yarn, for close shots: short slanted marks along a thread."""
    L = sum(math.dist(a, b) for a, b in zip(pts, pts[1:]))
    c = resample(pts, count or max(4, int(L / 22)))
    d = ""
    for a, b in zip(c, c[1:]):
        m = lerp(a, b, .5)
        l_ = math.dist(a, b) or 1
        ux, uy = (b[0] - a[0]) / l_, (b[1] - a[1]) / l_
        d += f"M{m[0] - ux * w * .6 + uy * w * .5:.1f} {m[1] - uy * w * .6 - ux * w * .5:.1f}L{m[0] + ux * w * .6 - uy * w * .5:.1f} {m[1] + uy * w * .6 + ux * w * .5:.1f}"
    return d


def shown(g, spans, end: int):
    """A group that is only there during some shots."""
    on_twos(g.opacity, lambda f: 1 if any(a <= f < b for a, b in spans) else 0, 0, end)
