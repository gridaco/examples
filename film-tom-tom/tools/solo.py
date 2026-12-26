"""A six-bar break for the woman under the pendant lamp.

Quarter notes are continuous. The weight changes on the beat, the heels
pick up on the offbeat and the hem keeps swinging after the turn.
"""

import math

import pigment
from common import INK
from cutouts import place, point, stiletto
from rig import Chan
from transitions import ease


# Waist, inclination of the spine from upright, angle of the chin.
BODY = Chan(0).keys([
    (0, (0, -427, 21, 0)), (1, (9, -430, 22, -3)),
    (1.68, (18, -409, 16, -16)), (2, (-28, -438, 26, 14), "out"),
    (2.5, (-68, -421, 21, 6)), (3.36, (-106, -383, -4, -5)),
    (4, (-47, -444, -15, 18), "out"), (4.68, (26, -423, -23, 25)),
    (5.5, (56, -401, -8, 3)), (6, (41, -430, 26, -11), "out"),
    # Hear the knock, lift the chin, then let the gaze follow the swinging shade.
    (7, (12, -423, 12, -4)), (7.48, (9, -426, 15, 16), "out"),
    (8, (12, -427, 17, 17)), (8.43, (24, -423, 24, 9)),
    (9.6, (6, -430, 18, 0)), (10, (1, -424, 16, -9)),
    (10.75, (15, -417, 12, -16)), (11.2, (44, -398, 9, -11)),
    (12, (104, -439, -5, 15), "out"),
    (12.6, (71, -428, 13, 25)), (13.4, (35, -392, 24, -7)),
    (14, (12, -375, -12, -15)), (14.7, (-9, -429, -11, 1), "out"),
    (15.4, (-30, -443, 4, 9)), (16, (-50, -433, 14, 5)),
    (16.45, (-84, -393, 0, -23)), (17, (-124, -415, -24, 2), "out"),
    (17.9, (-98, -431, -14, 16)), (18.6, (-56, -397, 8, 0)),
    (19, (-41, -444, 28, 15), "out"), (19.6, (-18, -426, 33, 20)),
    (20, (26, -383, 9, -23), "in"), (20.5, (53, -412, -14, -13)),
    (21.4, (43, -436, -9, 7)), (22, (11, -431, 9, 2)),
    (22.85, (-8, -405, 5, -14)), (23.35, (6, -443, 13, 19), "out"),
    (24, (24, -427, 20, 13)),
])

# Ankle position on the boards, lift of the toe, heel pitch. Each free
# foot passes the other before taking its turn to carry the weight.
LEFT = Chan(0).keys([
    (0, (-86, 0, 0)), (2.8, (-86, 0, 0)), (3.2, (-156, 19, 8)),
    (3.55, (-188, 0, 0)), (4.75, (-188, 0, 0)),
    (5.5, (-29, 48, 23)), (6, (-54, 0, 0), "in"),
    (10.35, (-54, 0, 0)), (10.71, (-34, 19, 13)),
    (11.1, (9, 0, 0)), (12.77, (9, 0, 0)), (13.5, (-31, 16, 9)),
    (14, (-37, 0, 0)), (16.2, (-37, 0, 0)),
    (16.62, (-158, 24, 16)), (17, (-202, 0, 0), "in"),
    (18.35, (-202, 0, 0)), (18.82, (-70, 29, 17)), (19.06, (-52, 0, 0)),
    (20.38, (-52, 0, 0)), (21.16, (-137, 27, -4)), (21.72, (-119, 0, 0)),
])
RIGHT = Chan(0).keys([
    (0, (77, 0, 0)), (1.6, (77, 0, 0)), (2.4, (5, 58, 31)),
    (2.8, (-45, 0, 0)), (3.65, (-45, 0, 0)), (4.1, (107, 22, 18)),
    (4.59, (157, 0, 0)), (6, (157, 0, 0)), (6.48, (43, 26, 18)),
    (7, (91, 0, 0)), (9, (91, 0, 0)),
    (11.37, (91, 0, 0)), (11.69, (182, 29, 8)), (12, (167, 0, 0)),
    (14, (167, 0, 0)), (14.68, (-1, 64, 19)),
    (15.26, (-128, 97, 30)), (15.9, (-34, 45, 19)), (16.3, (63, 0, 0)),
    (17.38, (63, 0, 0)), (17.93, (-31, 28, 11)), (18.35, (3, 0, 0)),
    (18.61, (3, 0, 0)), (18.95, (148, 70, 12)), (19.28, (196, 107, 28)),
    (19.66, (98, 26, 24)), (20, (87, 0, 0)), (22.43, (87, 0, 0)),
    (23.26, (142, 15, 19)), (23.8, (150, 0, 0)),
])

