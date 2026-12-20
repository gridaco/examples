"""The knitter: a big soft man in an armchair, redrawn for every pose.

Local space: the origin is the floor under the middle of the chair, he faces right.
"""

from __future__ import annotations

import math

from kit import Cels, X, hand, lerp, limb, mix, oval, poly, ribbon, rot, spline, two_bone, washed
from look import (BLUE, BLUE_DK, BLUE_LT, GREEN, INK, OCHRE, OCHRE_DK, PAPER, RED, RED_DK, SAGE, SKIN, SKIN_DK, WASH,
                  WASH_B, TIP_INK)

HIPS = (-40, -215)

REST = dict(lean=0.0, head=(0.0, 0.0), tilt=0.0, eye="open", look=(0.0, 0.0), brow=(0.0, 0.0), hand_n=(100, -335),
            hand_f=(128, -352), needle_n=-28.0, needle_f=-152.0, needles=1, breath=0.0, pom=0.0, beard=1.0,
            feet=(0.0, 0.0), specs=(0.0, 0.0), boil=0, shrug=0.0, grip_n="fist", grip_f="fist", wrist_n=0.0,
            wrist_f=0.0, detail=False, mouth="", legs="sit", sweat=0)


def pose(**kw) -> dict:
    return {**REST, **kw}


def capsule(a, b, wa: float, wb: float, seed=0):
    """A limb segment with round ends: the outline of a band from a to b, wa wide at a and wb at b."""
    L = math.dist(a, b) or 1
    ux, uy = (b[0] - a[0]) / L, (b[1] - a[1]) / L
    c = [(a[0] - ux * wa * .34, a[1] - uy * wa * .34), a, lerp(a, b, .5), b, (b[0] + ux * wb * .34, b[1] + uy * wb * .34)]
    return hand(ribbon(c, [wa * .62, wa, (wa + wb) / 2, wb, wb * .62]), 1.0, seed)


