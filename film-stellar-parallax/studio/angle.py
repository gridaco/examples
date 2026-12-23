"""Fold the yearly trace into a triangle, then shrink its base to eye width.

The first ellipse is apparent motion on the sky. The second circle is
Earth's orbit in plan. The gold wedge marks half the opening. The
handwritten 0.13″ is Vega's measured parallax, independent of page layout.
"""

from math import atan2, cos, radians, sin, tan
from pathlib import Path

import nothing as n

from . import telescope
from .beats import HOLD, SOFT
from .camera import Curve
from .orbit import ease, sampled_track, semiaxes
from .ruler import BLUE, GOLD, ink, key, size


# Pick up the ellipse and star where the telescope leaves them.
CENTRE, HORIZON = telescope.CENTRE
TRACE = telescope.TRACE
SUN, VEGA = 395, 1539
RADIUS = 166
ARC = 251

# Route each endpoint of both sightlines through the same keys as its light.
# First the sky opens out, then Vega retreats, then the orbit becomes a model.
OPEN, LAND = 68, 144
RETREAT, OUT = 287, 324
FOLD, MODEL = 321, 373
WEDGE_OUT = 304
SUN_X = [(OPEN, CENTRE), (LAND, SUN, HOLD), (FOLD, SUN), (MODEL, 300)]
STAR_X = [(OPEN, telescope.STAR_AT_END[0]), (LAND, VEGA, HOLD), (RETREAT, VEGA), (OUT, 2150)]
MODEL_Y, MODEL_SCALE = 258, .68


def reveal(group, first, full, last, gone):
    key(group.opacity, (first, 0), (full, 1, HOLD), (last, 1), (gone, 0))


def write(group, path, frame, width=3.5):
    stroke = ink(group, path, GOLD, width, end=0)
    key(stroke.end, (frame, 0), (frame + 34, 1))


def handwriting(group, first, letters):
    """Each letter gets a slight turn and seven frames of pen time."""
    for delay, x, y, tilt, path, *width in letters:
        glyph = group.group(at=(x, y), rotation=tilt)
        stroke = ink(glyph, path, GOLD, width[0] if width else 5.4, end=0)
        start = first + delay
        key(stroke.end, (start, 0), (start + 7, 1), ease="linear")


PARALLAX = [
    (0, 0, 0, -2, "M24 1 C6 1 -5 53 16 54 C39 56 45 1 24 1Z"),
    (2, 44.5, -1.5, 1, "M5 50 l0 1", 8),
    (4, 61, .5, 0, "M4 13 L20 1 Q13 32 12 52"),
    (6, 94.5, 1, 2, "M5 5 Q37 -6 34 9 Q33 20 13 23 Q37 19 32 35 Q28 57 1 52"),
    (8, 138, 0, -1, "M8 1 L1 16 M22 -1 L16 14"),
]
SIX_CM = [
    (0, 0, 0, -2, "M34 -1 Q8 16 6 39 C4 61 40 55 35 34 Q32 20 8 33"),
    (4, 67, .5, 0, "M26 24 Q16 13 6 32 Q-6 54 18 52 L25 48"),
    (6, 101.5, 1, 2, "M4 20 L1 52 C10 23 26 3 22 50 C28 25 43 3 43 36 Q42 54 51 49"),
]


def scale_note(shot):
    note = shot.group(name="diagram-only")
    reveal(note, 100, 130, 303, 328)
    caption = note.group(name="scale-note", at=(1449, 815), rotation=-2, scale=(.81, .81))
    o = "M19 19 C1 15 -5 57 13 52 C26 49 33 21 19 19"
    t = "M16 3 Q0 69 22 47 M0 23 L26 20"
    for x, y, tilt, path in [
        (0, 0, 0, "M0 52 L9 0 L33 53 L44 -2"),
        (54, 1, -2, o), (91, -1, -1, t),
        (149, 0, 0, t), (180, 1, -2, o),
        (244, 1, 1, "M26 23 C19 11 -6 27 12 35 C41 43 10 61 1 49"),
        (277, 0, 0, "M27 23 C12 4 -13 51 10 53 Q17 54 27 44"),
        (312, 1, -2, "M27 26 C18 5 -6 42 6 51 Q17 58 28 21 Q22 53 32 53"),
        (351, -1, -1, "M9 -2 Q-3 57 13 52"),
        (371, 1, 1, "M5 39 Q34 31 23 20 C15 13 -2 33 4 46 Q9 59 28 45"),
    ]:
        ink(caption.group(at=(x, y), rotation=tilt), path, BLUE, 5.6)


def unfold(plan):
    """Raise the orbit from nearly edge-on, keeping both dates visible."""
    first = 100
    key(plan.opacity, (first, 0), (119, 1))
    ring = plan.group(name="orbital-plane")
    ring.circle(at=(0, 0), r=RADIUS).stroke("#A1D9FFAF", width=3)
    # Both positions clear the disc, even at the steepest tilt. Keep
    # the translucent solar wash behind both blue silhouettes.
    plan.sequence("art/sun.nothing", start=0, duration=456, at=(-320, -320))
    far = plan.group(name="first-winter")
    near = plan.group(name="opposite-side", rotation=180)

    angles = [radians(79) * (1 - ease(f, first, LAND)) for f in range(first, LAND + 1)]
    depths = [.27 * sin(a) for a in angles]
    heights, widths = zip(*(semiaxes(1, a, z) for a, z in zip(angles, depths)))
    sampled_track(ring.scale_x, first, widths, .001)
    sampled_track(ring.scale_y, first, heights, .001)
    sampled_track(ring.y, first, [RADIUS*y*z for y, z in zip(heights, depths)], .1)
    for earth, side in [(far, -1), (near, 1)]:
        positions = [RADIUS*y*(z+side) for y, z in zip(heights, depths)]
        sampled_track(earth.y, first, positions, .1)
        for axis in earth.scale_x, earth.scale_y:
            sampled_track(axis, first, [1.18/(1-side*z) for z in depths], .001)
        earth.sequence("art/airglow.nothing", start=0, duration=456, at=(-124, -124))


