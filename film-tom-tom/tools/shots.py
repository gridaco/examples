"""Shots that leave the front of the building: each one is a scene of its own, in the film's time.

The film goes from room to room, and no two of those hand-overs are made the same way. The ones
that cannot be made with the camera on the facade are drawn here and laid over it in the timeline
for exactly the frames they are on screen.
"""

from __future__ import annotations

import math
import random

from drawing import n, paint
import rooftops
import transitions

import cast
import crescendo
import cutouts
from rig import stepped
from common import CUT, FPS, H, INK, TV_OFFSET, W, alpha, mix, shade

WHITE = "#FFFFFFFF"


def smooth(t: float) -> float:
    t = max(0.0, min(1.0, t))
    return t * t * t * (t * (6 * t - 15) + 10)


def hold(prop, rows, places=2):
    """Per-frame rows as stepped keys."""
    prop.hold(stepped(rows, places=places), fill="freeze")


# ---------------------------------------------------------------- down through the floor
def build_floor(frame):
    """Her heel, the boards, the joists, the plaster and the lamp under it: one move down a lamp flex.

    The flex is the line the eye follows. It starts under the boards she is stamping on and ends in the
    lamp of the room below, so the camera can go from one tenant to the next without leaving it.
    """
    A, B = CUT["foot"], CUT["floor"]
    start = transitions.STRING_OPEN
    stamps = (276, 290, 299, 316)
    s = n.Scene(W, H, fps=FPS, background=INK)
    world = s.group(name="section")
    hi, lo = (cutouts.RED, "#960B1EFF")
    thi = cutouts.JADE
    X = 960                                            # the flex, and everything that hangs on it
    TOP, VOID, LATH, CEIL = 822, 868, 1236, 1300       # boards, the space under them, lath, the ceiling below

    # ---- her room: a wall, the lamp's cone on it, a lit floor
    world.rect(at=(960, 200), width=2600, height=1400, fill=shade(lo, .62))
    world.polygon([(380, -500), (1420, -500), (2500, TOP), (-500, TOP)], fill=mix(lo, hi, .45))
    world.polygon([(640, -500), (1160, -500), (1800, TOP), (60, TOP)], fill=hi)
    world.path("M-200 765 Q590 792 1180 774 Q1600 763 2100 757 L2100 822 L-200 822 Z",
               fill=mix(hi, WHITE, .22))
    import pigment
    world.path("M-300 -400 H2260 V822 H-300 Z", fill=paint.radial((985, 610), 1110, [
        (0, "#F851145E"), (1, "#410A2DDD")]))
    pigment.lay(world, pigment.VERMILION, (-300, -401, 2260, 822), opacity=.36, turn=1)
    # the foot of the bass: its spike in the boards, and the curve of its back going up out of frame
    wood = cutouts.WINE
    world.path("M1330 -200 C1250 60 1240 330 1330 520 C1380 610 1470 650 1560 650 L2300 650 L2300 -200 Z", fill=wood)
    world.path("M1330 -200 C1250 60 1240 330 1330 520 C1380 610 1470 650 1560 650").stroke(mix(lo, hi, .5), width=5)
    world.polygon([(1548, 648), (1580, 648), (1570, TOP - 2), (1560, TOP - 2)], fill=INK)
    world.path("M1283 363 Q1305 578 1483 633 Q1355 615 1318 521 L1332 539 "
               "Q1287 475 1283 363 Z M1558 674 L1561 792 L1564 679 Z", fill="#C93924FF")
    world.ellipse(at=(1566, TOP - 2), rx=30, ry=5, fill=alpha(shade(lo, .22), .8))

    import bandstand
    if 267 <= frame < 295:
        bandstand.below(world, frame)

    # ---- the shoe: the ball of the foot stays where it is and the heel goes up round it
    def heel(f):
        if 276 < f < 290:
            return transitions.ease((f-276)/6)
        return cast.stamp_of(f, [(b, 1.0) for b in stamps])
    under = world.ellipse(at=(905, TOP - 1), rx=330, ry=13, fill=alpha(shade(lo, .22), .85))
    hold(under.scale_x, [(f, 1 - .22 * heel(f)) for f in range(start, B + 1)])
    foot = world.group(at=(1190, TOP), pivot=(0, 0))
    leg = cutouts.high_heel(foot)
    foot.path("M-425 -283 Q-353 -215 -282 -96 L-302 -112 Q-351 -198 -425 -283 Z "
              "M-259 -85 Q-134 -50 -59 -38 L-172 -45 Z", fill="#B34B37FF")
    hold(foot.rotation, [(f, 24 * heel(f)) for f in range(start, B + 1)])
    hold(leg.rotation, [(f, -19 * heel(f)) for f in range(start, B + 1)])
    # ---- the floor, cut through
    world.rect(at=(960, (VOID + LATH) / 2), width=2600, height=LATH - VOID, fill="#0B0710FF")
    board = "#3B2230FF"
    world.rect(at=(960, (TOP + VOID) / 2), width=2600, height=VOID - TOP, fill=board)
    world.line((-400, TOP + 1), (2400, TOP + 1)).stroke(mix(board, hi, .5), width=3)
    cut = random.Random(7)
    for x in range(-340, 2400, 236):
        world.line((x + cut.uniform(-20, 20), TOP), (x + cut.uniform(-20, 20), VOID)).stroke("#1A0E16FF", width=4)
        world.circle(at=(x + 118, TOP + 14), r=3.5, fill="#1A0E16FF")
    for jx in (-150, 430, 1500, 2080):                                   # joists, end on
        j = world.group(at=(jx, (VOID + LATH) / 2))
        j.rect(at=(0, 0), width=112, height=LATH - VOID, fill="#2C1824FF")
        for r in (16, 34, 54):
            j.ellipse(at=(6, 20), rx=r, ry=r * 1.5).stroke("#3D2433FF", width=2.5)
        j.line((-56, -184), (-56, 184)).stroke("#42283AFF", width=2)
    for a, b in (((486, VOID + 10), (1444, LATH - 10)), ((1444, VOID + 10), (486, LATH - 10))):   # strutting between them
        world.line(a, b).stroke("#1D1019FF", width=22)
    pipe = world.group(at=(960, 1150))
    pipe.rect(at=(0, 0), width=2600, height=40, fill="#151827FF")
    pipe.line((-1300, -15), (1300, -15)).stroke("#2B3154FF", width=3)
    for x in (-610, 330):
        pipe.rect(at=(x, 0), width=34, height=54, radius=4, fill="#1B1F33FF")
    hold(pipe.y, [(f, 1150 + 3 * sum(math.exp(-(f - b) / 2.5) * math.cos((f - b) * 2.2) for b in stamps if f >= b))
                  for f in range(start, B + 1)])
    web = world.group(at=(486, VOID))                                    # nobody has been in here for a while
    for ang in (12, 32, 55, 78):
        r = math.radians(ang)
        web.line((0, 0), (150 * math.cos(r), 150 * math.sin(r))).stroke("#FFFFFF16", width=1.5)
    for rr in (50, 92, 132):
        web.path(f"M{rr * math.cos(math.radians(12)):.0f} {rr * math.sin(math.radians(12)):.0f} "
                 f"Q{rr * .62:.0f} {rr * .62:.0f} {rr * math.cos(math.radians(78)):.0f} {rr * math.sin(math.radians(78)):.0f}"
                 ).stroke("#FFFFFF14", width=1.5)
    # a tenant of the floor itself, who does not like the music either
    mouse = world.group(at=(1240, 1130), opacity=0)
    mouse.path("M-34 0 C-34 -24 -6 -32 14 -24 C28 -30 46 -18 50 -4 L58 0 Z", fill="#06040AFF")
    mouse.circle(at=(20, -26), r=10, fill="#06040AFF")
    mouse.path("M-32 -4 C-70 -2 -78 -30 -104 -22").stroke("#06040AFF", width=4, cap="round")
    bolt = stamps[2]
    hold(mouse.x, [(f, 1240 + (0 if f < bolt else min(1400, (f - bolt) ** 1.7 * 26))) for f in range(start, B + 1)])
    hold(mouse.y, [(f, 1130 - (12 * math.sin(math.pi * min(1, max(0, (f - stamps[1]) / 4))) if f < bolt else
                               9 * abs(math.sin((f - bolt) * 1.3)))) for f in range(start, B + 1)])
    # lath and plaster
    for i, x in enumerate(range(-340, 2400, 74)):
        world.rect(at=(x, LATH + 9 + (i % 2) * 4), width=66, height=14, fill="#3A2531FF")
    plaster = mix(thi, "#FFF6DCFF", .55)
    world.rect(at=(960, (LATH + 22 + CEIL) / 2), width=2600, height=CEIL - LATH - 22, fill=shade(plaster, .78))
    world.line((-400, CEIL), (2400, CEIL)).stroke(shade(plaster, .5), width=4)
    for k, (b, pts) in enumerate(((stamps[1], [(X + 70, LATH + 24), (X + 92, LATH + 44), (X + 80, LATH + 62)]),
                                  (stamps[2], [(X + 80, LATH + 62), (X + 108, CEIL - 4)]),
                                  (stamps[3], [(X - 210, LATH + 24), (X - 236, LATH + 48), (X - 222, CEIL - 4)]))):
        crack = world.polyline(pts)
        crack.stroke("#0B0710FF", width=5 - k)
        crack.opacity.hold([(0, 0), (b, 1)], fill="freeze")

    # The footfall shakes the lath. Follow the pendant wire into the room below.
    import spotlight
    room = cutouts.place(world, (0, CEIL + 20))
    cutouts.drawings(room, lambda g, f: spotlight.pickup(g, f+317), 297, 307)
    cutouts.drawings(world, transitions.part_string, start, A)
    cam = s.camera("down", center=(960, 520), zoom=1.0)
    def track(f):
        y = 520 + (CEIL + 560 - 520)*smooth((f-291)/17)
        return y + sum((0, 12, -8, 5, -2)[f-b] for b in stamps if 0 <= f-b < 5)
    hold(cam.center_y, [(f, track(f)) for f in range(start, 307)])
    return s


