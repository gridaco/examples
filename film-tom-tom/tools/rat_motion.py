"""Exposure sheet for the New York runner. Coordinates are in the stride plane."""

from typing import NamedTuple

from common import TV_START
from rig import Chan
from transitions import ease


class Pose(NamedTuple):
    hip: float
    haunch: float
    shoulder: float
    chest: float
    gaze: float  # rotation of the skull, looking up is negative
    wrist: float
    palm: float
    fingers: float
    heel: float
    pad: float
    toes: float


# One bounding stride. Positions are measured from the moving registration
# point. On the wire the world travels 16 units per frame under a planted paw.
#            hip      shoulder  gaze    front paw     hind paw
RUN = (
    Pose(-70,-26, -33,-21,   4,    -9, -2,  0,   -92, -9, 18),
    Pose(-65,-24, -33,-17,   7,   -25, -2,  0,   -75, -8, 28),
    Pose(-58,-27, -34,-19,   2,   -41, -2,  0,   -54,-11, 41),
    Pose(-54,-29, -33,-23,  -3,   -48, -8, 37,   -39, -8, 22),
    Pose(-56,-24, -34,-26,  -8,   -34,-14, 61,   -42, -2,  0),
    Pose(-60,-21, -33,-28,  -8,   -20,-18, 43,   -58, -2,  0),
    Pose(-65,-24, -31,-28,  -5,    -8,-16, 16,   -74, -2,  0),
    Pose(-71,-28, -32,-26,   0,    -3,-11,  8,   -91, -5, 11),
)
REST = Pose(-61,-22, -33,-22, 0, -29,-2,0, -66,-2,0)

# A vault is timed from last toe (0) to first palm (16). The ivory run
# reads these drawings directly. Its last key moves 19½, 11½ and 4 units
# under the planted foot, then the landing travels 12 units per frame.
# Other surfaces adapt the contacts in keys() below.
VAULT = Chan(REST).keys([
    (-4, RUN[3]),
    (-3, (-58,-23, -37,-18,   7, -19.5, -2,  0,   -40, -2,  0)),
    (-2, (-58,-19, -38,-17, -10,   -39, -2,  0, -59.5, -2,  0)),
    (-1, (-58,-19, -34,-28, -19,   -26,-12, 58,   -71, -2,  0)),
    ( 0, (-62,-24, -31,-41, -17,   -12,-29, 26,   -75, -2,  0)),
    ( 1, (-70,-25, -30,-43, -13,    -6,-35, 11,   -86, -4, 40)),
    ( 3, (-77,-25, -29,-39,  -9,     2,-34,-12,  -104, -8,116)),
    ( 5, (-78,-29, -28,-34,  -4,     3,-27, -8,  -106,-15,159)),
    ( 7, (-74,-32, -30,-31,   2,    -6,-22, 19,   -99,-19,168)),
    ( 9, (-63,-37, -32,-29,   6,   -22,-15, 66,   -73,-16,119)),
    (11, (-56,-38, -34,-23,   9,   -19, -9, 48,   -52,-14, 31)),
    (13, (-61,-40, -31,-21,   8,    -9, -4, 19,   -52,-16, 20)),
    (15, (-67,-35, -31,-19,   5,    -6, -5,  4,   -61,-13,  9)),
    (16, (-65,-29, -32,-22,   3,    -7, -2,  0,   -56,-10, 19)),
    # Chest catches first. Leave light under the ribs at maximum fold,
    # then bring the knee beneath the lifting wrist one exposure later.
    (17, (-61,-28, -33,-17,   6,   -19, -2,  0,   -56, -9, 18)),
    (18, (-57,-20, -36,-18,   1,   -31, -2,  0,   -49, -7, 11)),
    (19, (-54,-20, -34,-22,  -3,   -34,-13, 36,   -32, -2,  0)),
    (20, (-56,-22, -34,-26,  -7,   -28,-15, 54,   -44, -2,  0)),
    (21, RUN[5]),
], ease="lin")


class Jump(NamedTuple):
    push: int
    land: int

    def exposure(self, f):
        if f < self.push:
            return f - self.push
        if f > self.land:
            return 16 + f - self.land
        return 16 * (f - self.push) / (self.land - self.push)

    def arc(self, f):
        t = self.exposure(f) / 16
        return max(0, 4 * t * (1 - t))


