"""From the wire to the dog. Two stops on the same strip of painted wood."""

import mouse_cast as mouse
import listening
import rooftops
from common import CROSSING, TV_START
from cutouts import place
from drawing import paint
from rat_motion import Pose, REST, RUN
from rig import Chan
from transitions import ease


# The paws stop first. Open the frame on the turn of the head, then
# hold it until both forepaws come back down.
LAND, PLANT, LOOK, DEPART = 863, 904, 913, 931
WIDE = (2298, 598, .695)
ROOM = (rooftops.WINDOW+312, 764, 5.12)


# The approach accelerates out of the wire shot. In the long run the rail
# moves 52½ units per exposure, exactly 32 in the mouse's drawing.
SCALE = 52.5/32
PATH = Chan(1320).keys([
    (863,1320), (865,1395), (870,1639), (900,3214),
    (901,3262), (902,3294), (903,3308), (904,3310),
    (DEPART,3310), (932,3320), (933,3352), (935,3456),
    (942,3792), (946,3972), (947,4012), (948,4038), (949,4051), (950,4053),
], ease="lin")


def approach(f):
    """At paw height the individual words pass like scenery on the rail."""
    x, y, z = rooftops.camera(LAND-CROSSING)
    # Start exactly on the wire's tangent. Let the runner gain on us
    # across the board until his nose is under the final M.
    lead = (PATH.at(LAND)-x)*z
    t = (f-LAND)/(PLANT-LAND)
    nose = lead+(664-lead)*t*t*(3-2*t)
    # Keep the taller capitals and rail in frame together. Start the
    # small push in on the second TOM and reach the same brake mark.
    brake = ease((f-883)/(PLANT-883))
    z += .08*brake
    return PATH.at(f)-nose/z, y-23*ease((f-LAND)/15)-19*brake, z


def camera(f):
    if f < LAND:
        return rooftops.camera(f-CROSSING)
    if f <= PLANT:
        return approach(f)
    if f <= LOOK:
        # Keep him on the right through the pull. Ease the image of
        # the rail onto its mark while the title opens out to his left.
        start = approach(PLANT)
        t = (f-PLANT-1)/(LOOK-PLANT)
        u = t*t*(3-2*t)
        z = start[2]*(WIDE[2]/start[2])**u

        def centre(anchor, axis):
            a = (anchor-start[axis])*start[2]
            b = (anchor-WIDE[axis])*WIDE[2]
            return anchor-(a+(b-a)*u)/z

        return centre(PATH.at(PLANT), 0), centre(857, 1), z
    if f <= DEPART:
        return WIDE

    # Follow the nose in screen space. Interpolating the lens centre
    # directly would lose him off the right edge during the push in.
    x0, y0, z0 = WIDE
    x1, y1, z1 = ROOM
    t = (f-DEPART)/(TV_START-DEPART)
    u = t*t*(3-2*t)
    z = z0*(z1/z0)**u
    nose = (PATH.at(DEPART)-x0)*z0*(1-u) + (PATH.at(TV_START)-x1)*z1*u
    # Keep his silhouette above the roofs until he reaches the blue light.
    drop = ease((f-939)/(TV_START-939))
    rail = (854-y0)*z0*(1-drop) + (854-y1)*z1*drop
    return PATH.at(f)-nose/z, 854-rail/z, z


# Two exposures on each planted foot. Tuck the wrists as the heels pass.
BOUND = (RUN[0]._replace(wrist=-7), RUN[2]._replace(wrist=-39),
         RUN[4]._replace(heel=-43), RUN[6]._replace(heel=-75))
# The hips ride up behind the neck, pass the knees, then drop as the
# chest comes off the ground. Hold the front paws against the same bulb.
BRAKE = (
    Pose(-74,-28, -29,-23,  -3,   2,-10, 5, -96,-11,27),
    Pose(-70,-30, -27,-16,   3, -29, -2, 0, -92,-14,35),
    Pose(-55,-39, -27,-14,   6, -29, -2, 0, -71,-19,57),
    Pose(-48,-32, -30,-15,  -6, -29, -2, 0, -52, -7,18),
    Pose(-53,-16, -31,-19, -14, -29, -2, 0, -58, -2, 0),
    Pose(-64,-20, -37,-30, -28, -33, -9,37, -66, -2, 0),
    Pose(-63,-23, -35,-25, -15, -30, -6,23, -66, -2, 0),
)
# Catch sight of the sleeping dog. The forepaws stay on the sill while
# the haunches recoil. Look up at the eye, hold, then load the hind feet.
FREEZE = Chan(REST).keys([
    (946, (-72,-26, -30,-25,-12,   0,-10,12,-95,-12,18)),
    (947, (-71,-24, -37,-31,-21,   6, -4,-6,-89, -8,32)),
    (948, (-64,-20, -42,-28,-12, -15, -2, 0,-65, -6,38)),
    (949, (-56,-15, -34,-15,  2, -28, -2, 0,-58, -2, 0)),
    (950, (-62,-18, -39,-20, -9, -30, -2, 0,-67, -2, 0)),
    (951, (-67,-19, -42,-29,-21, -30, -2, 0,-67, -2, 0)),
    (953, (-65,-21, -39,-23,-10, -30, -2, 0,-67, -2, 0)),
    (958, (-65,-21, -39,-23,-10, -30, -2, 0,-67, -2, 0)),
    (960, (-62,-17, -32,-15,  3, -30, -2, 0,-67, -2, 0)),
    (961, (-58,-19, -38,-17,-10, -30, -2, 0,-67, -2, 0)),
    (962, (-58,-19, -34,-28,-19, -26,-12,58,-67,-2,0)),
], ease="lin")


