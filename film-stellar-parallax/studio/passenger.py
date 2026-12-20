"""Direct the passenger without moving the star or the thumbnail."""

from dataclasses import dataclass
from xml.etree import ElementTree as ET

import nothing as n

from . import beats, knit
from .camera import Aisle, Curve, HAND_ORIGIN, MAGNIFICATION, SEAT, TIP_SCALE, WRIST


@dataclass(frozen=True)
class Pose:
    """Weights from 0 to 1. Zero recovers the open, raised elbow."""
    tuck: float = .31
    drop: float = .36
    roll_forward: float = .61

    def __post_init__(self):
        if not all(0 <= value <= 1 for value in (self.tuck, self.drop, self.roll_forward)):
            raise ValueError("Pose controls must be between zero and one")


# The shoulder leads the second attempt. The weight of the elbow follows.
REST = [(0, .74), (31, .67), (49, .76), (57, .82), (68, 0), (217, 0),
        (230, .24), (243, 0), (495, 0), (516, .33), (535, 1), (547, .89), (559, 0)]
ROLL = [(0, .91), (28, 1), (46, .98), (58, .68), (68, 0), (217, 0),
        (230, .18), (245, 0), (494, 0), (519, .77), (531, 1), (548, .72), (558, 0)]


def wrist_beats(pose):
    """The ribbing follows the forearm while the hand still aims at Vega."""
    fall = Curve(REST)
    return [(t, x, y, round(angle + fall(t) * 18 * pose.tuck, 4), *easing)
            for t, x, y, angle, *easing in beats.WRIST]


def inside(camera):
    scene = n.Scene(3100, 2480, fps=24)
    arm = scene.group(name='right-arm', at=HAND_ORIGIN, scale=(TIP_SCALE, TIP_SCALE))
    hand = arm.group(name='the-hand')
    Curve(beats.HAND, default=beats.SOFT).apply(hand.rotation)
    hand.sequence("right-hand.nothing", start=0, duration=1344, at=(-353, -134))
    wrist = arm.group(name='wrist')
    for curve, prop in zip(camera.wrist, (wrist.x, wrist.y, wrist.rotation)):
        curve.apply(prop)
    sleeve = wrist.group(name='sleeve')
    camera.fold.apply(sleeve.rotation)
    camera.width.apply(sleeve.scale_x)
    camera.length.apply(sleeve.scale_y)
    knit.near_sleeve(sleeve)
    cuff = wrist.group(name='under-the-roll', rotation=-18)
    cuff.sequence("ribbed-cuff.nothing", start=0, duration=1344, at=(-320, -630))
    return scene


def coat(root, camera, pose, *, guides_only=False):
    scene = n.Scene(1672, 1280, fps=24)
    wool = scene.group(name='wool')
    controls = {}

    def control(name, curve=None, minimum=0):
        m = wool.morph(name, min=minimum, max=1)
        if curve:
            curve.apply(m.weight)
        controls[name] = m
        return m

    # Both paintings breathe on the same beat. The head owns the tilt.
    head = ET.parse(root / "art/lean.nothing")
    for name in ('tilt', 'lean', 'passing-lamp'):
        track = head.find(f'.//morph[@id="{name}"]')
        control(name, Curve.read(track, 'weight'), int(track.get('min')))
    control('nightfall')
    control('reach', Curve(beats.REACH))
    control('past-the-elbow', Curve(beats.PAST_THE_ELBOW), -1)
    control('over-the-shoulder', Curve(beats.OVER_THE_SHOULDER))
    control('hands-down')
    control('breath', Curve(beats.BREATH))
    for name, amount, timing in [('tuck', pose.tuck, REST), ('drop', pose.drop, REST),
                                 ('roll-forward', pose.roll_forward, ROLL)]:
        control(name, Curve([(t, round(v * amount, 5)) for t, v in timing]))

    def bone(name, pivot, *targets):
        part = wool.group(name=name, pivot=pivot)
        for key, x, y, *angle in targets:
            if x:
                part.x.target(controls[key], x)
            if y:
                part.y.target(controls[key], y)
            if angle:
                part.rotation.target(controls[key], angle[0])
        return part

    def collar(name='fold'):
        return bone(name, (342, 620), ('lean', 16, -7), ('tilt', 4, 21, 6),
                    ('reach', 6, -7, -2), ('breath', 0, -3))

    neck = collar('neckband')
    left = bone('left-side', (47, 750), ('lean', 12, -4), ('breath', 0, -3))
    blade = bone('blade', (494, 705), ('lean', 16, -8), ('breath', -1, -7),
                 ('over-the-shoulder', -18, 7), ('roll-forward', -48, -9, 1.8))
    elbow = bone('elbow', (800, 750), ('past-the-elbow', 240, 0),
                 ('breath', 1, -2), ('over-the-shoulder', 19, -54),
                 ('tuck', -144, 0), ('drop', 0, 110))
    back = wool.group(name='low-back')
    roll = bone('roll', None, ('hands-down', 0, 1160))
    cuff = roll.group(name='wrist-line', pivot=WRIST)
    camera.attach(cuff)
    if guides_only:
        construction(wool, controls["reach"], blade, elbow, cuff)
    else:
        knit.sweater(wool, (left, neck, blade, elbow, back, cuff), controls, collar)
    return scene


