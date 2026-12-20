"""The tenants. Each one is a cut-paper puppet with a short performance.

Every function draws into a room: a group whose origin is the middle of a window opening,
190 units wide and 300 tall, with the floor at y = 150. Frames are film frames.
"""

from __future__ import annotations

import math

from common import BAR, BEAT, BELL, CUT, END, FLOOR, INK, OFF, TYPED, WIN_H, WIN_W, alpha, mix, shade
from rig import EASE, Chan, Puppet, path_fn, spring_track, stepped, taper

TAU = math.tau


def pulse(f, period=BEAT, attack=2.0, release=9.0, phase=0):
    """0 → 1 → 0 once a beat: up fast on the beat, down slowly after it."""
    t = (f - phase) % period
    if t < attack:
        return t / attack
    return max(0.0, 1 - (t - attack) / release) ** 2


def shoe(g, fill, length=24, flip=False):
    """A shoe with a heel, pivoting at the ankle. The sole is 7 below the pivot."""
    k = -1 if flip else 1
    g.path(f"M{-8 * k} -5 C{-8 * k} -8 {4 * k} -8 {7 * k} -4 L{(length - 4) * k} .5 "
           f"C{(length + 2) * k} 2 {(length + 2) * k} 7 {(length - 2) * k} 7 L{5 * k} 7 L{3 * k} 5 L{-1 * k} 5 "
           f"L{-2 * k} 8 L{-8 * k} 8 Z", fill=fill)


def mitt(g, fill, length=13, width=5.5, thumb=1):
    """A hand, pivoting at the wrist: the fingers together, the thumb apart."""
    w, n, t = width, length, thumb
    g.path(f"M{-w:.1f} -1 L{w:.1f} -1 L{w * .95:.1f} {n * .5:.1f} C{w * .9:.1f} {n * .86:.1f} {w * .4:.1f} {n * 1.03:.1f} "
           f"0 {n:.1f} C{-w * .5:.1f} {n * .99:.1f} {-w * .95:.1f} {n * .82:.1f} {-w * .95:.1f} {n * .5:.1f} Z", fill=fill)
    g.path(f"M{t * w * .5:.1f} {n * .08:.1f} C{t * w * 1.5:.1f} {n * .12:.1f} {t * w * 2.0:.1f} {n * .42:.1f} "
           f"{t * w * 1.75:.1f} {n * .6:.1f} C{t * w * 1.45:.1f} {n * .7:.1f} {t * w * .95:.1f} {n * .52:.1f} "
           f"{t * w * .6:.1f} {n * .46:.1f} Z", fill=fill)


def profile(h, ink, flip=False):
    """A head in profile, pivoting at the base of the neck: brow, nose, lips, chin and jaw."""
    k = -1 if flip else 1
    P = lambda x, y: f"{x * k:.1f} {y}"
    h.path(f"M{P(-7, 5)} L{P(8, 5)} C{P(7, -2)} {P(6, -8)} {P(7, -13)} L{P(-5, -13)} C{P(-5, -8)} {P(-6, -2)} {P(-7, 5)} Z",
           fill=ink)
    h.path(f"M{P(-11, -14)} C{P(-16, -24)} {P(-15, -40)} {P(-4, -45)} C{P(6, -49)} {P(16, -44)} {P(17, -34)} "
           f"L{P(18.5, -31)} L{P(17.5, -28)} L{P(23, -21)} L{P(18.5, -19.5)} L{P(19.5, -17)} L{P(17.5, -15.5)} "
           f"L{P(19, -13.5)} L{P(17.5, -11)} C{P(17, -7)} {P(13, -5)} {P(9, -5)} C{P(3, -5)} {P(-2, -8)} {P(-5, -11)} Z",
           fill=ink)


# ---------------------------------------------------------------- the bassist
WALK = [  # one bar of the score's walking line, as places on the fingerboard (0 low … 1 high)
    (.2, .2, .6, .85), (.2, .35, .5, .65), (.05, .05, .5, .65), (.6, .4, .15, .8),
]


SPIN = CUT["bass"] + 3 * BEAT            # she lets the bass go round once, and catches it on the next beat
STAMPS = [CUT["foot"] + i * BEAT for i in range(4)]       # the foot, close


def stamp_of(f, thumps):
    """How high the heel is, 0 … 1: up over a third of a beat, held a moment, and down in one frame."""
    best = 0.0
    for b, amp in thumps:
        t = f - b
        if -10 <= t < 0:
            k = min(1, (t + 10) / 7)
            best = max(best, amp * (1 - (1 - k) ** 3))
        elif 1 <= t < 5:                                 # and comes back up a little off the boards
            best = max(best, .3 * amp * math.sin(math.pi * (t - 1) / 4))
    return best


