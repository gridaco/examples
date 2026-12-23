"""A ruler borrowed from two eyes, then lent to the Earth.

All three shots share a drawing plane. The thumb rises out of the train
onto the future intersection, even before either line has been drawn.
"""

from math import atan2, cos, degrees, hypot, radians, sin
from pathlib import Path

import nothing as n
from nothing.animation import Spline, seconds

from . import orbit as orbit_camera
from .beats import HOLD, MOVE, SOFT
from .camera import Curve, HAND_ORIGIN, TIP_SCALE
from .cut import OVERHEAD, TELESCOPE, LENS_READY

ORIGIN = (398, 637)
TILT = -18
GAP = 240                    # Six centimetres on the drawing
R = GAP / 2                  # Each eye becomes one end of the orbit
GLINT_PHASES = (6, 30, 72, 54, 36)  # A fresh exposure for each of five taps
REACH = len(GLINT_PHASES) * GAP     # Thirty centimetres to the nail
NAIL = (-87, -50)            # Registration in art/thumb
THUMB_SIZE, THUMB_ANGLE = .9, 5

BLUE, GOLD, PAPER, INK = "#96CBF2FF", "#FFC362FF", "#FFF3D3FF", "#0A1740FF"
LENS_CENTRE = (960, 455)
LOOK = TELESCOPE - 960
COMPARISON_DROP = 60  # Screen pixels after the foreground Earth clears the captions


def vega(frame):
    """Vega in the drawing, before the shot's pan and zoom."""
    dx, dy = orbit_camera.View(frame).star_offset
    a = radians(TILT)
    return (ORIGIN[0] + (REACH+dx)*cos(a) - dy*sin(a),
            ORIGIN[1] + (REACH+dx)*sin(a) + dy*cos(a))


def key(prop, *poses, ease=SOFT):
    """Hold the first pose until its cue."""
    if poses[0][0] > 0:
        poses = ((0, poses[0][1], HOLD), *poses)
    Curve(poses, default=ease).apply(prop)


def size(group, *poses):
    for axis in group.scale_x, group.scale_y:
        key(axis, *poses)


def fade(group, *poses):
    key(group.opacity, *poses, ease="linear")


def ink(group, path, colour=GOLD, width=4, **trim):
    return group.path(path).stroke(colour, width=width, cap="round", join="round", **trim)


def glow(group, radius, phase=0, light="gold"):
    scale = radius / 100
    group.sequence(f"art/{light}.nothing", start=0, duration=1440,
                   source_start=seconds(phase, 24), at=(-radius, -radius), scale=(scale, scale))


def eyelids(eye, side, colour, poses):
    """Three ink drawings per eye. A single exposure list prevents doubled lids."""
    opened = eye.group(name=f"{side}-open")
    half = eye.group(name="left-halfway" if side == "left" else "halfway")
    shut = eye.group(name=f"{side}-shut")
    opened.path("M-65 -4 Q-19 -51 20 -39 Q47 -33 64 1 Q32 47 -18 35 Q-37 31 -65 -4Z", fill=PAPER)
    ink(opened, "M-64 -7 Q-8 -60 35 -33 Q53 -22 65 -1 M-32 -30L-43 -46 M-8 -39L-12 -59 M19 -37 L24 -54", PAPER)
    opened.path("M-58 9 Q-18 50 24 35 Q-24 56 -58 9", fill=colour)
    opened.path("M-24 -6 C-21 -38 27 -34 28 -2 Q30 26 1 27 Q-27 25 -24 -6Z", fill=colour)
    opened.circle(at=(1, 0), r=15, fill=INK)
    opened.circle(at=(7, -6), r=5, fill=PAPER)

    half.path("M-60 -3 Q-11 -25 23 -15 Q45 -12 61 -1 Q33 41 -14 29 Q-38 22 -60 -3Z", fill=PAPER)
    half.path("M-24 -14 Q2 -21 25 -13 Q29 16 6 20 Q-22 22 -24 -14Z", fill=colour)
    half.path("M-14 -12 Q0 -17 15 -10 C25 19 -22 22 -14 -12Z", fill=INK)
    ink(half, "M-59 -3 Q7 -33 61 -1 M-36 -11 L-47 -20 M-9 -17 L-14 -29 M22 -16 L25 -28", PAPER, 5)
    half.path("M3 -5 Q7 -13 11 -6 Q12 -1 7 0 Q2 0 3 -5Z", fill=PAPER)

    ink(shut, "M-56 -8 Q0 51 57 -8 M-26 17 l-11 14 M-2 22 l-1 16 M28 16 l10 14", PAPER, 5.8)
    for pose, cel in enumerate([shut, half, opened]):
        cel.opacity.hold([(frame, int(pose == exposure)) for frame, exposure in poses], fill="freeze")


