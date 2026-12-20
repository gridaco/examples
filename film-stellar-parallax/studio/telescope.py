"""Three years in the eyepiece. Keep the travel, the trail and the ruler together.

The ellipse is a schematic projection onto the sky, in drawing units. It
shows what to subtract from an observation, not a fit to Vega's ephemeris.
"""

from math import cos, radians, sin, tau
from pathlib import Path

import nothing as n
from nothing import paint
from nothing.animation import Spline, seconds
from nothing.recipes import vertex_progress

from . import ruler
from .camera import thin
from .ruler import ink


# The first year is slow enough to learn the pattern. Pick up the pace twice.
SEASONS = (44, 124, 196, 260)
YEARS = len(SEASONS) - 1
ARCS = 8                      # cubics in one circuit
DRIFT = 184                   # steady horizontal motion per year
MAJOR, MINOR = 68, 60         # apparent annual displacement either side of centre
SUBTRACT = 1.0                # fraction of the drift taken out of the observation
ENLARGE = 3                   # magnify the residual for the last pencil mark
REMOVE, CLEAN, CLOSE = 278, 323, 363
DURATION = 432
CENTRE = (960, 455)
TRACE = (MAJOR * ENLARGE, MINOR * ENLARGE)
RADIUS = TRACE[0]
SETTLE = Spline(.42, 0, .52, 1)


def cue(prop, *poses):
    """Keep still between gestures."""
    if poses[0][0]:
        poses = ((0, poses[0][1]), *poses)
    easing = ["hold" if a == b else SETTLE for (_, a), (_, b) in zip(poses, poses[1:])]
    prop.animate(poses, ease=easing, fill="freeze")


def brush(layer, tip, colour, width, d, pressure=(.18, 1, .76, .08), **trim):
    stroke = layer.path(d).stroke(colour, width=width, **trim)
    stroke.brush(f"art/brushes/{tip}.png", widths=pressure)
    return stroke


def position(year, removed=0, zoom=1, tangent=0):
    """Project a date. Offset either way along its tangent for Bézier handles."""
    drift = DRIFT * (1 - removed)
    c, s = cos(tau * year), sin(tau * year)
    x = drift * (year - YEARS / 2) + MAJOR * c
    y = -MINOR * s
    dx = drift - tau * MAJOR * s
    dy = -tau * MINOR * c
    return zoom * (x + tangent * dx), zoom * (y + tangent * dy)


STAR_AT_END = (CENTRE[0] + position(YEARS, SUBTRACT, ENLARGE)[0], CENTRE[1])


def track(removed=0, zoom=1):
    """Same vertices in all three drawings so each observation stays attached."""
    def point(year, handle=0):
        x, y = position(year, removed, zoom, tangent=handle / (3 * ARCS))
        return f"{round(x, 3) or 0:g} {round(y, 3) or 0:g}"

    path = ["M" + point(0)]
    for i in range(YEARS * ARCS):
        a, b = i / ARCS, (i + 1) / ARCS
        path.append(f"C{point(a, 1)} {point(b, -1)} {point(b)}")
    return " ".join(path)


def travel():
    """The SDK follows distance. Sample equal intervals of time through each loop.

    Keep every anniversary and enough in-betweens to ease through the bends.
    The star slows as its annual and steady motions oppose one another.
    """
    keys = [(0, 0)]
    for year, (start, end) in enumerate(zip(SEASONS, SEASONS[1:])):
        frames = end - start
        distance = vertex_progress([position(f / frames) for f in range(frames + 1)])
        for f in thin(distance, 0, frames, tolerance=.0003):
            keys.append((start + f, round((year + distance[f]) / YEARS, 7)))
    return keys + [(SEASONS[-1], 1)]


