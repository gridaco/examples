"""City Heat, uncut. Frame numbers here are the original recording at 24 fps."""
from bisect import bisect_right

import bandstand
import blue_room
import carriage
import horns
import lookout
import spotlight
import tenor
from cutouts import place
from rig import Chan
from transitions import ease


# Give the ascending reply to the trumpet. Move from the valves to the
# bell across the three short attacks before the break in the band.
LEAD = Chan(6).keys([(519, 7.5), (525, 8), (531, 9), (538, 10),
                     (548, 13.67), (556, 15), (563, 16)], ease="lin")


def brass(g, f):
    u = ease((f-519)/44)
    z = 3.38 + .24*u
    angle = -4 + 6*u
    lens = place(g, (960, 540), angle, z, z)
    stage = place(lens, (-2028-62*u, -302-31*u))
    blue_room.curtains(stage)
    bandstand.wing(stage, f)
    bandstand.spot(stage, (1936, 906), f, True)
    horns.trumpet(place(stage, (1936, 906), 0, 1.025, 1.025), LEAD.at(f))


# The brass cuts off at 579. Inhale in the space before the exposed
# pickup at 594 and bend all the way down on the sustained note at 606.
BREATH = Chan(530).keys([(576,530), (594,536), (600,542), (606,550),
                         (615,570)], ease="lin")


def reed(g, f):
    tenor.play(g, BREATH.at(f))


# Keep the full camera pull out of the lamp. Accelerate the approach,
# then catch the turn, the skirt and the heel on successive accents.
LIGHT = Chan(624).keys([(706,624), (712,632), (718,650), (731,666)], ease="lin")
TURN = Chan(12).keys([(731,12), (738,14), (750,16), (763,18), (772,20.5),
                      (776,22), (782,23.35), (785,24)], ease="lin")


def light(g, f):
    spotlight.pickup(g, LIGHT.at(f))


def dance(g, f):
    spotlight.stage(g, TURN.at(f))


# Recover the half-beat before the page tears by tightening the spaces
# between strikes. Keep every key impact, return and paper contact.
QUICK = (1062, 1069, 1076, 1081, 1094, 1100, 1107, 1113, 1119, 1125, 1139, 1142)
assert not set(QUICK).intersection(carriage.IMPACTS)
PICKUPS = tuple(frame-i for i,frame in enumerate(QUICK))


def desk(g, f):
    carriage.desk(g, f+bisect_right(PICKUPS, f), exposure=f)


def opening(g, f):
    lookout.opening(g, max(0, f-2))
