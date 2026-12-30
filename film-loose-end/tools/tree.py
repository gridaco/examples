"""Her tree, close: a thin nest of twigs with three cold chicks in it, and everything the thread does there."""

from __future__ import annotations

import math
import random

import nothing as n

from bird import Bird, pose as bpose
from kit import Cels, Poses, Tr, X, clamp, hand, lerp, mix, oval, poly, resample, ribbon, rot, settle, spline, washed
from look import *  # noqa: F401,F403
from stage import *  # noqa: F401,F403

NEST = (960, 560)
R = 120
SRC = (-80, 1010)                            # the thread comes up from the house, down there to the left
TWIG = "#B8792EFF"
TWIG_DK = "#7A4E1CFF"
DOWN = "#A9C6E2FF"                           # the chicks
S = 1.25


class Chick:
    """A chick: mostly head. Each of the three has its own size, tuft and manner."""

    def __init__(self, cels: Cels, kind: int):
        c = cels
        self.kind = kind
        self.tail = c.part(fill=BLUE_LT)
        self.body = c.part(fill=washed(DOWN, WASH_LT))
        self.wing = c.part(fill=BLUE_LT)
        self.head = c.part(fill=washed(DOWN, WASH_LT))
        self.cheek = c.part(fill="#E7947F90")
        self.beak = c.part(fill=OCHRE)
        self.mouth = c.part(fill="#C4573BFF")
        self.white = c.part(fill=WHITE)
        self.pupil = c.part(fill=INK)
        self.glint = c.part(fill=WHITE)
        self.lid = c.part(stroke=INK, width=4)
        self.tuft = c.part(stroke=BLUE_LT, width=5)
        self.shell = c.part(fill=WHITE)
        self.crack = c.part(stroke="#C9BFA8FF", width=2.5)
        self.fluff = c.part(stroke=mix(DOWN, "#FFFFFFFF", .45), width=3)
        self.tear = c.part(fill="#F4FBFFFF")
        self.parts = [self.fluff, self.tear, self.tail, self.body, self.wing, self.head, self.cheek, self.beak, self.mouth, self.white, self.pupil, self.glint,
                      self.lid, self.tuft, self.shell, self.crack]
        self.r = (44, 38, 32)[kind]
        self.beak_at = (0, 0)
        self.rear = (0, 0)

    def hide(self, f):
        for p in self.parts:
            p.hide(f)

    def draw(self, f, at, *, face=-1, eye="open", look=(0, 0), open_=0.0, up=0.0, body=False, flap=None, lean=0.0, sq=1.0, s=1.0, boil=0, detail=False, tear=0.0):
        r = self.r * s
        x, y = at
        hx = X((x, y), turn=lean * face, sx=face / math.sqrt(sq), sy=sq)            # head space: +x is the way it faces
        P = lambda q: hx((q[0] * r, q[1] * r))
        self.head.draw(f, spline([P(q) for q in hand(oval(0, 0, 1, .95, 10), .03, ("chick", self.kind, boil))]))
        if body:
            bc = [P(q) for q in hand(oval(-.34, 1.12, .8, .74, 9, turn=-14), .03, ("chickb", self.kind, boil))]
            self.body.draw(f, spline(bc))
            self.tail.draw(f, spline([P((-.9, 1.0)), P((-1.5, .78)), P((-1.44, 1.2)), P((-.9, 1.44))], k=.2))
            self.rear = P((-1.4, 1.0))
            a = math.radians(flap if flap is not None else 64)
            w0 = (-.36, .86)
            tipw = (w0[0] - math.cos(a) * .98, w0[1] + math.sin(a) * .98)
            self.wing.draw(f, spline(ribbon([P(w0), P(lerp(w0, tipw, .5)), P(tipw)], [r * .5, r * .44, r * .1]), k=.2))
        else:
            for p in (self.body, self.tail, self.wing):
                p.hide(f)
        # beak: a kite that opens
        aim = -up * 1.1
        ux, uy = math.cos(aim), math.sin(aim)
        c_ = (.66 * ux, .1 + .62 * uy)
        ln, wd = .5 + .3 * open_, .2 + .44 * open_
        kite = lambda k_: [P((c_[0] - ux * ln * .45 * k_, c_[1] - uy * ln * .45 * k_)), P((c_[0] - uy * wd * k_, c_[1] + ux * wd * k_)),
                           P((c_[0] + ux * ln * k_, c_[1] + uy * ln * k_)), P((c_[0] + uy * wd * k_, c_[1] - ux * wd * k_))]
        kk = kite(1)
        self.beak.draw(f, spline([(*q, 1) if j == 2 else q for j, q in enumerate(kk)], k=.18))
        self.beak_at = kk[2]
        if open_ > .35:
            self.mouth.draw(f, spline(kite(.5 + .12 * open_), k=.2))
        else:
            self.mouth.hide(f)
        self.cheek.draw(f, spline([P(q) for q in oval(.3, .22, .2, .13, 6)]))
        # the eye: a white with a pupil, or a line when it is shut
        e0 = (.2, -.24)
        big = (.3, .34, .4)[self.kind] * (1.2 if eye == "wide" else 1)
        if eye in ("shut", "happy", "squeeze"):
            for p in (self.white, self.pupil, self.glint):
                p.hide(f)
            if eye == "squeeze":
                d = poly([P((e0[0] - .2, e0[1] - .14)), P((e0[0] + .12, e0[1])), P((e0[0] - .2, e0[1] + .14))], False)
            else:
                dy = .12 if eye == "shut" else -.14
                d = spline([P((e0[0] - .22, e0[1])), P((e0[0], e0[1] + dy)), P((e0[0] + .22, e0[1]))], closed=False)
            self.lid.draw(f, d)
        else:
            self.lid.hide(f)
            self.white.draw(f, spline([P(q) for q in oval(e0[0], e0[1], big, big * 1.04, 9)]))
            pr = big * (.5 if eye == "wide" else .74 if eye == "wet" else .6)
            pc = (e0[0] + look[0] * big * .36, e0[1] + look[1] * big * .36)
            self.pupil.draw(f, spline([P(q) for q in oval(pc[0], pc[1], pr, pr, 8)]))
            g_ = spline([P(q) for q in oval(pc[0] + pr * .34, pc[1] - pr * .38, pr * .3, pr * .3, 6)])
            if eye == "wet":
                g_ += spline([P(q) for q in oval(pc[0] - pr * .3, pc[1] + pr * .4, pr * .18, pr * .18, 5)])
            self.glint.draw(f, g_)
        if detail:                                               # close to: down on the back of the head, and under the eye
            d = ""
            for a_ in (150, 172, 196, 220, 244):
                c_, s_ = math.cos(math.radians(a_)), math.sin(math.radians(a_))
                d += poly([P((c_ * .72, s_ * .68)), P((c_ * .9, s_ * .86))], False)
            d += spline([P((e0[0] - big * .9, e0[1] + big * 1.02)), P((e0[0], e0[1] + big * 1.3)), P((e0[0] + big * .8, e0[1] + big * 1.06))], closed=False)
            self.fluff.draw(f, d)
        else:
            self.fluff.hide(f)
        if tear > 0:                                             # one tear, which grows and then runs
            run_ = max(0.0, tear - .5) * 2
            tc = (e0[0] + big * .5, e0[1] + big * (.9 + 2.4 * run_ * run_))
            tr_ = .09 + .09 * min(tear * 2, 1)
            self.tear.draw(f, spline([P((tc[0], tc[1] - tr_ * 1.7, 1)), P((tc[0] + tr_, tc[1])), P((tc[0], tc[1] + tr_)), P((tc[0] - tr_, tc[1]))], k=.22))
        else:
            self.tear.hide(f)
        tufts = (((-.1, -.9), (-.3, -1.36)), ((.06, -.92), (.02, -1.44)), ((.2, -.88), (.34, -1.3))) if self.kind == 0 else (
            ((0, -.92), (-.12, -1.3), (.14, -1.46), (.3, -1.26)),) if self.kind == 1 else ()
        if tufts:
            self.tuft.draw(f, "".join(spline([P(q) for q in tf], closed=False) for tf in tufts))
        else:
            self.tuft.hide(f)
        if self.kind == 2:                                       # the runt still wears a piece of its egg
            cap = [(-.8, -.62), (-.62, -1.0), (-.2, -1.22), (.3, -1.16), (.66, -.86), (.7, -.66), (.44, -.82), (.2, -.64), (-.06, -.84),
                   (-.3, -.64), (-.56, -.82)]
            self.shell.draw(f, spline([(*P(q), .5 if i > 5 else 0) for i, q in enumerate(cap)], k=.16))
            self.crack.draw(f, poly([P((-.1, -1.16)), P((0, -.96)), P((-.12, -.84))], False))
        else:
            self.shell.hide(f)
            self.crack.hide(f)


