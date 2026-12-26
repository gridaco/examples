"""The Blue Room horn line. Draw in quarter notes, anchored at the player's feet."""

import math

import pigment
from cutouts import limb, place, point
from drawing import paint
from rig import Chan

SUIT = "#100B19FF"
BACK = "#221023FF"
RUSSET = "#913320FF"
HONEY = "#FFAE24FF"
GLINT = "#FFF2A3FF"


# The brass snaps up, the reed replies lower. Each row places the pelvis,
# the compression of the knees, the leading shoulder and the horn angle.
# Keep the bell moving through the breath after the last stab.
BRASS = Chan((0, 0, 0, 0)).keys([
    (0, (-18, 0, -43, -14)), (.9, (0, 18, -9, 4)), (1.67, (-8, 5, -20, -9)),
    (2.7, (6, 21, 19, 10)), (3.22, (13, 32, 28, 15)),
    (4, (-16, 0, -34, -18)), (5.5, (-7, 7, -13, -4)),
    (6.67, (9, 30, 28, 14)), (7.25, (13, 33, 34, 16)),
    (8, (-7, 0, -24, -12)), (9, (-1, 11, -5, 0)), (10, (-9, 1, -23, -14)),
    (11.75, (0, 19, 15, 5)), (13.67, (13, 32, 30, 14)),
    (14.25, (10, 34, 26, 19)), (15, (-7, 3, -20, -12)),
    (16, (-16, 0, -35, -18)), (17.4, (-2, 9, -16, -4)),
    (18, (-12, 2, -40, -14)), (19.4, (9, 21, 9, 12)),
    (20, (3, 8, 3, -4)), (21.35, (12, 30, 24, 15)),
    (22, (5, 9, -7, -8)), (23.25, (14, 25, 30, 12)),
    (24, (-24, 0, -48, -18)), (25.6, (-16, 5, -22, -12)),
    (26.66, (5, 24, 13, 4)), (27.2, (13, 35, 33, 17)),
    (28, (-16, 5, -36, -14)), (29.4, (7, 24, 14, 8)),
    (30, (-10, 3, -29, -13)), (31.3, (11, 22, 13, 9)),
    (32, (-18, 0, -43, -14)),
])
REED = Chan((0, 0, 0, 0)).keys([
    (0, (0, 19, -12, -8)), (1.7, (19, 34, 20, 4)), (2.67, (2, 9, 9, -10)),
    (4, (-20, 0, -30, -18)), (5.25, (-7, 13, -17, -11)),
    (6, (13, 36, 19, 4)), (7.67, (19, 33, 25, 6)), (8.67, (0, 19, -22, -6)),
    (9.6, (-4, 6, -40, -14)), (11, (-8, 0, -49, -23)),
    (12, (13, 28, 19, 6)), (13, (-6, 12, -8, -10)),
    (14, (-15, 0, -41, -18)), (15.4, (2, 14, -4, -9)),
    (16.67, (22, 39, 23, 5)), (18, (-11, 24, 8, -6)),
    (19, (-20, 4, -46, -15)), (20.67, (-7, 0, -49, -22)),
    (22, (16, 29, 24, 6)), (22.67, (9, 17, 4, -2)),
    (24, (-8, 5, -35, -16)), (25.5, (5, 28, 16, 5)),
    (26.67, (14, 33, 25, 6)), (27.5, (8, 27, 9, -1)),
    (28, (-12, 4, -27, -16)), (29.33, (14, 32, 19, 5)),
    (30, (-8, 0, -35, -18)), (31.33, (8, 30, 15, 5)),
    (32, (0, 19, -12, -8)),
])


def _attack(beat, accents):
    """Two quick exposures on the attack, then let the air out."""
    u = min(abs(beat-at) / (.26 if beat < at else .62) for at in accents)
    return max(0, 1-u*u)**2


