#!/usr/bin/env python3
"""Write the placeholder score for Loose End.

Everything is synthesised here with the standard library: a soft mallet tone, a bass, a few
noises. It is a guide track, cut to the same frame numbers as the picture (120 BPM, a beat is
12 frames), so that a composer can see where the film wants its accents.

    python3 tools/sound.py            # writes sound/score-placeholder.opus (needs ffmpeg)
"""
from __future__ import annotations

import array
import math
import random
import subprocess
import sys
import wave
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SR = 32000
FPS = 24
BEAT, BAR = 12, 48
sys.path.insert(0, str(Path(__file__).resolve().parent))
from shots import LENGTH, T, film  # noqa: E402

END = LENGTH                       # the film as cut
TAIL = 1.0                                   # seconds of ring-out kept after the last frame

N = int((END / FPS + TAIL) * SR)
L = array.array("d", bytes(8 * N))
R = array.array("d", bytes(8 * N))
rnd = random.Random(11)

NOTE = {"C": 0, "D": 2, "E": 4, "F": 5, "G": 7, "A": 9, "B": 11}


def hz(name: str) -> float:
    """'A4' -> 440. A trailing # or b on the letter is allowed: 'F#3'."""
    k = NOTE[name[0]]
    rest = name[1:]
    if rest[0] in "#b":
        k += 1 if rest[0] == "#" else -1
        rest = rest[1:]
    return 440 * 2 ** ((k - 9) / 12 + int(rest) - 4)


def add(f: float, gen, pan: float = 0.0):
    """Mix a generator of samples in at source frame f (the clock of T); cues in trimmed frames are dropped."""
    g = film(int(f))
    if g is None:
        return
    i = int((g + f - int(f)) / FPS * SR)
    gl, gr = math.cos((pan + 1) * math.pi / 4), math.sin((pan + 1) * math.pi / 4)
    for v in gen:
        if i >= N:
            break
        L[i] += v * gl
        R[i] += v * gr
        i += 1


def mallet(freq: float, gain: float = .3, length: float = 1.6, bright: float = 1.0):
    """A felt mallet on wood: a fundamental, an octave, and a short out-of-tune overtone."""
    parts = ((1.0, 1.0, 3.2), (2.0, .22 * bright, 6.0), (4.07, .16 * bright, 16.0), (9.2, .05 * bright, 40.0))
    n = int(length * SR)
    for i in range(n):
        t = i / SR
        v = 0.0
        for mult, amp, decay in parts:
            v += amp * math.exp(-decay * t) * math.sin(math.tau * freq * mult * t)
        yield v * gain * min(1.0, i / 40) * min(1.0, (n - i) / 400)


def bass(freq: float, gain: float = .34, length: float = 1.1):
    n = int(length * SR)
    for i in range(n):
        t = i / SR
        v = math.sin(math.tau * freq * t) + .3 * math.exp(-5 * t) * math.sin(math.tau * 2 * freq * t)
        yield v * gain * math.exp(-2.6 * t) * min(1.0, i / 160) * min(1.0, (n - i) / 400)


def noise(length: float, gain: float, low: float = .2, high: float = 0.0, decay: float = 30.0):
    """Filtered noise: `low` is the low-pass amount (0..1, smaller is darker), `high` takes the bottom out."""
    n = int(length * SR)
    y = hp = prev = 0.0
    for i in range(n):
        x = rnd.uniform(-1, 1)
        y += low * (x - y)
        hp = high * (hp + y - prev) if high else y
        prev = y
        yield hp * gain * math.exp(-decay * i / SR) * min(1.0, i / 20)


def thump(gain: float = .5, f0: float = 95.0, f1: float = 46.0, length: float = .22):
    n = int(length * SR)
    ph = 0.0
    for i in range(n):
        u = i / n
        ph += math.tau * (f0 + (f1 - f0) * u ** .5) / SR
        yield math.sin(ph) * gain * (1 - u) ** 2 * min(1.0, i / 30)


def click(gain: float = .16, freq: float = 2300.0):
    """Two knitting needles touching."""
    n = int(.03 * SR)
    for i in range(n):
        t = i / SR
        yield (math.sin(math.tau * freq * t) + .6 * math.sin(math.tau * freq * 1.52 * t)) * gain * math.exp(-170 * t)


