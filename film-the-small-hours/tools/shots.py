"""Shots that leave the front of the building: each one is a scene of its own, in the film's time.

The film goes from room to room, and no two of those hand-overs are made the same way. The ones
that cannot be made with the camera on the facade are drawn here and laid over it in the timeline
for exactly the frames they are on screen.
"""

from __future__ import annotations

import math
import random

import nothing as n
from nothing import paint

import cast
from rig import spring_track, stepped
from common import BEAT, CUT, END, FPS, H, INK, RED, TEAL, W, alpha, mix, shade

WHITE = "#FFFFFFFF"


def smooth(t: float) -> float:
    t = max(0.0, min(1.0, t))
    return t * t * t * (t * (6 * t - 15) + 10)


def hold(prop, rows, twos=False, places=2):
    """Per-frame rows as stepped keys."""
    prop.hold(stepped(rows, twos=twos, places=places), fill="freeze")


def kicked(kicks, start, end, hz, zeta):
    """A spring at rest that is struck: `kicks` maps a frame to the speed it is given there."""
    x = v = 0.0
    w, dt, rows = math.tau * hz, 1 / FPS / 4, []
    for f in range(start, end + 1):
        v += kicks.get(f, 0.0)
        for _ in range(4):
            v += (-w * w * x - 2 * zeta * w * v) * dt
            x += v * dt
        rows.append((f, x))
    return rows


