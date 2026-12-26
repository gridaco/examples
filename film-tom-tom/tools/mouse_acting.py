"""A gap in the roof. One performance on a separate actor, with no sound.

The lead is the ear on the first impulse, the nose on the second, and the
hips on the last. No default breathing loop. Stillness is a choice here.
"""

import json

from drawing import n
import mouse_breakdowns as keys
import pigment

LENGTH = 168
JUMP = 94
SCALE = 1.58
X = 380
Y = 736


# Times are exposures at 24 fps. Most holds are broken by a single action.
# On the second flinch the ears fold back and stay folded for takeoff.
# fmt: off
TRACKS = dict(
    peer=[(0,.44),(3,.58),(8,.67),(13,.62),(15,.69),(17,.69),(19,.32),(21,0),
          (68,0),(71,.19),(75,.71),(78,.83),(82,.89),(84,.98),(86,1),
          (88,.94),(90,.33),(93,0),(145,0)],
    point=[(0,0),(16,0),(19,.38),(21,1),(23,.9),(28,.88),(31,.78),
           (34,.31),(36,0),(58,0),(62,.46),(65,.95),(69,.05),(72,0),
           (144,0),(147,.21),(151,.84),(154,.66),(163,.66),(167,.7)],
    rise=[(0,0),(28,0),(31,.29),(33,.50),(36,.9),(38,1),(42,.93),
          (48,.965),(51,.97),(56,.99),(58,.96),(61,.72),(66,.2),(69,0)],
    bow=[(0,0),(43,0),(46,.22),(47,.18),(51,.19),(54,.84),(56,.95),(59,1),
         (61,.72),(65,0)],
    flinch=[(0,0),(60,0),(63,.1),(66,1),(69,.85),(72,.25),(75,0),
            (88,0),(90,.37),(93,.97),(94,.94),(95,.36),(96,0)],
    listen=[(0,.09),(13,.18),(15,1),(17,.58),(20,.86),(24,.66),
            (34,.41),(38,.29),(42,.83),(48,.67),(53,.85),(60,.74),(64,0),
            (70,.08),(73,.83),(77,.46),(88,.23),(92,0),(110,0),
            (116,.26),(124,.05),(142,.04),(144,1),(146,.54),(153,.78),(162,.69)],
    twitch=[(0,.12),(8,.07),(9,.4),(12,.12),(17,.11),(19,1),(22,.32),
            (25,.55),(30,.42),(35,0),(38,.17),(41,.84),(44,.53),(52,.47),
            (56,.89),(60,.76),(64,0),(70,0),(74,.45),(76,.29),(85,.18),
            (90,.11),(92,0),(112,0),(114,.43),(118,.27),(124,.06),(129,.24),(132,.05),(135,.16),(138,.04),(142,.06),(146,.9),
            (149,.46),(153,.68),(160,.54),(164,.78),(166,.45)],
    fold=[(0,0),(31,0),(34,.39),(40,0),(61,0),(65,.88),(68,1),(73,.19),
          (81,0),(88,0),(92,.98),(97,.5),(100,.99),(105,.74),(109,.45),
          (111,1),(115,.28),(120,0)],
    blink=[(0,0),(30,0),(31,.66),(32,1),(33,.53),(34,0),
           (63,0),(64,1),(65,1),(67,0),(109,0),(111,1),(113,.37),(114,0),(124,0),(127,1),
           (138,1),(140,.32),(141,0),(145,0)],
    nod=[(0,.33),(4,.55),(9,.41),(14,.53),(18,.68),(21,0),(29,0),
         (32,.5),(36,0),(42,.08),(46,.33),(48,.19),(52,.24),(56,.91),
         (62,.8),(67,.08),(71,.15),(75,.64),(81,.41),(85,.76),(89,.15),
         (92,0),(115,0),(118,.67),(121,.52),(124,0),(150,0),
         (155,.16),(161,.12),(164,0)],
    sniff=[(0,0),(3,0),(4,1),(6,0),(8,.81),(10,0),(14,0),(15,.65),(17,0),
           (22,0),(23,.66),(25,0),(37,0),(39,.95),(41,.08),(43,.56),(45,0),
           (76,0),(77,1),(79,0),(81,.62),(83,0),(85,.87),(87,0),
           (116,0),(117,.73),(120,0),(153,0),(154,.85),(156,0),(158,.55),(160,0)],
    glance=[(0,.24),(8,.07),(14,.08),(16,.55),(20,0),(38,0),(40,.43),(44,.41),
            (46,.17),(49,.18),(51,0),(63,0),(66,.24),(70,.12),(73,0),(140,0),(142,.48),(145,.36),(149,0)],
    sweep=[(0,.18),(6,.04),(17,.1),(24,.76),(29,.42),(36,.14),(41,.98),
           (49,.21),(57,.17),(65,0),(69,.95),(75,.42),(82,.18),(87,.2),
           (91,.68),(94,0),(115,0),(120,.62),(127,.22),(131,.12),(142,.29),
           (151,.79),(160,.09),(167,.12)],
    # Two small elliptical washes. The next one stops on the sound.
    wash=[(0,0),(117,0),(119,.09),(122,.73),(125,1),(143,1),
          (146,.94),(149,.42),(151,0)],
    wipe=[(0,0),(125,0),(127,.73),(128,.87),(130,.12),(132,.09),
          (134,.97),(135,1),(137,.19),(139,.05),(141,.50),(143,.41),(146,.36),
          (148,.04),(149,0)],
    bound=[(0,0),(JUMP,0),(JUMP+keys.BOUND_END,1),(LENGTH-1,1)]
)


# fmt: on