def construction(layer, reach, blade, elbow, cuff):
    """Approximate joint centres inside the painted sleeve, for preview only.

    Three choices of elbow centre match the three contours of the wool.
    Skin the chalk marks with the actual controls so the same construction
    can be checked while the camera moves, even on in-betweens.
    """
    shoulder = (548, 703)
    elbows = ((814, 732), (735, 940), (604, 1198))
    chain = [f"M{shoulder[0]} {shoulder[1]} L{x} {y} L{WRIST[0]} {WRIST[1]}" for x, y in elbows]

    def line(paths, weights, colour, size):
        mark = layer.path(paths[2])
        mark.stroke(colour, width=size, cap="round", join="round")
        knit.contour(mark, (blade, elbow, cuff), reach, weights, *paths[:2])

    for colour, width, diameter in (("#140F2EE0", 8, 28), ("#FFF2BCFF", 3, 18)):
        line(chain, (0, 1, 2), colour, width)
        for i, positions in enumerate(((shoulder,)*3, elbows, (WRIST,)*3)):
            dots = [f"M{x} {y} L{x + .1} {y}" for x, y in positions]
            line(dots, (i, i), colour, diameter)


def passenger(camera, *, guides=False):
    scene = n.Scene(1920, 1080, fps=24)

    def seat(name, layer):
        stage = scene.group(name=name, at=SEAT, scale=(MAGNIFICATION, MAGNIFICATION))
        body = stage.group(name=layer)
        camera.truck.apply(body.x)
        camera.rise.apply(body.y)
        camera.zoom.apply(body.scale_x)
        camera.zoom.apply(body.scale_y)
        return body

    body = seat("in-the-seat", "over-her-shoulder")
    head = body.sequence("art/lean.nothing", start=0, duration=600)
    Curve(beats.FOCUS).apply(head.blur(0).sigma)
    body.sequence("art/shoulder.nothing", start=0, duration=600)
    scene.sequence("art/reach.nothing", start=0, duration=600)
    if guides:
        scene.path("M0 0H1920V1080H0Z", fill="#100F3036")
        overlay = seat("construction", "joints")
        overlay.sequence("art/construction.nothing", start=0, duration=600)
    return scene


def build(root, pose=Pose(), *, guides=False):
    camera = Aisle(root, wrist_beats(pose))
    drawings = {
        'art/shoulder.nothing': coat(root, camera, pose).freeze().ncf(),
        'art/inside-hand.nothing': inside(camera).freeze().ncf(),
        'one-row-back.nothing': passenger(camera, guides=guides).freeze().ncf(),
    }
    if guides:
        scene = coat(root, camera, pose, guides_only=True)
        drawings["art/construction.nothing"] = scene.freeze().ncf()
    return drawings
