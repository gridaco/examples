"""A pair of eyes in the shadow of a rooftop tank, then the city in one reveal."""

import avenue
import mouse_cast
import listening
import manhattan
import pigment
from typesetting import set_line
from cutouts import edge, place
from drawing import paint
from rat_motion import LEDGE, REST, RUN
from transitions import ease

BLACK = "#0D0A16FF"
BRASS = "#FFAD51FF"
IVORY = "#FFE3A1FF"

# One listen in the light. Run all the way across the canopy, leading
# with the near forepaw on 69 and again four frames before the leap.
GO = 65
START_X = 277 - 16*(LEDGE.push-GO-4)


def tank(g, f):
    # The tank is one roof behind the sign. As the camera trucks right its
    # edge lets the orange sky in, first along the mouse's nose and ears.
    for x in (-183, -20):
        p = place(g, (x, 0))
        p.path("M-7 -82 L10 -81 L28 619 L-19 621 Z", fill=BLACK)
    g.path("M-20 -14 L-188 214 L-190 191 L-34 -30 Z M-176 -47 L-9 193 "
           "L-10 216 L-190 -34 Z", fill=BLACK)
    drum = ("M-282 -402 Q-196 -429 -10 -418 L-1 -20 "
            "C-16 11 -182 27 -277 0 Z")
    g.path(drum, fill=paint.linear((-111,-197),(-4,-197),[(0,BLACK),(.7,"#31132CFF"),(1,"#862140FF")]))
    pigment.lay(g, pigment.CARBON, (-286, -440, 2, 31), mask=drum, opacity=.25)
    g.path("M-10 -416 L-2 -21 L-8 -14 L-12 -106 L-13 -56 L-16 -404 Z "
           "M-277 -2 Q-45 15 -2 -25 Q-39 13 -277 -2 Z", fill="#8B3442FF")
    for y in (-303, -165, -48):
        hoop = place(g, (-1, y))
        hoop.path("M-277 9 Q-76 8 0 -9 L3 3 Q-96 25 -276 18 Z", fill=BLACK)
        hoop.path("M-48 2 L-1 -9 L1 -3 Z", fill="#F08B52FF")
    g.path(edge([(-313, -381), (-152, -509), (13, -394), (9, -382),
                 (-134, -398), (-309, -367)], 37, f), fill=BLACK)
    g.path("M-152 -509 L14 -394 L-60 -423 L-44 -422 Z", fill="#94323BFF")


def studio(g, f):
    # Painted light box with a projecting canopy. The upper fold is the
    # registration line for the run and the last toe on the take-off.
    g.path("M-698 248 L-658 248 L-628 742 L-692 778 Z M86 235 L119 240 "
           "L151 705 L94 737 Z M-657 604 L-118 253 L-76 268 L-642 625 Z "
           "M-615 254 L-571 250 L128 623 L112 651 Z", fill=BLACK)
    g.path("M96 253 L106 262 L129 609 L108 522 Z M-554 281 L33 581 L-19 563 Z",
           fill="#963941FF")
    back = ("M-771 19 Q-763 3 -741 5 L188 6 Q213 5 215 28 L211 272 "
            "Q213 295 177 296 L-748 308 L-778 267 Z")
    g.path(back, fill="#210E21FF")
    pigment.lay(g, pigment.INDIGO, (-780, -4, 223, 310), mask=back, opacity=.46)
    p = place(g, (-203, 149), -1)
    frame = "M-508 -115 Q-17 -122 371 -114 L371 115 Q-68 127 -510 119 Z"
    p.path(frame, fill="#682236FF")
    pigment.lay(p, pigment.WINE, (-516, -123, 379, 129), mask=frame, opacity=.72)
    p.path("M-497 103 Q54 108 361 102 L361 108 L-499 108 Z "
           "M353 99 L355 -101 L33 -105 L362 -106 Z", fill="#DA6341FF")
    set_line(p, "GRIDA", (-69, -12), font="Futura", size=99, weight=700, tracking=17, fill=IVORY)
    set_line(p, "STUDIOS", (-69, 42), font="Futura", size=46, weight=500, tracking=19, fill=BRASS)
    set_line(p, "PRESENTS", (-69, 85), font="Futura", size=22, weight=500, tracking=9, fill=IVORY)
    rail = "M-914 -1 Q-297 2 238 -1 L241 17 L210 21 L-905 28 Z"
    g.path(rail, fill=BLACK)
    pigment.lay(g, pigment.INDIGO, (-922, -6, 245, 30), mask=rail, opacity=.56)
    g.path("M-913 -1 Q-203 3 238 -1 L237 3 L-423 6 L-817 4 Z "
           "M-372 14 L214 9 L105 13 Z", fill="#DA7044FF")