# Upper arm, forearm and hand angles from the outward horizontal.
# Let the two hands answer each other instead of tracking the same arc.
LEAD = Chan(0).keys([
    (0, (43, -66, 0)), (1, (41, -68, 0)), (1.68, (59, -57, 12)),
    (2, (35, -63, -26), "out"), (2.8, (11, -37, -42)),
    (3.7, (31, 13, -15)), (4, (24, 16, 23)), (5.2, (52, 54, 40)),
    (6, (65, -60, -72), "out"), (6.6, (45, -73, -60)),
    (7, (73, 18, -33)), (8, (75, 9, -32)),
    (8.6, (50, -27, -9)), (9.43, (41, -64, 3), "out"),
    (10, (40, -62, 0)), (10.48, (45, -51, -4)), (11.2, (49, -45, 4)),
    (12, (-15, -53, -69), "out"), (12.64, (-27, -73, -41)),
    (13.53, (61, -55, -75)), (14, (51, -89, -64)),
    (14.83, (21, -59, -34)), (15.43, (3, -9, 7)),
    (16.24, (20, 11, 1)), (17, (-17, -4, -21), "out"),
    (18, (9, -22, -40)), (18.65, (45, -66, -94)),
    (19, (36, -71, -47)), (20, (47, -7, -24)),
    (21, (39, 17, -12)), (22, (26, -50, 0)),
    (22.85, (47, -31, 4)), (23.35, (6, -42, -22), "out"),
    (24, (19, -56, 0)),
])
ANSWER = Chan(0).keys([
    (0, (28, 137, 155)), (1.65, (31, 136, 149)), (2, (18, 119, 158)),
    (2.76, (33, 133, 162)), (3.7, (7, 44, 66)), (4.5, (-9, 4, 32)),
    (5.5, (-7, -56, -30)), (6.1, (19, -73, -89)),
    (7, (29, 130, 160)), (9.8, (31, 135, 154)),
    (10.6, (37, 113, 131)), (11.3, (41, 79, 95)), (12, (21, 41, 59)),
    (13.5, (36, 99, 136)), (14, (13, 19, 31)),
    (14.81, (-4, 21, 27)), (15.45, (7, -13, 5)),
    (16, (-6, -34, -14)), (17, (3, 37, 57), "out"),
    (17.7, (12, 21, 48)), (18.72, (-8, -34, -69)),
    (19, (-18, -69, -49)), (19.62, (-11, -40, -14)),
    (20, (16, -11, -17), "in"), (20.54, (22, 34, 56)),
    (21.6, (32, 126, 148)), (22, (33, 143, 151)),
    (22.8, (39, 134, 148)), (23.32, (25, 153, 167), "out"),
    (24, (27, 139, 162)),
])


def turn(beat):
    t = max(0, min(1, (beat - 13.63) / 3.18))
    return math.tau * t*t*(3-2*t)


# During the turn the hands arc past each other in depth. Draw the
# foreshortening on the page to keep air between each wrist and the face.
# Positions are measured from the collar. The elbow leads the fingertips.
SWEEP = {
    -1: Chan((0, 0, 0, 0)).keys([
        (13.6, (-80, 108, -130, 20)), (14, (-74, 96, -91, 1)),
        (14.34, (-53, 92, -82, 17)), (14.60, (-26, 84, -73, 32)),
        (14.70, (-24, 80, 0, 61)), (14.82, (53, 62, 103, 18)),
        (15.10, (123, 42, 209, -15)), (15.33, (119, 27, 214, 1)),
        (15.56, (53, 34, 127, 20)), (15.65, (35, 46, 69, 53)),
        (15.77, (-32, 58, -75, 73)), (16.04, (-104, 61, -162, 101)),
        (16.36, (-137, 44, -228, 59)), (16.78, (-139, 0, -235, -15)),
    ]),
    1: Chan((0, 0, 0, 0)).keys([
        (13.6, (116, 77, 136, 174)), (14.06, (134, 41, 231, 73)),
        (14.43, (109, 34, 191, 72)), (14.65, (69, 39, 121, 88)),
        (14.83, (-32, 73, -79, 118)), (15.14, (-115, 42, -209, 50)),
        (15.36, (-137, 35, -237, 18)), (15.62, (-107, 44, -194, 35)),
        (15.85, (-42, 69, -89, 29)), (16.08, (48, 53, 95, 5)),
        (16.36, (106, 21, 191, 28)), (16.78, (133, 21, 226, 71)),
    ]),
}