def observations(lens):
    shift = -position(0)[0]
    drawing = lens.group(name="positions", at=(shift, 0))
    cue(drawing.x, (13, shift), (SEASONS[0], 0))
    cue(drawing.opacity, (0, 0), (12, 1), (417, 1), (431, 0))

    observed = track()
    orbit = drawing.path(observed)
    cue(orbit.d, (REMOVE, observed), (CLEAN, track(SUBTRACT)), (CLOSE, track(SUBTRACT, ENLARGE)))
    trail = orbit.stroke("#FFD795EF", width=3.4, cap="round", join="round", end=0)
    keys = travel()
    trail.end.linear(keys, fill="freeze")

    for i, date in enumerate(SEASONS[:-1]):
        dot = orbit.at_vertex(i * ARCS).group(name=f"same-season-{i + 1}")
        cue(dot.opacity, (date + 2, 0), (date + 9, .9), (REMOVE + 4, .9), (CLEAN - 1, 0))
        dot.circle(at=(0, 0), r=8.5).stroke("#FEC36CFF", width=2.3)
        dot.circle(at=(0, 0), r=3.6, fill="#FFE78BFF")

    tip = orbit.attach()
    tip.along.linear(keys, fill="freeze")
    star = tip.group(name="vega-through-the-glass")
    for scale in star.scale_x, star.scale_y:
        cue(scale, (12, 1.28), (46, .84), (251, .84), (265, .92), (324, .92), (362, 1.15))
    star.sequence("art/vega.nothing", start=0, duration=DURATION, at=(-72, -72))


def proper_motion(lens):
    half = DRIFT * YEARS / 2
    arrow = lens.group(name="drift")
    cue(arrow.opacity, (128, 0), (148, .76), (269, .88), (315, 0))
    cue(arrow.scale_x, (REMOVE, 1), (CLEAN - 1, max(.04, 1 - SUBTRACT)))
    cue(arrow.y, (REMOVE, 0), (CLEAN - 1, -26))
    shaft = ink(arrow, f"M{-half-1} 106 C{-half*.51} 102 {half*.565} 107 {half-1} 104",
                "#9CD8FFFF", 3.25, end=0)
    cue(shaft.end, (140, 0), (255, 1))
    head = arrow.group(at=(half, 0))
    cue(head.opacity, (248, 0), (257, 1))
    ink(head, "M-16 94 L2 104 L-15 116", "#A1D6FFFF", 3.7)
    dry = brush(arrow, "drag", "#A1D3FC80", 8, f"M{-half-4} 110 Q-52 100 {half-26} 111",
                (.17, 1, .63, .08), end=0)
    cue(dry.end, (144, 0), (256, 1))

    year = lens.group(name="one-year", at=(position(0)[0], -105))
    cue(year.opacity, (104, 0), (123, 1), (264, 1), (289, 0))
    ink(year, f"M0 9 L0 -10 M0 0 Q{DRIFT/2-6} -3 {DRIFT} 0 M{DRIFT} -9 L{DRIFT} 10",
        "#FFCC72FF", 3.4)
    brush(year, "drag", "#ED943FBE", 5, f"M-1 4 Q{DRIFT/2+21} 1 {DRIFT-3} 5")
    span = year.group(name="span", at=(DRIFT/2 - 83, -61), scale=(.72, .72), rotation=-1)
    ink(span, "M3 15 Q15 7 23 -1 Q20 19 19 52 "
        "M60 18 Q59 47 71 49 Q82 50 92 18 Q82 58 69 72 Q55 84 51 69 "
        "M109 38 Q142 30 130 19 C120 12 105 33 108 46 Q113 58 132 45 "
        "M170 25 C161 4 137 41 149 50 Q160 57 170 21 Q165 52 175 53 "
        "M186 20 L185 52 Q192 14 207 20", "#FFD184FF", 5.2)


def semimajor_axis(lens):
    radius = RADIUS
    centre = STAR_AT_END[0] - CENTRE[0] - radius
    line = lens.group(name="half-the-width", at=(centre, 0))
    cue(line.opacity, (CLOSE + 3, 0), (CLOSE + 19, 1))
    chalk = ink(line, f"M0 1 Q{radius/2-4} -1 {radius} 0", ruler.GOLD, 4.8, end=0)
    cue(chalk.end, (369, 0), (392, 1))
    dry = brush(line, "drag", "#FFAC42BB", 5, f"M-1 0 Q{radius/2+5} 1 {radius-19} 4",
                (.16, .88, .64, .11), end=0)
    cue(dry.end, (373, 0), (393, 1))
    ink(line, "M0 -10 L0 11", "#FFCB7CFF", 3)
    line.circle(at=(0, 0), r=4.3, fill="#FFF3BDFF")