def _sleeve(g, shoulder, elbow, wrist, width, color):
    limb(g, shoulder, elbow, width, width*.57, 4, color)
    limb(g, elbow, wrist, width*.60, 12, -5, color)
    g.circle(at=elbow, r=width*.58, fill=color)
    a = math.degrees(math.atan2(wrist[1]-elbow[1], wrist[0]-elbow[0]))
    cuff = place(g, wrist, a)
    cuff.path("M-8 -13 L5 -11 L6 11 L-7 13 Z", fill="#F57E48FF" if color == SUIT else "#7D2331FF")


def _trousers(g, hip, knee, foot, width, color):
    x, y = hip
    k, h = knee
    a = width
    b = width*.62
    # Draw a long unbroken crease, all the way from the belt to the ankle.
    g.path(f"M{x-a} {y} Q{x-a+1} {y+52} {k-b} {h} "
           f"L{foot-18} -22 L{foot+15} -20 Q{k+b} {h+33} {k+b} {h-5} "
           f"L{x+a} {y-6} Z", fill=color)
    shoe = place(g, (foot, 0))
    shoe.path("M-16 -32 Q4 -45 16 -31 C19 -13 53 -18 56 -2 L3 0 L-8 -6 L-10 0 L-22 0 Z",
              fill=SUIT)
    shoe.path("M17 -16 Q27 -11 40 -12 L30 -10 Z", fill="#B34635FF")


def _bell(g, yaw):
    """The bell opens out a little as the instrument swings towards us."""
    b = place(g, (0, 0), -2, yaw, 1)
    b.path("M-22 -9 C-21 -78 22 -78 22 -1 C22 76 -22 71 -22 -9 Z", fill="#FFDA53FF")
    b.path("M-17 -12 C-13 -75 18 -70 16 0 C16 66 -18 62 -17 -12 Z",
           fill=paint.linear((0, -50), (0, 42), [(0, RUSSET), (.5, "#3B1024FF"), (1, "#CC511CFF")]))
    b.path("M-14 18 Q-2 64 12 22 Q5 67 -14 18 Z M-3 35 Q1 39 7 30 L4 39 Z", fill="#F48422FF")
    b.path("M-17 -43 Q-1 -80 14 -42 Q1 -66 -17 -43 Z", fill=GLINT)


WRIST = (54, 4)


def _valves(h, beat, forearm):
    """One contact plane per button. Each bent finger follows its own piston."""
    pads = []
    for i, offset in enumerate((0, .67, 2.33)):
        x = 91+18*i
        y = -25+9*_attack((beat+offset) % 4, (0, 1, 1.67, 3, 4))
        pads.append(y)
        h.path(f"M{x-3} {y+2} h6 V-8 h-6 Z", fill=HONEY)
        h.path(f"M{x-6} {y} h12 q2 3 -1 5 h-10 Q{x-8} {y+3} {x-6} {y} Z", fill=GLINT)

    # The little finger rests in the crook beyond the three buttons.
    h.path("M140 -2 L142 -11 Q150 -10 150 -17 Q155 -17 153 -11 "
           "Q151 -7 146 -7 L146 -1 Z", fill=HONEY)
    a, b, c = pads
    # Keep the cuff in the rotating arm frame and the fingertips in
    # the horn frame. Carry some of each stroke into its knuckle.
    def edge(x, y):
        u, v = point(WRIST, (x,y), forearm)
        return f"{u:.3f} {v:.3f}"

    first, middle, third = (.43*(y+25) for y in pads)
    # Three spaces under the knuckles have to survive at the top of
    # the stroke. Work back from the pads to the thumb under the pipe.
    h.path(f"M{edge(-20,-10)} Q{edge(0,-10)} 58 -22 "
           f"Q71 {-42+first} 86 {-40+first} "
           f"Q97 {-49+middle} 107 {-44+middle} "
           f"Q117 {-46+third} 125 {-38+third} "
           f"C134 {-33+third} 139 -23 147 -17 Q151 -13 146 -11 "
           f"C140 -11 136 {-26+third} 126 {-34+third} Q131 {-28+third} 131 {c-3} "
           f"C131 {c+1} 124 {c+1} 123 {c-2} Q120 {-39+third} 108 {-36+middle} "
           f"Q114 {-34+middle} 113 {b-3} C113 {b+1} 106 {b+1} 105 {b-2} "
           f"Q103 {-37+middle} 90 {-33+first} Q95 {-31+first} 95 {a-3} "
           f"C95 {a+1} 88 {a+1} 87 {a-2} Q84 {-34+first} 75 -19 "
           "C69 -9 78 -7 86 -5 Q94 -3 87 2 Q77 5 68 0 "
           f"Q{edge(0,10)} {edge(-20,10)} Z", fill=SUIT)