# ---------------------------------------------------------------- down through the floor
def build_floor():
    """Her heel, the boards, the joists, the plaster and the lamp under it: one move down a lamp flex.

    The flex is the line the eye follows. It starts under the boards she is stamping on and ends in the
    lamp of the room below, so the camera can go from one tenant to the next without leaving it.
    """
    A, B = CUT["foot"], CUT["floor"]
    stamps = cast.STAMPS
    s = n.Scene(W, H, fps=FPS, background=INK)
    world = s.group(name="section")
    hi, lo = RED
    thi, tlo = TEAL
    X = 960                                            # the flex, and everything that hangs on it
    TOP, VOID, LATH, CEIL = 822, 868, 1236, 1300       # boards, the space under them, lath, the ceiling below

    # ---- her room: a wall, the lamp's cone on it, a lit floor
    world.rect(at=(960, 200), width=2600, height=1400, fill=shade(lo, .62))
    world.polygon([(380, -500), (1420, -500), (2500, TOP), (-500, TOP)], fill=mix(lo, hi, .45))
    world.polygon([(640, -500), (1160, -500), (1800, TOP), (60, TOP)], fill=hi)
    world.rect(at=(960, TOP - 20), width=2600, height=40, fill=mix(hi, WHITE, .24))
    world.rect(at=(960, TOP - 44), width=2600, height=8, fill=alpha(shade(lo, .5), .5))          # a skirting board, far off
    # the foot of the bass: its spike in the boards, and the curve of its back going up out of frame
    wood = shade(lo, .40)
    world.path(f"M1330 -200 C1250 60 1240 330 1330 520 C1380 610 1470 650 1560 650 L2300 650 L2300 -200 Z", fill=wood)
    world.path("M1330 -200 C1250 60 1240 330 1330 520 C1380 610 1470 650 1560 650").stroke(mix(lo, hi, .5), width=5)
    world.polygon([(1548, 648), (1580, 648), (1570, TOP - 2), (1560, TOP - 2)], fill=INK)
    world.ellipse(at=(1566, TOP - 2), rx=30, ry=5, fill=alpha(shade(lo, .22), .8))

    # ---- the shoe: the ball of the foot stays where it is and the heel goes up round it
    heel = lambda f: cast.stamp_of(f, [(b, 1.0) for b in stamps])
    under = world.ellipse(at=(905, TOP - 1), rx=330, ry=13, fill=alpha(shade(lo, .22), .85))
    hold(under.scale_x, [(f, 1 - .22 * heel(f)) for f in range(A - 1, B + 1)])
    foot = world.group(at=(1085, TOP - 4))
    leg = foot.group(at=(-250, -150))                                    # the ankle
    leg.path("M-92 -1100 L96 -1100 C92 -500 84 -150 74 -18 C30 2 -38 2 -78 -18 C-90 -160 -96 -500 -92 -1100 Z", fill=INK)
    leg.path("M-84 -58 C-40 -40 36 -40 80 -58").stroke(alpha(mix(lo, hi, .5), .55), width=5, cap="round")   # a turn-up
    foot.path("M-318 -6 L-322 -150 C-322 -196 -180 -196 -168 -150 C-120 -96 -30 -78 40 -66 C110 -56 150 -30 152 -8 "
              "L152 -2 L-150 -2 L-170 -30 L-214 -30 L-226 -2 L-318 -2 Z", fill=INK)
    foot.path("M-160 -128 C-118 -92 -40 -74 30 -62").stroke(alpha(mix(lo, hi, .5), .5), width=4, cap="round")
    foot.rect(at=(-270, -164), width=104, height=22, radius=4, fill=mix(lo, hi, .5))             # a sock, between cuff and shoe
    hold(foot.rotation, [(f, 24 * heel(f)) for f in range(A - 1, B + 1)])
    hold(leg.rotation, [(f, -19 * heel(f)) for f in range(A - 1, B + 1)])
    for k, b in enumerate(stamps):                                       # what comes up off the boards
        for j, (dx, r) in enumerate(((-170, 34), (-70, 24), (40, 30), (-260, 20), (120, 16))):
            puff = world.ellipse(at=(905 + dx, TOP - 14), rx=r, ry=r * .5, fill=mix(hi, WHITE, .6))
            puff.opacity.hold([(0, 0), (b, .9), (b + 2, .55), (b + 4, .25), (b + 6, 0)], fill="freeze")
            puff.x.hold([(0, 905 + dx), (b + 2, 905 + dx * 1.35), (b + 4, 905 + dx * 1.6)], fill="freeze")
            puff.y.hold([(0, TOP - 14), (b + 2, TOP - 30 - j * 5), (b + 4, TOP - 40 - j * 6)], fill="freeze")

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
                  for f in range(A - 1, B + 1)])
    web = world.group(at=(486, VOID))                                    # nobody has been in here for a while
    for ang in (12, 32, 55, 78):
        r = math.radians(ang)
        web.line((0, 0), (150 * math.cos(r), 150 * math.sin(r))).stroke("#FFFFFF16", width=1.5)
    for rr in (50, 92, 132):
        web.path(f"M{rr * math.cos(math.radians(12)):.0f} {rr * math.sin(math.radians(12)):.0f} "
                 f"Q{rr * .62:.0f} {rr * .62:.0f} {rr * math.cos(math.radians(78)):.0f} {rr * math.sin(math.radians(78)):.0f}"
                 ).stroke("#FFFFFF14", width=1.5)
    # a tenant of the floor itself, who does not like the music either
    mouse = world.group(at=(1240, 1130))
    mouse.path("M-34 0 C-34 -24 -6 -32 14 -24 C28 -30 46 -18 50 -4 L58 0 Z", fill="#06040AFF")
    mouse.circle(at=(20, -26), r=10, fill="#06040AFF")
    mouse.path("M-32 -4 C-70 -2 -78 -30 -104 -22").stroke("#06040AFF", width=4, cap="round")
    bolt = stamps[2]
    hold(mouse.x, [(f, 1240 + (0 if f < bolt else min(1400, (f - bolt) ** 1.7 * 26))) for f in range(A - 1, B + 1)])
    hold(mouse.y, [(f, 1130 - (12 * math.sin(math.pi * min(1, max(0, (f - stamps[1]) / 4))) if f < bolt else
                               9 * abs(math.sin((f - bolt) * 1.3)))) for f in range(A - 1, B + 1)])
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

    # ---- the room below: papered wall, and the lamp the flex ends in
    wall = mix(tlo, thi, .38)
    world.rect(at=(960, CEIL + 900), width=2600, height=1800, fill=wall)
    for i in range(18):
        world.rect(at=(-340 + i * 156, CEIL + 900), width=70, height=1800, fill=mix(tlo, thi, .56))
    world.rect(at=(960, CEIL + 60), width=2600, height=120, fill=paint.linear(
        (0, -60), (0, 60), [(0, alpha(shade(tlo, .3), .6)), (1, alpha(shade(tlo, .3), 0))]))
    world.rect(at=(960, CEIL + 190), width=2600, height=12, fill=shade(tlo, .62))                 # a picture rail
    # the flex: a box under the boards, slack through the void, a hole in the plaster
    world.rect(at=(X, VOID + 26), width=92, height=52, radius=6, fill="#1B1F33FF")
    world.circle(at=(X, VOID + 26), r=7, fill="#2B3154FF")
    slack = [f"M{X} {VOID + 52} C{X + a} {VOID + 150} {X - a} {LATH - 140} {X} {LATH + 22}" for a in (46, 78, 20, 60)]
    shake = lambda f: max([1 - (f - b) / 9 for b in stamps if 0 <= f - b < 9] or [0])
    for i, d in enumerate(slack):
        wire = world.path(d)
        wire.stroke("#07050BFF", width=7, cap="round")
        rows = []
        for f in range(A - 1, B + 1):
            k = shake(f)
            which = 0 if k == 0 else 1 + ((f // 2) % 3)
            rows.append((f, 1 if which == i else 0))
        hold(wire.opacity, rows)
    world.line((X, LATH + 20), (X, CEIL + 4)).stroke("#07050BFF", width=7)
    world.path(f"M{X - 62} {CEIL} C{X - 56} {CEIL + 44} {X + 56} {CEIL + 44} {X + 62} {CEIL} Z", fill=shade(plaster, .55))
    swing = kicked({stamps[1]: 20.0, stamps[2]: -64.0, stamps[3]: 150.0}, A - 1, B + 1, .82, .09)
    lamp = world.group(at=(X, CEIL + 30))
    hold(lamp.rotation, swing)
    drop = 330
    cone = lamp.polygon([(-150, drop + 150), (150, drop + 150), (900, drop + 1500), (-900, drop + 1500)], fill=alpha(thi, .34))
    lamp.polygon([(-110, drop + 150), (110, drop + 150), (480, drop + 1500), (-480, drop + 1500)], fill=alpha(mix(thi, WHITE, .5), .30))
    lamp.line((0, 0), (0, drop)).stroke("#07050BFF", width=7)
    lamp.polygon([(-44, drop - 4), (44, drop - 4), (158, drop + 150), (-158, drop + 150)], fill=INK)
    lamp.line((-44, drop - 2), (-156, drop + 148)).stroke(alpha(thi, .7), width=3)
    lamp.ellipse(at=(0, drop + 150), rx=150, ry=16, fill=mix(thi, WHITE, .72))
    hop = stamps[3]
    hold(lamp.y, [(f, CEIL + 30 - (0 if f < hop else 26 * math.exp(-(f - hop) / 2.2) * math.cos((f - hop) * 1.9)))
                  for f in range(A - 1, B + 1)])
    dust = random.Random(3)
    for b in stamps[1:]:                                                # what the ceiling lets go of
        for _ in range(16):
            x0, v, r = X + dust.uniform(-420, 420), dust.uniform(15, 30), dust.choice((3, 4, 5, 7))
            mote = world.circle(at=(x0, CEIL + 6), r=r, fill=alpha(mix(plaster, WHITE, .4), .85))
            d0 = dust.randint(0, 4)
            mote.opacity.hold([(0, 0), (b + d0, 1), (b + d0 + 26, 0)], fill="freeze")
            hold(mote.y, [(f, CEIL + 6 + v * (f - b - d0) + .5 * (f - b - d0) ** 2) for f in range(b + d0, min(B, b + d0 + 26) + 1)])
    # her, looking up at it
    her = world.group(at=(1470, CEIL + 930), scale=(6.4, 6.4))
    her.path("M-60 60 C-58 20 -40 0 -12 -4 L10 -4 C38 0 56 20 58 60 Z", fill=INK)
    head = her.group(at=(-2, 0))
    cast.profile(head, INK, flip=True)
    head.circle(at=(12, -39), r=8.5, fill=INK)
    head.path("M4 -42 C10 -46 16 -44 18 -40 L8 -34 Z", fill=INK)
    look = [(A - 1, 4.0)] + [(f, 4 + 30 * smooth((f - stamps[2] - 6) / 7) + (5 * math.exp(-(f - hop) / 3) if f >= hop else 0))
                             for f in range(A, B + 1)]
    hold(head.rotation, look)
    hold(her.y, [(f, CEIL + 930 - (16 * math.exp(-(f - hop) / 3) * math.cos((f - hop) * 1.2) if f >= hop else 0))
                 for f in range(A - 1, B + 1)])
    # and what she thinks of it
    fist = world.group(at=(1010, CEIL + 1500))
    fist.polygon([(-58, 40), (58, 30), (96, 620), (-90, 620)], fill=INK)                    # the forearm, a sleeve pushed up
    fist.path("M-84 -6 C-92 -66 -70 -112 -26 -118 C-10 -134 22 -134 36 -116 C62 -122 86 -104 88 -78 "
              "C104 -66 104 -30 90 -8 C84 26 56 48 14 50 C-34 52 -76 36 -84 -6 Z", fill=INK)
    fist.path("M-78 -22 C-40 -44 20 -44 60 -18 C76 -6 70 22 44 22 C10 16 -40 6 -78 -22 Z", fill=INK)   # the thumb, across
    for x in (-26, 36):
        fist.line((x, -112), (x + 4, -66)).stroke(alpha(thi, .35), width=4, cap="round")
    fist.path("M-70 -16 C-36 -34 18 -34 56 -12").stroke(alpha(thi, .35), width=4, cap="round")
    up_at = hop + 3
    rise = lambda f: smooth((f - up_at) / 5)
    hold(fist.y, [(f, CEIL + 1500 - 640 * rise(f) + (26 * math.sin((f - up_at) * 2.1) if f > up_at + 4 else 0))
                  for f in range(A - 1, B + 1)])
    hold(fist.rotation, [(f, -8 + (7 * math.sin((f - up_at) * 2.1 + 1) if f > up_at + 4 else 0)) for f in range(A - 1, B + 1)])

    # ---- the camera: two stamps to read the foot by, then down the flex, and it stops dead under the lamp
    go, land = stamps[1] + 1, stamps[2] + 9
    cam = s.camera("down", center=(960, 520), zoom=1.0)
    rows = []
    for f in range(A - 1, B + 1):
        y = 520 + (CEIL + 560 - 520) * smooth((f - go) / (land - go))
        for b in stamps:                                                # and every stamp reaches the lens
            if 0 <= f - b < 5:
                y += (0, 12, -8, 5, -2)[f - b]
        rows.append((f, y))
    hold(cam.center_y, rows)
    return s


# ---------------------------------------------------------------- three rooms at once
FIELD = "#120A12FF"


def build_split(kit):
    """The crash, and what it does on three floors of the frame at once.

    The frame splits into three rooms. Each is the real window, built again at the size the last shot
    left it, so the middle one does not move when the other two arrive. Then the man with the remote
    edits the film: a click cuts the first room, a click cuts the second, and the credit stands where they were.
    """
    C, K = CUT["crash"], cast.CLICKS
    k = kit["PANEL"]
    s = n.Scene(W, H, fps=FPS)                         # nothing behind it: the wall is covered a piece at a time
    rnd = random.Random(404)
    cut = random.Random(11)
    w, h = 184 * k, 292 * k
    xs = (342, 960, 1578)
    ground = s.rect(at=(960, 540), width=W + 80, height=H + 80, fill=FIELD)

    def panel(parent, c, r, x):
        holder = parent.group(at=(x, 540))
        j = lambda: cut.uniform(-5, 5)
        clip = holder.group()
        clip.mask().path(f"M{-w / 2 + j():.1f} {-h / 2 + j():.1f} L{w / 2 + j():.1f} {-h / 2 + j():.1f} "
                         f"L{w / 2 + j():.1f} {h / 2 + j():.1f} L{-w / 2 + j():.1f} {h / 2 + j():.1f} Z")
        world = clip.group(at=(-kit["wx"](c) * k, -kit["wy"](r) * k), scale=(k, k), pivot=(0, 0))
        kit["window"](world, c, r, rnd)
        return holder

    # the crash is a smash cut: her window alone on black, square on, and then the rooms either side are pushed in
    ground.opacity.hold([(0, 0), (C + 1, 1)], fill="freeze")
    teal = panel(s, 2, 2, xs[1])
    teal.opacity.hold([(0, 0), (C + 1, 1)], fill="freeze")
    gone = K[1]                                           # the second click drops her out of the frame, the way her picture went
    teal.y.hold([(0, 540), (gone, 540), (gone + 1, 700), (gone + 2, 1060), (gone + 3, 1700)], fill="freeze")
    sides = []
    for sign, (c, r), t0 in ((-1, (2, 1), C + 4), (1, (4, 2), C + 8)):
        wing = s.group()
        inner = 960 + sign * (w / 2 + 2)
        wing.rect(at=((inner + 960 + sign * 1500) / 2, 540), width=abs(960 + sign * 1500 - inner), height=H + 80, fill=FIELD)
        sides.append(panel(wing, c, r, xs[1] + sign * 618))
        keys = [(0, sign * 1100), (t0, sign * 430), (t0 + 1, sign * 70), (t0 + 2, -sign * 18), (t0 + 3, 0)]
        if sign < 0:                                      # the first click shoves him back off the way he came
            keys += [(K[0], 0), (K[0] + 1, -260), (K[0] + 2, -800), (K[0] + 3, -1400)]
        if sign < 0:
            wing.x.hold(keys, fill="freeze")
        sides.append(wing)
    red, _, blue, blue_wing = sides

    # the credit takes the place of what he cut
    type_out = K[6]
    kit["set_line"](s, "EDITED BY", (118, 388), font="Futura", size=kit["LABEL"] * 1.25, weight=500, tracking=21,
                    t_in=K[0] + 3, t_out=type_out, pop=True, align=-1)
    bar = s.line((118, 432), (206, 432))
    bar.stroke(kit["GOLD_DIM"], width=2.4)
    bar.opacity.hold([(0, 0), (K[0] + 3, 1), (type_out, 0)], fill="freeze")
    size = min(kit["fit"](name, "Futura", 150.0, 15.0, 1090, 700)[2] for name in ("MARGUERITE", "OKAFOR"))
    for i, name in enumerate(("MARGUERITE", "OKAFOR")):
        kit["set_line"](s, name, (112, 560 + i * size * 1.22), font="Futura", size=size, weight=700, tracking=size * .1,
                        t_in=gone + 3, t_out=type_out, pop=True, align=-1)

    # and then he stops waiting for the beat: every click throws his room into another slot of the frame
    hops = [(K[6], 0), (K[7], -1236), (K[8], 0), (K[9], -618)]
    blue_wing.x.hold([(0, 1100), (C + 8, 430), (C + 9, 70), (C + 10, -18), (C + 11, 0)] + hops, fill="freeze")
    return s


# ---------------------------------------------------------------- the page, from straight above
def build_desk(kit):
    """The snow clears into a blank page in a typewriter, seen from above, and the credit is typed on it.

    The carriage does what carriages do: the page slides a letter to the left for every key, and is thrown
    back at the bell. When she pulls the page out, the frame tears along the platen with it.
    """
    from common import AMBER, BELL, TYPED
    T, S = CUT["writer"], CUT["side"]
    hi, lo = AMBER
    s = n.Scene(W, H, fps=FPS)                         # nothing behind it: when the frame tears, the room is there
    paper = mix(hi, "#FFFAE8FF", .78)
    desk, lit = shade(lo, .26), mix(shade(lo, .5), hi, .22)
    body, rim = "#2A2436FF", "#4A4058FF"
    PRINT, PLATEN, ADV, SIZE, LEAD = 520, 600, 74.4, 124, 150
    up, down = s.group(name="up"), s.group(name="down")
    SPLIT = PLATEN - 55

    # ---- what stays with the page
    up.rect(at=(960, SPLIT / 2 - 300), width=W + 40, height=SPLIT + 600, fill=desk)
    up.polygon([(2000, -700), (2000, SPLIT), (420, SPLIT), (-40, 120), (-40, -700)], fill=lit)
    page = up.group(at=(960, PRINT))
    edge = random.Random(5)
    torn = [(600 - i * 100, 236 + edge.uniform(-10, 10)) for i in range(13)]
    page.polygon([(-600, -1700), (600, -1700)] + torn, fill=paper)
    page.polygon([(-600, -1700), (-560, -1700), (-560, 226), (-600, 226)], fill=alpha(shade(lo, .5), .12))
    ink, red = "#1B1417FF", "#B3362CFF"
    wobble = random.Random(2)

    def typed(copy, y, frames, colour):
        n_ = len(copy)
        for i, ch in enumerate(copy):
            if ch == " ":
                continue
            g = page.group(at=((i - (n_ - 1) / 2) * ADV, y + wobble.uniform(-3.5, 3.5)), rotation=wobble.uniform(-1.6, 1.6))
            g.text(ch, at=(0, 0), font="Courier New", size=SIZE, weight=700, anchor="middle", fill=colour)
            if frames:
                g.opacity.hold([(0, 0), (frames[i], 1)], fill="freeze")
    for row, copy in enumerate(("NOTHING YET.", "NIGHT. A HOUSE", "FADE IN.")):           # what she thought of the last three
        typed(copy, -LEAD * (row + 1), None, alpha(ink, .82))
        half = len(copy) * ADV / 2 + 14
        y = -LEAD * (row + 1) - SIZE * .3
        page.path(f"M{-half:.0f} {y + 6:.0f} C{-half / 3:.0f} {y - 8:.0f} {half / 3:.0f} {y + 12:.0f} {half:.0f} {y - 4:.0f}").stroke(
            alpha(ink, .9), width=11, cap="round")
    typed("WRITTEN BY", 0, TYPED[0], red)
    typed("NADIA BRANDT", LEAD, TYPED[1], ink)

    # ---- the carriage: where the page is, frame by frame
    def spot(i, n_):
        return 960 - (i - (n_ - 1) / 2) * ADV
    keys = [(T, 960.0), (T + 6, 960.0)]
    for i, f in enumerate(TYPED[0]):
        keys += [(f - 1, spot(i, 10)), (f + 1, spot(i + 1, 10))]
    back = BELL + 1
    keys += [(back, spot(10, 10)), (back + 2, spot(0, 12) + 60), (back + 4, spot(0, 12) - 8), (back + 5, spot(0, 12))]
    for i, f in enumerate(TYPED[1]):
        keys += [(f - 1, spot(i, 12)), (f + 1, spot(i + 1, 12))]
    done = TYPED[1][-1]
    keys += [(done + 5, spot(12, 12)), (done + 13, 960.0)]                # she pushes it back to read it
    keys.sort()
    def at(f, rows):
        prev = rows[0]
        for row in rows:
            if row[0] > f:
                t = (f - prev[0]) / max(1e-6, row[0] - prev[0])
                return prev[1] + (row[1] - prev[1]) * smooth(t)
            prev = row
        return prev[1]
    xs = [(f, at(f, keys)) for f in range(T - 1, S + 12)]
    feed = [(T, PRINT), (back, PRINT), (back + 3, PRINT - LEAD - 6), (back + 5, PRINT - LEAD)]
    ys = [(f, at(f, feed)) for f in range(T - 1, S + 12)]
    hold(page.x, xs)
    hold(page.y, ys)

    # ---- the machine
    down.rect(at=(960, (SPLIT + 1200) / 2), width=W + 40, height=1200 - SPLIT, fill=desk)
    down.polygon([(2000, SPLIT), (2000, 1200), (1000, 1200), (420, SPLIT)], fill=lit)
    down.path("M250 640 C250 610 280 596 320 596 L1600 596 C1640 596 1670 610 1670 640 L1700 1200 L220 1200 Z", fill=body)
    down.path("M250 640 C250 610 280 596 320 596 L1600 596 C1640 596 1670 610 1670 640").stroke(rim, width=3)
    basket = down.group(at=(960, 806), scale=(.8, .8))
    basket.path("M-300 20 A300 300 0 0 1 300 20 L250 20 A250 250 0 0 0 -250 20 Z", fill="#0A0810FF")
    basket.path("M-250 20 A250 250 0 0 1 250 20 L96 20 A96 96 0 0 0 -96 20 Z", fill="#1F1A28FF")
    for i in range(31):
        a = math.radians(186 + i * 5.6)
        basket.line((104 * math.cos(a), 20 + 104 * math.sin(a)), (244 * math.cos(a), 20 + 244 * math.sin(a))).stroke(
            "#5A5166FF" if i % 2 else "#3B3346FF", width=4)
    key_xs = [432 + i * 96 for i in range(12)]
    for row, (y, off) in enumerate(((878, 0), (958, 48))):
        for x in key_xs:
            down.circle(at=(x + off, y), r=36, fill="#0A0810FF")
            down.circle(at=(x + off, y), r=29, fill=mix(lo, "#FFF3D0FF", .72))
    car = down.group(at=(960, PLATEN))                                   # the platen rides with the page
    car.rect(at=(0, 0), width=2900, height=110, radius=10, fill="#0D0A13FF")
    car.line((-1450, -34), (1450, -34)).stroke("#3B3346FF", width=4)
    car.line((-1450, 40), (1450, 40)).stroke("#06040AFF", width=10)
    for sx in (-1, 1):
        car.rect(at=(sx * 1010, 0), width=70, height=150, radius=14, fill="#0D0A13FF").stroke(rim, width=2.5)
        car.rect(at=(sx * 330, -52), width=40, height=22, radius=8, fill="#5A5166FF")           # the rollers of the paper bail
    car.line((-1100, -52), (1100, -52)).stroke("#5A5166FF", width=5)
    hold(car.x, xs)
    guide = down.group(at=(960, PLATEN - 62))                            # where the letters land
    guide.polygon([(-46, 34), (-46, -30), (-30, -30), (-30, 14), (30, 14), (30, -30), (46, -30), (46, 34)], fill="#2A2433FF")
    ribbon = guide.rect(at=(0, 22), width=150, height=12, fill="#7C1F1AFF")
    guide.opacity.hold([(0, 1), (TYPED[1][-1] + 4, 0)], fill="freeze")
    strikes = sorted(TYPED[0] + TYPED[1])
    pick = random.Random(9)
    for f in strikes:                                                    # a typebar, for one frame
        bar = down.line((960 + pick.uniform(-150, 150), 760), (960, PLATEN - 66))
        bar.stroke("#0A0810FF", width=9, cap="round")
        bar.opacity.hold([(0, 0), (f - 1, 1), (f, 0)], fill="freeze")
        for g in (guide,):
            pass
    hold(guide.y, [(f, PLATEN - 62 - (5 if f in strikes else 0)) for f in range(T - 1, S + 12)])

    # ---- two fingers. That is how she types
    sleeve = shade(lo, .16)
    hands = []
    for side, x0 in ((0, 610), (1, 1310)):
        g = down.group(at=(x0, 1176))
        k = 1 if side else -1
        g.polygon([(k * 250, 300), (k * 60, -30), (-k * 90, 20), (k * 20, 300)], fill=sleeve)
        g.ellipse(at=(0, 0), rx=104, ry=84, fill=INK)
        g.ellipse(at=(-k * 78, 10), rx=40, ry=58, fill=INK)                                     # the thumb, tucked
        g.line((-k * 10, -40), (-k * 34, -196)).stroke(INK, width=62, cap="round")
        g.path(f"M{-k * 22 - 14:.0f} -206 C{-k * 30 - 8:.0f} -222 {-k * 30 + 14:.0f} -222 {-k * 34 + 22:.0f} -204").stroke(
            alpha(hi, .55), width=4, cap="round")
        g.path(f"M{k * 60:.0f} -62 C{k * 30:.0f} -84 {-k * 30:.0f} -84 {-k * 62:.0f} -60").stroke(alpha(hi, .4), width=4, cap="round")
        hands.append(g)
    rows = [[], []]
    for f in range(T - 1, S + 12):
        for side in (0, 1):
            x0 = 610 if side == 0 else 1310
            x, y = x0, 1176.0
            for i, hit in enumerate(strikes):
                if i % 2 == side and -2 <= f - hit <= 2:
                    kx = key_xs[(i * 5 + 3 * side) % 6 + 6 * side] + 30
                    d = (.45, .85, 1, .6, .25)[f - hit + 2]
                    x, y = x0 + (kx - x0) * d * .8, 1176 - 96 * d
            if side == 0 and back - 2 <= f <= back + 4:                  # the return lever is on the left
                x, y = (400, 830) if f < back + 2 else (660, 860)
            if f >= S - 6:                                               # and they get out of the way of what comes next
                y += (f - S + 6) * 40
            rows[side].append((f, x, y))
    for side in (0, 1):
        hold(hands[side].x, [(f, x) for f, x, _ in rows[side]])
        hold(hands[side].y, [(f, y) for f, _, y in rows[side]])

    # ---- the frame tears with the page
    tear = (0, 26, 110, 270, 480, 720, 980, 1300)
    up.y.hold([(0, 0)] + [(S + i, -d) for i, d in enumerate(tear)], fill="freeze")
    down.y.hold([(0, 0)] + [(S + i, d * .8) for i, d in enumerate(tear)], fill="freeze")
    # a hand takes the top of it
    grab = up.group(at=(1460, 250))
    grab.polygon([(500, 60), (70, -70), (40, 70), (500, 250)], fill=sleeve)
    grab.ellipse(at=(0, 0), rx=96, ry=80, fill=INK)
    reach = grab.group()                                  # open, fingers spread, while it comes for the page
    for i, (dx, dy) in enumerate(((-190, -110), (-215, -40), (-205, 30), (-175, 92))):
        reach.line((-50, -44 + i * 30), (dx, dy)).stroke(INK, width=28, cap="round")
    reach.line((20, 60), (-70, 150)).stroke(INK, width=32, cap="round")
    shut = grab.group()                                   # and shut on it
    for i in range(4):
        shut.line((-40, -44 + i * 30), (-150, -30 + i * 30)).stroke(INK, width=30, cap="round")
    shut.path("M-60 40 C-110 60 -150 40 -160 10").stroke(INK, width=30, cap="round")
    reach.opacity.hold([(0, 1), (S - 2, 0)], fill="freeze")
    shut.opacity.hold([(0, 0), (S - 2, 1)], fill="freeze")
    grab.x.hold([(0, 2600), (S - 5, 2000), (S - 4, 1750), (S - 3, 1580), (S - 2, 1560)], fill="freeze")

    # ---- the lens: on the blank page while the snow clears, and back to the machine
    cam = s.camera("desk", center=(960, 300), zoom=2.3)
    a, b = T + 9, T + 17
    cam.zoom.linear([(0, 2.3), (a, 2.3)] + [(f, math.exp(math.log(2.3) * (1 - smooth((f - a) / (b - a))))) for f in range(a + 1, b + 1)],
                    fill="freeze")
    cam.center_y.linear([(0, 300), (a, 300)] + [(f, 300 + 292 * smooth((f - a) / (b - a))) for f in range(a + 1, b + 1)], fill="freeze")
    return s


# ---------------------------------------------------------------- from inside the top room, looking out
def build_inside():
    """The only shot from inside the building: the man at the top window, from behind, and the morning.

    He pulls the blind. The lens goes into it until the slats are the frame, and then the slats turn
    and the street is behind them: the blind is the wipe to the last shot.
    """
    from common import AMBER
    A, L, B = CUT["inside"], CUT["last"], CUT["back"]
    PULL = L - 13
    hi, lo = AMBER
    s = n.Scene(W, H, fps=FPS)
    world = s.group(name="room")
    room = world.group()
    room.opacity.hold([(0, 1), (B, 0)], fill="freeze")
    dark, warm = "#0C0812FF", mix(shade(lo, .42), hi, .12)
    CX, SILL, SPRING, RX, RY = 1080, 940, 430, 390, 300

    # ---- the wall, by lamplight and then without it
    room.rect(at=(960, 540), width=4200, height=3000, fill=dark)
    lit = room.group()
    lit.rect(at=(960, 540), width=4200, height=3000, fill=warm)
    lit.polygon([(-800, -400), (CX - 700, -400), (CX - 250, 1500), (-800, 1500)], fill=shade(lo, .3))    # the corner his lamp does not reach
    for x in range(-600, 2800, 190):
        lit.line((x, -600), (x, 1700)).stroke(alpha(shade(lo, .25), .35), width=3)
    lit.rect(at=(960, 1010), width=4200, height=12, fill=shade(lo, .22))
    lit.rect(at=(960, 1300), width=4200, height=570, fill=shade(lo, .30))
    lit.opacity.hold([(0, 1), (L, .12), (L + 1, 0)], fill="freeze")

    # ---- the window, and what is in it
    arch = (f"M{CX - RX} {SILL} L{CX - RX} {SPRING} A{RX} {RY} 0 0 1 {CX + RX} {SPRING} L{CX + RX} {SILL} Z")
    view = room.group()
    view.mask().path(arch)
    view.rect(at=(CX, 540), width=900, height=1000, fill=paint.linear(
        (0, -430), (0, 330), [(0, "#232A5CFF"), (.42, "#5B4078FF"), (.7, "#C1656EFF"), (.86, "#EE9A66FF"), (1, "#F8D592FF")]))
    cutter = random.Random(4)
    for y, colour in ((560, "#8B4F7AAA"), (680, "#D9775FAA"), (770, "#F4B776AA")):        # the same cut paper the sky is made of
        edge = [(x, y + cutter.uniform(-7, 7)) for x in range(CX - 460, CX + 470, 92)]
        view.polygon(edge + [(CX + 470, y + 34 + cutter.uniform(-6, 6)), (CX - 460, y + 30)], fill=colour)
    sun = view.circle(at=(CX + 150, 905), r=120, fill="#FFF1C4FF")
    sun.y.linear([(0, 905), (A, 905), (B, 850)], fill="freeze")
    far = "#2A1836FF"
    view.path(f"M{CX - 460} 960 L{CX - 460} 790 L{CX - 330} 790 L{CX - 330} 730 L{CX - 250} 730 L{CX - 250} 812 L{CX - 120} 812 "
              f"L{CX - 120} 760 L{CX - 20} 760 L{CX - 20} 838 L{CX + 110} 838 L{CX + 110} 778 L{CX + 150} 778 L{CX + 150} 700 "
              f"L{CX + 250} 700 L{CX + 250} 800 L{CX + 460} 800 L{CX + 460} 960 Z", fill=far)
    tank = view.group(at=(CX - 290, 730))                                 # a water tank, like the one on this roof
    tank.polygon([(-30, -52), (30, -52), (34, -8), (-34, -8)], fill=far)
    tank.polygon([(-36, -52), (0, -76), (36, -52)], fill=far)
    for x in (-26, 26):
        tank.line((x, -8), (x * 1.2, 4)).stroke(far, width=4)
    lights = random.Random(12)
    for _ in range(9):                                                    # somebody over there is up as well
        x, y = CX + lights.uniform(-430, 430), lights.uniform(850, 925)
        view.rect(at=(x, y), width=9, height=13, fill="#F8D592FF" if lights.random() < .35 else "#3B2548FF")
    birds = view.group()
    flock = random.Random(6)
    for i in range(7):
        b = birds.group(at=(i * 46 + flock.uniform(-12, 12), flock.uniform(-34, 34) + i * 9))
        up = b.path("M-13 -5 Q-5 -9 0 0 Q5 -9 13 -5")
        dn = b.path("M-13 4 Q-5 1 0 0 Q5 1 13 4")
        for wing in (up, dn):
            wing.stroke("#1B1024FF", width=3.4, cap="round")
        ph = flock.randint(0, 5)
        up.opacity.hold([(0, 1)] + [(A + ph + k * 6, 1 if k % 2 == 0 else 0) for k in range(14)], fill="freeze")
        dn.opacity.hold([(0, 0)] + [(A + ph + k * 6, 0 if k % 2 == 0 else 1) for k in range(14)], fill="freeze")
    birds.x.linear([(0, CX - 760), (A - 6, CX - 760), (B, CX + 560)], fill="freeze")
    birds.y.linear([(0, 520), (A - 6, 520), (B, 300)], fill="freeze")
    # glazing bars, the frame and the sill, and the sign's light on them from above
    bars = room.group()
    for x in (CX,):
        bars.line((x, SPRING - RY), (x, SILL)).stroke(dark, width=16)
    bars.line((CX - RX, SPRING + 40), (CX + RX, SPRING + 40)).stroke(dark, width=16)
    bars.line((CX - RX, 700), (CX + RX, 700)).stroke(dark, width=12)
    room.path(arch).stroke(dark, width=44)
    room.rect(at=(CX, SILL + 16), width=RX * 2 + 150, height=40, fill=dark)
    glow = room.group()                                                   # the sign is over his head: he sees only its light
    glow.path(f"M{CX - RX + 20} {SPRING} A{RX - 20} {RY - 20} 0 0 1 {CX + RX - 20} {SPRING}").stroke("#F7C56AFF", width=6)
    glow.rect(at=(CX, SILL - 4), width=RX * 2 - 30, height=7, fill="#F7C56AFF")
    glow.line((CX + 9, SPRING - RY + 30), (CX + 9, SILL - 10)).stroke("#F7C56AAA", width=4)
    buzz = [(0, 1), (A, .15), (A + 1, 1), (A + 3, .3), (A + 4, 1), (A + 22, .2), (A + 23, 1), (A + 33, 0), (A + 35, .7), (A + 36, 1)]
    glow.opacity.hold(buzz, fill="freeze")

    # ---- the blind: down with the cord, and then it is the frame
    N, PITCH, BW = 11, 84, 980
    top = 36
    blind = world.group()
    rail_y = lambda f: top + (N * PITCH) * smooth((f - PULL) / 11)
    for i in range(N):
        y = top + PITCH * (i + .5)
        slat = blind.group(at=(CX, y))
        slat.rect(at=(0, 0), width=BW, height=PITCH - 5, fill="#4A3550FF")
        slat.rect(at=(0, -PITCH / 2 + 7), width=BW, height=5, fill="#2E2438FF")
        face = slat.group()
        face.rect(at=(0, 0), width=BW, height=PITCH - 5, fill=mix(lo, hi, .46))
        face.rect(at=(0, -PITCH / 2 + 7), width=BW, height=6, fill=mix(hi, WHITE, .35))
        face.rect(at=(0, PITCH / 2 - 9), width=BW, height=8, fill=shade(lo, .62))
        face.opacity.hold([(0, 1), (L, 0)], fill="freeze")
        down = next(f for f in range(PULL, PULL + 14) if rail_y(f) >= y + PITCH / 2 - 2)
        slat.opacity.hold([(0, 0), (down, 1)], fill="freeze")
        t = B + i // 3                                                    # and they turn, from the top, three at a time
        slat.scale_y.hold([(0, 1), (t, .6), (t + 1, .25), (t + 2, .06), (t + 3, 0)], fill="freeze")
    for x in (CX - BW / 2 + 90, CX + BW / 2 - 90):                        # its tapes
        tape = blind.rect(at=(x, top + N * PITCH / 2), width=10, height=N * PITCH, fill="#0C0812FF")
        tape.opacity.hold([(0, 0), (PULL + 11, 1), (B, 0)], fill="freeze")
    CORD, RING = 520, 372
    cord = world.group(at=(CORD, 0))
    cord.line((0, -400), (0, RING - 16)).stroke("#0A0710FF", width=5)
    cord.circle(at=(0, RING), r=17).stroke("#0A0710FF", width=7)
    cord.y.hold([(0, 0)] + [(f, 250 * smooth((f - PULL) / 9)) for f in range(PULL, PULL + 10)] +
                [(PULL + 10, 236), (PULL + 11, 244)], fill="freeze")
    cord.opacity.hold([(0, 1), (B, 0)], fill="freeze")

    # ---- the man, from behind
    man = world.group(at=(690, 0))
    sway = lambda f: 5 * math.sin(f / 60 * math.tau)
    man.path("M-330 1300 C-330 930 -292 760 -176 716 C-110 692 -74 676 -62 632 L66 632 C78 676 112 692 180 716 "
             "C296 760 336 930 336 1300 Z", fill=INK)
    head = man.group(at=(2, 640))
    head.ellipse(at=(0, -134), rx=104, ry=128, fill=INK)
    head.path("M-104 -150 C-124 -150 -128 -100 -108 -92 Z", fill=INK)                    # ears: it is the back of a head
    head.path("M104 -150 C124 -150 128 -100 108 -92 Z", fill=INK)
    head.path("M-80 -30 C-40 -4 40 -4 80 -30 L70 20 L-70 20 Z", fill=INK)
    rim = "#F2A777FF"
    edge1 = head.path("M62 -236 C104 -206 110 -120 96 -64")
    edge2 = man.path("M186 720 C262 752 300 820 318 930")
    for e in (edge1, edge2):
        e.stroke(rim, width=5, cap="round")
        e.opacity.hold([(0, .85), (L, .5)], fill="freeze")
    hold(head.rotation, [(f, 2.5 * math.sin(f / 75 * math.tau) - (7 * smooth((f - PULL + 10) / 8) if f < L else 7)) for f in range(A - 1, B + 1)])
    # the cup, out to his left
    cup = man.group(at=(384, 740))                                        # the cup, out to his right, against the morning
    cup.polygon([(-40, 30), (-200, 150), (-160, 230), (-10, 96)], fill=INK)                # forearm
    cup.ellipse(at=(-8, 60), rx=44, ry=40, fill=INK)
    cup.polygon([(-44, -40), (44, -40), (36, 62), (-36, 62)], fill=INK)
    cup.path("M44 -18 C84 -18 84 34 42 36").stroke(INK, width=11)
    cup.line((-42, -38), (42, -38)).stroke(rim, width=4)
    for k, x0 in enumerate((-16, 14)):
        for j in range(3):
            wisp = cup.path(f"M{x0} -56 C{x0 - 22} -86 {x0 + 22} -112 {x0 + (8 if j % 2 else -8)} -146 "
                            f"C{x0 - 18} -172 {x0 + 16} -196 {x0} -224")
            wisp.stroke("#FFF6DC66", width=7, cap="round")
            wisp.opacity.hold([(0, 0)] + [(A - 2 + (q * 3 + j + k) * 4, 1 if q % 1 == 0 and (q + k) % 3 == j else 0)
                                          for q in range(16) if A - 2 + (q * 3 + j + k) * 4 < L] + [(L, 0)], fill="freeze")
    hold(cup.y, [(f, 740 + 60 * smooth((f - A - 8) / 10) + sway(f) * .4) for f in range(A - 1, B + 1)])
    # the other arm goes for the cord
    arm = man.group(at=(-236, 800))
    arm.polygon([(-30, -62), (300, -40), (400, -32), (400, 32), (300, 40), (-30, 66)], fill=INK)
    arm.ellipse(at=(410, 0), rx=46, ry=40, fill=INK)
    arm.path("M392 34 C424 62 452 46 440 20").stroke(INK, width=20, cap="round")           # the thumb, over the ring
    shoulder = (690 - 236, 800)
    def reach(f):
        if f < PULL - 9:
            return 96.0, .7
        ring = (CORD, RING + (250 * smooth((f - PULL) / 9) if f >= PULL else 0))
        dx, dy = ring[0] - shoulder[0], ring[1] - shoulder[1]
        ang, ln = math.degrees(math.atan2(dy, dx)), math.hypot(dx, dy) / 410
        ang = ang if ang > 0 else ang + 360                              # up and round the outside, not through his chest
        u = smooth((f - (PULL - 9)) / 8)
        return 96 + (ang - 96) * u, .7 + (ln - .7) * u
    hold(arm.rotation, [(f, reach(f)[0]) for f in range(A - 1, B + 1)])
    hold(arm.scale_x, [(f, reach(f)[1]) for f in range(A - 1, B + 1)])
    man.x.hold([(0, 690)] + [(L + 1 + i, 690 - d) for i, d in enumerate((40, 150, 330, 580, 900, 1300, 1800))], fill="freeze")
    hold(man.y, [(f, sway(f)) for f in range(A - 1, B + 1)])

    # ---- the lens: a slow push while he drinks, and then into the blind
    cam = s.camera("inside", center=(960, 540), zoom=1.0)
    zs, xs, ys = [], [], []
    for f in range(A - 1, B + 1):
        u = (f - A) / (L - A)
        z, x, y = 1 + .07 * min(1, u), 960 + 30 * min(1, u), 540 - 8 * min(1, u)
        if f - A < 9:                                                     # the push from outside is still coming to rest
            z *= math.exp(math.log(.8) * (1 - smooth((f - A) / 9) ** .5))
            x += (CX - x) * (1 - smooth((f - A) / 9)); y += (500 - y) * (1 - smooth((f - A) / 9))
        if f > L:
            v = ((f - L) / (B - L)) ** 2.2
            z, x, y = math.exp(math.log(1.07) + (math.log(2.25) - math.log(1.07)) * v), x + (CX - x) * v, y + (top + N * PITCH / 2 - y) * v
        zs.append((f, z)); xs.append((f, x)); ys.append((f, y))
    cam.zoom.linear([(0, 1.0)] + zs, fill="freeze")
    cam.center_x.linear([(0, 960)] + xs, fill="freeze")
    cam.center_y.linear([(0, 540)] + ys, fill="freeze")
    return s
