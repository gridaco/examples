"""From the heel of a shoe to the landing of a paw."""

import math

import blue_room
import solo
from manhattan import night
from cutouts import place
from drawing import paint
from rat_motion import Pose, RUN, VAULT
from rig import Chan
from taxi import Lens, plane
from transitions import ease


# Registration is the leading palm, on the first frame of each stride.
# Short scurries travel two keys. Longer strides include a suspended phase.
# The big leap is up onto the raised cheek of the piano, clear of the last ivory.
PRINTS = (
    (788, -77), (791, -75), (813, -72), (817, -69), (823, -66),
    (829, -63), (836, -60), (844, -56), (852, -53),
    (862, -49), (869, -46), (876, -43), (882, -41), (888, -39),
    (897, -35), (904, -32), (910, -30), (917, -27), (925, -25),
    (934, -22), (941, -19), (947, -17), (953, -15), (962, -11),
    (969, -9), (972, -9), (986, -3), (994, -1), (1000, 1),
    (1006, 3), (1013, 6), (1020, 9), (1028, 12), (1036, 15),
)
# One line of action through the whole take. Gather onto the launching
# foot over the last three exposures rather than stopping in midair.
TRACK = Chan(0).keys([(f, i*48+30) for f, i in PRINTS if f != 972], ease="lin")
TRACK.keys([(792, -3554), (793, -3546), (809, -3546), (810, -3534)], ease="lin")
TRACK.key(972, -367, "out")
HOP = (972, 986)
# Both prints land on the same note one octave apart. The short run
# starts seven keys nearer the lid and joins the original at RESUME.
SKIP, RESUME = 904, 925
LIP = 27
# After the turn, the shoe describes one more offbeat and a final stamp.
PUMP = Chan(0).keys([(762, 0), (773, 0), (778, 27), (782, 0, "in"),
                     (785, 0), (794, 90, "out"), (807, 111),
                     (818, 0, "in"), (821, 0), (830, 85)])
HEEL_X = -69*48+24

# City Heat. Contact, key under the heel, last toe down, height and
# heel roll on the way to the next note. Add 21 for the screening clock.
# The toe stays put during weight transfer. Start small, then open the
# stride across one, two and three keys, independent of the mouse.
STEPS = (
    (767, -68, 771, 19,  9),
    (777, -69, 781, 36, 15),
    (789, -70, 793, 54, 21),
    (802, -72, 806, 86, 24),
    (815, -75, 819, 53, 17),
    (827, -77, 831,  0,  0),  # follow-through beyond the left edge
)


def step(f):
    """Ankle, clearance, pitch, supporting key and toe pressure."""
    # Register the ankle against the last cel of the solo.
    start = HEEL_X - 130 + solo.RIGHT.at(24)[0]
    for (hit, key, push, high, roll), (land, target, *_) in zip(STEPS, STEPS[1:]):
        end = target*48 + 20
        if f < land:
            u = max(0, (f-push)/(land-push))
            # Fast through the apex. The heel leads off and the toe
            # returns first, with the heel settling one exposure later.
            x = start + (end-start)*u*u*(3-2*u)
            lift = high*4*u*(1-u)
            pitch = roll*ease((f-push+2)/4)*(1-ease((u-.31)/.77))
            weight = ease((f-hit+1)/2)*(1-ease((f-push)/2))
            return x, lift, pitch, key, weight
        start = end


# (yaw, elevation, scale, heel or runner x, floor y)
TRACKING = Chan(0).keys([
    (762, (0, 1, 1.16, 1236, 950)),
    (778, (0, 12, 7.05, 1045, 758)),
    (784, (-2, 19, 7.25, 966, 740)),
    (794, (-9, 30, 4.54, 969, 707)),
    (810, (-15, 37, 4.93, 981, 724)),
    (820, (-19, 48, 4.35, 860, 750)),
    (836, (-14, 41, 3.62, 1120, 702)),
    (855, (8, 39, 3.19, 908, 706)),
    (877, (19, 29, 4.22, 780, 665)),
    (900, (1, 26, 4.43, 1024, 642)),
    (924, (-16, 33, 3.22, 957, 586)),
    (943, (-11, 26, 3.61, 790, 637)),
    (962, (1, 13, 4.46, 975, 743)),
    (977, (0, 6, 4.52, 842, 821)),
    (1001, (0, 0, 5.17, 942, 840+LIP*5.17)),
    (1023, (0, 0, 5.1, 807, 840+LIP*5.1)),
])