def _trumpet(h, beat, flare, forearm):
    # Left palm behind the valve casing. The heel of the hand overlaps
    # the wrist and the four fingers turn around the bell side.
    h.path("M98 68 C97 57 97 44 101 31 Q113 17 126 29 "
           "Q133 34 136 46 Q137 60 113 75 Z", fill=BACK)
    # Open loop of the tuning slide. The far hand passes behind the tubing.
    h.path("M0 -6 L20 -3 H160 C213 -3 210 53 173 54 H84 Q47 53 63 19 L72 22 "
           "Q59 45 86 44 L168 43 C198 43 202 7 158 7 L22 6 L0 7 Z", fill=HONEY)
    h.path("M-3 -8 H10 L24 1 L9 9 H-3 Z M7 -3 L10 -4 V5 L7 5 Z", fill="#FFE775FF")
    h.path("M98 44 L173 44 Q193 44 191 25 Q199 47 171 48 Z", fill=GLINT)
    for i in range(3):
        j = 91+18*i
        h.path(f"M{j-6} -10 L{j+6} -11 L{j+7} 64 L{j-7} 65 Z", fill="#DA6620FF")
        h.path(f"M{j-5} -8 h6 V62 h-5 Z", fill=HONEY)
    flare_shape = ("M63 18 L158 20 C204 20 243 3 259 -34 "
                   "Q243 17 261 79 C230 38 203 31 155 31 L59 31 Z")
    h.path(flare_shape, fill=HONEY)
    pigment.lay(h, pigment.OCHRE, (43, -40, 269, 86), mask=flare_shape, opacity=.55)
    h.path("M65 21 L151 22 C219 21 222 10 250 -15 Q231 22 150 25 L63 24 Z "
           "M215 18 Q237 11 244 1 Q227 19 215 18 Z", fill=GLINT)
    h.path("M133 31 Q216 23 257 66 L261 79 Q226 27 133 31 Z", fill="#D55722FF")
    _bell(place(h, (259, 22)), .62 + .24*flare)
    # Wrap the casing, leaving a narrow glint between the pads.
    h.path("M140 44 C139 35 128 29 110 32 Q102 34 105 37 "
           "Q106 39 114 38 Q120 37 127 41 C116 39 94 39 92 45 "
           "Q91 49 99 48 Q115 46 125 50 Q97 48 94 55 "
           "Q93 59 100 58 Q115 55 121 58 Q105 59 105 64 "
           "C105 69 118 68 125 65 Q139 60 140 44 Z", fill=SUIT)
    _valves(h, beat, forearm)


