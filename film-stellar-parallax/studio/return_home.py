"""One lit window. The wide view starts at 3360, the insert at 3600."""

from pathlib import Path

import nothing as n
from nothing.animation import seconds

from .beats import HOLD, SOFT
from .camera import HAND_ORIGIN
from .cut import LAKE, LAST_CATCH, RETURN, WINDOW
from .light import BROAD, Pulse


VEGA = (1308, 337)         # Fixed across the cut, in picture pixels.
WIDE = LAKE - WINDOW     # The lake and carriage keep running under the insert.
CLOSE = RETURN - LAST_CATCH
BACK = RETURN - WINDOW   # Cut back to the seat at local frame 408.


def passenger() -> n.Scene:
    """One spine for the two paintings. The loose lock follows the chin."""
    scene = n.Scene(1920, 1080, fps=24)
    seat = scene.group(name="passenger", at=(120, 555), scale=(.4, .4))
    head = seat.sequence("lean.nothing", start=0, duration=WIDE, at=(13, 40), scale=(.925, .932))
    coat = seat.sequence("shoulder.nothing", start=0, duration=WIDE)

    def settle(*keys):
        """Count from the first frame back in the seat, wherever the insert ends."""
        return [(BACK + frame, value) for frame, value in keys]

    # She looks up, holds the thought, then leans towards the glass.
    # On the cut back the shoulders settle before the curl springs home.
    tilt = [
        (0, -.13), (9, -.13), (14, -.16), (25, -.32), (32, -.35), (40, -.33),
        (49, -.28), (55, -.27), (122, -.27), (136, -.25), (153, -.2),
        (165, -.19), (178, -.19), (185, -.2), (200, -.29), (210, -.31), (236, -.27),
        *settle((0, -.36), (4, -.33), (13, -.2), (20, -.17), (33, -.18)),
    ]
    lean = [
        (0, .11), (10, .11), (15, .13), (28, .2), (35, .22), (64, .17),
        (130, .14), (172, .08), (182, .09), (207, .19), (214, .21), (239, .42),
        *settle((0, .66), (3, .62), (13, .28), (19, .15), (31, .09), (42, .1)),
    ]
    for part in (head, coat):
        part.parameter("tilt", tilt)
        part.parameter("lean", lean)
        part.parameter("passing-lamp", 0)
        part.parameter("nightfall", 1)

    head.parameter("reflection", 0)
    head.parameter("look-up", .84)
    head.parameter("eyelid", 0)
    head.parameter("grin", .1)
    head.parameter("brow", .28)
    head.parameter("turn", [
        (0, .14), (11, .13), (29, .07), (38, .05), (63, .07), (128, .06),
        (167, .12), (181, .12), (211, .07), (239, .16),
        *settle((0, .18), (7, .18), (13, .12), (22, .07), (33, .06), (62, .08)),
    ])
    head.parameter("fringe", [
        (0, .06), (11, 0), (32, -.13), (44, .23), (60, .01), (145, .1),
        (217, 0), (239, -.24),
        *settle((0, -.27), (15, .27), (26, -.12), (33, .08), (53, 0)),
    ])

    # Leave the opening camera's sleeve corrections behind in the aisle.
    for control in ("past-the-elbow", "over-the-shoulder", "tuck", "drop", "roll-forward"):
        coat.parameter(control, 0)
    coat.parameter("hands-down", 1)
    coat.parameter("reach", [
        (0, .09), (16, .09), (41, .12), (66, .05), (196, .05), (213, .1), (239, .21),
        *settle((0, .256), (3, .24), (10, .109), (15, .04), (19, .02), (28, .05)),
    ])
    coat.parameter("breath", [
        (0, .12), (16, .12), (42, .51), (47, .61), (54, .56), (75, .12),
        (90, .11), (108, .18), (136, .64), (190, .07), (210, .09), (237, .49),
        *settle((0, .35), (13, .04), (20, 0), (35, .18), (54, .4), (70, .31)),
    ])
    return scene


def last_catch() -> n.Scene:
    """Aim the thumbnail relative to Vega. Its top edge meets the star at 84."""
    scene = n.Scene(1920, 1080, fps=24)
    x, y = VEGA
    hand = scene.group(name="a-quarter-century", at=(1570, 1310), scale=(1.08, 1.08))
    # Pause just underneath at 75. Horizontal motion leads the final lift
    # by three frames, and the wrist dips first on the way down.
    hand.x.animate([
        (0, 1570), (18, 1570), (64, x + 64), (75, x + 26),
        (92, x - 3), (111, x + 1), (127, x + 2), (159, 1560),
    ], ease=[HOLD] + [SOFT] * 6, fill="freeze")
    hand.y.animate([
        (0, 1310), (18, 1310), (62, y + 155), (75, y + 114),
        (95, y - 7), (107, y + 1), (123, y + 8), (159, 1280),
    ], ease=[HOLD] + [SOFT] * 6, fill="freeze")
    hand.sequence("art/inside-hand.nothing", duration=CLOSE, start=0,
                  source_start=seconds(46), at=tuple(-v for v in HAND_ORIGIN))
    return scene