def chirp(gain: float = .14, f0: float = 2600.0, f1: float = 3900.0, length: float = .07):
    n = int(length * SR)
    ph = 0.0
    for i in range(n):
        u = i / n
        ph += math.tau * (f0 + (f1 - f0) * u) / SR
        yield math.sin(ph) * gain * math.sin(math.pi * u) ** 1.5


def twang(freq: float, gain: float = .34, length: float = 1.1, bend: float = .6):
    """A plucked thread: it starts sharp and falls to pitch, buzzing."""
    n = int(length * SR)
    ph = 0.0
    for i in range(n):
        t = i / SR
        f = freq * (1 + bend * math.exp(-18 * t)) * (1 + .012 * math.sin(math.tau * 9 * t))
        ph += math.tau * f / SR
        v = math.sin(ph) + .5 * math.sin(2 * ph) + .3 * math.sin(3 * ph) + .2 * math.sin(5 * ph)
        yield v * gain * math.exp(-4.5 * t) * min(1.0, i / 12) * min(1.0, (n - i) / 400)


def swell(length: float, gain: float = .1):
    """A brush drawn across paper, rising."""
    n = int(length * SR)
    y = 0.0
    for i in range(n):
        u = i / n
        y += (.05 + .3 * u) * (rnd.uniform(-1, 1) - y)
        yield y * gain * u * u * min(1.0, (n - i) / 300)


# ---------------------------------------------------------------- the tune
CHORDS = {"C": ("C2", ("C4", "E4", "G4")), "Am": ("A2", ("A3", "C4", "E4")), "F": ("F2", ("F3", "A3", "C4")),
          "G": ("G2", ("G3", "B3", "D4")), "Dm": ("D2", ("D4", "F4", "A4")), "Em": ("E2", ("E4", "G4", "B4"))}
ARP = (0, 1, 2, 1, 0, 2, 1, 2)
TUNE = {  # bar of the phrase -> (beat, note)
    0: ((0, "E5"), (1.5, "G5"), (3, "E5")),
    1: ((0, "C5"), (2, "D5"), (3, "E5")),
    2: ((0, "A4"), (1, "C5"), (2.5, "F5")),
    3: ((0, "D5"), (2, "B4"), (3, "G4")),
}