def _linen(g, shoulder, elbow, wrist, *, near):
    """Cut the whole jacket sleeve in the forearm's frame."""
    cloth = "#FFEAC2FF" if near else "#B8583EFF"
    fold = "#D9804AFF" if near else "#73333DFF"
    length = math.dist(elbow, wrist)
    angle = math.degrees(math.atan2(wrist[1]-elbow[1], wrist[0]-elbow[0]))
    arm = place(g, elbow, angle)
    x,y = point((0,0), (shoulder[0]-elbow[0], shoulder[1]-elbow[1]), -angle)
    cuff = length - (21 if near else 14)
    if not near:
        arm.path(f"M{cuff-4} -10 Q{length} -9 {length+6} -7 "
                 f"L{length+7} 7 Q{length} 8 {cuff-3} 10 Z", fill=BACK)
    # One unbroken contour from the rounded shoulder through the elbow.
    # Carry the inside crease along the upper arm as the bell tips up.
    crease = 22 - 18*x/y
    sleeve = (f"M{x-22} {y-5} C{x-14} {y-33} {x+31} {y-15} {x+22} {y+10} "
              f"Q{x*.58+22} {y*.57} {crease} -17 "
              f"Q{cuff*.64} -19 {cuff} -13 L{cuff+2} 13 "
              f"Q{cuff*.46} 16 0 19 Q-20 21 -20 -2 "
              f"Q{x*.5-24} {y*.48} {x-22} {y-5} Z")
    arm.path(sleeve, fill=cloth)
    arm.path(f"M-5 18 Q{cuff*.45} 14 {cuff+1} 7 L{cuff+2} 13 "
             f"Q{cuff*.46} 16 0 19 Z", fill=fold)
    if near:
        arm.path(f"M{cuff-3} -13 L{cuff+5} -12 L{cuff+6} 11 L{cuff-1} 12 Z",
                 fill="#FFF8E0FF")
        arm.path(f"M{crease} -17 Q{crease-8} -17 {crease-25} -7 "
                 f"Q{crease-14} -10 {crease} -17 Z", fill="#D57948AE")


def trumpet(g, beat):
    """The player in the ivory dinner jacket. Return the bell centre for the camera."""
    t = beat % 32
    drift, dip, sway, pitch = BRASS.at(t)
    breath = _attack(t, (0, 1.67, 4, 4.67, 8, 10, 15, 16, 18, 20, 22, 24, 24.67, 28, 30, 32))
    bounce = 4 * math.sin(math.pi*beat)
    x, y = -24+drift, -331+dip*.73+bounce
    u, v = -10+sway, -523+dip+bounce-5*breath
    elbow = (u+108, v+80+pitch*1.32)
    mouth = (u+58, v-54)
    angle = pitch-3*breath
    _trousers(g, (x+10,y), (69+drift*.7+dip, -187+dip*.4), 84, 43, BACK)
    _trousers(g, (x-18,y), (-52+drift+dip, -165+dip*.45), -121, 41, SUIT)
    _linen(g, (u+9,v), elbow, point(mouth,(108,66),angle), near=False)
    limb(g, (u-3,v), point(mouth,(-43,8),angle), 15, 14, -3, SUIT)
    # The vent swings a fraction behind the hips. A long charcoal lapel
    # runs down the lit side from the neck to the one fastening.
    vent = x-79 + .25*(BRASS.at((t-.28) % 32)[2] - sway)
    coat = (f"M{u-51} {v-13} L{u-10} {v-26} L{u+35} {v-2} "
            f"Q{u+44} {v+31} {x+44} {y-63} L{x+61} {y+9} "
            f"Q{x+14} {y+26} {vent} {y+18} L{x-48} {y-41} Z")
    g.path(coat, fill="#FAD8ACFF")
    pigment.lay(g, pigment.CREAM, (x-145, v-36, u+153, y+40), opacity=.62, mask=coat, turn=1)
    g.path(f"M{u-51} {v-13} Q{u-43} {v+59} {x-26} {y-55} L{x-39} {y-32} "
           f"L{x-22} {y-45} L{vent} {y+18} L{x-48} {y-41} Z", fill="#C36147FF")
    g.path(f"M{u-13} {v-27} L{u+17} {v-16} L{x+34} {y-67} L{u-12} {v+8} "
           f"L{u-1} {v+6} Z", fill=SUIT)
    g.circle(at=(x+32, y-60), r=4, fill=SUIT)
    h = place(g, mouth, angle)
    # A knife-edge nose and chin, with a high swept wave over the brow.
    h.path("M1 -6 L-5 -9 L6 -13 L-9 -31 L-12 -50 "
           "C19 -48 26 -78 13 -84 Q16 -72 -9 -78 Q-60 -92 -77 -41 "
           "L-83 -48 Q-80 -22 -63 -16 L-69 -15 L-55 1 L-18 20 L-8 19 "
           "L-7 8 L1 6 Z", fill=SUIT)
    h.path("M-69 -53 Q-56 -87 -9 -78 Q-39 -77 -48 -71 L-38 -72 Z", fill="#B8482CFF")
    wrist = point(mouth, WRIST, angle)
    near_elbow = (u+39+dip*.6, v+100+pitch*1.35)
    forearm = math.degrees(math.atan2(wrist[1]-near_elbow[1], wrist[0]-near_elbow[0]))
    _trumpet(h, beat, (35-sway)/82, forearm-angle)
    _linen(g, (u-24,v+12), near_elbow, wrist, near=True)
    return point(mouth, (259,22), angle)


