"""From the street credit to the cab lamp in one rising, banking shot."""

import math
import lettering
import pigment
import cab_mount
from boulevard import boulevard
from cutouts import place
from drawing import paint
from footlights import MATCH_RADIUS, spill, streak, through_glass
import mouse_cast
from rat_motion import LEDGE, Pose, RUN, TAXI, VAULT, keys
from taxi import Lens, plane, vehicle, moving_van, NIGHT, PEARL, ROOF, LIGHT, RADIUS
from transitions import ease

TAKEOFF, LAND = TAXI
START, STOP = LEDGE.land, 410
SPEED = 25
SIGN_X, SIGN_Y = -419, -523
DASH, PLANT = 173, TAKEOFF - 3


def lerp(a, b, u):
    return a + (b - a) * u


def skid(f):
    """Cab's displacement across the lanes, independent of the camera pan."""
    return -83 * ease((f - 290) / 28) + 86 * ease((f - 317) / 34)


# In the rooftop cut the mouse bounds straight off the street sign.
# Give the landing two long strides to recover, then close the spacing
# between the next four footfalls as the taxi comes within reach.
CONTACTS = (START, 162, 172, 181, 189, 197)


def sign_x(f):
    t = max(0, min(TAKEOFF, f)-START)
    # Forepaws absorb the fall. Keep moving even at the bottom of the dip.
    return -870 + 12*t - 4*max(0,t-3) + 3*max(0,t-20) + 2*max(0,t-34)


def sign_poses(f):
    """Share the same landing drawings across the rooftop and street cameras."""
    def paw(f, side):
        t = f-START
        if t < 0:
            # Reach through the last four frames of the dive. The old
            # landing folded both wrists underneath a stationary chest.
            p = keys(f, 0, side)
            w = Pose(*VAULT.at(LEDGE.exposure(f)-.82*(side < 0)))
            reach = ease((t+4)/4)
            return p._replace(wrist=lerp(p.wrist,w.wrist,reach),
                              heel=lerp(p.heel,w.heel,reach), fingers=w.fingers)
        if f >= TAKEOFF:
            return keys(f, 0, side)
        if f >= TAKEOFF-2:
            # Let the spine overtake the loaded heel before the toe rolls up.
            p = keys(f, 0, side)
            return p._replace(heel=sign_x(TAKEOFF)-sign_x(f)-67+6*(side < 0),
                              palm=-8 if f == TAKEOFF-2 else p.palm)

        d = int(side < 0)
        start = max((n for n in CONTACTS if n+d <= f), default=START)
        k = f-start-d
        if start == START and k <= 4:
            p = Pose(*VAULT.at(16+k))
        elif k < 8:
            p = RUN[k]
        elif k == 8:
            p = RUN[7]._replace(haunch=-30, chest=-24, wrist=-3, palm=-8,
                                heel=-99, pad=-10, gaze=3)
        else:
            # The wrists reach for the sign as the hind feet tuck in.
            p = RUN[0]._replace(haunch=-28, chest=-22, wrist=-4, palm=-5,
                                heel=-96, pad=-11, gaze=4)
        if k < 0:
            return p
        if k < 3:
            wrist = -7 + sign_x(start+d) - sign_x(f)
            return p._replace(wrist=wrist)
        plant = start+d+(3 if start == START else 4)
        if plant <= f <= start+d+6:
            heel = (-32 if start == START else -43) + sign_x(plant)-sign_x(f)
            return p._replace(heel=heel)
        return p

    return paw(f,1), paw(f,-1)


def route(f):
    t = min(1, max(0, (f - TAKEOFF) / (LAND - TAKEOFF)))
    leap = TAXI.arc(f)
    x = (f - LAND) * SPEED
    z = skid(f)
    if f >= LAND:
        rx = x + 44
    else:
        rx = lerp(sign_x(f), 44, t)
    return x, z, (rx, lerp(SIGN_Y, ROOF[1], t) - 223 * leap, lerp(86, z, t)), leap


