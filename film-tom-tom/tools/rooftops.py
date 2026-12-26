"""The attic, the sign and the TV window share one long ledge."""

import cutouts
import terrier
import orbit
from common import INK, CUT
from rig import Chan
from transitions import ease

WINDOW = 3750
SILL = 864


def run(f):
    """Fast on the roofs. Briefly hesitate at the edge before the leap."""
    if f < 677:
        x = -208+212*ease((f-668)/9)
    elif f < 684:
        x = 4 + 10*ease((f-677)/7)
    elif f <= 700:
        x = 14 + 586*((f-684)/16)**1.32
    elif f <= 720:
        x = 600 + (f-700)*36
    elif f <= 750:
        x = 1320 + (f-720)*40
    elif f <= 788:
        x = 2520 + (f-750)*22
    else:
        x = 3356 + (f-788)*28
    # A running leap across the gap between the parapet and a cable.
    y = SILL - 10*ease((f-801)/6)
    if 691 < f < 700:
        y -= 103 * (f-691) * (700-f) / 20.25
    if 700 < f <= 720:
        y += orbit.sag(orbit.LENGTH+x-1320)
    if 690 <= f and f%6 in (2,3):
        y -= 2
    return x,y


def living_room(g, f):
    """Spill a second pool of TV light across the shoes behind the rat."""
    cutouts.tv(g, f)
    amount = 1-ease((f-CUT["tv"])/10)
    if amount:
        g.path("M-20 616 L409 693 L420 860 L-20 881 Z",fill="#599EE1FF").transform(opacity=.52*amount)
    terrier.dog(g, f)


def camera(f):
    # Start with a full length portrait, dive after the paper, run at paw
    # height and crane up just far enough to read the cinema's marquee.
    x,y = run(f)
    if f <= 685:
        return Chan((256,431,1.11)).keys([
            (655,(256,431,1.11)), (667,(163,336,1.64)), (673,(81,547,2.65),"in"),
            (679,(-24,806,5.1),"out"), (685,(58,805,5.1))]).at(f)
    if f < 720:
        a = ease((f-685)/10)
        b = ease((f-696)/24)
        follow = 66*ease((f-695)/11)*(1-ease((f-709)/11))
        return x+30+121*a, 805-54*a-52*b+follow, 5.1-1.62*a-1.46*b
    if f < 749:
        u = (f-720)/29
        return 1471+829*(1-(1-u)**1.45), 699-89*ease(u), 2.02*(.814/2.02)**ease(u)
    if f < 786:
        return 2300+(f-749)*.56, 610-.26*(f-749), .814+.0006*(f-749)
    # Keep the rat in view as we leave the marquee. Its pursuer is asleep
    # below the set at the far end of the sill.
    u = ease((f-786)/24)
    z = .836*(5.12/.836)**u
    screen_x = 829 - (829 + 90*5.12)*u
    return x - screen_x/z, 600.38+(764-600.38)*u, z


def cable(g, takeoff):
    # Match the projected wire at either end of the travelling shot.
    start = 600 if takeoff else 600-orbit.DELTA
    pts = [(start+x,864+orbit.sag(x)) for x in range(0,orbit.LENGTH+1,16)]
    g.polygon(pts+[(x,y+18) for x,y in reversed(pts)],fill=INK)
    g.polygon(pts+[(x,y+1.8) for x,y in reversed(pts)],fill="#A5504DFF")
    if takeoff:
        g.path("M588 1146 L584 859 L623 862 L615 1160 Z",fill=INK)
