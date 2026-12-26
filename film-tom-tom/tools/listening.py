"""The mouse lifts off his wrists, turns on his heels and listens.

Angles are bearings from the right profile. The chest turns about a fixed
pelvis. The head can look over either shoulder without turning the feet.
"""
import math

from cutouts import place
from mouse_angles import Pose, draw
from rat_motion import aperture
from rig import Chan
from transitions import ease


def stand(g, f, rise, turn, gaze, *, look=0, tilt=0, flick=0, glance=(0,0),
          pitch=0, reach=0, blue=0, darkness=False, breath=0, take=0, ears=0,
          curl=0, sniff=0):
    """Register the standing drawing on the runner’s heel line.

    Keep the heels in place as the nose leads the turn. A slight lean
    carries the chest past the hips before the forepaws take the weight.
    The opening shadow uses the same head position and lids as the reveal.
    """
    lean = math.degrees(math.atan2(reach * math.cos(turn), 37 + 31 * rise))
    root = place(g, (-61, 0), lean, .25, .25)
    actor = Pose(
        turn, rise, gaze, pitch=pitch, look=look, cock=tilt-lean,
        blink=1-aperture(f), glance=.54*glance[0], glance_y=glance[1], take=take,
        twitch=flick/23, fold=ears, sweep=curl, inhale=4*breath, sniff=sniff,
    )
    draw(root, actor, eyes_only=darkness)


# The first line of dialogue is just the two eyes. Keep the very same
# marks as the tank clears, including the opening of the lids on frame 16.
SIGHT = Chan(0).keys([(5,0),(8,-1.82,"out"),(13,-1.82),(16,2.15,"out"),
                      (26,2.15),(33,1.64),(42,.35),(54,.35),(58,.9)])
LIDS = Chan(-.22).keys([(5,-.22),(10,-.82),(12,-.68),(16,.55,"out"),(21,.25),
                      (27,.17),(30,-.61),(35,.83),(42,.2),(58,.2),
                      (62,-.79),(65,0)])
COCK = Chan(0).keys([(19,0),(25,24),(28,18),(31,-9),(35,17),(40,-23),(44,6),
                      (48,0),(55,0),(58,15),(63,-19),(65,0)])
TIP = Chan(0).keys([(32,0),(44,1,"out"),(50,.74),(57,.74),(65,0)])


def curious(g,f, *, shadow=False):
    # Look, coil, then unfurl from the tail end. Settle on a clean profile
    # and let the one ear catch the next sound while the feet are still.
    turn = math.pi/2*(1-ease((f-32)/10))
    gaze = math.pi/2*(1-ease((f-29)/8))
    rise = 1-.19*ease(1-abs(f-31)/5)-ease((f-57)/8)
    tilt = Chan(0).keys([(4,0),(9,-7),(18,-4),(24,12),(30,10),(40,0)]).at(f)
    look = Chan(0).keys([(14,0),(20,-14),(25,-12),(28,0),(31,8),(37,-26),(42,-10),(46,-14),(55,-14),
                         (62,11),(65,0)]).at(f)
    lean = Chan(0).keys([(31,0),(35,-3),(41,3),(55,3),(58,-3),(63,6),(65,0)]).at(f)
    ears = .53*ease(1-abs(f-32)/4) + .64*ease(1-abs(f-63)/4)
    inhale = 4*ease(1-abs(f-38)/5) + .72*math.sin(f*.24)+1.4*ease((f-19)/10)
    sniff = sum(ease(1-abs(f-t)/2) for t in (45,49,54))
    # Keep the pupils above the lower lids during the opening search.
    sight_y = -.88+.26*ease((f-20)/5)+1.98*ease((f-54)/4)
    stand(g,f,rise,turn,gaze,tilt=tilt,flick=COCK.at(f),darkness=shadow,sniff=sniff,
          look=look, reach=lean, take=LIDS.at(f), ears=ears, breath=rise*inhale, curl=TIP.at(f),
          glance=(SIGHT.at(f),sight_y))


def billing(g, f):
    # On the last letter the nose goes back over the left shoulder.
    # Keep the toes on the lip. The ears hear the next room before he turns.
    rise = ease((f-907)/5)*(1-ease((f-926)/5))
    turn = -2.84*ease((f-908)/7)*(1-ease((f-924)/6))
    face = Chan(0).keys([(907,0),(910,-1.35),(913,-2.91),(916,-2.72),
                         (923,-2.72),(925,-2.86),(929,0)]).at(f)
    gaze = Chan(0).keys([(907,0),(910,-26),(913,-52),(916,-38),(921,-38),
                         (924,-48),(928,-14),(931,0)]).at(f)
    listen = ease(1-abs(f-924)/3)
    stretch = ease(1-abs(f-913)/3)
    sniff = .7*ease(1-abs(f-919)/2)
    stand(g, f, rise, turn, face, look=gaze,sniff=sniff,
          tilt=-5*rise, breath=rise*(.8*math.sin(f*.46)+1.3+4*stretch),
          flick=rise*(25*listen-13*stretch), glance=(.35,-1.1*rise),
          blue=1, curl=.6*rise, take=.48*rise+.5*stretch, ears=.75*listen)