def switch_eyes():
    page = n.Scene(1920, 1080, fps=24)
    eyes = page.group(name="two-eyes")
    left = eyes.group(name="left-eye", at=(0, -R))
    right = eyes.group(name="right-eye", at=(0, R))
    turn = OVERHEAD - 600
    land = turn + 58
    key(eyes.opacity, (0, 0, HOLD), (6, 0), (18, .93, HOLD), (turn, .93),
        (land, 1, HOLD), (1375, 1), (1400, 0))
    key(eyes.x, (turn, 365), (land, ORIGIN[0]))
    key(eyes.y, (turn, 410), (land, ORIGIN[1]))
    size(eyes, (turn, .54), (land, 1))
    key(eyes.rotation, (turn, -90), (land, TILT))
    key(left.rotation, (turn, 86), (land, 10))
    key(right.rotation, (turn, 90), (land, 5))

    # 2 open, 1 halfway, 0 shut. Let the first lid fall before the second lifts.
    eyelids(left, "left", BLUE, [
        (0, 2), (167, 1), (171, 0), (243, 1), (247, 2),
        (383, 1), (386, 0), (442, 1), (446, 2),
    ])
    eyelids(right, "right", GOLD, [
        (0, 2), (28, 1), (31, 0), (171, 1), (175, 2), (239, 1), (243, 0),
        (386, 1), (389, 2), (438, 1), (442, 0), (493, 1), (497, 2),
        (561, 1), (565, 0), (818, 1), (821, 2),
    ])
    return page


def lift():
    page = n.Scene(1920, 1080, fps=24)
    outside = page.group(name="beyond-the-glass")
    key(outside.opacity, (8, 1), (46, 0))
    valley = outside.group(at=(960, 540))
    key(valley.y, (0, 540), (46, 742))
    valley.sequence("art/valley.nothing", at=(-1152, -648), start=0, duration=48,
                    source_start=seconds(OVERHEAD, 24))
    rim = page.group(name="past-the-rim", at=(960, 540))
    key(rim.opacity, (6, 1), (27, 0))
    size(rim, (0, 1), (23, 1.22))
    rim.sequence("glass.nothing", at=(-960, -540), start=0, duration=48, source_start=seconds(24))

    hand = page.group(name="hide-the-thumb")
    key(hand.opacity, (94, 1), (116, 0))
    nail = hand.group(name="keep-the-nail")
    x = ORIGIN[0] + REACH * cos(radians(TILT))
    y = ORIGIN[1] + REACH * sin(radians(TILT))
    # The overhead sketch has its own local scale and turn. Cancel them
    # at the swap, then land at exactly the size of the future answer.
    miniature, turn = .288, -3
    tilt = TILT + THUMB_ANGLE + turn
    target = THUMB_SIZE * miniature
    key(nail.x, (5, 1110), (58, x))
    key(nail.y, (5, 365), (38, y - 38), (58, y))
    key(nail.rotation, (0, 0), (18, 3), (48, tilt - 3), (60, tilt))
    size(nail, (5, 1.5 * TIP_SCALE), (52, target * .96), (60, target))
    sleeve = nail.group(name="sleeve", scale=(1 / TIP_SCALE,) * 2)
    sleeve.sequence("art/inside-hand.nothing", start=0, duration=10,
                    at=tuple(-v for v in HAND_ORIGIN), source_start=seconds(OVERHEAD, 24))
    sketch = nail.group(name="sketch", rotation=-turn, scale=(1 / miniature,) * 2)
    sketch.sequence("art/thumb.nothing", start=10, duration=106, at=NAIL)
    glint = nail.group(name="glint")
    key(glint.opacity, (24, 0), (43, 1), (72, .57), (96, 0))
    glow(glint, 178.2)
    glint.circle(r=15, at=(-2, 0), fill="#FFF2C5FF")
    return page


