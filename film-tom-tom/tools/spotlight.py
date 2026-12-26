"""A single pool of light. Follow the dancer’s heel down to the ivory."""

import math

import ivories
import mouse_cast
import pendant
import pigment
import solo
from common import alpha
from cutouts import place
from drawing import paint
from rig import Chan
from transitions import ease


# Her wrist rises through the light. Back out along the diagonal from
# the palm to the head for the first sax lift.
BEAT = Chan(7).keys([
    (623, 7), (633, 8), (641, 9), (650, 10), (658, 11),
    (666, 12), (681, 14), (698, 16), (716, 18),
    (734, 20.5), (747, 22), (756, 23.35), (762, 24),
], ease="lin")
LENS = Chan((1270, 2650, 3.38)).keys([
    (7, (1270, 2650, 3.38)), (9.83, (1292, 2790, 3.62)),
    (10, (1292, 2790, 3.62)), (12, (1144, 962, 1.05), "io3"),
    (14, (851, 947, 1.10)), (16.45, (950, 905, 1.09)),
    (18, (1187, 938, 1.18)), (20, (1092, 965, 1.26)),
    (22, (1058, 936, 1.17)), (24, (1086, 950, 1.16)),
])
DISC = ("M-412 -10 C-409 -251 -227 -417 11 -412 C243 -406 411 -234 414 6 "
        "C417 245 214 409 -7 413 C-253 418 -418 204 -412 -10 Z")
CREAM, EDGE = "#FFF1B2FF", "#FFAD32FF"


def pool(g, h, slide, reach):
    centre, edge = CREAM, EDGE
    x = slide + 29*math.sin(h*.56)
    y = -361 - math.cos(.59*h)*14
    beam = place(g, (x, y), -9+6*math.sin(.43*h), reach, reach)
    beam.circle(at=(0, 0), r=551, fill=paint.radial((0, 0), 550,
                [(0, alpha(edge, .64)), (.7, alpha(edge, .33)), (1, alpha(edge, 0))]))
    beam.path(DISC, fill=paint.radial((-72, -29), 507,
              [(0, centre), (.61, centre), (1, edge)]))
    pigment.lay(beam, pigment.CREAM, (-436, -429, 439, 431), mask=DISC, turn=1, opacity=.52)
    beam.path("M-385 -137 Q-268 -417 18 -402 Q-249 -384 -385 -137 Z "
              "M-360 -208 Q-284 -341 -132 -386 Q-283 -329 -360 -208 Z "
              "M298 274 Q386 168 406 51 Q395 199 298 274 Z", fill=alpha(centre, .82))


def boards(g):
    g.path("M-2050 -37 Q-624 -25 24 -38 T1950 -35 V640 H-2050 Z", fill="#100D23FF")
    g.path("M-164 -34 Q68 -37 189 -38 L761 360 H-623 Z",
           fill=paint.linear((0, -40), (0, 281), [
               (0, alpha(EDGE, .84)), (.45, alpha(EDGE, .28)), (1, alpha(EDGE, 0))]))
    g.path("M-162 -32 L-349 162 L-152 -23 Z M173 -36 L247 30 L154 -28 Z",
           fill=alpha(CREAM, .73))
    g.path("M-274 4 C-230 -37 289 -24 297 2 Q231 41 -170 23 Q-284 20 -274 4 Z",
           fill=alpha(CREAM, .63))
    pigment.lay(g, pigment.INDIGO, (-1410, -32, 1430, 481), opacity=.31)


def stage(g, beat, frame=None, *, view=None, floor=None, heels=True):
    x, y, z = view or LENS.at(beat)
    g.path("M-5 -5 H1925 V1085 H-5 Z", fill=paint.radial((942, 676), 1174, [
        (0, "#49173CFF"), (.6, "#24102FFF"), (1, "#08081FFF")]))
    pigment.lay(g, pigment.INDIGO, (-81, -220, 2051, 1291), opacity=.29)
    scene = place(g, (x, y), 0, z, z)
    tilt = -7 + math.sin(beat*.29)*18
    rake = place(scene, (36, 0), tilt)
    rake.path("M-345 4 L-41 -1382 L107 -1394 L315 3 Z M-422 5 L-80 -1258 L-380 -6 Z",
              fill=paint.linear((0, -1027), (0, 0), [(0, "#FFD58814"), (1, "#FF773575")]))
    release = ease((beat-19.25)/2.65)
    pool(scene, beat, 150*release, 1-.23*release)
    boards(scene)
    if floor:
        floor()
        scene = place(g, (x, y), 0, z, z)
    if frame is not None:
        pendant.room(g, frame)
        # The room was drawn in front of the stage. Put the same actor
        # back in front of both as the pool of light takes over.
        scene = place(g, (x, y), 0, z, z)
    if not heels:
        return  # Only the lifted shoe remains in frame.
    # One cast shadow sweeps over the footlights as she changes support.
    for shoe in (() if floor else (solo.LEFT, solo.RIGHT)):
        a, lift, _ = shoe.at(beat)
        if lift < 32:
            root = place(scene.group(opacity=.64*(1-lift/32)), (a, 0))
            dx = a*1.4-265*math.sin((beat-10)*.59)
            root.path(f"M-32 0 L14 0 L{dx+73} 240 L{dx-128} 263 Z", fill="#210F2CFF")
    if not floor:
        scene.path("M-191 3 Q-10 -7 162 -2 Q19 12 -191 3 Z", fill="#10092093")
    solo.dance(scene, beat, right=not floor)


def pickup(g, f):
    if f < 650:
        pendant.room(g, f)
        beat = BEAT.at(f)
        x, y, z = LENS.at(beat)
        solo.dance(place(g, (x, y), 0, z, z), beat)
    else:
        stage(g, BEAT.at(f), f)


def riff(g, f):
    ivories.play(g, f, stage, mouse_cast.duck)