# The shoe comes towards him. Catch on the forepaws, keep the hind toes
# on one ivory while the head tracks the sole, then flatten out under it.
# Two short, low bounds take him out of the path of the shoe.
#             hip     shoulder  gaze   front paw      hind paw
UNDERFOOT = (
    Pose(-64,-25, -29,-26,  -3,    -4,-11,  7,   -83, -2,  0),  # 790
    Pose(-70,-26, -32,-21,  -6,    -9, -2,  0,   -92, -9, 18),
    Pose(-64,-24, -34,-18, -12,   -25, -2,  0,   -76, -8, 29),
    Pose(-59,-19, -35,-19, -17,   -33, -2,  0,   -75, -2,  0),
    Pose(-61,-21, -38,-25, -24,   -33, -2,  0,   -75, -2,  0),
    Pose(-63,-23, -42,-32, -34,   -29,-12, 42,   -75, -2,  0),
    Pose(-64,-24, -44,-36, -43,   -26,-19, 60,   -75, -2,  0),
    Pose(-64,-24, -44,-36, -45,   -26,-20, 63,   -75, -2,  0),
    Pose(-63,-23, -41,-31, -33,   -26,-16, 45,   -75, -2,  0),
    Pose(-58,-18, -34,-17,   1,   -26, -5, 12,   -75, -2,  0),
    Pose(-62,-20, -28,-22,  -2,   -12,-10, 23,   -87, -2,  0),  # 810
    Pose(-74,-23, -27,-21,   0,     3,-13, -5,  -104, -7, 42),
    Pose(-76,-25, -29,-19,   2,     1, -7, -6,   -97,-14, 82),
    Pose(-71,-26, -31,-19,   4,    -9, -2,  0,   -77,-14, 46),
    Pose(-57,-24, -35,-17,   0,   -45, -2,  0,   -56,-10, 25),
    Pose(-54,-20, -34,-22,  -4,   -32,-13, 44,   -42, -2,  0),
    Pose(-66,-22, -30,-24,  -2,    -5,-14, 14,   -78, -2,  0),
)


# On the quicker steps his nose follows the toe down. The clack at 802
# sends his shoulders back. Coil on the same hind toes, skim under the
# arch, and join the original run on the first forepaw contact at 813.
DODGE = Chan(UNDERFOOT[4]).keys([
    (794, UNDERFOOT[4]),
    (796, Pose(-64,-24, -44,-36, -29,   -26,-19, 60,   -75, -2,  0)),
    (798, Pose(-65,-24, -45,-37, -23,   -27,-20, 65,   -75, -2,  0)),
    (801, Pose(-62,-23, -40,-31,  -4,   -25,-16, 48,   -75, -2,  0)),
    (802, Pose(-61,-22, -37,-28,   4,   -24,-12, 35,   -75, -2,  0)),
    (804, Pose(-69,-24, -49,-37,  -8,   -34,-21, 74,   -75, -2,  0)),
    (805, Pose(-69,-24, -49,-36, -10,   -34,-20, 69,   -75, -2,  0)),
    (807, Pose(-64,-21, -41,-27,  -8,   -28,-13, 40,   -75, -2,  0)),
    (809, Pose(-58,-17, -33,-15,   3,   -21, -5, 10,   -75, -2,  0)),
    (810, Pose(-62,-18, -28,-18,   1,    -9, -8, 16,   -87, -2,  0)),
    (811, Pose(-74,-21, -27,-17,   2,     3,-10, -5,  -104, -7, 42)),
    (812, UNDERFOOT[-5]),
], ease="lin")


def duck_under(f, side):
    p = Pose(*DODGE.at(f)) if 794 <= f <= 812 else UNDERFOOT[f-790-min(10, max(0, f-796))]
    if side > 0:
        return p
    # The second paw lands a beat late. Stagger it in space during the
    # hold, then tuck it in behind the leading paw in the long reach.
    wrist = {
        791: (-18,-10,16), 794: (-22,-10,26), 809: (-17,-8,19),
        813: (-16,-10,21), 815: (-49,-9,27),
    }.get(f, (p.wrist + (6 if p.palm == -2 else -7), p.palm, p.fingers))
    heel = {
        793: (-59,-8,23), 810: (-76,-8,21), 815: (-53,-10,31),
    }.get(f, (p.heel+6, p.pad, p.toes))
    return Pose(*p[:5], *wrist, *heel)