def sight_lines(drawing):
    lines = drawing.group(name="sight-lines")
    fade(lines, (984, 1), (1013, 0))
    # The first line can keep going forever. Let the second overshoot
    # the nail slightly, then both settle at the same intersection.
    contact = .8
    length = hypot(R, REACH) / contact
    for name, eye, colour, light, phase, poses in [
        ("one-view", -R, BLUE, "ice", 0, [(218, 0), (320, 1, HOLD), (486, 1), (525, contact)]),
        ("second-view", R, PAPER, "gold", 42, [(468, 0), (531, contact), (541, .87), (560, contact)]),
    ]:
        ray = lines.group(name=name, at=(0, eye), rotation=degrees(atan2(-eye, REACH)))
        for pigment, width in [(colour[:7] + "1C", 11), (colour, 3.25)]:
            stroke = ink(ray, f"M0 0 L{length} 0", pigment, width, end=0)
            key(stroke.end, *poses)
        start, finish = poses[0][0], poses[1][0]
        tip = ray.group(name=f"draw-{name}")
        key(tip.opacity, (start, 0), (start + 5, 1, HOLD), (finish, 1), (finish + 8, 0))
        key(tip.x, (start, 0), (finish, length * poses[1][1]))
        glow(tip, 70.2, phase, light)
        tip.circle(r=6, at=(0, 0), fill="#FFFADEFF")


def guesses(drawing):
    options = drawing.group(name="possibilities")
    fade(options, (486, 1), (506, 0))
    # Distance along the first ray, cue, exposure, and glint phase.
    beats = [(.30, 360, 10, 18), (.65, 388, 9, 66), (1, 415, 10, 24)]
    for i, (u, t, rise, phase) in enumerate(beats, 1):
        guess = options.group(name=f"guess-{i}", at=(u * REACH, (u - 1) * R),
                              rotation=THUMB_ANGLE, scale=(THUMB_SIZE,) * 2)
        fade(guess, (t, 0), (t + rise, .56))
        bounce = guess.group()
        size(bounce, (t, .95), (t + 9, 1.12), (t + 18, 1))
        flash = bounce.group()
        key(flash.opacity, (t, 0), (t + 6, 1), (t + 23, 0))
        glow(flash, 116.64, phase)
        flash.circle(at=(0, 0), r=7, fill="#FFFCDBFF")
        bounce.sequence("art/thumb.nothing", at=NAIL, start=0, duration=2400)

    answer = drawing.group(name="the-answer")
    fade(answer, (530, 0), (539, 1), (1013, 1), (1032, 0))
    thumb = answer.group(name="found-it", at=(REACH, 0), rotation=THUMB_ANGLE)
    size(thumb, (530, THUMB_SIZE - .12), (544, THUMB_SIZE + .10), (561, THUMB_SIZE))
    glow(thumb.group(opacity=.76), 114.48, 54)
    thumb.sequence("art/thumb.nothing", at=NAIL, start=0, duration=2400)
    ink(thumb, "M-51 -21 l-32 -15 M-30 -42 l-14 -25 M0 -52 l4 -31 M32 -40 l22 -24 M44 -13 l31 -6",
        "#FFE4A1FF", 4.2)


def lettering(group, number, offset):
    ink(group, number, GOLD, 5.8)
    cm = group.group(at=(offset, 17))
    ink(cm, "M2 7 C-16 -1 -29 42 -4 34 L4 29 M14 6 L12 35 Q17 4 28 6 Q34 8 29 33 "
        "Q37 3 45 6 C52 6 46 34 56 32", GOLD, 5.3)