def build_tree(T: dict):
    s = n.Scene(W, H, fps=FPS, background=PAPER)
    nx, ny = NEST
    NEST_T, NOTICE, TREE1, SKID1, TREE2, SKID2, FACES, TREE3, TURN, FREE, WAVE, END = (T["NEST"], T["NOTICE"], T["TREE1"], T["SKID1"], T["TREE2"],
                                                                                    T["SKID2"], T["FACES"], T["TREE3"], T["TURN"], T["FREE"], T["WAVE"], T["END"])
    RUNT, SOFT = T["RUNT"], T["SOFT"]
    HER = FACES + 12                                 # the second half of the strain is hers

    sky = s.group()
    panel(sky, SKY, "treesky", WASH_LT)
    summer = s.group()
    for i, (x, y, r, c) in enumerate(((250, 150, 350, AUTUMN[1]), (1640, 120, 380, AUTUMN[1]), (960, 20, 300, AUTUMN[0]),
                                      (1840, 620, 230, AUTUMN[0]), (70, 600, 220, AUTUMN[0]),
                                      (620, 250, 190, AUTUMN[2]), (1300, 250, 200, AUTUMN[2]))):
        patch(summer, oval(x, y, r, r * .82, 11), c, seed=("leaf", i), wobble=16, wash=WASH_B)
    rnd = random.Random(8)
    for i in range(26):                              # loose leaves at the edge of the masses
        x, y = rnd.choice(((rnd.uniform(380, 820), rnd.uniform(330, 470)), (rnd.uniform(1100, 1560), rnd.uniform(380, 520)),
                           (rnd.uniform(120, 420), rnd.uniform(560, 800)), (rnd.uniform(1560, 1800), rnd.uniform(640, 880))))
        a = rnd.uniform(0, math.tau)
        swath(summer, (x, y), (x + 46 * math.cos(a), y + 46 * math.sin(a)), rnd.choice(AUTUMN),
              26, tip=TIP_INK, widths=(.2, 1, .1))

    wood = s.group()
    limbs = [([(880, 1150), (930, 930), (962, 740)], 150), ([(962, 770), (800, 540), (570, 340), (360, 40)], 86),
             ([(962, 770), (1130, 560), (1340, 390), (1580, 110)], 92), ([(700, 450), (640, 300), (700, 120)], 40),
             ([(1240, 470), (1420, 470), (1620, 380)], 44), ([(480, 250), (330, 260), (180, 200)], 30)]
    for i, (line_, w) in enumerate(limbs):
        patch(wood, ribbon(resample(line_ if len(line_) > 2 else line_, 14), w), BARK, seed=("limb", i), wobble=3,
              k=.14)
    swath(wood, (900, 1100), (960, 800), BARK_LT, 34, tip=TIP_DRY)
    for i, (line_, w) in enumerate(limbs[:3]):          # bark: dry strokes along the boughs, light on top, dark beneath
        pts = resample(line_, 16)
        for j, (off, col, wd, a_, b_) in enumerate(((-w * .24, BARK_LT, 13, 3, 9), (-w * .1, BARK_LT, 9, 8, 14),
                                                    (w * .28, BARK_DK, 12, 5, 12))):
            seg = []
            for q0, q1 in zip(pts[a_:b_], pts[a_ + 1:b_ + 1]):
                L_ = math.dist(q0, q1) or 1
                seg.append((q0[0] - (q1[1] - q0[1]) / L_ * off, q0[1] + (q1[0] - q0[0]) / L_ * off))
            ink_line(wood, seg, wd, col, tip=TIP_DRY)


    behind = s.group()                               # thread on its way in, the birds, whoever is in the nest
    front = s.group()
    over = s.group()

    yarn = Cels()
    lead = yarn.part(stroke=RED, width=6)            # from the house to her beak, or to the nest
    link = yarn.part(stroke=RED, width=6)            # from her beak to the nest
    coil = yarn.part(stroke=RED, width=6)            # coming off the nest, or falling onto it
    hollow_c = Cels()
    hollow = hollow_c.part(fill="#5A3A16FF")
    nest = Cels()
    twigs = nest.part(fill=washed(TWIG, WASH_B))
    sticks = nest.part(stroke=TWIG_DK, width=5)
    red = nest.part(fill=washed(RED, WASH))
    wraps = nest.part(stroke=RED_DK, width=5)
    heap_c = Cels()
    heap = heap_c.part(stroke=RED, width=7)
    heap_dk = heap_c.part(stroke=RED_DK, width=3)
    sock = heap_c.part(fill=washed(BLUE_LT, WASH_LT))
    fx_c = Cels()
    feathers = fx_c.part(fill=BLUE_LT)
    shiver = fx_c.part(stroke=WHITE, width=4)
    iris_c = Cels()
    iris = iris_c.part(fill="#18262EFF")
    rim_ = iris_c.part(stroke=INK, width=3)
    RUNT_AT = (NEST[0] - 6, NEST[1] - 78)
    RUNT_Z = Tr((T["RUNT"], 1.15), (T["RUNT"] + 3, 1.15), (T["RUNT"] + 9, 3.0, "io"), (T["SOFT"], 3.12, "lin"))
    mother = Bird()
    kid_c = Cels()
    kids = [Chick(kid_c, i) for i in range(3)]
    top_c = Cels()
    mother2 = Bird()
    kids2 = [Chick(top_c, i) for i in range(3)]                # the same four, when they come up through the heap
    drape = top_c.part(stroke=RED, width=7)
    flapc = lambda f: (-70, 40, -30, 55)[(f // 2) % 4]

    def nest_draw(f, at, wr: float, spin: float = 0.0, plump: float = 1.0, boil=0):
        """The nest: a thin bowl of twigs, and as much red thread wound round it as `wr` says (0 to 1)."""
        x, y = at
        r = R * plump
        lip = y - r * .34
        rx, ry = r * .94, r * .22
        hollow.draw(f, spline(hand(oval(x, lip, rx, ry + 3, 12), 1.5, ("hollow", boil))))
        pts = [(x + r * math.cos(math.radians(a_)), y + r * math.sin(math.radians(a_))) for a_ in range(-20, 201, 20)]
        rim = [(x - rx * math.cos(math.radians(a_)), lip + ry * math.sin(math.radians(a_))) for a_ in range(20, 161, 28)]
        twigs.draw(f, spline(hand(pts + rim, r * .018, ("bowl", boil)), k=.2))
        rnd_ = random.Random(4)
        d = ""
        for i in range(13):                                       # the twigs it is made of: they stick out, and there are gaps
            a_ = math.radians(rnd_.uniform(-10, 190))
            p0 = (x + r * .5 * math.cos(a_ + .5), y + r * .5 * math.sin(a_ + .5) + 10)
            p1 = (x + r * rnd_.uniform(1.04, 1.3) * math.cos(a_), y + r * rnd_.uniform(.96, 1.16) * math.sin(a_))
            if p1[1] > lip - 30:
                d += poly([p0, p1], False)
        sticks.draw(f, d)
        if wr <= .02:
            red.hide(f)
            wraps.hide(f)
            return
        cut = lerp(y + r * 1.02, lip - ry * 1.3, clamp(wr))          # the thread has covered it from the bottom up to here
        cov = [(px, max(py, cut)) for px, py in pts if True]
        if wr >= .98:
            cov = pts + rim
        red.draw(f, spline(hand(cov, r * .014, ("red", boil)), k=.2))
        d = ""
        rnd_ = random.Random(4)
        for h_ in (-.12, .1, .3, .52, .74):
            tilt = rnd_.uniform(-.12, .12) * r
            yy = y + h_ * r
            if yy < cut + 6:
                continue
            half = math.sqrt(1 - h_ * h_) * r * .97
            ph = math.sin(spin + h_ * 5) * r * .12                    # the wraps slide round as it spins
            d += f"M{x - half:.1f} {yy - tilt:.1f}Q{x + ph:.1f} {yy + r * .2:.1f} {x + half:.1f} {yy + tilt:.1f}"
        for sgn, ox in ((-1, 0), (1, 0), (-1, .5), (1, -.4)):          # and those that cross
            a0, c0_, b0 = (x + sgn * r * .8 + ox * r, lip + ry * .7), (x + sgn * r * .1 + ox * r, y + r * .5), (x - sgn * r * .5 + ox * r * .4, y + r * .9)
            run_ = []
            for j in range(11):
                u_ = j / 10
                q = lerp(lerp(a0, c0_, u_), lerp(c0_, b0, u_), u_)
                inside = ((q[0] - x) / r) ** 2 + ((q[1] - y) / r) ** 2 < .98 and q[1] > cut + 5
                if inside:
                    run_.append(q)
                elif len(run_) > 1:
                    d += poly(run_, False)
                    run_ = []
                else:
                    run_ = []
            if len(run_) > 1:
                d += poly(run_, False)
        wraps.draw(f, d, width=max(2.0, r * .045)) if d else wraps.hide(f)

    A = lambda at=NEST: (at[0] - R * .72, at[1] + R * .66)          # where the thread leaves the nest
    seat = (nx, ny - R * .34)                                       # the level of the rim
    home = [(nx - 66, seat[1] - 30), (nx + 10, seat[1] - 38), (nx + 76, seat[1] - 20)]     # where each chick sits
    perch_r = (nx + 190, ny - 62)                                   # on the right bough
    perch_l = (790, 520)                                            # on the left bough, between the nest and the house

    # ---------------------------------------------------------------- she brings the thread and winds it on
    t0 = NEST_T
    theta = Tr((t0 + 8, 200), (t0 + 44, 200 + 1080, "lin"))
    wound = Tr((t0, 0), (t0 + 10, 0), (t0 + 20, .34, "out"), (t0 + 22, .34), (t0 + 32, .68, "out"), (t0 + 34, .68), (t0 + 44, 1, "out"),
               (END, 1))
    for f in drawings(NEST_T, NOTICE):
        boil = f // 6 % 3
        t = f - t0
        cosy = t >= 46
        plump = 1 + (settle(f, t0 + 20, .08, 6, .3) + settle(f, t0 + 32, .08, 6, .3) + settle(f, t0 + 44, .1, 6, .3) if t >= 20 else 0)
        nest_draw(f, NEST, wound(f), spin=math.radians(theta(f)) if t >= 8 else 0, plump=plump, boil=boil)
        if t < 8:                                                # she comes in from the house with the end in her beak
            u = t / 8
            at = lerp((330, 800), (nx - 250, ny + 90), u)
            w_ = flapc(f)
            mother.draw(f, bpose(at=(at[0], at[1] + (-12 if w_ > 0 else 9)), s=S, face=1, lean=-26, wing=w_, feet="tuck", boil=boil, beak=.15))
            lead.draw(f, taut(SRC, mother.beak, f, 60))
            link.hide(f)
            mpos = at
        elif t < 44:                                             # three times round, a turn every beat
            th = math.radians(theta(f))
            rho = 280 - 70 * (t - 8) / 36 + 24 * math.sin(2 * th)
            c, sn = math.cos(th), math.sin(th)
            face = 1 if -sn >= 0 else -1
            w_ = flapc(f)
            mpos = (nx + rho * c, ny + rho * sn * .82 + 30)
            mother.draw(f, bpose(at=(mpos[0], mpos[1] + (-12 if w_ > 0 else 9)), s=S, face=face, lean=24 * c * face + (8 if w_ > 0 else -7), wing=w_,
                                 feet="tuck", boil=boil, tail=16 if w_ > 0 else -10, wbend=.6 if w_ < 0 else -.6, beak=.15))
            lead.draw(f, taut(SRC, A(), f, 30))
            r_ = R * 1.04
            lag = [(nx + r_ * math.cos(th - 1.5), ny + r_ * math.sin(th - 1.5)), (nx + (r_ + rho) * .56 * math.cos(th - .8), ny + (r_ + rho) * .56 * math.sin(th - .8)),
                   (nx + rho * .9 * math.cos(th - .3), ny + rho * .82 * math.sin(th - .3) + 16), mother.beak]
            link.draw(f, spline(lag, closed=False))
        else:                                                    # and down on the bough beside it, pleased with herself
            k_ = t - 44
            land = {0: bpose(at=(perch_r[0], perch_r[1] - 60), s=S, face=-1, wing=-70, feet="reach", sq=1.1),
                    2: bpose(at=perch_r, s=S, face=-1, sq=.76, lean=8)}.get(k_, bpose(at=perch_r, s=S, face=-1, sq=1 + settle(f, t0 + 48, .08, 6, .3),
                                                                                    head=(2, -6), nod=-12, lean=-6, blink=1 if k_ >= 10 else 0))
            land["boil"] = boil
            mother.draw(f, land)
            mpos = perch_r
            lead.draw(f, taut(SRC, A(), f, 40))
            link.hide(f)
        coil.hide(f)
        d = ""
        for i, kd in enumerate(kids):                            # cold, until the red comes up round them
            hx_, hy_ = home[i]
            if not cosy:
                jit = (random.Random(f * 3 + i).uniform(-2.5, 2.5), random.Random(f * 5 + i).uniform(-1.5, 1.5)) if wound(f) < .6 else (0, 0)
                dx, dy = mpos[0] - hx_, mpos[1] - hy_
                L = math.hypot(dx, dy) or 1
                face = 1 if dx > 0 else -1
                kd.draw(f, (hx_ + jit[0], hy_ + jit[1] + 6), face=face, eye="open" if t >= 4 else "squeeze", look=(abs(dx) / L, dy / L),
                        open_=.25 if (t < 8 and (f // 2 + i) % 2) else 0, up=-.1, boil=boil)
                if wound(f) < .3 and (f // 2 + i) % 3 == 0:       # shiver marks
                    for sg in (-1, 1):
                        d += poly([(hx_ + sg * (kd.r + 10), hy_ - 6), (hx_ + sg * (kd.r + 22), hy_ - 14)], False)
                        d += poly([(hx_ + sg * (kd.r + 12), hy_ + 10), (hx_ + sg * (kd.r + 26), hy_ + 8)], False)
            else:
                sink = min((t - 46) / 6, 1)
                kd.draw(f, (hx_, hy_ + 6 + 12 * sink + math.sin(f / 9 + i) * 1.5), face=-1 if i == 0 else 1, eye="happy", up=-.2, boil=boil)
        shiver.draw(f, d) if d else shiver.hide(f)

    # ---------------------------------------------------------------- the tug of war
    # One line, like a rope: the thread comes up from the house, she has it in her beak on the left bough, and the chicks,
    # who never leave the nest, hold on behind her, each to the one in front.
    stand_l = (perch_l[0] - 16, perch_l[1] + 4)

    def tug(at, back=0.0, eye=0, wing=None):
        """Her, facing the house: beak down the thread, the body thrown back by `back`."""
        return bpose(at=at, s=S, face=-1, lean=-8 - 20 * back, head=(12 - 6 * back, 26), nod=30, beak=.15, tail=-4 - 14 * back, blink=eye, wing=wing,
                     feet="stand" if wing is None else "dangle")

    def crew(f, n_on: int, heave: float, boil=0, at_n=NEST, pull=0.0):
        for i, kd in enumerate(kids):
            hx_, hy_ = home[i][0] + (at_n[0] - nx), home[i][1] + (at_n[1] - ny)
            if i < n_on:                                         # beak in the feathers in front, leaning back with her
                kd.draw(f, (hx_ - 30 + 16 * heave + pull, hy_ - 2 - 5 * heave), face=-1, eye="squeeze", open_=.3, lean=-8 - 16 * heave,
                        sq=1 - .07 * heave, boil=boil)
            else:
                kd.draw(f, (hx_, hy_ + 6), face=-1, eye="wide", look=(-1, 0), open_=.5 if (f // 2 + i) % 2 else .1, up=.2, boil=boil)

    def to_her(f, buzz=0.0, at_n=NEST, slack=40):
        lead.draw(f, taut(SRC, mother.beak, f, 0, buzz))
        a = A(at_n)
        link.draw(f, spline([mother.beak, (lerp(mother.beak[0], a[0], .4), max(mother.beak[1], a[1]) + slack), a], closed=False))

    def strain_marks(f, on):
        if not on:
            shiver.hide(f)
            return
        b_ = mother.beak
        shiver.draw(f, "".join(poly([(b_[0] + 30 + math.cos(a_) * 60, b_[1] - 70 + math.sin(a_) * 60), (b_[0] + 30 + math.cos(a_) * 84, b_[1] - 70 + math.sin(a_) * 84)], False)
                               for a_ in (-2.5, -2.0, -1.5)))

    # first pull: the thread jerks tight, the red starts to come off the nest, and she takes hold
    t0 = TREE1
    wr1 = Tr((t0, 1), (t0 + 6, .86, "out"), (t0 + 8, .86), (t0 + 13, .8, "lin"), (t0 + 14, .8), (t0 + 19, .74, "lin"), (t0 + 20, .74), (t0 + 24, .7, "lin"))
    back1 = Tr((t0 + 6, -1.0), (t0 + 8, .3, "snap"), (t0 + 12, .2), (t0 + 14, 1, "snap"), (t0 + 18, .5, "io"), (t0 + 20, 1.2, "snap"), (t0 + 24, .8))
    for f in drawings(TREE1, SKID1):
        boil, t = f // 6 % 3, f - t0
        jx = settle(f, t0, -30, 6, .3)
        at_n = (nx + jx, ny - jx * .4)
        nest_draw(f, at_n, wr1(f), spin=t * .9, boil=boil)
        coil.hide(f)
        if t < 6:                                                # she comes across from her bough
            u = t / 6
            at = lerp(perch_r, stand_l, u)
            mother.draw(f, bpose(at=(at[0], at[1] - 120 * math.sin(math.pi * u)), s=S, face=-1, wing=flapc(f), feet="reach" if u > .6 else "tuck", lean=10,
                                 pupil=1.4, boil=boil))
            lead.draw(f, taut(SRC, A(at_n), f, 0, 8))
            link.hide(f)
            strain_marks(f, False)
        else:
            back = back1(f)
            mother.draw(f, {**tug((stand_l[0] + 12 * max(back, 0), stand_l[1]), back, eye=1 if back > .9 else 0), "boil": boil})
            to_her(f, 7 if t in (8, 14, 20) else 2, at_n)
            strain_marks(f, t in (14, 15, 20, 21))
        crew(f, 0, 0, boil=boil, at_n=at_n)

    # second: he is winning, so the children take hold, one behind the other
    t0 = TREE2
    drag = Tr((t0, 0), (t0 + 6, -56, "out"), (t0 + 14, -60), (t0 + 17, -22, "snap"), (t0 + 20, -26), (t0 + 23, 10, "snap"), (t0 + 24, 6))
    hv = Tr((t0, 0), (t0 + 14, 0), (t0 + 16, 1, "snap"), (t0 + 19, .2, "io"), (t0 + 22, 1, "snap"), (t0 + 24, .4))
    wr2 = Tr((t0, .7), (t0 + 6, .56, "out"), (t0 + 14, .52), (t0 + 24, .5))
    for f in drawings(TREE2, SKID2):
        boil, t = f // 6 % 3, f - t0
        nest_draw(f, NEST, wr2(f), spin=20 + t * .5, boil=boil)
        coil.hide(f)
        m_at = (stand_l[0] + drag(f), stand_l[1] - drag(f) * .1)
        mother.draw(f, {**tug(m_at, .5 + hv(f) * .7), "boil": boil, "pupil": 1.3})
        to_her(f, 6 if t in (16, 22) else 2, slack=40 - drag(f) * .3)
        crew(f, 0 if t < 4 else 1 if t < 8 else 2 if t < 12 else 3, hv(f), boil=boil, pull=drag(f) * .5)
        strain_marks(f, t in (16, 17, 22, 23))

    # her face, and theirs, with everything they have
    for f in drawings(HER, TREE3):
        boil = f // 6 % 3
        tr = (random.Random(f).uniform(-3, 3), random.Random(f + 2).uniform(-2, 2))
        m_at = (stand_l[0] - 20 + tr[0], stand_l[1] + tr[1])
        nest_draw(f, NEST, .5, spin=30, boil=boil)
        mother.draw(f, {**tug(m_at, 1.2), "boil": boil, "pupil": 1.3})
        to_her(f, 5)
        crew(f, 3, .8 + .2 * math.sin(f), boil=boil, pull=-10)
        strain_marks(f, (f // 2) % 2 == 0)
        coil.hide(f)

    # third: it is too much. She and the two big ones are plucked off after the thread, the last of the red goes with them,
    # and the smallest loses its hold and drops back into bare twigs.
    t0 = TREE3
    wr3 = Tr((t0, .5), (t0 + 2, .5), (t0 + 14, 0, "lin"), (END, 0))
    away = Tr((t0, 0), (t0 + 2, 0), (t0 + 16, 1, "in"), (END, 1))
    for f in drawings(TREE3, TURN):
        boil, t = f // 6 % 3, f - t0
        nest_draw(f, NEST, wr3(f), spin=30 + t * 1.1, boil=boil)
        w_ = flapc(f)
        gone = t >= 17
        if t < 2:
            m_at = (stand_l[0] - 20 + random.Random(f).uniform(-4, 4), stand_l[1])
            mother.draw(f, {**tug(m_at, 1.2, eye=1), "boil": boil})
            to_her(f, 6)
            crew(f, 3, 1, boil=boil, pull=-10)
            shiver.hide(f)
            continue
        m_at = lerp((stand_l[0] - 20, stand_l[1]), (-460, 760), away(f))
        m_at = (m_at[0], m_at[1] + (-10 if w_ > 0 else 8) - 50 * math.sin(math.pi * away(f)))
        if gone:
            mother.hide(f)
            lead.hide(f)
        else:
            mother.draw(f, {**tug(m_at, .6, wing=w_), "boil": boil, "wbend": .6 if w_ < 0 else -.6, "pupil": 1.5, "blink": 0, "lean": 24})
            lead.draw(f, taut(SRC, mother.beak, f, 0, 4))
        a = A()
        if wr3(f) > .02 and not gone:                            # the last wraps come off in loops
            m1 = lerp(mother.beak, a, .5)
            link.draw(f, running([mother.beak, (m1[0] - 30, m1[1] - 70 * math.sin(t * 1.3)), (m1[0] + 50, m1[1] + 50 * math.cos(t * 1.1)), a], f, 16, count=16))
        else:
            link.hide(f)
        coil.hide(f)
        prev = (m_at[0] + 150 * S * .92, m_at[1] - 70)
        for i, kd in enumerate(kids[:2]):                        # the two big ones go with her
            if gone:
                kd.hide(f)
                continue
            at = (prev[0] + kd.r + 6, prev[1] + 8 + 6 * math.sin(f * 1.3 + i))
            kd.draw(f, at, face=-1, eye="wide", open_=.6, body=True, flap=(10, 86)[(f // 2 + i) % 2], lean=-10, boil=boil)
            prev = (kd.rear[0] + 6, kd.rear[1] - kd.r * .5)
        rk = kids[2]
        rim = (nx - R * .7, seat[1] - 24)
        if t < 6:                                                # dragged to the rim, still holding on
            u = (t - 2) / 4
            at = lerp((home[2][0] - 40, home[2][1] - 2), rim, u)
            rk.draw(f, at, face=-1, eye="squeeze", open_=.3, body=u > .5, flap=(0, 90)[(f // 2) % 2], lean=-20, boil=boil)
            shiver.hide(f)
        elif t < 14:                                             # its beak slips, and it goes over backwards into the nest
            u = (t - 6) / 8
            at = lerp(rim, (nx + 6, seat[1] - 4), u)
            rk.draw(f, (at[0], at[1] - 110 * math.sin(math.pi * u) * (1 - u * .4)), face=-1, eye="wide", open_=.7, body=True, flap=(0, 90)[(f // 2) % 2],
                    lean=40 * (1 - u) + 200 * u * (1 - u), boil=boil)
            shiver.hide(f)
        else:
            k_ = t - 14
            b_ = settle(f, t0 + 14, 14, 6, .3)
            jit = random.Random(f).uniform(-2.5, 2.5) if k_ >= 6 else 0
            eye = "squeeze" if k_ < 4 else "wide" if k_ < 10 else "wet"
            rk.draw(f, (nx + 6 + jit, seat[1] - 4 + b_ + (8 if k_ >= 12 else 0)), face=-1, eye=eye, look=(-.7, .1) if k_ >= 8 else (0, 0),
                    open_=.5 if 28 <= t < 32 else 0, up=.1, s=1.0, boil=boil)
            if k_ >= 6 and (f // 2) % 3 != 2:
                d = ""
                for sg in (-1, 1):
                    d += poly([(nx + 6 + sg * (rk.r + 12), seat[1] - 12), (nx + 6 + sg * (rk.r + 26), seat[1] - 20)], False)
                    d += poly([(nx + 6 + sg * (rk.r + 14), seat[1] + 6), (nx + 6 + sg * (rk.r + 30), seat[1] + 4)], False)
                shiver.draw(f, d)
            else:
                shiver.hide(f)
    shiver.hide(TURN)

    # the smallest, alone in it: what he sees
    rk = kids[2]
    for f in drawings(RUNT, SOFT):
        boil, t = f // 6 % 3, f - RUNT
        nest_draw(f, NEST, 0, boil=boil)
        for p in (lead, link, coil):
            p.hide(f)
        mother.hide(f)
        kids[0].hide(f)
        kids[1].hide(f)
        jit = random.Random(f).uniform(-3, 3)
        sc_ = lerp(1.0, 1.5, clamp((RUNT_Z(f) - 1.15) / 1.85))      # drawn bigger as we come in on it
        cheep = 10 <= t < 16
        eye = "shut" if t in (6, 7) else "wet"
        look = (-.5, .5) if t < 6 else (-.8, -.3)
        rk.draw(f, (nx + 6 + jit, seat[1] - 14 + (10 * clamp((t - 16) / 6))), face=-1, eye=eye, look=look, open_=.55 if cheep else 0, up=.25 if cheep else 0,
                s=sc_, boil=boil, detail=sc_ > 1.3, tear=clamp((t - 8) / 16))
        d = ""
        if (f // 2) % 3 != 2:
            for sg in (-1, 1):
                d += poly([(nx + 6 + sg * (rk.r * sc_ + 14), seat[1] - 26), (nx + 6 + sg * (rk.r * sc_ + 30), seat[1] - 36)], False)
                d += poly([(nx + 6 + sg * (rk.r * sc_ + 16), seat[1] - 2), (nx + 6 + sg * (rk.r * sc_ + 34), seat[1] - 4)], False)
        if cheep:
            b_ = rk.beak_at
            d += "".join(poly([(b_[0] - 10 + math.cos(a_) * 12, b_[1] + math.sin(a_) * 12), (b_[0] - 10 + math.cos(a_) * 28, b_[1] + math.sin(a_) * 28)], False)
                         for a_ in (-2.6, -3.14, 2.6))
        shiver.draw(f, d) if d else shiver.hide(f)
        # the round of his spectacles, closing on what he is looking at
        z = RUNT_Z(f)
        cx_, cy_ = RUNT_AT
        rad = 430 / z                                            # the two round lenses of his spectacles, side by side
        dd = 300 / z
        th0 = math.acos(dd / rad)
        ring = [(cx_ - dd + rad * math.cos(a_), cy_ + rad * math.sin(a_)) for a_ in [th0 + (math.tau - 2 * th0) * i / 22 for i in range(23)]]
        ring += [(cx_ + dd + rad * math.cos(a_), cy_ + rad * math.sin(a_)) for a_ in [th0 - math.pi + (2 * math.pi - 2 * th0) * i / 22 for i in range(23)]]
        ring = hand(ring, 4 / z, ("iris", boil))
        hw, hh = 1000 / z, 580 / z
        iris.draw(f, f"M{cx_ - hw:.1f} {cy_ - hh:.1f}L{cx_ + hw:.1f} {cy_ - hh:.1f}L{cx_ + hw:.1f} {cy_ + hh:.1f}L{cx_ - hw:.1f} {cy_ + hh:.1f}Z" + spline(ring[::-1]))
        rim_.draw(f, spline(ring), width=11 / z)
    shiver.hide(SOFT)
    iris.hide(SOFT)
    rim_.hide(SOFT)

    # ---------------------------------------------------------------- he lets go
    t0 = FREE
    for f in drawings(FREE, WAVE):
        boil, t = f // 6 % 3, f - t0
        lead.hide(f)
        link.hide(f)
        land = t >= 10
        bump = settle(f, t0 + 10, 16, 6, .3) + settle(f, t0 + 20, 12, 6, .3)
        at_n = (nx, ny + bump)
        got = clamp((t - 12) / 8)                               # how much of the thread has come down on them
        nest_draw(f, at_n, 0 if t < 34 else 0, boil=boil)
        if t < 10:                                               # all three go over backwards, into the nest
            mother2.hide(f)
            drape.hide(f)
            for kd in kids2:
                kd.hide(f)
            u = t / 10
            m_at = lerp((40, 700), (nx - 20, seat[1] - 30), u)
            m_at = (m_at[0], m_at[1] - 190 * math.sin(math.pi * u))
            mother.draw(f, bpose(at=m_at, s=S, face=-1, lean=-50 - 200 * u, wing=flapc(f), feet="dangle", pupil=1.5, beak=.6, boil=boil))
            prev = (m_at[0] + 170, m_at[1] - 40 - 60 * math.sin(math.pi * u))
            for i, kd in enumerate(kids[:2]):
                kd.draw(f, (prev[0] + i * 70, prev[1] + i * 20 - 50 * math.sin(math.pi * u)), face=-1, eye="wide", open_=.7, body=True, flap=(0, 90)[(f // 2 + i) % 2],
                        lean=-60 * u * (i + 1), boil=boil)
            kids[2].draw(f, (nx + 6, seat[1] + 4), face=-1, eye="wide", look=(-.6, -.6), open_=.4, up=.4, boil=boil)
            coil.draw(f, running([(SRC[0], SRC[1]), (200 + 30 * t, 800 - 30 * t + 40 * math.sin(t)), (m_at[0] - 80, m_at[1] + 40), mother.beak], f, 22, count=18))
        else:
            # under the heap, then out of it one by one
            pops = (t0 + 24, t0 + 28, t0 + 36, t0 + 32)           # the two big chicks, the runt (last), and her
            mother.hide(f)
            for kd in kids:
                kd.hide(f)
            d = ""
            if f >= pops[3]:
                k_ = f - pops[3]
                m_at = (nx - 84, seat[1] + 40 - 60 * min(k_ / 4, 1) + settle(f, pops[3] + 4, 8, 6, .3))
                nodding = k_ >= 10 and (f // 3) % 2 == 0
                mother2.draw(f, bpose(at=m_at, s=S, face=-1, feet="none", head=(0, -4), nod=-22 if nodding else -6, beak=.5 if nodding else 0,
                                      blink=1 if k_ in (6, 7) else 0, boil=boil))
                d += spline([(m_at[0] - 40, m_at[1] - 96), (m_at[0] - 4, m_at[1] - 150), (m_at[0] + 40, m_at[1] - 120), (m_at[0] + 56, m_at[1] - 60)], closed=False)
            else:
                mother2.hide(f)
            spots = ((nx + 52, seat[1] - 4), (nx + 126, seat[1] + 10), (nx - 2, seat[1] - 70))
            for i, kd in enumerate(kids2):
                if f >= pops[i]:
                    k_ = f - pops[i]
                    up_ = min(k_ / 4, 1)
                    late = f >= t0 + 38
                    c_ = (spots[i][0], spots[i][1] + 50 * (1 - up_) + settle(f, pops[i] + 4, 8, 6, .3) - (8 * abs(math.sin((f - t0) / 6 * math.pi + i)) if late else 0))
                    kd.draw(f, c_, face=-1, eye="happy" if late else "open", look=(-.6, -.2), open_=.6 if late and (f // 2 + i) % 2 else 0, up=.3, boil=boil)
                    if i == 1:
                        d += spline([(c_[0] - 34, c_[1] - 6), (c_[0] - 6, c_[1] - 44), (c_[0] + 30, c_[1] - 20)], closed=False)
                else:
                    kd.hide(f)
            drape.draw(f, d) if d else drape.hide(f)
            if t < 20:                                           # the rest of it arrives, whipping
                k_ = t - 10
                pts = [(SRC[0] + 140 * k_, SRC[1] - 40 * k_)] + [(lerp(SRC[0] + 140 * k_, nx, j / 5) , lerp(SRC[1] - 40 * k_, ny - 120, j / 5) - 160 * math.sin(j / 5 * math.pi)
                                                                + 70 * math.sin(j * 2.1 + k_ * 1.4) * (1 - j / 5)) for j in range(1, 6)]
                coil.draw(f, running(pts, f, 14, count=18))
            else:
                coil.hide(f)
        if land:                                                 # the heap: loops of thread over everything
            rnd = random.Random(12)
            d = d2 = ""
            for i in range(int(4 + 22 * got)):
                a_ = rnd.uniform(0, math.tau)
                rr = rnd.uniform(.1, 1.0)
                cx_, cy_ = nx + math.cos(a_) * rr * 150, at_n[1] - 6 + math.sin(a_) * rr * 70 - 30 * (1 - rr)
                r_ = rnd.uniform(26, 58)
                lp = hand(oval(cx_, cy_, r_, r_ * rnd.uniform(.4, .7), 8, turn=rnd.uniform(-50, 50)), 2.5, ("heap", i, f // 4))
                d += spline(lp)
                if i % 3 == 0:
                    d2 += spline(lp[:4], closed=False)
            d += spline([(nx - 150, at_n[1] + 30), (nx - 190, at_n[1] + 120), (nx - 176, at_n[1] + 210 + 10 * math.sin(f / 5))], closed=False)
            heap.draw(f, d)
            heap_dk.draw(f, d2)
        else:
            heap.hide(f)
            heap_dk.hide(f)
        if t >= 16:                                              # and one sock, for good measure
            u = min((t - 16) / 6, 1)
            c_ = lerp((300, 300), (nx + 150, at_n[1] + 26), u)
            c_ = (c_[0], c_[1] - 120 * math.sin(math.pi * u))
            xf = X(c_, turn=200 * (1 - u) + 24, sx=1.5, sy=1.5)
            sock.draw(f, spline(xf.pts(hand([(-15, 0, 1), (15, 0, 1), (17, 62), (42, 80), (36, 98), (-2, 98), (-17, 80)], 1, ("sock", boil))), k=.13))
        else:
            sock.hide(f)
        if 8 <= t < 16:                                          # feathers, where they landed
            k_ = t - 8
            feathers.draw(f, "".join(spline(oval(nx + math.cos(a_) * (60 + k_ * 20), seat[1] - 40 + math.sin(a_) * (40 + k_ * 14) + k_ * k_ * .8, 16 - k_, 8 - k_ * .5, 6,
                                                 turn=math.degrees(a_) + k_ * 20)) for a_ in (-2.8, -2.2, -1.5, -.9, -.3, .4)))
        else:
            feathers.hide(f)

    leaf_c = Cels()
    leaves = [leaf_c.part(fill=c) for c in (AUTUMN[2], AUTUMN[0], AUTUMN[2])]
    for a_, b_ in ((NEST_T, NOTICE), (TREE1, SKID1), (TREE2, SKID2), (HER, TURN), (RUNT, SOFT), (FREE, WAVE)):
        for f in drawings(a_, b_):
            ds = ["", "", ""]
            rnd = random.Random(31)
            for i in range(9):
                x0, y0, vx, vy, ph = rnd.uniform(0, 1920), rnd.uniform(0, 1100), rnd.uniform(7, 12), rnd.uniform(4, 7), rnd.uniform(0, 6)
                x = (x0 + f * vx) % 2100 - 90
                y = (y0 + f * vy + 40 * math.sin(f * .13 + ph)) % 1180 - 40
                if abs(x - NEST[0]) < 150 and abs(y - NEST[1] + 40) < 130:
                    continue                                     # never across the faces
                ds[i % 3] += spline(X((x, y), turn=f * (5 + i) + ph * 60).pts([(-22, 0, 1), (0, -9), (22, 0, 1), (0, 9)]), k=.2)
            for part, d in zip(leaves, ds):
                part.draw(f, d) if d else part.hide(f)
        for part in leaves:
            part.hide(b_)

    yarn.emit(behind)
    hollow_c.emit(behind)
    kid_c.emit(behind)
    nest.emit(front)
    mother.emit(over)
    heap_c.emit(over)
    mother2.emit(over)
    top_c.emit(over)
    fx_c.emit(over)
    leaf_c.emit(over)
    iris_c.emit(over)

    still = lambda v: (lambda f: v)
    shake = lambda f, a=6: random.Random(f).uniform(-a, a)
    cams = [
        (NEST_T, camera(s, "nest", still(940), still(530), lambda f: 1.38 + (f - NEST_T) * .0012, NEST_T, NOTICE)),
        (TREE1, camera(s, "tree1", lambda f: 930 + (shake(f, 10) if f - TREE1 < 4 else 0), still(520), still(1.42), TREE1, SKID1)),
        (TREE2, camera(s, "tree2", lambda f: 900 + (shake(f, 8) if f - TREE2 in (16, 17, 22, 23) else 0), still(500), still(1.5), TREE2, SKID2)),
        (HER, camera(s, "strain", lambda f: 900 + shake(f), lambda f: 470 + shake(f + 5), still(2.0), HER, TREE3)),
        (TREE3, camera(s, "tree3", lambda f: 700 if f < TREE3 + 18 else NEST[0], lambda f: 560 if f < TREE3 + 18 else NEST[1] - 50,
                       lambda f: 1.75 if f < TREE3 + 18 else 2.3 + (f - TREE3 - 18) * .004, TREE3, TURN)),
        (RUNT, camera(s, "runt", lambda f: RUNT_AT[0], lambda f: RUNT_AT[1], RUNT_Z, RUNT, SOFT)),
        (FREE, camera(s, "free", lambda f: 960 + (shake(f, 8) if 10 <= f - FREE < 14 else 0), still(500), lambda f: 1.4 + (f - FREE) * .002, FREE, WAVE)),
    ]
    for at, cam in cams[1:]:
        s.cut(to=cam, at=at)
    return s
