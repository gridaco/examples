"""Layers of paint on the skyline, from the clock to the wire."""

import math
import random

import pigment as ink
from common import mix
from cutouts import edge, place
from drawing import paint

SCARLET = "#FF452AFF"
WINE = "#851839FF"
BLUE = "#18469CFF"
DEEP = "#1F1642FF"
CREAM = "#FFEAB5FF"
INK = "#1B102AFF"


def halo(g, x, y, radius, tint):
    g.circle(at=(x, y), r=radius,
             fill=paint.radial((0, 0), radius, [(0, tint), (1, tint[:7] + "00")]))


def sky(g, f, pan, dusk=0, stroke=0):
    """A translucent wash, then long strokes of red or blue dragged across it."""
    def dye(red, blue):
        return mix(red, blue, dusk)

    g.path("M-24 -55 H1960 V1670 H-24 Z", fill=paint.linear((905, -83), (1160, 969), [
        (0, dye("#541534FF", "#1C103AFF")), (.32, dye("#BD1E36FF", BLUE)),
        (.67, dye(SCARLET, "#2C8AC7FF")), (1, dye("#FE9355FF", "#CC88A7FF")),
    ]))
    # An underpainting of amber light behind the buildings.
    x = 1060 - .14 * pan
    halo(g, x, 761, 844, dye("#FFAC5FFF", "#7BBBD7FF")[:7] + "90")
    # The long dry strokes travel with the stars. Leave room on either side
    # of the horizon for the swing back over the wire.
    p = place(g, (-.08 * pan, 0))
    if dusk < 1:
        ink.lay(p, ink.VERMILION, (-244, -91, 2250, 1690), opacity=(.23+.20*stroke) * (1-dusk))
    if dusk > 0:
        ink.lay(p, ink.INDIGO, (-301, -206, 2280, 1640), opacity=(.26+.13*stroke)*dusk, turn=2)
    if stroke > .001:
        # Across the long pan the light catches the raised edge of the red wash.
        scumble = ("M-135 615 Q718 449 1418 465 L934 490 Q1193 514 2043 402 "
                   "Q1236 601 678 587 L769 572 Q332 578 -135 615 Z "
                   "M368 654 Q929 584 1594 585 L1121 617 Q1337 607 1842 545 "
                   "Q827 738 368 654 Z")
        ink.lay(p, ink.OCHRE, (-168, 376, 2112, 756), mask=scumble, opacity=.13*stroke*(1-dusk))
    for x, y, sx, tilt in ((-90, 187, 1.1, -4), (1138, 367, 1.38, -9),
                          (-320, 608, 1.4, -6), (992, 672, .89, -4)):
        q = place(p, (x, y), tilt, sx, 1)
        q.path("M-83 3 Q153 -5 326 -32 L286 -21 Q458 -38 705 -35 "
               "L594 -29 L889 -23 Q296 -25 -83 3 Z "
               "M132 3 L509 -13 Q333 -1 132 3 Z", fill="#FFD8931C")
    # Very few flecks in the sky. Keep them well above the clock hand-off.
    for x, y, size in ((285, 128, 3), (912, 156, 5), (1154, 280, 2), (491, 253, 2),
                       (1821, 146, 6), (1679, 272, 2), (1451, 45, 2), (840, 87, 2),
                       (150, 229, 5), (1994, 218, 2), (2122, 121, 4), (738, 345, 3)):
        star = place(p, (x, y), 11, size, size)
        star.path("M0 -2 Q0 0 1 0 Q0 0 0 2 Q0 0 -1 0 Q0 0 0 -2 Z",
                  fill="#FFF4C688").transform(opacity=.68 + .31 * math.sin(f * .12 + y))


def windows(g, x, y, columns, rows, spacing, height, color, seed, density=.38, shear=0):
    """Each loaded brush paints a few lights, then runs out of pigment."""
    rng = random.Random(seed)
    marks = [[], []]
    for i in range(columns):
        for j in range(rows):
            if rng.random() > density:
                continue
            a = x + i * spacing + j * shear + rng.uniform(-1.2, 1.2)
            b = y + j * height + rng.uniform(-1.8, 1.8)
            w = spacing * rng.uniform(.24, .48)
            h = height * rng.uniform(.35, .78)
            marks[rng.randrange(2)].append(
                f"M{a:.1f} {b:.1f} l{w:.1f} -1 l.7 {h:.1f} l{-w-.8:.1f} 1.8 Z")
    for strokes, opacity in zip(marks, (1, .43)):
        if strokes:
            g.path(" ".join(strokes), fill=color).transform(opacity=opacity)