# ---------------------------------------------------------------- three rooms at once
FIELD = "#120A12FF"


def build_split(frame, station, visitor):
    """Pull back from the bark into three rooms. Expose one cel at a time."""
    C = CUT["crash"]
    s = n.Scene(W, H, fps=FPS)
    w, h = 585, 994
    s.rect(at=(960,540), width=W+80, height=H+80, fill=FIELD)
    # Once the bark camera is back at 1:1, the band can cut across the rooms.
    if frame >= crescendo.START:
        crescendo.play(s, frame, station)
        return s
    # The clock drops into the pullback. The bass slides in on the reply.
    drop = 360*(1-smooth((frame-C-17)/7))
    slide = 610*(1-smooth((frame-C-20)/7))
    teal = s.group(at=(960,540-drop))
    red = s.group(at=(342-slide,540))
    blue = s.group(at=(1578,540))
    station(teal, frame)
    t = crescendo.bass_pose(frame)
    pane = cutouts.place(red, (-w/2,-h/2), sx=w/512, sy=h/864)
    pane.mask().path(cutouts.outside("bassist", t))
    cutouts.bass(pane, t)
    card = cutouts.place(blue, (-w/2,-h/2), sx=w/512, sy=h/864)
    card.mask().path(cutouts.outside("viewer", frame))
    rooftops.living_room(card, frame)
    visitor(card, frame+TV_OFFSET)

    # Continue the previous camera in the coordinates of the right panel.
    # Take in the other rooms on the second bark. The editor's credit is
    # printed on the returning clock.
    cam = s.camera("bark", center=(960,540), zoom=1)
    rows = []
    for i in range(26):
        u = smooth((i-12)/13)
        z = (5.12*512/w)**(1-u)
        x = 1578 + (312-256)*w/512
        y = 540 + (764-432)*h/864
        rows.append((C+i, x-(x-960)*u/z, y-(y-540)*u/z, z))
    for i, axis in enumerate((cam.center_x, cam.center_y, cam.zoom), 1):
        hold(axis, [(r[0],r[i]) for r in rows], places=4)
    return s
