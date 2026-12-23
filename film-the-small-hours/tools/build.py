"""Build The Small Hours, a title sequence for a film that does not exist.

Run from the film folder with libnothing importable:

    python tools/build.py                       # the film, its timeline and its cover
    python tools/build.py --view 1350,1420,2.25 # freeze the camera at x,y,zoom for a style frame

Everything is drawn here. The clock is 24 fps at 96 BPM, so one beat is 15 frames
and one bar is 60. Set N4_BIN to the n4 executable: the credits are measured with it.
"""

from __future__ import annotations

import math
import os
import random
import struct
import sys
import zlib
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

import nothing as n
from nothing import paint
from nothing.timeline import Timeline
from nothing.typography import measure

import cast
import shots
from rig import stepped
from common import *  # noqa: F401,F403  (clock, palette, cues)
from common import BAR, BEAT, BELL, BLIND, CUT, END, FPS, H, LAST, LIT, OFF, ROOF, TYPED, W, WIN_H, WIN_W, wx, wy

ROOT = Path(__file__).resolve().parent.parent
N4 = os.environ.get("N4_BIN", "n4")
SCORE = "sound/score-placeholder.opus"

# ---------------------------------------------------------------- the credits
CREW = {  # each credit is painted on the bare wall beside its room: where its middle is, the job, the name
    "music": ((1484, 1420), ("MUSIC BY",), ("LENA", "MARCHETTI")),
    "design": ((1530, 1824), ("PRODUCTION", "DESIGN BY"), ("HENRIK", "SOLBERG")),
    "edit": ((2224, 1860), ("EDITED BY",), ("MARGUERITE", "OKAFOR")),
    "write": ((1980, 2300), ("WRITTEN BY",), ("NADIA", "BRANDT")),
}
TITLE = "THE SMALL HOURS"
LABEL = 39.0            # no label line is set smaller than this on screen: a cap height of about 28 px at 1080
SIGN_Y, SIGN_SIZE, SIGN_TRACK = 566, 190, 38


def quad(rnd: random.Random, w: float, h: float, j: float = 3.5) -> list[tuple[float, float]]:
    """A hand-cut rectangle: four corners nudged off square."""
    k = lambda: rnd.uniform(-j, j)
    return [(-w / 2 + k(), -h / 2 + k()), (w / 2 + k(), -h / 2 + k()),
            (w / 2 + k(), h / 2 + k()), (-w / 2 + k(), h / 2 + k())]


def opening(row: int, rnd: random.Random, grow: float = 0) -> str:
    """Path for one window opening. The top floor is arched."""
    j = lambda: rnd.uniform(-3, 3)
    w, h = WIN_W / 2 + grow, WIN_H / 2 + grow
    if row == 0:
        r = w
        return (f"M{-w + j():.1f} {h + j():.1f} L{-w:.1f} {-h + r:.1f} "
                f"A{r:.1f} {r:.1f} 0 0 1 {w:.1f} {-h + r:.1f} L{w + j():.1f} {h + j():.1f} Z")
    return (f"M{-w + j():.1f} {-h + j():.1f} L{w + j():.1f} {-h + j():.1f} "
            f"L{w + j():.1f} {h + j():.1f} L{-w + j():.1f} {h + j():.1f} Z")


# ---------------------------------------------------------------- motion helpers
def smooth(t: float) -> float:
    t = max(0.0, min(1.0, t))
    return t * t * t * (t * (6 * t - 15) + 10)


def feather(t: float, k: float = .38) -> float:
    """A move a camera operator makes: up to speed quickly, then a long, soft stop."""
    t = max(0.0, min(1.0, t))
    top = 1 / (k / 2 + (1 - k) / 3)
    if t < k:
        return top * t * t / (2 * k)
    u = (t - k) / (1 - k)
    return top * (k / 2 + (1 - k) * (1 - (1 - u) ** 3) / 3)


def eased(f0: int, f1: int, v0: float, v1: float, step: int = 1, fn=smooth) -> list[tuple[int, float]]:
    """Per-frame keys for one eased move, without its first frame."""
    return [(f, v0 + (v1 - v0) * fn((f - f0) / (f1 - f0))) for f in range(f0 + step, f1 + 1, step)]


def lerp(a, b, t):
    return a + (b - a) * t


def zlerp(a, b, t):
    return math.exp(lerp(math.log(a), math.log(b), t))


# ---------------------------------------------------------------- the camera
# One camera for every shot. Each returns (x, y, zoom) for a film frame.
def shot_open(f):       # one move: down from the moon and straight on in to the first lit room
    t = feather((f - CUT["crane_down"]) / (CUT["push"] + 40 - CUT["crane_down"]))
    u = smooth((f - CUT["push"] + 40) / (CUT["bass"] - CUT["push"] + 40))
    return lerp(1730, 1350, u), lerp(-560, 1420, t), zlerp(.74, .6, t) * zlerp(1, 2.9 / .6, u)


def span(f, a, b):
    return (f - CUT[a]) / (CUT[b] - CUT[a])


def shot_bass(f):       # a room and its credit, side by side
    t = span(f, "bass", "foot")
    return 1350 + 4 * t, 1420, zlerp(2.9, 3.04, t)


def shot_hang(f):       # two floors: her legs and the foot of the bass above, his wall under them
    t = span(f, "floor", "crash")
    return 1312, 1752 + 4 * t, zlerp(1.94, 2.02, t)


PANEL = 2.9             # how large a room stands when the frame splits into three of them


def shot_drop(f):       # her window alone and square on: the middle panel of what the frame is about to become
    return wx(2), wy(2), PANEL


INSERT = (7000, 1900)   # where the drawing for the thumb insert is kept, well away from the building


def shot_thumb(f):      # the cut is made by a thumb
    t = span(f, "thumb", "writer")
    return INSERT[0] + 30 - 30 * t, INSERT[1] + 6 * t, zlerp(1.0, 1.06, t)


def shot_side(f):       # the page, and then the window it was typed in: the same rectangle
    t = span(f, "side", "out")
    return wx(5), wy(3), zlerp(PAGE_Z, PAGE_Z * 1.03, t)


PAGE_Z = 2.5
WIDE_LOW, WIDE_ROOF = (1730, 1565, .578), (1730, 690, .56)
SNAP = (0, .3, .62, .85, .96, 1.0)      # a lens thrown back: most of the way in two frames, and a little too far


def about(point, a, b, u):
    """From view `a` to view `b`, with `point` crossing the frame in a straight line: a zoom about a thing, not about the middle."""
    z = zlerp(a[2], b[2], u)
    off = [lerp((point[i] - a[i]) * a[2], (point[i] - b[i]) * b[2], u) for i in (0, 1)]
    return point[0] - off[0] / z, point[1] - off[1] / z, z


def shot_out(f):        # the lens is thrown back off her window, and she is still in the frame when her lamp goes out
    k = f - CUT["out"]
    t = SNAP[k] if k < len(SNAP) else 1.0
    return about((wx(5), wy(3)), shot_side(CUT["out"]), WIDE_LOW, t)


_words = []


def sign_words():
    """Where each word of the sign starts and stops."""
    if not _words:
        marks, width = letters(TITLE, "Didot", SIGN_SIZE, 400, SIGN_TRACK)
        k = 0
        for word in TITLE.split(" "):
            xs = [1730 - width / 2 + x for _, x in marks[k:k + len(word)]]
            _words.append((xs[0] - SIGN_SIZE * .36, xs[-1] + SIGN_SIZE * .36))
            k += len(word)
    return _words


