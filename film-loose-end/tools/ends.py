"""The two ends of Loose End: the thread that writes the title, and the next winter."""

from __future__ import annotations

import math
import random

import nothing as n

from bird import Bird, pose as bpose
from kit import Cels, Poses, Tr, X, bezier, clamp, hand, lerp, mix, oval, poly, resample, ribbon, settle, spline, washed
from knitter import Knitter, pose as kpose
from look import *  # noqa: F401,F403
from stage import *  # noqa: F401,F403
from title import lettering
from tree import Chick

TITLE_S = 1.62
BASE = 660                                   # the line the writing sits on


def dense(pts, k: float = .19, per: int = 6) -> list:
    """Many points along the smooth line through `pts`, so that any length of it can be drawn."""
    P = [(p[0], p[1]) for p in pts]
    sharp = [p[2] if len(p) > 2 else 0 for p in pts]
    m = len(P)
    tan = lambda i: ((P[min(i + 1, m - 1)][0] - P[max(i - 1, 0)][0]) * (1 - sharp[i]) * k,
                     (P[min(i + 1, m - 1)][1] - P[max(i - 1, 0)][1]) * (1 - sharp[i]) * k)
    out = [P[0]]
    for i in range(m - 1):
        t0, t1 = tan(i), tan(i + 1)
        out += bezier(P[i], (P[i][0] + t0[0], P[i][1] + t0[1]), (P[i + 1][0] - t1[0], P[i + 1][1] - t1[1]), P[i + 1], per)[1:]
    return out