def orbit(shot):
    centre = shot.group(name="keep-the-centre", at=(CENTRE, HORIZON))
    key(centre.x, *SUN_X)
    key(centre.y, (FOLD, HORIZON), (MODEL, MODEL_Y))
    size(centre, (FOLD, 1), (MODEL, MODEL_SCALE))

    trace = centre.group(name="a-year")
    reveal(trace, 6, 24, 84, 114)
    key(trace.scale_y, (OPEN + 10, 1), (114, .07))
    rx, ry = TRACE
    trace.ellipse(at=(0, 0), rx=rx, ry=ry).stroke("#BBE2FFD9", width=3)
    radius = ink(trace, f"M0 0 L{rx} 0", GOLD, 5, end=1)
    key(radius.end, (69, 1), (108, 0))
    trace.circle(at=(0, 0), r=6, fill=GOLD)

    unfold(centre.group(name="a-different-orbit"))

    ruler = centre.group(name="return-the-ruler")
    key(ruler.opacity, (208, 0), (230, 1))
    r = RADIUS
    write(ruler, f"M-85 {-r} L-149 {-r} M-135 {-r} Q-139 -46 -135 {r} M-149 {r} L-85 {r}", 210)
    model = ruler.group(name="a-scale-model")
    key(model.opacity, (319, 0), (345, 1))
    label = model.group(name="six-cm", at=(-101, r + 63), rotation=-3, scale=(1.42, 1.42))
    handwriting(label, 324, SIX_CM)


def wedge(star_x):
    """Quadratic arc between the bisector and the top ray, local to Vega."""
    angle = atan2(RADIUS, star_x - SUN)
    x, y = -ARC * cos(angle), -ARC * sin(angle)
    return f"{-ARC} 0 Q{-ARC} {-ARC*tan(angle/2):.3f} {x:.3f} {y:.3f}"


def sightlines(shot):
    rays = shot.group(name="two-lines")
    reveal(rays, LAND, LAND + 12, 308, 336)
    for dy, colour, start in [(-RADIUS, "#9DD6FFFF", LAND), (RADIUS, "#FFF0C7FF", LAND + 11)]:
        ray = rays.line((SUN, HORIZON + dy), (VEGA, HORIZON))
        key(ray.x1, *SUN_X)
        key(ray.y1, (FOLD, HORIZON + dy), (MODEL, MODEL_Y + dy * MODEL_SCALE))
        key(ray.x2, *STAR_X)
        stroke = ray.stroke(colour, width=3.5, cap="round", end=0)
        key(stroke.end, (start, 0), (start + 34, 1))

    mark = rays.group(name="half-angle", at=(VEGA, HORIZON))
    key(mark.x, *STAR_X)
    reveal(mark, 177, 202, 276, WEDGE_OUT)
    # Let the angle narrow with the retreating star, right through its fade.
    travel = Curve(STAR_X, default=SOFT)
    arcs = [(t, wedge(travel(t))) for t in range(RETREAT, WEDGE_OUT + 1)]
    sector = mark.path(f"M0 0 L{arcs[0][1]} Z", fill="#FFBE4959")
    arc = mark.path(f"M{arcs[0][1]}")
    sector.d.linear([(t, f"M0 0 L{d} Z") for t, d in arcs], fill="freeze")
    arc.d.linear([(t, f"M{d}") for t, d in arcs], fill="freeze")
    stroke = arc.stroke(GOLD, width=3.5, cap="round", end=0)
    key(stroke.end, (176, 0), (210, 1))


def diagram():
    scene = n.Scene(1920, 1080, fps=24)
    shot = scene.group(name="as-far-as-the-paper-goes")
    key(shot.opacity, (409, 1), (440, 0))
    sightlines(shot)
    orbit(shot)

    star = shot.group(name="same-light", at=telescope.STAR_AT_END)
    reveal(star, 0, 17, 302, OUT)
    key(star.x, *STAR_X)
    size(star, (125, 1.15), (150, 1.43, HOLD), (275, 1.43), (318, .65))
    star.sequence("art/vega.nothing", start=0, duration=2400, at=(-72, -72))

    label = shot.group(name="parallax-angle")
    angle = atan2(RADIUS, VEGA - SUN)
    key(label.x, (OPEN, CENTRE + 32), (142, VEGA - ARC * cos(angle) - 131))
    key(label.y, (OPEN, HORIZON - 114), (142, HORIZON - ARC * sin(angle) - 137))
    reveal(label, 11, 24, 277, 294)
    number = label.group(name="the-measurement", rotation=-4, scale=(.98, .98))
    handwriting(number, 14, PARALLAX)
    arrow = label.group(name="angle-mark")
    key(arrow.opacity, (184, 0), (203, 1))
    write(arrow, "M95 66 Q99 89 123 120 M111 117 l12 3 l-2 -14", 177)
    scale_note(shot)

    middle = shot.group(name="middle", at=(0, HORIZON))
    reveal(middle, 163, 185, 282, 300)
    dashes = " ".join(f"M{x} 0 h15" for x in range(SUN + 60, VEGA - 13, 32))
    ink(middle, dashes, "#FCE8A99E", 2.6)
    return scene


def build(root: Path) -> dict[str, bytes]:
    return {"parallax.nothing": diagram().freeze().ncf()}