def bassist(room, hi, lo, start, end, first_note, still=None):
    """Stands behind an upright bass and plays four to the bar from `first_note` on."""
    ink = INK
    wood, line = shade(lo, .40), mix(lo, hi, .5)
    under = room.ellipse(at=(-46, FLOOR - 1), rx=25, ry=2.8, fill=alpha(shade(lo, .22), .85))   # where the foot meets the floor
    if still is None:
        keys = [(0, 1)]
        for b in sorted(STAMPS + THUMPS):
            keys += [(b - 8, .82), (b - 5, .66), (b, 1.32), (b + 2, 1.08), (b + 4, 1)]
        under.scale_x.hold(keys, fill="freeze")
    p = Puppet(room, "bassist")
    hush = lambda f: CUT["crash"] + 1 <= f < CLICKS[0] + 6          # the crash downstairs: she stops, and listens
    playing = lambda f: f >= first_note and not hush(f)
    thumps = [(b, 1.0) for b in STAMPS] + [(b, 1.25) for b in THUMPS] + \
             [(b, .5) for b in range(CUT["floor"], CUT["crash"], BEAT) if b not in THUMPS]
    landed = {b: amp for b, amp in thumps}
    heel = lambda f: stamp_of(f, thumps)
    land = lambda f: max([amp * max(0, 1 - (f - b) / 7) ** 2 for b, amp in thumps if 0 <= f - b < 7] or [0.0])
    sway = lambda f: 4.0 * math.sin((f - first_note) / (2 * BAR) * TAU)
    dip = lambda f: 6.0 * pulse(f, phase=first_note, attack=2, release=11) if playing(f) else 0.0
    spin = lambda f: f - SPIN                              # frames into the flourish

    # the far leg and the body go down first, the bass in front of them, the arms over the bass
    hips = p.piece("hips", at=Chan((-40.0, 44.0)))
    wind = lambda f: max(0, 1 - abs(spin(f) + 2) / 4)      # down before it
    hips.at.add(lambda f: (2.6 * sway(f) + 2 * heel(f), dip(f) - 3.0 * heel(f) + 6 * land(f) + 5 * wind(f)
                           - (3 if 1 <= spin(f) < 9 else 0)))
    p.limb("legL", "hips", (9, 6), 50, 49, -1, lambda f: (0, FLOOR - 7), tip=True)
    def ankle(f):                                       # the ball of the foot stays where it is; the heel goes up round it
        a = math.radians(27 * heel(f))
        return (-40 - 18 * math.cos(a) + 7 * math.sin(a), FLOOR - 18 * math.sin(a) - 7 * math.cos(a))
    p.limb("legR", "hips", (-7, 6), 50, 49, -1, ankle, tip=True)
    for side in ("legL", "legR"):
        taper(p[side + "1"].g, 50, 10.5, 8.5, ink); taper(p[side + "2"].g, 49, 8.5, 6, ink)
        p[side + "1"].g.circle(at=(0, 50), r=8.6, fill=ink)                              # a knee, not a kink
    shoe(p["legL3"].g, ink)
    shoe(p["legR3"].g, ink)
    hips.g.path("M-15 -8 L15 -8 C18 0 19 8 17 13 C9 18 -9 18 -17 13 C-19 8 -18 0 -15 -8 Z", fill=ink)
    chest = p.piece("chest", "hips", at=(0, -2), angle=9)
    chest.rot.add(lambda f: 1.3 * sway(f) + 1.4 * pulse(f, phase=first_note, attack=3, release=10) * playing(f)
                  - 4 * heel(f) + 5 * land(f) + 5 * wind(f) - (7 if 1 <= spin(f) < 9 else 0)
                  + (4 if 10 <= spin(f) < 13 else 0))
    chest.g.path("M-15 6 C-18 -18 -23 -38 -21 -50 C-18 -61 -6 -63 2 -63 C10 -63 19 -62 21 -52 "
                 "C22 -38 18 -18 15 6 Z", fill=ink)
    head = p.piece("head", "chest", at=(1, -60), angle=-2, spring=(2.4, .42))
    head.rot.add(lambda f: 11 * pulse(f, phase=first_note, attack=2, release=11) * playing(f) + 9 * land(f)
                 - (14 if 0 <= spin(f) < 12 else 0) + (24 if hush(f) else 0))             # she looks up at it going round, and down at the floor
    h = head.g
    profile(h, ink)
    h.polygon([(-14, -35), (19, -38), (18, -49), (-12, -47)], fill=ink)                  # pork-pie hat
    h.line((-21, -33), (27, -37)).stroke(ink, width=4.5, cap="round")
    h.line((-12.5, -39.5), (18.5, -42.5)).stroke(alpha(line, .8), width=1.7)             # its band

    bass = p.piece("bass", at=Chan((62.0, FLOOR - 2)), angle=-8.5, spring=(1.6, .5))
    bass.at.add(lambda f: (0, -5 * max(0, 1 - abs(spin(f) - 6) / 6) if 0 <= spin(f) <= 12 else 0))
    bass.rot.add(lambda f: 1.35 * sway(f) - 1.6 * pulse(f, phase=first_note, attack=2, release=7) * playing(f)
                 + 2.2 * land(f) + (6.5 if 0 <= spin(f) < 10 else 0)
                 - (3.0 * (spin(f) + 5) / 5 if -5 <= spin(f) < 0 else 0)          # she winds it back first
                 - (2.5 * (1 - (spin(f) - 10) / 4) if 10 <= spin(f) < 14 else 0))    # and it rocks when she stops it
    b = bass.g
    b.line((0, 2), (0, -10)).stroke(ink, width=3)
    turn = b.group()                                    # what goes round when she spins it
    body = ("M0 -8 C23 -8 41 -22 41 -46 C41 -60 32 -68 26 -74 C22 -78 22 -84 26 -88 C31 -94 31 -105 28 -113 "
            "C24 -123 9 -128 5 -137 L5 -143 L-5 -143 L-5 -137 C-9 -128 -24 -123 -28 -113 C-31 -105 -31 -94 -26 -88 "
            "C-22 -84 -22 -78 -26 -74 C-32 -68 -41 -60 -41 -46 C-41 -22 -23 -8 0 -8 Z")
    turn.path(body, fill=wood)
    edge = turn.path(body)                              # the lamp catches one side of it
    edge.stroke(alpha(line, .55), width=1.6, start=.03, end=.36)
    turn.polygon([(-4.4, -139), (4.4, -139), (3.3, -212), (-3.3, -212)], fill=ink)
    turn.path("M-4 -212 L4 -212 L5 -224 C5 -233 -8 -234 -9 -225 C-9 -220 -3 -220 -3 -225 L-4 -212 Z", fill=ink)
    for y in (-215, -221):
        turn.line((-9, y), (9, y - 1)).stroke(ink, width=3, cap="round")
    turn.polygon([(-5, -30), (5, -30), (3, -58), (-3, -58)], fill=ink)                  # tailpiece
    for x in (-1.7, 0, 1.7):
        turn.line((x * .7, -208), (x * 1.8, -58)).stroke(alpha(line, .7), width=.8)
    turn.line((-9, -60), (9, -60)).stroke(alpha(line, .9), width=2.2)
    for s in (-1, 1):
        turn.path(f"M{s * 14} -80 C{s * 19} -73 {s * 14} -62 {s * 19} -54").stroke(ink, width=2.6, cap="round")
    twang = turn.path("M0 -166 Q11 -116 2 -60")          # the string she has just let go of, below where it is stopped
    twang.stroke(mix(hi, "#FFFFFFFF", .55), width=2.6, cap="round")
    if still is None:
        keys = [(0, 0)]
        for beat in range(first_note, end, BEAT):
            keys += [(beat, 1), (beat + 2, .5), (beat + 4, 0)]
        twang.opacity.hold(keys, fill="freeze")
    else:
        twang.transform(opacity=0)
    # going round, it shows its side and its back: two more drawings
    side = b.group()
    side.path("M-15 -8 C-18 -40 -17 -100 -13 -134 L-4 -142 L4 -142 L13 -134 C17 -100 18 -40 15 -8 Z", fill=wood)
    side.line((-15, -20), (-14.5, -128)).stroke(alpha(line, .5), width=1.6)
    side.polygon([(15, -56), (24, -58), (24, -64), (15, -66)], fill=ink)                 # the bridge, end on
    side.polygon([(-4, -139), (4, -139), (3, -212), (-3, -212)], fill=ink)
    side.path("M-3 -212 L3 -212 L4 -222 C6 -234 -10 -236 -11 -226 C-11 -220 -4 -220 -4 -225 Z", fill=ink)
    side.line((12, -64), (2.5, -208)).stroke(alpha(line, .7), width=.9)
    back = b.group()
    back.path(body, fill=shade(wood, .82))
    back.line((0, -12), (0, -136)).stroke(alpha(ink, .5), width=1.2)
    back.polygon([(-5.4, -139), (5.4, -139), (4, -212), (-4, -212)], fill=ink)
    back.path("M-4 -212 L4 -212 L5 -224 C5 -233 -8 -234 -9 -225 C-9 -220 -3 -220 -3 -225 L-4 -212 Z", fill=ink)
    if still is None:
        # frame by frame: (front, side, back, width)
        views = [("f", .8), ("s", 1), ("b", .82), ("b", 1), ("b", .82), ("s", -1), ("f", .8), ("f", 1.06), ("f", 1)]
        for name, node in (("f", turn), ("s", side), ("b", back)):
            ghost = {("f", 1): (.3, .52), ("b", 5): (.3, -.52)}           # what the eye keeps of the drawing before
            node.opacity.hold([(0, 1 if name == "f" else 0)] + [
                (SPIN + 1 + i, 1 if v == name else ghost.get((name, i), (0, 0))[0]) for i, (v, _) in enumerate(views)],
                fill="freeze")
            node.scale_x.hold([(0, 1)] + [(SPIN + 1 + i, w if v == name else ghost[(name, i)][1])
                                          for i, (v, w) in enumerate(views) if v == name or (name, i) in ghost],
                              fill="freeze")
    else:
        side.transform(opacity=0); back.transform(opacity=0)
    string = lambda t: bass.point((-1, -211 + t * 36))  # where a finger stops the string: high on the neck
    pluck_at = lambda: bass.point((6, -84))            # and where the other hand pulls it: low, over the body

    # left hand walks the neck, a little ahead of every note
    stops = Chan(.2)
    for i in range((end - first_note) // BEAT + 2):
        bar, beat = divmod(i, 4)
        if i:
            stops.key(first_note + i * BEAT - 5, WALK[((i - 1) // 4) % 4][(i - 1) % 4], "lin")
        stops.key(first_note + i * BEAT - 1, WALK[bar % 4][beat], "io")
    def stop_at(f):                                     # while it turns she only holds it, near the top
        s_ = spin(f)
        k = max(0, min(1, (s_ + 9) / 5, (17 - s_) / 4))
        return stops.at(f) * (1 - k) + .16 * k
    p.limb("armL", "chest", (17, -51), 50, 47, +1, lambda f: string(stop_at(f)), tip=True)
    taper(p["armL1"].g, 50, 8.5, 7, ink); taper(p["armL2"].g, 47, 7, 4.6, ink)
    p["armL1"].g.circle(at=(0, 50), r=7.2, fill=ink)
    mitt(p["armL3"].g, ink, 12); p["armL3"].rot = Chan(0.0)
    p["armL3"].rot.add(lambda f: -p["armL2"].world[2] + bass.world[2] - 95)          # fingers lie across the neck

    # right hand: back a touch before the beat, through the string on it, then let go
    def pluck(f):
        x, y = pluck_at()
        if f < first_note - 6:
            return (x - 12, y + 16)
        s = spin(f)
        if -3 <= s < 14:                                # she throws the hand off the strings, and slaps it back
            if s < 1:
                k = (s + 3) / 4
                return (x - 3 + 6 * k, y + 2 + k)
            if s < 11:
                k = min(1, (s - 1) / 4)
                k = 1 - (1 - k) ** 3
                return (x + 3 - 38 * k, y + 3 - 88 * k - 5 * math.sin(min(1, (s - 1) / 10) * math.pi))
            k = min(1, (s - 11) / 2)
            return (x - 35 + 30 * k, y - 85 + 86 * k)
        t = (f - first_note) % BEAT
        if t >= BEAT - 5:                               # wind up
            k = (t - (BEAT - 5)) / 5
            return (x + 9 * k - 3 * (1 - k), y - 6 * k + 2 * (1 - k))
        if t < 2:                                       # through the string
            k = t / 2
            return (x + 9 - 27 * k, y - 6 + 13 * k)
        k = min(1, (t - 2) / 6)                         # carry on, then drift back
        k = 1 - (1 - k) ** 2
        return (x - 18 + 15 * k, y + 7 - 5 * k)        # and back on to the string, where it waits
    p.limb("armR", "chest", (-12, -50), 46, 44, +1, pluck, tip=True)
    taper(p["armR1"].g, 46, 8, 7, ink); taper(p["armR2"].g, 44, 7, 4.6, ink)
    p["armR1"].g.circle(at=(0, 46), r=7.2, fill=ink)
    mitt(p["armR3"].g, ink, 13); p["armR3"].rot = Chan(-28.0)
    p["armR3"].rot.add(lambda f: -40 * pulse(f, phase=first_note, attack=2, release=6) * playing(f)
                       - (50 if 1 <= spin(f) < 11 else 0))

    # the front foot stays down; the back one keeps time, with the toe at first and then with the whole leg
    stamping = lambda f: f >= STAMPS[0] - 10
    def lift(f):
        if not playing(f) or stamping(f):
            return 0.0
        t = (f - first_note) % BEAT
        return 26 * (0 if t < 1 else min(1, (t - 1) / 6) if t < 11 else max(0, 1 - (t - 11) / 3.2))
    p["legR3"].rot = Chan(0.0); p["legL3"].rot = Chan(0.0)
    def off_beat(f):                                    # the front foot answers, between the beats
        if not playing(f):
            return 0.0
        t = (f - first_note - 7) % BEAT
        return 15 * (min(1, t / 3) if t < 5 else max(0, 1 - (t - 5) / 2))
    p["legR3"].rot.add(lambda f: -p["legR2"].world[2] - lift(f) + 27 * heel(f))
    p["legL3"].rot.add(lambda f: -p["legL2"].world[2] - off_beat(f))
    ones = [(SPIN - 9, SPIN + 17)] + [(b - 2, b + 3) for b, amp in thumps if amp >= 1]
    ones += [(b - 1, b + 3) for b in range(first_note, end, BEAT)]     # every note lands on its own frame
    p.bake(start, end, twos=still if still is not None else True, ones=ones)
    return p


# ---------------------------------------------------------------- the picture hanger
FIRST_NOTE = CUT["bass"] - 2 * BAR      # she is already playing when the film finds her; it hears her later
THUMPS = [CUT["hang"] + 30, CUT["hang"] + 75, CUT["hang"] + 105]      # the foot upstairs, when it tells


def picture(room, hi, lo, still=None):
    """A framed print on one nail. Every thump from upstairs lets it slip; the last one drops it."""
    t1, t2, t3 = THUMPS
    fall = CUT["crash"] - 6
    nail = (-48, -98)
    wall = room.group()
    wall.circle(at=nail, r=1.8, fill=shade(lo, .3))
    g = room.group(at=nail)
    wire = g.polyline([(-17, 12), (0, 0), (17, 12)])
    wire.stroke(shade(lo, .35), width=1.1)
    slack = g.polyline([(-17, 12), (-7, 9), (6, 13), (17, 12)])
    slack.stroke(shade(lo, .35), width=1.1)
    g.rect(at=(0, 46), width=56, height=70, fill=shade(lo, .22))
    g.rect(at=(0, 46), width=46, height=60, fill=mix(hi, "#FFF6DCFF", .62))
    g.circle(at=(6, 38), r=11, fill=mix(lo, hi, .1))                      # the print: a moon over a hill
    g.circle(at=(11, 35), r=10, fill=mix(hi, "#FFF6DCFF", .62))
    g.path("M-23 76 L-23 62 C-10 50 4 66 23 56 L23 76 Z", fill=shade(lo, .5))
    target = Chan(0.0).keys([(t1 - 1, 0, "step"), (t1, 5.5, "step"), (t1 + 21, 5.5, "lin"), (t1 + 27, -1.6, "out"),
                             (t1 + 31, 0, "io"), (t2 - 1, 0, "step"), (t2, 9, "step"), (t3 - 1, 9, "step"),
                             (t3, 17, "step")])
    rows = spring_track(target.at, 0, END, 2.6, .16)
    rows = [(f, v if not (t1 + 20 <= f <= t1 + 32) else target.at(f)) for f, v in rows]   # a hand steadies it
    land = CUT["crash"]
    travel = FLOOR - 4 - (nail[1] + 81)                # until its lower edge meets the floor
    def drop(f):                                       # the nail gives: it falls as things fall, and hops once
        if f < fall:
            return 0.0
        if f <= land:
            return travel * ((f - fall) / (land - fall)) ** 2
        k = f - land
        return travel - (15 * math.sin(math.pi * k / 6) if k < 6 else 4 * math.sin(math.pi * (k - 6) / 3) if k < 9 else 0)
    loose = dict(rows)[fall]
    def tilt(f, v):
        if f < fall:
            return v
        if f <= land:
            return loose + (f - fall) * 2.2
        k, a0 = f - land, loose + (land - fall) * 2.2
        if k <= 4:                                     # off its corner and over the other way
            return a0 + (-7 - a0) * (1 - (1 - k / 4) ** 2)
        return -3 - 4 * math.exp(-(k - 4) / 2.5) * math.cos((k - 4) * 1.3)
    rows = [(f, tilt(f, v)) for f, v in rows]
    angle = {f: v for f, v in rows}
    if still is not None:
        g.transform(rotation=angle[still])
        slack.transform(opacity=0)
        return g, lambda f: (0.0, nail, 0.0)
    g.rotation.hold(stepped(rows, twos=False), fill="freeze")
    g.y.hold(stepped([(f, nail[1] + drop(f)) for f in range(0, END + 1)], twos=False), fill="freeze")
    wire.opacity.hold([(0, 1), (fall, 0)], fill="freeze")
    slack.opacity.hold([(0, 0), (fall, 1)], fill="freeze")
    for k, (dx, w) in enumerate(((-36, 15), (34, 12), (-58, 8), (55, 7))):                 # what comes up off the boards
        puff = room.ellipse(at=(nail[0] + dx, FLOOR - 7 - k % 2 * 4), rx=w, ry=w * .55, fill=mix(hi, "#FFFFFFFF", .55))
        puff.opacity.hold([(0, 0), (land, .9), (land + 2, .6), (land + 4, .3), (land + 6, 0)], fill="freeze")
        puff.x.hold([(0, nail[0] + dx), (land + 2, nail[0] + dx * 1.3), (land + 4, nail[0] + dx * 1.5)], fill="freeze")
        puff.y.hold([(0, FLOOR - 7), (land + 2, FLOOR - 13 - k * 2), (land + 4, FLOOR - 17 - k * 2)], fill="freeze")
    return g, lambda f: (angle[min(END, max(0, f))], nail, drop(f))


def hanger(room, hi, lo, still=None):
    """Hangs a picture, steps back to look, and loses patience with the ceiling."""
    ink = INK
    T, C = CUT["hang"], CUT["crash"]
    t1, t2, t3 = THUMPS
    frame, frame_at = picture(room, hi, lo, still)
    p = Puppet(room, "hanger")

    def corner(f, local=(27, 80)):                       # a corner of the frame, wherever it has swung to
        a, nail, dy = frame_at(f)
        r = math.radians(a)
        return (nail[0] + local[0] * math.cos(r) - local[1] * math.sin(r),
                nail[1] + dy + local[0] * math.sin(r) + local[1] * math.cos(r))

    X0, X1 = 17.0, 42.0                                   # at the wall, and a step back from it
    body = Chan((X0, 48.0)).keys([
        (T - 16, (X0, 48), "lin"), (T - 6, (X0, 52), "io"),                 # down off her toes
        (T + 4, (X0, 52), "lin"), (T + 8, (X0 - 3, 53), "out"),             # gather
        (T + 19, (X1, 52), "io", -.05), (t1 + 5, (X1, 52), "lin"),
        (t1 + 9, (X1 + 1, 53), "out"), (t1 + 19, (24, 52), "io"),            # step in to fix it
        (t1 + 31, (24, 52), "lin"), (t1 + 42, (X1, 52), "io"),               # and back again
        (t2 + 2, (X1, 52), "lin"), (t2 + 10, (X1 + 1, 55.5), "out"),         # the sigh
        (t2 + 16, (X1 + 2, 52.5), "io"), (C + 2, (X1 + 2, 52.5), "lin"),
        (C + 4, (X1 + 13, 42), "out3"), (C + 8, (X1 + 15, 54), "io")])     # the crash goes through her
    lean = Chan(-7.0).keys([
        (T - 16, -7, "lin"), (T - 4, -3, "io"), (T + 4, -3, "lin"), (T + 8, -8, "out"), (T + 20, 5, "io"),
        (T + 27, 3, "io"), (t1 + 5, 3, "lin"), (t1 + 9, 5, "out"), (t1 + 19, -6, "io"), (t1 + 31, -5, "lin"),
        (t1 + 43, 4, "io"), (t1 + 49, 2.5, "io"), (t2 + 2, 2.5, "lin"), (t2 + 10, -5, "io"),
        (t2 + 14, -7, "lin"), (t2 + 22, 13, "io"), (C + 2, 13, "lin"), (C + 4, 23, "out3"), (C + 8, 15, "io"), (C + 12, 15, "lin"), (C + 20, 2, "io")])
    look = Chan(8.0).keys([                              # her head: up is positive, as she faces left
        (T - 16, 8, "lin"), (T - 4, 2, "io"), (T + 8, 4, "lin"), (T + 20, -3, "io"), (T + 26, 7, "back"),
        (t1 + 2, 7, "lin"), (t1 + 5, -3, "out3"), (t1 + 19, 4, "io"), (t1 + 31, 5, "lin"), (t1 + 43, 0, "io"),
        (t1 + 46, 0, "lin"), (t1 + 49, -7, "out"), (t1 + 53, 0, "io"),       # a small nod: done
        (t2 + 2, 0, "lin"), (t2 + 5, 3, "out"), (t2 + 11, -19, "io"), (t2 + 14, -19, "lin"),
        (t2 + 22, 36, "io"), (C, 35, "lin"), (C + 2, -16, "out3"), (C + 5, -28, "io"),
        (C + 8, -32, "io"), (C + 13, -32, "lin"), (C + 21, 34, "io")])           # at the floor, and then at the ceiling
    hips = p.piece("hips", at=body)
    shaking = lambda f: t2 + 23 <= f <= C
    skirt = p.piece("skirt", "hips", at=(0, -6), spring=(1.5, .3))
    skirt.rot.add(lambda f: 1.0 * (body.at(f + 2)[0] - body.at(f - 2)[0])     # the hem trails the hips
                  - (4.0 * math.sin((f - t2 - 24.5) / 4 * TAU) if shaking(f) else 0))
    skirt.g.path("M-13 0 L13 0 C16 22 19 40 21 54 C8 58 -8 58 -21 54 C-19 40 -16 22 -13 0 Z", fill=ink)
    hem = p.piece("hem", "skirt", at=(0, 46), spring=(1.2, .22))                      # the hem arrives last
    hem.rot.add(lambda f: 1.4 * (body.at(f + 1)[0] - body.at(f - 3)[0])
                - (6.0 * math.sin((f - t2 - 26) / 4 * TAU) if shaking(f) else 0))
    hem.g.path("M-20 0 L20 0 C23 18 25 32 27 43 C12 48 -12 48 -27 43 C-25 32 -23 18 -20 0 Z", fill=ink)
    hips.g.ellipse(at=(0, 2), rx=15, ry=11, fill=ink)
    chest = p.piece("chest", "hips", at=(0, -2))
    chest.rot = lean
    chest.rot.add(lambda f: .5 * math.sin(f / 46 * TAU)
                  + (3.2 * math.sin((f - t2 - 23) / 4 * TAU) if shaking(f) else 0))       # all of her shakes it
    chest.g.path("M-13 5 C-15 -18 -19 -38 -17 -49 C-13 -60 12 -60 16 -50 C19 -38 15 -18 13 5 Z", fill=ink)
    chest.g.path("M-17 -49 C-22 -42 -22 -30 -18 -24 L-10 -40 Z", fill=ink)   # the collar of her gown
    head = p.piece("head", "chest", at=(-2, -56), spring=(3.2, .62))
    head.rot = look
    h = head.g
    profile(h, ink, flip=True)
    h.circle(at=(12, -39), r=8.5, fill=ink)                                   # her hair, pinned up
    h.path("M4 -42 C10 -46 16 -44 18 -40 L8 -34 Z", fill=ink)

    here = lambda dx, dy: (lambda f: (body.at(f)[0] + dx, body.at(f)[1] + dy))
    hang_n, hang_f = here(-9, 30), here(5, 28)
    # near hand: holds the frame, hangs, goes to her chin, fixes the frame, goes to her hip, opens out
    near = Chan((0.0, 0.0, 0.0))
    far = Chan((0.0, 0.0, 0.0))
    def reach(chan, rows):
        for f, kind, ease, *arc in rows:
            chan.key(f, kind, ease, *(arc or (0.0,)))
    spots = {
        "low": lambda f: corner(f, (28, 62)), "top": lambda f: corner(f, (28, 22)), "fix": lambda f: corner(f, (30, 78)),
        "hang_n": hang_n, "hang_f": hang_f, "chin": here(-17, -64), "hip": here(-6, -6),
        "fist": here(-25, -137), "fist2": here(-50, -78), "wind": here(10, 4), "open_n": here(-30, -22), "open_f": here(15, -27),
        "sag_n": here(-12, 34), "sag_f": here(2, 33), "front": here(-40, -30), "caught": here(-36, -108), "mouth": here(-22, -62),
        "gasp": here(-17, -60),
    }
    def follow(rows):
        """A hand that is handed from one spot to the next, easing between where each one is now."""
        frames = [r[0] for r in rows]
        def at(f):
            i = max(0, min(len(rows) - 1, sum(1 for x in frames if x <= f) - 1))
            a = spots[rows[i][1]](f)
            if i + 1 >= len(rows) or f <= frames[i]:
                return a
            b = spots[rows[i + 1][1]](f)
            f0, f1 = frames[i], frames[i + 1]
            hold = rows[i][3] if len(rows[i]) > 3 else 0            # stay put this long before moving on
            if f < f0 + hold:
                return a
            t = EASE[rows[i + 1][2]]((f - f0 - hold) / (f1 - f0 - hold))
            bow = rows[i + 1][4] if len(rows[i + 1]) > 4 else 0
            k = 4 * t * (1 - t) * bow
            dx, dy = b[0] - a[0], b[1] - a[1]
            return (a[0] + dx * t - dy * k, a[1] + dy * t + dx * k)
        return at
    near_at = follow([
        (0, "low", "lin"), (T - 12, "low", "lin"), (T + 2, "hang_n", "io", 0, -.28),
        (T + 22, "hang_n", "lin"), (T + 31, "chin", "io", 0, -.3), (t1 + 3, "chin", "lin"),
        (t1 + 9, "hang_n", "io", 0, .2), (t1 + 20, "fix", "io", 0, -.25), (t1 + 30, "fix", "lin"),
        (t1 + 40, "hip", "io", 0, .3), (t2 + 4, "hip", "lin"), (t2 + 12, "sag_n", "io", 0, .2),
        (t2 + 14, "sag_n", "lin"), (t2 + 21, "hip", "io", 0, .2), (C, "hip", "lin"),
        (C + 2, "hip", "lin"), (C + 5, "gasp", "out3", 0, -.2), (C + 13, "gasp", "lin"), (C + 20, "hip", "io", 0, .2),
        (END, "hip", "lin")])
    far_at = follow([
        (0, "top", "lin"), (T - 9, "top", "lin"), (T + 5, "hang_f", "io", 0, -.3),
        (t2 + 4, "hang_f", "lin"), (t2 + 10, "sag_f", "io"), (t2 + 14, "wind", "io"),
        (t2 + 19, "front", "io", 0, .15), (t2 + 23, "fist", "out", 0, .2)]
        + [(t2 + 25 + 2 * i, "fist2" if i % 2 == 0 else "fist", "in" if i % 2 == 0 else "out") for i in range(7)]
        + [(C + 2, "fist", "lin"), (C + 5, "mouth", "out3", 0, .2), (C + 13, "mouth", "lin"),
           (C + 21, "hang_f", "io", 0, -.2), (END, "hang_f", "lin")])        # both arms in, and then they come down slowly
    p.limb("armF", "chest", (5, -52), 45, 43, -1, far_at, tip=True)
    p.limb("armN", "chest", (-5, -51), 45, 43, -1, near_at, tip=True)
    for side in ("armF", "armN"):
        taper(p[side + "1"].g, 45, 11, 8.6, ink); taper(p[side + "2"].g, 43, 8.6, 6.4, ink)
        p[side + "1"].g.circle(at=(0, 0), r=8.6, fill=ink)                                # a shoulder
        p[side + "1"].g.circle(at=(0, 45), r=7.4, fill=ink)                               # an elbow
        mitt(p[side + "3"].g, ink, 14, 6.4)
        p[side + "3"].lag = 1
    p["armN3"].rot = Chan(10.0); p["armF3"].rot = Chan(10.0)

    # slippers under the hem: the back one goes first, the front one catches up
    def foot(first):
        off = 9 if first else -9
        c = Chan(X0 + off)
        for f0, f1, x, back in ((T + 8, T + 19, X1, True), (t1 + 9, t1 + 19, 14, False), (t1 + 31, t1 + 42, X1, True)):
            d = f1 - f0                                   # the foot on the side she is going to leads
            a = f0 if first == back else f0 + round(d * .45)
            c.key(a, c.at(a), "lin").key(a + round(d * .6), x + off, "io")
        return c
    for name, first in (("footB", True), ("footA", False)):
        c = foot(first)
        s = p.piece(name, at=Chan((0.0, 0.0)))
        hop = lambda f, c=c: -3.2 * math.sin(min(1, abs(c.at(f + 1) - c.at(f - 1)) / 3.2) * math.pi / 2)
        s.at.add(lambda f, c=c, hop=hop: (max(body.at(f)[0] - 17, min(body.at(f)[0] + 17, c.at(f))),
                                          FLOOR - 9 + hop(f)))        # never further than the hem allows
        shoe(s.g, ink, 17, flip=True)
    p.bake(0, END, twos=still if still is not None else True, ones=[(t2 + 13, C + 7)])
    return p


# ---------------------------------------------------------------- the viewer
GREEN = ("#8EDB8AFF", "#2E8B57FF")
STATIC = ("#EEF2F8FF", "#8A95A8FF")
# five clicks on the beat, and then he stops waiting for the beat
CLICKS = [CUT["crash"] + d for d in (34, 46, 58, 69, 79, 87, 94, 100, 105, 109)] + [CUT["writer"]]
CHANNELS = [(0, "BLUE")] + [(k, name) for k, name in zip(CLICKS, ("ROSE", "GREEN", "AMBER", "STATIC", "RED", "TEAL", "ROSE",
                                                                  "AMBER", "GREEN", "STATIC", "BLUE"))]


def face_right(h, ink, hair=None):
    """A head in profile, pivoting at the base of the neck."""
    profile(h, ink)
    if hair:
        h.path(hair, fill=ink)


def viewer(room, hi, lo, still=None):
    """Dozes in an armchair, is woken by the crash next door, and goes through the channels."""
    ink = INK
    T = CUT["tv"]
    soft = "#0A0914E0"
    # the set: all we see is its back, its ears and the light it throws
    beam = room.polygon([(64, 47), (64, 92), (-110, 150), (-110, -64)], fill="#FFFFFF24")
    rnd = __import__("random").Random(12)
    keys, f = [(0, .9)], 0
    while f < END:
        f += rnd.choice((2, 3, 4, 5, 7, 9, 13))
        keys.append((f, rnd.choice((.25, .5, .7, 1, 1))))
    if still is None:
        beam.opacity.hold(keys, fill="freeze")
    room.polygon([(64, 38), (100, 38), (100, 100), (64, 98)], fill=ink)
    room.line((64, 42), (64, 95)).stroke("#FFFFFFB0", width=2)
    room.polygon([(58, 100), (100, 100), (100, 108), (58, 108)], fill=ink)
    room.line((66, 108), (62, 150)).stroke(ink, width=4)
    for dx in (-26, 14):
        room.line((80, 38), (80 + dx, -8)).stroke(ink, width=1.8, cap="round")
        room.circle(at=(80 + dx, -8), r=2.6, fill=ink)
    # the armchair
    room.path("M-92 150 L-90 58 C-92 30 -86 14 -72 12 C-60 12 -56 24 -54 40 L-48 96 L-80 150 Z", fill=soft)
    room.path("M-84 96 L6 96 C12 96 14 104 12 112 L10 136 L-84 136 Z", fill=soft)
    room.path("M-70 60 C-70 52 -60 50 -50 52 L-4 58 C6 60 8 74 -2 76 L-62 76 Z", fill=soft)
    for x in (-80, 4):
        room.line((x, 136), (x - 2, 150)).stroke(ink, width=5)

    p = Puppet(room, "viewer")
    J = T + 2                                           # two frames asleep, and then the crash reaches him
    jolt = lambda f: math.exp(-(f - J) / 5.0) if f >= J else 0.0
    breath = lambda f: math.sin(f / 44 * TAU)
    sit = Chan(-17.0).keys([(J, -17, "lin"), (J + 3, 6, "out3"), (J + 8, -5, "io"), (J + 15, -4, "lin"),
                            (J + 23, -12, "io"), (CLICKS[-2] + 5, -12, "lin"), (CLICKS[-1] - 8, -16, "io"),
                            (CLICKS[-1] - 1, 4, "out3"), (CLICKS[-1] + 30, -14, "io")])
    BUMP = (6, -9, 5, -15, 8, -5, 4, -6, 4, -5)                       # what he makes of each channel

    def react(f):
        return sum(a * math.exp(-(f - k - 2) / 7.0) for k, a in zip(CLICKS, BUMP) if f >= k + 2)
    sit.add(lambda f: 3.2 * breath(f) + 1.0 * react(f))
    nod = Chan(24.0).keys([(J, 24, "lin"), (J + 3, -18, "out3"), (J + 7, -4, "io"), (J + 12, -24, "io"),
                           (J + 18, -21, "lin"), (J + 24, -2, "io"), (CLICKS[0] + 4, -2, "lin"),
                           (CLICKS[3] - 4, 10, "io"), (CLICKS[3] + 3, -6, "out"), (CLICKS[3] + 12, -4, "lin"),
                           (CLICKS[-2] + 5, 12, "io"), (CLICKS[-1] - 6, 12, "lin"), (CLICKS[-1] - 1, -5, "out3"),
                           (CLICKS[-1] + 40, 22, "io")])
    nod.add(lambda f: 1.4 * react(f) + 2.5 * math.sin(f / 37 * TAU))
    hips = p.piece("hips", at=Chan((-42.0, 86.0)))
    hips.at.add(lambda f: (0, -3.5 * jolt(f)))
    hips.g.ellipse(at=(0, 0), rx=19, ry=14, fill=ink)
    # the leg that stays down, and the one that is crossed over it
    room_leg = p.piece("legA", "hips", at=(4, 2), angle=-84)
    taper(room_leg.g, 48, 12, 9, ink)
    shin = p.piece("shinA", "legA", at=(0, 48), angle=78)
    taper(shin.g, 50, 9, 6, ink)
    footA = p.piece("footA", "shinA", at=(0, 50), angle=6)
    shoe(footA.g, ink, 22)
    kick = lambda f: sum(math.exp(-(f - k) / 4.0) for k in CLICKS if f >= k)
    awake = lambda f: min(1, max(0, (f - J - 20) / 10))
    bob = lambda f: 5.5 * math.sin(f / 30 * TAU) - 16 * jolt(f) - 5 * kick(f)
    p.limb("legB", "hips", (2, -2), 47, 42, -1, lambda f: (36, 92 + bob(f)), tip=True)
    taper(p["legB1"].g, 47, 12, 9, ink); taper(p["legB2"].g, 42, 9, 6, ink)
    shoe(p["legB3"].g, ink, 22)
    p["legB3"].spring = (2.2, .3)
    p["legB3"].rot = Chan(-58.0)
    p["legB3"].rot.add(lambda f: 9 * math.sin((f - 5) / 30 * TAU) - 38 * jolt(f)
                       + 13 * awake(f) * math.sin(f / 8 * TAU))            # a foot that has had enough

    chest = p.piece("chest", "hips", at=(0, -4))
    chest.rot = sit
    chest.g.path("M-16 8 C-21 -10 -23 -36 -19 -48 C-15 -58 9 -58 14 -48 C19 -36 25 -12 21 8 Z", fill=ink)
    head = p.piece("head", "chest", at=(0, -56), spring=(2.8, .5))
    head.rot = nod
    face_right(head.g, ink, "M-12 -28 C-16 -34 -10 -44 0 -45 L-4 -38 Z")

    rest, aim, point = (0.0, 61.0), (20.0, 41.0), (31.0, 35.0)
    hand = Chan(rest)
    hand.key(J, rest, "lin").key(J + 3, (6, 44), "out3").key(J + 10, rest, "io")      # he nearly drops it
    hand.key(CLICKS[0] - 13, rest, "lin").key(CLICKS[0] - 8, (-7, 67), "io")
    hand.key(CLICKS[0] - 2, (aim[0] + 5, aim[1] - 4), "io", -.2).key(CLICKS[0] + 3, aim, "io")
    for k in CLICKS[1:-1]:
        hand.key(k - 3, (aim[0] - 3, aim[1] + 1), "io").key(k, (aim[0] + 2, aim[1] - 1), "out3").key(k + 4, aim, "io")
    hand.key(CLICKS[3] + 6, (aim[0] - 2, aim[1]), "io").key(CLICKS[3] + 7, (aim[0] + 2, aim[1] - 1), "out3")
    hand.key(CLICKS[-1] - 7, (aim[0] - 6, aim[1] + 4), "io").key(CLICKS[-1] - 1, point, "out3")
    hand.key(CLICKS[-1] + 20, point, "lin").key(CLICKS[-1] + 34, rest, "io", .2)
    p.limb("armN", "chest", (2, -46), 42, 40, +1, hand.at, tip=True)
    taper(p["armN1"].g, 42, 9, 7, ink); taper(p["armN2"].g, 40, 7, 5.4, ink)
    remote = p["armN3"]
    mitt(remote.g, ink, 10, 5.4)
    remote.g.rect(at=(0, 12), width=6, height=22, radius=1.5, fill=ink)
    remote.rot = Chan(0.0)
    flick = lambda f: sum(-26 * max(0, 1 - abs(f - k) / 2.5) for k in CLICKS)
    remote.rot.add(lambda f: -p["armN2"].world[2] - 82 + flick(f))

    # the other hand props up his head, lets go when he jumps, and finds it again
    cheek = lambda f: head.point((10, -16))
    lap = lambda f: (-14 + 0 * f, 62.0)
    away = Chan(0.0).keys([(J, 0, "lin"), (J + 3, 1, "out3"), (CLICKS[2], 1, "lin"), (CLICKS[2] + 12, 0, "io"),
                           (CLICKS[-1] - 7, 0, "lin"), (CLICKS[-1] - 2, 1, "out3"), (CLICKS[-1] + 30, 1, "lin"),
                           (CLICKS[-1] + 44, 0, "io")])
    def far(f):
        a, b, t = cheek(f), lap(f), away.at(f)
        return (a[0] + (b[0] - a[0]) * t + 16 * jolt(f) * t, a[1] + (b[1] - a[1]) * t - 46 * jolt(f) * t)
    p.limb("armF", "chest", (6, -45), 40, 38, +1, far, tip=True)
    taper(p["armF1"].g, 40, 8.5, 6.5, ink); taper(p["armF2"].g, 38, 6.5, 5, ink)
    mitt(p["armF3"].g, ink, 10, 5)
    p.bake(0, END, twos=still if still is not None else True,
           ones=[(T, T + 12), (CLICKS[0] - 9, CLICKS[0] + 4)] + [(k - 2, k + 3) for k in CLICKS[1:]])
    return p


def thumb_insert(world, at, tint):
    """The cut is made by a thumb. An insert is a drawing of its own: a hand, a remote, a set, and nothing else."""
    import random
    from nothing import paint
    hi, lo = tint
    K = CLICKS[-1]
    rnd = random.Random(5)
    g = world.group(at=at)
    g.opacity.hold([(0, 0), (CUT["thumb"] - 1, 1), (K + 1, 0)], fill="freeze")
    dark = shade(lo, .30)
    g.rect(at=(0, 0), width=2300, height=1400, fill=dark)

    # the light of the set is cut from three papers by hand: no edge of it is ruled
    def torn(a, b, n=7, j=6.0):
        return [(a[0] + (b[0] - a[0]) * k / n + rnd.uniform(-j, j), a[1] + (b[1] - a[1]) * k / n + rnd.uniform(-j, j))
                for k in range(n + 1)]
    def wedge(top0, top1, bot1, bot0, fill):
        return g.polygon(torn(top0, top1) + torn(bot1, bot0), fill=fill)
    wedge((700, -310), (-1200, -930), (-1200, 990), (700, 310), mix(dark, hi, .2))
    wedge((700, -220), (-1200, -640), (-1200, 720), (700, 240), mix(dark, hi, .45))
    core = wedge((700, -122), (-1200, -310), (-1200, 390), (700, 165), mix(lo, hi, .8))
    core.opacity.hold([(0, 1)] + [(K - 12 + k, rnd.choice((.78, .9, 1, 1))) for k in range(12)], fill="freeze")
    for k in range(7):                                   # the lines of the picture, carried out into the room
        y0, y1 = -100 + k * 40 + rnd.uniform(-8, 8), -260 + k * 100 + rnd.uniform(-30, 30)
        g.polygon([(700, y0), (700, y0 + 7), (-1200, y1 + 34), (-1200, y1)], fill=alpha(mix(hi, "#FFFFFFFF", .6), .17))
    for sx, sy in ((-1, -1), (-1, 1)):                    # the far corners of the room are cut from a darker sheet
        g.polygon(torn((sx * 960, sy * 560), (sx * 300, sy * 560), 4) + [(sx * 960, sy * 130)], fill=shade(lo, .2))

    # the set, from behind its shoulder
    g.polygon([(714, -322), (1200, -344), (1200, 430), (714, 406)], fill=INK)
    g.polygon([(700, -300), (716, -302), (716, 394), (700, 392)], fill=mix(hi, "#FFFFFFFF", .78))
    for y in (-214, -168, -122):
        g.line((792, y), (980, y - 7)).stroke(shade(lo, .42), width=11, cap="round")
    g.line((770, -324), (566, -566)).stroke(INK, width=9, cap="round")
    g.circle(at=(566, -566), r=12, fill=INK)
    g.polygon([(660, 406), (1200, 406), (1200, 482), (648, 482)], fill=INK)

    arm = g.group(at=(-70, 150), rotation=-9)
    skin = INK
    # a jacket sleeve, coming up from the arm of the chair, and the shirt cuff that shows past the end of it
    arm.polygon([(-1700, 330), (-690, -150), (-600, 250), (-1700, 900)], fill="#161228FF")
    arm.path("M-1500 480 C-1200 330 -960 200 -720 120").stroke(alpha(hi, .1), width=5, cap="round")
    arm.polygon([(-702, -146), (-596, -108), (-556, 218), (-640, 262)], fill=mix(shade(lo, .55), "#EDE6D2FF", .5))
    arm.line((-612, -100), (-574, 214)).stroke(shade(lo, .35), width=4)
    arm.circle(at=(-628, 176), r=11, fill=shade(lo, .35))

    remote = arm.group(at=(0, 0))
    remote.rect(at=(150, 40), width=940, height=104, radius=22, fill="#1C2C38FF")
    remote.rect(at=(150, -5), width=924, height=13, radius=6, fill="#2F4658FF")              # its top face
    remote.line((230, -11), (596, -11)).stroke(alpha(hi, .55), width=4, cap="round")       # and the light along it
    remote.rect(at=(612, 40), width=16, height=96, radius=6, fill="#2F4658FF")
    nubs = []
    for k, x in enumerate((-30, 262, 366, 470)):
        nubs.append(remote.rect(at=(x, -19), width=86 if k == 0 else 48, height=18, radius=7, fill="#3D5A70FF"))
    led = remote.circle(at=(616, 40), r=10, fill="#FF5A4AFF")
    glow = remote.polygon([(626, 24), (716, -10), (716, 92), (626, 56)], fill="#FF5A4A30")   # hard, like every light here

    # the hand: the heel of it behind the remote, four fingers under and up the near side, stepped
    arm.path("M-584 -46 C-520 -52 -470 -100 -338 -106 C-262 -98 -214 -60 -204 -8 L-204 140 "
             "C-232 204 -330 244 -420 232 C-490 222 -520 168 -570 150 Z", fill=skin)
    arm.rect(at=(-56, 118), width=470, height=76, radius=20, fill=skin)
    fingers = arm.group(at=(0, 0))
    for x, w, top, bottom, turn in ((128, 122, 26, 208, -7), (10, 116, 8, 226, -2), (-106, 104, 30, 214, 4), (-204, 84, 60, 190, 10)):
        fg = fingers.group(at=(x, bottom), rotation=turn)                                 # each leans its own way from the knuckle
        h = bottom - top
        fg.path(f"M{-w / 2} 0 L{-w / 2 + 3} {-h + 38} C{-w / 2 + 4} {-h + 6} {w / 2 - 12} {-h - 4} {w / 2 - 5} {-h + 34} "
                f"L{w / 2} 0 C{w / 4} 12 {-w / 4} 12 {-w / 2} 0 Z", fill=skin)
        fg.path(f"M{-w / 2 + 16} {-h + 34} C{-w / 2 + 22} {-h + 14} {w / 2 - 26} {-h + 8} {w / 2 - 18} {-h + 30}").stroke(
            alpha(hi, .26 + .04 * (x > 0)), width=3 + (x > 60), cap="round")                # a nail catches the set
    arm.path("M186 62 C190 100 188 140 180 172").stroke(alpha(hi, .22), width=4, cap="round")

    # the thumb: a joint that bends, and a pad that goes down on the button
    thumb = arm.group(at=(-262, -52))
    thumb.ellipse(at=(-40, 44), rx=150, ry=96, fill=skin)                                 # the ball of the thumb
    thumb.polygon([(-34, -54), (128, -134), (172, -30), (30, 62)], fill=skin)             # thick where it leaves the hand
    thumb.circle(at=(150, -80), r=56, fill=skin)
    thumb.path("M-10 -70 C40 -96 84 -116 124 -134").stroke(alpha(hi, .2), width=3.5, cap="round")
    tip = thumb.group(at=(150, -80))
    tip.polygon([(-14, -46), (96, 2), (64, 82), (-40, 40)], fill=skin)                    # and narrower toward the nail
    pad = tip.group(at=(84, 46))
    pad.ellipse(at=(0, 0), rx=46, ry=42, fill=skin)
    tip.path("M30 -24 C60 -14 92 4 112 30").stroke(alpha(hi, .34), width=4, cap="round")   # the nail

    a, b, d = K - 12, K - 6, K - 3                        # resting on the button, up, and down
    up = lambda k: 1 - (1 - k) ** 3
    rows_t, rows_k, rows_y, rows_r, rows_p = [], [], [], [], []
    for f in range(a, K + 1):
        if f < a + 3:                                    # the eye gets the picture before anything moves
            lift = .0
        elif f <= b:
            lift = up((f - a - 3) / (b - a - 3))
        elif f < d:
            lift = 1.0 + .05 * (f - b)
        else:
            lift = (-.14, .03, -.07, -.05)[min(3, f - d)]     # down, off it a hair, and on it
        rows_t.append((f, -17 * lift)); rows_k.append((f, -24 * lift))
        rows_p.append((f, .72 if f == d else 1.0 if f == d + 1 else .86 if f > d else 1.0))    # the pad gives
        rows_y.append((f, 150 - 10 * max(0, lift) + (15 if f >= d else 0)))
        rows_r.append((f, -9 - 1.0 * max(0, lift) + (1.8 if f >= d else 0)))
    thumb.rotation.hold([(0, rows_t[0][1])] + rows_t, fill="freeze")
    tip.rotation.hold([(0, rows_k[0][1])] + rows_k, fill="freeze")
    pad.scale_y.hold([(0, 1.0)] + rows_p, fill="freeze")
    arm.y.hold([(0, rows_y[0][1])] + rows_y, fill="freeze")
    arm.rotation.hold([(0, rows_r[0][1])] + rows_r, fill="freeze")
    nubs[0].opacity.hold([(0, 1), (d, 0)], fill="freeze")
    fingers.y.hold([(0, 0), (d, -7), (d + 1, -3), (d + 2, -5)], fill="freeze")           # the grip tightens with it
    for node in (led, glow):
        node.opacity.hold([(0, 0), (d, 1)], fill="freeze")
    # paper under all of it
    g.rect(at=(0, 0), width=2060, height=1160, fill=paint.image("../art/paper.png"))
    return g


# ---------------------------------------------------------------- the writer
W_RIP, W_BALL, W_THROW = CUT["side"] - 1, CUT["side"] + 8, CUT["side"] + 16     # the page comes out, is a ball, is gone


def writer(room, hi, lo, still=None):
    """Types, reads it back, tears the page out, adds it to the heap and turns the lamp off."""
    ink = INK
    T = CUT["writer"]
    page = mix(hi, "#FFFAE8FF", .72)
    soft = shade(lo, .30)
    RIP, BALL, THROW, OFF_AT = W_RIP, W_BALL, W_THROW, OFF[(5, 3)]
    DONE = TYPED[1][-1] + 2

    # pages pinned to the wall, and the ones that did not make it
    rnd = __import__("random").Random(3)
    for x, y, a in ((-70, -96, -4), (-44, -100, 3), (-74, -62, 5), (-46, -64, -2), (-18, -98, 2)):
        room.rect(at=(x, y), width=20, height=27, fill=alpha(page, .55)).transform(rotation=a)
    room.polygon([(-90, 112), (-56, 112), (-60, 148), (-86, 148)], fill=soft)
    for x, y, r in ((-80, 106, 7), (-68, 104, 7.5), (-74, 96, 7), (-62, 110, 6), (-44, 143, 6.5), (-30, 144, 6)):
        room.circle(at=(x, y), r=r, fill=page)
    room.polygon([(-90, 112), (-56, 112), (-57, 118), (-89, 118)], fill=shade(lo, .22))
    # the chair, the desk, the lamp
    room.line((-40, 46), (-36, 106)).stroke(ink, width=5, cap="round")
    room.path("M-46 44 C-46 38 -36 38 -36 44 L-34 78 L-44 78 Z", fill=ink)
    room.polygon([(-40, 102), (6, 102), (6, 109), (-40, 109)], fill=ink)
    room.line((-36, 108), (-40, 150)).stroke(ink, width=4)
    room.line((2, 108), (5, 150)).stroke(ink, width=4)
    room.polygon([(8, 74), (100, 74), (100, 81), (8, 81)], fill=ink)
    room.polygon([(60, 81), (100, 81), (100, 150), (60, 150)], fill=soft)
    room.line((14, 81), (14, 150)).stroke(ink, width=4)
    room.path("M86 74 L86 60 C86 30 70 26 62 30").stroke(ink, width=2.6, cap="round")
    room.polygon([(46, 22), (70, 14), (74, 34), (56, 42)], fill=ink)
    glow = room.ellipse(at=(52, 48), rx=30, ry=20, fill=alpha(page, .5))
    glow.blur(10)
    # the typewriter: the carriage creeps left as he types and is thrown back at the bell
    room.path("M28 74 L30 60 C31 56 35 54 40 54 L72 54 C76 54 78 58 78 62 L80 74 Z", fill=ink)
    for i in range(6):
        room.line((34 + i * 7, 62), (36 + i * 7, 62)).stroke(alpha(page, .55), width=1.6, cap="round")
    creep = Chan(0.0)
    creep.keys([(T, 0, "lin"), (BELL - 2, -17, "lin"), (BELL + 3, 1.5, "out3"), (BELL + 6, 0, "io"),
                (DONE, -8, "lin")])
    car = room.group(at=(0, 0))
    car.rect(at=(56, 51), width=52, height=6, radius=3, fill=ink)
    car.line((30, 50), (24, 44)).stroke(ink, width=2, cap="round")
    sheet = car.polygon([(44, 50), (66, 50), (68, 20), (46, 22)], fill=page)
    for y in (27, 32, 37, 42):
        car.line((49, y + 1), (64, y)).stroke(alpha(shade(lo, .5), .5), width=1)
    if still is None:
        car.x.hold(stepped([(f, creep.at(f)) for f in range(0, END + 1)], twos=False), fill="freeze")
        sheet.opacity.hold([(0, 1), (RIP + 1, 0)], fill="freeze")

    p = Puppet(room, "writer")
    typing = lambda f: f < BELL - 3 or BELL + 8 <= f < DONE
    lean = Chan(9.0).keys([(DONE, 9, "lin"), (DONE + 8, 17, "io"), (RIP - 2, 17, "lin"), (RIP + 1, 20, "out"),
                           (RIP + 5, 0, "out3"), (RIP + 9, 4, "io"), (BALL - 4, 12, "io"), (THROW - 7, 14, "lin"),
                           (THROW - 3, 20, "io"), (THROW + 1, -2, "out3"), (THROW + 6, 6, "io"), (THROW + 16, 5, "lin"), (THROW + 21, 28, "in"),
                           (THROW + 25, 22, "io")])
    lean.add(lambda f: .7 * math.sin(f / 52 * TAU))
    gaze = Chan(13.0).keys([(DONE, 13, "lin"), (DONE + 8, 20, "io"), (DONE + 11, 17, "io"), (DONE + 14, 22, "io"),
                            (RIP + 1, 20, "lin"), (RIP + 5, -8, "out3"), (RIP + 10, 2, "io"), (BALL - 4, 16, "io"),
                            (THROW - 5, 18, "lin"), (THROW, 8, "out"), (THROW + 8, 12, "io"), (THROW + 17, 10, "lin"), (THROW + 23, 41, "in"),
                            (THROW + 28, 34, "io")])
    hips = p.piece("hips", at=(-18, 92))
    hips.g.ellipse(at=(0, 0), rx=18, ry=13, fill=ink)
    thigh = p.piece("thigh", "hips", at=(6, 2), angle=-88)
    taper(thigh.g, 44, 12, 9, ink)
    calf = p.piece("calf", "thigh", at=(0, 44), angle=82)
    taper(calf.g, 46, 9, 6, ink)
    heel = p.piece("heel", "calf", at=(0, 46), angle=6)
    heel.rot.add(lambda f: -14 * max(0, math.sin(f / BEAT * TAU)) if typing(f) else 0)   # his heel keeps time
    shoe(heel.g, ink, 22)
    chest = p.piece("chest", "hips", at=(0, -4))
    chest.rot = lean
    chest.g.path("M-15 8 C-19 -10 -22 -36 -18 -48 C-14 -58 9 -58 14 -49 C18 -38 20 -12 17 8 Z", fill=ink)
    head = p.piece("head", "chest", at=(1, -56), spring=(3.0, .55))
    head.rot = gaze
    face_right(head.g, ink, "M-13 -26 C-18 -36 -8 -50 6 -45 C2 -44 -2 -40 -4 -36 Z")

    hits = sorted(TYPED[0] + TYPED[1])                   # in the close shot, a finger lands for every letter on the wall

    def keys_at(side):
        home = (38.0, 58.0) if side else (50.0, 58.0)
        def at(f):
            if f >= T - 10:
                for i, hit in enumerate(hits):
                    if i % 2 == side and -1 <= f - hit < 2:
                        return (home[0] + (i % 3 - 1) * 4, home[1] + (5 if f >= hit else -4))
                return (home[0], home[1] - 1)
            if not typing(f):
                return home
            beat = (f // 2 + side * 2) % 5
            return (home[0] + (3 if beat in (1, 3) else -2), home[1] + (4 if beat in (0, 2) else 0))
        return at
    type_n, type_f = keys_at(0), keys_at(1)
    paper_top = lambda f: (56 + creep.at(f), 20.0)
    lever = lambda f: (25 + creep.at(f), 44.0)
    face = lambda f: head.point((14, -20))
    spots = {"keys": type_n, "top": paper_top, "up": lambda f: (30.0, -36.0), "chest": lambda f: (38.0, 24.0),
             "squeeze": lambda f: (38 + 7 * math.sin(f * 1.9), 24 + 5 * math.cos(f * 1.9)),
             "thru": lambda f: (20.0, -27.0), "flop": lambda f: (31.0, 66.0),
             "cock": lambda f: (42.0, 60.0), "rel": lambda f: (35.0, -10.0), "face": face,
             "lamp": lambda f: (64.0, 44.0)}
    spots_f = {"keys": type_f, "lever": lever, "chest": lambda f: (46.0, 30.0), "face": lambda f: head.point((18, -12)),
               "squeeze": lambda f: (46 - 7 * math.sin(f * 1.9), 30 - 5 * math.cos(f * 1.9)), "desk": lambda f: (36.0, 66.0)}

    def follow(table, rows):
        frames = [r[0] for r in rows]
        def at(f):
            i = max(0, min(len(rows) - 1, sum(1 for x in frames if x <= f) - 1))
            a = table[rows[i][1]](f)
            if i + 1 >= len(rows) or f <= frames[i]:
                return a
            b = table[rows[i + 1][1]](f)
            t = EASE[rows[i + 1][2]]((f - frames[i]) / (frames[i + 1] - frames[i]))
            bow = rows[i + 1][3] if len(rows[i + 1]) > 3 else 0
            k = 4 * t * (1 - t) * bow
            dx, dy = b[0] - a[0], b[1] - a[1]
            return (a[0] + dx * t - dy * k, a[1] + dy * t + dx * k)
        return at
    near = follow(spots, [
        (0, "keys", "lin"), (DONE + 2, "keys", "lin"), (RIP - 6, "keys", "lin"), (RIP, "top", "io", -.2),
        (RIP + 1, "top", "lin"), (RIP + 5, "up", "out3", .12), (BALL - 8, "chest", "io", .3),
        (BALL - 7, "squeeze", "lin"), (THROW - 7, "squeeze", "lin"), (THROW - 3, "cock", "io"),
        (THROW, "rel", "in", .1), (THROW + 3, "thru", "out", .1), (THROW + 12, "flop", "io", -.3),
        (THROW + 18, "flop", "lin"), (END, "flop", "lin")])
    far = follow(spots_f, [
        (0, "keys", "lin"), (BELL - 5, "keys", "lin"), (BELL - 1, "lever", "io", .3), (BELL + 3, "lever", "lin"),
        (BELL + 8, "keys", "io", -.3), (DONE + 2, "keys", "lin"), (RIP + 4, "desk", "io"),
        (BALL - 8, "chest", "io", .3), (BALL - 7, "squeeze", "lin"), (THROW - 7, "squeeze", "lin"),
        (THROW - 2, "desk", "io"), (END, "desk", "lin")])
    p.limb("armF", "chest", (6, -46), 40, 38, +1, far, tip=True)
    taper(p["armF1"].g, 40, 8.5, 6.5, ink); taper(p["armF2"].g, 38, 6.5, 5, ink)
    mitt(p["armF3"].g, ink, 10, 5); p["armF3"].rot = Chan(-30.0)
    p.limb("armN", "chest", (-2, -47), 42, 40, +1, near, tip=True)
    taper(p["armN1"].g, 42, 9, 7, ink); taper(p["armN2"].g, 40, 7, 5.4, ink)
    mitt(p["armN3"].g, ink, 10, 5.2); p["armN3"].rot = Chan(-30.0)

    # the page in his hand, and the ball it becomes
    held = p.piece("page", "armN3", at=(0, 6), spring=(2.4, .35))
    held.rot = Chan(0.0)
    held.rot.add(lambda f: -p["armN3"].world[2] + 12)
    sheet2 = held.g.polygon([(-11, 2), (11, 2), (13, 32), (-9, 30)], fill=page)
    wad1 = held.g.polygon([(-12, 2), (-3, -3), (7, 1), (15, 9), (9, 16), (13, 25), (2, 23), (-6, 29), (-9, 18), (-15, 13)],
                          fill=page)
    wad2 = held.g.polygon([(-9, 3), (-1, -1), (8, 3), (11, 11), (6, 19), (-4, 20), (-10, 13)], fill=page)
    release = THROW
    G = 2.0                                             # the room is about two and a half metres high
    flight = {}

    def legs():
        """The ball's flight, worked out once: up over his head, off the heap, on to the floor, and a roll."""
        x, y = near(release)
        x, y = x + 2, y + 7
        out, f = {}, release
        for vy, vx_to, floor in ((-15.5, -73.0, 100.0), (-10.5, None, 143.0), (-5.0, None, 143.0)):
            t_end = (-vy + math.sqrt(vy * vy + 2 * G * (floor - y))) / G
            vx = (vx_to - x) / t_end if vx_to is not None else (2.5 if floor == 143.0 and vy < -6 else 1.5)
            n_ = int(t_end)
            for t in range(1, n_ + 1):
                out[f + t] = (x + vx * t, y + vy * t + .5 * G * t * t)
            x, y, f = x + vx * t_end, floor, f + n_
            out[f] = (x, floor)
        for t in range(1, 9):
            out[f + t] = (x + 7 * (1 - (1 - t / 8) ** 2), 143.0)
        out["end"] = (f + 8, out[f + 8])
        return out

    def ball_at(f):
        if f <= release:
            x, y = near(f)
            return (x + 2, y + 7)
        if not flight:
            flight.update(legs())
        last, where = flight["end"]
        return flight[f] if f <= last else where
    ball = p.piece("ball", at=Chan((0.0, 0.0)))
    ball.at.add(ball_at)
    ball.rot.add(lambda f: 0 if f <= release else min(f - release, 48) * -19)
    ball.g.polygon([(-7, -3), (-2, -7.5), (5, -6), (7.5, 0), (4, 6.5), (-3, 7), (-7.5, 3)], fill=page)
    ball.g.polyline([(-4, -2), (1, 1), (5, -2)]).stroke(alpha(shade(lo, .6), .5), width=1)
    if still is None:
        sheet2.opacity.hold([(0, 0), (RIP + 1, 1), (BALL - 6, 0)], fill="freeze")
        for part, a, b in ((wad1, BALL - 6, BALL - 3), (wad2, BALL - 3, BALL)):   # it does not become a ball at once
            part.opacity.hold([(0, 0), (a, 1), (b, 0)], fill="freeze")
        ball.g.opacity.hold([(0, 0), (BALL, 1)], fill="freeze")
    else:
        sheet2.transform(opacity=0); ball.g.transform(opacity=0); wad1.transform(opacity=0); wad2.transform(opacity=0)
    p.bake(0, END, twos=still if still is not None else True, ones=[(RIP, RIP + 6), (THROW - 4, THROW + 52)])
    return p


# ---------------------------------------------------------------- the last one awake
def director(room, hi, lo, still=None):
    """Stands at the top window with a cup all night, then pulls the blind."""
    ink = INK
    PULL = CUT["last"] - 13
    p = Puppet(room, "director")
    shift = lambda f: 2.2 * math.sin(f / 170 * TAU)
    hips = p.piece("hips", at=Chan((2.0, 62.0)))
    hips.at.add(lambda f: (shift(f), 0))
    hips.g.path("M-14 92 L-16 0 C-15 -9 14 -9 16 0 L13 92 Z", fill=ink)
    chest = p.piece("chest", "hips", at=(0, -2))
    chest.rot.add(lambda f: -.8 * shift(f) + .5 * math.sin(f / 50 * TAU))
    chest.g.path("M-15 8 C-19 -10 -22 -36 -18 -48 C-14 -58 9 -58 14 -49 C18 -38 20 -12 17 8 Z", fill=ink)
    chest.rot.add(lambda f: 4.0)                          # a man who has been standing there a while
    head = p.piece("head", "chest", at=(1, -56), spring=(2.4, .6))
    head.rot = Chan(0.0)
    head.rot.add(lambda f: 2.5 * math.sin(f / 130 * TAU + 1))
    profile(head.g, ink)
    head.g.path("M-13 -26 C-18 -36 -8 -50 6 -45 C2 -44 -2 -40 -4 -36 Z", fill=ink)
    sips = [300, 520, 760, CUT["title"] + 25, CUT["inside"] - 27]
    REST, LIP = (32.0, 46.0), (25.0, -9.0)                # the cup at his belt, and at his mouth
    cup = Chan(REST)
    for s in sips:
        cup.key(s, REST, "lin").key(s + 12, LIP, "io", -.2).key(s + 24, LIP, "lin").key(s + 38, REST, "io", .2)
    cup.key(PULL - 9, REST, "lin").key(PULL - 2, (28, 52), "io")
    for s in sips:                                        # the head tips back to meet it
        head.rot.key(s + 8, 0, "lin").key(s + 14, -6, "io").key(s + 24, -6, "lin").key(s + 32, 0, "io")
    head.rot.key(PULL - 8, 0, "lin").key(PULL - 2, -7, "io").key(PULL + 8, 4, "io")
    p.limb("armR", "chest", (5, -46), 40, 38, +1, cup.at, tip=True)
    taper(p["armR1"].g, 40, 8, 6.5, ink); taper(p["armR2"].g, 38, 6.5, 5, ink)
    p["armR3"].rot = Chan(0.0); p["armR3"].rot.add(lambda f: -p["armR2"].world[2])
    p["armR3"].g.rect(at=(0, 2), width=13, height=14, radius=2, fill=ink)
    p["armR3"].g.path("M6 -2 C13 -2 13 8 6 8").stroke(ink, width=2.4)
    UP, DOWN = -52.0, 78.0
    cord = Chan((6.0, 70.0)).keys([(PULL - 10, (6, 70), "lin"), (PULL - 3, (44, UP), "io", -.2),
                                    (PULL, (44, UP - 3), "lin"), (PULL + 11, (42, DOWN + 3), "in"), (PULL + 13, (42, DOWN - 3), "out"),
                                    (PULL + 16, (41, DOWN), "io")])
    p.limb("armL", "chest", (-3, -47), 40, 38, +1, cord.at, tip=True)
    taper(p["armL1"].g, 40, 8, 6.5, ink); taper(p["armL2"].g, 38, 6.5, 5, ink)
    mitt(p["armL3"].g, ink, 10, 5)
    p.bake(0, END, twos=still if still is not None else True)
    # the blind comes down with his hand
    blind = room.group(at=(0, -WIN_H - 10))
    blind.rect(at=(0, 0), width=WIN_W + 20, height=WIN_H, fill=shade(lo, .5))
    for i in range(16):
        blind.line((-110, -WIN_H / 2 + 10 + i * 19), (110, -WIN_H / 2 + 10 + i * 19)).stroke(shade(lo, .3), width=3)
    if still is None:
        rows = [(f, -WIN_H - 10 + (max(0, min(1, (cord.at(f)[1] - UP) / (DOWN - UP))) * (WIN_H + 12) if f >= PULL else 0))
                for f in range(0, END + 1)]
        blind.y.hold(stepped(rows, twos=False), fill="freeze")
    return p


# ---------------------------------------------------------------- rooms without a puppet
def sway(prop, amount, period, phase=0.0, base=0.0, end=END):
    """A slow to-and-fro on twos: enough to say that a room is lived in."""
    rows = [(f, base + amount * math.sin(f / period * TAU + phase)) for f in range(0, end + 1)]
    prop.hold(stepped(rows), fill="freeze")


def room_clock(room, hi, lo, rnd, still):
    ink = shade(lo, .22)
    room.rect(at=(0, 140), width=220, height=24, fill=shade(lo, .5))
    room.rect(at=(52, 30), width=62, height=220, fill=shade(lo, .7))                 # a door, ajar
    room.polygon([(21, -80), (30, -76), (30, 140), (21, 140)], fill=mix(lo, hi, .5))
    clock = room.group(at=(-40, -70))
    clock.rect(at=(0, 30), width=30, height=96, radius=3, fill=ink)
    clock.circle(at=(0, 0), r=24, fill=ink)
    clock.circle(at=(0, 0), r=18, fill=mix(hi, "#FFF3D6FF", .6))
    clock.line((0, 0), (5, -9)).stroke(ink, width=2.4, cap="round")                  # ten past three
    clock.line((0, 0), (11, 5)).stroke(ink, width=1.8, cap="round")
    bob = clock.group(at=(0, 30))
    bob.line((0, 0), (0, 34)).stroke(mix(lo, hi, .6), width=1.6)
    bob.circle(at=(0, 36), r=6, fill=mix(lo, hi, .6))
    if not still:                                                                    # one swing a beat
        bob.rotation.hold(stepped([(f, 13 * math.cos(f / (2 * BEAT) * TAU)) for f in range(END + 1)]), fill="freeze")
    room.path("M-96 150 L-96 96 C-96 78 -40 78 -38 96 L-38 150 Z", fill=ink)


def room_blinds(room, hi, lo, rnd, still):
    someone = room.group(at=(-140, 40))                                              # a shadow crosses behind the slats
    someone.path("M-30 130 C-32 30 -26 -20 0 -24 C26 -20 32 30 30 130 Z", fill=alpha(shade(lo, .2), .75))
    someone.ellipse(at=(0, -48), rx=17, ry=21, fill=alpha(shade(lo, .2), .75))
    if not still:
        a = rnd.choice((260, 420))
        keys = [(0, -150), (a, -150)] + [(a + i, -150 + 300 * i / 90) for i in range(2, 92, 2)]
        b = a + 380
        keys += [(b, 150)] + [(b + i, 150 - 185 * (1 - (1 - i / 60) ** 2)) for i in range(2, 62, 2)]
        someone.x.hold(keys, fill="freeze")
    for i in range(17):
        y = -WIN_H / 2 + 6 + i * 18 + rnd.uniform(-1, 1)
        room.rect(at=(0, y), width=WIN_W + 10, height=8, fill=shade(lo, .36)).transform(rotation=rnd.uniform(-.5, .5))
    room.line((62, -150), (62, 150)).stroke(shade(lo, .36), width=2)


def room_curtains(room, hi, lo, rnd, still):
    dark = shade(lo, .55)
    for side in (-1, 1):
        g = room.group(at=(side * 100, -155))
        k = -side
        g.path(f"M0 0 L{k * 68} 0 C{k * 60} 95 {k * 36} 195 {k * 46} 310 L0 310 Z", fill=dark)
        g.path(f"M0 0 L{k * 34} 0 C{k * 28} 105 {k * 14} 215 {k * 20} 310 L0 310 Z", fill=shade(lo, .4))
        if not still:                                                                # the window is open a hand's width
            sway(g.skew_x, 2.6, 150, phase=side * .9 + 1, base=side * .6)
    room.rect(at=(0, -146), width=220, height=14, fill=shade(lo, .32))


def room_plant(room, hi, lo, rnd, still):
    ink = shade(lo, .26)
    room.rect(at=(-50, -30), width=56, height=74, fill=shade(lo, .8))
    room.rect(at=(0, 144), width=220, height=16, fill=shade(lo, .45))
    pot = room.group(at=(36, 138))
    pot.polygon([(-26, -40), (26, -40), (19, 0), (-19, 0)], fill=ink)
    for i, (a, l) in enumerate(((-40, 118), (-15, 150), (9, 134), (33, 112), (-62, 82), (56, 78))):
        leaf = pot.group(at=(0, -40), rotation=a)
        leaf.path(f"M0 0 C-17 {-l * .4:.0f} -13 {-l * .8:.0f} 0 {-l} C13 {-l * .8:.0f} 17 {-l * .4:.0f} 0 0 Z", fill=ink)
        if not still:
            sway(leaf.rotation, 1.6 + .25 * i, 110 + 14 * i, phase=i * 1.3, base=a)


def room_reader(room, hi, lo, rnd, still):
    ink = shade(lo, .2)
    room.rect(at=(0, 140), width=220, height=24, fill=shade(lo, .5))
    room.polygon([(-70, 30), (-10, 30), (-24, -16), (-56, -16)], fill="#FFF1C4FF")   # a standard lamp
    room.rect(at=(-40, 90), width=5, height=120, fill=ink)
    moth = room.group(at=(-40, 0))                                                   # and the moth it has caught
    dot = moth.circle(at=(0, 0), r=2.4, fill=ink)
    if not still:
        rows = [(f, 34 * math.sin(f / 23 * TAU) * (1 + .3 * math.sin(f / 61 * TAU))) for f in range(END + 1)]
        dot.x.hold(stepped(rows), fill="freeze")
        dot.y.hold(stepped([(f, 4 + 22 * math.cos(f / 31 * TAU)) for f in range(END + 1)]), fill="freeze")
    room.path("M10 155 L8 74 C8 46 40 44 50 60 L58 100 L96 100 L96 155 Z", fill=ink)  # an armchair, from the side
    p = Puppet(room, "reader")
    chest = p.piece("chest", at=(52, 96), angle=14)
    chest.rot.add(lambda f: .8 * math.sin(f / 58 * TAU))
    chest.g.path("M-14 8 C-18 -10 -20 -34 -17 -46 C-13 -56 9 -56 14 -47 C18 -36 19 -12 16 8 Z", fill=INK)
    head = p.piece("head", "chest", at=(1, -54), angle=14, spring=(2.4, .6))
    face_right(head.g, INK, "M-13 -26 C-20 -30 -22 -44 -10 -50 C2 -54 12 -48 14 -42 C6 -44 -2 -40 -6 -32 Z")
    turn = lambda f: max(0, 1 - abs(((f + 40) % 132) - 8) / 8)                         # a page, every five seconds or so
    book = lambda f: (84 - 8 * turn(f), 70 - 10 * turn(f))
    p.limb("arm", "chest", (4, -44), 36, 34, +1, book, tip=True)
    taper(p["arm1"].g, 36, 8, 6.5, INK); taper(p["arm2"].g, 34, 6.5, 5, INK)
    p["arm3"].rot = Chan(0.0); p["arm3"].rot.add(lambda f: -p["arm2"].world[2] - 20 - 30 * turn(f))
    p["arm3"].g.polygon([(-3, -4), (4, -4), (10, 22), (-6, 24)], fill=mix(hi, "#FFF6E0FF", .7))
    p.bake(0, END, twos=CUT["wide"] if still else True)
    room.path("M40 104 C60 96 86 98 96 104 L96 150 L60 150 Z", fill=ink)


def room_cat(room, hi, lo, rnd, still):
    ink = INK
    room.rect(at=(0, 141), width=220, height=22, fill=shade(lo, .5))
    room.rect(at=(-44, -44), width=58, height=76, fill=shade(lo, .78))               # a mirror on the far wall
    room.rect(at=(-44, -44), width=46, height=64, fill=mix(lo, hi, .7))
    room.polygon([(30, 130), (96, 130), (96, 60), (88, 52), (38, 52), (30, 60)], fill=shade(lo, .34))   # a radiator shelf
    for i in range(6):
        room.line((40 + i * 10, 62), (40 + i * 10, 124)).stroke(shade(lo, .22), width=3)
    p = Puppet(room, "cat")
    body = p.piece("body", at=(52, 52))
    body.g.path("M-20 0 C-24 -30 -12 -50 2 -50 C16 -50 22 -30 18 0 Z", fill=ink)
    start = CUT["crash"]
    head = p.piece("head", "body", at=(2, -52), spring=(3.4, .5))
    head.rot = Chan(0.0).keys([(start - 2, 0, "lin"), (start + 2, -24, "out3"), (start + 34, -22, "lin"),
                               (start + 50, 0, "io"), (CUT["out"], 0, "lin"), (CUT["out"] + 8, 16, "io"),
                               (CUT["out"] + 70, 14, "lin"), (CUT["out"] + 90, 0, "io")])
    head.rot.add(lambda f: 3 * math.sin(f / 140 * TAU))
    head.g.circle(at=(0, -8), r=13, fill=ink)
    head.g.polygon([(-13, -12), (-12, -30), (-2, -18)], fill=ink)
    head.g.polygon([(2, -18), (11, -30), (13, -11)], fill=ink)
    prev = body
    for i in range(4):                                                               # a tail that never quite settles
        seg = p.piece(f"tail{i}", prev.name, at=((-16, -6) if i == 0 else (0, 15)), angle=(40 if i == 0 else 6),
                      lag=i * 3, spring=(1.6, .45))
        seg.rot.add(lambda f, i=i: (10 + 4 * i) * math.sin(f / 52 * TAU) * (.4 + .6 * abs(math.sin(f / 190 * TAU))))
        taper(seg.g, 15, 4.2 - i * .5, 3.7 - i * .5, ink)
        prev = seg
    p.bake(0, END, twos=CUT["wide"] if still else True)


def room_aquarium(room, hi, lo, rnd, still):
    ink = shade(lo, .2)
    room.rect(at=(0, 141), width=220, height=22, fill=shade(lo, .45))
    room.rect(at=(0, 104), width=150, height=58, fill=ink)                           # the cabinet under the tank
    tank = room.group(at=(0, 30))
    tank.rect(at=(0, 0), width=140, height=90, fill=mix(hi, "#EFFFFAFF", .55))
    tank.rect(at=(0, 39), width=140, height=12, fill=shade(lo, .7))
    for x, h in ((-48, 44), (-40, 30), (44, 52), (52, 34)):
        weed = tank.group(at=(x, 34))
        weed.path(f"M0 0 C-7 {-h * .4:.0f} 7 {-h * .7:.0f} 0 {-h}").stroke(shade(lo, .55), width=3.4, cap="round")
        if not still:
            sway(weed.skew_x, 7, 70 + abs(x), phase=x)
    for i, (y, span, period, size) in enumerate(((-20, 44, 210, 1.0), (4, 52, 290, .8), (-6, 38, 170, .62))):
        fish = tank.group(at=(0, y))
        fish.path("M-9 0 C-4 -6 5 -6 9 0 C5 6 -4 6 -9 0 Z M-9 0 L-16 -5 L-16 5 Z", fill=shade(lo, .28))
        if still:
            fish.transform(at=(span * (.4 - .5 * i), y), scale=(size, size))
            continue
        xs = [(f, span * math.sin(f / period * TAU + i * 2)) for f in range(END + 1)]
        fish.x.hold(stepped(xs), fill="freeze")
        fish.y.hold(stepped([(f, y + 3 * math.sin(f / 37 * TAU + i)) for f in range(END + 1)]), fill="freeze")
        face = [(f, size if math.cos(f / period * TAU + i * 2) >= 0 else -size) for f in range(END + 1)]
        fish.scale_x.hold(stepped(face), fill="freeze")
        fish.transform(scale=(size, size))
    tank.rect(at=(0, 0), width=140, height=90).stroke(ink, width=5)
    tank.rect(at=(0, -47), width=148, height=8, fill=ink)


def room_stub(room, hi, lo, rnd, still):
    room.rect(at=(0, 146), width=220, height=14, fill=shade(lo, .42))
    f = room.group(at=(0, 150))
    f.path("M-30 0 C-30 -120 -24 -150 0 -150 C24 -150 30 -120 30 0 Z", fill=INK)
    f.ellipse(at=(0, -176), rx=17, ry=21, fill=INK)


def room_bassist(room, hi, lo, rnd, still):
    room.rect(at=(0, 147), width=220, height=10, fill=shade(lo, .45))
    return bassist(room, hi, lo, 0, END, FIRST_NOTE, still=CUT["bass"] + 34 if still else None)


def room_hanger(room, hi, lo, rnd, still):
    room.rect(at=(0, 147), width=220, height=10, fill=shade(lo, .45))
    room.rect(at=(0, 118), width=220, height=3, fill=alpha(shade(lo, .55), .6))          # a skirting board
    return hanger(room, hi, lo, still=CUT["hang"] + 28 if still else None)


def room_viewer(room, hi, lo, rnd, still):
    room.rect(at=(0, 147), width=220, height=10, fill="#0A091499")
    return viewer(room, hi, lo, still=CUT["tv"] + 40 if still else None)


def room_writer(room, hi, lo, rnd, still):
    room.rect(at=(0, 148), width=220, height=8, fill=shade(lo, .42))
    return writer(room, hi, lo, still=CUT["writer"] + 20 if still else None)


def room_director(room, hi, lo, rnd, still):
    room.path("M-100 -160 L-60 -160 C-66 -40 -78 60 -74 160 L-100 160 Z", fill=shade(lo, .5))
    return director(room, hi, lo, still=CUT["title"] + 60 if still else None)


ROOMS = {"clock": room_clock, "blinds": room_blinds, "curtains": room_curtains, "plant": room_plant,
         "reader": room_reader, "cat": room_cat, "aquarium": room_aquarium, "bassist": room_bassist,
         "hanger": room_hanger, "viewer": room_viewer, "writer": room_writer, "director": room_director}


def stage_bassist(room, hi, lo, start, end):
    return bassist(room, hi, lo, 0, end, CUT["bass"])


def stage_hanger(room, hi, lo, start, end):
    return room_hanger(room, hi, lo, None, None)


def stage_viewer(room, hi, lo, start, end):
    return room_viewer(room, hi, lo, None, None)


def stage_writer(room, hi, lo, start, end):
    return room_writer(room, hi, lo, None, None)


def stage_director(room, hi, lo, start, end):
    return director(room, hi, lo)