def rooftops(g, f, x, y, width, scale, seed, tint, lamp, *, foreground=False):
    """A narrow distant strip, painted in uneven groups of two and three."""
    rng = random.Random(seed)
    p = place(g, (x, y), 0, scale, scale)
    cuts = [(-40, 1350)]
    s = -44
    while s < width / scale:
        w = rng.randint(46, 149)
        top = rng.randint(8, 212)
        cuts.extend(((s, top), (s + w - 7, top + rng.randint(-10, 10))))
        if w > 85:
            cap = rng.randint(16, 63)
            p.path(f"M{s+12} {top+12} l4 {-cap} l{w-49} -5 l3 {cap} Z", fill=tint)
        s += w
    cuts.append((s, 1340))
    contour = edge(cuts, seed, f, 1.6)
    p.path(contour, fill=tint)
    # Only the front rank has enough contrast to pick up the brush.
    if foreground:
        ink.lay(p, ink.INDIGO, (-73, -22, s + 38, 1372), opacity=.41, mask=contour)
    for i in range(1, len(cuts) - 1, 2):
        left, top = cuts[i]
        w = cuts[i+1][0] - left
        if w > 52 and rng.random() < .62:
            windows(p, left + 17, top + rng.randint(23, 50), w//21, 6, 17, 24, lamp, i + seed, .25)


def tank(g, x, y, size, color):
    """Water tower atop the near, moving roofs."""
    p = place(g, (x, y), -4, size, size)
    p.path("M-39 -103 Q-12 -102 37 -105 L32 -39 Q4 -28 -36 -37 Z "
           "M-48 -102 L2 -138 L47 -104 Q-2 -98 -48 -102 Z "
           "M-26 -42 L-22 -42 L-28 9 H-35 Z M16 -41 H23 L33 10 H26 Z "
           "M-26 -36 L30 2 L26 3 L-27 -29 Z M22 -34 L-27 1 L-26 7 L24 -30 Z", fill=color)
    p.path("M-35 -98 L-10 -96 Q-19 -64 -16 -39 L-32 -41 Z M-49 -103 L2 -139 L-8 -109 Z",
           fill="#ED6F473D")
    p.path("M-38 -83 Q-6 -76 39 -84 Q0 -73 -38 -80 Z "
           "M-36 -57 Q-4 -48 34 -56 Q1 -45 -36 -54 Z", fill="#AA6A6844")


def tower(g, f, x, y, h):
    """The rows of light trail off before the edges of the Empire State."""
    p = place(g, (x, y), -2.6, h / 780, h / 780)
    halo(p, -19, -520, 246, "#FFB63E8F")
    # A few searchlight strokes on the haze behind the observation deck.
    light = place(p, (-34, -497), -42 + 18 * math.sin(f * .047))
    light.path("M-18 2 L-127 -720 Q-9 -772 156 -720 L13 4 Z "
               "M21 8 L202 -745 L219 -747 Z", fill=paint.linear(
                   (0, 0), (0, -685), [(0, "#FFC57C73"), (1, "#FFFED900")]))
    silhouette = [(-140, 260), (-125, -163), (-90, -170), (-83, -469),
                  (-60, -475), (-56, -508), (-34, -511), (-29, -568),
                  (-14, -570), (-9, -646), (0, -666), (11, -643),
                  (14, -568), (32, -565), (37, -509), (58, -503),
                  (62, -471), (85, -466), (98, -173), (126, -164), (148, 261)]
    p.path(edge(silhouette, 39, f, .94), fill=paint.linear(
        (-18, -650), (58, 3), [(0, "#FF9A3FFF"), (.26, "#762139FF"),
                               (.53, "#391634FF"), (1, "#1F102DFF")]))
    shaft = "M-140 260 L-125 -163 L-90 -170 L-83 -469 L-33 -483 L-43 -175 L-52 255 Z"
    p.path(shaft, fill=paint.linear((0, -480), (0, 0), [
        (0, "#FF883CFF"), (.4, "#A02837FF"), (1, "#421638FF")]))
    ink.lay(p, ink.VERMILION, (-157, -508, -16, 279), opacity=.3, mask=shaft, turn=1)
    p.path("M-83 -469 L-60 -476 L-56 -508 L-34 -511 L-29 -568 L-14 -570 L-9 -646 "
           "Q-1 -676 11 -643 L14 -568 L32 -565 L37 -509 L58 -503 L62 -471 L-31 -483 Z",
           fill=paint.linear((-39, -528), (57, -515), [
               (0, "#FFE991FF"), (.23, "#FFBA48FF"), (.75, "#FF5C25FF"), (1, "#A62430FF")]))
    # Dark flutes in the lantern, and longer strokes down the shaft.
    p.path("M-12 -575 L-5 -646 L-2 -576 Z M4 -644 L10 -574 L3 -575 Z "
           "M-27 -527 L-25 -562 L-18 -559 L-19 -527 Z M-9 -562 L-3 -558 L-3 -527 L-8 -527 Z "
           "M7 -560 L13 -560 L16 -526 L9 -528 Z M21 -558 L27 -556 L31 -525 L24 -526 Z "
           "M-57 -499 L-31 -510 L59 -497 L59 -490 L-30 -500 Z", fill="#962834FF")
    p.path("M-83 -469 L-29 -487 L85 -466 L-28 -481 Z M-32 -478 L-42 -182 L-35 -472 Z "
           "M-122 -165 L-42 -181 L72 -169 L-41 -176 Z M-79 -464 L-88 -193 L-73 -467 Z",
           fill="#FFCC6EFF")
    for i in range(5):
        dx = -17 + 22 * i
        p.path(f"M{dx} -461 l7 1 l4 251 Z", fill="#E4523488")
    windows(p, -72, -452, 2, 17, 14, 16, "#FFE385FF", 22, .61, -.38)
    windows(p, -8, -436, 4, 14, 22, 18, "#FFAB52FF", 12, .41, .4)
    windows(p, -108, -142, 9, 9, 24, 25, "#FFBC5DFF", 32, .35)
    # Needle and its light, out of step with the swinging second hand.
    p.path("M-5 -651 L-1 -775 L4 -655 Z M-6 -702 L7 -702 L5 -696 L-6 -696 Z", fill=INK)
    p.path("M-5 -651 L-2 -757 L-2 -660 Z", fill=CREAM)
    halo(p, 0, -775, 49 + 15 * math.sin(.13 * f), "#FFB64AB8")
    p.path("M-2 -796 Q1 -774 15 -775 Q0 -772 0 -753 Q0 -774 -17 -774 Q0 -774 -2 -796 Z",
           fill="#FFEDB3FF")


def panorama(g, f, pan=0):
    sky(g, f, pan)
    rooftops(g, f, -230 - .13 * pan, 542, 2890, .9, 17, "#AB283EFF", "#FFAC64BB")
    far = place(g, (-pan * .24, 0))
    far.path(edge([(-220, 1630), (-223, 708), (441, 741), (459, 626), (698, 606),
                   (709, 787), (828, 781), (839, 540), (955, 551), (967, 840),
                   (1045, 852), (1037, 490), (1060, 491), (1054, 428), (1144, 403),
                   (1153, 478), (1184, 470), (1194, 711), (1551, 718),
                   (1565, 595), (1791, 631), (1805, 412), (2041, 403), (2133, 1640)],
                  14, f, 1.3), fill=paint.linear((0, 403), (0, 861), [
                      (0, WINE), (1, "#461033FF")]))
    far.path("M1054 428 L1112 413 L1125 781 L1058 771 Z M839 540 L879 545 L875 812 L828 781 Z "
             "M1805 412 L1878 405 L1853 684 L1793 652 Z", fill="#FB51384F")
    far.path("M1118 424 L1119 353 L1125 421 Z M1103 429 L1101 386 L1105 425 Z "
             "M865 548 L862 520 L912 526 L912 551 Z", fill=WINE)
    windows(far, 850, 588, 4, 8, 24, 23, "#FF9949FF", 49, .48)
    windows(far, 1070, 457, 3, 10, 20, 27, "#FFBD6EFF", 42, .48, .4)
    windows(far, 1819, 453, 7, 11, 26, 30, "#FF9341FF", 29)
    tank(far, 631, 612, .69, WINE)
    tower(g, f, 1460 - .47 * pan, 948, 870)
    rooftops(g, f, -240 - .64 * pan, 741, 3410, 1.56, 98, "#37102EFF", "#FF8053CC",
             foreground=True)
    near = place(g, (-pan, 0))
    near.path(edge([(-122, 1700), (-138, 959), (213, 917), (674, 1120), (680, 899),
                    (1244, 924), (1292, 1043), (1630, 938), (1644, 740), (1980, 776),
                    (2011, 656), (2600, 676), (2600, 1670)], 42, f, 1.14), fill=INK)
    tank(near, 1035, 921, 1.34, INK)
    near.path("M1706 752 L1704 699 L1739 694 L1742 758 Z M1753 757 L1757 709 "
              "L1783 710 L1789 758 Z M1696 692 L1749 688 L1749 701 L1697 704 Z", fill=INK)
    near.path("M1630 741 L1643 732 L1947 762 L1742 751 Z M679 896 L1124 916 L690 906 Z",
              fill="#C65B4CFF")
    windows(near, 780, 960, 11, 3, 33, 40, "#FF934BFF", 55)
    windows(near, 1676, 795, 7, 8, 36, 43, "#F6AB61FF", 77)


def night(g, f, cx, cy, yaw=0):
    """A slow blue wash overtakes the red sky on the return to the theatre."""
    u = min(1, max(0, (yaw - 3.62) / 2.32))
    dusk = u * u * (3 - 2 * u)
    pan = cx * .16 - 555 * math.sin(yaw)
    dy = 25 * math.sin(yaw) - (cy - 740) * .1
    sky(g, f, pan * 2, dusk, min(1, 1.7*math.sin(yaw*.5))**2)
    rooftops(g, f, -750 - pan * .68, 705 + dy, 3850, 1.05, 35,
             mix("#B02B41FF", "#4B467DFF", dusk), "#FFD078AA")
    rooftops(g, f, -900 - pan, 822 + dy, 4350, 1.38, 62,
             mix(WINE, DEEP, dusk), "#FFCA69CC", foreground=True)