def xy(p):
    return f"{p.real:.2f} {p.imag:.2f}"


def unit(angle):
    theta = math.radians(angle)
    return complex(math.cos(theta), math.sin(theta))


def arm(beat, side):
    """Draw the entire port de bras, including the hand, in one outline."""
    a, b, angle = (LEAD if side < 0 else ANSWER).at(beat)
    elbow = side*(21 + 116*unit(side*a)) + 18j
    wrist = elbow + side*102*unit(side*b)
    spin = ease((beat-13.56)/.40) * (1-ease((beat-16.4)/.43))
    ex, ey, wx, wy = SWEEP[side].at(beat)
    elbow += (complex(ex,ey)-elbow)*spin
    wrist += (complex(wx,wy)-wrist)*spin

    # On the held pose the hand rests on the hip. Turn the palm into
    # the dress and keep its knuckles fixed just behind the waistline.
    rest = 0
    if side > 0:
        rest = max(1-ease((beat-9.8)/.96), ease((beat-21.1)/.77))
        waist = 126j*unit(BODY.at(beat)[2])
        wrist += (waist + 43 + 13j - wrist)*rest

    # The tangent and normal follow the contours either side of the arm.
    sign = math.copysign(1, elbow.real)
    shoulder = 17*sign + 17j
    upper = elbow-shoulder
    fore = wrist-elbow
    t = upper/abs(upper)
    u = fore/abs(fore)
    n, m = -sign*1j*t, -sign*1j*u
    fold = (n+m)*9.5 / max(.26, 1+(u*t.conjugate()).real)
    if abs(fold) > 21:
        fold *= 21/abs(fold)

    # One long sweep on the inside. Outside, leave a little point at the
    # elbow, then let the forearm swell before it narrows into the wrist.
    def bend(bank):
        length = min(20, .35*abs(upper), .32*abs(fore))
        corner = elbow + bank*fold
        return (corner - length*t, corner, corner + length*u)

    top, crest, out = bend(1)
    bottom, crook, back = bend(-1)
    # Delay the fingers behind the wrist on the pickup. Keep the hand in
    # profile for the held offer and turn it edge-on during the spin.
    reach = min(1, abs(fore)/91)
    hand = u*unit(sign*(angle-b)*(1-.71*spin))
    spread = (.73 + .13*math.sin(beat*1.8) - .19*spin) * (1-.64*rest)
    wrist_axis = (hand+u)/abs(hand+u)
    top_wrist = wrist - sign*5.3j*wrist_axis
    base_wrist = wrist + sign*5.3j*wrist_axis

    def finger(x,y):
        return xy(wrist + hand*complex(x*(.37+.63*reach), -sign*y*spread))

    # The wrist follows the bisector of the forearm and palm. Curve
    # through the thumb, then down a fan of four tapered fingertips.
    return (f"M{xy(3*sign+2j)} C{xy(22*sign-3j)} {xy(top-.27*upper+n*4)} {xy(top)} "
            f"Q{xy(crest)} {xy(out)} C{xy(out+.31*fore+3*m)} "
            f"{xy(top_wrist-10*wrist_axis)} {xy(top_wrist)} "
            f"C{xy(top_wrist+7*wrist_axis)} {finger(17,13)} {finger(22,16)} "
            f"Q{finger(27,18)} {finger(23,12)} Q{finger(17,6)} {finger(22,6)} "
            f"C{finger(33,5)} {finger(44,14)} {finger(50,13)} "
            f"Q{finger(54,12)} {finger(50,10)} L{finger(34,3)} "
            f"C{finger(39,4)} {finger(50,6)} {finger(53,5)} "
            f"Q{finger(58,3)} {finger(52,1)} L{finger(35,-3)} "
            f"Q{finger(50,-2)} {finger(49,-5)} Q{finger(48,-7)} {finger(42,-7)} "
            f"L{finger(31,-8)} Q{finger(44,-10)} {finger(41,-13)} "
            f"C{finger(36,-13)} {finger(17,-8)} {finger(11,-8)} "
            f"Q{xy(base_wrist+6*wrist_axis)} {xy(base_wrist)} "
            f"C{xy(base_wrist-10*wrist_axis)} {xy(back+.22*fore-3*m)} {xy(back)} "
            f"Q{xy(crook)} {xy(bottom)} "
            f"C{xy(bottom-.26*upper-3*n)} {xy(21*sign+37j)} {xy(4*sign+41j)} Z")