def measure(drawing):
    ruler = drawing.group(name="measure")
    fade(ruler, (672, 0), (691, 1), (960, 1), (991, 0))
    eyes = ruler.group(name="eye-spacing")
    ink(eyes, f"M-96 {-R} l-34 0 Q-125 -28 -129 {R} l33 0")
    six = eyes.group(name="six-centimetres", at=(-301, -76), rotation=-TILT)
    lettering(six, "M29 0 Q4 14 3 36 C1 62 27 60 32 41 C37 20 13 19 4 37", 71)

    # Pick up a vertical span. Lay it down horizontally on the first note.
    row, first, tempo = R + 158, 780, 14
    guides = ruler.group(name="ruler-guides")
    fade(guides, (first - 10, 0), (first, 1))
    ink(guides, " ".join(f"M{x} {row - dy} l0 10" for x, dy in
                         [(0, 96), (0, 72), (0, 48), (0, 24), (REACH, 42), (REACH, 18)]),
        "#FFDF939C", 2.2)
    turn = ruler.group(name="turn-the-gap")
    fade(turn, (first - 34, 0), (first - 30, 1), (first + 5, 1), (first + 10, 0))
    key(turn.x, (first - 20, -128), (first, R), ease=Spline(.35, 0, .48, 1))
    key(turn.y, (first - 34, 0), (first - 14, row), ease=Spline(.4, 0, .4, 1))
    key(turn.rotation, (first - 34, 90), (first, 0), ease=Spline(.38, 0, .42, 1))
    ink(turn, f"M{-R} -14 L{-R} 14 M{-R} 0 L{R} 0 M{R} -14 L{R} 14", "#FFE4A1FF", 5)

    lengths = ruler.group(name="five-lengths")
    for i, phase in enumerate(GLINT_PHASES):
        t = first + tempo * i
        span = lengths.group(name=f"span-{i+1}", at=(i * GAP, row))
        fade(span, (t, 0), (t + 6, 1))
        flash = span.group(at=(GAP, 0))
        key(flash.opacity, (t, 0), (t + 6, 1), (t + 18, 0))
        glow(flash, 51.84, phase)
        flash.circle(at=(0, 0), r=6, fill="#FFF7BAFF")
        ink(span, f"M0 -14 L0 14 M1 0 Q{R+13} -2 {GAP} 0 M{GAP} -14 L{GAP} 14")
        ink(span, f"M5 4 Q{R} 0 {GAP-19} 3", "#FFB34266", 1.8)

    hit = first + len(GLINT_PHASES) * tempo
    result = lengths.group(name="result", at=(REACH / 2 - 90, row + 48))
    fade(result, (hit, 0), (hit + 12, 1))
    thirty = result.group(name="thirty-centimetres", rotation=3)
    lettering(thirty, "M0 5 C31 -11 41 9 12 23 C46 15 31 60 0 50 "
              "M54 2 C28 17 37 72 59 48 C71 32 73 -4 54 2", 108)
    ink(result, "M-10 77 Q97 68 196 80 M-3 84 L55 82", "#F49C43FF", 2.5)


def sky_letters(group):
    fade(group, (1062, 0), (1082, 1), (LOOK-12, 1), (LOOK+3, 0))


def orbit(drawing):
    sky = drawing.group(name="opposite-views")
    fade(sky, (1015, 0), (1042, 1))
    target = sky.group(name="the-same-point", at=(REACH, 0))
    star = target.group(name="distant-vega", rotation=-TILT)
    orbit_camera.animate(sky, R, TILT, star, vega(orbit_camera.LEAVE), REACH)
    light = star.group(scale=(1.28, 1.28))
    fade(light, (LOOK, 1), (LOOK+12, 0))
    light.sequence("art/vega.nothing", at=(-72, -72), start=0, duration=2400)
    name = star.group(name="vega-lettering")
    sky_letters(name)
    name.sequence("art/vega-name.nothing", at=(-75, -171), start=0, duration=2400)


def the_ruler():
    page = n.Scene(1920, 1080, fps=24)
    shot = page.group(name="hand-to-orbit")
    # Fly along the two bearings. Both drawings keep Vega on the same pixel.
    zoom = 2.35
    for axis in shot.scale_x, shot.scale_y:
        key(axis, (LOOK, 1), (LOOK+LENS_READY, zoom), ease=MOVE)
    # Settle the whole diagram, including its lettering, on the pullback.
    x, y = vega(LOOK)
    key(shot.x, (LOOK, 0), (LOOK+LENS_READY, LENS_CENTRE[0]-zoom*x), ease=MOVE)
    key(shot.y, (orbit_camera.PULLBACK, 0), (orbit_camera.LAND, COMPARISON_DROP, HOLD),
        (LOOK, COMPARISON_DROP), (LOOK+LENS_READY, LENS_CENTRE[1]-zoom*y), ease=MOVE)
    key(shot.opacity, (LOOK+12, 1), (LOOK+LENS_READY, 0))
    drawing = shot.group(name="the-drawing", at=ORIGIN, rotation=TILT)
    sight_lines(drawing)
    hand = drawing.group(name="find-the-thumb")
    guesses(hand)
    measure(hand)
    orbit(drawing)
    labels = shot.group(name="sky-writing")
    sky_letters(labels)
    labels.sequence("art/labels.nothing", start=0, duration=2400)
    return page


def build(root: Path) -> dict[str, bytes]:
    return {
        "switch-eyes.nothing": switch_eyes().freeze().ncf(),
        "lift.nothing": lift().freeze().ncf(),
        "the-ruler.nothing": the_ruler().freeze().ncf(),
    }