def shot_sign1(f):      # one word, as large as the frame will take
    a, b = sign_words()[0]
    return (a + b) / 2 + 30, SIGN_Y - 74, 1920 * .56 / (b - a)


def shot_sign2(f):      # two
    a, b = sign_words()[0][0], sign_words()[1][1]
    return (a + b) / 2 + 40, SIGN_Y - 96, 1920 * .8 / (b - a)


INTO = 12               # frames of the push at the last lit window


def shot_roof(f):       # and the whole roof; then straight at the one window that is still lit
    d = max(0, (f - CUT["title"] - 2 * BEAT) / (CUT["inside"] - CUT["title"] - 2 * BEAT))
    wide = WIDE_ROOF[0], WIDE_ROOF[1] - 16 * d, WIDE_ROOF[2] * zlerp(1, 1.03, d)
    u = min(1.0, max(0, (f - (CUT["inside"] - INTO)) / INTO)) ** 2.4
    return about((wx(3), wy(0)), wide, (wx(3), wy(0) - 20, 3.4), u)


def shot_end(f):        # the blind opens on the same roof, and the lens goes up off it into the morning
    d = feather((f - CUT["back"]) / (END - CUT["back"]), .3)
    return WIDE_ROOF[0], lerp(WIDE_ROOF[1] - 30, 400, d), WIDE_ROOF[2]


SHOTS = [("open", 0, shot_open), ("bass", CUT["bass"], shot_bass), ("hang", CUT["floor"], shot_hang),
         ("thumb", CUT["thumb"], shot_thumb), ("side", CUT["side"], shot_side),
         ("out", CUT["out"], shot_out), ("sign1", CUT["title"], shot_sign1), ("sign2", CUT["title"] + BEAT, shot_sign2),
         ("roof", CUT["title"] + 2 * BEAT, shot_roof), ("end", CUT["back"], shot_end)]


def sky_match(x, y, z):
    """The sky camera that goes with a facade camera: the sky is pinned to the roof line of the wide shot."""
    xw, yw, zw = WIDE_ROOF
    k = z / zw
    roof_wide, roof_here = 540 + (ROOF - yw) * zw, 540 + (ROOF - y) * z
    return 960 + (x - xw) * zw, roof_wide - (roof_here - 540) / k, k


def breathe(f, seed=0.0):
    """What an operator's hands add to a long lens: a few pixels, never the same twice."""
    return (2.2 * math.sin(f / 97 * math.tau + seed) + 1.1 * math.sin(f / 41 * math.tau + 2 * seed),
            1.6 * math.sin(f / 73 * math.tau + 1 + seed) + .9 * math.sin(f / 29 * math.tau + 3 * seed))


JOLT = (0, 11, -8, 6, -4, 3, -2, 1)                # what the floor does when a picture frame lands on it


def knock(f):
    k = f - CUT["crash"]
    if 0 <= k < len(JOLT):
        return JOLT[k]
    for t in cast.THUMPS:                              # and, less, when a foot does
        if 0 <= f - t < 5:
            return (0, 5, -3, 2, -1)[f - t]
    for t in cast.STAMPS:                              # this close, a heel is an event
        if 0 <= f - t < 4:
            return (1.3, -.8, .4, -.2)[f - t]
    return 0


ROLL = (0, 0, 0, 0, 96, 36, -12, 4)                           # a set that has just changed channel takes a moment to hold


def shot_at(f):
    fn = [fn for _, start, fn in SHOTS if start <= f][-1]
    return fn(f)


def direct(scene, view=None, depth=1.0, anchor=(1730, 1565)):
    """Give a scene the film's cameras. `depth` above one is a layer nearer the lens."""
    if view:
        scene.camera("still", center=(view[0], view[1]), zoom=view[2])
        return
    cams = []
    for i, (name, start, fn) in enumerate(SHOTS):
        stop = SHOTS[i + 1][1] if i + 1 < len(SHOTS) else END
        rows = []
        for f in range(start, stop):
            x, y, z = fn(f)
            if z > 1.2 and name not in ("drop", "out", "sign1", "sign2"):     # only the close shots are on the long lens
                bx, by = breathe(f, i)
                x, y = x + bx / z, y + (by + knock(f)) / z
            x, y = anchor[0] + (x - anchor[0]) * depth, anchor[1] + (y - anchor[1]) * depth
            rows.append((f, x, y, z))
        cam = scene.camera("shot-" + name, center=(rows[0][1], rows[0][2]), zoom=rows[0][3])
        for k, prop in ((1, cam.center_x), (2, cam.center_y), (3, cam.zoom)):
            keys = [(r[0], round(r[k], 4)) for r in rows]
            if keys[0][0] != 0:
                keys.insert(0, (0, keys[0][1]))
            if len({v for _, v in keys}) > 1:
                prop.linear(keys, fill="freeze")
        cams.append(cam)
        if i:
            scene.cut(to=cam, at=start)


# ---------------------------------------------------------------- the wall
def surround(g, row, rnd):
    """Stone trim around one opening, cut from slightly lighter paper."""
    g.path(opening(row, rnd, 30), fill=TRIM)
    if row != 0:
        cap = g.group(at=(0, -WIN_H / 2 - 42))
        cap.polygon(quad(rnd, WIN_W + 96, 26, 2.5), fill=TRIM_HI)
        cap.line((-WIN_W / 2 - 46, -13), (WIN_W / 2 + 46, -14)).stroke(TRIM_EDGE, width=2)
        cap.polygon([(-WIN_W / 2 - 34, 13), (WIN_W / 2 + 34, 13), (WIN_W / 2 + 24, 26), (-WIN_W / 2 - 24, 26)],
                    fill="#140C12FF")
        if row == 1:
            cap.polygon([(-WIN_W / 2 - 40, -15), (0, -58), (WIN_W / 2 + 40, -15)], fill=TRIM_HI)
            cap.polyline([(-WIN_W / 2 - 40, -15), (0, -58), (WIN_W / 2 + 40, -15)]).stroke(TRIM_EDGE, width=2)
    else:
        arch = g.path(opening(row, rnd, 30))
        arch.stroke(TRIM_EDGE, width=2, start=.2, end=.62)
        g.polygon([(-13, -WIN_H / 2 - 36), (13, -WIN_H / 2 - 36), (9, -WIN_H / 2 + 2), (-9, -WIN_H / 2 + 2)],
                  fill=TRIM_HI)
    sill = g.group(at=(0, WIN_H / 2 + 38))
    sill.polygon(quad(rnd, WIN_W + 92, 20, 2), fill=TRIM_HI)
    sill.line((-WIN_W / 2 - 44, -10), (WIN_W / 2 + 44, -9)).stroke(TRIM_EDGE, width=2)
    sill.polygon([(-WIN_W / 2 - 40, 10), (WIN_W / 2 + 40, 10), (WIN_W / 2 + 34, 20), (-WIN_W / 2 - 34, 20)],
                 fill="#140C12FF")
    for s in (-1, 1):
        sill.polygon([(s * 72 - 9, 10), (s * 72 + 9, 10), (s * 72 + 5, 30), (s * 72 - 5, 30)], fill=TRIM)
    g.path(opening(row, rnd, 9), fill=RECESS)


