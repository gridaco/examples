"""Cut-paper shapes and window performances in the film's drawing clock.

Each drawing fills a 512 by 864 card. Draw through the edges, then trim the
card to a window. Limbs are cut between moving joints so their projected
lengths can change. A hand on a prop is drawn in the prop's coordinates.
"""

import math
import random
import pigment

from cast import CHANNELS, CLICKS, FIRST_NOTE, SPIN, STAMPS, THUMPS, WALK, pulse, stamp_of
from common import BEAT, CUT, INK, mix
from rig import Chan, rot

RED = "#FA1B19FF"
WINE = "#5A0710FF"
JADE = "#00A981FF"
NIGHT = "#0B2853FF"
SKY = "#76BEF8FF"
SOLE = 854
TURN = SPIN - 6  # Present the plain back on the beat, then catch the string.
STRING = "#FF5345FF"


def edge(points, seed, f, amount=1):
    """A cut has a persistent bow and three slightly different tracings.

    Redraw the inside of each edge on fours. Preserve the corners where
    two pieces touch. The small marks repeat on that piece as it moves.
    """
    cut = random.Random(seed)
    brush = random.Random(seed * 100 + (f//4) % 3)
    path = ["M%.2f %.2f" % points[0]]
    for (x, y), (u, v) in zip(points, points[1:] + points[:1]):
        dx, dy = u-x, v-y
        length = math.hypot(dx, dy)
        n = max(3, round(length/43))
        bow = cut.uniform(-1, 1) * min(length*.017, 5)
        offsets = [0]
        for i in range(1, n):
            offsets.append(bow*math.sin(math.pi*i/n) + cut.uniform(-1.1, 1.1) + brush.uniform(-.95, .95))
        offsets.append(0)
        d = amount * min(1, length/80) / length
        for i in range(1, n):
            cx = x + dx*i/n - dy*offsets[i]*d
            cy = y + dy*i/n + dx*offsets[i]*d
            t = (i+.5)/n if i < n-1 else 1
            mid = (offsets[i]+offsets[i+1])*.5 if t < 1 else 0
            px = x + dx*t - dy*mid*d
            py = y + dy*t + dx*mid*d
            path.append(f"Q{cx:.2f} {cy:.2f} {px:.2f} {py:.2f}")
    return " ".join(path) + " Z"


# Coordinates of the hand-cut windows against the black field.
PANES = {
    "bassist": [(6, 17), (509, 0), (512, 861), (0, 863)],
    "hanger": [(7, 26), (512, 0), (505, 861), (1, 864)],
    "viewer": [(10, 24), (511, 2), (504, 859), (0, 863)],
}


def outside(kind, f):
    return edge(PANES[kind], 7 + list(PANES).index(kind), f, 1.25)


def place(parent, xy, angle=0, sx=1, sy=1):
    return parent.group(at=xy, rotation=angle, scale=(sx, sy))


def point(origin, xy, angle):
    x, y = rot(xy, angle)
    return origin[0] + x, origin[1] + y


def limb(g, a, b, r, s, bow=0, fill=INK):
    """Cut from one joint to the next, tapering to a narrow wrist or ankle."""
    x, y = a
    dx, dy = b[0] - x, b[1] - y
    length = math.hypot(dx, dy)
    p = place(g, a, math.degrees(math.atan2(-dx, dy)))
    p.path(f"M{-r} 0 Q{-r - bow} {length * .45} {-s} {length} "
           f"Q0 {length + s} {s} {length} Q{r - bow} {length * .52} {r} 0 "
           f"Q0 {-r * 1.35} {-r} 0 Z", fill=fill)


def stiletto(g):
    g.path("M-9 -6 Q-23 5 -18 18 L-14 37 L-11 37 L-8 17 "
           "L13 37 L52 37 L28 26 L8 -5 Z", fill=INK)


def bass_body(g, angle, pull):
    """Turn around the planted end pin. The ribs and the bridge pass the
    outside contour before the plain back comes into view."""
    c, s = math.cos(angle), math.sin(angle)
    g.path("M-7 -79 L0 1 L5 -79 Z", fill=INK)
    wood = mix(WINE, "#250613FF", .6 * (1 - max(0, c)))
    # The width at a quarter turn is the depth of the ribs.
    shell = place(g, (0, 0), sx=math.hypot(c, .30 * s))
    shell.path("M-9 -485 C-12 -437 -95 -401 -98 -349 C-101 -306 -69 -305 -72 -263 "
               "C-74 -224 -136 -194 -135 -133 C-134 -79 -80 -46 0 -46 "
               "C80 -46 134 -79 135 -133 C136 -194 74 -224 72 -263 "
               "C69 -305 101 -306 98 -349 C95 -401 12 -437 9 -485 Z", fill=wood)
    g.path("M-10 -453 L-8 -621 L8 -621 L10 -453 Z", fill=wood)
    scroll = place(g, (0, -606), sx=math.copysign(math.hypot(c, .24*s), c))
    scroll.path("M-8 1 C-10 -27 -24 -37 -9 -55 C4 -70 -1 -82 -11 -88 "
                "C-17 -69 -47 -69 -49 -92 C-51 -122 -17 -134 6 -120 "
                "C38 -100 28 -66 17 -40 Q8 -23 8 1 Z", fill=wood)
    if abs(s) > .44:
        g.polygon([(22*s, -187), (54*s, -182), (54*s, -174), (22*s, -165)], fill=WINE)
    if c > -.08:
        # A stopped string has two fixed ends and one moving contact.
        x = s*43 - pull
        g.path(f"M{6*s-1.4} -605 L{x-2.1} -329 L{51*s-2} -178 L-2 -47 L2 -47 "
               f"L{51*s+2} -178 L{x+2.1} -329 L{6*s+1.4} -605 Z", fill=STRING)


def bass(g, f, *, backdrop=True):
    if backdrop:
        g.path("M-30 -30 H542 V900 H-30 Z", fill="#810817FF")
        g.path(edge([(263, -36), (320, -36), (647, 890), (-179, 890)], 22, f), fill=RED)
    t = f - TURN
    beat = (f - FIRST_NOTE) % BEAT
    # On the crash she freezes mid-phrase, then turns her head down.
    hush = max(0, min(1, (f - CUT["crash"]) / 4))
    live = 1 - hush
    accent = pulse(f, phase=FIRST_NOTE, attack=2, release=10) * live
    rock = math.sin(math.tau * (f - FIRST_NOTE) / 60) * live
    wind = max(0, 1 - abs(t + 3)/5)
    turn = min(1, max(0, t/12))
    free = math.sin(math.pi * turn)
    lift = stamp_of(f, [(k, 1) for k in STAMPS + THUMPS])
    if f < STAMPS[0] - 10:
        lift = .56 * max(0, math.sin(math.pi * (beat - 2)/13))
    foot_angle = 26 * lift
    back_ankle = point((92, SOLE), (-52, -37), foot_angle)
    hip = (119 + 16*rock + 14*accent - 12*free, 514 + 15*accent - 7*lift + 12*wind)
    x, y = hip
    shoulder = (x + 70 + 13*rock + 15*wind - 32*free, y - 146 + 7*accent - 10*free)
    u, v = shoulder

    # The two knees pass each other in projection. Only the far shoe lifts.
    for ankle, knee, dx, ankle_angle in (
        (back_ankle, (x + 47 + 21*lift, 667 - 20*lift + 6*accent), -14, foot_angle),
        ((231, SOLE - 37), (x + 61 + 11*accent, 660 + 5*accent), 12, 0),
    ):
        limb(g, (x + dx, y + 14), knee, 36, 20, -15)
        limb(g, knee, ankle, 20, 8, 6)
        g.circle(at=knee, r=20, fill=INK)
        stiletto(place(g, ankle, ankle_angle))
    g.path(f"M{x-40} {y+41} C{x-78} {y-22} {u-38} {v-9} {u+6} {v-12} "
           f"Q{u+39} {v-17} {u+24} {v+38} C{u+17} {v+74} {x+26} {y-35} {x+48} {y+31} "
           f"Q{x} {y+80} {x-40} {y+41} Z", fill=INK)
    face = place(g, (u+13, v-10), 4*rock + 7*accent - 19*free + 22*hush)
    face.path("M-15 13 L7 -20 L20 -19 L1 17 Z", fill=INK)
    face.path("M-11 -39 Q-8 -55 24 -67 L56 -53 L58 -46 L63 -41 L58 -39 L59 -35 "
              "L56 -34 Q58 -26 50 -26 L33 -25 C19 -14 -17 -18 -11 -39 Z", fill=INK)
    face.path("M-65 -105 Q33 -83 81 -40 Q27 -55 -65 -105 Z", fill=INK)

    pivot = (376, SOLE)
    lean = -4.3 + 1.5*rock - 1.3*accent + 4.4*free - 2*wind
    i = (f - FIRST_NOTE) // BEAT
    stops = lambda j: WALK[(j//4) % len(WALK)][j % 4]
    k = min(1, max(0, (beat - 10)/4))
    stop = ((1-k)*stops(i) + k*stops(i+1))*live + .4*hush
    neck = -554 + 65*stop*(1-free)
    wrist = point(pivot, (34, neck+11), lean)
    elbow = (wrist[0] - 13, v + 16 - 20*free)
    limb(g, (u+6, v+3), elbow, 15, 10, -3)
    limb(g, elbow, wrist, 10, 6, -6)
    instrument = place(g, pivot, lean)
    pull = max(0, 1 - (BEAT-beat)/4)*10 if beat else 12
    if beat in (1, 2, 3, 4):
        pull = (-7, 5, -3, 1)[beat-1]
    bass_body(instrument, turn*math.tau, pull * (1-free) * live)
    stop_hand = place(instrument, (0, neck))
    stop_hand.path("M37 19 L26 14 Q17 9 10 -4 L4 -21 Q22 -25 27 -8 L40 11 Z", fill=INK)
    for j, length in enumerate((20, 23, 21, 16)):
        finger = place(stop_hand, (0, j*7-17))
        finger.path(f"M23 -1 Q4 -13 {-length} 2 Q{-length-2} 6 {-length+3} 6 "
                    "Q3 -5 24 6 Z", fill=INK)

    # The fingertip meets the string just before release. On the flourish
    # the whole arm clears the moving bridge and returns for the catch.
    pluck = live * pulse(f, phase=FIRST_NOTE, attack=1.5, release=9)
    reach = live * max(0, pull)
    wrist = point(pivot, (-46 - reach - 33*pluck - 87*free - 41*hush,
                          -352 + 22*pluck - 88*free + 42*hush), lean)
    elbow = (u - 8 - 18*free, v + 117 - 40*free)
    limb(g, (u-8, v+9), elbow, 20, 11, -8)
    limb(g, elbow, wrist, 11, 6, -4)
    g.circle(at=elbow, r=10, fill=INK)
    hand = place(g, wrist, lean + 16*pluck - 44*free + 19*hush)
    hand.path("M-7 -7 Q7 -7 25 1 L34 10 L23 16 L8 10 L-6 5 Z", fill=INK)
    for j, length in enumerate((0, 4, 4, 0)):
        finger = place(hand, (26-5*j, 3+2*j))
        finger.path(f"M-5 0 Q11 1 {21-3*j} {20+length} Q{21-3*j} {24+length} {18-3*j} {22+length} "
                    f"Q8 9 -5 6 Z", fill=INK)


# The channel is the light source. The room keeps its cut when the channel changes.
CHANNEL_LIGHT = {
    "BLUE": (NIGHT, SKY), "ROSE": ("#581438FF", "#FA79AAFF"),
    "GREEN": ("#053D28FF", "#A7E389FF"), "AMBER": ("#843518FF", "#FFBE55FF"),
    "STATIC": ("#39384AFF", "#E6E5EAFF"), "RED": ("#7D0910FF", "#FF4439FF"),
    "TEAL": ("#005145FF", "#51D8C3FF"),
}


def tv(g, f):
    channel = next(name for start, name in reversed(CHANNELS) if f >= start)
    room, beam = CHANNEL_LIGHT[channel]
    k = max((click for click in CLICKS if click <= f), default=-100)
    flick = f-k
    if flick in (0, 2):
        beam = mix(beam, "#FFFFFFFF", .38 if flick == 0 else .14)
    g.path("M-30 -30 H542 V900 H-30 Z", fill=room)
    spill = edge([(-20, 139), (415, 486), (416, 709), (142, 867), (-20, 873)], 9, f)
    pigment.lay(g, pigment.CARBON, (-30, -30, 542, 900), opacity=.29, turn=1)
    g.path(spill, fill=beam)
    pigment.lay(g, pigment.BLUE, (-30, 120, 435, 885), opacity=.22, mask=spill)
    g.path(edge([(406, 484), (546, 478), (546, 714), (409, 710)], 11, f, 1.35), fill=INK)
    g.path("M430 708 L446 708 L428 854 L424 854 Z M483 708 L500 708 L510 854 L506 854 Z", fill=INK)
    for x, y in ((429, 376), (481, 366)):
        g.polygon([(449, 489), (459, 488), (x+2, y), (x-2, y)], fill=INK)
        g.circle(at=(x, y), r=6, fill=INK)
    # High-backed chair with a low rolled arm.
    velvet = mix(room, "#101030FF", .72)
    chair = "M-18 475 C-8 437 52 443 62 483 L99 647 L212 648 L192 787 L-23 787 Z"
    g.path(chair, fill=velvet)
    pigment.lay(g, pigment.INDIGO, (-40,405,240,810), opacity=.42, mask=chair, turn=1)
    g.path("M36 773 L51 773 L26 854 L22 854 Z M157 772 L170 772 L187 854 L182 854 Z", fill=INK)
    wake = CUT["tv"] + 2
    breath = 4*math.sin(math.tau*f/44)
    bump = 0 if f < wake else math.exp(-(f-wake)/5)
    kick = math.exp(-flick/3)
    # Two different knee angles, both feet planted. The forward foot taps.
    g.path("M94 600 Q180 589 254 612 Q281 620 293 663 L355 800 L306 817 "
           "L239 694 L117 665 Z", fill=INK)
    g.path("M311 806 L345 795 L366 821 Q425 832 415 853 L318 853 L318 845 L306 847 Z", fill=INK)
    g.path("M77 575 Q167 578 241 612 Q274 629 266 677 L252 809 L204 809 "
           "L212 677 L91 673 Q45 664 77 575 Z", fill=INK)
    shoe = place(g, (212, SOLE), -11*kick - 15*bump)
    shoe.path("M-7 0 L-7 -51 L32 -50 L47 -27 Q92 -15 79 -1 L23 0 L23 -6 L17 0 Z", fill=INK)

    lean = Chan(-41).keys([(wake-1, -41), (wake+3, 9, "out"), (wake+9, -19),
                          (CLICKS[0]-2, 4), (CLICKS[0]+7, -6), (CLICKS[3]-1, 7),
                          (CLICKS[3]+8, -11), (CLICKS[-3], 5), (CUT["thumb"], 9)]).at(f)
    nod = Chan(25).keys([(wake-1, 25), (wake+3, -23, "out"), (wake+10, -8),
                        (CLICKS[0]-3, 0), (CLICKS[3]-1, 13), (CLICKS[3]+5, -8),
                        (CLICKS[-4], 9), (CUT["thumb"], 0)]).at(f)
    u = 148 + lean + 8*kick
    v = 456 - breath - 27*bump + 3*kick
    g.path(f"M28 615 C8 549 {u-75} {v+8} {u-10} {v-11} Q{u+24} {v-12} {u+37} {v+36} "
           f"L{u+78} 588 Q246 643 231 653 L86 670 Q28 662 28 615 Z", fill=INK)
    head = place(g, (u, v+9), nod - 6*kick)
    head.path("M-21 16 L-5 -23 Q-20 -25 -14 -40 L-9 -39 "
              "C4 -84 65 -79 70 -42 L82 -28 L74 -27 L76 -20 L71 -19 L74 -14 "
              "L70 -11 Q73 1 59 3 L31 -1 L21 19 Z", fill=INK)

    # Throw the remote up at the crash, drop back, then aim for the screen.
    hand = Chan((222, 564)).keys([(wake-1, (222, 564)), (wake+3, (266, 463), "out"),
                                (wake+9, (249, 559)), (CLICKS[0]-9, (243, 566)),
                                (CLICKS[0]-2, (289, 522), "io", -.24),
                                (CLICKS[0]+2, (286, 527)), (CUT["thumb"]-5, (286, 527)),
                                (CUT["thumb"], (302, 510), "io")]).at(f)
    wrist = (hand[0] + 7*kick, hand[1] - 8*kick)
    elbow = (u+48, min(611, 585+(.55*(wrist[1]-524))))
    limb(g, (u-4, v+48), elbow, 33, 23, -9)
    limb(g, elbow, wrist, 23, 13, 4)
    angle = Chan(11).keys([(wake-1, 11), (wake+3, -33), (wake+9, 16),
                           (CLICKS[0]-2, 0)]).at(f) - 10*kick
    grip = place(g, wrist, angle)
    grip.path("M-7 13 L-8 -9 L11 -19 L36 -14 L34 -7 Q61 -5 81 -8 L80 7 Q58 5 43 6 "
              "Q55 11 45 15 Q41 19 36 17 Q33 24 26 20 Q19 26 8 17 Z", fill=INK)
    thumb = place(grip, (17, -13), -11 + 19*kick)
    thumb.path("M-4 3 L-3 -7 L17 -6 L43 2 Q42 8 31 6 L12 3 Z", fill=INK)

    # The chair arm occludes the hip. The near hand hangs over the roll.
    g.path("M-8 642 C-10 597 20 589 48 591 C104 596 161 599 182 616 "
           "Q211 649 186 779 Q101 798 -18 781 Z", fill=velvet)
    g.path("M44 592 Q127 598 163 611 Q202 626 199 680 "
           "Q198 633 160 616 Q127 604 44 592 Z", fill=beam)
    wrist = (165-18*bump, 637-37*bump+breath*.4)
    limb(g, (u-52, v+62), (47, 610-17*bump), 28, 21, -6)
    g.circle(at=(47, 610-17*bump), r=21, fill=INK)
    limb(g, (47, 610-17*bump), wrist, 21, 14, 2)
    rest = place(g, wrist, -8*bump)
    rest.path("M-20 -13 Q7 -16 16 3 L21 25 Q16 32 6 24 L-9 21 L-19 7 Z", fill=INK)
    rest.circle(at=(6,16), r=15, fill=INK)
    for j, length in enumerate((51, 57, 54, 47)):
        finger = place(rest, (-11+j*10, 1))
        finger.path(f"M-5 9 Q3 33 -2 {length} Q0 {length+5} 4 {length} "
                    "Q11 36 5 11 Z", fill=INK)


def high_heel(foot):
    # Same shoe as the full figure. Move the leg about the ankle while the
    # toe is the pivot of the outer group, so the sole cannot slip.
    ankle = place(foot, (-416, -296), sx=8, sy=8)
    stiletto(ankle)
    shin = ankle.group(at=(0, 0), pivot=(0, 0))
    shin.path("M-9 3 Q-8 -73 47 -178 L79 -178 Q30 -94 8 1 Z", fill=INK)
    return shin


def drawings(parent, draw, start, stop):
    """A full-screen insert, one drawing per source frame."""
    for f in range(start, stop):
        layer = parent.group()
        draw(layer, f)
        layer.opacity.hold([(0, 0), (f, 1), (f+1, 0)], fill="freeze")