def travel(f):
    # A four-frame launch into a 16-unit stride, then compress for the jump.
    if f < GO+4:
        return START_X + 2*max(0, f-GO)**2
    if f > LEDGE.push-4:
        return 277 - 2*max(0, LEDGE.push-f)**2
    return START_X + 16*(f-GO-2)


def stride(f, lag=0):
    # Release the wrists first. The heels drive through on the same spot.
    age = f-GO-lag
    if age <= 2:
        heel = REST.heel + START_X - travel(f)
        if age <= 0:
            return REST._replace(heel=heel)
        if age == 1:
            return RUN[5]._replace(heel=heel, wrist=-22, palm=-9)
        return RUN[6]._replace(heel=heel)
    return RUN[(age-4) % len(RUN)]


def opening(g, f):
    # Let the mouse cross the frame while the studio lettering reads.
    # Catch up on the last two strides and carry him over the edge.
    reveal = ease((f-19)/18)
    pull = (.46*ease((f-21)/23) + .04*ease((f-37)/26)
            + .50*ease((f-52)/28))
    push = ease((f-103)/26)
    u = max(0, LEDGE.exposure(f)/16)
    dive = ease((f-130)/22)
    z = 1.13 * (20/1.13)**(1-pull) + 1.37*push
    clear = ease((f-27)/10)*(1-ease((f-56)/19))
    # Pan more slowly than the runner. The sign never slides backwards.
    cross = -134*ease((f-56)/21) + 435*ease((f-68)/46)
    focus = 960 + 61*z*(1-pull) - 88*pull - 102*clear + cross - 331*push
    # Hold the lettering below the lower edge until the pull-out.
    floor = (516 + 65*z*(1-pull) - 28*push
             + 91*ease((f-20)/12)*(1-ease((f-32)/10))
             # Leave a strip of sky under the pointed snout on the hold.
             + 108*ease((f-34)/14)*(1-ease((f-54)/22))
             # Pass above the aerials throughout the wide shot.
             - 181*ease((f-56)/26)*(1-ease((f-113)/18)))
    x = focus - z*travel(f) - 960*u
    y = floor - 1700*dive
    if reveal:
        far = place(g, (0, -370*dive))
        manhattan.panorama(far, f, -268 + 295*pull + 298*push + 259*dive)
        if f >= 131:
            # The green awning overtakes the skyline as we drop to street level.
            street = place(g, (0, 1320*(1-dive)))
            street.mask().path(edge([(-60, -205), (1980, -20), (1980, 1270), (-60, 1240)], 31, f))
            avenue.traffic(street, f, False)
        if f < 110:
            # Clear the sweeping ear before its tip catches the tank rim.
            offset = 69 - 2.12*(travel(f)-START_X) - 228*ease((f-23)/15)
            roof = place(g, (focus + offset*z, floor+55*z), 0, z, z)
            tank(roof, f)
        if y + 762*z > 0:
            studio(place(g, (x, y), 0, z, z), f)

    # Look into the lens, lock onto the sound to our right and launch.
    # The camera gets ahead of the falling body, catching it on the sign.
    goal = avenue.camera(avenue.START)
    sx, sy = goal(*avenue.route(avenue.START)[2])
    z += (goal.scale-z)*dive
    rx = focus + (sx-focus)*(1-(1-u)**3) + 90*LEDGE.arc(f)
    ry = floor + (sy-floor)*u - 229*LEDGE.arc(f)
    yaw = goal.theta*dive
    mouse = place(g, (rx, ry), 0, z, z)
    if f < GO:
        if reveal:
            listening.curious(mouse, f)
    elif f <= LEDGE.push-4:
        mouse_cast.rat(mouse, f, pace=ease((f-GO)/4), poses=(stride(f),stride(f,1)))
    else:
        speed = 1-ease((f-125)/4)
        mouse_cast.rat(mouse, f, yaw=yaw, pace=speed, pitch=goal.sin*dive,
                     poses=avenue.sign_poses(f) if f >= LEDGE.land-4 else None)
    if reveal < 1:
        # Only the eyes reflect the streetlight in the tank's shadow.
        g.path("M-5 -5 H1925 V1085 H-5 Z", fill=BLACK).transform(opacity=1-reveal)
        reflected = place(g.group(opacity=1-reveal), (rx,ry), 0,z,z)
        listening.curious(reflected, f, shadow=True)
