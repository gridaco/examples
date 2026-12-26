"""The last draft. Room, throw and sill share one drawing clock."""

import author
import pigment
from common import CUT, INK
from cutouts import edge, place
from drawing import paint
from rig import Chan
from transitions import ease


def study(g, f):
    # The little brass reading light cuts across the writer's profile.
    g.path("M-31 -23 H550 V901 H-31 Z", fill="#7D1831FF")
    pigment.lay(g, pigment.VERMILION, (-33, -26, 555, 908), opacity=.44, turn=1)
    cone = edge([(-27, 164), (397, 235), (449, 265), (558, 620),
                 (543, 892), (-27, 897)], 221, f)
    g.path(cone, fill=paint.radial((355, 352), 625, [
        (0, "#FFF3AEFF"), (.49, "#FFBB50FF"), (1, "#E9572BFF")]))
    pigment.lay(g, pigment.OCHRE, (-41, 147, 580, 908), opacity=.42, mask=cone)
    g.path("M-23 177 L401 237 Q248 225 -23 266 Z M-14 285 L291 238 L16 311 Z",
           fill="#FFF3A84D")

    # Earlier drafts catch a little spill along their curled lower edges.
    for i, (x, y, tilt) in enumerate(((63, 55, -8), (134, 43, 4), (202, 53, -3))):
        p = place(g, (x, y), tilt)
        p.path("M-30 4 L18 1 L22 80 L-41 90 Z", fill="#52112C97")
        p.path(edge([(-27, 0), (27, 1), (28, 73), (-26, 76)], 228+i, f),
               fill="#F09240FF")
        p.path("M-19 29 L19 27 L-9 32 Z M-14 39 L15 38 L13 42 Z "
               "M-20 55 L21 13 L-14 54 Z", fill="#B53625FF")
        p.path("M-26 76 L-12 67 L11 72 Z", fill="#FFE9A7FF")
        p.circle(at=(0, 5), r=3.7, fill=INK)

    # Gooseneck, rolled lip, brass lining and a single strip of reflection.
    g.path("M483 557 L480 327 Q480 231 440 228 L443 220 Q490 223 490 331 L495 557 Z",
           fill=INK)
    g.path("M396 237 Q414 229 424 210 L441 201 L449 209 L458 211 L456 228 "
           "Q448 243 451 270 Z", fill="#1E1124FF")
    g.path("M396 235 Q421 242 453 269 L447 277 L390 242 Z", fill="#F66C24FF")
    g.path("M391 242 Q420 250 448 277 Q409 268 391 242 Z", fill="#FFFFCCFF")
    g.path("M410 234 Q420 231 432 211 L438 210 L424 232 Z", fill="#EE923AFF")

    # Keep a narrow chink of light between the chair legs as the lens drops.
    g.path("M31 448 L60 443 L80 592 L70 594 L78 665 L221 664 L218 683 L83 685 "
           "L65 853 L56 853 L62 681 L56 595 L48 597 Z M198 677 L212 677 L222 853 L214 853 Z",
           fill=INK)
    g.path("M47 449 L59 445 L67 552 Z M71 675 L80 676 L72 743 Z", fill="#923323FF")
    g.path("M-25 849 Q249 857 501 847 V878 H-25 Z", fill="#B33524FF")


def bounce(f):
    """Follow the writer's throw up to contact, then bank off the mouse."""
    if f <= 676:
        return author.thrown(f)
    # The paper grazes the raised ear, then compresses against the crown
    # as the head dips. Keep the far end of the arc on the basket rim.
    if f == 677:
        return (24, 800), -570
    t = (f-678)/10
    return (22+92*t, 820-69*t-292*t*(1-t)), -587+238*t


def wad(g,f):
    pos, angle = bounce(f)
    squash = {677:.12,678:.25,679:.04}.get(f,0)
    ball = place(g,pos,0,1+squash,1-squash)
    author.crumpled(ball,(0,0),angle,f)
    fold = place(ball,(0,0),angle)
    fold.path("M-3 -12 L5 -19 L11 -9 L5 -11 L1 -3 Z M9 13 L-1 10 L-10 6 L1 16 Z",
              fill="#DC6338C4")
    fold.path("M-12 -8 L-1 -5 L-6 -3 Z M-7 0 L4 -1 L1 2 Z", fill="#8C2436FF")


