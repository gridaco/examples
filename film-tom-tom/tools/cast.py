"""Performance cues for the band and the man by the TV, on the clock they were animated on."""

from __future__ import annotations

import math

from common import BAR, BEAT, CUT


def pulse(f, period=BEAT, attack=2.0, release=9.0, phase=0):
    """0 → 1 → 0 once a beat: up fast on the beat, down slowly after it."""
    t = (f - phase) % period
    if t < attack:
        return t / attack
    return max(0.0, 1 - (t - attack) / release) ** 2


# ---------------------------------------------------------------- the bassist
WALK = [  # one bar of the score's walking line, as places on the fingerboard (0 low … 1 high)
    (.2, .2, .6, .85), (.2, .35, .5, .65), (.05, .05, .5, .65), (.6, .4, .15, .8),
]


SPIN = CUT["bass"] + 3 * BEAT            # she lets the bass go round once, and catches it on the next beat
STAMPS = [CUT["foot"] + k for k in (6, 23, 31, 44)]       # the foot, close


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


# ---------------------------------------------------------------- the picture hanger
FIRST_NOTE = CUT["bass"] - 2 * BAR      # she is already playing when the film finds her; it hears her later
THUMPS = [CUT["hang"] + 30, CUT["hang"] + 75, CUT["hang"] + 105]      # the foot upstairs, when it tells


# five clicks on the beat, and then he stops waiting for the beat
CLICKS = [CUT["crash"] + d for d in (34, 46, 58, 69, 79, 87, 94, 100, 105, 109)] + [CUT["writer"]]
CHANNELS = [(0, "BLUE")] + [(k, name) for k, name in zip(CLICKS, ("ROSE", "GREEN", "AMBER", "STATIC", "RED", "TEAL", "ROSE",
                                                                  "AMBER", "GREEN", "STATIC", "BLUE"))]
