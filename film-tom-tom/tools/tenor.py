"""One chorus for the tenor. Draw from the mouthpiece out to the bell.

Cut in on the mouse's look at 530. Come back out on the low pose at 571
so the player blows down towards the mouse. Units match horns.sax.
"""

import math

import bandstand
import horns
import pigment
from cutouts import limb, place, point
from drawing import paint
from horns import SUIT, BACK, GLINT
from rig import Chan
from transitions import ease

START, END, REJOIN = 530, 571, 579

# Ease the horn back to take breath, then fold forward from the hips.
# Each row gives pitch, reach towards the lens, bend and head angle.
ACTION = Chan(0).keys([
    (530, (-17, .07,  0,   -12)),
    (536, (-24, .10, -.13, -18)),
    (550, ( 10, .56, .96,   33)),
    (570, ( 13, .63, 1,     38)),
])

# The six finger pads settle into the sustained note on the way up.
NOTES = (530, 536, 540, 544, 570)
STOPS = ("110100", "111110", "111000", "100000", "100000")

# The wide shot starts on 522 on the bandstand clock. Carry the breath
# across the cut and straighten once as the mouse turns away.
RELEASE = Chan(1).keys([(522, 1), (531, .97), (541, 0)])


def answer(g, f):
    bandstand.play(g, f, bend=RELEASE.at(f), reply=True)


def light(g, breath, push):
    """A fixed lamp behind the player. Let its colour build with the note."""
    g.path("M-4 -4 H1925 V1085 H-4 Z", fill="#150D29FF")
    wall = place(g, (962, 590), 0, 1+.018*push, 1+.018*push)
    wall.path("M-1130 -805 H1197 L1275 868 H-1130 Z", fill=paint.linear(
        (-1087, 0), (880, 0), [(0, "#390D2AFF"), (.57, "#160F27FF"), (1, "#28142EFF")]))
    pigment.lay(wall, pigment.INDIGO, (-1210,-826,1286,870), opacity=.34)
    light = place(wall, (98, 3), -3, .91, 1.04)
    shape = ("M-1113 2 C-1126 -716 -629 -1159 63 -1152 "
             "C705 -1145 1115 -671 1099 2 C1085 711 663 1150 -62 1133 "
             "C-779 1111 -1103 647 -1113 2 Z")
    light.path(shape, fill=paint.radial((-56, -264), 1206, [
        (0, "#93F4D1FF"), (.6, "#23BCA8FF"), (1, "#04677EFF")]))
    pigment.lay(light, pigment.JADE, (-1150,-1194,1139,1184), mask=shape, opacity=.48)
    if breath > 0:
        pool = light.group(opacity=.48*breath)
        pool.ellipse(at=(-134, -62), rx=717, ry=693, fill=paint.radial(
            (-134, -62), 681, [(0, "#FFFBB7FF"), (.73, "#D9F68F48"), (1, "#C0FFD100")]))
    light.path("M-1112 32 Q-1113 -599 -638 -965 Q-1086 -594 -1112 32 Z",
               fill="#A9E5BCBF")
    rake = place(wall, (143, -72), -11)
    rake.path("M-1001 960 L-52 -1134 L188 -1140 L-344 961 Z "
              "M-1218 967 L-120 -1139 L-73 -1127 L-1067 963 Z", fill="#9DFADF25")


def bell(h, reach, attack):
    """The rim turns from a narrow ellipse to a near circle. As it opens
    towards the house the throat slides across the inside of the flare."""
    r = 1 + .15*reach + .03*attack
    lip = place(h, (0, 0), -62, (.34+.58*reach)*r, r)
    rim = ("M-56 -4 C-55 -79 57 -76 57 1 C57 75 -60 75 -56 -4 Z")
    cup = ("M-50 -4 C-49 -71 51 -70 51 1 C50 67 -53 68 -50 -4 Z")
    lip.path(rim, fill=paint.linear((-49, -28), (51, 25), [
        (0, "#F68B18FF"), (.45, GLINT), (1, "#FFB51CFF")]))
    lip.path(cup, fill=paint.radial((-28+27*reach, -8), 73, [
        (0, "#250E24FF"), (.52, "#5F1222FF"), (.89, "#C93819FF"), (1, "#F17F1BFF")]))
    pigment.lay(lip, pigment.WINE, (-56, -57, 54, 58), opacity=.32, mask=cup, turn=2)
    lip.path("M-55 -1 C-56 -68 32 -79 53 -19 C26 -73 -50 -62 -55 -1 Z "
             "M17 53 Q41 46 49 22 Q43 51 17 53 Z", fill="#FFF8BEFF")
    lip.path("M-24 42 Q21 57 43 18 Q25 62 -24 42 Z M-15 39 L9 42 L0 43 Z",
             fill="#F88620CF")