def profile(layer, f, pose, far, *, speed=0, take=0, fold=0, whip=0, flick=0,
            glance=(0,0), curl=None):
    """Draw the two sides of a fast pose with separately registered contacts."""
    rest = 1-speed if curl is None else curl
    if 946 <= f <= 962:
        rest = ease((f-946)/7)*(1-ease((f-957)/5))
    mouse.step(layer, f, pose, far, pace=speed, take=take, fold=fold,
               whip=whip, flick=flick, glance=glance, rest=rest*(1-ease(whip)))


def skid(layer, f):
    k = f-900
    p = BRAKE[k]
    if 901 <= f <= 904:
        p = p._replace(wrist=p.wrist+(PATH.at(904)-PATH.at(f))/SCALE)
    far = p._replace(wrist=p.wrist+6,heel=p.heel-7,pad=p.pad-3 if k<4 else -2)
    profile(layer,f,p,far, speed=max(0,1-k/3),
            take=(.35,.75,-.72,-1,-.54,1,.36)[k],
            fold=(.15,.45,.88,.96,.5,0,0)[k],
            flick=(0,-11,-23,-15,8,21,-9)[k],
            whip=(0,.12,.44,.86,1,.56,.12)[k])


def encounter(layer, f):
    p = Pose(*FREEZE.at(f))
    far = p._replace(wrist=p.wrist+6, heel=p.heel+7)
    spring = ease(1-abs(f-960)/2)
    recoil = ease(1-abs(f-949)/2)
    profile(layer,f,p,far, take=.93-1.77*spring-1.84*recoil,
            fold=.86*spring+.93*recoil, glance=(.33,-.86),
            flick=19*ease(1-abs(f-955)/2)-25*recoil,
            whip=.68*ease((f-947)/4)*(1-ease((f-951)/6)))


def scale(f):
    return 1+(SCALE-1)*ease((f-863)/7)*(1-ease((f-932)/13))


def bound(f):
    i = (f-934 if f>=932 else f-865) % 4
    p = BOUND[i]
    # Register the supporting paw in stage coordinates even as the
    # character changes size on the approach to the window.
    if i in (1,3):
        delta = PATH.at(f-1)-PATH.at(f)
        first = BOUND[i-1]
        if i == 1:
            p = p._replace(wrist=(first.wrist*scale(f-1)+delta)/scale(f))
        else:
            p = p._replace(heel=(first.heel*scale(f-1)+delta)/scale(f))
    return p, RUN[2*i-1]


def along(world, f):
    x = PATH.at(f)
    # Follow the bowed top of the sign down to the blue sill.
    y = 864-7*ease((x-1930)/1410)-3*ease((x-3350)/424)
    size = scale(f)
    if f >= 944:
        shadow(world,x-39,y,opacity=ease((f-944)/5))
    actor = place(world,(x,y),0,size,size)
    if f >= 946:
        encounter(actor,f)
    elif 907 <= f <= DEPART:
        listening.billing(actor,f)
    elif 900 <= f < 907:
        skid(actor,f)
    elif f == 863:
        mouse.rat(actor,f)
    elif f == 864:
        profile(actor,f,BOUND[2],RUN[3],speed=1)
    elif DEPART < f <= DEPART+4:
        first = f == DEPART+1
        profile(actor, f, *bound(f), speed=.7 if first else 1, fold=.3 if first else 0,
                curl=1-ease((f-DEPART)/4))
    else:
        profile(actor,f,*bound(f),speed=1)


def shadow(g, x, y, opacity=1):
    shade = place(g, (x,y), 0,1,.13)
    shade.circle(at=(0,0),r=54,fill=paint.radial((0,0),54,[
        (0,"#171033B8"),(1,"#17103300")])).transform(opacity=opacity)
