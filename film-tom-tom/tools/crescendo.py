"""Two horizontal cuts in the outside columns of the final triptych."""

import blue_room
import curtain
import cutouts
import horns
import pigment
import rooftops
from cast import CLICKS
from cutouts import edge, place
from drawing import paint
from rig import Chan
from taxi import Lens
from transitions import ease

# City Heat. Open just before the attacks at picture frames 1524 and 1543.
START, BRASS = CLICKS[2]-3, CLICKS[3]+3
TURN = curtain.TURN
# The first slit accelerates up from the floor. The answering cut hangs
# for two frames before the weight of the horn drops the upper border.
FLOOR = Chan(0).keys([(467,0), (468,43), (469,95), (471,251), (472,259),
                      (476,226), (481,236), (489,230)])
CEILING = Chan(0).keys([(484,0), (485,69), (487,129), (490,295, "in"),
                        (494,259), (499,268)])
PHRASE = Chan(7.25).keys([(BRASS,7.25), (490,8), (500,10), (508,11.75),
                          (516,13.67), (521,15), (527,16), (535,18)], ease="lin")

# Map a whole walking bass line into the coda, before the original solo's
# spin and freeze. Keep the string's recoil drawings on single exposures.
PLUCKS = (421,434,446,458,471,481,490,500,508,516,525,534)


def bass_pose(f):
    for i, (start, stop) in enumerate(zip(PLUCKS, PLUCKS[1:])):
        if f < stop:
            phase = max(0, f-start)
            if phase > 4:
                phase = 4 + round((phase-4)*(cutouts.BEAT-4)/(stop-start-4))
            return cutouts.FIRST_NOTE + (i % 8)*cutouts.BEAT + phase
    return cutouts.FIRST_NOTE + 3*cutouts.BEAT + f-PLUCKS[-1]


def trumpet(g, f):
    g.path("M-10 -10 H522 V310 H-10 Z", fill=paint.radial((225, 182), 324, [
        (0, "#994461FF"), (1, "#271333FF")]))
    pigment.lay(g, pigment.WINE, (-12, -12, 524, 310), opacity=.37, turn=1)
    beat = PHRASE.at(f)
    _, dip, sway, pitch = horns.BRASS.at(beat)
    # The bell leads the entrance. Keep some of the lift and lateral
    # movement in the frame when the player takes a second breath.
    entry = 1-ease((f-BRASS)/7)
    lens = place(g, (253-310*entry, 144-100*entry), -2-.35*max(0, pitch), 1.09, 1.09)
    horns.trumpet(place(lens, (-116-.46*sway, 572-.45*dip-1.3*pitch)), beat)


# (contact frame, white key, digit from thumb to little finger).
# Shift the whole hand between phrases and keep each fingertip on its
# own key through the attack. The wrist follows the change of register.
RUN = ((471,-3,0), (474,-1,2), (476,0,3), (481,1,3), (484,2,4),
       (490,0,1), (493,2,3), (496,1,2), (500,-1,1), (504,-2,0),
       (508,0,3), (511,-2,1), (515,-1,2), (518,1,3), (521,2,4),
       (525,0,1), (529,1,2), (534,3,4))
REGISTER = Chan(-3).keys([(t,key-digit) for t,key,digit in RUN])