def far_lights(sky):
    stars = sky.group(name="far-lights")
    for colour, field in [
        ("#FFDC99F3", [
            (28, -339, 2.8), (8, 316, 2.7), (232, 252, 2.3), (148, -239, 3.6),
        ]),
        ("#B7D7E4B2", [
            (-35, -294, 1.5), (-44, -302, 1), (-97, -292, 1.2), (-120, -285, 1.8),
            (-3, -323, 1.1), (-190, -199, 1.2), (-305, -119, 1.7), (-267, 102, 1.7),
            (-279, 177, 1.7), (-156, 221, 1.8), (-147, 208, 1.3), (-198, 262, 1.3),
            (-11, 278, 1.3), (47, 289, 1.4), (89, 190, 1.7), (119, 166, 1),
            (225, 149, 1), (265, 204, 1.4), (209, 282, 1.4), (224, -176, 1.2),
            (257, -98, 1.2), (11, 94, 1.2), (-22, 87, 1.5), (79, 126, 1.5),
            (-122, 37, 1), (-37, -75, 1.2), (150, -68, 1.5), (46, -26, 1.2),
            (-136, -56, 1), (-263, 42, 1.3), (-10, -193, 1.4),
        ]),
        ("#DEEDF9E8", [
            (-164, -197, 3.1), (-342, -46, 2.2), (-250, -169, 2.3), (-190, -143, 2.2),
            (-327, 72, 3.5), (-99, 315, 2.1), (91, 271, 2), (211, 175, 2.7),
            (307, 136, 1.9), (138, -229, 2.2), (223, -259, 2.4), (285, -157, 2.7),
            (120, -101, 2), (-62, -121, 1.9), (-98, 128, 2.3), (90, -138, 2.3),
        ]),
    ]:
        for x, y, radius in field:
            stars.circle(at=(x, y), r=radius, fill=colour)

    for x, y, size, phase in [
        (-247, -239, .90, 0), (-286, 135, .61, 42), (187, 242, .72, 18),
        (169, -159, .49, 66), (317, -75, .50, 24), (-41, 214, .39, 54), (84, -297, .48, 6),
    ]:
        light = stars.group(at=(x, y), scale=(size, size))
        light.sequence("art/ice.nothing", start=0, duration=DURATION, source_start=seconds(phase, 24),
                       at=(-39.44, -39.44), scale=(.394, .394))
        light.path("M0 -15 Q1 -2 12 0 Q1 1 0 14 Q-1 1 -9 0 Q-1 -1 0 -15Z", fill="#FFE6A9FF")
        light.circle(at=(0, 0), r=2.7, fill="#FFFFE9FF")


def eyepiece(lens):
    glass = lens.group(name="glass")
    cue(glass.opacity, (8, 0), (28, 1), (402, 1), (428, 0))
    for scale in glass.scale_x, glass.scale_y:
        cue(scale, (13, .15), (SEASONS[0], 1))
    sky = glass.group(name="fixed-sky")
    sky.circle(at=(0, 0), r=388, fill=paint.radial((0, 0), 388, [
        (0, "#142960E8"), (.67, "#0F2259D1"), (.89, "#061137BE"), (1, "#040E2DFA")
    ]))
    brush(sky, "wash", "#3468A74C", 114, "M-300 219 Q-96 84 216 18 M-186 261 Q-10 120 328 41")
    brush(sky, "drag", "#316DB424", 135, "M-296 -37 Q-237 -145 83 -266 M-323 -58 Q-223 -204 61 -282")
    brush(sky, "drag", "#6797BD26", 83, "M-325 148 Q-167 54 231 -96 M-218 148 Q-1 37 287 -72")
    brush(sky, "wash", "#6C8FB52A", 52, "M-289 222 Q-99 158 184 -67")
    brush(sky, "filbert", "#3C5EA74D", 45, "M-161 291 Q90 234 265 75")
    far_lights(sky)

    def arc(radius, start, end, tip, colour, width):
        def point(deg):
            return f"{radius*cos(radians(deg)):.3f} {radius*sin(radians(deg)):.3f}"
        d = f"M{point(start)} A{radius} {radius} 0 0 1 {point(end)}"
        brush(sky, tip, colour, width, d)

    # Cool spill under the brass lip. Catch the train light at upper left.
    arc(371, 122, 215, "wash", "#5098C088", 35)
    arc(360, 178, 253, "drag", "#5696C746", 16)
    arc(367, 284, 6, "drag", "#326CB863", 21)
    arc(378, 12, 116, "wash", "#2849939F", 32)
    for radius, width, colour in [(385, 13, "#06102CFF"), (393, 8, "#284370ED"), (398, 8, "#1B2F53FF")]:
        sky.circle(at=(0, 0), r=radius).stroke(colour, width=width)
    arc(401, 174, 290, "wash", "#B37040A1", 12)
    arc(395, 171, 262, "filbert", "#EBAB5CCE", 7)
    arc(392, 181, 271, "drag", "#E99B44F5", 6)
    arc(394, 204, 244, "filbert", "#FFDC8CFF", 3)
    arc(391, 5, 101, "drag", "#7187BEE1", 7)
    arc(390, 25, 63, "filbert", "#91BBEBCA", 4)
    arc(376, 106, 211, "filbert", "#97DAF968", 3)
    arc(376, 210, 241, "drag", "#BEDFE896", 5)
    arc(400, 82, 153, "filbert", "#7B647FC5", 6)
    arc(402, 281, 355, "drag", "#A7B1C8B0", 4)
    arc(384, 311, 348, "filbert", "#647BADD6", 3)
    arc(376, 351, 51, "drag", "#ABC2E967", 4)