def sash(g, row, rnd, panes="cross"):
    lean = rnd.uniform(-2, 2)
    g.line((lean, -WIN_H / 2), (-lean, WIN_H / 2)).stroke(BAR_INK, width=7)
    if panes == "cross":
        y = -40 if row == 0 else -64
        g.line((-WIN_W / 2, y + lean), (WIN_W / 2, y - lean)).stroke(BAR_INK, width=7)


def facade(s):
    rnd = random.Random(1947)
    wall = s.group(name="wall")
    wall.rect(at=(1730, 1900), width=6000, height=2400,
              fill=paint.linear((0, -1200), (0, 1200), [(0, WALL_TOP), (1, WALL_LOW)]))
    for i in range(86):  # brick courses, barely there
        y = ROOF + 70 + i * 22 + rnd.uniform(-1, 1)
        wall.line((-1300, y), (4760, y + rnd.uniform(-2, 2))).stroke("#FFFFFF05", width=1.5)
    for c in (-0.5, 1.5, 3.5, 5.5, 7.5):  # piers between pairs of bays
        x = wx(c)
        wall.rect(at=(x, 1900), width=58, height=2400, fill="#2D1A28FF")
        wall.line((x - 29, ROOF), (x - 29, 3100)).stroke("#45283EFF", width=2)
        wall.line((x + 29, ROOF), (x + 29, 3100)).stroke("#140C12FF", width=3)
    for r in range(ROWS):  # string courses between floors
        y = wy(r) + 226
        wall.rect(at=(1730, y), width=6000, height=18, fill="#341D2FFF")
        wall.line((-1300, y - 9), (4760, y - 9)).stroke("#53314AFF", width=2)
        wall.line((-1300, y + 11), (4760, y + 11)).stroke("#110A0FFF", width=5)
    wall.rect(at=(1730, ROOF + 24), width=6000, height=48, fill="#3B2134FF")
    wall.line((-1300, ROOF), (4760, ROOF)).stroke("#7C4B70FF", width=2.5)
    for i in range(150):
        wall.rect(at=(-1280 + i * 40, ROOF + 62), width=18, height=20, fill="#341D2FFF")
    wall.line((-1300, ROOF + 78), (4760, ROOF + 78)).stroke("#110A0FFF", width=9)
    return wall


HERO = {"bassist", "hanger", "viewer", "writer"}


def glint(g, d, c, r, still):
    """Morning in a dark pane. It arrives a floor at a time, from the roof down."""
    pane = g.group()
    pane.mask().path(d)
    if (c * 3 + r * 5) % 7 in (1, 4, 5):                # not every pane faces the morning
        return
    lean = ((c * 7 + r * 5) % 9 - 4) * 9                # no two panes catch it quite alike
    band = pane.polygon([(-WIN_W / 2, 70 + lean), (WIN_W / 2, -84 + lean), (WIN_W / 2, -10 + lean * 1.4),
                         (-WIN_W / 2, 144 + lean * 1.4)], fill="#F2B07AFF")
    thin = pane.polygon([(-WIN_W / 2, -40 + lean), (WIN_W / 2, -194 + lean), (WIN_W / 2, -176 + lean),
                         (-WIN_W / 2, -22 + lean)], fill="#F2B07AFF" if (c + r) % 3 else "#F2B07A00")
    t = CUT["dawn"] + 24 + r * 16 + (c * 5) % 7
    for part in (band, thin):
        if still:
            part.transform(opacity=0)
        else:
            part.opacity.hold([(0, 0), (t, .08), (t + 8, .14), (t + 18, .2), (t + 30, .25)], fill="freeze")


def window(s, c, r, rnd, still=False):
    if (c, r) in BLIND:
        return None
    g = s.group(at=(wx(c), wy(r)), name=f"w{c}{r}")
    surround(g, r, rnd)
    d = opening(r, rnd)
    lit = LIT.get((c, r))
    g.path(d, fill=DARK_GLASS)  # what is left when the light is out
    g.polygon([(-WIN_W / 2, -WIN_H / 2 + 70), (-WIN_W / 2 + 60, -WIN_H / 2 + 20),
               (-WIN_W / 2 + 96, -WIN_H / 2 + 20), (-WIN_W / 2, -WIN_H / 2 + 120)], fill="#9FD8E00A")
    if not lit:
        glint(g, d, c, r, still)
        sash(g, r, rnd)
        return None
    (hi, lo), kind, (lx, ly) = lit
    glint(g, d, c, r, still)
    light = g.group(name=f"light{c}{r}")

    def lamp(hi, lo, set_light=False):
        """The light of one lamp: night air around the opening, lit stone, and flat pools of colour in the room."""
        on = light.group()
        on.rect(at=(0, 0), width=WIN_W + 44, height=WIN_H + 44, fill=alpha(hi, .12)).blur(24)
        on.path(opening(r, rnd, 30), fill=alpha(hi, .12))
        on.line((-WIN_W / 2 - 30, WIN_H / 2 + 27), (WIN_W / 2 + 30, WIN_H / 2 + 28)).stroke(alpha(hi, .8), width=3)
        pane = on.group()
        pane.mask().path(d)
        if set_light:   # a television throws a wedge, and leaves the rest of the room alone
            pane.rect(at=(0, 0), width=WIN_W + 40, height=WIN_H + 40, fill=shade(lo, .36))
            pane.polygon([(64, 34), (64, 102), (-110, 250), (-110, -170)], fill=mix(shade(lo, .36), hi, .42))
            pane.polygon([(64, 47), (64, 92), (-110, 150), (-110, -64)], fill=mix(lo, hi, .9))
            return on
        if kind == "hanger":   # papered walls and a ceiling light
            pane.rect(at=(0, 0), width=WIN_W + 40, height=WIN_H + 40, fill=mix(lo, hi, .38))
            for i in range(9):
                pane.rect(at=(-96 + i * 24, -20), width=11, height=WIN_H, fill=mix(lo, hi, .56))
            pane.polygon([(lx - 26, -150), (lx + 26, -150), (lx + 150, 118), (lx - 150, 118)], fill=alpha(hi, .34))
            pane.rect(at=(0, 134), width=WIN_W + 40, height=32, fill=shade(lo, .7))
        elif kind == "writer":  # one desk lamp, and the rest of the room left to itself
            pane.rect(at=(0, 0), width=WIN_W + 40, height=WIN_H + 40, fill=shade(mix(lo, hi, .2), .62))
            pane.polygon([(50, 22), (72, 40), (66, 150), (-100, 150), (-100, -52)], fill=mix(lo, hi, .42))
            pane.polygon([(53, 26), (68, 38), (40, 76), (-44, 78), (-70, -6)], fill=mix(hi, "#FFFFFFFF", .16))
        else:                   # a lamp on a cord, and the cone it throws
            pane.rect(at=(0, 0), width=WIN_W + 40, height=WIN_H + 40, fill=shade(lo, .7))
            pane.polygon([(lx - 18, ly), (lx + 18, ly), (lx + 190, 150), (lx - 190, 150)], fill=mix(lo, hi, .45))
            pane.polygon([(lx - 15, ly), (lx + 15, ly), (lx + 104, 150), (lx - 104, 150)], fill=hi)
            pane.polygon([(lx - 190, 132), (lx + 190, 132), (lx + 190, 150), (lx - 190, 150)], fill=mix(hi, "#FFFFFFFF", .22))
            pane.line((lx, -WIN_H / 2), (lx, ly - 12)).stroke(INK, width=2)
            pane.polygon([(lx - 9, ly - 13), (lx + 9, ly - 13), (lx + 20, ly + 2), (lx - 20, ly + 2)], fill=INK)
        return on

    if kind == "viewer" and not still:   # a television lights a room one channel at a time
        tints = dict(BLUE=BLUE, ROSE=ROSE, AMBER=AMBER, RED=RED, TEAL=TEAL, GREEN=cast.GREEN, STATIC=cast.STATIC)
        for i, (start, name) in enumerate(cast.CHANNELS):
            stop = cast.CHANNELS[i + 1][0] if i + 1 < len(cast.CHANNELS) else END + 1
            on = lamp(*tints[name], set_light=True)
            keys = [(0, 1 if start == 0 else 0)] + ([(start, 1)] if start else []) + ([(stop, 0)] if stop <= END else [])
            if len(keys) > 1:
                on.opacity.hold(keys, fill="freeze")
        glass = None
        flick = light.polygon([(50, 22), (72, 40), (66, 150), (-95, 150), (-95, -50)], fill="#FFFFFF24")
        flick.mask().path(d)
        tube = random.Random(12)                         # a picture is never the same brightness twice
        keys, f = [(0, 0)], 0
        while f < OFF[(c, r)] - 4:
            f += tube.choice((2, 2, 3, 4, 6))
            if f < OFF[(c, r)]:
                keys.append((f, tube.choice((0, 0, .35, .7, 1))))
        flick.opacity.hold(keys + [(OFF[(c, r)], 0)], fill="freeze")
    else:
        glass = lamp(hi, lo)
    room = light.group()
    room.mask().path(d)
    live = cast.ROOMS[kind](room, hi, lo, rnd, still)
    room.rect(at=(0, -WIN_H / 2 + 30), width=WIN_W + 20, height=70, fill=paint.linear(
        (0, -35), (0, 35), [(0, alpha(shade(lo, .25), .55)), (1, alpha(shade(lo, .25), 0))]))
    if kind not in HERO:   # the four rooms the film goes into have their windows open
        sash(light, r, rnd, "split" if kind == "blinds" else "cross")
    if not still:  # a lamp does not fade: it is on, and then it is not
        t = OFF[(c, r)]                                  # the room is still there, in what light is left
        light.opacity.hold([(0, 1), (t, .1), (t + 1, .06)], fill="freeze")     # off is off: what is left is the street's
    return {"group": g, "light": light, "glass": glass, "room": room, "kind": kind, "live": live,
            "colors": (hi, lo)}


