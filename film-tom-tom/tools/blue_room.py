"""One disc, from the headlight to a follow spot. A bit of music escapes."""

import math
from typesetting import set_line
from cast import FIRST_NOTE, STAMPS, THUMPS, pulse, stamp_of
from common import BEAT, mix
from cutouts import SOLE, TURN, place
from drawing import paint
from rat_motion import NOTE
from taxi import PEARL, plane
from transitions import ease
import pigment as ink
import rooftops

INK = "#0F091EFF"
GOLD = "#FFB832FF"
LEAP = (NOTE.push + NOTE.land) // 2


def signature(g, *, age=None):
    """A three-part pickup measured from the first strike, in vellum coordinates."""
    def arrive(layer, start, frames, dx, dy):
        if age is None or age >= start + frames - 1:
            return layer
        if age < start:
            return None
        u = (age-start+1)/frames
        travel = (1-u)**2
        return layer.group(at=(dx*travel, dy*travel), opacity=ease(min(1, u*1.65)))

    # The small line drops into place as the beater comes off the head.
    label = arrive(g, 0, 6, 0, -94)
    if label is not None:
        set_line(label, "MUSIC BY", (4, -129), font="Futura", size=32, weight=500, tracking=6, fill="#812A20FF")
    # The loop in the L turns back under the other three letters.
    strokes = (
        "M14 60 C-10 48 16 8 65 0 Q86 -4 98 3 C135 -8 148 39 75 73 "
        "Q65 91 47 107 C64 111 98 123 120 107 C110 140 71 131 35 116 "
        "C-13 148 -15 94 32 104 Q39 100 51 81 Q24 91 28 81 Q39 81 55 72 "
        "Q72 24 88 11 C58 3 10 29 23 44 Q34 47 40 33 Q37 70 14 60 Z "
        "M79 61 Q138 20 107 15 Q98 17 79 61 Z M24 112 Q3 111 9 119 Q13 121 24 112 Z",
        "M100 109 C112 100 116 68 143 59 C185 47 172 95 133 99 "
        "Q123 128 171 96 L173 102 C128 144 105 116 112 103 L103 113 Z "
        "M135 91 C154 84 167 57 152 68 Q142 75 135 91 Z",
        "M161 112 Q183 68 177 60 L198 56 L195 70 C250 21 236 79 220 102 "
        "Q215 117 249 90 L248 99 Q196 141 198 108 C199 93 227 55 205 71 "
        "Q188 80 178 116 L161 118 Z",
        "M290 59 L302 53 L310 57 Q265 146 336 79 C333 99 275 141 272 102 "
        "C223 152 223 77 260 57 Q282 45 290 59 Z "
        "M285 65 C272 46 238 115 260 101 Q278 88 285 65 Z",
    )
    for x, y, hue in ((-182, -95, "#BC52229E"), (-186, -99, "#371329FF")):
        logo = place(g, (x, y), -1, 1.14, 1.06)
        # Keep the shadow locked to each brush letter. Close the spacing
        # through the middle pair, then let the final swash catch up.
        for stroke, start in zip(strokes, (2, 4, 5, 7)):
            letter = arrive(logo, start, 5, -35, 40)
            if letter is not None:
                letter.path(stroke, fill=hue)
    # Counter the script with one straight move in from the right rim.
    surname = arrive(g, 7, 7, 235, 0)
    if surname is not None:
        set_line(surname, "MARCHETTI", (0, 98), font="Didot", size=67, weight=700, tracking=2, fill="#381323FF")