class Knitter:
    def __init__(self):
        c = self.cels = Cels()
        far_skin, far_wool = SKIN_DK, OCHRE_DK
        self.leg_f = c.part(fill=BLUE_DK)
        self.shoe_f = c.part(fill=GREEN)
        # the far arm: upper arm, forearm, cuff, then the hand in layers so that a needle can lie in it
        self.up_f = c.part(fill=far_wool)
        self.fore_f = c.part(fill=far_wool)
        self.cuff_f = c.part(fill=mix(OCHRE_DK, INK, .22))
        self.palm_f = c.part(fill=far_skin)
        self.needle_f = c.part(stroke=INK, width=5)
        self.fing_f = c.part(fill=mix(SKIN_DK, "#9A5A4CFF", .35))
        self.thumb_f = c.part(fill=far_skin)
        self.line_f = c.part(stroke="#9A5A4CFF", width=2.2)
        self.fine_f = c.part(stroke="#8A4E42FF", width=1.4)
        self.torso = c.part(fill=washed(OCHRE, WASH_B))
        self.knit = c.part(stroke=mix(OCHRE, OCHRE_DK, .7), width=3)       # close shots: the pattern of his jumper
        self.collar = c.part(fill=OCHRE_DK)
        self.rib = c.part(stroke=OCHRE_DK, width=5)
        self.leg_n = c.part(fill=washed(BLUE, WASH))
        self.shoe_n = c.part(fill=washed(SAGE, WASH))
        self.scarf = c.part(fill=washed(RED, WASH))
        self.scarf_rows = c.part(stroke=RED_DK, width=3)
        self.scarf2 = c.part(fill=washed(BLUE_LT, WASH))
        self.scarf2_rows = c.part(stroke=BLUE, width=3)
        self.head = c.part(fill=washed(SKIN, WASH))
        self.ear = c.part(fill=SKIN_DK)
        self.cheek = c.part(fill="#E7846F70")
        self.beard = c.part(fill=washed(INK, WASH))
        self.sweat = c.part(fill="#DCEBEEFF")
        self.strands = c.part(stroke="#3B4460FF", width=3)
        self.cap = c.part(fill=washed(BLUE, WASH))
        self.brim = c.part(fill=BLUE_LT)
        self.cap_rib = c.part(stroke=mix(BLUE_LT, BLUE, .45), width=2.6)
        self.pom = c.part(fill=BLUE_LT)
        self.lens = c.part(fill="#FBF6EA99")
        self.specs = c.part(stroke=INK, width=5.5, tip=TIP_INK)
        self.eye = c.part(fill=INK)
        self.lid = c.part(stroke=INK, width=4)
        self.shine = c.part(fill="#FBF6EAFF")
        self.brow = c.part(stroke=INK, width=7)
        # the near arm, each piece over a darker copy of itself: the underside of the sleeve
        shade, wool = mix(OCHRE_DK, INK, .12), washed(mix(OCHRE, "#FFE9A8FF", .34), WASH_B)
        self.up_sh = c.part(fill=shade)
        self.up_n = c.part(fill=wool)
        self.beard_top = c.part(fill=washed(INK, WASH))            # the beard again, over the shoulder, when he leans into it
        self.mouth = c.part(fill="#F6EDE0FF")
        self.gape = c.part(fill="#C98A7AFF")
        self.teeth = c.part(stroke=INK, width=2.4)
        self.fore_sh = c.part(fill=shade)
        self.fore_n = c.part(fill=wool)
        self.cuff_n = c.part(fill=OCHRE_DK)
        self.cuff_rib = c.part(stroke=mix(OCHRE_DK, INK, .25), width=2)
        self.palm_n = c.part(fill=SKIN)
        self.needle_n = c.part(stroke=INK, width=5)
        self.fing_n = c.part(fill=mix(SKIN, SKIN_DK, .45))
        self.thumb_n = c.part(fill=mix(SKIN, "#FFFFFFFF", .12))
        self.line_n = c.part(stroke=SKIN_DK, width=2.4)
        self.fine_n = c.part(stroke=mix(SKIN_DK, "#9A5A4CFF", .5), width=1.4)     # close shots: thinner marks, and more of them
        self.rib_fine = c.part(stroke=mix(OCHRE_DK, INK, .3), width=1.3)
        self.at = {"hand_n": (0, 0), "hand_f": (0, 0)}        # where the hands really are (an arm has a length)
        self.thumb_d = {"hand_n": "", "hand_f": ""}          # thumb outlines, for drawing again over a held thread
        self.fwd = {"hand_n": (1, 0), "hand_f": (1, 0)}      # which way each hand points

    def emit(self, parent):
        self.cels.emit(parent)

    # points other things hang from, filled in by draw()
    tip_f: tuple[float, float] = (0, 0)
    tip_n: tuple[float, float] = (0, 0)

    def draw(self, f: int, p: dict, at=(0, 0), s: float = 1.0, turn: float = 0.0):
        root = X(at, turn, s, s)
        seed = p["boil"]
        br = p["breath"]
        tx = root.child(at=HIPS, turn=p["lean"], sx=1 + .012 * br, sy=1 + .02 * br)
        self.tx, self.root = tx, root

        # torso
        sg = p["shrug"]
        # back, a shoulder that is a real corner, chest, belly: the same body in every drawing
        torso = [(-105, -20), (-128, -140), (-118, -214 - sg * .5), (-84, -262 - sg), (-30, -282 - sg), (34, -276 - sg),
                 (78, -246 - sg * .6), (114, -186), (142, -92), (122, -12), (0, 14)]
        # the spine bends: the hips stay in the chair, the lean grows towards the shoulders
        def bend(pt):
            w = min(max((-pt[1] - 10) / 150, 0), 1)
            return root.child(at=HIPS, turn=p["lean"] * (.25 + .75 * w), sx=1 + .012 * br, sy=1 + .02 * br)(pt)
        self.torso.draw(f, spline([bend(q) for q in hand(torso, 1.5, (seed, 1))]))
        hem = [(-96, -30), (0, -2), (114, -26)]
        self.rib.draw(f, spline([bend(q) for q in hem], closed=False))
        if p["detail"]:                                        # two columns of cable stitch, and a ribbed collar
            d = ""
            for j in range(6):
                y = -236 + j * 37
                x0 = 26 + j * 13 - (j * j) * .6
                d += spline([bend((x0, y)), bend((x0 + 20, y + 15)), bend((x0 + 40, y))], closed=False)
                d += spline([bend((-96 + j * 2, y + 8)), bend((-76 + j * 2, y + 23)), bend((-56 + j * 2, y + 8))], closed=False)
            self.knit.draw(f, d)
        else:
            self.knit.hide(f)
        neck = ribbon([(-44, -268 - sg), (-8, -288 - sg), (40, -276 - sg)], [22, 30, 22])
        self.collar.draw(f, spline([bend(q) for q in neck], k=.2))

        # legs: hips to knees to slippers
        fx, fy = p["feet"]
        for part, shoe, off, w, k in ((self.leg_f, self.shoe_f, (26, -8), (78, 72, 60, 50, 44), 0),
                                      (self.leg_n, self.shoe_n, (0, 0), (86, 78, 64, 52, 46), 1)):
            if p["legs"] == "stand":                   # on his feet: short legs straight down from the hips
                lx = HIPS[0] + 6 + off[0] * 1.6 + (fx if k else -fx)
                hip = root((HIPS[0] + 8 + off[0], HIPS[1] - 20))
                knee = root((lx + 4, -112 + (fy if k else 0) * .5))
                ankle = root((lx, -50 + (fy if k else 0)))
                a = (lx, -50 + (fy if k else 0))
            else:
                hip = root((HIPS[0] + 40 + off[0], HIPS[1] - 18 + off[1]))
                knee = root((204 + off[0], -256 + off[1] + fy * .4))
                ankle = root((216 + off[0] + fx, -62 + off[1] + fy))
                a = (216 + off[0] + fx, -62 + off[1] + fy)
            c = [hip, lerp(hip, knee, .55), (knee[0] + 4 * s, knee[1] + 6 * s), lerp(knee, ankle, .5), ankle]
            self_pts = ribbon(c, [x * s for x in w])
            part.draw(f, spline(hand(self_pts, 1.2, (seed, 2, k)), k=.16))
            sh = [(a[0] - 34, a[1] + 16), (a[0] - 26, a[1] - 12), (a[0] + 28, a[1] - 8), (a[0] + 92, a[1] + 26),
                  (a[0] + 96, a[1] + 54), (a[0] - 30, a[1] + 56)]
            shoe.draw(f, spline(root.pts(hand(sh, 1.2, (seed, 3, k)))))

        # head
        hc = (28 + p["head"][0], -316 + p["head"][1])
        hx = tx.child(at=hc, turn=p["tilt"])
        self.hx = hx
        skull = oval(0, 0, 58, 57, 10)
        nose = oval(55, 0, 17, 15, 8)
        self.head.draw(f, spline(hx.pts(hand(skull, 1.0, (seed, 4)))) + spline(hx.pts(nose)))
        self.ear.draw(f, spline(hx.pts(oval(-26, 2, 12, 15, 8))))
        b = p["beard"]
        beard = [(-58, -8), (-64, 30), (-48, 78 * b), (-6, 114 * b), (36, 98 * b), (62, 50), (64, 22), (44, 12),
                 (20, 22), (-8, 14), (-30, 2)]
        self.beard.draw(f, spline(hx.pts(hand(beard, 1.4, (seed, 5)))))
        beard_d = spline(hx.pts(hand(beard, 1.4, (seed, 5))))
        if p["detail"]:
            self.cheek.draw(f, spline(hx.pts(oval(40, 8, 13, 8, 8))))
            self.strands.draw(f, "".join(spline(hx.pts([(x0, 34), (x0 + 8, 34 + 30 * b), (x0 + dx, 34 + 58 * b * k_)]), closed=False)
                                         for x0, dx, k_ in ((-40, 26, 1), (-18, 22, 1.08), (6, 20, .94), (30, 12, .6))))
            self.cap_rib.draw(f, "".join(poly(hx.pts([(x_, -12 - 18 * math.sin(math.pi * (x_ + 62) / 124) ** .8 - 9),
                                                      (x_ + 1.5, -12 - 18 * math.sin(math.pi * (x_ + 62) / 124) ** .8 + 9)]), False)
                                         for x_ in range(-50, 54, 13)))
        else:
            for part in (self.cheek, self.strands, self.cap_rib):
                part.hide(f)
        m = p["mouth"]                                         # a mouth shows in the beard only when it has something to say
        if m == "o":
            self.mouth.hide(f)
            self.gape.draw(f, spline(hx.pts(oval(38, 41, 10, 13, 8))))
            self.teeth.hide(f)
        elif m == "grit":
            self.gape.hide(f)
            self.mouth.draw(f, spline(hx.pts([(18, 31, .6), (56, 27, .6), (58, 47, .6), (20, 50, .6)]), k=.1))
            self.teeth.draw(f, "".join(poly(hx.pts([(x_, 30), (x_ + 1, 48)]), False) for x_ in (28, 38, 48))
                            + poly(hx.pts([(20, 40), (57, 37)]), False))
        elif m == "small":                                     # a small mouth, a little open: he has nothing to say
            self.mouth.hide(f)
            self.gape.draw(f, spline(hx.pts(oval(37, 42, 7, 5, 7))))
            self.teeth.hide(f)
        elif m == "soft":                                      # a small, closed smile
            self.gape.hide(f)
            self.mouth.draw(f, spline(hx.pts([(20, 36), (32, 42), (46, 41), (58, 32), (47, 47), (32, 48)]), k=.2))
            self.teeth.hide(f)
        elif m == "smile":
            self.gape.hide(f)
            self.mouth.draw(f, spline(hx.pts([(16, 30), (30, 38), (46, 38), (58, 28), (50, 48), (36, 53), (22, 46)]), k=.2))
            self.teeth.hide(f)
        else:
            self.mouth.hide(f)
            self.gape.hide(f)
            self.teeth.hide(f)
        if p["sweat"]:                                         # drops thrown off the brow
            d_ = ""
            for j in range(int(p["sweat"])):
                a_ = math.radians(-150 + j * 34 + (f * 23) % 20)
                r0 = 86 + (f * 3 + j * 7) % 26
                c_ = (r0 * math.cos(a_), -40 + r0 * math.sin(a_))
                d_ += spline(hx.pts([(c_[0] - 5, c_[1] + 5), (c_[0] + 1, c_[1] - 9, 1), (c_[0] + 6, c_[1] + 5), (c_[0], c_[1] + 9)]))
            self.sweat.draw(f, d_)
        else:
            self.sweat.hide(f)
        cap = [(-61, -10, .7), (-68, -50), (-42, -90), (6, -102), (46, -80), (59, -42), (57, -24, .7), (0, -30)]
        self.cap.draw(f, spline(hx.pts(hand(cap, 1.2, (seed, 6)))))
        brim = ribbon([(-62, -12), (-30, -24), (0, -30), (30, -30), (58, -24)], 24)
        self.brim.draw(f, spline(hx.pts(hand(brim, .8, (seed, 7))), k=.14))
        pm = rot((-6, -112), p["pom"], (0, -92))
        self.pom.draw(f, spline(hx.pts(hand(oval(pm[0], pm[1], 19, 18, 8), 1.2, (seed, 8)))))
        sx, sy = p["specs"]
        g = (27 + sx, -10 + sy)
        ring = oval(g[0], g[1], 20, 20, 10)
        self.lens.draw(f, spline(hx.pts(ring)))
        self.specs.draw(f, spline(hx.pts(ring)) + poly(hx.pts([(g[0] - 20, g[1] - 3), (-26, -8 + sy * .3)]), False))
        ex, ey = g[0] + 1 + p["look"][0], g[1] + 1 + p["look"][1]
        eye = p["eye"]
        if eye == "closed":
            self.eye.hide(f)
            self.lid.draw(f, spline(hx.pts([(ex - 9, ey + 1), (ex, ey + 5), (ex + 9, ey + 1)]), closed=False))
        elif eye == "smile":
            self.eye.hide(f)
            self.lid.draw(f, spline(hx.pts([(ex - 9, ey + 3), (ex - 5, ey - 2.5), (ex, ey - 4.5), (ex + 5, ey - 2.5), (ex + 9, ey + 3)]), closed=False))
        elif eye == "soft":                                    # wide and wet: a big pupil with two lights in it
            self.eye.draw(f, spline(hx.pts(oval(ex, ey + 1, 7.4, 7.8, 8))))
            self.lid.hide(f)
        elif eye == "squeeze":                                 # screwed shut with effort
            self.eye.hide(f)
            self.lid.draw(f, poly(hx.pts([(ex - 9, ey - 5), (ex + 3, ey + 1), (ex - 9, ey + 6)]), False))
        elif eye == "half":
            self.eye.draw(f, spline(hx.pts(oval(ex, ey + 2.5, 4.4, 3.0, 8))))
            self.lid.draw(f, spline(hx.pts([(ex - 10, ey - 1), (ex, ey - 3.5), (ex + 10, ey - 1)]), closed=False))
        else:
            r = 6.4 if eye == "wide" else 4.8
            self.eye.draw(f, spline(hx.pts(oval(ex, ey, r, r, 8))))
            self.lid.hide(f)
        if eye == "soft":
            self.shine.draw(f, spline(hx.pts(oval(ex + 2.6, ey - 2.2, 2.6, 2.6, 6))) + spline(hx.pts(oval(ex - 2.4, ey + 3.4, 1.4, 1.4, 5))))
        else:
            self.shine.hide(f)
        bh, ba = p["brow"]
        bc = (g[0] + 2, g[1] - 31 - bh)
        self.brow.draw(f, poly(hx.pts([rot((bc[0] - 17, bc[1] + 2), ba, bc), rot((bc[0] + 17, bc[1] - 2), ba, bc)]),
                               False))

        # arms: a shoulder that never moves on the body, an upper arm and a forearm of fixed length, a cuff, a hand
        UP, FORE, WRIST = 122, 118, 22
        for key, sh, wu, wf, side in (("hand_f", (56, -252 - sg), (60, 50), (46, 38), 1),
                                      ("hand_n", (-36, -238 - sg), (80, 64), (60, 46), 1)):
            near = key == "hand_n"
            a = tx(sh)
            hnd = root(p[key])
            reach_ = (UP + FORE + WRIST) * .94 * s            # never quite straight: the elbow always shows
            d_ = math.dist(a, hnd)
            if d_ > reach_:                                   # he cannot reach it: the hand stops where the arm ends
                hnd = lerp(a, hnd, reach_ / d_)
            el = two_bone(a, hnd, UP * s, (FORE + WRIST) * s, side=side)
            L = math.dist(el, hnd) or 1
            ux, uy = (hnd[0] - el[0]) / L, (hnd[1] - el[1]) / L
            wr = (hnd[0] - ux * WRIST * s, hnd[1] - uy * WRIST * s)
            self.at[key] = hnd
            self.fwd[key] = (ux, uy)
            up_d = capsule(a, el, wu[0] * s, wu[1] * s, (seed, 9, key))
            fore_d = capsule(el, wr, wf[0] * s, wf[1] * s, (seed, 11, key))
            hw = (wf[1] / 2 + 4) * s                              # a plain ribbed band, a little wider than the sleeve
            cuff = [(wr[0] + ux * a_ * s - uy * b_ * hw, wr[1] + uy * a_ * s + ux * b_ * hw, 1)
                    for a_, b_ in ((-8, -1), (13, -1), (13, 1), (-8, 1))]
            if near:
                drop = lambda pts: [(q[0] + 4 * s, q[1] + 11 * s) for q in pts]
                self.up_sh.draw(f, spline(drop(up_d), k=.2))
                self.up_n.draw(f, spline(up_d, k=.2))
                self.fore_sh.draw(f, spline(drop(fore_d), k=.2))
                self.fore_n.draw(f, spline(fore_d, k=.2))
                self.cuff_n.draw(f, spline(hand(cuff, .8, (seed, 13)), k=.2))
                ribs = ""
                for j in (-1, 0, 1):
                    c0 = (wr[0] + ux * 3 * s - uy * j * 13 * s, wr[1] + uy * 3 * s + ux * j * 13 * s)
                    ribs += poly([(c0[0] - ux * 6 * s, c0[1] - uy * 6 * s), (c0[0] + ux * 7 * s, c0[1] + uy * 7 * s)], False)
                if p["detail"]:
                    fine = ""
                    for j in range(-3, 4):
                        c0 = (wr[0] + ux * 3 * s - uy * j * 6.4 * s, wr[1] + uy * 3 * s + ux * j * 6.4 * s)
                        fine += poly([(c0[0] - ux * 9 * s, c0[1] - uy * 9 * s), (c0[0] + ux * 9 * s, c0[1] + uy * 9 * s)], False)
                    self.rib_fine.draw(f, fine)
                    self.cuff_rib.hide(f)
                else:
                    self.cuff_rib.draw(f, ribs)
                    self.rib_fine.hide(f)
            else:
                self.up_f.draw(f, spline(up_d, k=.2))
                self.fore_f.draw(f, spline(fore_d, k=.2))
                self.cuff_f.draw(f, spline(hand(cuff, .8, (seed, 14)), k=.2))
            # the hand: a palm, a group of fingers, a thumb. It points the way the forearm does, plus the wrist's own turn.
            grip = p.get("grip_" + key[-1], "fist")
            ang_ = math.degrees(math.atan2(uy, ux)) + p.get("wrist_" + key[-1], 0.0)
            if grip == "flat":                                 # held level whatever the forearm does: a hand shading the eyes
                ang_ = p.get("wrist_" + key[-1], 0.0)
            fx = X(hnd, turn=ang_, sx=s, sy=s)
            palm_p, fing_p, thumb_p, line_p, fine_p = ((self.palm_n, self.fing_n, self.thumb_n, self.line_n, self.fine_n) if near else
                                                       (self.palm_f, self.fing_f, self.thumb_f, self.line_f, self.fine_f))
            palm = [(-10, -17), (8, -21), (24, -19), (31, -8), (31, 8), (23, 18), (4, 20), (-10, 16)]
            if grip == "flat":                                 # seen edge-on
                palm = [(-16, -9), (8, -11), (30, -10), (36, -2), (32, 8), (8, 10), (-14, 8)]
            palm_p.draw(f, spline(fx.pts(hand(palm, .6, (seed, 10, key))), k=.2))
            lines = fine = ""
            if grip == "open":                                 # fingers out together, thumb up
                fingers = [(20, -18), (44, -18), (61, -13), (67, -2), (62, 9), (44, 15), (20, 17)]
                thumb = ribbon([(0, -8), (12, -25), (22, -38)], [16, 14, 10])
                for y0, y1, x1 in ((-8, -7, 60), (0, 1, 63), (8, 8, 58)):
                    lines += poly(fx.pts([(34, y0), (x1, y1)]), False)
                    fine += poly(fx.pts([(26, y0), (x1 - 2, y1)]), False)
                fine += spline(fx.pts([(2, 4), (10, 8), (20, 6)]), closed=False)
            elif grip == "flat":                               # fingers together, pointing where he looks; the thumb tucked under
                fingers = [(26, -10), (52, -9), (70, -5), (76, 1), (70, 7), (50, 9), (26, 9)]
                thumb = ribbon([(-2, 6), (14, 15), (30, 13)], [11, 11, 8])
                lines = poly(fx.pts([(34, 0), (70, 1)]), False)
                fine = lines + poly(fx.pts([(36, -5), (66, -4)]), False)
            elif grip == "fist":                               # fingers curled into a stack, thumb laid over the top
                fingers = [(19, -20), (34, -18), (43, -9), (44, 6), (38, 17), (24, 21), (16, 12), (20, 0), (16, -10)]
                thumb = ribbon([(-2, -10), (12, -23), (27, -22), (37, -13)], [15, 15, 13, 10])
                for y0, y1 in ((-7, -6), (1, 2), (9, 10)):
                    lines += poly(fx.pts([(27, y0), (42, y1)]), False)
                    fine += spline(fx.pts([(21, y0 - 1), (32, y0 - .5), (43, y1 + 1)]), closed=False)
                fine += spline(fx.pts([(29, -27), (36, -21), (37, -14)]), closed=False)     # the thumbnail
                fine += spline(fx.pts([(-7, -12), (-9, 0), (-7, 12)]), closed=False)        # the crease of the wrist
            elif grip == "half":                               # between fist and open: fingers bent at the first knuckle
                fingers = [(20, -19), (40, -19), (54, -12), (56, 2), (50, 14), (36, 19), (20, 18)]
                thumb = ribbon([(-1, -9), (12, -24), (25, -31), (33, -25)], [15, 15, 12, 10])
                for y0, y1 in ((-7, -6), (1, 2), (9, 9)):
                    lines += poly(fx.pts([(32, y0), (53, y1)]), False)
                    fine += poly(fx.pts([(26, y0), (52, y1)]), False)
            else:                                              # "palm": something else draws the fingers (the scissors)
                fingers = thumb = None
            if fingers:
                fing_p.draw(f, spline(fx.pts(hand(fingers, .5, (seed, 12, key))), k=.2))
                self.thumb_d[key] = spline(fx.pts(thumb), k=.2)
                thumb_p.draw(f, self.thumb_d[key])
                if p["detail"]:
                    fine_p.draw(f, fine)
                    line_p.hide(f)
                else:
                    line_p.draw(f, lines)
                    fine_p.hide(f)
            else:
                self.thumb_d[key] = ""
                for part in (fing_p, thumb_p, line_p, fine_p):
                    part.hide(f)

        if p["lean"] > 7 and p["hand_n"][1] > -470:      # leaning forward with the hand low: the beard hangs over the arm
            self.beard_top.draw(f, beard_d)
        else:
            self.beard_top.hide(f)

        # needles: each runs through its hand
        for part, key, ang, back, fwd in ((self.needle_f, "hand_f", p["needle_f"], 64, 88),
                                          (self.needle_n, "hand_n", p["needle_n"], 60, 92)):
            if not p["needles"] or (p["needles"] == "n" and key == "hand_f"):
                part.hide(f)
                continue
            h = self.at[key]
            a = math.radians(ang)
            ux, uy = math.cos(a), math.sin(a)
            tip = (h[0] + ux * fwd * s, h[1] + uy * fwd * s)
            end = (h[0] - ux * back * s, h[1] - uy * back * s)
            part.draw(f, poly([end, tip], False) + spline(oval(end[0], end[1], 5 * s, 5 * s, 6)))
            if key == "hand_f":
                self.tip_f = tip
            else:
                self.tip_n = tip
