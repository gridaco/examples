"""The writer's window. The grip is the hinge between the hand and the page."""

import math

from common import CUT, INK, TYPED
from cutouts import edge, limb, place, point
from rig import Chan

PAPER = "#FFF1C8FF"


def desk(g, f):
    g.path(edge([(235, 554), (544, 549), (544, 575), (234, 574)], 241, f), fill=INK)
    g.path("M449 567 L476 567 L465 854 L454 854 Z", fill=INK)
    # Stepped keys in profile, the roller, and one brass wheel.
    g.path("M303 558 L305 536 L376 493 L380 467 L450 470 L457 556 Z", fill=INK)
    for i in range(4):
        x, y = 308 + i*17, 527 - i*11
        g.polygon([(x, y), (x+17, y), (x+17, y+5), (x+12, y+5),
                   (x+12, y+13), (x+7, y+16), (x+7, y+5), (x, y+5)], fill=INK)
    g.path(edge([(352, 462), (451, 459), (451, 475), (353, 478)], 212, f), fill=INK)
    g.ellipse(at=(351, 470), rx=6, ry=11, fill=INK)
    g.circle(at=(450, 467), r=14, fill=INK)
    g.circle(at=(423, 482), r=14, fill="#FFCC6BFF")


def profile(h):
    # The swept fringe, a single curl at the nape, and cat-eye glasses.
    h.path("M-20 12 L-7 -42 C-46 -106 52 -136 62 -81 L58 -63 L71 -48 "
           "L62 -47 L64 -41 L59 -40 L61 -36 L56 -34 Q57 -22 43 -25 "
           "L25 -34 Q15 -24 13 9 Z", fill=INK)
    h.path("M-11 -42 Q-31 -55 -40 -102 L-25 -94 Q-20 -115 10 -118 L1 -125 "
           "Q66 -117 81 -94 L70 -97 Q79 -75 52 -71 L55 -80 Q29 -63 -4 -64 "
           "Q-20 -19 -39 -47 Q-24 -38 -22 -68 Z", fill=INK)
    h.path("M56 -67 L83 -79 Q78 -54 60 -54 Z", fill=INK)
    h.path("M61 -64 L77 -72 Q74 -62 63 -59 Z M5 -71 L58 -66 L58 -62 Z", fill=PAPER)


def key_hand(g, wrist):
    hand = place(g, wrist)
    hand.path("M-6 -8 L15 -6 L31 -3 L44 11 Q46 17 40 16 L27 4 L31 12 Q30 16 25 14 "
              "L16 7 L-6 8 Z", fill=INK)


def arm(g, shoulder, elbow, wrist):
    limb(g, shoulder, elbow, 21, 13, -3)
    g.circle(at=elbow, r=13, fill=INK)
    limb(g, elbow, wrist, 13, 7, 3)


