"""The world of Loose End in one painting: his room, cut open at the side wall, the garden with its washing,
the lane with its telephone wire, and the hill with her tree. The thread really crosses all of it, so a cut
from one end to the other is only a cut along the thread."""

from __future__ import annotations

import math
import random

import nothing as n

import sets
from bird import Bird, pose as bpose
from kit import Cels, Poses, Tr, X, clamp, hand, lerp, mix, oval, poly, resample, ribbon, rot, settle, spline, washed
from knitter import Knitter, pose as kpose
from look import *  # noqa: F401,F403
from stage import *  # noqa: F401,F403

CHAIR = sets.CHAIR
SILL = sets.SILL
NEST = sets.NEST
BIRD_S = .56
XW = 3350                                    # where the thread lies over the telephone wire
SCARF = [(112, -340), (160, -302), (215, -270), (252, -210), (260, -120), (268, -42), (305, -11), (362, -7), (440, -9),
         (520, -7)]                          # the scarf from the needle to the floor, measured from the chair
GARMENTS = [  # x on the line, outline hanging from (0, 0), colour, peg offsets
    (2010, [(-15, 0, 1), (15, 0, 1), (17, 62), (42, 80), (36, 98), (-2, 98), (-17, 80)], BLUE_LT, (0,)),
    (2140, [(-52, 0, 1), (-20, 8), (20, 8), (52, 0, 1), (96, 44, 1), (72, 66, 1), (50, 46), (48, 156, 1), (-48, 156, 1),
            (-50, 46), (-72, 66, 1), (-96, 44, 1)], WHITE, (-40, 40)),
    (2310, [(-46, 0, 1), (46, 0, 1), (54, 196, 1), (14, 196, 1), (0, 74), (-14, 196, 1), (-54, 196, 1)], BLUSH, (-34, 34)),
    (2470, [(-70, 0, 1), (70, 0, 1), (74, 138, 1), (-68, 144, 1)], WHITE, (-54, 54)),
    (2600, [(-15, 0, 1), (15, 0, 1), (17, 62), (42, 80), (36, 98), (-2, 98), (-17, 80)], WHITE, (0,)),
    (2650, [(-15, 0, 1), (15, 0, 1), (17, 62), (42, 80), (36, 98), (-2, 98), (-17, 80)], BLUE_LT, (0,)),
]
FLOCK = (3110, 3225, 3455, 3560, 3640)       # the birds on the wire


def knitting(f, period: int = 12, hum: bool = True, gusto: float = 1.0) -> dict:
    """One drawing of him at work: a stitch every `period` frames."""
    st = math.sin((f % period) / period * math.tau) * gusto
    bob = math.sin((f % 24) / 24 * math.tau)
    return kpose(hand_n=(100 + 9 * st, -335 - 5 * abs(st)), hand_f=(128 - 5 * st, -352 + 4 * st), needle_n=-28 - 9 * st,
                 needle_f=-152 + 7 * st, head=(2 * bob if hum else 0, 2 * st - (3 * abs(bob) if hum else 0)),
                 tilt=5 * bob if hum else 0, eye="smile" if hum else "open", brow=(5, -6) if hum else (0, 0),
                 mouth="smile" if hum else "", pom=8 * bob if hum else 0)