def build_title(T: dict):
    """The thread comes in, writes the two words, and is pulled on. At the very end it writes them again, and she lands on it."""
    s = n.Scene(W, H, fps=FPS, background=PAPER)
    WANT, ENDT, END = T["WANT"], T["ENDT"], T["END"]
    g = s.group()
    pts, width = lettering("loose end", (0, 0), TITLE_S)
    x0 = (W - width) / 2
    word = [(x0 + p[0], BASE + p[1], *p[2:]) for p in pts]
    lead = [(-120, BASE - 40), (60, BASE + 30), (x0 - 90, BASE - 6)]
    tail = [(x0 + width + 70, BASE - 30), (x0 + width + 190, BASE + 18), (W + 140, BASE - 60)]
    line = dense(lead + word + tail)
    N = len(line)
    i1 = len(dense(lead + word)) - 1                             # where the words end along it
    c = Cels()
    under = c.part(stroke=RED_DK, width=15)
    over = c.part(stroke=RED, width=10)
    light = c.part(stroke=mix(RED, "#FFFFFFFF", .3), width=3)
    hero = Bird()

    def lay(f, a: int, b: int, pull: float = 0.0, weigh=None):
        a, b = max(0, min(a, N - 2)), max(2, min(b, N))
        seg = line[a:b]
        if weigh:                                                # her weight on the far end
            wx, drop = weigh
            seg = [(x, y + drop * math.exp(-((x - wx) / 150) ** 2)) for x, y in seg]
        if len(seg) < 2:
            for p in (under, over, light):
                p.hide(f)
            return seg
        d = poly(seg, False)
        under.draw(f, d)
        over.draw(f, d)
        light.draw(f, poly([(x - 2, y - 3) for x, y in seg[::2]], False))
        return seg

    # the opening: written, held, then drawn on through and away
    head = Tr((0, 0), (2, 0), (26, i1 + 4, "io"), (32, i1 + 4), (WANT, N, "in"))
    foot = Tr((0, 0), (32, 0), (WANT, int(N * .7), "in"))
    for f in drawings(0, WANT):
        lay(f, int(foot(f)), int(head(f)))
        hero.hide(f)
    # the close: written once more; she comes down on the end of it
    t0 = ENDT
    last = min(N - 1, i1 + (N - i1) // 2)
    head2 = Tr((t0, 0), (t0 + 22, last + 2, "io"), (END, last + 2))
    perch = line[last]
    sit = dict(s=.9, face=-1)
    lands = Poses((t0 + 20, bpose(at=(perch[0] + 420, perch[1] - 420), wing=30, lean=20, feet="tuck", **sit)),
                  (t0 + 26, bpose(at=(perch[0] + 40, perch[1] - 70), wing=-70, lean=-18, feet="reach", **sit), "out"),
                  (t0 + 28, bpose(at=perch, sq=.76, lean=8, **sit), "in"), (t0 + 31, bpose(at=perch, sq=1.05, **sit), "out"),
                  (t0 + 33, bpose(at=perch, **sit)), (t0 + 36, bpose(at=perch, head=(-4, -6), nod=-16, **sit), "snap"),
                  (END, bpose(at=perch, head=(-4, -6), nod=-16, **sit)))
    for f in drawings(ENDT, END):
        drop = 0 if f < t0 + 28 else 26 + settle(f, t0 + 28, 22, 7, .25)
        lay(f, 0, int(head2(f)), weigh=(perch[0], drop))
        if f >= t0 + 20:
            p = lands(f)
            p["at"] = (p["at"][0], p["at"][1] + (drop if f >= t0 + 28 else 0))
            if f < t0 + 28:
                p["wing"] = (-70, 40, -30, 55)[(f // 2) % 4]
            p["blink"] = 1 if f in (t0 + 40, t0 + 41) else 0
            p["boil"] = f // 6 % 3
            hero.draw(f, p)
        else:
            hero.hide(f)
    c.emit(g)
    hero.emit(g)
    cam = camera(s, "title", lambda f: 960, lambda f: 540, lambda f: 1.0 + ((f if f < WANT else f - ENDT) * .0006), 0, END)
    return s


def build_coda(T: dict):
    """Next winter, in one picture: the scarf he got, and where the rest of it went."""
    s = n.Scene(W, H, fps=FPS, background="#E4ECEFFF")
    CODA, ENDT = T["CODA"], T["ENDT"]
    GROUND = 880
    g = s.group()
    panel(g, "#DCE7ECFF", "wintersky", WASH_LT)
    hills = [(-80, 1140, 1), (-80, 700)] + [(x, 690 - 70 * math.sin(x / 420 + 1) - 30 * math.sin(x / 170)) for x in range(0, 2001, 200)] + [(2000, 1140, 1)]
    patch(g, hills, "#C9D9E3FF", seed="farsnow", wobble=4, wash=WASH_LT, k=.2)
    far = g
    rise = lambda x: 90 * clamp((x - 760) / 520) ** 2 * (3 - 2 * clamp((x - 760) / 520))       # her tree stands on its hill
    ground = [(-80, 1140, 1), (-80, GROUND - 30)] + [(x, GROUND - 26 * math.sin(x / 300) - 12 * math.sin(x / 110 + 2) - rise(x)) for x in range(0, 2001, 160)] + [(2000, 1140, 1)]
    patch(g, ground, WHITE, seed="csnow", wobble=4, wash=None, k=.2)
    for i, (a, b) in enumerate((((80, 960), (700, 990)), ((900, 1010), (1500, 980)), ((1300, 930), (1880, 950)), ((300, 1040), (900, 1050)))):
        swath(g, a, b, "#D2DEE6FF", 46, tip=TIP_WET)
    # the tree, bare
    tx_, fork = 1400, (1400, 470)
    U = 100
    limbs = [([(tx_ - 34, GROUND - 60), (tx_ - 10, 680), fork], 124), ([fork, (1270, 400 - U), (1100, 250 - U), (980, 70 - U)], 66),
             ([fork, (1540, 390 - U), (1720, 250 - U), (1860, 60 - U)], 70), ([(1200, 340 - U), (1140, 220 - U), (1190, 90 - U)], 30),
             ([(1640, 310 - U), (1780, 300 - U), (1920, 230 - U)], 34), ([(1070, 220 - U), (950, 220 - U), (840, 170 - U)], 24),
             ([(tx_ - 16, 640), (1250, 560), (1120, 540)], 30), ([(tx_ + 4, 600), (1560, 540), (1680, 560)], 26)]
    for i, (line_, w) in enumerate(limbs):
        patch(g, ribbon(resample(line_, 12), w), BARK, seed=("climb", i), wobble=3, k=.14)
    for i, (line_, w) in enumerate(limbs[1:]):                 # snow lying along the tops of the boughs
        pts = resample(line_, 10)
        top = [(x, y - w * .42) for x, y in pts[2:9]]
        ink_line(g, top, max(9, w * .3), WHITE, tip=TIP_DRY)
    patch(g, oval(tx_ - 20, GROUND - 70, 230, 46, 10), WHITE, seed="cdrift", wobble=4, wash=None)
    for i in range(7):                                         # he has walked out here: his prints in the snow
        fx_ = 30 + i * 74
        patch(g, oval(fx_, GROUND + 78 + (14 if i % 2 else -14) - i * 2, 26, 11, 7, turn=-8), "#C3D2DDFF", seed=("print", i), wobble=1.5, wash=None)
    behind = g.group()
    nest_g = g.group()
    over = g.group()
    NX, NY, NR = fork[0], fork[1] - 96, 112
    lip = NY - NR * .34
    patch(behind, oval(NX, lip, NR * .94, NR * .24, 12), RED_DK, seed="chollow", wobble=1.5, wash=None)
    bowl = [(NX + NR * 1.04 * math.cos(math.radians(a_)), NY + NR * math.sin(math.radians(a_))) for a_ in range(-20, 201, 20)]
    rim = [(NX - NR * .96 * math.cos(math.radians(a_)), lip + NR * .22 * math.sin(math.radians(a_))) for a_ in range(20, 161, 28)]
    patch(nest_g, bowl + rim, RED, seed="cnest", wobble=2.5, wash=WASH, k=.2)
    for h_, tilt in ((-.1, 6), (.12, -8), (.34, 5), (.56, -6), (.78, 4)):
        half = math.sqrt(1 - h_ * h_) * NR
        ink_line(nest_g, [(NX - half, NY + h_ * NR - tilt), (NX, NY + h_ * NR + NR * .16), (NX + half, NY + h_ * NR + tilt)], 6, RED_DK)
    ink_line(nest_g, [(NX - NR * .8, lip + 30), (NX - NR * .2, NY + NR * .5), (NX + NR * .5, NY + NR * .84)], 6, RED_DK)
    ink_line(nest_g, [(NX - NR * .9, NY + NR * .3), (NX - NR * 1.2, NY + NR * .9), (NX - NR * 1.1, NY + NR * 1.5)], 7, RED)        # one loose end, of course
    rnd = random.Random(12)
    for i in range(9):                                         # the heap he let them have, pressed into shape
        a_ = rnd.uniform(0, math.tau)
        cx_, cy_ = NX + math.cos(a_) * rnd.uniform(.1, .8) * NR, NY + math.sin(a_) * rnd.uniform(.1, .7) * NR * .7
        r_ = rnd.uniform(22, 44)
        lp = oval(cx_, cy_, r_, r_ * .6, 9, turn=rnd.uniform(-40, 40))
        ink_line(nest_g, lp + lp[:2], 5, RED_DK if i % 2 else "#EC5A43FF", tip=None)
    # the birds, tucked in: she, and the three, who are birds now (the smallest still wears its bit of shell)
    mother = Bird()
    young = [Bird() for _ in range(3)]
    flyer = Bird()                                             # the smallest, when it comes over to him
    cap_c = Cels()
    cap = cap_c.part(fill=WHITE)
    cap2_c = Cels()
    cap2 = cap2_c.part(fill=WHITE)

    def cap_draw(part, f, b: Bird, face):
        r = 31 * b.head_s
        P = lambda q: (b.head_c[0] + face * q[0] * r, b.head_c[1] + q[1] * r)
        shape = [(-.8, -.52), (-.62, -.9), (-.2, -1.12), (.3, -1.06), (.66, -.76), (.7, -.56), (.44, -.72), (.2, -.54), (-.06, -.74), (-.3, -.54), (-.56, -.72)]
        part.draw(f, spline([(*P(q), .5 if i > 5 else 0) for i, q in enumerate(shape)], k=.16))

    # him
    MX, MS = 600, 1.06
    man = g.group(at=(MX, GROUND + 24), scale=(MS, MS), pivot=(0, 0))
    k = Knitter()
    sc = Cels()
    tail = sc.part(fill=washed(RED, WASH))
    wrap = sc.part(fill=washed(RED, WASH))
    fx = Cels()
    breath = fx.part(fill="#FFFFFFD0")
    flakes = fx.part(fill=WHITE)
    chirp = fx.part(stroke=INK, width=5)
    t0 = CODA
    cold = kpose(legs="stand", needles=0, hand_n=(40, -330), hand_f=(96, -318), shrug=16, head=(0, 4), tilt=4, eye="open", look=(4, -3), brow=(4, -4),
                 mouth="", feet=(0, 0))
    seen = {**cold, "head": (8, -6), "tilt": -10, "brow": (10, -10), "shrug": 6, "mouth": "smile", "look": (5, -4)}
    wave_a = {**seen, "hand_f": (150, -520), "grip_f": "open", "wrist_f": -70, "lean": 6, "eye": "smile", "shrug": -4}
    wave_b = {**wave_a, "hand_f": (214, -506), "wrist_f": -40}
    snug = {**seen, "hand_n": (30, -452), "grip_n": "open", "wrist_n": -30, "eye": "smile", "tilt": 4, "head": (2, 0), "shrug": 10, "hand_f": (110, -330)}
    up_at = {**seen, "look": (2, -7), "head": (4, -2), "tilt": -4, "brow": (10, -14), "mouth": "o", "eye": "open", "hand_f": (110, -330), "shrug": 12}
    glad = {**up_at, "mouth": "smile", "eye": "smile", "shrug": -2, "tilt": 2}
    acts = Poses((t0, cold), (t0 + 10, cold), (t0 + 13, seen, "out"), (t0 + 16, seen), (t0 + 20, wave_a, "back"), (t0 + 23, wave_b, "io"),
                 (t0 + 26, wave_a, "io"), (t0 + 29, wave_b, "io"), (t0 + 32, wave_a, "io"), (t0 + 36, seen, "io"), (t0 + 40, seen), (t0 + 42, up_at, "snap"),
                 (t0 + 48, up_at), (t0 + 52, glad, "out"), (ENDT, glad))
    pops = (t0 + 6, t0 + 12, t0 + 15, t0 + 18)                 # her, then the three
    spots = ((1530, 536), (1600, 532), (1662, 538))           # in a row on the low bough, biggest first
    sizes = (.66, .58, .5)
    flyer_face = lambda f: -1 if f < t0 + 54 else 1
    FLY0, FLY1 = t0 + 30, t0 + 42                              # the smallest comes across, and lands on his hat
    for f in drawings(CODA, ENDT):
        boil, t = f // 6 % 3, f - t0
        p = acts(f)
        p["boil"] = boil
        jit = random.Random(f).uniform(-2, 2) if t < 10 else 0
        if f >= FLY1:
            p["pom"] = p["pom"] + settle(f, FLY1, -30, 6, .25)
            p["head"] = (p["head"][0], p["head"][1] + settle(f, FLY1, 10, 6, .3))
        k.draw(f, p, at=(jit, 0))
        worn_scarf(wrap, tail, f, k, long_=.0, wind=0, s=.46, front=True)
        d = ""
        for b0 in (t0 + 2, t0 + 22, t0 + 50):                    # his breath
            if b0 <= f < b0 + 10:
                u = (f - b0) / 10
                c_ = (MX + MS * (70 + 70 * u), GROUND + 24 + MS * (-486 - 30 * u))
                d += spline(hand(oval(c_[0], c_[1], 14 + 26 * u, 11 + 18 * u, 8), 2, ("breath", f // 2)))
                d += spline(oval(c_[0] + 30 + 20 * u, c_[1] - 16, 8 + 12 * u, 7 + 9 * u, 6))
        breath.draw(f, d) if d else breath.hide(f)
        rnd = random.Random(3)
        d = ""
        for i in range(60):
            x0_, y0_, v = rnd.uniform(-60, 1980), rnd.uniform(0, 1160), rnd.uniform(3, 7)
            r_ = rnd.uniform(4, 9)
            d += spline(oval(x0_ + 24 * math.sin(f * .07 + i), (y0_ + f * v) % 1160 - 40, r_, r_ * .92, 5))
        flakes.draw(f, d)
        # the family
        d = ""
        if f >= pops[0]:
            k_ = f - pops[0]
            up_ = min(k_ / 4, 1)
            m_at = (NX - 60, lip + 70 - 50 * up_ + settle(f, pops[0] + 4, 8, 6, .3))
            calling = 4 <= k_ < 10 or (f >= t0 + 20 and (f // 3) % 2 == 0)
            mother.draw(f, bpose(at=m_at, s=1.12, face=-1, feet="none", head=(0, -4), nod=-10, beak=.5 if calling else 0,
                                 wing=(-60, 20)[(f // 3) % 2] if t0 + 20 <= f < t0 + 34 else None, blink=1 if k_ in (12, 13) else 0, boil=boil))
            if 4 <= k_ < 10:
                b_ = mother.beak
                d += "".join(poly([(b_[0] - 14 + math.cos(a_) * 16, b_[1] + math.sin(a_) * 16), (b_[0] - 14 + math.cos(a_) * 40, b_[1] + math.sin(a_) * 40)], False)
                             for a_ in (-2.7, -3.14, 2.7))
        else:
            mother.draw(f, bpose(at=(NX - 60, lip + 70), s=1.12, face=-1, feet="none", head=(0, 6), nod=14, blink=1, boil=boil))
        for i, b in enumerate(young):
            sz = sizes[i]
            if i == 2 and f >= FLY0:
                b.hide(f)
                cap.hide(f)
                continue
            if f >= pops[i + 1]:                                 # awake: up, a shake, and then all of them at once
                k_ = f - pops[i + 1]
                hop = 14 * abs(math.sin((f - t0) / 6 * math.pi + i)) if f >= t0 + 20 else 0
                b.draw(f, bpose(at=(spots[i][0], spots[i][1] - hop), s=sz, face=-1, sq=1 + settle(f, pops[i + 1], .22, 6, .3), head=(0, -4), nod=-12,
                                beak=.5 if (f // 2 + i) % 2 and k_ >= 4 else 0, wing=(-60, 20)[(f // 2) % 2] if hop > 9 else None,
                                feet="stand" if hop <= 9 else "dangle", boil=boil))
            else:                                                # asleep, head down in its feathers
                b.draw(f, bpose(at=spots[i], s=sz, face=-1, sq=.86, head=(-6, 14), nod=26, blink=1, boil=boil))
            if i == 2:
                cap_draw(cap, f, b, -1)
        if f >= FLY0:
            hat = k.hx((-6, -131))
            land = (MX + MS * hat[0], GROUND + 24 + MS * hat[1])
            if f < FLY1:
                u = (f - FLY0) / (FLY1 - FLY0)
                at = lerp((spots[2][0], spots[2][1] - 10), (land[0] + 30, land[1] - 30), u)
                w_ = (-70, 40, -30, 55)[(f // 2) % 4]
                flyer.draw(f, bpose(at=(at[0], at[1] - 150 * math.sin(math.pi * u) + (-8 if w_ > 0 else 6)), s=sizes[2], face=-1, wing=w_, feet="tuck" if u < .8 else "reach",
                                    lean=-14, wbend=.6 if w_ < 0 else -.6, boil=boil))
            else:
                k_ = f - FLY1
                look_dn = k_ >= 6
                flyer.draw(f, bpose(at=land, s=sizes[2], face=flyer_face(f), sq=1 + settle(f, FLY1, -.24, 6, .3), head=(2, 6) if look_dn else (0, -4),
                                    nod=20 if look_dn else -10, beak=.5 if k_ in (2, 3, 14, 15) else 0, boil=boil))
            cap_draw(cap2, f, flyer, flyer_face(f))
        else:
            flyer.hide(f)
            cap2.hide(f)
        chirp.draw(f, d) if d else chirp.hide(f)
    for b in young:
        b.emit(behind)
    cap_c.emit(behind)
    mother.emit(behind)
    sc.parts[0].emit(man)
    k.emit(man)
    sc.parts[1].emit(man)
    fx.emit(over)
    top = far.group()
    flyer.emit(top)
    cap2_c.emit(top)
    camera(s, "coda", lambda f: 990 - (f - CODA) * .3, lambda f: 520, lambda f: 1.02 + (f - CODA) * .0012, CODA, ENDT)
    return s