LEDGE = Jump(129, 152)
TAXI = Jump(202, 227)
NOTE = Jump(618, 634)
GAP = Jump(691, 700)
MOON = Jump(768, 784)
BARK = Jump(TV_START + 10, TV_START + 18)
JUMPS = (LEDGE, TAXI, NOTE, GAP, MOON, BARK)

# A double take on the ledge and a much longer scent on the wind. Change
# the line of action before lifting the nose. The ears answer two frames late.
LISTEN = Chan(0).keys([
    (75, 0), (79, 0.2), (83, 0.92, "out"), (90, 0.75), (97, 1), (101, -0.16), (106, 0),
    (150, 0), (153, -0.19), (157, 0),
    (193, 0), (198, 0.53), (201, -0.31), (205, 0),
    (226, 0), (229, -0.38), (236, 0.39), (251, 0.32), (259, 0.06), (267, 1.08, "out"),
    (272, 0.91), (283, 1.0), (291, 0.77), (302, 1.11), (311, 0.94),
    (317, 0.73), (321, 0.98, "out"), (334, 0.85), (343, 0.06), (350, 0.36), (367, 0),
    (610, 0), (615, 0.28), (619, -0.24), (625, 0.12), (631, 0), (634, -0.22),
    (638, 0.62), (642, 0.41), (645, -0.09), (652, 0),
    (953, 0), (958, 0.31), (962, 0.92), (964, 0.55), (965, 0.21), (967, 0),
])

# Lower eyelids never become a second expression on the muzzle. Close fast
# and reopen over two exposures. Keep the front view on the wire wide awake.
BLINKS = (13, 29, 88, 154, 228, 268, 313, 364, 566, 635, 678, 702, 732, 785, 837, 903, 927, 957, 972)


def aperture(f):
    d = f - min(BLINKS, key=lambda b: abs(f - b))
    return {-1: .58, 0: 0, 1: .16, 2: .78}.get(d, 1.)


def stride(f, speed, side=1):
    start = 600 if 481 <= f < 684 else 700 if f >= 684 else 677
    i = (f - start - (side < 0)) % len(RUN)
    listen = LISTEN.at(f)
    still = REST._replace(chest=-22 - 14 * listen, gaze=-23 * listen)
    p = Pose(*(a + (b - a) * speed for a, b in zip(still, RUN[i])))
    if listen > 0:
        lift = ease((listen - .13) / .56)
        p = p._replace(wrist=p.wrist + (-20 - p.wrist) * lift,
                       palm=p.palm + (-24 - p.palm) * lift, fingers=p.fingers + 60 * lift)
    return p


# A beat under the discarded page, then a look up after it. The first
# paw catches the ground before the ear unfolds and the hips recover.
DUCK = Chan(REST).keys([
    (670, (-69,-25,-30,-22, -6, -5,-2,0, -90,-9,21)),
    (671, (-61,-19,-31,-17, -6, -24,-2,0, -65,-2,0)),
    (672, (-61,-22,-35,-24,-22, -24,-2,0, -65,-2,0)),
    (674, (-64,-23,-39,-30,-39, -24,-2,0, -65,-2,0)),
    (675, (-64,-23,-39,-30,-39, -24,-2,0, -65,-2,0)),
    (676, (-63,-22,-35,-25,-21, -24,-2,0, -65,-2,0)),
    (677, (-63,-24,-34,-21,  0, -24,-2,0, -65,-2,0)),
    (678, (-62,-19,-31,-12, 12, -24,-2,0, -65,-2,0)),
    (679, (-61,-16,-32,-13, 13, -24,-2,0, -65,-2,0)),
    (680, (-60,-18,-34,-19,-12, -24,-2,0, -65,-2,0)),
    (681, (-63,-21,-34,-30,-26, -20,-9,23,-65,-2,0)),
    (682, (-62,-21,-33,-33,-31, -20,-17,61,-65,-2,0)),
    (683, (-60,-21,-31,-26,-14, -14,-11,17,-72,-2,0)),
    (684, RUN[0]),
],ease="lin")