def legend(shot):
    caption = shot.group(name="movement-magnified", at=(1342, 772), scale=(.76, .76), rotation=-2)
    cue(caption.opacity, (22, 0), (37, 1))
    script = {
        "M": "M1 53 L8 -1 L22 39 L47 0 Q41 28 46 52",
        "o": "M19 19 C1 15 -5 57 13 52 C26 49 33 21 19 19",
        "v": "M2 20 Q2 31 9 52 Q22 36 28 20",
        "e": "M5 39 Q34 31 23 20 C15 13 -2 33 4 46 Q9 59 28 45",
        "m": "M3 21 L0 53 Q7 17 17 20 Q24 23 20 51 Q26 18 37 20 Q43 21 41 38 Q40 54 46 52",
        "n": "M4 19 L1 53 Q10 18 21 20 Q28 22 24 44 Q24 55 30 52",
        "t": "M16 3 Q0 69 22 47 M0 23 L26 20",
        "a": "M27 26 C18 5 -6 42 6 51 Q17 58 28 21 Q22 53 32 53",
        "g": "M28 26 C18 5 -6 40 6 51 Q16 59 29 25 L24 63 C22 84 -5 77 2 67 Q6 61 33 50",
        "i": "M6 20 Q0 52 7 52 M8 6 L9 4",
        "f": "M27 3 Q8 -11 6 24 Q5 42 2 64 M-3 26 L24 23",
        "d": "M25 23 C17 12 0 28 3 47 Q10 69 27 20 L32 -1 Q21 52 30 53",
    }
    baseline = [
        (0, 0, -1), (58, 1, 1), (92, -1, -2), (128, 2, 0),
        (165, 1, 1), (219, -1, -1), (256, 0, 1), (294, 1, -2),
        (356, 2, 1), (410, 1, -1), (450, -1, 1), (491, 0, -2),
        (529, 1, 0), (548, -1, 1), (583, 2, -1), (602, 1, 1), (639, -1, -2),
    ]
    for letter, (x, y, angle) in zip("Movementmagnified", baseline, strict=True):
        mark = caption.path(script[letter]).transform(at=(x, y), rotation=angle)
        mark.stroke("#A7D4FCFF", width=5.5, cap="round", join="round")


def build(root: Path) -> dict[str, bytes]:
    page = n.Scene(1920, 1080, fps=24)
    shot = page.group(name="telescope")
    cue(shot.opacity, (407, 1), (431, 0))
    # Take over from the last point of the Earth drawing, before opening the lens.
    angle = radians(ruler.TILT)
    x = ruler.ORIGIN[0] + ruler.REACH * cos(angle)
    y = ruler.ORIGIN[1] + ruler.REACH * sin(angle)
    lens = shot.group(name="the-eyepiece", at=(x, y))
    cue(lens.x, (13, x), (SEASONS[0], CENTRE[0]))
    cue(lens.y, (13, y), (SEASONS[0], CENTRE[1]))
    eyepiece(lens)
    proper_motion(lens)
    observations(lens)
    semimajor_axis(lens)
    legend(shot)
    return {"telescope.nothing": page.freeze().ncf()}