def piano(g, f):
    g.path("M-8 -10 H520 V260 H-8 Z", fill="#2F1128FF")
    lens = Lens(-4, 54, 1.56, (0, 0, -60), (250, 116))
    presses = {key: ease(1-abs(f-t)/(2 if f<t else 4))
               for t,key,_ in RUN if -2 < f-t < 4}
    for i in range(-5, 5):
        blue_room.ivory(g, lens, i, presses.get(i, 0))
    for i in range(-5, 5):
        if i % 7 in (0, 1, 3, 4, 5):
            blue_room.ebony(g, lens, i*48+31)

    palm = lens(48*(REGISTER.at(f-1.4)+2)+23, 0, 15)[0]
    wrist = 178 + 9*max(presses.values(), default=0) + 58*(1-ease((f-467)/4))
    ink = "#170D21FF"
    for i, (root, depth) in enumerate(zip((-88,-62,-12,38,81),(-54,-82,-96,-76,-59))):
        reach = max(ease(1-abs(f-t)/(3 if f<t else 4)) for t,_,d in RUN if d==i)
        key = 48*(REGISTER.at(f)+i)+23
        x,y = lens(key, 8*reach, depth)
        x += (palm-x)*.29*(1-reach)
        y += 23*(1-reach) + 48*(1-ease((f-467)/4))
        # Shorten the shadow to contact as each finger straightens.
        g.ellipse(at=(x+6, y+17-13*reach), rx=21, ry=11, fill="#53233D54")
        finger = place(g,(x,y))
        dx,dy = palm+root-x,wrist-y
        w = (20,17,18,16,13)[i]
        bend = (22,9,3,-6,-12)[i]*(1-.55*reach)
        finger.path(f"M{-w} 14 C{-w} -6 {w-3} -9 {w} 11 "
                    f"Q{w+dx*.45+bend} {dy*.5} {dx+w+9} {dy+38} "
                    f"L{dx-w-10} {dy+38} Q{dx*.4-w-3+bend} {dy*.43} {-w} 14 Z", fill=ink)
        finger.path(f"M{-w} 15 C{-w} -6 {w-3} -9 {w} 11 Q0 -4 {-w} 15 Z",fill="#BF5E43FF")
    hand = place(g, (palm,wrist))
    hand.path("M-105 75 Q-126 26 -84 -7 Q-27 -42 68 -15 Q109 -9 110 55 L86 145 H-66 Z",fill=ink)


# Column, pickup relative to TURN, travel time, screen-space displacement.
# Peel the inserts back through their entry edges, then clear the sides
# in the same left/right rhythm. The last drop uncovers the lettering.
EXITS = {
    "piano":   (-1, -8, 6,    0,  310),
    "trumpet": ( 1, -5, 6,    0, -360),
    "bass":    (-1, -2, 7, -670,    0),
    "viewer":  ( 1,  1, 7,  670,    0),
    "clock":   ( 0,  4, 8,    0, 1060),
}


def panel(scene, f, name):
    slot, pickup, duration, dx, dy = EXITS[name]
    u = max(0, min(1, (f-TURN-pickup)/duration))
    pull = u*u*(1.45-.45*u)
    return scene.group(at=(960+618*slot+dx*pull, 540+dy*pull), pivot=(0, 0))


def play(scene, f, station):
    """Keep the clock intact. Open the piano below and the horn above."""
    if f >= TURN:
        curtain.credit(scene, f)

    def paper(name):
        layer = panel(scene, f, name)
        return place(layer, (-292.5, -497), 0, 585/512, 994/864)

    def window(layer, points, seed):
        cell = layer.group()
        cell.mask().path(edge(points, seed, f, 1.1))
        return cell

    lower, upper = FLOOR.at(f), CEILING.at(f)
    a, b = 862-lower, 18+upper
    if lower > 27:
        low = window(paper("piano"), [(0,a+27),(511,a+24),(512,861),(0,863)], 48)
        piano(place(low, (0, a+24)), f)
    if upper > 27:
        high = window(paper("trumpet"), [(10,24),(511,2),(510,b-27),(7,b-23)], 49)
        trumpet(high, f)

    lhs = window(paper("bass"), [(6,17),(509,0),(512,a-1),(0,a+1)], 7)
    rhs = window(paper("viewer"), [(8,b+5),(511,b-5),(504,859),(0,863)], 9)
    # Keep the performers in their own rooms through the final chord.
    height = a
    stage = lhs
    stage.path("M-10 -28 H530 V900 H-10 Z", fill="#810817FF")
    stage.path(edge([(263,-36),(320,-36),(647,height+28),(-179,height+28)], 22, f),
               fill=cutouts.RED)
    # Follow the moving floor with both shoes and the end pin planted.
    z = height/862
    cutouts.bass(place(stage, (256*(1-z), 0), 0, z, z),
                 bass_pose(f), backdrop=False)

    station(panel(scene, f, "clock"), f)
    rooftops.living_room(rhs, f)