def sleeve(g, shoulder, elbow, wrist, width, near):
    """One tapered sleeve around the elbow. The cuff turns with the wrist."""
    a, b, c = (complex(*p) for p in (shoulder, elbow, wrist))
    u, v = (b-a)/abs(b-a), (c-b)/abs(c-b)
    mid = (u+v)/abs(u+v)
    p, q, t = 1j*u*width, 1j*mid*.68*width, 1j*v*12

    def xy(z):
        return f"{z.real:.3f} {z.imag:.3f}"

    shape = (f"M{xy(a-p)} Q{xy(b-p*.74)} {xy(b-q)} "
             f"Q{xy(b-q+v*9)} {xy(c-t)} L{xy(c+t)} "
             f"Q{xy(b+q+v*12)} {xy(b+q)} Q{xy(b+p*.82)} {xy(a+p)} "
             f"Q{xy(a-u*width*1.45)} {xy(a-p)} Z")
    g.path(shape, fill=SUIT if near else BACK)
    pigment.lay(g, pigment.CARBON, (min(a.real,b.real,c.real)-65, min(a.imag,b.imag,c.imag)-65,
                                   max(a.real,b.real,c.real)+65, max(a.imag,b.imag,c.imag)+65),
                opacity=.47, mask=shape)
    cuff = place(g, wrist, math.degrees(math.atan2(v.imag, v.real)))
    cuff.path("M-10 -13 Q-6 -1 -9 13 L4 12 L5 -11 Z", fill="#FF9453FF" if near else "#B23932FF")
    cuff.path("M-10 -13 L-30 -15 L-10 -9 Z", fill="#F8875655")


def hand(h, f, upper):
    """Fold three fingers onto the pearl bank. Thumb and little finger
    wrap behind the tube. The upper hand comes in from the far side."""
    j = next(i for i, t in enumerate(NOTES) if t >= f)
    grip = ease((f-NOTES[j]+2)/2)
    origin = (88, 101) if upper else (4, 182)
    sign = -1 if upper else 1
    p = place(h, origin, sx=sign)
    p.path("M-8 -10 Q-6 -23 20 -21 Q24 -21 26 -13 L25 15 L15 22 "
           "Q6 23 -6 10 Q-2 0 -8 -10 Z", fill=SUIT)
    for i in range(3):
        k = i if upper else i+3
        depth = (1-grip)*int(STOPS[max(0,j-1)][k]) + grip*int(STOPS[j][k])
        y = 14*(i-1)
        x = (30+i*2 if upper else 42-i*3) + depth*4
        # The pearl and curled pad share a contact even on the grace notes.
        key = place(p, (x,y))
        key.path("M-9 -2 L10 -2 L12 3 L-10 2 Z", fill="#A0371FFF")
        key.ellipse(at=(2, 0), rx=6, ry=5.6, fill=GLINT)
        finger = place(p, (0, y))
        arch = -8-6*(1-depth)
        finger.path(f"M9 -4 Q{x-9} {arch} {x+1} -3 Q{x+5} 3 {x-1} 3 "
                    f"Q{x-5} -1 12 6 L8 1 Z", fill=SUIT)
        finger.path(f"M15 -4 Q{x-6} {arch+2} {x-1} -3 Q{x-8} {arch+4} 15 -4 Z",
                    fill="#A45247A6")


