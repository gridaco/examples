"""The bird: a few painted shapes, redrawn for every pose."""

from __future__ import annotations

import math

from kit import Cels, X, hand, lerp, oval, poly, ribbon, rot, spline, two_bone, washed, limb

BLUE, BLUE_DK, BELLY, BEAK, INK, PAPER = "#2C4F86FF", "#1D3359FF", "#EFE3CBFF", "#E8A53AFF", "#1B2230FF", "#F3EAD8FF"

REST = dict(at=(0, 0), s=1.0, face=1, lean=0.0, sq=1.0, head=(0.0, 0.0), nod=0.0, beak=0.0, blink=0, wing=None,
            fold=0.0, feet="stand", tail=0.0, look=(0.0, 0.0), boil=0, pupil=1.0)


def pose(**kw) -> dict:
    return {**REST, **kw}


def blend(a: dict, b: dict, t: float) -> dict:
    """In-between of two poses. Anything that is not a number switches halfway."""
    out = {}
    for k in a:
        va, vb = a[k], b[k]
        if isinstance(va, (int, float)) and isinstance(vb, (int, float)) and k not in ("face", "blink", "boil"):
            out[k] = va + (vb - va) * t
        elif isinstance(va, tuple) and isinstance(vb, tuple) and len(va) == 2 and all(
                isinstance(x, (int, float)) for x in (*va, *vb)):
            out[k] = lerp(va, vb, t)
        else:
            out[k] = va if t < .5 else vb
    return out


def hull(shapes, count: int = 28):
    """The outline that wraps several ovals: (cx, cy, rx, ry)."""
    out = []
    for i in range(count):
        a = math.tau * i / count
        ux, uy = math.cos(a), math.sin(a)
        best, bp = -1e9, None
        for cx, cy, rx, ry in shapes:
            k = math.sqrt(rx * rx * ux * ux + ry * ry * uy * uy) or 1
            p = (cx + rx * rx * ux / k, cy + ry * ry * uy / k)
            dot = p[0] * ux + p[1] * uy
            if dot > best:
                best, bp = dot, p
        out.append(bp)
    return out