def varnish(player, frame):
    """A broken crescent of light follows the turning ribs of the bass."""
    t = frame - TURN
    swing = math.sin(math.pi * max(0, min(1, t / 12)))
    rock = math.sin(math.tau * (frame - FIRST_NOTE) / 60)
    wind = max(0, 1 - abs(t + 3) / 5)
    accent = pulse(frame, phase=FIRST_NOTE, attack=2, release=10)
    lean = -4.3 + 1.5 * rock - 1.3 * accent + 4.4 * swing - 2 * wind
    # Pick out two details against the light. Use the head pivot and heel
    # stamps of the small silhouette in cutouts.bass in this larger drawing.
    lift = stamp_of(frame, [(k, 1) for k in STAMPS + THUMPS])
    if frame < STAMPS[0] - 10:
        beat = (frame - FIRST_NOTE) % BEAT
        lift = 0.56 * max(0, math.sin(math.pi * (beat - 2) / 13))
    u = 202 + 29 * rock + 14 * accent + 15 * wind - 44 * swing
    v = 358 + 22 * accent - 7 * lift + 12 * wind - 10 * swing
    head = place(player, (u, v), 4 * rock + 7 * accent - 19 * swing)
    head.path("M-61 -104 Q32 -81 76 -44 Q20 -81 -61 -104 Z M-3 -47 Q3 -56 15 -60 Q4 -54 -3 -47 Z",
              fill="#EE6735FF")
    head.path("M13 -32 Q11 -26 8 -19 C6 -8 21 -9 18 -18 Z", fill=GOLD)
    head.circle(at=(13, -32), r=3.2, fill=PEARL)
    head.path("M-11 10 Q-2 14 5 5 Q1 21 -11 10 Z", fill="#F34F2BFF")
    theta = math.tau * max(0, min(1, t / 12))
    c, s = math.cos(theta), math.sin(theta)
    instrument = place(player, (376, SOLE), lean)
    scroll = place(instrument, (0, -606), sx=math.copysign(math.hypot(c, 0.24 * s), c))
    scroll.path("M-44 -88 C-52 -117 -13 -134 5 -117 Q-28 -125 -44 -88 Z "
                "M-29 -83 Q-32 -98 -15 -94 Q-26 -93 -29 -83 Z", fill="#DC5126FF")
    shell = place(instrument, (0, 0), sx=math.hypot(c, 0.30 * s))
    shell.path("M20 -51 C139 -60 159 -163 100 -214 Q152 -96 20 -51 Z "
               "M95 -328 Q110 -392 19 -450 Q91 -384 95 -328 Z "
               "M-131 -138 Q-136 -86 -71 -64 Q-121 -93 -131 -138 Z", fill="#BF3723FF")
    shell.path("M77 -70 Q114 -86 119 -126 Q110 -93 77 -70 Z M122 -124 L124 -143 L124 -130 Z",
               fill="#FFB86BB0")
    if c > 0.3:
        for side in (-1, 1):
            mark = place(shell, (side * 52, -238), sx=side * c)
            mark.path("M-3 -25 Q-9 -19 -13 -26 Q-14 -35 -3 -34 C18 -33 -3 31 11 28 "
                      "Q21 21 20 31 Q14 42 3 34 C-10 25 7 -36 -3 -25 Z M-7 -3 L12 -6 L7 0 Z", fill=INK)
        shell.path("M-12 -51 L-16 -119 L13 -119 L9 -51 Z", fill="#290C1DFF")
        shell.path(f"M{51*s-13} -178 q10 -8 26 -1 l-2 6 l-24 -2 Z", fill="#F47B32FF")


def curtains(back):
    # Curtains are painted in long upward strokes behind a soft circle of light.
    back.path("M-330 -150 H3760 V2520 H-330 Z", fill=paint.radial((1260, 372), 1400, [
        (0, "#C53828FF"), (0.66, "#650C26FF"), (1, "#290F2BFF")]))
    ink.lay(back, ink.INDIGO, (-90, -128, 2460, 1000), opacity=0.22, turn=1)
    for i in range(13):
        x = -172 + 206 * i
        fold = place(back, (x, 0), -4 + 2 * math.sin(i))
        fold.path("M14 -220 Q41 401 -12 993 L142 993 C98 757 169 306 129 -221 Z",
                  fill=paint.linear((0, 0), (143, 0),
                                    [(0, "#EA3E1819"), (0.38, "#FF77371D"), (1, "#28052770")]))
        fold.path("M0 -120 Q63 73 14 648 Q45 82 0 -120 Z", fill="#FF975321")
    back.path("M976 -71 Q726 620 538 944 L1693 878 L1490 -63 Z", fill="#FFA04119")
    back.circle(at=(1376, 501), r=472, fill=paint.radial((16, -19), 502, [
        (0, "#FFB43CFF"), (0.78, "#FF5922EA"), (0.93, "#FE331EE6"), (1, "#FD32209F")]))
    lit = back.group()
    lit.mask().circle(at=(1376, 501), r=472)
    ink.lay(lit, ink.VERMILION, (858, -24, 1860, 1046), opacity=0.22, turn=1)
    back.path("M902 484 C899 246 1105 25 1350 29 Q980 72 902 484 Z "
              "M1400 26 Q1643 54 1756 229 Q1604 51 1400 26 Z", fill="#FFB04940")
    # The brush turns through ninety degrees where the drape meets the boards.
    boards = "M-355 959 Q839 936 2726 835 L2880 2260 H-370 Z"
    back.path(boards, fill=paint.linear((0, 932), (40, 1722), [
        (0, "#8D1F32FF"), (0.32, "#530F29FF"), (1, "#270B23FF")]))
    ink.lay(back, ink.INDIGO, (-380, 804, 2900, 2270), opacity=0.30, mask=boards)
    pool = "M1071 916 Q1316 910 1646 899 L1340 1187 Q995 1415 81 1284 Z"
    back.path(pool, fill=paint.linear((1250, 892), (1193, 1310), [(0, "#FF6826ED"), (1, "#F6311420")]))
    ink.lay(back, ink.VERMILION, (60, 850, 1690, 1360), opacity=0.26, mask=pool)
    for y in (984, 1079, 1213, 1416, 1652):
        plank = place(back, (0, y))
        plank.path("M-80 0 Q1100 -31 2664 -126 Q1103 -26 -80 0 Z", fill="#380A26B0")
        plank.path("M533 -14 Q1739 -72 2028 -84 Q1417 -52 533 -14 Z", fill="#FFA0596E")
    back.path("M1074 936 L1150 936 Q839 1070 685 1072 Z M1305 936 L1354 936 L892 1123 Z "
              "M1480 934 Q1330 1056 1054 1074 Q1100 1034 1480 934 Z", fill="#520D2BCD")