# ---------------------------------------------------------------- type
def letters(copy: str, font: str, size: float, weight: int, tracking: float):
    """x positions for each letter of a tracked line, from its left edge. Text has no letter-spacing."""
    out, pen, space = [], 0.0, size * .34
    for word in copy.split(" "):
        line = measure(word, font=font, size=size, weight=weight, executable=N4)
        placed = line.draw(n.Scene(100, 100), at=(0, 0), fill="#FFFFFFFF")
        for i, piece in enumerate(placed):
            out.append((piece.text, pen + piece.x + i * tracking))
        pen += line.advance + len(placed) * tracking + space
    return out, pen - space - tracking


def set_line(parent, copy, at, *, font, size, weight=400, tracking=0, fill=GOLD, t_in=None, t_out=None,
             stagger=1.0, rise=None, align=0.0, pop=False):
    """Draw one tracked line and bring its letters up one after another.

    `align` is -1 for a line that starts at `at`, 0 for one centred on it, 1 for one that ends there.
    With `pop`, the line simply appears: for words that arrive with a light switch.
    """
    rise = size * .28 if rise is None else rise
    marks, width = letters(copy, font, size, weight, tracking)
    left = at[0] - width * (align + 1) / 2
    for i, (ch, x) in enumerate(marks):
        g = parent.group(at=(left + x, at[1]))
        g.text(ch, at=(0, 0), font=font, size=size, weight=weight, anchor="middle", fill=fill)
        if t_in is None:
            continue
        if pop:
            g.opacity.hold([(0, 0), (t_in, 1), (t_out, 0)], fill="freeze")
            continue
        t = t_in + round(i * stagger)
        g.opacity.linear([(0, 0), (t, 0), (t + 8, 1), (t_out, 1), (t_out + 10, 0)], fill="freeze")
        g.y.linear([(0, at[1] + rise), (t, at[1] + rise), (t + 3, at[1] + rise * .42),
                    (t + 6, at[1] + rise * .12), (t + 10, at[1])], fill="freeze")
    return width


def rule(parent, at, width, t_in, t_out, color=GOLD_DIM, weight=.8):
    line = parent.line((at[0] - width / 2, at[1]), (at[0] + width / 2, at[1]))
    line.stroke(color, width=weight)
    line.opacity.hold([(0, 0), (t_in, 1), (t_out, 0)], fill="freeze")


def fit(copy, font, size, tracking, width, weight=400):
    marks, w = letters(copy, font, size, weight, tracking)
    if w > width:
        k = width / w
        size, tracking = size * k, tracking * k
        marks, w = letters(copy, font, size, weight, tracking)
    return marks, w, size


def word(parent, copy, y, *, font="Futura", size=56.0, tracking=8.0, fill=GOLD, weight=700, width=316):
    """One centred line of wall paint: its group, its letters (a group each), and where they sit.

    The line sits in a slot of its own height, so it can come up into place from behind nothing.
    """
    marks, w, size = fit(copy, font, size, tracking, width, weight)
    slot = parent.group(at=(0, y))
    slot.mask().rect(at=(0, -size * .37), width=width + 60, height=size * 1.08)
    line = slot.group(at=(0, 0))
    glyphs = []
    for ch, x in marks:
        g = line.group(at=(x - w / 2, 0))
        g.text(ch, at=(0, 0), font=font, size=size, weight=weight, anchor="middle", fill=fill)
        glyphs.append(g)
    return line, glyphs, [x - w / 2 for _, x in marks], size


def rise(line, size, t_in, t_out):
    """A line comes up into its slot, a little too far, and sits back."""
    line.y.hold([(0, size * 1.2), (t_in, size * .46), (t_in + 1, size * .08), (t_in + 2, -size * .07), (t_in + 4, 0)],
                fill="freeze")
    line.opacity.hold([(0, 0), (t_in, 1), (t_out, 0)], fill="freeze")


def pop(node, t_in, t_out=None):
    """Something that is hung there, and then is not."""
    node.opacity.hold([(0, 0), (t_in, 1)] + ([(t_out, 0)] if t_out else []), fill="freeze")


def name_size(width=318, most=58.0):
    """Every name on the wall is one size: the largest at which the longest of them fits."""
    return min(fit(w, "Futura", most, most * .1, width, 700)[2]
               for key in ("music", "edit", "write") for w in CREW[key][2])


