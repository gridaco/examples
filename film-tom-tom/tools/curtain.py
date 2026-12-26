"""The clock ledge and the last line of type.

All cues here use the split-screen drawing clock, including the hold on black.
"""

from math import pi

import last_dash
import last_grip
import lettering
import listening
import pigment
from cast import CLICKS
from common import H, W
from cutouts import place
from rat_motion import VAULT, Pose
from rig import Chan
from transitions import ease

TURN = CLICKS[9]
ACCENT = TURN + 18
BLACK = ACCENT + 38


# Catch the jump coming left from the adjoining TV. The first forepaw
# lands at x=104. Keep that contact fixed until the weight rolls forwards.
LANDING = (97, 85, 73, 63, 49, 33)
TURN_BODY = Chan(pi).keys([(10, pi), (16, 2.24), (19, 1.37), (25, 0), (32, .1), (39, 0)])
TURN_HEAD = Chan(pi).keys([(9, pi), (14, 2.15), (17, 1.44), (21, .04), (25, .26), (33, 0)])


def runner(ledge, f):
    """Catch the first click, listen across the gutter, then jump out of print."""
    t = f - CLICKS[0]
    if t < -12 or f >= CLICKS[6]:
        return
    if t < 0:
        remaining = max(0, -6-t)
        x = 97+17*remaining if remaining else LANDING[t+6]
        p = Pose(*VAULT.at(t+22))
        q = Pose(*VAULT.at(t+21.3))
        last_dash.profile(place(ledge, (x, -remaining*(14-remaining)), sx=-1), f, p, q, speed=1)
    elif t < 7:
        x = (17, 2, -3, -5, -5, -5, -5)[t]
        p = last_dash.BRAKE[t]
        if 1 <= t <= 4:
            p = p._replace(wrist=p.wrist + 5+x)
        last_dash.profile(place(ledge, (x, 0), sx=-1), f, p, p._replace(wrist=p.wrist+5, heel=p.heel-6),
                          speed=max(0, 1-t/3), fold=ease(1-abs(t-3)/3),
                          whip=ease(1-abs(t-4)/4))
    elif f < CLICKS[4]:
        up = ease((t-7)/6) * (1-ease((f-CLICKS[4]+5)/5))
        look = ease((t-17)/4) * (1-ease((t-29)/6))
        flick = ease(1-abs(f-CLICKS[3]-2)/3)
        # Pivot on the heels. Reuse the blink at 566 as the head comes around.
        listening.stand(place(ledge, (117, 0)), 552+t, up, TURN_BODY.at(t), TURN_HEAD.at(t),
                        look=up*(12-19*look), glance=(.7, .6), flick=17*flick, blue=1,
                        breath=1.8*look, take=.5*up, curl=.45*up)
    else:
        i = f - CLICKS[4] - 3
        reach = max(0, i)
        x = 117 + (0, 4, 8)[min(2, i+3)] + 22*reach
        p = Pose(*VAULT.at(i))
        if i < 0:
            p = p._replace(heel=51-x)
        last_dash.profile(place(ledge, (x, -12*reach+.72*reach**2)), f,
                          p, Pose(*VAULT.at(i-.64)), speed=1, fold=.54, curl=1-ease((i+4)/5))


# Hold the cuts on twos, then let them linger as the tape slows down.
# (first exposure relative to the brass hit, horizontal, vertical, angle)
REGISTER = (
    (-18, 1, 0, -.09), (-8, -2, 1, .12), (-6, 2, -2, -.14),
    (-4, -1, 0, .04), (-2, 1, 2, -.08), (0, -5, -4, .32),
    (2, 3, 2, -.21), (4, -1, -1, .13), (6, 2, 0, -.06),
    (9, -2, 1, .1), (12, 1, -1, -.09), (15, -1, 0, .07),
    (18, 1, 1, -.07), (22, -1, -1, .06), (26, 1, 0, -.04),
    (31, 0, 0, 0),
)


def credit(scene, f):
    """Reveal the ink behind the panels, then let the light die in the ink."""
    black = ease((f-TURN)/9)
    scene.rect(at=(W/2, H/2), width=W+8, height=H+8, fill="#000000FF").transform(opacity=black)
    if f <= TURN+9 or f >= BLACK:
        return
    strength = ease((f-TURN-9)/4) * (1-ease((f-ACCENT-19)/19))
    i, dx, dy, angle = next(row for row in reversed(REGISTER) if row[0] <= f-ACCENT)
    paper = place(scene.group(opacity=strength), (W/2+dx, H/2+dy), angle)
    width, label = lettering.line("DIRECTED BY", 31, 12, label=True)
    for j, glyph in enumerate(label):
        letter = place(paper, (glyph.x-width/2, -108.5-dy*.5))
        lettering.print_letter(letter, glyph, 31, j, "#FFAD58FF", pigment.OCHRE, .75)

    span, name = lettering.line("UNIVERSE", 200, 23, cutouts=True)
    line = place(paper, (0, -36), 0, .72, .72)
    for j, glyph in enumerate(name):
        # Keep the grain registered to the jitter of each paper letter.
        offset = (j*7 + i) % 5 - 2
        letter = place(line, (glyph.x-span/2, offset), .21 * offset)
        lettering.print_letter(letter, glyph, 200, j, "#FFE4AAFF", pigment.CREAM, .97)
        if j == len(name)-1:
            last_grip.hang(letter, f-ACCENT)