# The contact drawings determine horizontal travel. During free flight
# the body follows an arc between the hind toe and the landing wrist.
TRAVEL = [(0, X)] + [(JUMP + f, X + dx * SCALE) for f, _, dx in keys.BOUND]
ARC = [(0, 0)] + [(JUMP + 6 + t, -5.8 * SCALE * t * (9 - t)) for t in range(10)]


def write_cues(path):
    """Export the same blocking used by both scenes for reuse without the sets."""
    data = dict(fps=24, frames=LENGTH, scale=SCALE, floor=Y, x=TRAVEL, y=ARC, controls=TRACKS)
    path.write_text(json.dumps(data, indent=2) + "\n", encoding="utf-8")


def camera(shot):
    # The actor breaks the hold first. Keep the lens back for the landing.
    pan = shot.group(at=(0, -84), scale=(1.18, 1.18), pivot=(0, 0))
    pan.x.linear(
        [
            (0, 0),
            (99, 0),
            (102, -4),
            (105, -52),
            (111, -273),
            (115, -348),
            (119, -365),
            (125, -351),
            (133, -354),
            (167, -354),
        ],
        fill="freeze",
    )
    return pan


def setting(shot):
    from cutouts import place
    import lookout
    import manhattan

    # Frame the jump against open sky. Keep the two takeoff surfaces level.
    manhattan.sky(shot, 50, 14, stroke=0.23)
    city = place(shot, (0, 0))
    city.x.linear([(0, 0), (100, 0), (106, -7), (114, -32), (123, -45), (167, -46)], fill="freeze")
    manhattan.rooftops(city, 50, -39, 734, 2210, 0.89, 29, "#B02E45FF", "#FEA345BA")
    tower = place(city, (0, 0))
    tower.x.linear([(0, 0), (101, 0), (106, -53), (112, -194), (119, -251), (130, -244)], fill="freeze")
    manhattan.tower(tower, 50, 1145, 1190, 540)
    manhattan.rooftops(city, 50, -55, 858, 2300, 1.12, 67, "#37102EFF", "#FF8053CC", foreground=True)
    near = place(city, (0, 0))
    near.x.linear([(0, 0), (101, 0), (106, -64), (112, -224), (119, -284), (130, -278)], fill="freeze")
    near.path("M861 1092 L857 954 L1002 948 L1006 1101 Z", fill="#341227FF")
    manhattan.tank(near, 928, 951, 0.81, "#341227FF")
    near.path(
        "M884 989 L896 988 L896 1007 L884 1008 Z M914 988 L926 988 L926 1007 L914 1007 Z",
        fill="#FC9A55B0",
    )
    shot = camera(shot)
    lookout.studio(place(shot, (-458, Y - 3), 0, 4.94, 4.94), 50)
    right = place(shot, (1145, Y))
    slab = "M0 0 Q355 -4 796 0 L830 395 L61 398 L58 62 L-7 59 Z"
    right.path(slab, fill="#191026FF")
    pigment.lay(right, pigment.INDIGO, (-10, -15, 870, 423), opacity=0.46, mask=slab)
    right.path("M0 0 Q292 -4 806 0 L803 14 L-1 10 Z M-7 59 L321 62 L57 69 Z", fill="#F4834DFF")
    right.path("M55 91 Q382 87 822 91 L829 374 L71 370 Z", fill="#45152AFF")
    pigment.lay(right, pigment.WINE, (82, 115, 802, 377), opacity=0.45)
    right.path("M113 386 L109 139 L784 134 L784 144 L122 152 L124 394 Z", fill="#A0423AFF")
    return shot


def block(scene, place_mouse, paper, *, rooftop=True):
    """Give the mouse a standing mark and let its feet determine travel."""
    if rooftop:
        scene = setting(scene)
    else:
        paper(scene)
        scene.path(
            "M-3 736 L719 736 L717 743 L0 745 Z M1145 736 L1923 736 L1924 743 L1147 744 Z",
            fill="#75483593",
        )
    # A separate shadow stays on the ledge and vanishes over the gap.
    roofs = scene.group(at=(0, Y), pivot=(0, 0))
    roofs.mask().path("M0 -15 H719 V8 H0 Z M1145 -15 H1920 V8 H1145 Z")
    mark = roofs.group(pivot=(0, 0))
    mark.x.linear(TRAVEL, fill="freeze")
    mark.path("M-67 0 Q10 -6 282 -8 L331 -2 Q317 3 -67 0 Z", fill="#2E14205C")
    mark.opacity.linear(
        [(0, 1), (JUMP + 2, 1), (JUMP + 5, 0), (JUMP + 13, 0), (JUMP + 15, 1)], fill="freeze"
    )
    mark.scale_x.linear(
        [
            (0, 1),
            (18, 1),
            (23, 0.78),
            (31, 0.78),
            (39, 0.35),
            (57, 0.35),
            (66, 1),
            (94, 1),
            (98, 0.41),
            (106, 0.21),
            (109, 1),
            (121, 1),
            (126, 0.4),
            (146, 0.4),
            (151, 0.79),
        ],
        fill="freeze",
    )
    ground = scene.group(at=(0, Y), pivot=(0, 0))
    ground.x.linear(TRAVEL, fill="freeze")
    body = ground.group()
    body.y.linear(ARC, fill="freeze")
    return place_mouse(body, 0, 0, SCALE, LENGTH, shadow=False, backlight=int(rooftop), **TRACKS)


def take(place_mouse, paper, rooftop):
    scene = n.Scene(1920, 1080, fps=24)
    block(scene, place_mouse, paper, rooftop=rooftop)
    return scene