def block(parent, role, name, *, width=316, size=None, small=20.0, ink=None):
    """A credit: what they did, a rule, who they are."""
    size = size or name_size()
    size = min(fit(w, "Futura", size, size * .1, width + 14, 700)[2] for w in name)
    lead = size * 1.26
    top = -(small * 1.6 * len(role) + 26 + lead * len(name)) / 2 + small
    roles = [word(parent, r, top + i * small * 1.6, size=small, weight=500, tracking=small * .42,
                  fill=ink or GOLD, width=width) for i, r in enumerate(role)]
    y = top + (len(role) - 1) * small * 1.6 + 26
    bar = parent.line((-24, y), (24, y))
    bar.stroke(ink or GOLD_DIM, width=2)
    names = [word(parent, w, y + size * 1.1 + i * lead, size=size, tracking=size * .1, fill=ink or GOLD, width=width + 14)
             for i, w in enumerate(name)]
    return roles, bar, names, y + size * 1.1


def credits(scene):
    """Each credit is painted on the wall beside its room, and behaves like the job it names."""
    place = lambda key: scene.group(at=CREW[key][0])

    # music: a word to a beat
    at, role, name = CREW["music"]
    g, t, out = place("music"), CUT["bass"] - BEAT, CUT["foot"]
    roles, bar, names, _ = block(g, role, name)
    for line, _, _, size in roles:
        rise(line, size, t, out)
    bar.opacity.hold([(0, 0), (t + 3, 1), (out, 0)], fill="freeze")
    for i, (line, _, _, size) in enumerate(names):
        rise(line, size, t + (i + 1) * BEAT, out)

    # production design: a board hung on a nail, and no better at staying straight than the picture next door
    at, role, name = CREW["design"]
    hung = place("design").group(at=(0, -227), scale=(1.15, 1.15))
    hung.circle(at=(0, 0), r=4, fill=GOLD_DIM)
    hung.polyline([(-104, 62), (0, 0), (104, 62)]).stroke(GOLD_DIM, width=1.6)
    hung.rect(at=(0, 204), width=318, height=284, fill="#120B17FF").stroke(GOLD_DIM, width=2.4)
    block(hung.group(at=(0, 204)), role, name, width=250, size=name_size() * .86, small=LABEL / 1.94 / 1.15)
    t1, t2, t3 = cast.THUMPS
    crash = CUT["crash"]
    rest = lambda f: 0 if f < t2 else -2.5 if f < t3 else -4 if f < crash else -6
    x = v = 0.0
    rows, w, zeta, dt = [], math.tau * 1.25, .2, 1 / FPS / 4
    for f in range(END + 1):
        if f in cast.THUMPS:
            v += -60 if f == t2 else 60
        if f == crash:
            v -= 30
        for _ in range(4):
            v += (w * w * (rest(f) - x) - 2 * zeta * w * v) * dt
            x += v * dt
        rows.append((f, x))
    hung.rotation.hold(stepped(rows), fill="freeze")
    pop(hung, CUT["floor"] + 2, CUT["crash"] + 1)
    hung.y.hold([(0, -227), (CUT["floor"] + 2, -262), (CUT["floor"] + 3, -220), (CUT["floor"] + 4, -229), (CUT["floor"] + 5, -227)],
                fill="freeze")                                             # it is put up as we arrive, and the next stamp finds it