def play(g, f):
    pitch, reach, bend, chin = ACTION.at(f)
    # A gentle five percent push about a fixed optical centre. The
    # player moves the reed around anchored hips inside that frame.
    push = ease((f-START)/(END-START-1))
    breath = ease((f-536)/10)
    z = 2.70 + .135*push
    x, y = 960+z*(81-117*bend), 540-z*(90-53*bend)
    light(g, breath, push)
    stage = place(g, (x, y), 0, -z, z)
    # Recede down the tube as the bell points out of the picture. Both
    # wrists stay in instrument coordinates throughout the swing.
    sx, sy = 1-.14*reach, 1-.23*reach

    def key(a,b):
        return point((0,0), (sx*a,sy*b), pitch)

    neck = point((0,0), (-48, 4), chin)
    shoulder = (neck[0]-23-48*bend, neck[1]+46-20*bend)
    u, v = shoulder
    waist = -91-117*bend
    arm = (u+23,v+12)
    stop = key(88,101)
    elbow = (stop[0]-28, max(v+74, stop[1]+36)-19*reach)
    sleeve(stage, arm, elbow, stop, 30, False)
    coat = (f"M{u+17} {v-17} Q{u-93} {v-38} {waist-116} 224 "
            f"L{waist-115} 448 L{waist+113} 450 "
            f"C{waist+144} 294 {u+67} {v+27} {u+17} {v-17} Z")
    stage.path(coat, fill=SUIT)
    pigment.lay(stage, pigment.CARBON, (-344, -49, 192, 467), mask=coat, opacity=.65)
    stage.path(f"M{u+17} {v-17} Q{u-93} {v-38} {waist-116} 224 "
               f"Q{u-86} {v-32} {u+17} {v-17} Z", fill="#DC483DFF")
    limb(stage, (u-4, v+4), point((0, 0), (-49, -5), chin), 24, 19, 5, SUIT)

    # The cheek fills with the breath. Keep the nose, brow and parting
    # continuous with the round silhouette in the preceding wide shot.
    face = place(stage, (0,0), chin)
    air = 7*breath+3*reach
    skull = (f"M4 6 L-4 9 Q-6 {27+air} -21 {24+air} Q-65 29 -81 -18 "
             "C-98 -66 -55 -92 -19 -68 Q-3 -57 -6 -35 L7 -20 L-1 -16 L3 -7 Z")
    face.path(skull, fill=SUIT)
    pigment.lay(face, pigment.CARBON, (-95,-86,15,45), mask=skull, opacity=.66, turn=1)
    face.path("M-80 -44 Q-63 -82 -21 -67 Q-55 -75 -80 -44 Z "
              "M-70 -54 Q-59 -72 -37 -70 Q-60 -68 -70 -54 Z", fill="#D3533DFF")
    face.path(f"M-20 {23+air} Q-6 {27+air} -4 10 Q-6 {22+air} -20 {23+air} Z",
              fill="#AC3737FF")
    # Tension in the neck strap and a delayed kick in the silk.
    limb(stage, (u+8, v-16), key(49, 144), 3.4, 1.85, -1, BACK)
    lag = pitch-ACTION.at(max(START, f-3))[0]
    bow = place(stage, (u+22, v-1), .62*chin + .56*lag)
    bow.path("M0 1 L-21 -12 L-19 12 L0 4 L17 12 L20 -9 Z", fill="#F43A26FF")
    bow.path("M-20 -11 L-5 -2 L-16 -4 Z M5 3 L18 9 L11 4 Z", fill="#FF9245FF")

    horn = place(stage, (0,0), pitch, sx, sy)
    horns.tenor_body(horn)
    horn.path("M20 258 Q19 272 30 284 Q16 274 20 258 Z "
              "M105 231 Q116 211 121 182 L120 206 Z", fill="#FFF597FF")
    hand(horn, f, True)
    stop = key(4,182)
    elbow = (u-28, v+131+.40*pitch)
    sleeve(stage, (u-24,v+15), elbow, stop, 35, True)
    # The near wrist passes in front of the tube. The bell turns
    # towards the viewer while the player bows over the horn.
    hand(place(stage, (0,0), pitch, sx, sy), f, False)
    bell(place(stage, key(158,146), pitch), reach, breath)