def build_world(T: dict):
    s = n.Scene(W, H, fps=FPS, background=PAPER)
    WANT, BIRD, THEFT, OUT, YARD, COST1, WIRE, COST2, NEST_T = T["WANT"], T["BIRD"], T["THEFT"], T["OUT"], T["YARD"], T["COST1"], T["WIRE"], T["COST2"], T["NEST"]
    NOTICE, TAUT, PULL1, TREE1, SKID1, SKID2, FACES, WAVE, CODA, END = (T["NOTICE"], T["TAUT"], T["PULL1"], T["TREE1"], T["SKID1"],
                                                                     T["SKID2"], T["FACES"], T["WAVE"], T["CODA"], T["END"])
    TAUT_W = TAUT + 16                               # the second half of that shot is on the wire
    SPANS = [(WANT, THEFT), (OUT, NEST_T), (TAUT, TREE1), (SKID1, T["TREE2"]), (SKID2, FACES), (WAVE, CODA)]
    in_room = lambda f: (WANT <= f < THEFT or OUT <= f < YARD or COST1 <= f < WIRE or COST2 <= f < NEST_T or PULL1 <= f < TREE1
                         or SKID1 <= f < T["TREE2"] or SKID2 <= f < FACES or WAVE <= f < CODA)

    # ------------------------------------------------------------ the painting, back to front
    g_back = s.group()
    sets.room_back(g_back)
    g_out = s.group()
    sets.outside(g_out)
    clouds = g_out.group()
    for a, b, w in (((2000, 190), (2420, 176), 60), ((3000, 80), (3400, 70), 50), ((3900, 150), (4260, 146), 44),
                    ((4500, 60), (4800, 56), 36)):
        swath(clouds, a, b, WHITE, w, tip=TIP_WET)
    on_twos(clouds.x, lambda f: round(-(f % 600) * .3, 1), 0, END, 4)
    g_far = s.group()                                # things outside that move
    sets.tree(g_far)
    g_room = s.group()
    sets.side_table(g_room)
    sets.curtain(g_room)
    g_chair_b = g_room.group()
    sets.chair_back(g_chair_b)
    g_people = g_room.group()
    g_chair_f = g_room.group()
    sets.chair_front(g_chair_f)
    g_front = g_room.group()
    sets.basket(g_front)
    g_shell = s.group()
    sets.house_shell(g_shell)
    g_top = s.group()

    # how far the chair has been dragged, and how far it tips when it hits the wall
    slide = Tr((0, 0), (SKID1 + 2, 0), (SKID1 + 10, 300, "out"), (SKID2, 300), (SKID2 + 6, 480, "out"), (SKID2 + 10, 480),
               (SKID2 + 17, 716, "out"), (END, 716))
    tip = Tr((0, 0), (SKID2 + 16, 0), (SKID2 + 19, 17, "out"), (SKID2 + 22, 11, "io"), (FACES, 12), (WAVE - 1, 12), (WAVE, 0, "hold"),
             (END, 0))

    def chair(f):
        """Where the chair is, its turn, and the foot it turns about."""
        c0 = (CHAIR[0] + slide(f), CHAIR[1])
        return c0, tip(f), (c0[0] + 166, CHAIR[1])

    for g in (g_chair_b, g_chair_f):
        on_twos(g.x, lambda f: round(slide(f), 1), 0, END)
        g.transform(pivot=(CHAIR[0] + 166, CHAIR[1]))
        on_twos(g.rotation, lambda f: round(tip(f), 2), 0, END)

    # ------------------------------------------------------------ cels
    out_c = Cels()                                   # outside
    wire_p = out_c.part(stroke=INK, width=4)
    line_p = out_c.part(stroke=WHITE, width=3.5)
    nest_tw = out_c.part(fill=OCHRE_DK)
    nest_red = out_c.part(fill=washed(RED, WASH))
    kids_p = out_c.part(fill=BLUE_LT)
    shadows = [out_c.part(fill="#12382E30") for _ in GARMENTS]
    garments = [(out_c.part(fill=washed(c, WASH_LT)), out_c.part(stroke=INK, width=5)) for _, _, c, _ in GARMENTS]
    stripes = out_c.part(stroke=BLUE, width=5)
    flock = [Bird(body=PLUM, dark=INK, belly=BLUSH) for _ in FLOCK]
    puff = out_c.part(fill="#FBF6EACC")
    far_thread = Cels()
    red_out = far_thread.part(stroke=RED, width=6)

    k = Knitter()
    yarn = Cels()
    ball_disc = yarn.part(fill=washed(RED, WASH))
    ball_wraps = yarn.part(stroke=RED_DK, width=2.6)
    work = yarn.part(stroke=RED, width=5)            # from the ball up to his needles
    line = yarn.part(stroke=RED, width=5.5)          # from the scarf, or his fist, to the window
    slack = yarn.part(stroke=RED, width=5.5)         # between his fists and what he has hauled in
    pile = yarn.part(stroke=RED, width=5)
    stub = yarn.part(fill=washed(RED, WASH))         # what is left of the scarf
    stub_rows = yarn.part(stroke=RED_DK, width=3)
    stub_pin = yarn.part(stroke=INK, width=5)
    over_f = yarn.part(fill=SKIN_DK)
    neck_c = Cels()
    wrap = neck_c.part(fill=washed(RED, WASH))
    tail = neck_c.part(fill=washed(RED, WASH))
    props = Cels()
    hat = props.part(fill=washed(BLUSH, WASH_LT))    # the long johns, wherever they end up in the room
    dust = props.part(fill="#F6E4D0CC")
    tracks = props.part(stroke="#9C4A3AAA", width=4)
    johns_from = [(0, 0)]
    notes = props.part(fill=WHITE)
    lines_fx = props.part(stroke=WHITE, width=5)
    hero = Bird()
    S = BIRD_S

    # ------------------------------------------------------------ the thought bubble
    bub = g_top.group(at=(1085, 300), pivot=(0, 0))
    puffs = Cels()
    puff_ps = [puffs.part(fill="#E9F0F2FF") for _ in range(3)]
    cloud = [(-230, -20), (-190, -110), (-90, -150), (10, -176), (120, -150), (210, -110), (250, -20), (226, 80), (130, 140),
             (10, 160), (-120, 146), (-214, 84)]
    patch(bub, cloud, "#E9F0F2FF", seed="cloud", wobble=4, wash=WASH_LT, k=.24)
    for cx_, cy_, r in ((-178, -84, 70), (-60, -128, 76), (84, -122, 80), (196, -60, 66), (176, 70, 70), (40, 110, 76),
                        (-110, 100, 74), (-204, 30, 60)):
        patch(bub, oval(cx_, cy_, r, r * .86, 9), "#E9F0F2FF", seed=("cl", cx_), wobble=3, wash=None)
    patch(bub, [(-226, 92), (-120, 70), (0, 84), (120, 66), (224, 88), (170, 146), (10, 166), (-150, 150)], WHITE, seed="snowbank",
          wobble=3, wash=None, k=.24)
    mini = bub.group(at=(10, 124), scale=(.44, .44), pivot=(0, 0))
    mk = Knitter()
    mini_c = Cels()
    m_tail = mini_c.part(fill=washed(RED, WASH))
    m_wrap = mini_c.part(fill=washed(RED, WASH))
    flakes_c = Cels()
    m_flakes = flakes_c.part(fill=WHITE)
    B0, B1 = WANT + 4, WANT + 40                    # the bubble's life
    grow = Tr((0, 0), (B0 + 6, 0), (B0 + 12, 1, "back"), (B1, 1), (B1 + 4, 0, "in"), (END, 0))
    on_twos(bub.scale_x, lambda f: round(grow(f), 3), 0, B1 + 8)
    on_twos(bub.scale_y, lambda f: round(grow(f), 3), 0, B1 + 8)
    on_twos(bub.opacity, lambda f: 1 if B0 + 6 <= f < B1 + 4 else 0, 0, B1 + 8)
    for f in drawings(B0, B1 + 6):
        for i, (px_, py_, r) in enumerate(((716, 318, 11), (768, 300, 17), (826, 278, 25))):
            if B0 + i * 2 <= f < B1 + 2 - i * 0:
                puff_ps[i].draw(f, spline(hand(oval(px_, py_, r, r * .9, 8), 1, ("puff", i, f // 6))))
            else:
                puff_ps[i].hide(f)
        if f >= B0 + 6:
            hop = abs(math.sin((f - B0) / 12 * math.pi)) * 10
            p = kpose(legs="stand", hand_n=(-108, -250 - hop), hand_f=(30, -262 - hop), needles=0, eye="smile", mouth="smile",
                      brow=(6, -8), head=(0, -hop * .3), tilt=-6, pom=settle(f, B0 + 12, 20), boil=f // 6 % 3, feet=(0, 0))
            mk.draw(f, p, at=(0, -hop))
            worn_scarf(m_wrap, m_tail, f, mk, long_=.9)
            rnd = random.Random(2)
            d = ""
            for i in range(26):
                x0, y0, v = rnd.uniform(-560, 560), rnd.uniform(-900, 100), rnd.uniform(5, 9)
                y = (y0 + (f - B0) * v + 900) % 1000 - 900
                if ((x0 + 20) / 450) ** 2 + ((y + 290) / 290) ** 2 < 1:
                    d += spline(oval(x0 + 20 * math.sin(f * .1 + i), y, 13, 12, 6))
            m_flakes.draw(f, d)
    for part in puff_ps:
        part.hide(B1 + 6)
    mini_c.parts[0].emit(mini)
    mk.emit(mini)
    mini_c.parts[1].emit(mini)
    flakes_c.emit(mini)

    # ------------------------------------------------------------ the thread outside
    tens = Tr((0, 0), (TAUT, 0), (TAUT + 1, 1, "hold"), (T["FREE"], 1), (T["FREE"] + 1, 0, "hold"), (END, 0))

    def arrive(x):
        """When the tightening reaches x: it runs out from his fists, and each shot picks it up where it stands."""
        if x < 3200:
            return TAUT + 2 + (x - SILL[0]) / 190
        return TAUT_W - 3 if x < XW else TAUT_W + 1 + (x - XW) / 260     # up to the wire it is tight before the cut

    def tau(x, f):
        if f < TAUT:
            return 0.0
        if f >= T["FREE"]:
            return 0.0
        return clamp((f - arrive(x)) / 3)

    vee = lambda f: (0 if f < TAUT else 96 * clamp((f - arrive(XW)) / 3) + settle(f, arrive(XW) + 3, 40, 7, .25)) + (
        settle(f, WIRE + 18, 18, 8, .2) if WIRE + 18 <= f < TAUT else 0)
    wire_y = lambda x, f: sets.wire(x, vee(f), XW)
    hauled = Tr((0, 0), (PULL1, 0), (PULL1 + 8, 250, "out"), (PULL1 + 10, 250), (PULL1 + 18, 500, "out"), (PULL1 + 20, 500),
                (PULL1 + 28, 760, "out"), (SKID1 + 1, 760), (SKID1 + 10, 330, "out"), (SKID2, 330), (SKID2 + 6, 120, "out"),
                (SKID2 + 10, 120), (SKID2 + 17, -160, "out"), (END, -160))

    def slack_y(x, f, bx=None, by=None, over=True):
        """The thread lying where she left it. With (bx, by) she is still flying and it ends in her beak."""
        g_ = sets.ground(x) - 6
        if bx is None:
            bx, by = NEST[0] - 30, NEST[1] + 24
        if over and x >= XW - 560:                                # up to the wire, over it, down to her
            wy = wire_y(XW, f) - 4
            if x <= XW:
                u = (x - (XW - 560)) / 560
                return lerp(sets.ground(XW - 560) - 6, wy, u ** 2.4)
            u = (x - XW) / max(bx - XW, 1)
            return lerp(wy, by, u) + min(130, (bx - XW) * .22) * 4 * u * (1 - u) * (1 - u * .4)
        u = clamp((x - SILL[0]) / max(bx - SILL[0], 1))
        hang = lerp(SILL[1], by, u) + (bx - SILL[0]) * .6 * 4 * u * (1 - u)
        return min(g_, hang)

    def taut_y(x, f):
        wy = wire_y(XW, f) - 4
        if x <= XW:
            return lerp(SILL[1], wy, (x - SILL[0]) / (XW - SILL[0]))
        return lerp(wy, NEST[1] + 24, (x - XW) / (NEST[0] - 30 - XW))

    def thread_y(x, f, **kw):
        t_ = tau(x, f)
        y = lerp(slack_y(x, f, **kw), taut_y(x, f), t_)
        if t_ > 0:
            y += settle(f, arrive(x) + 3, 26, 6, .3) * math.sin((x - SILL[0]) / 500)
            for t0 in (PULL1 + 8, PULL1 + 18, PULL1 + 28, SKID1 + 2, SKID2, SKID2 + 10):
                if f >= t0:
                    y += 8 * math.exp(-(f - t0) * .3) * (1 if (f // 2) % 2 else -1) * math.sin((x - SILL[0]) / 300)
        return y

    # ------------------------------------------------------------ her flight
    fx = Tr((BIRD, 2010), (BIRD + 6, 1790, "out"), (OUT - 1, 1790), (OUT, 1600, "hold"), (OUT + 4, 1720, "lin"), (OUT + 10, 1860, "lin"),
            (OUT + 20, 2080, "lin"), (YARD - 1, 2080), (YARD, 1790, "hold"), (YARD + 6, 2000, "lin"), (YARD + 16, 2600, "lin"),
            (YARD + 22, 2850, "lin"), (YARD + 28, 3250, "lin"),
            (WIRE - 1, 3250), (WIRE, 2440, "hold"), (WIRE + 8, 2950, "lin"), (WIRE + 14, 3330, "lin"), (WIRE + 18, 3580, "lin"),
            (WIRE + 24, 4050, "lin"), (WIRE + 28, 4180, "out"))
    fy = Tr((BIRD, 470), (BIRD + 6, 580, "out"), (OUT - 1, 580), (OUT, 700, "hold"), (OUT + 4, 610, "lin"), (OUT + 10, 548, "out"),
            (OUT + 20, 640, "in"), (YARD - 1, 640), (YARD, 552, "hold"), (YARD + 6, 726, "io"), (YARD + 16, 744, "lin"),
            (YARD + 22, 690, "in"), (YARD + 28, 590, "lin"),
            (WIRE - 1, 590), (WIRE, 640, "hold"), (WIRE + 8, 430, "io"), (WIRE + 14, 196, "out"), (WIRE + 18, 222, "in"),
            (WIRE + 24, 340, "lin"), (WIRE + 28, 372, "out"))
    flap = lambda f: (-70, 40, -30, 55)[(f // 2) % 4]
    perch = (NEST[0] + 40, NEST[1] - 34)
    sill = (SILL[0] - 2, sets.SILL_Y - 12)
    spot = (1330, sets.FLOOR - 4)
    stand = dict(s=S, face=-1)
    sitting = Poses(
        (BIRD + 6, bpose(at=(sill[0] + 24, sill[1] - 44), wing=-75, feet="reach", lean=-18, **stand)),
        (BIRD + 8, bpose(at=sill, sq=.78, lean=6, **stand), "out"), (BIRD + 10, bpose(at=sill, sq=1.06, **stand), "out"),
        (BIRD + 12, bpose(at=sill, head=(4, -6), nod=-16, **stand), "snap"), (BIRD + 15, bpose(at=sill, head=(4, -6), nod=-16, **stand)),
        (BIRD + 16, bpose(at=sill, head=(8, 8), nod=24, pupil=1.5, lean=10, **stand), "snap"),      # she has seen the loose end
        (BIRD + 21, bpose(at=sill, head=(8, 8), nod=24, pupil=1.5, lean=10, **stand)),
        (BIRD + 22, bpose(at=sill, sq=.74, lean=18, head=(4, 8), **stand), "out"),                  # crouch
        (BIRD + 24, bpose(at=(sill[0] - 40, sill[1] - 40), sq=1.2, lean=-20, wing=-70, feet="dangle", **stand), "snap"),
        (BIRD + 30, bpose(at=(1470, 780), wing=30, lean=4, feet="dangle", **stand), "lin"),
        (BIRD + 32, bpose(at=(spot[0] + 30, spot[1] - 40), wing=-70, lean=-16, feet="reach", **stand), "out"),
        (BIRD + 34, bpose(at=spot, sq=.74, lean=8, **stand), "out"),
    )
    visit = Poses(                                               # at the very end she comes to the sill
        (WAVE + 8, bpose(at=(sill[0] + 330, sill[1] - 250), wing=30, lean=-10, feet="tuck", **stand)),
        (WAVE + 14, bpose(at=(sill[0] + 24, sill[1] - 44), wing=-75, feet="reach", lean=-18, **stand), "out"),
        (WAVE + 16, bpose(at=sill, sq=.78, lean=6, **stand), "out"), (WAVE + 18, bpose(at=sill, sq=1.06, **stand), "out"),
        (WAVE + 20, bpose(at=sill, head=(-4, -8), nod=-22, beak=.7, **stand), "snap"), (WAVE + 23, bpose(at=sill, head=(-4, -8), nod=-22, beak=.7, **stand)),
        (WAVE + 24, bpose(at=sill, head=(0, 0), nod=0, **stand), "out"), (WAVE + 26, bpose(at=sill, head=(-4, -8), nod=-22, beak=.7, **stand), "snap"),
        (CODA, bpose(at=sill, head=(-4, -8), nod=-22, beak=.7, **stand)),
    )

    def hero_at(f):
        """Her pose in the world, or None when she is somewhere a close shot shows instead."""
        if f < BIRD or THEFT <= f < OUT:
            return None
        if f >= WAVE:
            if f < WAVE + 8:
                return None
            p = visit(f)
            if f < WAVE + 15:
                p["wing"] = flap(f)
            return p
        if f < BIRD + 6 or OUT <= f < NEST_T:
            if f >= WIRE + 28:
                return bpose(at=perch, s=S, face=-1, sq=1 + settle(f, WIRE + 28, -.2, 6, .3))
            w = flap(f)
            down = w > 0
            return bpose(at=(fx(f), fy(f) + (-9 if down else 7) * S), s=S, face=-1 if f < BIRD + 6 else 1, wing=w,
                         wbend=.6 if w < 0 else -.6, lean=(-22 if f < WIRE + 18 else -6) + (7 if down else -6), feet="tuck",
                         tail=16 if down else -10)
        if f < THEFT:
            p = sitting(f)
            if p["wing"] is not None and BIRD + 25 <= f < BIRD + 32:
                p["wing"] = flap(f)
            return p
        if f >= TAUT:                                          # at the nest, the thread in her beak, pulling
            j = settle(f, arrive(NEST[0]) + 2, 16, 6, .25)
            return bpose(at=(perch[0] - 10 + j, perch[1]), s=S, face=-1, lean=-24 + j, head=(-4, -4), nod=-10, wing=flap(f),
                         feet="stand")
        return bpose(at=perch, s=S, face=-1)

    # ------------------------------------------------------------ the knitter's acting
    one = dict(needles=0)
    brace = dict(brow=(-2, 22), eye="half", mouth="grit")
    p_fwd = kpose(lean=24, hand_f=(306, -428), hand_n=(150, -368), head=(22, 0), tilt=6, **brace, **one)
    p_back = kpose(lean=-4, hand_f=(140, -400), hand_n=(296, -394), head=(-4, 0), tilt=-8, **brace, **one, feet=(20, -18))
    jerked = kpose(lean=44, hand_n=(300, -380), hand_f=(372, -440), head=(40, -8), tilt=-22, eye="wide", brow=(12, -8), pom=-34,
                   specs=(4, -8), shrug=12, mouth="o", **one)
    dug_in = kpose(lean=-32, hand_n=(20, -346), hand_f=(84, -400), head=(-16, -4), tilt=-18, eye="squeeze", brow=(-2, 24),
                   feet=(70, -90), pom=30, shrug=14, mouth="grit", **one)
    holding = kpose(lean=12, hand_n=(136, -346), hand_f=(218, -420), eye="wide", brow=(10, -6), head=(14, -6), tilt=-6, mouth="o",
                    **one)
    at_wall = kpose(lean=26, hand_n=(300, -352), hand_f=(368, -404), head=(20, -4), tilt=-30, eye="squeeze", brow=(-2, 24),
                    feet=(40, -96), pom=-30, shrug=14, mouth="grit", specs=(3, -6), **one)
    hauling = Poses((PULL1, p_fwd), (PULL1 + 8, p_back, "out"), (PULL1 + 10, p_back), (PULL1 + 18, p_fwd, "out"), (PULL1 + 20, p_fwd),
                    (PULL1 + 28, p_back, "out"), (TREE1, p_back))
    skid1 = Poses((SKID1, p_back), (SKID1 + 2, jerked, "snap"), (SKID1 + 10, jerked), (SKID1 + 14, holding, "back"), (SKID1 + 17, holding),
                  (SKID1 + 22, dug_in, "out"), (SKID1 + 24, dug_in))
    skid2 = Poses((SKID2, jerked), (SKID2 + 6, {**jerked, "lean": 36}), (SKID2 + 9, dug_in, "out"), (SKID2 + 10, dug_in),
                  (SKID2 + 12, {**jerked, "feet": (30, -40)}, "snap"), (SKID2 + 17, {**jerked, "feet": (40, -80)}), (SKID2 + 19, at_wall, "snap"),
                  (FACES, at_wall))
    look_stub = kpose(hand_n=(150, -396), hand_f=(196, -410), head=(6, 6), tilt=12, eye="open", look=(2, 5), brow=(6, -10), lean=4,
                      **one)
    worn = kpose(hand_n=(96, -316), hand_f=(150, -322), head=(2, -2), tilt=-2, eye="smile", brow=(6, -10), lean=0, shrug=-8,
                 mouth="smile", **one)
    pat = {**worn, "hand_n": (44, -452), "grip_n": "open", "wrist_n": -30, "shrug": 4}
    wave_ = {**worn, "lean": 14, "head": (14, -4), "tilt": -6, "eye": "open", "look": (5, -1), "hand_f": (300, -500), "grip_f": "open",
             "wrist_f": -60}
    nod_a = {**worn, "eye": "smile", "look": (5, -1), "head": (12, -4), "tilt": -6, "lean": 6, "mouth": "smile"}     # a nod to her, no wave:
    nod_b = {**nod_a, "head": (14, 6), "tilt": 10, "lean": 10}                                                     # the wave is for the winter
    lift = {**look_stub, "hand_n": (40, -440), "hand_f": (150, -452), "eye": "closed", "tilt": -4, "head": (0, -4)}
    wave2 = {**wave_, "hand_f": (262, -524), "wrist_f": -86}
    ending = Poses((WAVE, look_stub), (WAVE + 4, look_stub), (WAVE + 8, lift, "io"), (WAVE + 10, pat, "out"),
                   (WAVE + 13, pat), (WAVE + 16, worn, "io"), (WAVE + 19, {**worn, "eye": "open", "look": (5, -1), "head": (10, -4)}, "out"),
                   (WAVE + 21, nod_a, "out"), (WAVE + 24, nod_b, "io"), (WAVE + 27, nod_a, "io"), (CODA, nod_a))
    admire = kpose(hand_n=(120, -398), hand_f=(166, -420), needle_n=-22, needle_f=-158, head=(-6, -8), tilt=-12, eye="smile",
                   brow=(8, -8), lean=-5, beard=1.05, mouth="smile")

    def acting(f):
        if f < WANT + 8:
            return knitting(f, 12, hum=False)
        if f < B1 + 6:                                         # he holds it up and thinks of winter
            a = Poses((WANT + 8, knitting(WANT + 8, 12, hum=False)), (WANT + 12, admire, "back"), (B1, admire),
                      (B1 + 6, knitting(B1 + 6, 12), "io"))(f)
            if WANT + 12 <= f < B1:
                sway = math.sin((f - WANT) / 20 * math.tau)
                a["tilt"] = a["tilt"] + 4 * sway
                a["head"] = (a["head"][0], a["head"][1] - 2 * abs(sway))
            return a
        if f < COST1:
            return knitting(f, 12)
        if f < COST2:                                          # he sways to his own tune, eyes shut
            a = knitting(f, 8, gusto=1.2)
            sw = math.sin((f - COST1) / 12 * math.pi)
            a.update(tilt=14 * sw, head=(6 * sw, -4 * abs(sw)), lean=3 * sw, pom=16 * sw, eye="smile", feet=(0, -10 * max(0, math.sin((f - COST1) / 6 * math.pi))))
            return a
        if f < NOTICE:                                         # and sings out, head back, needles flying
            a = knitting(f, 6, gusto=1.5)
            beat = (f - COST2) // 6 % 2
            a.update(tilt=-16 + 5 * beat, head=(-8, -6 - 4 * beat), lean=-8, mouth="o" if beat else "smile", eye="smile", brow=(10, -10), shrug=6 * beat,
                     pom=-14 + 20 * beat)
            return a
        if f < TREE1:
            return hauling(f)
        if f < SKID2:
            return skid1(f)
        if f < WAVE:
            return skid2(f)
        return ending(f)

    def scarf_draw(f, u, top, c0):
        if u <= .012:
            k.scarf.hide(f)
            k.scarf_rows.hide(f)
            return top
        dense = resample([top] + [(c0[0] + q[0], c0[1] + q[1]) for q in SCARF[1:]], 80)
        count = max(3, round(80 * u))
        c = dense[:count]
        k.scarf.draw(f, spline(hand(ribbon(c, 62), .7, ("scarf", f // 4)), k=.12))
        rows = ""
        for i in range(2, count - 1, 2):
            a, b = c[i - 1], c[i + 1]
            L = math.dist(a, b) or 1
            nx, ny = -(b[1] - a[1]) / L * 25, (b[0] - a[0]) / L * 25
            rows += f"M{c[i][0] - nx:.1f} {c[i][1] - ny:.1f}L{c[i][0] + nx:.1f} {c[i][1] + ny:.1f}"
        k.scarf_rows.draw(f, rows) if rows else k.scarf_rows.hide(f)
        return c[-1]

    left = Tr((0, 1), (THEFT, 1), (OUT, .84, "hold"), (YARD, .78, "lin"), (COST1, .66, "lin"), (WIRE, .46, "lin"), (COST2, .32, "lin"),
              (NEST_T, .16, "lin"), (NOTICE, .12, "lin"), (END, .12))
    heap = Tr((0, 0), (PULL1, 0), (PULL1 + 8, .3, "out"), (PULL1 + 18, .62, "out"), (PULL1 + 28, 1, "out"), (SKID1 + 1, 1),
              (SKID1 + 10, .3, "out"), (SKID2, .3), (SKID2 + 6, 0, "out"), (END, 0))

    # ------------------------------------------------------------ drawings
    def pick(x):
        """The frame at which the rising thread reaches what hangs at x."""
        f = int(arrive(x))
        line = sets.LINE_Y + 14 * math.sin(math.pi * clamp((x - sets.POSTS[0]) / (sets.POSTS[1] - sets.POSTS[0])))
        while f < PULL1 + 40 and thread_y(x, f) > line + 104:
            f += 1
        return f + f % 2
    t_pick = [pick(g_[0]) for g_ in GARMENTS]

    for a_, b_ in SPANS:
        for f in drawings(a_, b_):
            boil = f // 6 % 3
            c0, tp, piv = chair(f)
            room = True
            hp = hero_at(f)
            if hp:
                hp["boil"] = boil
                hero.draw(f, hp)
            else:
                hero.hide(f)
            # ---- the knitter, his scarf and the thread in the room
            if room:
                p = acting(f)
                p["boil"] = boil
                p["breath"] = math.sin(f / 40 * math.tau) * .5
                if PULL1 <= f < WAVE:
                    p["sweat"] = 2 if f < SKID2 else 3
                    p["pom"] = p["pom"] + settle(f, SKID1 + 2, 26, 8, .2) + settle(f, SKID2 + 19, 30, 8, .2)
                k.draw(f, p, at=rot(c0, tp, piv), turn=tp)
                hand_f, hand_n = k.at["hand_f"], k.at["hand_n"]
                top = lerp(k.tip_f, (c0[0] + 112, c0[1] - 340), .5)
                at_b = (sets.BALL[0], sets.BALL[1] - 30)
                if f < NOTICE:
                    u = left(f)
                    end = scarf_draw(f, u, top, c0)
                    ball_draw(ball_disc, ball_wraps, f, (at_b[0] + (1.5 if (f // 6) % 2 else 0), at_b[1] + 16), 15, f * 3)
                    work.draw(f, spline([(at_b[0] + 20, at_b[1] - 26), (at_b[0] + 120, at_b[1] - 200), lerp(hand_n, (c0[0] + 20, c0[1] - 300), .4),
                                         (hand_n[0] + 10, hand_n[1] + 16)], closed=False))
                    stub.hide(f)
                    stub_rows.hide(f)
                    stub_pin.hide(f)
                    if f < THEFT:                                   # the loose end: a curl that twitches with every stitch
                        tw = settle(f, f - f % 12, 7, 6, .35)
                        curl = [end, (end[0] + 30, end[1] - 4), (end[0] + 62, end[1] + 4 - tw * .3), (end[0] + 86, end[1] - 8 - tw),
                                (end[0] + 80, end[1] - 26 - tw), (end[0] + 64, end[1] - 20 - tw * .6)]
                        line.draw(f, spline(curl, closed=False))
                    elif OUT <= f < YARD and hp and hp["at"][0] < SILL[0] - 10:
                        zig = (1 if (f // 2) % 2 else -1) * 12
                        bk = hero.beak
                        mid = lerp(end, bk, .5)
                        line.draw(f, running([(end[0] + zig, end[1]), (mid[0], max(mid[1], min(end[1], bk[1]) + 40) + 40), bk], f, 4))
                    else:
                        zig = (1 if (f // 2) % 2 else -1) * 18 * min(u * 8, 1)
                        e2 = (end[0] + zig, end[1])
                        fl = sets.FLOOR - 8
                        if e2[1] > fl - 60:                         # it runs along the floor, then up to the sill
                            pts_ = [e2, (lerp(e2[0], 1460, .5), fl), (1460, fl - 6), (1610, 770), SILL]
                        else:
                            pts_ = [e2, (lerp(e2[0], 1400, .4), lerp(e2[1], fl, .8)), (1440, fl - 10), (1610, 770), SILL]
                        line.draw(f, running(pts_, f, 6))
                    slack.hide(f)
                    pile.hide(f)
                    over_f.hide(f)
                else:
                    k.scarf.hide(f)
                    k.scarf_rows.hide(f)
                    work.hide(f)
                    ball_disc.hide(f)
                    ball_wraps.hide(f)
                    # the stub of the scarf, still on its needle, in his lap; or in his hands at the end
                    lap = rot((c0[0] + 96, c0[1] - 262), tp, piv)
                    if f >= WAVE:
                        lap = lerp(hand_n, hand_f, .5) if f < WAVE + 10 else None
                    if lap:
                        sq_ = [(-34, -6), (34, -10), (40, 60), (52, 118), (-14, 126), (-26, 64)]
                        stub.draw(f, spline(hand([(lap[0] + q[0], lap[1] + q[1], .6) for q in sq_], 1, ("stub", boil)), k=.1))
                        stub_rows.draw(f, "".join(poly([(lap[0] - 30 + y_ * .1, lap[1] + y_), (lap[0] + 34 + y_ * .14, lap[1] + y_ - 3)], False)
                                                  for y_ in (10, 28, 46, 64, 82, 100)))
                        stub_pin.draw(f, poly([(lap[0] - 78, lap[1] + 2), (lap[0] + 70, lap[1] - 12)], False))
                    else:
                        for part in (stub, stub_rows, stub_pin):
                            part.hide(f)
                    if f < WAVE:
                        fwd_f = hand_f[0] >= hand_n[0]
                        grip, other = (hand_f, hand_n) if fwd_f else (hand_n, hand_f)
                        buzz = 3 + 6 * math.exp(-(f - PULL1) * .2)
                        for t0 in (SKID1 + 2, SKID2, SKID2 + 12, SKID2 + 19):
                            if f >= t0:
                                buzz += 7 * math.exp(-(f - t0) * .25)
                        line.draw(f, taut(grip, SILL, f, 2, buzz))
                        h = heap(f)
                        feet_ = (c0[0] + 250, sets.FLOOR - 6)
                        d_sl = [grip, lerp(grip, other, .5), other]
                        if lap:
                            d_sl += [(other[0] - 10, other[1] + 50), (lap[0] + 34, lap[1] + 20)]
                        slack.draw(f, spline(d_sl, closed=False))
                        if h > .02:                                # what he has won so far lies at his feet
                            rnd = random.Random(7)
                            d = spline([other, (other[0] + 30, other[1] + 120), (feet_[0], feet_[1] - 30 * h)], closed=False)
                            for i in range(int(3 + 12 * h)):
                                ox, oy = rnd.uniform(-90, 90) * (.4 + h), -rnd.uniform(0, 50) * h
                                r_ = rnd.uniform(16, 34)
                                d += spline(hand(oval(feet_[0] + ox, feet_[1] + oy - r_ * .3, r_, r_ * .5, 7, turn=rnd.uniform(-30, 30)), 2,
                                                 ("pile", i, f // 4)))
                            pile.draw(f, d)
                        else:
                            pile.hide(f)
                        over_f.draw(f, k.thumb_d["hand_f"])
                    else:
                        for part in (line, slack, pile, over_f):
                            part.hide(f)
                # round his neck at the very end
                if f >= WAVE + 10:
                    worn_scarf(wrap, tail, f, k, long_=.0, wind=0, s=.46, front=True)
                else:
                    wrap.hide(f)
                    tail.hide(f)
                # hummed notes
                if B1 + 8 <= f < NOTICE:
                    d = ""
                    for j in range(3):
                        t_ = (f - WANT - j * 16) % 48
                        hd = k.hx((70, -30))
                        d += note((hd[0] + 30 + t_ * 2.2 + 12 * math.sin(t_ * .3 + j), hd[1] - 20 - t_ * 3.2), 1.1, 10 * math.sin(t_ * .2 + j))
                    notes.draw(f, d)
                else:
                    notes.hide(f)
            # ---- outside: the wire and the birds on it
            wire_p.draw(f, spline([(x, wire_y(x, f)) for x in (*range(1800, sets.POLES[0], 200), sets.POLES[0], *range(sets.POLES[0] + 50, sets.POLES[1], 50),
                                                              sets.POLES[1], *range(sets.POLES[1] + 100, 4700, 200))], closed=False, k=.14))
            ly = lambda x: sets.LINE_Y + 14 * math.sin(math.pi * clamp((x - sets.POSTS[0]) / (sets.POSTS[1] - sets.POSTS[0])))
            line_p.draw(f, spline([(x, ly(x)) for x in range(sets.POSTS[0], sets.POSTS[1] + 1, 110)], closed=False))
            for i, (x, b) in enumerate(zip(FLOCK, flock)):
                face = (1, -1, 1, 1, -1)[i]
                sc = (.5, .57, .46, .53, .6)[i]
                slid = clamp((f - arrive(XW) - 2) / 8) if f >= TAUT else 0
                x_ = lerp(x, XW + (-92, -44, 40, 86, 132)[i], slid * slid * (3 - 2 * slid))
                y = wire_y(x_, f)
                look = (int((f + i * 17) / 26) % 3) - 1
                p = bpose(at=(x_, y - 14), s=sc, face=face, head=(2 * look, -3 * abs(look)), nod=-9 * look, boil=boil,
                          blink=1 if (f // 2 + i * 7) % 29 == 3 else 0, tail=6 * math.sin(f / 13 + i))
                if hp and WIRE <= f < NEST_T:                       # they watch her come, duck as she goes over, and watch her go
                    dx = hp["at"][0] - x_
                    near = abs(dx) < 170 and hp["at"][1] < y + 60
                    p.update(face=1 if dx > 0 else -1, head=(4, -8), nod=-22 if abs(dx) > 170 else -34, pupil=1.3, blink=0)
                    if near:
                        p.update(sq=.7, head=(2, 10), nod=10, lean=12, blink=1)
                elif f >= TAUT and 0 < slid < 1:                    # the wire has gone from under them
                    p.update(wing=(-60, 30, -40, 20)[(f // 2) % 4], feet="dangle", sq=1.12, pupil=1.5, lean=(18 if x_ < XW else -18) * (1 if face > 0 else -1),
                             at=(x_, y - 20))
                elif f >= TAUT and slid >= 1:                       # all in a heap in the dip
                    p.update(sq=.82 + settle(f, arrive(XW) + 10, .16, 6, .3), pupil=1.5, head=(0, -6), nod=-14, at=(x_, y - 14 - (i % 2) * 22))
                b.draw(f, p)
            if TAUT <= f < TAUT_W + 14 and 9 <= f - arrive(XW) < 15:      # feathers where they met
                kq = f - arrive(XW) - 9
                puff.draw(f, "".join(spline(oval(XW + 20 + math.cos(a_) * (40 + kq * 14), wire_y(XW, f) - 40 + math.sin(a_) * (30 + kq * 10), 12 - kq, 8 - kq * .6, 6,
                                                 turn=math.degrees(a_))) for a_ in (-2.6, -1.9, -1.2, -.5, .3)))
            else:
                puff.hide(f)
            # ---- the nest, far off
            tw = [(NEST[0] - 44, NEST[1] - 4), (NEST[0] + 44, NEST[1] - 6), (NEST[0] + 34, NEST[1] + 26), (NEST[0], NEST[1] + 34), (NEST[0] - 32, NEST[1] + 26)]
            nest_tw.draw(f, spline(hand(tw, 1.5, ("ntw", boil)), k=.2))
            if f >= NEST_T:
                nest_red.draw(f, spline(hand([(q[0], q[1] + 4) for q in tw], 1.5, ("nred", boil)), k=.2))
            else:
                nest_red.hide(f)
            kids_p.draw(f, "".join(spline(oval(NEST[0] - 22 + j * 22, NEST[1] - 12 - (3 if (f // 4 + j) % 3 == 0 else 0), 10, 10, 6)) for j in range(3)))
            # ---- the washing
            h_now = hauled(f)
            head_at = None
            for i, ((x, shape, color, pegs), (cloth, peg)) in enumerate(zip(GARMENTS, garments)):
                t_up = t_pick[i]                                    # when the thread comes up under it
                if f < t_up or f < TAUT:
                    y = ly(x)
                    wind = 4 * math.sin((f + i * 9) / 21 * math.tau) + 2 * math.sin((f + i * 5) / 9 * math.tau)
                    since = f - (YARD + 6 + (x - 2000) / 60)      # she goes by underneath
                    kick = 0
                    if YARD <= f < COST1 and since > -2:
                        kick = 26 * math.exp(-(since * .5) ** 2) + (20 * math.sin(since * 1.1) * math.exp(-since * .16) if since > 0 else 0)
                    xf = X((x, y + 4), skew=-(wind + kick), sy=1 + (.1 * math.exp(-(since * .5) ** 2) if YARD <= f < COST1 else 0))
                    pegs_d = "".join(poly([(x + px, ly(x + px) - 10), (x + px, ly(x + px) + 12)], False) for px in pegs)
                else:                                               # on the thread now, going wherever the thread goes
                    k_ = f - t_up
                    c_ = x - h_now
                    sw = settle(f, t_up, 30, 9, .16) + (hauled(f - 2) - h_now) * .12
                    if c_ >= SILL[0] + 30:
                        at = (c_, thread_y(c_, f) - (90 * math.sin(min(k_ / 6, 1) * math.pi) if k_ < 6 else 0))
                    else:                                           # hauled in at the window, along the thread to his fist
                        grip = k.at["hand_f"] if k.at["hand_f"][0] >= k.at["hand_n"][0] else k.at["hand_n"]
                        u_ = clamp((SILL[0] + 30 - c_) / 240, 0, .96 - i * .07)
                        at = lerp(SILL, grip, u_)
                        if i == 2 and u_ > .8:
                            head_at = f
                    xf = X(at, skew=-sw, turn=sw * .3)
                    pegs_d = ""
                    for j, px in enumerate(pegs):                   # the pegs go up, and come down somewhere else
                        cx_, cy_ = x + px + (5 - 3 * j) * k_, ly(x + px) - 30 * k_ + 2.0 * k_ * k_
                        a_r = math.radians(70 * k_ + 40 * j)
                        if cy_ < 1100:
                            pegs_d += poly([(cx_ - 13 * math.sin(a_r), cy_ - 13 * math.cos(a_r)), (cx_ + 13 * math.sin(a_r), cy_ + 13 * math.cos(a_r))], False)
                if i == 2 and f >= PULL1 + 26:                              # the long johns end up on his head
                    cloth.hide(f)
                    shadows[i].hide(f)
                    peg.hide(f)
                    continue
                outline = xf.pts(hand(shape, 1.0, ("g", i, boil)))
                cloth.draw(f, spline(outline, k=.13))
                if xf.at[0] > SILL[0] + 20:
                    shadows[i].draw(f, spline([(q[0] + 40, q[1] + 34, *q[2:]) for q in outline], k=.13))
                else:
                    shadows[i].hide(f)
                peg.draw(f, pegs_d) if pegs_d else peg.hide(f)
                if i == 3:
                    stripes.draw(f, "".join(poly(xf.pts([(-62, 30 + j * 30), (64, 28 + j * 30)]), False) for j in range(4)))
            if room and PULL1 + 26 <= f < WAVE:                      # draped over his hat, a leg down either side
                kq = f - SKID1 - 2
                sh = [(-46, -100), (40, -112), (74, -64), (80, 40), (56, 120), (34, 118), (40, 20), (10, -50), (-30, -40),
                      (-52, 30), (-60, 116), (-84, 112), (-82, 10), (-70, -60)]
                if kq < 0:
                    hat.draw(f, spline(k.hx.pts(hand(sh, 1.2, ("johns", boil))), k=.2))
                    johns_from[0] = k.hx((0, 0))
                elif kq < 10:                                        # the jolt throws them off behind him
                    u_ = kq / 10
                    land = (sets.CHAIR[0] - 250, sets.FLOOR - 40)
                    c_ = lerp(johns_from[0], land, u_)
                    xf_ = X((c_[0], c_[1] - 170 * math.sin(math.pi * u_)), turn=-200 * u_, sx=1.5, sy=1.5)
                    hat.draw(f, spline(xf_.pts(hand(sh, 1.2, ("johns", boil))), k=.2))
                else:                                                # and there they stay
                    heap_ = [(-90, -6), (-60, -40), (-10, -30), (30, -52), (80, -30), (100, 0), (40, 8), (-40, 10)]
                    hat.draw(f, spline([(sets.CHAIR[0] - 250 + q[0], sets.FLOOR - 4 + q[1]) for q in hand(heap_, 1.5, ("johnsf", boil))], k=.2))
            else:
                hat.hide(f)
            # ---- the thread outside
            if hp and OUT + 10 <= f < NEST_T and hp["wing"] is not None:
                bx, by = hp["at"][0] + 26, hp["at"][1] - 50
                over = f >= WIRE + 14
                xs = [x for x in range(int(SILL[0]), int(bx), 40)] + [bx]
                red_out.draw(f, spline([(x, slack_y(x, f, bx, by, over) + (5 * math.sin(x / 60 + f) if x < bx - 200 else 0)) for x in xs], closed=False, k=.2))
            elif WIRE + 28 <= f < T["FREE"]:
                xs = list(range(int(SILL[0]), NEST[0] - 30, 40)) + [NEST[0] - 30]
                red_out.draw(f, spline([(x, thread_y(x, f)) for x in xs], closed=False, k=.2))
            else:
                red_out.hide(f)
            # ---- dust from the chair's feet
            if (SKID1 + 2 <= f < SKID1 + 12) or (SKID2 <= f < SKID2 + 19):
                d = ""
                for j in range(4):
                    d += spline(hand(oval(c0[0] - 210 - j * 46 - (f % 4) * 8, sets.FLOOR - 6 - j * 5, 26 - j * 4, 16 - j * 3, 7), 2, ("dust", j, f)))
                for j in range(4):                                   # speed
                    y_ = sets.FLOOR - 120 - j * 96
                    d += poly([(c0[0] - 250 - j % 2 * 30, y_), (c0[0] - 430 - j % 2 * 50, y_ + 3), (c0[0] - 250 - j % 2 * 30, y_ + 9)])
                dust.draw(f, d)
            else:
                dust.hide(f)
            if room and f >= SKID1 + 2 and f < WAVE and c0[0] - sets.CHAIR[0] > 6:      # where the chair's feet have been
                d = ""
                for lx_ in (-150, 168):
                    for y_ in (0, 12):
                        d += poly([(sets.CHAIR[0] + lx_, sets.FLOOR + 2 + y_), (c0[0] + lx_ - 16, sets.FLOOR + 2 + y_)], False)
                tracks.draw(f, d)
            else:
                tracks.hide(f)
        for part in (*yarn.parts, *props.parts, *neck_c.parts, *k.cels.parts, *out_c.parts, *far_thread.parts):
            part.hide(b_)
        hero.hide(b_)
        for b in flock:
            b.hide(b_)

    out_c.emit(g_far)
    for b in flock:
        b.emit(g_far)
    far_thread.emit(g_far)
    k.emit(g_people)
    neck_c.emit(g_people)
    yarn.emit(g_front)
    props.emit(g_front)
    hero.emit(g_top)
    puffs.emit(g_top)

    # ------------------------------------------------------------ cameras
    still = lambda v: (lambda f: v)
    want = camera(s, "want", still(840), still(486), lambda f: 1.25 + (f - WANT) * .0006, WANT, BIRD)
    wide = camera(s, "wide", still(1010), still(540), still(1.0), BIRD, THEFT)
    out_ = camera(s, "out", still(1060), still(540), still(1.0), OUT, YARD)
    yard = camera(s, "yard", lambda f: 2300 + (f - YARD) * .5, still(560), still(1.1), YARD, COST1)
    cost1 = camera(s, "cost1", still(830), lambda f: 560, lambda f: 1.3 + (f - COST1) * .002, COST1, WIRE)
    wirec = camera(s, "wire", lambda f: 3500 + (f - WIRE) * .5, still(400), still(.9), WIRE, COST2)
    cost2 = camera(s, "cost2", still(800), still(520), lambda f: 1.5 + (f - COST2) * .003, COST2, NEST_T)
    jolt = lambda f, t0: {0: 18, 2: -10, 4: 5}.get(f - t0, 0)
    yard2 = camera(s, "yard-taut", lambda f: 2300, lambda f: 560 + jolt(f, TAUT + 4), still(1.1), TAUT, TAUT_W)
    wire2 = camera(s, "wire-taut", still(3440), lambda f: 400 + jolt(f, TAUT_W + 6), still(1.0), TAUT_W, PULL1)
    pull = camera(s, "pull", still(1110), still(540), still(1.0), PULL1, TREE1)
    sk1 = camera(s, "skid1", lambda f: 1100 + jolt(f, SKID1 + 2), still(540), still(1.0), SKID1, T["TREE2"])
    sk2 = camera(s, "skid2", lambda f: 1240 + jolt(f, SKID2) + jolt(f, SKID2 + 12) + 2 * jolt(f, SKID2 + 18), still(540), still(1.0), SKID2, FACES)
    wave = camera(s, "wave", still(1400), still(500), lambda f: 1.3 + (f - WAVE) * .002, WAVE, CODA)
    for cam, at in ((wide, BIRD), (out_, OUT), (yard, YARD), (cost1, COST1), (wirec, WIRE), (cost2, COST2), (yard2, TAUT), (wire2, TAUT_W),
                    (pull, PULL1), (sk1, SKID1), (sk2, SKID2), (wave, WAVE)):
        s.cut(to=cam, at=at)
    return s