# ---------------------------------------------------------------- ironwork
def fire_escape(s):
    g = s.group(name="escape")
    x0, x1 = wx(6) - 170, wx(7) + 170
    rim = lambda a, b: g.line((a[0], a[1] - 3), (b[0], b[1] - 3)).stroke(IRON_RIM, width=1.5)
    for r in range(ROWS):
        y = wy(r) + 214
        g.line((x0, y), (x1, y)).stroke(IRON, width=10)
        rim((x0, y - 3), (x1, y - 3))
        g.line((x0, y - 78), (x1, y - 78)).stroke(IRON, width=6)
        rim((x0, y - 79), (x1, y - 79))
        for i in range(int((x1 - x0) // 24) + 1):
            x = x0 + i * 24
            g.line((x, y - 78), (x, y)).stroke(IRON, width=3)
        if r < ROWS - 1:  # a stair run down to the next landing
            a, b = (wx(6) + 70, y), (wx(7) - 70, y + PITCH_Y)
            for off in (0, -60):
                g.line((a[0], a[1] + off), (b[0], b[1] + off)).stroke(IRON, width=6 if off == 0 else 4)
            rim((a[0], a[1] - 62), (b[0], b[1] - 62))
            for i in range(1, 16):
                t = i / 16
                x, yy = a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t
                g.line((x - 12, yy), (x + 12, yy)).stroke(IRON, width=4)
    return g


def roofline(s):
    g = s.group(name="roof")
    tank = g.group(at=(330, ROOF))
    tank.polygon([(-64, -210), (64, -210), (58, -70), (-58, -70)], fill=IRON)
    tank.polygon([(-74, -210), (0, -268), (74, -210)], fill=IRON)
    for x in (-50, 0, 50):
        tank.line((x, -70), (x * 1.15, 0)).stroke(IRON, width=7)
    tank.line((-56, -34), (56, -34)).stroke(IRON, width=5)
    tank.line((-64, -210), (-58, -70)).stroke(IRON_RIM, width=1.5)
    tank.line((-74, -210), (0, -268)).stroke(IRON_RIM, width=1.5)
    g.rect(at=(2960, ROOF - 60), width=90, height=120, fill=IRON)
    g.rect(at=(2960, ROOF - 126), width=110, height=14, fill=IRON)
    g.line((2915, ROOF - 120), (2915, ROOF)).stroke(IRON_RIM, width=1.5)
    g.line((3180, ROOF), (3180, ROOF - 250)).stroke(IRON, width=4)
    for y, w in ((-230, 70), (-200, 50), (-170, 30)):
        g.line((3180 - w / 2, ROOF + y), (3180 + w / 2, ROOF + y)).stroke(IRON, width=3)
    return g


def sign(s, still=False):
    """The title, as a rooftop sign. It stands dark all night and is switched on at the end."""
    g = s.group(name="sign")
    marks, width = letters(TITLE, "Didot", SIGN_SIZE, 400, SIGN_TRACK)
    x0, x1 = 1730 - width / 2 - 60, 1730 + width / 2 + 60
    top, foot = SIGN_Y - 150, SIGN_Y + 16
    frame = g.group()
    for y in (top, SIGN_Y - 66, foot):
        frame.line((x0, y), (x1, y)).stroke(IRON, width=5)
        frame.line((x0, y - 3), (x1, y - 3)).stroke(alpha(IRON_RIM, .7), width=1.2)
    posts = int((x1 - x0) // 150) + 1
    for i in range(posts + 1):
        x = x0 + (x1 - x0) * i / posts
        frame.line((x, top - 8), (x, ROOF)).stroke(IRON, width=6)
        frame.line((x - 3, top - 8), (x - 3, ROOF)).stroke(alpha(IRON_RIM, .6), width=1.2)
        if i < posts:
            nx = x0 + (x1 - x0) * (i + 1) / posts
            a, b = ((x, foot), (nx, ROOF)) if i % 2 else ((x, ROOF), (nx, foot))
            frame.line(a, b).stroke(IRON, width=3.5)
    spill = g.line((x0 - 40, ROOF - 1), (x1 + 40, ROOF - 1))                                 # light on the parapet
    spill.stroke("#F2B95C66", width=3)
    words, start, order = TITLE.split(" "), 0, []
    for w, word in enumerate(words):
        order += [(w, k) for k in range(len(word))]
    rnd = random.Random(31)
    lit_keys = []
    for (ch, x), (w, k) in zip(marks, order):
        at = (1730 - width / 2 + x, SIGN_Y)
        deep = (at[0] + 4, at[1] + 5)                    # letters with sides: sheet-metal cans, not print
        g.text(ch, at=deep, font="Didot", size=SIGN_SIZE, anchor="middle", fill="#140911FF")
        g.text(ch, at=at, font="Didot", size=SIGN_SIZE, anchor="middle", fill="#22101CFF")
        on = g.group()
        on.text(ch, at=at, font="Didot", size=SIGN_SIZE, anchor="middle", fill="#F7C56A70").blur(8)
        on.text(ch, at=deep, font="Didot", size=SIGN_SIZE, anchor="middle", fill="#7A4E1CFF")
        on.text(ch, at=at, font="Didot", size=SIGN_SIZE, anchor="middle", fill="#FBE3A4FF")
        if still:
            continue
        t = CUT["title"] + w * BEAT + k * 2
        keys = [(0, 0), (t, .7), (t + 1, 0), (t + 3, 1)]
        if (w, k) == (1, 1):                           # one tube has never been right
            keys = [(0, 0), (t, .5), (t + 1, 0), (t + 9, .8), (t + 10, 0), (t + 12, .6), (t + 13, .1), (t + 15, 1),
                    (CUT["inside"] - INTO - 9, .05), (CUT["inside"] - INTO - 8, 1), (CUT["inside"] - INTO - 6, .05),
                    (CUT["inside"] - INTO - 4, 1)]
        on.opacity.hold(keys, fill="freeze")
        lit_keys.append(t + 3)
    if not still:
        for part in (spill,):
            part.opacity.hold([(0, 0)] + [(CUT["title"] + i * BEAT + 3, (i + 1) / 3) for i in range(3)], fill="freeze")
    return g


# ---------------------------------------------------------------- scenes
def build_facade(view=None, cover=None):
    """The building. `view` freezes the camera for a style frame; `cover` draws a still into that scene."""
    still = cover is not None
    s = cover if still else n.Scene(W, H, fps=FPS)
    if still:   # one scene has one camera, so the cover places the building by hand
        x, y, z = view
        s = s.group(at=(W / 2 - x * z, H / 2 - y * z), scale=(z, z), pivot=(0, 0))
    world = s.group(name="world")
    roofline(world)
    sign(world, still)
    facade(world)
    rnd = random.Random(404)
    bays = world.group(name="bays")
    bays.mask().rect(at=(1730, ROOF + 1200), width=6000, height=2400)
    windows = {}
    for r in range(ROWS):
        for c in range(COLS):
            windows[(c, r)] = window(bays, c, r, rnd, still)
    fire_escape(world)
    world.ellipse(at=(2500, 2250), rx=1500, ry=520, fill="#4A4FB016").blur(170)   # low haze
    # the sign lights the top of the building, and morning lights the rest
    x0, x1 = 1730 - 1300, 1730 + 1300
    wash = world.polygon([(x0, ROOF), (x1, ROOF), (x1 + 160, ROOF + 330), (x0 - 160, ROOF + 330)], fill=paint.linear(
        (0, ROOF), (0, ROOF + 330), [(0, "#F2B95C30"), (1, "#F2B95C00")]))
    if not still:
        wash.opacity.hold([(0, 0)] + [(CUT["title"] + i * BEAT + 3, (i + 1) / 3) for i in range(3)], fill="freeze")
        day = world.rect(at=(1730, ROOF + 1200), width=6000, height=2400, fill="#F2A27CFF")
        day.opacity.hold([(0, 0), (CUT["dawn"] + 24, .03), (CUT["dawn"] + 44, .055), (CUT["dawn"] + 64, .08),
                          (CUT["dawn"] + 88, .1)], fill="freeze")
        cast.thumb_insert(world, INSERT, TEAL)
    if still:
        return s, windows

    credits(s)
    direct(s, view)
    return s, windows


def build_sky(view=None, cover=None):
    s = cover or n.Scene(W, H, fps=FPS, background="#050A14FF")
    s.rect(at=(960, 540), width=W + 1400, height=H + 900, fill=paint.linear(
        (0, -990), (0, 990), [(0, "#03060EFF"), (.25, "#040913FF"), (.62, "#0C0F39FF"), (1, "#181D66FF")]))
    bands = [(-460, "#0B1731FF"), (150, "#162347FF"), (250, "#2B3162FF"), (350, "#3D3769FF"), (506, "#7A4A79FF"),
             (534, "#B25D6FFF"), (550, "#DE8163FF"), (563, "#F0A868FF"), (574, "#F6CD8AFF")]
    cutter = random.Random(21)
    for i, (y, colour) in enumerate(bands):        # dawn is cut from strips of paper, and laid in from the horizon up
        edge = [(x, y + cutter.uniform(-5, 5)) for x in range(-760, 2701, 173)]
        strip = s.polygon(edge + [(2700, 1560), (-760, 1560)], fill=colour)
        if cover:
            strip.transform(opacity=0)
            continue
        t = CUT["dawn"] + (len(bands) - 1 - i) * 10
        strip.opacity.hold([(0, 0), (t, .35), (t + 3, .7), (t + 6, 1)], fill="freeze")
    stars = s.group()
    rnd = random.Random(88)
    for _ in range(420):
        r = rnd.choice((.9, 1.1, 1.3, 1.6, 2.2))
        stars.circle(at=(rnd.uniform(-650, W + 650), rnd.uniform(-420, 700)), r=r,
                     fill=alpha("#F4EBD2FF", rnd.uniform(.25, .9)))
    if not cover:
        stars.opacity.hold([(0, 1)] + [(CUT["dawn"] + 6 + i * 10, round(1 - (i + 1) / 6, 2)) for i in range(6)],
                           fill="freeze")                                  # they go out a strip at a time too
        twinkle = random.Random(9)                  # a few of them are not steady
        for _ in range(26):
            star = s.circle(at=(twinkle.uniform(1100, 2300), twinkle.uniform(-160, 420)), r=twinkle.choice((1.6, 2.0, 2.6)),
                            fill="#FFF6DCFF")
            keys, f = [(0, twinkle.choice((0, 1)))], 0
            while f < CUT["bass"]:
                f += twinkle.choice((3, 5, 8, 13, 21))
                if f < CUT["bass"]:
                    keys.append((f, twinkle.choice((0, .4, 1))))
            star.opacity.hold(keys + [(CUT["bass"] + 1, 0)], fill="freeze")
        cloud = s.group(at=(0, MOON[1] + 26))       # and one cloud is on its way past the moon
        cloud.path("M-230 0 C-200 -26 -120 -30 -80 -16 C-40 -40 60 -38 100 -14 C150 -22 220 -14 250 0 Z", fill="#0E1430FF")
        cloud.path("M-150 14 C-110 0 -30 -4 10 8 C60 -2 130 2 170 14 Z", fill="#141B3CFF")
        cloud.x.hold(stepped([(f, MOON[0] - 330 + f * 2.3) for f in range(0, CUT["bass"])]), fill="freeze")
    moon = s.group(at=MOON, rotation=-24)
    moon.path("M0 -30 A30 30 0 0 0 0 30 A42 42 0 0 1 0 -30 Z", fill="#F3E6B0FF")
    if not cover:
        moon.opacity.linear([(0, 1), (CUT["dawn"], 1), (END, .45)], fill="freeze")
    for x, y, rx in ((500, 250, 520), (1500, 420, 640), (900, 560, 760)):
        s.ellipse(at=(x, y), rx=rx, ry=26, fill="#4A55A01C").blur(30)
    if cover:
        return s
    flock = s.group()                               # the first ones up
    feather_ = random.Random(4)
    for i in range(7):
        bird = flock.group(at=(-i * 36 + feather_.uniform(-9, 9), abs(i - 2) * 17 + feather_.uniform(-6, 6)))
        up = bird.path("M-10 -5 Q-5 -8 0 0 Q5 -8 10 -5")
        down = bird.path("M-10 4 Q-5 -1 0 0 Q5 -1 10 4")
        phase = feather_.randrange(8)
        beat = [(f, 1 if ((f + phase) // 4) % 2 == 0 else 0) for f in range(0, END + 1, 4)]
        for wing, keys in ((up, beat), (down, [(f, 1 - v) for f, v in beat])):
            wing.stroke("#150F1EFF", width=2.4, cap="round")
            wing.opacity.hold(keys, fill="freeze")
    start = CUT["dawn"] + 62
    flock.x.hold(stepped([(f, -260 + max(0, f - start) * 8.2) for f in range(END + 1)]), fill="freeze")
    flock.y.hold(stepped([(f, 340 - max(0, f - start) * .62) for f in range(END + 1)]), fill="freeze")
    # the sky is far away: it answers the crane, but only a little
    if view:
        return s
    cam = s.camera("sky", center=SKY_OPEN[:2], zoom=SKY_OPEN[2])
    a, b = CUT["crane_down"], CUT["push"] + 40
    move = lambda v0, v1, z=False: [(0, v0)] + eased(a, b, v0, v1, fn=feather) if not z else \
        [(0, v0)] + [(f, zlerp(v0, v1, feather((f - a) / (b - a)))) for f in range(a + 1, b + 1)]
    cam.center_x.linear(move(SKY_OPEN[0], 960), fill="freeze")
    cam.center_y.linear(move(SKY_OPEN[1], 596), fill="freeze")
    cam.zoom.linear(move(SKY_OPEN[2], 1.0, True), fill="freeze")
    # the sign comes on in three cuts, and the sky is cut with it
    for name, at, fn in SHOTS:
        if name in ("sign1", "sign2"):
            x, y, k = sky_match(*fn(at))
            s.cut(to=s.camera("sky-" + name, center=(x, y), zoom=k), at=at)
    s.cut(to=s.camera("sky-wide", center=(960, 540), zoom=1.0), at=CUT["title"] + 2 * BEAT)
    up = s.camera("sky-end", center=(960, 540), zoom=1.0)                # and it goes up with the last shot
    up.center_y.linear([(0, 540)] + [(f, round(sky_match(*shot_end(f))[1], 3)) for f in range(CUT["back"], END + 1)], fill="freeze")
    s.cut(to=up, at=CUT["back"])
    return s


def build_near():
    """The roof across the street, out of focus. It is only in the way while the crane comes down past it."""
    s = n.Scene(W, H, fps=FPS)
    g = s.group(name="near")
    ink, rim = "#04050DFF", "#1B1E48FF"
    y0 = -1280                                           # where the far roof's clutter sits, in this layer's own space
    mast = g.group(at=(760, y0))
    mast.line((0, -420), (0, 620)).stroke(ink, width=18)
    for y, w in ((-380, 320), (-300, 250), (-220, 170)):
        mast.line((-w / 2, y), (w / 2, y)).stroke(ink, width=11)
    mast.line((-8, -420), (-8, 620)).stroke(rim, width=2)
    stack = g.group(at=(2960, y0 + 250))
    stack.polygon([(-140, -280), (140, -280), (170, 560), (-170, 560)], fill=ink)
    stack.rect(at=(0, 580), width=900, height=60, fill=ink)        # the ridge it stands on
    stack.rect(at=(0, -300), width=340, height=50, fill=ink)
    for x in (-84, 56):
        stack.rect(at=(x, -380), width=72, height=120, fill=ink)
    stack.line((-140, -280), (-170, 560)).stroke(rim, width=2.5)
    for ya, yb, sag in ((-250, -120, 150), (-170, 10, 190), (420, 300, 120)):
        g.path(f"M-400 {y0 + ya} Q1500 {y0 + (ya + yb) / 2 + sag} 3900 {y0 + yb}").stroke(ink, width=7)
    g.blur(11)
    direct(s, None, depth=1.9)
    return s


MOON = (1700, 112)
SKY_OPEN = (MOON[0], MOON[1] + 58, 2.3)       # the first frame: the moon, where a studio mark would be


def build_overlay():
    s = n.Scene(W, H, fps=FPS)
    # opening card, under the moon
    set_line(s, "HALF MOON PICTURES", (960, 598), font="Futura", size=50, weight=700, tracking=19, t_in=10, t_out=42,
             pop=True)
    rule(s, (960, 640), 80, 13, 42, weight=2)
    set_line(s, "PRESENTS", (960, 706), font="Futura", size=LABEL, weight=500, tracking=17, t_in=16, t_out=42, pop=True)
    # the last credit, in the sky over the sign, switched on like everything else. It steps out for the close shot
    t = CUT["back"] + 12
    last = s.group()
    set_line(last, "DIRECTED BY", (960, 116), font="Futura", size=LABEL, weight=500, tracking=17, t_in=t, t_out=END + 20,
             pop=True)
    rule(last, (960, 152), 60, t, END + 20, weight=2)
    set_line(last, "AUGUST LINDQVIST", (960, 232), font="Futura", size=64, weight=700, tracking=10, t_in=t + BEAT,
             t_out=END + 20, pop=True)
    # the last click of the remote changes the film's channel too: two frames between stations
    k = CUT["writer"]
    off = s.rect(at=(960, 540), width=W + 200, height=H + 200, fill="#06070CFF")     # the set goes to a line first
    off.opacity.hold([(0, 0), (k - 2, 1), (k + 1, 0)], fill="freeze")
    line = s.rect(at=(960, 540), width=W + 200, height=10, fill="#EAF2FFFF")
    line.opacity.hold([(0, 0), (k - 2, 1), (k, 0)], fill="freeze")
    line.scale_x.hold([(0, 1), (k - 2, 1), (k - 1, .46)], fill="freeze")
    halo = s.rect(at=(960, 540), width=W + 200, height=70, fill="#9FB6FF55")
    halo.blur(18)
    halo.opacity.hold([(0, 0), (k - 2, 1), (k, 0)], fill="freeze")
    snow = s.rect(at=(960, 540), width=W + 200, height=H + 200, fill=paint.image("../art/static.png"))
    snow.scale_y.hold([(0, 1), (k, .34), (k + 1, 1)], fill="freeze")
    snow.opacity.hold([(0, 0), (k, 1), (k + 7, .7), (k + 9, .5), (k + 11, .32), (k + 13, .16), (k + 15, 0)], fill="freeze")
    jit = random.Random(17)
    snow.x.hold([(0, 960)] + [(k + i, 960 + jit.randint(-60, 60)) for i in range(15)], fill="freeze")
    snow.y.hold([(0, 540)] + [(k + i, 540 + jit.randint(-60, 60)) for i in range(15)], fill="freeze")
    grain = finish(s)
    rnd = random.Random(5)
    grain.x.hold([(f, 960 + rnd.randint(-36, 36)) for f in range(0, END + 1, 2)], fill="freeze")
    grain.y.hold([(f, 540 + rnd.randint(-36, 36)) for f in range(0, END + 1, 2)], fill="freeze")
    black = s.rect(at=(960, 540), width=W, height=H, fill="#000000FF")
    black.opacity.linear([(0, 1), (16, 0), (END - 16, 0), (END - 2, 1)], fill="freeze")
    return s


def finish(s, grain="../art/grain.png"):
    """Vignette and grain: the two things that keep flat artwork from looking like a screen."""
    s.rect(at=(960, 540), width=W, height=H, fill=paint.radial(
        (0, 0), 1250, [(0, "#00000000"), (.34, "#00000000"), (.52, "#0000000C"), (.68, "#00000030"),
                        (.84, "#00000068"), (1, "#000000A8")]))
    return s.rect(at=(960, 540), width=W + 80, height=H + 80, fill=paint.image(grain))


def build_cover():
    s = n.Scene(W, H, fps=FPS, background="#050A14FF")
    build_sky(cover=s)
    build_facade((1730, 690, .56), cover=s)
    finish(s, "art/grain.png")
    return s


def write_grain(path: Path, w=W + 80, h=H + 80, seed=7, most=7, gain=1.9) -> None:
    rnd = random.Random(seed)
    px = bytearray()
    for _ in range(w * h):
        v = 255 if rnd.random() > .45 else 0
        px += bytes((v, v, v, min(most, int(abs(rnd.gauss(0, 1)) * gain))))
    raw = b"".join(b"\0" + bytes(px[y * w * 4:(y + 1) * w * 4]) for y in range(h))
    chunk = lambda t, d: struct.pack(">I", len(d)) + t + d + struct.pack(">I", zlib.crc32(t + d))
    path.write_bytes(b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", struct.pack(">IIBBBBB", w, h, 8, 6, 0, 0, 0))
                     + chunk(b"IDAT", zlib.compress(raw, 6)) + chunk(b"IEND", b""))


def write_static(path: Path, w=640, h=360, seed=3) -> None:
    """Television snow: coarse, cold, with the dark bars of a picture that has lost its hold."""
    rnd = random.Random(seed)
    rows = []
    for y in range(h):
        bar = .35 if (y // 46) % 3 == 0 else 1.0
        row = bytearray(b"\0")
        for _ in range(w):
            v = int(min(255, max(0, rnd.gauss(150, 70))) * bar)
            row += bytes((int(v * .86), int(v * .92), v, 255))
        rows.append(bytes(row))
    chunk = lambda t, d: struct.pack(">I", len(d)) + t + d + struct.pack(">I", zlib.crc32(t + d))
    path.write_bytes(b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", struct.pack(">IIBBBBB", w, h, 8, 6, 0, 0, 0))
                     + chunk(b"IDAT", zlib.compress(b"".join(rows), 6)) + chunk(b"IEND", b""))


MARKERS = [("moon", 0, "The moon, and the company card"), ("crane-down", CUT["crane_down"], "Crane down past the roof opposite"),
           ("push", CUT["push"], "Straight on in to the first window"), ("music", CUT["bass"], "Music by"),
           ("floor", CUT["foot"], "Down through the floor"), ("design", CUT["floor"], "Production design by"),
("split", CUT["crash"], "The picture falls: three rooms at once"),
           ("edit", cast.CLICKS[0], "Edited by"), ("thumb", CUT["thumb"], "The last click"),
           ("write", CUT["writer"], "Snow, a page, Written by"), ("window", CUT["side"], "The page becomes her window"),
           ("lights-out", CUT["out"], "Lights out"), ("title", CUT["title"], "The sign comes on, a word to a cut"),
           ("dawn", CUT["dawn"], "Dawn"), ("inside", CUT["inside"], "From inside the last lit room"),
           ("last-light", CUT["last"], "The last light"), ("sign", CUT["back"], "The sign stays on")]


def kit():
    """What a shot outside this file needs from it."""
    return {"window": window, "set_line": set_line, "fit": fit, "letters": letters, "wx": wx, "wy": wy, "PANEL": PANEL,
            "LABEL": LABEL, "GOLD": GOLD, "GOLD_DIM": GOLD_DIM}


INSERTS = [("floor", CUT["foot"], CUT["floor"], shots.build_floor),
           ("split", CUT["crash"] + 1, CUT["thumb"], lambda: shots.build_split(kit())),
           ("desk", CUT["writer"], CUT["side"] + 8, lambda: shots.build_desk(kit())),
           ("inside", CUT["inside"], CUT["back"] + 17, shots.build_inside)]


def main():
    view = None
    if "--view" in sys.argv:
        view = tuple(float(v) for v in sys.argv[sys.argv.index("--view") + 1].split(","))
    (ROOT / "art").mkdir(exist_ok=True)
    if not (ROOT / "art" / "static.png").exists():
        write_static(ROOT / "art" / "static.png")
    if not (ROOT / "art" / "paper.png").exists():        # the insert is drawn on a rougher sheet than the film's grain
        write_grain(ROOT / "art" / "paper.png", w=960, h=540, seed=19, most=30, gain=11)
    facade_scene, _ = build_facade(view)
    edit = Timeline(W, H, fps=FPS, name="The Small Hours")
    edit.place("scenes/sky.nothing", start=0, duration=END, track="V1")
    edit.place("scenes/facade.nothing", start=0, duration=END, track="V2")
    edit.place("scenes/near.nothing", start=0, duration=CUT["push"] + 40, track="V3")
    inserts = {}
    for name, start, stop, make in INSERTS:               # the shots that leave the facade lie over it while they are on
        path = f"scenes/{name}.nothing"
        edit.place(path, start=start, duration=stop - start, track="V3", source_start=start)
        inserts[path] = make().freeze()
    edit.place("scenes/overlay.nothing", start=0, duration=END, track="V4")
    if (ROOT / SCORE).exists():
        edit.place(SCORE, start=0, duration=END, track="A1")
    for name, at, label in MARKERS:
        edit.marker(name, at=at, label=label)
    files = edit.files(drawings={
        "scenes/sky.nothing": build_sky(view).freeze(),
        "scenes/facade.nothing": facade_scene.freeze(),
        "scenes/near.nothing": build_near().freeze(),
        "scenes/overlay.nothing": build_overlay().freeze(),
        **inserts,
    })
    for path, data in files.items():
        target = ROOT / path
        target.parent.mkdir(exist_ok=True)
        target.write_bytes(data)
    (ROOT / "thumbnail.nothing").write_bytes(build_cover().freeze().ncf())
    grain = ROOT / "art" / "grain.png"
    grain.parent.mkdir(exist_ok=True)
    if not grain.exists():
        write_grain(grain)
    if not (ROOT / "art" / "static.png").exists():
        write_static(ROOT / "art" / "static.png")


if __name__ == "__main__":
    main()
