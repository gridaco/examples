"""The close shots of Loose End, each drawn at the size it is seen: the theft on the floor, the moment he
finds three rows where a scarf should be, his face at the window, and the scissors."""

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
from world import knitting

ROW = 44                                     # one row of the scarf, this close
BAND = (640, 900)                            # the scarf lies along the floor between these heights
KS = 2.2                                     # how much bigger than the wide shots he is drawn here
FOCUS, CENTRE = (1480, 470), (900, 520)      # the window shots are the world redrawn about this point


def M(q):
    """A point of the world, in the window close shots."""
    return (CENTRE[0] + (q[0] - FOCUS[0]) * KS, CENTRE[1] + (q[1] - FOCUS[1]) * KS, *q[2:])


def chevrons(x: float, y0: float, y1: float) -> str:
    """One row of stitches: a column of small Vs."""
    d = ""
    y = y0 + 8
    while y < y1 - 14:
        d += f"M{x - 30:.0f} {y:.0f}L{x - 16:.0f} {y + 11:.0f}L{x - 30:.0f} {y + 22:.0f}"
        y += 26
    return d


def build_close(T: dict):
    s = n.Scene(W, H, fps=FPS, background=PAPER)
    THEFT, OUT, NOTICE, TAUT, FACES, TURN, SNIP, FREE, END = (T["THEFT"], T["OUT"], T["NOTICE"], T["TAUT"], T["FACES"], T["TURN"],
                                                           T["SNIP"], T["FREE"], T["END"])
    RUNT, SOFT = T["RUNT"], T["SOFT"]
    FACE_END = FACES + 12

    # ================================================================== the theft
    g1 = s.group()
    patch(g1, [(-60, -60, 1), (1980, -60, 1), (1980, 600, 1), (-60, 596, 1)], sets.WALL, seed="cwall", wobble=0, wash=WASH_B)
    swath(g1, (-40, 590), (1960, 584), "#234A55FF", 30, tip=TIP_DRY)
    patch(g1, [(-60, 600, 1), (1980, 596, 1), (1980, 1140, 1), (-60, 1140, 1)], sets.FLOOR_C, seed="cfloor", wobble=0, wash=WASH_B)
    g1.path(poly([(1980, 600), (1980, 1140), (700, 1140), (1500, 600)]), fill="#FFF3D016")
    patch(g1, oval(700, 1040, 1500, 190, 16), "#F4DDB4FF", seed="crug", wobble=6, wash=WASH_LT)
    patch(g1, oval(700, 1050, 1340, 140, 16), "#E88F74FF", seed="crug2", wobble=6, wash=WASH_LT)
    for i in range(7):
        swath(g1, (200 + i * 260, 1010 + (i % 2) * 30), (330 + i * 260, 1006 + (i % 2) * 30), "#F0A58CFF", 16, tip=TIP_DRY)
    shown(g1, [(THEFT, OUT), (T["COST1"], T["WIRE"])], END)
    c1 = Cels()
    shade = c1.part(fill="#9C4A3A40")
    cloth = c1.part(fill=washed(RED, WASH))
    marks0 = c1.part(stroke=RED_DK, width=4.5)         # the rows that stay
    marks = c1.part(stroke=RED_DK, width=4.5)          # the rows that go
    edge = c1.part(stroke=mix(RED, "#FFFFFFFF", .25), width=5)
    yarn = c1.part(stroke=RED, width=13)
    ply = c1.part(stroke=RED_DK, width=3)
    hero = Bird()
    S1 = 1.9
    X0 = 900                                          # where the scarf ends before she comes
    home = (1380, 900)
    st = dict(s=S1, face=-1)
    t0 = THEFT
    acts = Poses(
        (t0, bpose(at=(2040, 860), sq=1.15, lean=-8, feet="dangle", **st)),
        (t0 + 4, bpose(at=(1760, 900), sq=.76, lean=8, **st), "in"), (t0 + 6, bpose(at=(1760, 900), **st), "out"),
        (t0 + 8, bpose(at=(1600, 850), sq=1.15, lean=-8, feet="dangle", **st), "snap"),
        (t0 + 12, bpose(at=home, sq=.76, lean=8, **st), "in"), (t0 + 14, bpose(at=home, **st), "out"),
        (t0 + 16, bpose(at=home, head=(4, -6), nod=-18, **st), "snap"), (t0 + 20, bpose(at=home, head=(4, -6), nod=-18, **st)),
        (t0 + 22, bpose(at=home, head=(6, 6), nod=16, pupil=1.4, **st), "snap"), (t0 + 26, bpose(at=home, head=(6, 6), nod=16, pupil=1.4, **st)),
        (t0 + 28, bpose(at=home, head=(-8, -12), nod=-26, lean=-10, pupil=1.4, **st), "out"),                   # rears back
        (t0 + 30, bpose(at=home, lean=36, head=(22, 24), nod=26, beak=.9, tail=22, **st), "snap"),             # and takes it
        (t0 + 36, bpose(at=home, lean=36, head=(22, 24), nod=26, beak=.15, tail=22, pupil=1.3, **st)),
        (t0 + 40, bpose(at=(home[0] + 14, home[1]), lean=-12, head=(-4, -8), nod=-18, beak=.15, tail=-8, sq=1.06, pupil=1.5, **st), "back"),
        (t0 + 46, bpose(at=(home[0] + 14, home[1]), lean=-10, head=(-4, -6), nod=-16, beak=.15, pupil=1.5, **st)),
        (t0 + 48, bpose(at=(home[0] + 50, home[1] - 40), sq=1.14, lean=-16, head=(-4, -6), nod=-16, beak=.15, feet="dangle", **st), "snap"),
        (t0 + 50, bpose(at=(home[0] + 90, home[1]), sq=.8, lean=-6, head=(-4, -6), nod=-16, beak=.15, **st), "in"),
        (t0 + 52, bpose(at=(home[0] + 90, home[1]), lean=-18, head=(-6, -8), nod=-24, beak=.15, tail=-12, **st), "out"),
        (t0 + 58, bpose(at=(home[0] + 90, home[1]), lean=-18, head=(-6, -8), nod=-24, beak=.15, tail=-12, **st)),
        (t0 + 60, bpose(at=(home[0] + 90, home[1]), sq=.86, blink=1, beak=.15, s=S1, face=-1), "out"),
        (t0 + 62, bpose(at=(home[0] + 90, home[1]), sq=.86, blink=1, beak=.15, s=S1, face=1)),                 # turns for the window
        (t0 + 64, bpose(at=(home[0] + 90, home[1]), sq=.68, lean=20, head=(2, 8), beak=.15, s=S1, face=1), "out"),
        (t0 + 66, bpose(at=(home[0] + 150, home[1] - 200), sq=1.3, lean=-40, wing=-80, feet="dangle", beak=.15, s=S1, face=1), "snap"),
        (t0 + 72, bpose(at=(home[0] + 700, home[1] - 760), lean=-34, wing=30, feet="tuck", beak=.15, s=S1, face=1), "lin"),
    )
    probe = Bird()
    probe.draw(0, acts(t0 + 30))
    BITE = probe.beak                                   # where her beak will close on the loose end
    # rows that go: (start, frames, row index). Even rows run top to bottom, odd ones back up.
    ZIPS = ((t0 + 40, 8, 0), (t0 + 52, 6, 1), (t0 + 58, 5, 2), (t0 + 63, 5, 3), (t0 + 68, 4, 4))
    y0, y1 = BAND
    cloth_static = ""
    for j in range(5, 30):
        cloth_static += chevrons(X0 - j * ROW, y0, y1) + f"M{X0 - j * ROW:.0f} {y0 + 6:.0f}L{X0 - j * ROW - 2:.0f} {y1 - 6:.0f}"
    WARP = 6                                          # her second look is cut: from t0 + 16 on, the shot runs 6 frames ahead
    for fd in drawings(THEFT, OUT):
        f = fd + (WARP if fd - t0 >= 16 else 0)
        boil = fd // 6 % 3
        done, q, row = 0, 0.0, None
        for zs, zn, zi in ZIPS:
            if f >= zs + zn:
                done = zi + 1
            elif f >= zs:
                q, row = (f - zs) / zn, zi
        x1 = X0 - done * ROW                             # the end of the scarf, and the step where a row is leaving
        jolt = settle(f, t0 + 38, 12, 6, .3) if f >= t0 + 38 else 0
        x1 += jolt
        if row is None:
            out = [(-80, y0), (x1, y0), (x1, y1), (-80, y1)]
            leave = (x1, y0 + 18) if done % 2 == 0 else (x1, y1 - 18)
        elif row % 2 == 0:
            yq = lerp(y0, y1, q)
            out = [(-80, y0), (x1 - ROW, y0), (x1 - ROW, yq), (x1, yq), (x1, y1), (-80, y1)]
            leave = (x1 - ROW * .5, yq)
        else:
            yq = lerp(y1, y0, q)
            out = [(-80, y0), (x1, y0), (x1, yq), (x1 - ROW, yq), (x1 - ROW, y1), (-80, y1)]
            leave = (x1 - ROW * .5, yq)
        out = [(px, py + 5 * math.sin(px / 170) + (0 if px < 0 else 0), .75) for px, py in out]
        cloth.draw(fd, spline(hand(out, 1.6, ("cu-scarf", boil)), k=.1))
        shade.draw(fd, spline([(px + 10, py + 26, .75) for px, py, _ in out], k=.1))
        d = ""
        for j in range(done + (1 if row is not None else 0), 5):
            d += chevrons(x1 - (j - done) * ROW, y0, y1) + f"M{x1 - (j - done) * ROW:.0f} {y0 + 6:.0f}L{x1 - (j - done) * ROW - 2:.0f} {y1 - 6:.0f}"
        marks.draw(fd, d) if d else marks.hide(fd)
        marks0.draw(fd, cloth_static)
        edge.draw(fd, poly([(-80, y0 + 9), (x1 - (ROW if row is not None and row % 2 == 0 else 0) - 8, y0 + 9 + 5 * math.sin(x1 / 170))], False))
        p = acts(f)
        p["boil"] = boil
        if p["wing"] is not None and f >= t0 + 66:
            p["wing"] = (-80, 40, -30, 55)[(f // 2) % 4]
        if (f // 2) % 17 == 5 and f < t0 + 28:
            p["blink"] = 1
        hero.draw(fd, p)
        bk = hero.beak
        if f < t0 + 30:                                  # the loose end: a curl on the floor, twitching as he knits
            tw = settle(f, t0 + 18, 16, 6, .3) + settle(f, t0 + 6, 12, 6, .3)
            pts = [leave, (leave[0] + 60, leave[1] + 20), (leave[0] + 110, leave[1] + 90), lerp(leave, BITE, .62), (BITE[0] - 90, BITE[1] + 26),
                   (BITE[0] - 30, BITE[1] + 20 - tw * .4), (BITE[0] + 8, BITE[1] - 6 - tw), (BITE[0] - 10, BITE[1] - 34 - tw), (BITE[0] - 36, BITE[1] - 22 - tw * .6)]
            d = spline(pts, closed=False)
        elif f < t0 + 38:                                # in her beak, still slack
            pts = [leave, (leave[0] + 60, leave[1] + 20), (leave[0] + 110, leave[1] + 90), lerp(leave, bk, .6), (bk[0] - 70, bk[1] + 30), bk]
            d = spline(pts, closed=False)
        else:                                            # pulled: straight, but for the kinks the stitches left in it
            pts = [leave, lerp(leave, bk, .5), bk]
            d = running([leave, (lerp(leave, bk, .5)[0], lerp(leave, bk, .5)[1] + 14), bk], f, 9 if row is not None else 4, count=18)
        yarn.draw(fd, d)
        ply.draw(fd, plied(resample(pts, 16)))
    for part in c1.parts:
        part.hide(OUT)
    hero.hide(OUT)
    # the cost, close: row after row racing off the end of the scarf, and the thread going away out of the top of the frame
    C1, C2 = T["COST1"], T["WIRE"]
    for f in drawings(C1, C2):
        boil, t = f // 6 % 3, f - C1
        gone = 7 + t / 2.4                                  # rows gone so far: faster than one a beat
        done, q = int(gone), gone - int(gone)
        x1 = X0 - done * ROW + 260
        yq = lerp(y0, y1, q) if done % 2 == 0 else lerp(y1, y0, q)
        if done % 2 == 0:
            out = [(-80, y0), (x1 - ROW, y0), (x1 - ROW, yq), (x1, yq), (x1, y1), (-80, y1)]
        else:
            out = [(-80, y0), (x1, y0), (x1, yq), (x1 - ROW, yq), (x1 - ROW, y1), (-80, y1)]
        leave = (x1 - ROW * .5, yq)
        out = [(px, py + 5 * math.sin(px / 170), .75) for px, py in out]
        cloth.draw(f, spline(hand(out, 1.6, ("cu-scarf", boil)), k=.1))
        shade.draw(f, spline([(px + 10, py + 26, .75) for px, py, _ in out], k=.1))
        d = ""
        for j in range(1, 30):
            d += chevrons(x1 - j * ROW, y0, y1) + f"M{x1 - j * ROW:.0f} {y0 + 6:.0f}L{x1 - j * ROW - 2:.0f} {y1 - 6:.0f}"
        marks.draw(f, d)
        marks0.hide(f)
        edge.draw(f, poly([(-80, y0 + 9), (x1 - 8, y0 + 9 + 5 * math.sin(x1 / 170))], False))
        hero.hide(f)
        far = (2000, 120)
        pts = [leave, (lerp(leave[0], far[0], .45), leave[1] - 30), far]
        yarn.draw(f, running(pts, f, 14, count=20))
        ply.draw(f, plied(resample(pts, 16)))
    for part in c1.parts:
        part.hide(C2)
    c1.emit(g1)
    hero.emit(g1)

    # ================================================================== he finds out
    g2 = s.group()
    patch(g2, [(-60, -60, 1), (1980, -60, 1), (1980, 1140, 1), (-60, 1140, 1)], sets.WALL, seed="cwall2", wobble=0, wash=WASH_B)
    g2.path(poly([(1980, 200), (1980, 1140), (900, 1140)]), fill="#FFF3D012")
    O2 = (500, 1560)
    sets.chair_back(g2, O2, 2.3)
    g2p = g2.group()
    sets.chair_front(g2, O2, 2.3)
    g2f = g2.group()
    shown(g2, [(NOTICE, TAUT)], END)
    k = Knitter()
    c2 = Cels()
    stub = c2.part(fill=washed(RED, WASH))
    rows_p = c2.part(stroke=RED_DK, width=4)
    pin = c2.part(stroke=INK, width=7)
    thread = c2.part(stroke=RED, width=9)
    ply2 = c2.part(stroke=RED_DK, width=2.4)
    thumb = c2.part(fill=SKIN_DK)
    bang = c2.part(stroke=WHITE, width=7)
    t0 = NOTICE
    one = dict(needles="n")
    proud = kpose(hand_n=(96, -380), hand_f=(190, -432), needle_n=-30, head=(-4, -6), tilt=-10, eye="smile", brow=(8, -8), lean=-4,
                  mouth="smile", **one)
    looks = {**proud, "eye": "open", "look": (4, 3), "mouth": "", "tilt": -4, "head": (2, -2)}
    shock = {**looks, "eye": "wide", "brow": (14, -10), "mouth": "o", "head": (-8, -10), "tilt": -14, "lean": -10, "specs": (4, -8),
             "shrug": 12, "look": (4, 3)}
    follow = {**shock, "look": (6, 3), "head": (6, -4), "tilt": -4, "lean": 4, "brow": (8, -2), "shrug": 6, "mouth": "o"}
    angry = {**follow, "eye": "half", "brow": (-3, 24), "mouth": "grit", "lean": 10, "head": (12, 0), "tilt": 2, "specs": (0, 0)}
    grab = kpose(hand_n=(190, -372), hand_f=(280, -420), head=(20, 0), tilt=4, eye="half", brow=(-3, 24), mouth="grit", lean=20, needles=0,
                 shrug=10, look=(5, 1))
    hold = {**grab, "lean": 8, "hand_n": (150, -366), "hand_f": (236, -414), "head": (10, -2), "tilt": -4}
    acts2 = Poses((t0, knitting(t0, 6)), (t0 + 10, knitting(t0 + 10, 6)), (t0 + 16, proud, "back"), (t0 + 20, proud), (t0 + 22, looks, "out"),
                  (t0 + 26, looks), (t0 + 28, {**looks, "eye": "closed"}), (t0 + 30, shock, "snap"), (t0 + 40, shock), (t0 + 44, follow, "out"),
                  (t0 + 47, follow), (t0 + 50, angry, "out"), (t0 + 52, angry), (t0 + 54, grab, "snap"), (t0 + 56, grab), (t0 + 60, hold, "back"))
    rows_left = Tr((t0, 3), (t0 + 30, 3), (t0 + 40, 2, "lin"), (t0 + 60, 2))
    for f in drawings(NOTICE, TAUT):
        boil = f // 6 % 3
        p = knitting(f, 6) if f < t0 + 10 else acts2(f)
        if f < t0 + 10:
            p["needles"] = "n"
        p["boil"], p["detail"] = boil, True
        p["pom"] = p["pom"] + settle(f, t0 + 30, 34, 8, .2) + settle(f, t0 + 54, -20, 8, .2)
        k.draw(f, p, at=O2, s=2.3)
        hf, hn = k.at["hand_f"], k.at["hand_n"]
        held = f < t0 + 54
        if held:                                         # the work hangs from the far needle
            a_ = math.radians(-156 + (hf[1] - 560) * .01)
            ux, uy = math.cos(a_), math.sin(a_)
            n0, n1 = (hf[0] - ux * 90, hf[1] - uy * 90), (hf[0] + ux * 230, hf[1] + uy * 230)
        else:                                            # dropped in his lap
            drop = min((f - t0 - 54) / 4, 1)
            c_ = lerp((hf[0] - 60, hf[1] + 40), (O2[0] + 150, O2[1] - 640), drop)
            n0, n1 = (c_[0] + 170, c_[1] + 26), (c_[0] - 150, c_[1] - 30)
        pin.draw(f, poly([n0, n1], False) + spline(oval(n0[0], n0[1], 9, 9, 6)))
        a, b = lerp(n0, n1, .42), lerp(n0, n1, .93)       # the stitches sit along here
        r = rows_left(f)
        full, part_ = int(r), r - int(r)
        h_ = 34
        if part_ > 0:                                    # the bottom row is leaving, from b's side back to a's
            xq = lerp(b, a, 1 - part_)
            out = [a, b, (b[0], b[1] + full * h_), (xq[0], xq[1] + full * h_), (xq[0], xq[1] + (full + 1) * h_), (a[0], a[1] + (full + 1) * h_)]
            leave = (xq[0], xq[1] + (full + .5) * h_)
        else:
            out = [a, b, (b[0], b[1] + full * h_), (a[0], a[1] + full * h_)]
            leave = (b[0], b[1] + (full - .5) * h_)
        stub.draw(f, spline(hand([(*q, .8) for q in out], 1.4, ("stub2", boil)), k=.1))
        d = ""
        for j in range(1, full + (1 if part_ else 0)):
            d += poly([(a[0], a[1] + j * h_), ((b if j < full or not part_ else xq)[0], b[1] + j * h_ + (0 if j < full else 0))], False)
        for j in range(full):
            for i in range(1, 6):
                m = lerp(a, b, i / 6)
                d += f"M{m[0] + 9:.0f} {m[1] + j * h_ + 6:.0f}L{m[0]:.0f} {m[1] + j * h_ + 20:.0f}L{m[0] - 9:.0f} {m[1] + j * h_ + 6:.0f}"
        rows_p.draw(f, d)
        off = (1990, 760)
        if f < t0 + 54:
            sag = [leave, (leave[0] - 40, leave[1] + 120), (lerp(leave[0], 1300, .5), 1040), (1500, 1060), (1990, 1010)]
            pts = resample(sag, 24)
            thread.draw(f, running(sag, f, 10 if t0 + 30 <= f < t0 + 40 else 5, count=24))
            thumb.hide(f)
        else:
            fwd = k.fwd["hand_f"]
            grip = (hf[0] + fwd[0] * 30 * 2.3 + fwd[1] * 19 * 2.3, hf[1] + fwd[1] * 30 * 2.3 - fwd[0] * 19 * 2.3)
            buzz = 16 * math.exp(-(f - t0 - 54) * .25) * (1 if (f // 2) % 2 else -1)
            lead = [leave, (leave[0] + 40, leave[1] + 90), lerp(leave, hn, .7), hn, lerp(hn, grip, .5), grip]
            run_ = [grip, (lerp(grip[0], off[0], .5), lerp(grip[1], off[1], .5) + buzz), off]
            pts = resample(lead + run_[1:], 30)
            thread.draw(f, spline(lead, closed=False) + spline(run_, closed=False))
            thumb.draw(f, k.thumb_d["hand_f"])
        ply2.draw(f, plied(pts, w=6))
        if t0 + 30 <= f < t0 + 36:                       # the start he gets
            hd = k.hx((0, -150))
            bang.draw(f, "".join(poly([(hd[0] + math.cos(a_) * 60, hd[1] + math.sin(a_) * 40), (hd[0] + math.cos(a_) * (96 + (f - t0 - 30) * 8),
                                      hd[1] + math.sin(a_) * (64 + (f - t0 - 30) * 6))], False) for a_ in (-2.5, -2.0, -1.5, -1.0, -.5)))
        elif t0 + 54 <= f < t0 + 58:                     # and the snap of the thread in his fist
            bang.draw(f, "".join(poly([(hf[0] + math.cos(a_) * 70, hf[1] + math.sin(a_) * 60), (hf[0] + math.cos(a_) * 120, hf[1] + math.sin(a_) * 100)], False)
                                 for a_ in (-2.4, -1.7, -1.0, .8, 1.6)))
        else:
            bang.hide(f)
    for part in (*c2.parts, *k.cels.parts):
        part.hide(TAUT)
    k.emit(g2p)
    c2.emit(g2f)

    # ================================================================== at the window: the strain, the turn, the scissors
    g3 = s.group()
    patch(g3, [(-60, -60, 1), (1500, -60, 1), (1500, 1140, 1), (-60, 1140, 1)], sets.WALL, seed="cwall3", wobble=0, wash=WASH_B)
    patch(g3, [(1400, -60, 1), (1980, -60, 1), (1980, 1140, 1), (1400, 1140, 1)], SKY, seed="csky", wobble=0, wash=WASH_LT)
    swath(g3, (1560, 150), (1900, 140), WHITE, 60, tip=TIP_WET)
    hedge = [(1420, 1140, 1), (1420, 1000)] + [(x, 960 + 40 * math.sin(x / 90) + 20 * math.sin(x / 37)) for x in range(1480, 1990, 70)] + [(1990, 1140, 1)]
    patch(g3, hedge, GREEN, seed="chedge", wobble=6, wash=WASH_B, k=.2)
    far = [(1420, 960, 1), (1420, 800)] + [(x, 780 - 50 * math.sin(x / 300)) for x in range(1500, 1990, 120)] + [(1990, 960, 1)]
    g3b = g3.group()
    patch(g3b, far, "#A9CDB4FF", seed="cfar", wobble=3, wash=WASH_LT, k=.16)
    g3.path(poly([M((1700, 360)), M((1700, 640)), M((1330, 940)), M((900, 940)), M((900, 640))]), fill="#FFF3D012")
    x0, x1 = sets.SIDE_X, sets.SIDE_X + sets.SIDE_W
    cur = [(x0 - 150, sets.WIN_TOP - 60, 1), (x0 - 6, sets.WIN_TOP - 64, 1), (x0 - 4, 470), (x0 - 44, 610), (x0 - 20, 770, 1), (x0 - 110, 776, 1),
           (x0 - 92, 620), (x0 - 140, 470)]
    # (the curtain is left out this close: it is the colour of his jumper, and the face needs clear air round it)
    slide_end = 716
    c0 = (sets.CHAIR[0] + slide_end, sets.CHAIR[1])
    piv = (c0[0] + 166, c0[1])
    TIP = 12
    gc_b = g3.group(pivot=M(piv)[:2], rotation=TIP)
    sets.chair_back(gc_b, M(c0)[:2], KS)
    g3p = g3.group()
    gc_f = g3.group(pivot=M(piv)[:2], rotation=TIP)
    sets.chair_front(gc_f, M(c0)[:2], KS)
    g3f = g3.group()
    # the wall with its window, this close
    x0, x1 = sets.SIDE_X, sets.SIDE_X + sets.SIDE_W
    cur = [(x0 - 150, sets.WIN_TOP - 60, 1), (x0 - 6, sets.WIN_TOP - 64, 1), (x0 - 4, 470), (x0 - 44, 610), (x0 - 20, 770, 1), (x0 - 110, 776, 1),
           (x0 - 92, 620), (x0 - 140, 470)]
    g3w = g3.group()
    for a, b in ((-200, sets.WIN_TOP), (sets.SILL_Y, 1300)):
        patch(g3w, [M((x0, a, 1)), M((x1, a, 1)), M((x1 + 2, b, 1)), M((x0 - 2, b, 1))], WHITE, seed=("cside", a), wobble=2, wash=WASH_LT, k=.04)
        swath(g3w, M((x0 + 2, a)), M((x0, b)), "#1B2F5A66", 7, tip=TIP_INK)
    patch(g3w, [M((x0 - 26, sets.SILL_Y - 8, 1)), M((x1 + 34, sets.SILL_Y - 10, 1)), M((x1 + 32, sets.SILL_Y + 12, 1)), M((x0 - 24, sets.SILL_Y + 14, 1))],
          WHITE, seed="csill", wobble=2, wash=WASH_LT, k=.04)
    swath(g3w, M((x0 - 22, sets.SILL_Y + 16)), M((x1 + 30, sets.SILL_Y + 14)), BLUE_DK, 9, tip=TIP_INK)
    patch(g3w, [M((x0 - 10, sets.WIN_TOP - 12, 1)), M((x1 + 14, sets.WIN_TOP - 14, 1)), M((x1 + 12, sets.WIN_TOP + 6, 1)), M((x0 - 8, sets.WIN_TOP + 8, 1))],
          BLUE_DK, seed="clintel", wobble=1.5, k=.04)
    swath(g3w, M((x0 + 18, sets.WIN_TOP + 6)), M((x0 + 19, sets.WIN_TOP + 104)), BLUE_DK, 22, tip=TIP_INK)
    shown(g3, [(FACES, FACE_END), (TURN, FREE)], END)
    kw = Knitter()
    c3 = Cels()
    stub3 = c3.part(fill=washed(RED, WASH))
    rows3 = c3.part(stroke=RED_DK, width=4)
    pin3 = c3.part(stroke=INK, width=7)
    thread3 = c3.part(stroke=RED, width=9)
    ply3 = c3.part(stroke=RED_DK, width=2.4)
    gone3 = c3.part(stroke=RED, width=9)
    thumb3 = c3.part(fill=SKIN_DK)
    steel = c3.part(fill="#D5DEDCFF")
    blade = c3.part(stroke="#8FA3A6FF", width=4)
    fing = c3.part(fill=washed(SKIN, WASH))
    rings = c3.part(stroke="#E9B33CFF", width=10)
    snipfx = c3.part(stroke=WHITE, width=6)
    at3 = rot(M(c0)[:2], TIP, M(piv)[:2])
    root3 = X(at3, TIP, KS, KS)
    SILL3 = M(sets.SILL)[:2]
    FAR3 = (2000, SILL3[1] - 96)                       # the thread's way on, out of shot

    def local(q):
        """A point of the picture, in his own measure: what to ask a hand for to put it there."""
        v = rot(((q[0] - at3[0]) / KS + 0, (q[1] - at3[1]) / KS), -TIP)
        return v

    strain = kpose(lean=26, hand_n=(300, -352), hand_f=(368, -404), head=(20, -4), tilt=-30, eye="squeeze", brow=(-2, 24), feet=(40, -96),
                   pom=-30, shrug=14, mouth="grit", specs=(3, -6), needles=0)
    heave = {**strain, "lean": 16, "hand_n": (250, -356), "hand_f": (318, -408), "head": (10, -8), "tilt": -26}
    sees = {**strain, "eye": "wide", "brow": (14, -6), "mouth": "o", "head": (24, -10), "tilt": -36, "look": (5, -2), "lean": 28, "specs": (0, 0),
            "shrug": 6}
    melts = {**sees, "eye": "soft", "brow": (16, -24), "mouth": "small", "shrug": -10, "lean": 14, "head": (12, 0), "tilt": -24, "look": (5, -1),
             "hand_n": (262, -330), "hand_f": (330, -384), "pom": 0, "beard": 1.04, "grip_n": "half"}
    heart = {**melts, "hand_n": (70, -392), "grip_n": "open", "wrist_n": -34, "lean": 10, "head": (10, 2), "tilt": -18}        # a hand to his chest
    down = {**heart, "look": (-3, 6), "tilt": -6, "head": (8, 6), "lean": 16, "brow": (8, -6), "eye": "open"}
    up = {**heart, "eye": "soft", "tilt": -30, "head": (20, -4)}
    kind = {**up, "eye": "soft", "mouth": "small", "brow": (16, -22), "beard": 1.08, "shrug": -12, "tilt": -20, "head": (14, -2)}
    peer = {**sees, "eye": "squeeze", "brow": (-6, 20), "mouth": "", "hand_n": (110, -474), "grip_n": "open", "wrist_n": -70, "lean": 32,
            "head": (30, -12), "tilt": -38, "sweat": 0}                    # he pushes his glasses up and peers out
    t0 = TURN
    t2 = SOFT
    # the decision, acted out in readable steps: it hurts; he looks at what he has; he looks back at her; a nod; the scissors
    lap_look = {**melts, "look": (-4, 6), "tilt": -4, "head": (6, 8), "lean": 18, "brow": (14, -20), "eye": "open"}
    back_out = {**melts, "look": (5, -1), "tilt": -26, "head": (18, -4), "brow": (16, -24), "eye": "soft"}
    nod = {**back_out, "head": (18, 8), "tilt": -10, "eye": "closed"}
    reach = {**lap_look, "hand_n": (120, -250), "grip_n": "palm", "wrist_n": 0, "brow": (2, 6), "eye": "open", "look": (-3, 6)}
    hold_up = {**reach, "hand_n": (150, -292), "look": (2, 2), "tilt": -14, "head": (12, 0), "brow": (-4, 12), "mouth": ""}
    turn = Poses((t0, strain), (t0 + 4, heave, "out"), (t0 + 8, strain, "io"), (t0 + 10, sees, "snap"), (t0 + 12, sees), (t0 + 15, peer, "out"), (t2, peer),
                 (t2 + 2, {**sees, "eye": "closed", "mouth": "small"}), (t2 + 5, melts, "io"), (t2 + 7, melts),
                 (t2 + 10, lap_look, "io"), (t2 + 15, lap_look), (t2 + 18, back_out, "io"), (t2 + 20, back_out),
                 (t2 + 22, nod, "io"), (t2 + 24, back_out, "io"), (t2 + 28, reach, "io"), (t2 + 29, reach), (t2 + 32, hold_up, "out"), (SNIP, hold_up))
    PICK = t2 + 28
    # the scissors: up from his lap in the near hand, across the thread just beyond the far fist
    cut_fn = (.78, -.62)
    aim = -78
    def near_for(cross, sc=KS):
        u0 = (math.cos(math.radians(aim)), math.sin(math.radians(aim)))
        return local((cross[0] - u0[0] * 82 * sc - cut_fn[0] * 42 * sc, cross[1] - u0[1] * 82 * sc - cut_fn[1] * 42 * sc + 4 * sc))
    t1 = SNIP
    for f in list(drawings(FACES, FACE_END)) + list(drawings(TURN, FREE)):
        boil = f // 6 % 3
        if f < TURN:
            p = dict(heave if (f // 4) % 2 else strain)
            p["sweat"] = 4
        elif f < SNIP:
            p = turn(f)
            p["sweat"] = 3 if f < t0 + 10 else 0
        else:
            p = dict(kind)
            p["eye"] = "open" if f < t1 + 16 else "closed" if f < t1 + 18 else "soft"
            p["look"] = (2, 5)
            p["tilt"] = -8
            p["mouth"] = "small" if f < t1 + 18 else "soft"         # the smile comes after it is done
        p["boil"], p["detail"] = boil, True
        tremble = (random.Random(f).uniform(-3, 3), random.Random(f + 1).uniform(-2, 2)) if (f < TURN + 10) else (0, 0)
        p["hand_f"] = (p["hand_f"][0] + tremble[0], p["hand_f"][1] + tremble[1])
        p["hand_n"] = (p["hand_n"][0] + tremble[0], p["hand_n"][1] + tremble[1])
        p["pom"] = p["pom"] + (settle(f, t0 + 10, 28, 8, .2) if f >= t0 + 10 else 0)
        fist_f = root3(p["hand_f"])
        cross = lerp(fist_f, SILL3, .42)
        if f >= SNIP:
            up_ = Tr((t1, 0), (t1 + 8, 1, "out"), (FREE, 1))(f)
            p["hand_n"] = lerp((120, -250), near_for(cross), up_)
            p["grip_n"] = "palm"
        kw.draw(f, p, at=at3, s=KS, turn=TIP)
        hf, hn = kw.at["hand_f"], kw.at["hand_n"]
        fwd = kw.fwd["hand_f"]
        grip = (hf[0] + (fwd[0] * 30 + fwd[1] * 19) * KS, hf[1] + (fwd[1] * 30 - fwd[0] * 19) * KS)
        lap = rot(M((c0[0] + 96, c0[1] - 262))[:2], TIP, M(piv)[:2])
        sq_ = [(-74, -12), (74, -22), (84, 96), (-66, 106)]
        stub3.draw(f, spline(hand([(lap[0] + q[0], lap[1] + q[1], .7) for q in sq_], 1.4, ("stub3", boil)), k=.1))
        rows3.draw(f, "".join(poly([(lap[0] - 66, lap[1] + y_), (lap[0] + 76, lap[1] + y_ - 6)], False) for y_ in (24, 60)))
        pin3.draw(f, poly([(lap[0] - 170, lap[1] + 4), (lap[0] + 154, lap[1] - 26)], False))
        back = [grip, (hf[0] - fwd[0] * 20, hf[1] + 40), (lerp(hf[0], lap[0], .5), lerp(hf[1], lap[1], .5) + 60), (lap[0] + 84, lap[1] + 40)]
        cut_at = None
        if f >= SNIP:
            open_ = Tr((t1, 4), (t1 + 6, 8), (t1 + 10, 46, "out"), (t1 + 12, 46), (t1 + 14, 30, "io"), (t1 + 16, 48, "io"), (t1 + 17, 0, "hold"),
                       (FREE, 0))(f)
            cut_at, u0 = scissors_draw((steel, blade, fing, rings), f, hn, kw.fwd["hand_n"], open_, sc=KS, aim=aim)
        else:
            if PICK <= f:                                  # taken from the pocket on the chair arm, and tried once
                scissors_draw((steel, blade, fing, rings), f, hn, kw.fwd["hand_n"],
                              Tr((PICK, 0), (PICK + 4, 0), (PICK + 6, 30, "out"), (PICK + 7, 0, "hold"), (SNIP, 0))(f), sc=KS, aim=aim)
            else:
                for part in (steel, blade, fing, rings):
                    part.hide(f)
        if f < t1 + 18:
            buzz = (5 if f < TURN + 10 else 1.5 if f < SOFT + 8 else 0) * (1 if (f // 2) % 2 else -1)
            pull_ = 0 if f < SOFT + 6 else min((f - SOFT - 6) / 16, 1) * 30          # he has stopped pulling: it eases
            mid_ = lerp(grip, SILL3, .5)
            run_ = [grip, (mid_[0], mid_[1] + buzz + pull_), SILL3, lerp(SILL3, FAR3, .5), FAR3]
            thread3.draw(f, spline(back[::-1], closed=False) + spline(run_, closed=False, k=.12))
            ply3.draw(f, plied(resample(back[::-1] + run_[1:], 40), w=6))
            gone3.hide(f)
        else:                                            # cut: a short end in his fist, the rest away through the window
            k_ = f - t1 - 18
            droop = [grip, lerp(grip, cut_at, .5), (cut_at[0] - 10 * min(k_, 4), cut_at[1] + 16 * min(k_, 4))]
            thread3.draw(f, spline(back[::-1], closed=False) + spline(droop, closed=False))
            ply3.draw(f, plied(resample(back[::-1] + droop[1:], 30), w=6))
            if k_ < 6:
                tail_ = lerp(cut_at, (FAR3[0], FAR3[1]), (k_ / 6) ** 1.3)
                whip = 60 * math.sin(k_ * 1.4) * math.exp(-k_ * .2)
                m_ = lerp(tail_, FAR3, .5)
                gone3.draw(f, spline([(tail_[0], tail_[1] - whip), (m_[0], m_[1] + whip * .6), FAR3], closed=False))
            else:
                gone3.hide(f)
        thumb3.draw(f, kw.thumb_d["hand_f"])
        if cut_at and t1 + 17 <= f < t1 + 21:
            snipfx.draw(f, "".join(poly([(cut_at[0] + math.cos(a_) * 50, cut_at[1] + math.sin(a_) * 50), (cut_at[0] + math.cos(a_) * 92, cut_at[1] + math.sin(a_) * 92)], False)
                                   for a_ in (-2.7, -2.0, -.9, -.2, .7, 2.2)))
        else:
            snipfx.hide(f)
        if f == FACE_END - 2:
            for part in (*c3.parts, *kw.cels.parts):
                part.hide(FACE_END)
    for part in (*c3.parts, *kw.cels.parts):
        part.hide(FREE)
    kw.emit(g3p)
    c3.emit(g3f)

    # ------------------------------------------------------------ cameras
    still = lambda v: (lambda f: v)
    theft = camera(s, "theft", lambda f: 1010 + (f - THEFT) * .4, still(730), lambda f: 1.3 + (f - THEFT) * .001, THEFT, OUT)
    cost_c = camera(s, "cost", lambda f: 900 + (f - T["COST1"]) * 3, still(740), lambda f: 1.25 + (f - T["COST1"]) * .004, T["COST1"], T["WIRE"])
    notice = camera(s, "notice", lambda f: 900 + {NOTICE + 30: 26, NOTICE + 32: -12, NOTICE + 54: 20, NOTICE + 56: -10}.get(f, 0), still(560),
                    lambda f: 1.0 + (.07 if f >= NOTICE + 30 else 0) + (f - NOTICE) * .0006, NOTICE, TAUT)
    hd = root3((-12 + 150, -531 + 60))
    shake = lambda f: random.Random(f).uniform(-7, 7)
    face = camera(s, "strain", lambda f: hd[0] + 130 + shake(f), lambda f: hd[1] + 70 + shake(f + 9), still(1.45), FACES, FACE_END)
    turn_c = camera(s, "turn", lambda f: hd[0] + (150 if f < TURN + 10 else 70 if f < SOFT else 60) + (shake(f) if f < TURN + 10 else 0),
                    lambda f: hd[1] + (130 if f < TURN + 10 else 70 if f < SOFT else 170) + (shake(f + 9) if f < TURN + 10 else 0),
                    lambda f: (1.24 if f < TURN + 10 else 1.8 if f < TURN + 12 else 1.9) if f < SOFT else 1.36 + (f - SOFT) * .003, TURN, SNIP)
    cut_c = M((1640, 560))
    snip = camera(s, "snip", lambda f: cut_c[0] - 150, lambda f: cut_c[1] - 90, lambda f: 1.22 + (f - SNIP) * .003, SNIP, FREE)   # his face in it
    for cam, at in ((cost_c, T["COST1"]), (notice, NOTICE), (face, FACES), (turn_c, TURN), (snip, SNIP)):
        s.cut(to=cam, at=at)
    return s