def camera(f):
    x, z, (rx, ry, rz), hop = route(f)
    open_up, ride = ease((f - 165) / 55), ease((f - 223) / 58)
    push = ease((f - 288) / 41)
    lean = ease((f - 317) / 59)
    chase = ease((f - 355) / 41)
    turn = ease((f - 365) / 42)
    eye = 24 + 12 * open_up + 15 * ride - 23 * push + 22 * lean + 34 * turn
    height = 22 + 21 * open_up + 6 * ride - 14 * push + 9 * lean - 34 * turn
    # Stay wide to read the van. Come in with the turn and keep the
    # sign's leading lip in focus until the back feet find a purchase.
    catch = ease((f - 290) / 30) * (1 - ease((f - 333) / 31))
    scale = 3.52 - 2.12 * open_up - 0.40 * ride + 1.04 * push - 0.38 * lean + 3.85 * catch
    scale *= 1 + 1.28 * chase
    if f > 387:
        # Square up with the lens before the cut. Leave a fraction of
        # a degree on the side plane for the wheels and the door glass.
        align = ease((f-387)/22)
        eye = lerp(eye, 89.9, align)
        height = lerp(height, .1, align)
        scale *= (MATCH_RADIUS/(RADIUS*scale))**align
    # Drift back to show the traffic lanes before tracking the cab into the light.
    settle = ease((f - 220) / 21)
    a, b, c = LIGHT
    if f > LAND:
        # Pick up the cab's speed after touchdown. Let it pull ahead again
        # as the nose breaks away, then catch up along the block first.
        pickup = ease((f - LAND) / 14) - ease((f - LAND - 14) / 20)
        slip = ease((f - 288) / 18) - ease((f - 308) / 24)
        rx -= SPEED * (3.6 * pickup + 1.6 * slip)
        # Stay on the old lane for eight frames. Keep following that
        # same path through the countersteer and meet the lamp on axis.
        rz = skid(f - 8)
    target = (lerp(rx - 43, x + a, chase),
              lerp(ry + 44 * settle - catch * 54 + hop * 57, b, chase),
              lerp(rz, z + c, chase))
    lead = (-95 + 235*ease((f-START)/36))*(1-ease((f-188)/34))
    focus = (746 + 124 * open_up + 90 * chase + lead, 475 - 66 * open_up + 96 * ride - 45 * push + 80 * chase)
    return Lens(eye, height, scale, target, focus)


def paving(g, eye, f, x):
    g.rect(at=(960, 540), width=1930, height=1090, fill="#27224BFF")
    p = plane(g, eye(x, 0, 0), eye.u, eye.w)
    p.path("M-4200 -590 H4200 V2250 H-4200 Z", fill=paint.linear((0, -580), (0, 920), [
        (0, "#54344DFF"), (0.47, "#322A50FF"), (1, "#120E2BFF")
    ]))
    # Butt the edges of alternate impressions together on the road. Keep
    # every joint at the same address while the camera banks and pushes in.
    for index in range(-2, 6):
        left = index * 1790 - x
        if -4270 < left < 2500:
            right = left + 1790
            if index % 2:
                left, right = right, left
            pigment.lay(p, pigment.INDIGO, (left, -580, right, 1140), opacity=.49)
    # The long wet streaks are painted on the street and drift under the cab.
    for spot, color in ((-325, "#70CFDCC2"), (1120, "#F87D557B"), (2504, "#6A8BAF96"),
                        (3210, "#F19D6570"), (4470, "#51849A9C")):
        if abs(spot - x) > 2600:
            continue
        pool = place(p, (spot - x, -480))
        reflection = ("M-710 -107 L371 -136 Q682 187 1043 472 L1307 679 "
                      "L683 877 Q-132 214 -710 -107 Z")
        pool.path(reflection, fill=paint.linear((0, -59), (291, 817), [
            (0, color), (1, "#CF93AC00")]))
        pigment.lay(pool, pigment.CARBON, (-735, -141, 1320, 895),
                    opacity=.36, mask=reflection)
        for i in range(6):
            r = place(pool, (i * 99 + 126 * math.sin(i * 8), 33 + i * 118))
            r.path("M-172 -19 Q-115 -5 -19 -13 L-66 -6 L36 0 L16 6 Z "
                   "M78 5 L131 5 L122 10 L231 18 L142 22 Z", fill="#FFEDC52A")
    p.path("M-4150 157 L4200 151 L4200 163 L-4140 164 Z "
           "M-4150 177 L4200 176 L4200 180 L-4140 184 Z", fill="#F1C37794")
    p.path("M-4150 -583 L4200 -578 L4200 -557 L-4140 -552 Z", fill="#190E2CFF")
    for junction in (503, 3088):
        v = junction - x
        if -2100 < v < 2100:
            for j in range(9):
                bar = place(p, (v, -547 + j * 132))
                stripe = "M-108 1 Q10 -4 126 -5 L122 58 L-102 64 Z"
                bar.path(stripe, fill="#D8C0A93F")
                v0 = 657 + j * 43
                dry = pigment.cut(pigment.CREAM, (23, v0, 597, v0 + 143))
                pigment.lay(bar, dry, (-111, -8, 130, 67), opacity=.16, mask=stripe)
                bar.path("M-104 61 Q-49 47 93 59 L-65 55 Z", fill="#33284F6A")
    if f < 397:
        # Building fronts stand on the kerb, all on a second, vertical plane.
        pan = max(0, min(4250, x * 0.8 + 625))
        wall = plane(
            g,
            eye((pan - 2150) / 0.8, -675 / 0.8, -579),
            tuple(i / 0.8 for i in eye.u),
            tuple(i / 0.8 for i in eye.v),
        )
        boulevard(wall, f, pan, width=4000)