def head(g, neck, beat, angle):
    # The chin holds its mark after the shoulders start the turn. The bun
    # passes behind the crown on the first half and in front on the return.
    theta = math.tau * ease((beat - 14.31) / 1.83)
    c, s = math.cos(theta), math.sin(theta)
    q = abs(c)
    collar = place(g, neck)
    chin = unit(angle)
    collar.path(f"M{xy((-10-36j)*chin)} C{xy((-10-17j)*chin)} -4 -3 -15 5 "
                f"Q-6 22 15 6 C7 0 {xy((7-14j)*chin)} {xy((14-40j)*chin)} Z",
                fill=INK)
    h = place(collar, (0,0), angle)
    p = place(h, (0, 0), sx=math.copysign(1, c))
    # A single cut from the chin up the bridge of the nose to the
    # swept-back hair. The nose recedes into the cheek during the turn.
    skull = (f"M{-6*q} -26 C{-26-4*q} -25 -32 -35 -31 -43 "
             f"L{-31-2*q} -46 L-31 -49 L{-31-7*q} -54 "
             f"Q{-32+3*q} -56 {-30+4*q} -60 "
             f"C-12 {-82+9*q} {12+3*q} {-84-2*q} {26+10*q} -78 "
             f"C{41+6*q} -69 29 -30 {-6*q} -26 Z")
    p.path(skull, fill=INK)
    h.path(f"M{18*c} -72 Q{37*c} -77 {48*c} -89 L{56*c} -69 "
           f"Q{33*c} -68 {24*c} -54 Z", fill=INK)
    bun = place(h, (59*c, -84+12*s), -11)
    bun.path("M-27 -1 C-29 -34 23 -37 27 -4 C32 31 -25 37 -27 -1 Z", fill=INK)
    p.path("M-23 -56 Q-8 -72 18 -76 Q-5 -71 -23 -56 Z",
           fill="#FFDEAAB2").transform(opacity=q)


def shoe(g, beat, side, *, lift_off=0, roll=None, painted=False):
    x, y, _, _ = BODY.at(beat)
    a, lift, pitch = (LEFT if side < 0 else RIGHT).at(beat)
    lift += lift_off
    pitch += 15*ease(lift_off/60) if roll is None else roll
    c = math.cos(turn(beat))
    # Roll about the toe. The planted heel can lift without the sole sliding.
    ankle = point((a - 52*c, -lift), (52*c, -37), -pitch*c)
    knee = (x + (a-x)*.53 - c*(18 + lift*.52), y*.55 - lift*.48)
    # From thigh through knee into the calf, down to the narrow instep.
    # Keep the ankle centred on the shoe when viewed end-on.
    hip = complex(x + 33*side*c, y+79)
    k, p = complex(*knee), complex(*ankle)
    a = (k-hip)/abs(k-hip)
    b = (p-k)/abs(p-k)
    mid = (a+b)/abs(a+b)
    calf = p-k
    edge = unit(-pitch*c) * (5+2*abs(c))
    g.path(f"M{xy(hip-22)} C{xy(hip-23+62j)} {xy(k+14j*mid-33*mid)} {xy(k+14j*mid)} "
           f"C{xy(k+15j*mid+24*mid)} {xy(k+.48*calf-18-4*c)} {xy(p-edge+3j)} "
           f"L{xy(p+edge+3j)} C{xy(k+.52*calf+19+5*c)} {xy(k-13j*mid+29*mid)} "
           f"{xy(k-13j*mid)} C{xy(k-13j*mid-28*mid)} {xy(hip+28+56j)} {xy(hip+22)} Z",
           fill=INK)
    foot = place(g, ankle, -pitch*c, -math.copysign(max(.23, abs(c)), c))
    stiletto(foot)
    if painted:
        foot.path("M-18 17 Q-17 7 -9 -3 L-14 15 L-14 34 Z "
                  "M-11 35 L-11 19 Q-6 23 16 34 Q-5 26 -10 24 Z "
                  "M10 10 L31 26 L44 30 L27 28 Z", fill="#7D233DFF")
        foot.path("M-17 15 L-12 6 L-16 19 Z M14 16 L26 25 L24 25 Z",
                  fill="#F19454CF")
        pigment.lay(foot, pigment.CARBON, (-23,-3,56,39), mask=(
            "M-9 -4 Q-22 4 -17 18 L-14 35 L-11 19 L13 36 L49 36 L26 26 L8 -2 Z"),
            opacity=.4)