def lake() -> n.Scene:
    """Keep Vega pinned as we cut in to her point of view."""
    scene = n.Scene(1920, 1080, fps=24)
    x, y = VEGA
    zoom = 1.06
    # The point of light in the original valley painting is at (1302, 458).
    scene.sequence("art/valley.nothing", start=0, duration=CLOSE, source_start=seconds(35),
                   scale=(zoom, zoom), at=(round(x - zoom * 1302, 3), round(y - zoom * 458, 3)))
    scene.rect(at=(0, 0), anchor=(0, 0), width=1920, height=1080, fill="#08133930")
    return scene


def brush(layer, tip, path, width, pressure, color):
    stroke = layer.path(path).stroke(color, width=width)
    stroke.brush(f"art/brushes/{tip}.png", widths=pressure)


def tea(scene: n.Scene) -> None:
    """Each wisp starts at the lip, then peels away as its tip unfurls."""
    cup = scene.group(name="tea", at=(475, 855))
    start = "M0 0 C1 -4 -4 -7 -3 -11 Q-2 -14 1 -17"
    curl = "M0 0 C12 -14 -16 -24 -5 -34 Q7 -45 1 -54"
    drift = "M-7 -25 C-28 -58 10 -60 -3 -79 Q-18 -94 -21 -110"

    def wisp(name, x, direction, first, peak, end, opacity, repeat=None):
        steam = cup.group(name=name, at=(x, 0), scale=(direction, 1), opacity=0)
        steam.opacity.animate([(first, 0), (peak, opacity), (end, 0)],
                              ease=SOFT, repeat=repeat, fill="freeze")
        ribbon = steam.path(start)
        ribbon.d.animate([(first, start), (peak, curl), (end, drift)],
                         ease=[SOFT, "linear"], repeat=repeat, fill="freeze")
        ribbon.stroke("#FFE4B788", width=8).brush(
            "art/brushes/drag.png", widths=(.05, .88, .54, .02))

    wisp("vapour-0", 3, 1, 0, 19, 55, .4, repeat=10)
    wisp("vapour-1", -3, -.8, 0, 41, 82, .29, repeat=6)
    wisp("one-more-curl", -7, -1, BACK - 8, BACK + 14, BACK + 43, .51)


def window() -> n.Scene:
    scene = n.Scene(1920, 1080, fps=24)
    scene.sequence("art/night-inlet.nothing", start=0, duration=WIDE)
    star = scene.group(name="vega-in-the-window", at=VEGA, scale=(.73, .73))
    star.sequence("art/vega.nothing", start=0, duration=WIDE, at=(-72, -72))

    pane = scene.group(name="the-other-side-of-the-glass")
    brush(pane, "wash", "M185 219 Q220 212 262 235 L266 252", 48, (.19, .91, 1, .36), "#E493532B")
    brush(pane, "filbert", "M181 244 Q226 227 283 245", 12, (.23, .88, 1, .13), "#F39E5660")
    brush(pane, "drag", "M175 246 Q228 237 280 248 M211 252 L247 252", 6, (.09, .77, 1, .23), "#FFCE8583")
    brush(pane, "scumble", "M205 268 Q229 241 280 256", 51, BROAD, "#FF984A29")
    brush(pane, "drag", "M281 176 Q332 303 334 362 M286 184 Q332 303 342 427", 7, (.09, .77, 1, .23), "#FFB99110")
    brush(pane, "drag", "M1628 117 Q1616 360 1619 495 M1622 457 L1614 686", 11, (.09, .77, 1, .23), "#C7DDFF0E")

    scene.sequence("art/night-carriage.nothing", start=0, duration=WIDE)
    scene.sequence("art/window-passenger.nothing", start=0, duration=WIDE)
    tea(scene)
    scene.sequence("art/near-upholstery.nothing", start=0, duration=WIDE)

    # One exposure for the lamp, its reflection and the light on the table.
    lamp = scene.group(name="lamp-and-reflection")
    Pulse(cels=45, repeat=5).wash(lamp, {
        0: 78, 3: 80, 6: 83, 8: 85, 10: 88, 11: 90, 13: 93, 15: 95,
        16: 93, 18: 90, 21: 87, 24: 84, 26: 80, 29: 78, 32: 76, 36: 76,
    })
    brush(lamp, "scumble", "M47 169 Q117 90 300 169", 160, BROAD, "#FF7F2936")
    brush(lamp, "scumble", "M183 74 Q137 165 137 278", 160, BROAD, "#FF992332")
    brush(lamp, "scumble", "M39 150 Q134 122 301 159", 92, (.29, 1, 1, .27), "#FFC34D60")
    brush(lamp, "scumble", "M76 149 Q164 138 259 148", 56, BROAD, "#FFE9906A")
    brush(lamp, "scumble", "M120 260 Q182 223 339 240", 87, BROAD, "#FF8A273A")
    brush(lamp, "scumble", "M133 249 Q218 235 315 248", 43, (.22, .8, 1, .31), "#FFC35144")
    brush(lamp, "scumble", "M264 931 Q481 918 772 920", 31, BROAD, "#FFB5413B")
    return scene


def build(root: Path) -> dict[str, bytes]:
    return {
        "art/window-passenger.nothing": passenger().freeze().ncf(),
        "this-window.nothing": window().freeze().ncf(),
        "over-the-lake.nothing": lake().freeze().ncf(),
        "one-last-time.nothing": last_catch().freeze().ncf(),
    }