class Bird:
    def __init__(self, cels: Cels | None = None, wash: str = "../art/wash.png", ink_tip: str = "../art/ink.png",
                 body=BLUE, dark=BLUE_DK, belly=BELLY):
        c = self.cels = cels or Cels()
        self.wing_far = c.part(fill=dark)
        self.tail = c.part(fill=dark)
        self.tail2 = c.part(fill=washed(body, wash))
        self.leg_far = c.part(stroke=INK, width=3.6)
        self.leg_near = c.part(stroke=INK, width=3.6)
        self.body = c.part(fill=washed(body, wash))
        self.belly = c.part(fill=belly)
        self.thighs = c.part(fill=washed(body, wash))
        self.beak_lo = c.part(fill=BEAK)
        self.beak_up = c.part(fill=BEAK)
        self.wing = c.part(fill=washed(dark, wash))
        self.wing_hi = c.part(stroke=body, width=3)
        self.eye = c.part(fill=INK)
        self.glint = c.part(fill=PAPER)
        self.lid = c.part(stroke=INK, width=3.2)

    def emit(self, parent):
        self.cels.emit(parent)

    def hide(self, f: int):
        self.cels.hide(f)

    def draw(self, f: int, p: dict):
        s, face = p["s"], p["face"]
        sq = p["sq"]
        root = X(p["at"], 0, s * face, s)
        # the body leans about the hips; squash keeps the volume
        bx = root.child(at=(0, -14), turn=p["lean"], sx=1 / math.sqrt(sq), sy=sq)
        seed = p["boil"]
        hd = (42 + p["head"][0], -100 + p["head"][1])
        flying = p["wing"] is not None

        # body: the body oval, the head and the neck between them, painted as one shape
        if flying:
            body = oval(-6, -42, 66, 40, 12, turn=-6)
            chest = (16, -50, 30, 28)
            head_r = 31
        else:
            body = oval(-6, -44, 62, 46, 12, turn=-24)
            chest = (14, -56, 32, 30)
            head_r = 33
        head = oval(hd[0], hd[1], head_r, head_r * .97, 10)
        neck = hull([chest, (hd[0], hd[1], head_r * .86, head_r * .86)], 20)
        d = "".join(spline(bx.pts(hand(q, 1.0, (seed, 1, i)))) for i, q in enumerate((body, head, neck)))
        self.body.draw(f, d)

        # belly
        bel = hand(oval(22, -32, 31, 26, 8, turn=-24), .9, (seed, 2))
        if flying:
            bel = hand(oval(14, -26, 38, 19, 8, turn=-8), .9, (seed, 2))
        self.belly.draw(f, spline(bx.pts(bel)))

        # tail: two feathers from the rump
        ta = p["tail"]
        rump = (-56, -40)
        for part, ang, ln, w in ((self.tail, 168 + ta, 84, (20, 24, 19, 8)), (self.tail2, 182 + ta * 1.3, 66, (22, 22, 16, 7))):
            tip = (rump[0] + ln * math.cos(math.radians(ang)), rump[1] - ln * math.sin(math.radians(ang)))
            mid = lerp(rump, tip, .5)
            c = [lerp(rump, (0, -40), .25), lerp(rump, mid, .7), lerp(mid, tip, .6), tip]
            out = ribbon(c, w)
            self_pts = hand(out, .8, (seed, 3, ln))
            part.draw(f, spline(bx.pts(self_pts), k=.14))

        # head parts ride the head; nod turns them about the head centre
        hx = bx.child(at=hd, turn=p["nod"])
        open_ = p["beak"]
        up = [(28, -11, 1), (62, 2 - 2 * open_, 1), (28, 5, 1)]
        lo = [(28, 1, 1), (61, 2.6 + 1 * open_, 1), (27, 10, 1)]          # shut, the two halves meet in one clean wedge
        up = [rot(q[:2], -17 * open_, (28, 0)) + (1,) for q in up]
        lo = [rot(q[:2], 21 * open_, (28, 4)) + (1,) for q in lo]
        self.beak = hx((58, 3))
        self.head_c, self.head_s = hx((0, 0)), s
        self.beak_up.draw(f, spline(hx.pts(up)))
        self.beak_lo.draw(f, spline(hx.pts(lo)))
        ex, ey = 13 + p["look"][0], -7 + p["look"][1]
        if p["blink"]:
            self.eye.hide(f)
            self.glint.hide(f)
            self.lid.draw(f, spline(hx.pts([(ex - 7, ey + 0), (ex, ey + 3), (ex + 7, ey - 1)]), closed=False))
        else:
            self.lid.hide(f)
            r = 6.2 * p["pupil"]
            self.eye.draw(f, spline(hx.pts(oval(ex, ey, r, r * 1.08, 8))))
            self.glint.draw(f, spline(hx.pts(oval(ex + 2.2, ey - 2.4, 1.9, 1.9, 6))))

        # legs
        hips = (bx((8, 0)), bx((-12, -2)))
        feet = p["feet"]
        thigh_d = ""
        for part, hip, i in ((self.leg_near, hips[0], 0), (self.leg_far, hips[1], 1)):
            if feet == "stand":
                foot = root((10 - i * 22, 16))
            elif feet == "tuck":
                foot = bx((-14 - i * 12, 14))
            elif feet == "dangle":
                foot = bx((-2 - i * 14, 26))
            elif feet == "reach":
                foot = bx((22 - i * 16, 24))
            elif feet == "none":                       # sitting on the nest: nothing shows
                part.hide(f)
                continue
            else:
                foot = feet[i]
            hip_in = lerp(hip, bx((0, -30)), .35)
            knee = two_bone(hip_in, foot, 21 * s, 22 * s, side=-face)
            thigh_d += spline(ribbon([lerp(hip_in, hip, .3), lerp(hip_in, knee, .5), lerp(hip_in, knee, .92)], [15 * s, 12 * s, 6 * s]), k=.2)
            toe_dir = face * s
            if feet in ("tuck", "dangle"):
                toes = [foot, (foot[0] + 7 * toe_dir, foot[1] + 6 * s)]
                d = poly([hip_in, knee, foot], False) + poly(toes, False)
            else:
                t_ = lambda dx, dy: (foot[0] + dx * toe_dir, foot[1] + dy * s)      # toes that close round the perch
                d = (poly([hip_in, knee, foot], False)
                     + spline([foot, t_(9, -1.5), t_(15, 1), t_(17, 6)], closed=False)
                     + spline([foot, t_(7, 1.5), t_(10, 6)], closed=False)
                     + spline([foot, t_(-6, 0), t_(-9, 5)], closed=False))
            part.draw(f, d)

        if thigh_d:
            self.thighs.draw(f, thigh_d)
        else:
            self.thighs.hide(f)

        # wings
        sh = (4, -62)
        if not flying:
            fold = p["fold"]
            w = [(8, -20), (-22, -22), (-62, -4), (-98, 26, 1), (-66, 30), (-74, 40, 1), (-40, 36), (-8, 26), (14, 4)]
            w = [rot(q[:2], -fold, (0, 0)) + tuple(q[2:]) for q in w]
            wx = bx.child(at=sh)
            self.wing.draw(f, spline(wx.pts(hand(w, .9, (seed, 5))), k=.15))
            hi = [rot(q, -fold) for q in ((-6, -8), (-34, -6), (-62, 8))]
            self.wing_hi.draw(f, spline(wx.pts(hi), closed=False))
            self.wing_far.hide(f)
        else:
            ang, bend = p["wing"], p.get("wbend", 0.0)
            self.wing_hi.hide(f)
            for part, off, k, ln in ((self.wing, (0, 0), 1.0, 128), (self.wing_far, (16, -6), .92, 118)):
                a = math.radians(ang * k)
                # wing points up at ang = -90, straight back at 0, down at 90
                tip = (-math.cos(a) * ln * .55 - 10, math.sin(a) * ln)
                c = limb((0, 0), tip, bend * ln * .2, 5)
                out = ribbon(c, (46, 58, 52, 40, 24, 6))
                wx = bx.child(at=(sh[0] + off[0], sh[1] + off[1]))
                part.draw(f, spline(wx.pts(hand(out, 1.0, (seed, 6, k))), k=.15))
