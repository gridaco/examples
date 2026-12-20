"""Watch the passenger's eyes appear in the window as the seat clears frame."""

from dataclasses import dataclass
from pathlib import Path

import nothing as n
from nothing import paint
from nothing.animation import seconds

from .beats import AGAIN, BACK, CLOSE, HOLD, HOME, LEAVE, MOVE, NEAR, PANE_MOVE, START
from .camera import Curve
from .cut import PANE, PANE_END
from .return_home import brush


# Same truck as the passenger. Let nearer objects lead, then trail a little
# on the way back. Only the middle four marks belong to the mirror shot.
PUSH, FIND, WINK, SETTLE = (t - PANE for t in PANE_MOVE)
SPAN = PANE_END - PANE
DRAWING = (1.14832, 1.14832)  # Fit the original 1672-wide aisle and seat.


@dataclass(frozen=True)
class Focus:
    # Place the gaze in screen pixels. Resizing the portrait keeps her
    # eye line fixed. The smaller nods and blinks belong to the drawing.
    eyes: tuple[int, int]
    size: float
    bevel: float
    seat: tuple[int, int, float]

    def portrait(self):
        x, y = self.eyes
        return round(x - 410*self.size), round(y - 450*self.size), self.size


WIDE = Focus((660, 432), .52, 1, (0, 0, 1))
APPROACH = Focus((1401, 451), .883, 1.49, (-2120, -572, 3.07))
CLOSER = Focus((1426, 455), .897, 1.52, (-2420, -602, 3.26))
DOLLY = [(PUSH, WIDE), (FIND, APPROACH), (WINK, CLOSER), (SETTLE, WIDE)]


def move(group, keys):
    Curve(keys, 1, MOVE).apply(group.x)
    Curve(keys, 2, MOVE).apply(group.y)
    zoom = Curve(keys, 3, MOVE)
    zoom.apply(group.scale_x)
    zoom.apply(group.scale_y)


def crossings(wide, near, offsets):
    """The two journeys from behind the seat to her point of view."""
    leave, home, again = offsets
    return [(START, *wide, HOLD), (LEAVE+leave, *wide), (NEAR, *near, HOLD),
            (BACK, *near), (HOME+home, *wide, HOLD), (AGAIN+again, *wide), (CLOSE, *near)]


def seat_back() -> n.Scene:
    scene = n.Scene(1920, 1080, fps=24)
    seat = scene.group(name="past-the-seat")
    keys = crossings(WIDE.seat, (-1380, -150, 2.05), (-5, 2, -5))
    # The mirror shot fits between the two journeys past the seat.
    middle = [(PANE+t, *pose.seat) for t, pose in DOLLY[:-1]]
    middle.append((PANE+SETTLE, *WIDE.seat, HOLD))
    move(seat, keys[:-2] + middle + keys[-2:])
    seat.sequence("art/seat.nothing", start=0, duration=CLOSE+24, scale=DRAWING)
    return scene


def glass() -> n.Scene:
    scene = n.Scene(1920, 1080, fps=24)
    rim = scene.group(name="in-the-seat", at=(960, 540))
    zoom = Curve(crossings((1.34,), (1,), (0, -2, 0)), default=MOVE)
    zoom.apply(rim.scale_x)
    zoom.apply(rim.scale_y)
    rim.group(name="glass", at=(-1290, -675)).sequence("art/window.nothing", start=0, duration=1080)
    lamp = rim.group(name="reflection", at=(-862, -575))
    glint = crossings((-862, 0), (-1097, 1), (-4, 1, -4))
    Curve(glint, 1, MOVE).apply(lamp.x)
    Curve(glint, 2, MOVE).apply(lamp.opacity)
    lamp.sequence("art/lamplight.nothing", start=0, duration=1080)
    aisle = scene.group(name="from-the-aisle")
    move(aisle, crossings((0, 0, 1), (-552, -261, 1.53), (-5, -1, -4)))
    aisle.sequence("art/aisle.nothing", start=0, duration=1080, scale=DRAWING)
    return scene