def pressure(f, foot=None):
    """The leading and trailing paws strike different levers. Each rebounds."""
    strikes = {}
    for start, i in PRINTS:
        if start < 817 or not -1 <= f-start <= 11 or start == 972:
            continue
        # The forepaw closes first. The haunch comes through four frames later.
        length = 1 if start == 969 else .84
        front = ease((f-start+1)/2)*(1-ease((f-start-2)/4))
        back = ease((f-start-2)/2)*(1-ease((f-start-5)/4))
        heel = math.floor((TRACK.at(start+4)-40)/48)
        strikes[i] = max(strikes.get(i, 0), length*front)
        strikes[heel] = max(strikes.get(heel, 0), length*back)
    if 790 <= f < 820:
        # No walk cycle during the pause. Keep the key down under the
        # back feet until the last toe leaves, three keys behind the catch.
        for key, touch, release in ((-77,790,790), (-75,791,794), (-76,793,810),
                                    (-72,813,814), (-71,815,816)):
            if touch <= f < release+3:
                strikes[key] = .84*(1-ease((f-release)/3))
    if foot is not None:
        _, _, pitch, key, weight = foot
        # Release the heel key while the ball is still taking weight.
        for note, load in ((key, weight*(1-ease(pitch/12))), (key-1, weight)):
            strikes[note] = max(strikes.get(note, 0), load)
    elif f < 828:
        pump = (1-ease(PUMP.at(f)/17))*ease((f-767)/9)
        for key in ((-74, -75) if f > 797 else (-69, -70)):
            strikes[key] = max(strikes.get(key, 0), pump)
    return strikes


def stride(f, side):
    """Animate in the stride plane, with the toes locked during support."""
    if 790 <= f < 817:
        return duck_under(f, side)
    t = f - (.72 if side < 0 else 0)
    start = max(a for a, _ in PRINTS if a <= t)
    stop = next(a for a, _ in PRINTS if a > t)
    if 968 <= t < 991:
        # Lift the chin and bunch the hind legs. At the apex stretch the
        # forepaws out over the end block and tuck the knees on the way down.
        u = t-972 if t < 972 else (16*(t-972)/14 if t < 986 else 16+t-986)
        p = Pose(*VAULT.at(u))
        if side < 0:
            p = p._replace(wrist=p.wrist-7, heel=p.heel+5)
        return p
    u = 8*(t-start)/(stop-start)
    k = int(u)
    p = Pose(*(a+(b-a)*(u-k) for a, b in zip(RUN[k], RUN[(k+1) % 8])))
    # Keep both paws at the same place on the ivory through the weight
    # transfer, even on short strides. Offset the far prints by half a paw.
    far = 6 if side < 0 else 0
    if u < 2.85:
        a = ease((2.85-u)/.85)
        fixed = TRACK.at(start)-9+far-TRACK.at(f)
        p = p._replace(wrist=p.wrist+a*(fixed-p.wrist))
    if 3.1 < u < 6.93:
        a = ease((u-3.1)/.9)*ease((6.93-u)/.93)
        fixed = TRACK.at(start+4)-44+far-TRACK.at(f)
        p = p._replace(heel=p.heel+a*(fixed-p.heel))
    return p


def height(f, strikes, p):
    x = TRACK.at(f)
    if 790 <= f < 817:
        if 811 <= f <= 812:
            return -4 if f == 811 else -2
        paw = p.wrist if p.palm == -2 else p.heel
        return 6.7*strikes[math.floor((x+paw+4)/48)]
    if f >= HOP[0]:
        u = min(1, (f-HOP[0])/(HOP[1]-HOP[0]))
        return 6*(1-u) - LIP*u - 76*4*u*(1-u)
    start, _ = max(pair for pair in PRINTS if pair[0] <= f)
    end = next(a for a, _ in PRINTS if a > f)
    t = (f-start)/(end-start)
    paw = p.wrist if t < .4 else p.heel
    down = 6.7*strikes.get(math.floor((x+paw+4)/48), 0)
    # Only the long strides have appreciable daylight below both paws.
    flight = max(0, (t-.64)/.36)
    return down - max(0, end-start-6)*3.8*4*flight*(1-flight)