def discard(g, f):
    # The lip briefly hides the ball and rocks to the right on the catch.
    kick = {688:2,689:7,690:5,691:-3,692:-1,693:1}.get(f,0)
    basket = place(g, (114, 852), kick)
    basket.path("M-33 -98 Q-36 -112 3 -114 Q38 -114 42 -101 L28 -68 L-17 -64 Z",
                fill="#3C0F24FF")
    if 655 <= f < 677 or 681 <= f <= 688:
        wad(g,f)
    wall = "M-33 -100 Q-5 -87 42 -101 L26 -1 Q3 5 -13 0 Z"
    basket.path(wall, fill="#8F1936FF")
    pigment.lay(basket, pigment.WINE, (-36, -104, 45, 7), mask=wall, opacity=.56, turn=1)
    basket.path("M-34 -103 Q-2 -91 43 -104 L42 -96 Q8 -82 -32 -96 Z "
                "M21 -89 L32 -93 L19 -16 L21 -38 L14 -28 Z", fill="#D84B25FF")
    basket.path("M-5 -97 L35 -101 Q12 -94 -5 -97 Z", fill="#FFDE85FF")


def attic(g, f):
    """Leave a clean gap from the copper sill at x=384 to the wire at x=600."""
    # Long, slanting seams in the standing roof lead to the lit window.
    roof = edge([(-875, 947), (-733, 283), (-36, -113), (103, -69), (39, 903)], 612, f)
    g.path(roof, fill="#5B1130FF")
    pigment.lay(g, pigment.WINE, (-900, -141, 116, 972), mask=roof, opacity=.79, turn=1)
    for i in range(5):
        x = -794 + 146*i
        g.path(f"M{x} 879 L-48 -46 L{x+55} 879 L{x+38} 875 L{x+117} 708 Z",
               fill="#210F3199")
        g.path(f"M{x} 877 Q{x+62} 782 -45 -42 L{x+15} 874 Z", fill="#EA374555")
    jamb = edge([(-106, 880), (-78, -53), (225, -187), (566, -64),
                 (535, 575), (384, 858)], 51, f)
    g.path(jamb, fill="#CD2938FF")
    pigment.lay(g, pigment.VERMILION, (-113, -202, 588, 893), mask=jamb, opacity=.36, turn=1)
    g.path("M-142 19 L224 -229 L611 -66 L577 -21 L222 -151 L-122 67 Z "
           "M-41 873 L-43 -25 L543 -31 L511 581 L352 872 Z", fill="#1B1027FF")
    g.path("M-85 831 L-73 2 L-54 4 L-67 252 L-62 226 Z "
           "M-41 805 L-31 72 L-24 76 L-30 465 L-21 439 Z", fill="#FF6E39CB")
    room = g.group()
    room.mask().path(edge([(1, 6), (514, -4), (493, 573), (355, 865), (1, 865)], 79, f))
    author.writer(room, min(f, CUT["side"] + 39), study)
    discard(g, f)

    sill = "M-923 859 Q-359 866 384 864 L378 1347 L-936 1358 Z"
    g.path(sill, fill="#140E21FF")
    pigment.lay(g, pigment.INDIGO, (-941, 853, 403, 1360), opacity=.37, mask=sill)
    g.path("M-912 861 Q-202 868 384 864 L383 884 Q-181 878 -913 886 Z", fill="#BD3041FF")
    g.path("M-116 865 Q27 866 378 864 L354 869 L286 869 L311 871 L-135 869 Z "
           "M-397 875 L-103 871 L-157 875 Z", fill="#FFAD52FF")

# Let the falling page and the mouse share the frame before the hit.
# He brakes at 671. The nose follows the paper back up as it rebounds.
CHASE = Chan(0).keys([
    (668,-57), (670,33,"lin"), (671,52), (682,52),
    (685,149,"in"), (689,335,"lin"), (691,403,"lin"), (697,529,"lin"), (700,604,"lin"),
])
FOLLOW = Chan((0,0,0)).keys([
    (667,(163,336,1.64)), (671,(88,586,1.69)), (674,(49,675,2.56),"in"),
    (678,(20,794,5.02),"out"),
    (682,(34,791,5.23)), (685,(121,796,4.99),"in"), (689,(298,792,4.3),"lin"),
    (693,(490,761,3.74),"lin"), (696,(614,744,3.52),"lin"), (700,(751,778,3.43),"lin")
])


def camera(f):
    import rooftops
    return rooftops.camera(f) if f<667 else FOLLOW.at(f)


def dodge(g, f):
    from mouse_cast import rat
    from rat_motion import GAP
    # A short skid, two bounds and a flat leap from the very end of the sill.
    y = 864-86*GAP.arc(f)
    actor = place(g,(CHASE.at(f),y))
    speed = 1-ease((f-669)/2)+ease((f-682)/3)
    rat(actor,f,pace=speed)
    if 677 <= f < 681:
        wad(g,f)