def portrait(scene: n.Scene):
    # A little lift over the ledge on the way in and out.
    ledge = scene.group(name="by-the-ledge")
    Curve([(0, 0, HOLD), (PUSH+6, 0), (PUSH+30, -63), (FIND+2, 0, HOLD),
           (WINK+1, 0), (WINK+29, -73), (SETTLE-3, 0)]).apply(ledge.y)
    face = ledge.group(name="reflected-portrait", opacity=0)
    move(face, [(0, *WIDE.portrait(), HOLD)] + [(t, *p.portrait()) for t, p in DOLLY])
    # Let the face catch the light at the wink, then disappear into the sky.
    Curve([(0, 0, HOLD), (PUSH+9, 0), (PUSH+26, .21), (FIND-5, .64),
           (FIND+14, .73), (FIND+35, .69), (WINK-27, .79), (WINK-4, .73),
           (WINK+15, .67), (SETTLE-25, .27), (SETTLE-12, 0)]).apply(face.opacity)

    pane = face.group(name="in-the-pane")
    falloff = paint.linear((309, 295), (617, 1196), [
        (0, "#FFFFFFE8"), (.27, "#FFFFFFFA"), (.52, "#FFFFFFA8"),
        (.86, "#FFFFFF3D"), (.956, "#FFFFFF0B"), (1, "#FFFFFF00")])
    pane.mask(mode="alpha").path("M-156 -145 L1475 -138 L1474 1512 L-198 1512Z", fill=falloff)
    pane.sequence("art/reflected-passenger.nothing", start=0, duration=SPAN, at=(0, -96))

    # The second pane catches a faint echo of her hair and cheek.
    echo = pane.group(name="two-panes")
    brush(echo, "drag", "M386 191 Q511 27 781 68", 76, (.19, .95, 1, .43), "#DE8E7880")
    brush(echo, "drag", "M415 286 Q283 355 287 492 L294 588", 13, (.06, 1, .63, .13), "#FFD89F47")
    brush(echo, "wash", "M101 91 Q178 388 22 755", 112, (.04, 1, .3), "#E08A7122")
    brush(echo, "drag", "M-35 682 L76 305", 4, (.07, .85, 1, .33), "#FEDDAD29")


def in_the_glass() -> n.Scene:
    scene = n.Scene(1920, 1080, fps=24)
    rim = scene.group(name="past-the-bevel", pivot=(929, 426))
    zoom = Curve([(0, WIDE.bevel, HOLD)] + [(t, p.bevel) for t, p in DOLLY], default=MOVE)
    zoom.apply(rim.scale_x)
    zoom.apply(rim.scale_y)
    rim.sequence("glass.nothing", start=0, source_start=seconds(PANE, 24), duration=SPAN)

    dusk = scene.group(name="dusk", opacity=0)
    Curve([(0, 0, HOLD), (PUSH+10, 0), (FIND-1, 1), (WINK+1, .91), (SETTLE-12, 0)]).apply(dusk.opacity)
    dusk.path("M-84 -34 L2014 -44 L2012 1176 L-74 1169Z", fill=paint.linear(
        (864, 235), (1668, 910), [(0, "#14143915"), (.6, "#21164360"), (1, "#0C0F2E66")]))
    portrait(scene)

    light = scene.group(name="in-the-light", opacity=0)
    Curve([(0, 0, HOLD), (PUSH+3, 0), (FIND-7, 1), (WINK+6, .97), (SETTLE-6, 0)]).apply(light.opacity)
    light.path("M-20 -85 L2018 -95 L1972 1174 L-58 1191Z", fill=paint.linear(
        (980, 295), (1274, 892), [(0, "#111C5009"), (.68, "#1A235819"), (1, "#0F143F3C")]))
    brush(light, "wash", "M1301 1086 L1783 -166", 169, (.07, .5, 1, .95), "#8286C11A")
    brush(light, "drag", "M977 1184 L1440 -158", 48, (.08, .71, 1, .08), "#B3BDE90E")
    brush(light, "drag", "M1165 1029 L1503 -29", 5, (.23, .91, .4, .21), "#D8E5FF19")
    brush(light, "drag", "M1195 964 L1456 79", 8, (.09, .5, 1, .1), "#AFB7D613")
    brush(light, "scumble", "M453 37 Q786 7 885 77", 105, (.15, 1, .76, .14), "#FEC28041")
    return scene


def build(root: Path) -> dict[str, bytes]:
    return {"in-the-glass.nothing": in_the_glass().freeze().ncf(),
            "glass.nothing": glass().freeze().ncf(),
            "seat-back.nothing": seat_back().freeze().ncf()}