def runner(g, c, f, strikes, exposure, actor):
    x = TRACK.at(f)
    p = stride(f, 1)
    h = height(f, strikes, p)
    y = -LIP if x-47 > -192 else 0
    sky = max(0, y-h)
    if c.sin > .002:
        shade = plane(g, c(x-47, y, 0), c.u, c.w)
        shade.ellipse(at=(0, 0), rx=81+sky*.45, ry=25+sky*.28,
                      fill=paint.radial((0, 0), 74, [(0, "#390E26B7"), (1, "#47103200")])
                      ).transform(opacity=.82-.61*min(1, sky/72))
    # Use the model sheet in the actual lens, including both lanes of
    # paws and the pitch of the keyboard. Carry the tail over the lip last.
    root = place(g, c(x, h, 0), 0, c.scale, c.scale)
    actor(root, c, f, p, stride(f, -1), exposure=exposure)


def play(g, f, stage, actor):
    exposure = lens_frame = f
    octave = 0
    if f < RESUME:
        # Follow one continuous camera arc through the shortened phrase.
        # Keep the original paw contacts and move the keyboard under them.
        f -= RESUME-SKIP
        octave = 7
        lens_frame = f + (RESUME-SKIP)*ease((exposure-857)/(RESUME-857))
    angle, elevation, z, sx, sy = TRACKING.at(lens_frame)
    # Keep both the threat and the way out in frame until he bolts.
    lead = HEEL_X-180*ease((f-784)/10)-43*ease((f-792)/16)
    x = lead + (TRACK.at(f)-lead)*ease((f-813)/12)
    c = Lens(angle, elevation, z, (x, 0, 0), (sx, sy))
    foot = step(f) if f <= 824 else None
    strikes = pressure(f, foot)

    def ivory(layer):
        keyboard = c
        hits = strikes
        if octave:
            keyboard = Lens(angle, elevation, z, (x+octave*48, 0, 0), (sx, sy))
            hits = {key+octave: value for key, value in strikes.items()}
        blue_room.keys(layer, keyboard, hits)

    if f <= 793:
        # Move the camera right down the leg. The rim of the pool expands
        # on impact with the heel, exposing the keyboard in the boards.
        px, py = c(HEEL_X-130, 0, 0)

        def pool():
            # The focus spreads out from the dancer's right foot. Light
            # outruns the camera on either side of the heel.
            open_up = ease((f-764)/12)
            if not open_up:
                return
            if open_up == 1:
                ivory(g)
                return
            floor = g.group()
            floor.mask().ellipse(at=(sx, sy), rx=1640*open_up, ry=59+1034*open_up**2)
            ivory(floor)

        stage(g, 24, view=(px, py, z), floor=pool, heels=f < 779)
    else:
        pan = x+(blue_room.location(f-348)-x)*ease((f-985)/39)
        night(g, exposure-348, pan+136+48*octave, 758)
        ivory(g)
    if foot is not None:
        # Plant both shoes over the world plane. Once we leave the sole
        # there is only one visible pump. Pivot the toe, then let it fall.
        at, lift, pitch, _, weight = foot
        origin = at - solo.RIGHT.at(24)[0]
        drop = 6.7*weight
        shade = plane(g, c(at, drop, 0), c.u, c.w)
        shade.path("M-44 1 L18 -8 L-65 -171 L-80 -171 Z M-47 3 Q-47 -19 9 -10 L31 3 Z",
                   fill="#3F1133FF").transform(opacity=.49-.37*ease(lift/98))
        leg = plane(g, c(origin, drop, 0), c.u, c.v)
        solo.shoe(leg, 24, 1, lift_off=lift, roll=pitch, painted=True)
    if f >= 940:
        end = c(-192, -LIP, 0)
        if end[0] < 2010:
            lid = place(g, end, 0, z*1.79, z)
            blue_room.lacquer(lid)
    if f >= 790:
        runner(g, c, f, strikes, exposure, actor)