def dress(g, beat, x, y, lean):
    delay = BODY.at(max(0, beat-.49))[0] - x
    fan = Chan(0).keys([(13.85, 0), (14.75, .46), (15.64, 1),
                        (16.48, .69), (17.1, .45), (17.97, 0)]).at(beat)
    flare = max(LEFT.at(beat)[1], RIGHT.at(beat)[1]) / 120
    angle = turn(beat-.45)
    w = 204 + 123*fan + 37*flare
    offset = .62*delay - 21*math.cos(angle)
    lo, hi = offset-w, offset+w
    sweep = 31*math.cos(angle) + 40*fan*math.sin(angle) - .23*delay
    drop = -y - 98 - 151*fan - flare*(93 - 43*fan)
    left, right = drop+sweep, drop-sweep
    a = place(g, (x, y))
    # Let the same line run from the shoulder blade to the hem. The
    # bodice keeps following her spine while the fabric swings past it.
    axis = unit(lean)
    def bodice(u,v):
        return xy(complex(u,v)*axis)
    shape = (f"M{bodice(0,-126)} C{bodice(-57,-120)} {bodice(-31,-69)} {bodice(-27,-22)} "
             f"Q{bodice(-26,-6)} {bodice(-42,5)} "
             f"C{bodice(-78,31)} {lo*.81} {drop*.43} {lo} {left} "
             f"Q{offset-19} {drop+23+46*fan} {hi} {right} "
             f"C{hi*.91} {drop*.57} {bodice(86,33)} {bodice(42,7)} "
             f"Q{bodice(22,-5)} {bodice(23,-29)} "
             f"C{bodice(24,-94)} {bodice(66,-111)} {bodice(0,-126)} Z")
    a.path(shape, fill=INK)
    pigment.lay(a, pigment.CARBON, (-430, -140, 430, 432), opacity=.42, mask=shape)
    # One sliver of silk catches light as the seam comes round.
    seam = math.sin(angle-.61)
    base = offset + w*.82*seam
    glint = place(a, (0, 0))
    glint.mask().path(shape)
    glint.path(f"M{18*seam} 7 Q{base*.85} {drop*.49} {base} {drop+80} "
               f"L{base+19} {drop+80} Q{base} {drop*.61} {18*seam} 7 Z", fill="#9E364760")
    glint.path(f"M{lo} {left} Q{offset-19} {drop+22+46*fan} {hi} {right} "
               f"Q{offset-19} {drop+13+40*fan} {lo} {left} Z", fill="#CD5D4566")


def dance(g, beat, *, right=True):
    """A silhouette in stage space. The boards run through y=0."""
    x, y, lean, angle = BODY.at(beat)
    neck = point((x, y), (0, -126), lean)
    for side in (1, -1):
        if side < 0 or right:
            shoe(g, beat, side)
    shoulders = place(g, neck)
    for side in (1, -1):
        shoulders.path(arm(beat, side), fill=INK)
    dress(g, beat, x, y, lean)
    head(g, neck, beat, angle)