def tenor_body(h):
    # A single breath of gold from the beak down to the bow and up the bell.
    crook = ("M4 -6 Q19 -12 40 0 C66 17 89 -2 72 58 L60 53 "
             "C76 5 47 29 33 11 Q17 0 5 5 Z")
    h.path(crook, fill=HONEY)
    h.path("M12 -6 C49 -11 57 21 73 6 C60 26 45 -3 12 -6 Z", fill=GLINT)
    h.path("M-6 -4 L27 -12 L33 9 L3 6 Z", fill=SUIT)
    h.path("M29 -9 L36 8 L32 10 L25 -8 Z", fill=GLINT)
    body = ("M58 46 L74 50 Q47 207 47 254 C46 292 78 284 92 238 "
            "C104 200 126 152 110 122 L206 172 C156 183 150 224 130 268 "
            "C95 355 -12 334 3 261 Q26 153 58 46 Z")
    h.path(body, fill=paint.linear((125,125), (25,308),
                                  [(0, "#FFF184FF"), (.42, HONEY), (1, "#E75718FF")]))
    pigment.lay(h, pigment.OCHRE, (-10, 40, 215, 333), opacity=.55, mask=body)
    h.path("M19 264 C24 208 51 113 61 64 Q40 212 19 264 Z "
           "M44 281 Q89 308 109 211 Q86 318 44 281 Z "
           "M97 267 C114 239 118 177 156 155 Q134 171 130 206 L126 198 Q117 248 97 267 Z",
           fill=GLINT)
    h.path("M18 301 Q56 326 91 295 Q63 325 34 314 Z M123 263 Q157 177 181 165 "
           "Q149 174 136 226 Z M36 242 L65 67 L38 211 Z", fill="#B93721FF")
    h.path("M55 46 L77 48 L76 54 L53 53 Z M3 237 L53 241 L53 247 L2 244 Z", fill=RUSSET)


def _tenor(h, beat, flare):
    tenor_body(h)
    _bell(place(h, (158,146), -62), .79 + .17*flare)
    # The keywork rises in two banks. The pearl touches move under the pads.
    for i, (x, y) in enumerate(((57,86), (55,100), (52,114), (45,167), (42,181), (39,195))):
        note = _attack((beat + i*.63) % 4, (0, .66, 1.66, 2, 3, 4))
        key = place(h, (x-5+note*4, y), 12)
        key.path("M-12 -2 L13 -3 L10 3 L-11 2 Z", fill=RUSSET)
        key.ellipse(at=(1,0), rx=7, ry=6, fill=GLINT)
        k = 1 if i < 3 else -1
        finger = place(key, (0, 0), 0, k)
        finger.path("M-3 -1 Q6 -12 25 -7 L33 -1 L23 2 Q8 -3 0 3 Q-6 3 -3 -1 Z", fill=SUIT)
    h.path("M76 80 Q88 81 87 89 L92 111 Q87 125 68 117 L66 105 Z "
           "M14 159 Q7 170 5 171 L-12 172 L-12 190 Q3 188 11 196 L20 198 Z", fill=SUIT)
    h.path("M12 193 Q29 207 28 213 Q21 216 3 195 Z", fill=SUIT)