def bar(f0: int, chord: str, *, arp: float = .16, low: float = .3, tune=None, tune_gain: float = .24, beats: int = 4,
        up: int = 0, step: int = 6):
    root, notes = CHORDS[chord]
    if low:
        add(f0, bass(hz(root), low))
        if beats > 2:
            add(f0 + 2 * BEAT, bass(hz(root) * 1.5, low * .6))
    if arp:
        for i in range(beats * BEAT // step):
            nt = notes[ARP[i % 8]]
            add(f0 + i * step, mallet(hz(nt) * 2 ** up, arp * (1.15 if i % 2 == 0 else .8), 1.0), pan=(-.3, .3)[i % 2])
    for beat, nt in tune or ():
        if beat < beats:
            add(f0 + beat * BEAT, mallet(hz(nt), tune_gain, 1.8, bright=1.3), pan=.1)


def zip_(f: float, gain: float = .1, pan: float = 0.0, down: bool = True):
    """A row of knitting coming undone: a quick run of small ticks."""
    for i in range(6):
        add(f + i * .7, click(gain, (2600 - i * 180) if down else (1700 + i * 180)), pan=pan)
        add(f + i * .7, noise(.03, gain * .8, .6, .7, 90), pan=pan)


def scrape(f: float, length: float, gain: float = .2, pan: float = 0.0):
    """Chair legs dragged across a wooden floor."""
    n = int(length * SR)

    def gen():
        y = 0.0
        for i in range(n):
            u = i / n
            y += .12 * (rnd.uniform(-1, 1) - y)
            yield y * gain * (1 + .8 * math.sin(math.tau * 31 * i / SR)) * math.sin(math.pi * u) ** .6
    add(f, gen(), pan=pan)


def score():

    # the thread writes the title
    for f, nt in ((4, "E5"), (14, "G5"), (24, "C6")):
        add(f, mallet(hz(nt), .22, 2.0))
    add(30, mallet(hz("C4"), .26, 2.0))
    add(42, swell(.5, .12))                                # and is pulled on

    # he knits, and thinks of winter
    f0 = T["WANT"]
    add(f0, thump(.3))
    bar(f0, "C", arp=.15, low=.28, tune=TUNE[0])
    bar(f0 + BAR, "Am", arp=.12, low=.24, tune=TUNE[1], beats=1)
    for f in range(f0, f0 + 12, 6):
        add(f, click(.15), pan=-.4)
    for i, nt in enumerate(("E5", "G5", "C6", "E6")):      # the thought goes up
        add(f0 + 5 + i * 3, mallet(hz(nt), .13, 1.2, bright=1.6), pan=.2)
    add(f0 + 42, click(.2, 1200), pan=.2)                  # and pops
    for f in range(f0 + 44, T["BIRD"] + 34, 6):
        add(f, click(.13), pan=-.4)

    # a bird at the window
    f0 = T["BIRD"]
    bar(f0, "F", arp=.08, low=.2)
    add(f0 + 8, thump(.16, 140, 80, .08), pan=.5)
    for f in (f0 + 9, f0 + 18):
        add(f, chirp(), pan=.5)
        add(f + 3, chirp(.11, 3100, 4300), pan=.5)
    add(f0 + 16, mallet(hz("G5"), .16, .5, bright=2), pan=.4)           # she has seen it
    add(f0 + 24, noise(.08, .14, .35, .6, 40), pan=.3)
    add(f0 + 34 - 2, thump(.2, 150, 90, .08), pan=0)

    # the theft
    f0 = T["THEFT"]
    add(f0, bass(hz("A2"), .26))
    for f in (f0 + 4, f0 + 12):
        add(f, thump(.3, 150, 90, .08), pan=.3)
        add(f, click(.14, 1800), pan=.3)
    add(f0 + 16, chirp(.1, 2900, 4100), pan=.3)                         # she has seen it
    add(f0 + 24, mallet(hz("E5"), .32, .5, bright=2), pan=.1)           # the peck
    add(f0 + 24, click(.24, 2000), pan=.1)
    add(f0 + 32, twang(hz("A3"), .26, .7), pan=.1)                      # the pull
    for f in (f0 + 34, f0 + 46, f0 + 52, f0 + 57, f0 + 62):             # row after row
        zip_(f, .1, pan=-.3)
    for i, nt in enumerate(("A4", "C5", "E5", "A5")):
        add(f0 + 42 + i * 4, mallet(hz(nt), .12, .5, bright=1.5))
    for i in range(6):                                                  # wings
        add(f0 + 58 + i * 2, noise(.05, .16, .35, .6, 50), pan=.1 + i * .1)

    # across the garden with it, and what it costs him
    f0 = T["OUT"]
    for i, ch in enumerate(("C", "Am", "F")):
        add(f0 + i * BAR, thump(.26))
        bar(f0 + i * BAR, ch, arp=.17, low=.32, tune=TUNE[i], up=1 if i == 2 else 0, beats=2 if i == 2 else 4)
        for j in range(2 if i == 2 else 4):
            add(f0 + i * BAR + j * BEAT + 6, noise(.06, .07, .5, .7, 60), pan=-.2)
    for i in range(4):                                                  # wings out of the window
        add(f0 + 2 + i * 3, noise(.05, .12, .35, .6, 50), pan=-.3 + i * .2)
    for f in range(T["COST1"], T["WIRE"], 3):                           # row after row after row
        zip_(f, .1 + .01 * (f - T["COST1"]) / 3, pan=-.3)
    for f in (T["COST2"] + 2, T["COST2"] + 9):
        zip_(f, .12, pan=-.3)
    for f in range(T["COST2"], T["COST2"] + 18, 6):
        add(f, click(.14), pan=-.4)
    for i in range(5):                                                  # the birds on the wire watch her go by
        add(T["WIRE"] + 6 + i * 4, chirp(.08, 2500 + i * 120, 3600 + i * 150), pan=-.5 + i * .25)

    # the nest, wound on three beats
    f0 = T["NEST"]
    for f in (f0 + 2, f0 + 5, f0 + 9):                                  # three cold chicks
        add(f, chirp(.06, 3900, 3500, .05), pan=.1)
    for i, f in enumerate((f0 + 20, f0 + 32, f0 + 44)):
        add(f, mallet(hz(("C5", "E5", "G5")[i]), .3, 1.2, bright=1.6))
        add(f, bass(hz(("C2", "E2", "G2")[i]), .32, .5))
        for j in range(6):
            add(f - 12 + j * 2, mallet(hz(("C4", "E4", "G4", "C5", "E5", "G5")[j]) * (1, 1.25, 1.5)[i], .08, .3))
    add(f0 + 46, thump(.2, 150, 80, .1))
    add(f0 + 48, mallet(hz("C4"), .22, 2.0))
    add(f0 + 50, mallet(hz("E5"), .14, 2.0))
    for f in (f0 + 52, f0 + 55):
        add(f, chirp(.07, 3000, 3700, .06), pan=.1)

    # he finds out
    f0 = T["NOTICE"]
    for f in range(f0, f0 + 12, 6):
        add(f, click(.14), pan=-.3)
    add(f0 + 16, mallet(hz("G5"), .14, .8, bright=1.4))                 # proud of it
    add(f0 + 30, thump(.7))                                             # ...of what?
    add(f0 + 30, mallet(hz("C#4"), .3, 1.4, bright=2))
    add(f0 + 30, mallet(hz("G4"), .26, 1.4, bright=2))
    zip_(f0 + 31, .14)
    zip_(f0 + 36, .14)
    for i, nt in enumerate(("E4", "F#4", "G#4", "A#4")):                # his eyes go along the thread
        add(f0 + 42 + i * 2, mallet(hz(nt), .14, .4, bright=1.6), pan=-.2 + i * .25)
    add(f0 + 54, thump(.6))                                             # he grabs it
    add(f0 + 54, twang(hz("A2"), .4, 1.2))

    # the thread goes tight, all the way
    f0 = T["TAUT"]
    add(f0 + 2, twang(hz("E3"), .34, .8))
    for i, nt in enumerate(("G4", "A4", "C5", "D5", "E5", "G5")):       # the washing hops onto it
        add(f0 + 4 + i * 2, mallet(hz(nt), .18, .4, bright=2), pan=-.5 + i * .2)
    add(f0 + 16, twang(hz("B3"), .3, .8))                               # and the wire goes down in the middle
    for i in range(6):
        add(f0 + 18 + i * 2, chirp(.09, 3600 - i * 150, 2600 - i * 100), pan=.5 - i * .15)
    add(f0 + 28, thump(.3, 150, 80, .12))

    # the fight: four bars, more in every one of them
    f0 = T["PULL1"]
    fight = ("Am", "F", "Dm", "Em")
    for i, ch in enumerate(fight):
        b0 = f0 + i * BAR
        if b0 >= T["TREE3"] + 12:
            break
        beats = 4 if i < 3 else 1
        bar(b0, ch, arp=.13 + i * .015, low=.36, step=6 if i == 0 else 3, up=1 if i >= 2 else 0, beats=beats)
        for j in range(beats):
            add(b0 + j * BEAT, thump(.34 + i * .06))
            if i >= 1:
                add(b0 + j * BEAT + 6, noise(.06, .14, .5, .7, 50))
            if i >= 2:
                add(b0 + j * BEAT + 3, click(.1, 1600), pan=.3)
                add(b0 + j * BEAT + 9, click(.1, 1900), pan=-.3)
    for f in range(T["PULL1"] + 2, T["TREE1"], 8):                      # hand over hand
        add(f, twang(hz("A2"), .2, .4), pan=-.2)
    add(T["PULL1"] + 26, twang(hz("E4"), .3, .5, bend=-.4))             # long johns, on his head
    add(T["TREE1"] + 1, twang(hz("E4"), .3, .6))
    for f in (T["TREE1"] + 8, T["TREE1"] + 14, T["TREE1"] + 20):        # she heaves
        add(f, twang(hz("C4"), .26, .5), pan=.3)
        add(f, chirp(.12, 2900, 4100), pan=.3)
    scrape(T["SKID1"] + 1, .4, .3)
    add(T["SKID1"] + 10, thump(.4))
    scrape(T["SKID1"] + 12, .35, .24)
    for i, f in enumerate((T["TREE2"] + 4, T["TREE2"] + 8, T["TREE2"] + 12)):       # one, two, three chicks
        add(f, chirp(.11, 3300 + i * 260, 4500 + i * 260, .05), pan=.1 + i * .2)
        add(f, mallet(hz(("A5", "C6", "E6")[i]), .18, .5, bright=1.6))
    for f in (T["TREE2"] + 16, T["TREE2"] + 22):
        add(f, twang(hz("D4"), .3, .5), pan=.3)
    scrape(T["SKID2"] + 1, .7, .34)
    scrape(T["SKID2"] + 12, .3, .34)                                    # (the head of this shot is trimmed)
    add(T["SKID2"] + 19, thump(.8))                                     # into the wall
    add(T["SKID2"] + 19, noise(.12, .22, .2, .5, 40))
    add(T["FACES"], swell(1.0, .16))                                    # both ends, everything they have
    for f in range(T["FACES"], T["TREE3"], 3):
        add(f, twang(hz("A3") * (1 + (f - T["FACES"]) * .012), .12, .2, bend=.1))
    add(T["TREE3"], thump(.8))                                          # too much
    add(T["TREE3"], twang(hz("A2"), .44, 1.0, bend=-.5))
    for i, nt in enumerate(("C6", "A5", "G5", "E5", "D5", "C5", "A4", "G4")):       # the nest comes off the twigs
        add(T["TREE3"] + 3 + i * 1.5, mallet(hz(nt), .15, .4, bright=1.5), pan=-.3 + i * .08)
    add(T["TREE3"] + 14, thump(.24, 160, 90, .08))                      # the smallest, back in what is left

    # he sees
    f0 = T["TURN"]
    add(f0, bass(hz("A1") * 2, .2, .7))
    add(f0 + 10, mallet(hz("A4"), .3, 2.4, bright=1.5))                 # the look
    add(f0 + 15, click(.16, 2600), pan=.1)                              # glasses pushed up
    f1 = T["RUNT"]                                                      # what he is looking at
    add(f1 + 3, swell(.3, .08))                                         # and in, through them
    add(f1 + 10, chirp(.08, 3900, 3300, .09))                           # one small cheep, and nothing else
    add(f1 + 13, chirp(.05, 3700, 3200, .08))
    f2 = T["SOFT"]
    add(f2 + 28, click(.2, 2400), pan=-.1)                              # the scissors, out of the pocket
    add(f2 + 34, click(.26, 3400), pan=-.1)                             # tried once: snick
    add(f2 + 6, bass(hz("F2"), .24, 2.0))                               # it goes out of him
    for i, nt in enumerate(("F3", "A3", "C4", "E4", "A4")):
        add(f2 + 6 + i * 3, mallet(hz(nt), .11, 2.2))
    add(f2 + 18, mallet(hz("G4"), .12, 1.0))                            # the stub in his lap
    add(f2 + 30, mallet(hz("C5"), .16, 1.8))                            # all right, then

    # the scissors
    f0 = T["SNIP"]
    add(f0 + 9, click(.2, 3000))
    add(f0 + 13, click(.14, 2600))
    add(f0 + 17, noise(.035, 1.5, .9, .8, 110))                         # snip: two blades, then nothing
    add(f0 + 17, click(.5, 3400))
    add(f0 + 18.4, noise(.05, 1.2, .9, .8, 80))
    add(f0 + 18.4, click(.4, 2700))
    add(f0 + 19, swell(.2, .2))

    # it all comes home
    f0 = T["FREE"]
    add(f0, twang(hz("A3"), .3, .6, bend=-.5))
    for i in range(5):
        add(f0 + i * 2, noise(.05, .14, .35, .6, 50), pan=-.4 + i * .2)
    add(f0 + 10, thump(.5))
    for i in range(5):
        add(f0 + 12 + i * 2, noise(.07, .1, .25, .4, 40))
    add(f0 + 21, thump(.22, 150, 90, .08), pan=.3)                      # one sock
    bar(f0 + 12, "C", arp=.14, low=.3, tune=TUNE[0], beats=3, up=1)
    for i, f in enumerate((f0 + 24, f0 + 28, f0 + 32, f0 + 36)):        # heads, one by one
        add(f, chirp(.11, 3000 + i * 200, 4200 + i * 200, .06), pan=-.1 + i * .15)
        add(f, mallet(hz(("C5", "E5", "G5", "C6")[i]), .16, .6, bright=1.6))

    # what is left of it
    f0 = T["WAVE"]
    bar(f0, "F", arp=.12, low=.26, tune=TUNE[2], beats=3)
    add(f0 + 10, thump(.14, 140, 80, .08), pan=-.2)                     # pat
    add(f0 + 16, thump(.16, 140, 80, .08), pan=.5)                      # and she is on the sill again
    for f in (f0 + 20, f0 + 26):
        add(f, chirp(), pan=.5)
        add(f + 3, chirp(.11, 3100, 4300), pan=.5)

    # next winter
    f0 = T["CODA"]
    slow = (("C", ("E5", "G5")), ("Am", ("C5", "E5")), ("F", ("A4", "C5")))
    for i, (ch, mel) in enumerate(slow):
        b0 = f0 + i * 24 - (12 if i == 2 else 0)
        root, notes = CHORDS[ch]
        add(b0, bass(hz(root), .24, 1.6))
        for j, nt in enumerate(notes):
            add(b0 + j * 6, mallet(hz(nt) * 2, .09, 1.8))
        add(b0, mallet(hz(mel[0]) * 2, .13, 2.2, bright=.7), pan=.2)
        add(b0 + 12, mallet(hz(mel[1]) * 2, .1, 2.2, bright=.7), pan=-.2)
    add(f0 + 10, chirp(), pan=.4)
    add(f0 + 13, chirp(.11, 3100, 4300), pan=.4)
    for i, f in enumerate((f0 + 12, f0 + 15, f0 + 18)):
        add(f + 4, chirp(.09, 3300 + i * 260, 4500 + i * 260, .05), pan=.3 + i * .1)
    for i in range(5):                                                  # the smallest comes over
        add(f0 + 31 + i * 2, noise(.05, .12, .35, .6, 50), pan=.4 - i * .15)
    add(f0 + 42, thump(.14, 150, 90, .08), pan=-.3)                     # onto his hat
    add(f0 + 44, chirp(.09, 3800, 5000, .05), pan=-.3)
    add(f0 + 56, chirp(.09, 3800, 5000, .05), pan=-.3)

    # and the title once more
    f0 = T["ENDT"]
    add(f0, bass(hz("C2"), .26, 2.4))
    for f, nt in ((f0 + 2, "E5"), (f0 + 9, "G5"), (f0 + 16, "C6")):
        add(f, mallet(hz(nt), .22, 2.0))
    add(f0 + 28, thump(.16, 140, 80, .08), pan=.4)                      # she lands on the end of it
    add(f0 + 28, mallet(hz("C4"), .3, 2.4))
    add(f0 + 36, chirp(), pan=.4)
    add(f0 + 39, chirp(.11, 3100, 4300), pan=.4)


def main():
    score()
    peak = max(max(abs(v) for v in L), max(abs(v) for v in R)) or 1
    k = .89 / peak
    out = array.array("h")
    fade = int(.6 * SR)
    for i in range(N):
        g = k * min(1.0, (N - i) / fade)
        out.append(int(max(-1, min(1, L[i] * g)) * 32767))
        out.append(int(max(-1, min(1, R[i] * g)) * 32767))
    (ROOT / "sound").mkdir(exist_ok=True)
    wav = ROOT / "sound" / "score-placeholder.wav"
    with wave.open(str(wav), "wb") as w:
        w.setnchannels(2)
        w.setsampwidth(2)
        w.setframerate(SR)
        w.writeframes(out.tobytes())
    opus = wav.with_suffix(".opus")
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", str(wav), "-ar", "48000", "-c:a", "libopus", "-b:a", "128k",
                    "-fflags", "+bitexact", "-flags:a", "+bitexact", str(opus)], check=True)
    wav.unlink()
    print(f"wrote {opus.relative_to(ROOT)} (peak before normalising {peak:.2f})")


if __name__ == "__main__":
    sys.exit(main())