def beam(g, eye, x, z, f):
    """The pool lies on the asphalt. The visible beam starts above it."""
    catch = ease((f - 342) / 44)
    pool = plane(g, eye(x + 146, 0, z), eye.u, eye.w)
    glow = place(pool, (0, 0), -4, 198, 60 + 51 * catch)
    glow.circle(at=(0, 0), r=1, fill=paint.radial((0, 0), 1, [
        (0, "#FFE6669D"), (0.42, "#FBBF5254"), (1, "#FF8F4300")
    ])).transform(opacity=0.32 + 0.68 * catch)
    pool.path("M-125 2 Q-67 -8 24 5 Q-16 -6 118 9 L58 14 Q-41 8 -125 2 Z "
              "M-7 19 L158 25 Q86 31 -7 19 Z", fill="#FFF9A860").transform(opacity=catch)
    at = eye(x, -90, z)
    spill(g, .78, 13).polygon([eye(x, -106, z - 17), eye(x + 681, -98, z - 159),
               eye(x + 670, 0, z + 161), eye(x, -72, z + 17)],
              fill=paint.linear(at, eye(x + 658, -42, z), [
                  (0, "#FFF4A170"), (0.49, "#FFF48F2B"), (1, "#FFE08E00")
              ]))


def lane(g, c, f, depth, origin, speed, cars, spacing=1110):
    for i in range(-8, 13):
        a = origin + spacing * i + (f - LAND) * speed
        u, v = c(a, -110, depth)
        if not -430 * c.scale < u < 1920 + 430 * c.scale or not -450 * c.scale < v < 1080 + 450 * c.scale:
            continue
        car = cars[i % len(cars)]
        face = 1 if speed > 0 else -1
        vehicle(g, c, car, a, depth, speed * (f - LAND), face)


def moving_lane(g, c, f, x):
    # The moving van eases off before the crossing, runs alongside the
    # taxi for a few beats and pulls ahead when the road clears.
    def run(t, duration, acceleration):
        # Distance gained while accelerating, then continuing at speed.
        active = max(0, min(t, duration))
        return acceleration * active * (t - active / 2)

    truck = x + 421 - 6 * (f - 250) + run(249 - f, 18, 5 / 18)
    truck += run(f - 269, 60, 0.28) + run(f - 301, 24, 0.52)
    depth = -444
    # The van starts at the light, entirely beyond the opening frame.
    truck += run(227 - f, 42, 6.5 / 42)
    moving_van(g, c, truck, depth)
    for i in (-1, 1):
        a = truck + 1930 * i
        vehicle(g, c, "coupe", a, depth, a)