def fallboard(g):
    """Leave the rosewood bare. The writing credit is on the page."""
    rail = "M-3900 0 H1108 V700 H-3900 Z"
    g.path(rail, fill=paint.linear((0, 23), (0, 212), [
        (0, "#120A20FF"), (0.40, "#4C1930FF"), (0.60, "#321127FF"), (1, INK)]))
    ink.lay(g, ink.INDIGO, (-3900, -25, 1140, 730), opacity=0.35, mask=rail, turn=2)
    g.path("M-1300 33 Q0 38 1056 29 Q0 42 -1300 33 Z M-900 115 Q0 110 1030 114 Q0 114 -900 115 Z",
           fill="#C0573789")


def ivory(g, c, i, pressure):
    """The weight on each lever pitches its top surface down about a fixed back edge."""
    a = i * 48
    tilt = 8 * pressure
    # Each brush stroke belongs to its key. The uneven edges stay in place
    # when a key pivots and when it comes back up to meet its neighbours.
    grain = math.sin(143.1 * i)
    origin = c(a, tilt, 36)
    edge = plane(g, origin, c.u, c.v)
    edge.path(f"M0 -3 Q23 -2 46 -2 L{46 + grain} 15 Q46 19 43 19 Q21 21 3 19 Q0 18 0 15 Z",
              fill=mix(mix("#92544CFF", "#BB7B54FF", 0.50 + 0.30 * grain), "#D5642DFF", pressure))
    edge.path(f"M0 {7 + grain * 3} Q28 14 44 {8 - grain * 5} L43 18 Q24 21 2 18 Z",
              fill="#4A14342D")
    top = plane(g, origin, c.u, tuple(u + v * tilt / 218 for u, v in zip(c.w, c.v)))
    wash = mix("#F6CE93FF", "#FFEDC6FF", 0.63 + 0.32 * grain)
    cap = (f"M0 -218 L46 -218 Q{44 + grain} -102 46 -4 C46 2 42 1 37 1 "
           f"Q18 {2 + grain} 4 1 Q-1 0 0 -5 Q{grain * 2} -95 0 -218 Z")
    top.path(cap, fill=paint.linear((8, -210), (21, 1), [
        (0, "#A45341FF"), (0.45, mix("#E2A674FF", "#E76E18FF", pressure)),
        (0.83, mix(wash, "#FFB32BFF", pressure)), (1, mix(wash, "#F99922FF", pressure))]))
    # Cut each key from a different strip of the cream swatch. The marks
    # stay on the pivoting lever even while a shadow passes over them.
    reach = 49 * c.u[0] + 218 * abs(c.w[0])
    if c.sin > 0.001 and -reach < origin[0] < 1920 + reach:
        x0, y0, x1, y1 = ink.CREAM.bounds
        row = y0 + (i * 139) % (y1 - y0 - 135)
        strip = ink.cut(ink.CREAM, (x0, row, x1, row + 135))
        ink.lay(top, strip, (-3, -220, 49, 4), opacity=0.28, mask=cap, turn=1)
    # Wear along the grain, in a different place on each key.
    scuff = place(top, (24 + 8 * grain, -11 - 19 * (1 + math.cos(i))), 5 * grain)
    scuff.path("M-9 0 L-7 -51 L-6 -39 L-4 -57 L-4 -45 L1 -73 Q-4 -19 -9 0 Z "
               "M3 -24 L7 -53 L5 -28 L7 -35 L4 -9 Z", fill="#FFF2C532")