def sax(g, beat, *, bend=0):
    """The player in a bow tie. Return the centre of the bell for the camera."""
    t = beat % 32
    drift, dip, sway, pitch = REED.at(t)
    breath = _attack(t, (0, 2.67, 4, 6, 8.67, 11, 13, 14, 16.67, 19, 20.67, 24, 28, 30, 32))
    pulse = 6*math.sin(math.pi*(beat-.3))
    x, y = -34+drift, -290+dip*.71+pulse
    u, v = 14+sway, -498+dip+pulse-6*breath
    # Keep the weight over the front knee as the close-up cuts wide.
    # The bell, fingers, wrists and strap share the same foreshortening.
    x, y = x-12*bend, y+33*bend
    u, v = u*(1-bend)+81*bend, v*(1-bend)-400*bend
    mouth = u+74+34*bend, v-52+48*bend
    angle = (pitch-3*breath)*(1-bend) + 13*bend
    chin = angle*.68 + 29*bend
    sx, sy = 1-.088*bend, 1-.145*bend

    def key(a, b):
        return point(mouth, (sx*a, sy*b), angle)

    _trousers(g, (x+30,y), (72+dip, -159+dip*.5), 88, 61, BACK)
    _trousers(g, (x-30,y), (x+dip, -157+dip*.45), -122, 63, SUIT)
    _sleeve(g, (u+13,v+14), (u+115+16*bend, v+98+pitch+35*bend),
            key(83,108), 28, BACK)

    coat = (f"M{u+12} {v-29} Q{u-138} {v-27} {x-95} {y+12} "
            f"L{x-109} {y+39} Q{x+21} {y+72} {x+105} {y+14} "
            f"C{x+117} {y-48} {u+41} {v+108} {u+16} {v-18} Z")
    g.path(coat, fill=SUIT)
    pigment.lay(g, pigment.CARBON, (x-142,v-51,x+157,y+76), opacity=.59, mask=coat, turn=1)
    g.path(f"M{u+12} {v-29} Q{u-138} {v-27} {x-95} {y+12} "
           f"Q{u-131} {v-21} {u+12} {v-29} Z "
           f"M{x-85} {y+40} Q{x+2} {y+63} {x+86} {y+15} Q{x+3} {y+55} {x-85} {y+40} Z",
           fill="#BA4631FF")
    limb(g, (u-7, v+2), point(mouth,(-43,5),angle+(chin-angle)*bend), 26, 24, 3, SUIT)
    tie = place(g, (u+23,v-3), angle*.3+19*bend)
    tie.path("M-2 0 L-15 -11 L-18 9 L0 4 L15 11 L14 -7 Z", fill="#EE4C32FF")
    # Strap passes behind both hands. Its pin swings with the instrument.
    limb(g, (u+25,v-12), key(47,141), 4, 3, -2, BACK)
    h = place(g, mouth, chin)
    h.path("M3 6 L-5 8 Q-5 24 -18 25 Q-64 25 -83 -20 C-97 -61 -57 -84 -20 -66 "
           "Q-3 -58 -5 -34 L6 -20 L-2 -17 L-1 -9 L3 -5 Z", fill=SUIT)
    h.path("M-80 -45 Q-63 -80 -23 -65 Q-53 -74 -80 -45 Z", fill="#CC5436FF")
    _tenor(place(g, mouth, angle, sx, sy), beat, (25-sway)/74 + 3.5*bend)
    wrist = key(-9,182)
    _sleeve(g, (u-20,v+20), (u-37+dip*.87,v+131+pitch+6*bend), wrist, 35, SUIT)
    return key(158,146)