def keys(f, speed, side=1):
    if 670 <= f <= 684:
        return Pose(*DUCK.at(max(670, f-(.34 if side<0 else 0))))
    p = stride(f, speed, side)
    jump = next((j for j in JUMPS if j.push - 4 < f < j.land + 5), None)
    if jump is None:
        return p
    t = jump.exposure(f)
    # A single leading forepaw. Trail by nearly a frame before the
    # second paw meets the surface.
    lag = .82 if side < 0 else 0
    q = Pose(*VAULT.at(t - lag))
    reach = jump.arc(f)
    if side < 0:
        q = q._replace(wrist=q.wrist - 9 * reach, palm=q.palm + 6 * reach,
                       heel=q.heel + 8 * reach, pad=q.pad + 4 * reach)
    if jump == NOTE:
        # One wrist makes a grab at the eighth note and folds empty.
        grab = ease((t - 2) / 5) * (1 - ease((t - 8) / 4))
        q = q._replace(gaze=q.gaze - 25 * reach, chest=q.chest - 5 * reach,
                       wrist=q.wrist + (10 if side > 0 else -6) * grab,
                       palm=q.palm - (16 if side > 0 else 6) * grab,
                       fingers=q.fingers - 35 * grab)
    elif jump == GAP:
        # Reach over the end of the wire. Catch it first on a single foot.
        if 15 <= t < 17:
            q = q._replace(wrist=-4-lag*9)
        elif t == 17:
            q = q._replace(wrist=-35.375 if side > 0 else -9)
        elif t == 18:
            # The follow camera covers another 34⅛ units in this frame.
            # Peel the leading palm up while the far one takes the load.
            q = (q._replace(wrist=-44, palm=-10, fingers=28) if side > 0
                 else q._replace(wrist=-43.125))
    elif jump == MOON:
        # On the open wire the runner advances sixteen units per frame.
        # The forepaw holds a little farther ahead on landing.
        u = t - lag
        if -2 <= t <= 0:
            q = q._replace(heel=-75 - 16*t + (6 if side < 0 else 0))
        elif 16 <= u <= 18:
            q = q._replace(wrist=-3 - 16*(u-16))
    elif jump == BARK:
        # A startled pivot in the air, the elbows open to the sides.
        q = q._replace(hip=q.hip + 16 * reach, gaze=q.gaze - 22 * reach,
                       wrist=q.wrist - 23 * reach, palm=q.palm - 14 * reach,
                       fingers=q.fingers - 59 * reach)
    elif jump in (LEDGE, TAXI):
        # Look down into the fall. Fold the hind feet sooner on a long drop.
        watch = ease((t-3)/7)*(1-ease((t-12)/4))
        q = q._replace(gaze=q.gaze + 15 * watch, heel=q.heel + 7 * watch,
                       palm=q.palm + 3 * reach)
    if jump == LEDGE and t >= 13:
        # Fold the reach before touching the street sign. The sign is
        # stationary here, so keep the contact through the settling pose.
        close = ease((t-13)/3)
        q = q._replace(wrist=q.wrist + (-29 + 4*side - q.wrist)*close,
                       heel=q.heel + (REST.heel - q.heel)*close, fingers=q.fingers*(1-close))
    elif jump in (TAXI, NOTE) and t >= 16:
        q = q._replace(wrist=-19 - 4 * min(2, t-16) - lag * 6,
                       heel=-61 - lag * 5, fingers=0)
    blend = ease((t + 4) / 2) * (1 - ease((t - 18) / 3))
    pose = Pose(*(a + (b - a) * blend for a, b in zip(p, q)))
    if jump == MOON and 18 <= t-lag <= 19:
        pose = pose._replace(heel=-54 - 16*(t-lag-18), pad=-2, toes=0)
    if jump == LEDGE and t == -3 and side > 0:
        pose = pose._replace(wrist=-23)
    if (jump == LEDGE and -2 <= t <= 0) or (jump == TAXI and t <= 0):
        # The roof coasts to a stop in lookout.travel(). On the street
        # sign, avenue.route() has already stopped. Hold both rear pads
        # in surface coordinates as the chest springs up past them.
        heel = -72 + 2*t*t if jump == LEDGE else -67
        if t == -2:
            lead = -33 if jump == LEDGE else -28
            pose = pose._replace(wrist=lead if side > 0 else lead-5)
        pose = pose._replace(heel=heel + (6 if side < 0 else 0), pad=-2, toes=0)
    return pose