def billing(pole, f):
    """The landing trips a row of split-flap letters in the plane of the sign."""
    width, role = lettering.line("A FILM BY", 19, 8, label=True)
    for i, glyph in enumerate(role):
        ink = place(pole, (237-width/2+glyph.x, 24))
        lettering.print_letter(ink, glyph, 19, i, "#FFBE69FF", pigment.OCHRE, .57)

    height = 56
    width, name = lettering.line("UNIVERSE", height, 6, cutouts=True)
    for i, glyph in enumerate(name):
        # A short wave runs ahead of the paws. The upper edge catches
        # light first, then each letter seats with a small rebound.
        t = f - START - (0, 2, 4, 6, 7, 8, 10, 12)[i]
        if t < 0:
            continue
        angle = (82, 57, 24, -13, 7, 0)[min(t, 5)]
        a = math.radians(angle)
        x = 237-width/2+glyph.x
        face = place(pole, (x, 111-4*math.sin(a)), sy=math.cos(a))
        ink = place(face, (0, -height))
        lettering.print_letter(ink, glyph, height, i, PEARL, pigment.CREAM, .77)


def signpost(g, c, f):

    pole = plane(g, c(-904, SIGN_Y, 86), c.u, c.v)
    pole.path("M-14 2 H14 L24 636 H-26 Z", fill=NIGHT)
    pole.path("M14 157 L24 636 L13 635 L8 182 Z", fill="#4C3960FF")
    plaque = ("M-44 17 Q-46 -3 -23 0 Q311 -3 500 0 Q523 1 521 23 "
              "L522 116 Q521 139 499 136 L-26 139 Q-47 139 -44 119 Z")
    pole.path(plaque, fill=paint.linear((-13, 5), (106, 156), [(0, "#184761FF"), (1, "#120E29FF")]))
    pigment.lay(pole, pigment.JADE, (-51, -8, 530, 148), opacity=.42, mask=plaque)
    pole.path("M-21 11 Q132 8 495 11 Q509 10 510 21 L511 113 Q512 126 499 125 "
              "L-21 128 Q-35 128 -34 116 L-34 24 Q-34 10 -21 11 Z").stroke("#F6D9A7FF", width=2.8)
    for a in (-19, 494):
        pole.circle(at=(a, 69), r=4, fill="#78A2A6FF")
    # The folded lip catches a narrow edge of the sky under the paws.
    pole.path("M-37 0 L515 0 L515 3 L-37 7 Z", fill="#41657AFF")
    pole.path("M-31 8 L105 6 L64 59 L67 43 L25 118 L30 101 L10 135 L-40 127 Z",
              fill="#7497C524")
    billing(pole, f)


def traffic(g, f, passenger=True):
    """Hold the wide shot until the cab turns."""
    x, z, (rx, ry, rz), hop = route(f)
    c = camera(f)
    paving(g, c, f, x)
    moving_lane(g, c, f, x)
    cab = c.steering(x, z, cab_mount.HEADING.at(f))
    for dz in (-83, 83):
        beam(g, cab, x + 310, z + dz, f)
    vehicle(g, cab, "cab", x, z, x)
    if f < 268:
        signpost(g, c, f)
    # The roof and the sign have different heights. Keep the paws in
    # contact with whichever surface is underneath them.
    if passenger and f < 387:
        speed = ease((f - DASH) / 4) * ease((PLANT - f) / 4)
        speed += ease((f - 200) / 5) * (1 - ease((f - 225) / 3))
        if f >= LAND - 6:
            cab_mount.shadow(g, f, cab, x, z)
        if f >= LAND:
            mouse_cast.ride(g, f, cab, x, z)
        else:
            q = place(g, c(rx, ry, rz), 0, c.scale, c.scale)
            if f <= TAKEOFF:
                mouse_cast.rat(q, f, c.theta, pace=ease((f-START)/5)*(1-ease((f-199)/3)),
                    pitch=c.sin, poses=sign_poses(f))
            else:
                mouse_cast.rat(q, f, c.theta, pace=speed, pitch=c.sin)
    if f < 401:
        lane(g, c, f, 358, 814, -18, ("sedan", "coupe", "van"), 1340)
        lane(g, c, f, 694, 28, -23, ("coupe", "sedan"), 1820)
    # The far lamp glances across the filter before the near one
    # comes on axis. The road beams stay in the street projection.
    far = cab(x + LIGHT[0], LIGHT[1], z - LIGHT[2])
    near = cab(x + LIGHT[0], LIGHT[1], z + LIGHT[2])
    streak(g, far, .78*(ease((f-363)/14)-ease((f-378)/10)), 1.03)
    through_glass(g, f, near, RADIUS*cab.scale)