def writer(g, f, backdrop):
    """Draw the entire card in film time, including the quiet typing on the wide shot."""
    t = f - CUT["side"]
    backdrop(g, f)
    desk(g, f)
    # One pump planted, the other pulled back under the chair.
    g.path("M117 613 L274 607 Q316 603 310 651 L284 805 L243 803 L259 661 L121 667 Z "
           "M253 792 L278 793 L284 827 L333 854 L274 854 L257 841 L255 854 L242 854 Z", fill=INK)
    g.path("M114 607 Q228 585 316 601 Q336 605 343 633 L395 796 L352 809 L286 648 "
           "L151 669 Q95 670 114 607 Z M360 798 L390 790 L402 829 L444 853 "
           "L393 853 L373 838 L373 854 L362 854 Z", fill=INK)

    lean = Chan(14).keys([(-17, 14), (-1, 16), (4, -3, "out3"), (10, 4), (13, 11),
                          (16, -5, "out"), (21, 3), (29, 6), (37, 28, "in"), (42, 25)]).at(t)
    look = Chan(17).keys([(-20, 17), (0, 13), (5, -10, "out"), (10, 10),
                          (13, 16), (18, -21), (23, -10), (28, 8), (37, 42, "in"), (43, 36)]).at(t)
    if t < -20:
        lean += 1.8*math.sin(f*math.tau/41)
        look += 2.5*math.sin(f*math.tau/29)

    hips = (142, 631)
    shoulder = point(hips, (0, -184), lean)
    neck = point(hips, (20, -213), lean)

    def hit(side):
        if f < CUT["writer"]:
            return 9 if ((f//2 + side*2) % 5) == 0 else 0
        letters = (TYPED[0]+TYPED[1])[side::2]
        return 9 if f in letters or f > TYPED[1][-1] else 0

    resting = (305, 481+hit(1))
    far = Chan(resting).keys([(4, resting), (5, (287, 455)), (7, (346, 400), "io", -.17),
                             (9, (326, 409)), (11, (334, 407)), (16, resting)]).at(t)
    far_elbow = Chan((215, 533)).keys([(4, (215, 533)), (7, (250, 479)),
                                      (10, (236, 500)), (16, (215, 533))]).at(t)
    arm(g, (shoulder[0]+22, shoulder[1]+8), far_elbow, far)
    if 6 <= t <= 12:
        grasp = place(g, far)
        grasp.path("M-6 6 Q-16 -6 -9 -19 L-24 -30 Q-23 -36 -16 -33 L4 -23 "
                   "Q9 -18 7 5 Z", fill=INK)
    else:
        key_hand(g, far)
    body = place(g, hips, lean)
    body.path("M-46 15 Q-62 -9 -40 -65 Q-51 -197 3 -207 L1 -225 L54 -208 "
              "L39 -193 C32 -155 81 -148 21 -78 Q9 -51 57 -11 L66 14 Q19 49 -46 15 Z", fill=INK)
    profile(place(g, neck, look))

    # The sheet presents its edge as it clears the platen and then turns to face her.
    grip = Chan((365, 414)).keys([(0, (365, 414)), (4, (307, 288), "out3", .10),
                                  (5, (310, 292)), (8, (297, 399))]).at(t)
    tilt = Chan(2).keys([(0, 2), (4, -10), (8, 7)]).at(t)
    width = Chan(.86).keys([(0, .86), (2, .54), (5, .82), (8, .53)]).at(t)
    if t < 8:
        sheet = place(g, grip, tilt, sx=width, sy=1 if t < 6 else 1-(t-5)*.21)
        sheet.path(edge([(0, -77), (94, -81), (97, 46), (1, 49)], 314, f, 1.3), fill=PAPER)
        for i, length in enumerate((47, 65, 57)):
            y = -51+i*11
            sheet.path(edge([(17, y), (17+length, y-2), (17+length, y+1), (17, y+3)], 333+i, f),
                       fill="#AD5B29FF")

    # The near wrist locks to the paper as she pulls. Her elbow swings
    # forward to keep a clear line between the page and her glasses.
    on_keys = (273, 503+hit(0))
    on_page = point(grip, (-19, 13), tilt)
    wrist = Chan(on_keys).keys([(-7, on_keys), (-1, on_page, "io", .1), (8, on_page),
                               (10, (274, 413)), (13, (307, 445)),
                               (16, (278, 262), "out", .19), (19, (236, 245)),
                               (22, (316, 316)), (24, (335, 432)),
                               (28, (257, 539)), (37, (266, 540))]).at(t)
    elbow = Chan((162, 550)).keys([(-7, (162, 550)), (-1, (228, 515)),
                                   (1, (251, 460), "out"), (4, (256, 416), "out"), (9, (228, 520)),
                                   (13, (214, 530)), (16, (253, 394), "out"),
                                   (19, (241, 379)), (22, (257, 429)), (24, (225, 508)),
                                   (28, (168, 552)), (37, (180, 548))]).at(t)
    arm(g, shoulder, elbow, wrist)
    if t < -1 or t >= 26:
        key_hand(g, wrist)
    elif t < 16:
        hand = place(g, wrist, tilt)
        hand.path("M-8 0 L6 -21 Q12 -26 21 -25 L20 -14 L37 -20 "
                  "Q43 -18 35 -12 L21 0 Q18 8 1 8 Z", fill=INK)
    else:
        opened = place(g, wrist, -22 + max(0, t-19)*20)
        opened.path("M-7 6 Q-15 -11 -13 -34 Q-10 -40 -7 -35 L-3 -24 "
                    "L1 -47 Q6 -51 6 -44 L8 -40 L11 -22 L6 6 Z", fill=INK)

    if 8 <= t < 16:
        crumpled(g, point(wrist, (26,-16), tilt), tilt, f, 1 + .45*max(0, 10-t))


def thrown(f):
    k = f - CUT["side"] - 16
    return (266-11*k, 211-31*k+2.7*k*k), -26*k


def crumpled(g, pos, angle, f, size=1):
    wad = place(g, pos, angle, sx=size, sy=size)
    wad.path(edge([(-16, 1), (-11, -13), (-3, -12), (5, -19), (15, -11),
                   (13, -5), (19, 3), (7, 16), (-9, 13)], 250, f), fill=PAPER)
    wad.path("M-14 4 L-4 -6 L11 5 L-3 -1 Z", fill="#E7A65CFF")