def ebony(g, c, x):
    # The left and right edges exchange places at the foot of the tracking shot.
    side = 28 if c.theta > 0 else 0
    flank = plane(g, c(x + side, -18, -91), c.w, c.v)
    flank.path("M-91 0 L-2 0 Q1 0 1 3 L1 22 L-91 19 Z", fill=INK)
    end = plane(g, c(x, -18, -91), c.u, c.v)
    end.path("M0 2 Q0 0 4 0 L26 0 Q29 0 29 4 L29 19 Q29 23 24 23 L0 22 Z",
             fill="#1B0B24FF")
    key = plane(g, c(x, -18, -91), c.u, c.w)
    key.path("M1 -91 L27 -91 Q29 -50 29 -4 Q29 3 20 2 L4 2 Q-1 2 0 -7 Z",
             fill=paint.linear((0, -83), (11, 0), [(0, "#251124FF"), (1, "#45203BFF")]))
    if math.sin(x) > 0:
        key.path("M2 -81 Q11 -58 6 -12 L5 -33 L2 -27 Z", fill="#D0816931")


def keys(g, c, strikes):
    """A rail of light and shadow. The ivory springs back up on the leap."""
    w = 48
    centre = (960 - c.x) / c.u[0]
    first = min(-5, int((centre - 2010 / c.scale) / w) - 3)
    last = min(-4, int((centre + 2400 / c.scale) / w) + 4)
    if first >= last:
        return
    g.polygon([c(u, v, z) for u, v, z in (
        (first * w, -6, -197), (last * w, -6, -197), (last * w, 4, 36), (first * w, 4, 36))], fill=INK)
    stop = plane(g, c(0, 0, -191), c.u, c.v)
    stop.path("M-4900 -13 Q-1140 -20 -192 -12 L-192 2 H-4900 Z", fill="#3A1122FF")
    stop.path("M-3400 -8 Q-1611 -15 -192 -7 Q-1588 -11 -3400 -8 Z", fill="#FF764B70")
    fallboard(plane(g, c(location(560), 0, 36), c.u, c.v))
    black = [i * w + 31 for i in range(first, last - 1) if i % 7 in (0, 1, 3, 4, 5)]
    for i in range(first, last):
        ivory(g, c, i, strikes.get(i, 0))
    if c.sin > 0.001:
        top = plane(g, c(0, 0, 0), c.u, c.w)
        for a in black:
            cast = place(top, (a, -91))
            cast.path("M-1 -91 L29 0 Q27 7 12 15 Q9 16 -18 14 L-16 -90 Z",
                      fill=paint.linear((0, -70), (0, 18), [(0, "#300D2E85"), (1, "#6D233445")]))
    for a in black:
        ebony(g, c, a)


def location(f):
    # Land after the missed note, pick up speed again along the piano lid.
    if f >= 684:
        return rooftops.run(f)[0]
    t = f - LEAP
    if t < 0:
        # Slow beside the inscription before the final dash after the note.
        return -608 + 13 * t + 6 * max(0, min(61, 590 - f))
    # Ease to a standstill with both hind paws on the same ivory.
    if t <= 10:
        return -547 - 61 * (1 - t / 10) ** 2
    t = max(0, f - 642)
    # Accelerate over the next seven exposures, then settle onto the lid.
    if t < 7:
        d = t * t / 14
    elif t > 35:
        d = 35 - (42 - t) ** 2 / 14
    else:
        d = t - 3.5
    return -547 + 561 * d / 35


def lacquer(g):
    """The reflective lip continues up to the edge of the roof."""
    lid = "M-1 -2 Q290 0 576 0 L581 632 L-7 638 Z"
    g.path(lid, fill=paint.linear((0, 0), (0, 92), [
        (0, "#7D1B29FF"), (0.12, "#250E23FF"), (0.36, "#4A1431FF"), (1, INK)]))
    ink.lay(g, ink.INDIGO, (-13, -8, 598, 650), opacity=0.34, mask=lid)
    g.path("M-2 -2 Q185 0 576 -1 L575 6 Q260 9 -4 7 Z", fill="#DA4B32FF")
    g.path("M-2 -2 Q235 0 513 0 Q194 2 -2 0 Z M11 19 Q121 15 293 18 L92 18 Z", fill="#F18B456A")
    g.path("M0 68 Q205 85 477 62 Q185 92 0 68 Z M72 52 L289 42 L193 51 Z", fill="#AC403F2E")
