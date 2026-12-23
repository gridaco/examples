"""Write the placeholder score for The Small Hours.

    python tools/sound.py        # writes sound/score-placeholder.opus (needs ffmpeg)

A stand-in, synthesised with the standard library so the cut has something to sit on.
It shares the film's clock: 96 BPM, one beat every 15 frames. Replace it with a real
track cut to the same beats.
"""

from __future__ import annotations

import math
import random
import struct
import subprocess
import sys
import tempfile
import wave
from pathlib import Path

import cast
from common import BAR, BEAT, BELL, CUT, END, FPS, LIT, OFF, TYPED

ROOT = Path(__file__).resolve().parent.parent
RATE = 44100
TOTAL = int(END / FPS * RATE)
left = [0.0] * TOTAL
right = [0.0] * TOTAL
TAU = math.tau

NOTE = {name: 440 * 2 ** ((i - 57) / 12) for i, name in enumerate(
    f"{n}{o}" for o in range(0, 8) for n in ("C", "C#", "D", "Eb", "E", "F", "F#", "G", "Ab", "A", "Bb", "B"))}


def add(frame: float, samples: list[float], gain: float, pan: float = 0) -> None:
    start = int(frame / FPS * RATE)
    gl, gr = gain * (1 - pan) / 2 ** .5, gain * (1 + pan) / 2 ** .5
    for i, v in enumerate(samples[:max(0, TOTAL - start)]):
        left[start + i] += v * gl
        right[start + i] += v * gr


def bass(freq: float, dur: float = .62) -> list[float]:
    dull = dur < .6                                       # a shorter note is one heard through the floor
    out = []
    for i in range(int(dur * RATE)):
        t = i / RATE
        env = min(1, t / .008) * math.exp(-3.4 * t)
        w = TAU * freq * t
        out.append(env * (math.sin(w) + (0 if dull else .5 * math.sin(2 * w) * math.exp(-6 * t)
                                         + .2 * math.sin(3 * w) * math.exp(-12 * t))))
    return out


def keys(freq: float, dur: float = 2.6, decay: float = 1.3) -> list[float]:
    out = []
    for i in range(int(dur * RATE)):
        t = i / RATE
        env = min(1, t / .015) * math.exp(-decay * t) * min(1, (dur - t) / .1)
        trem = 1 + .12 * math.sin(TAU * 4.6 * t)
        w = TAU * freq * t
        out.append(env * trem * (math.sin(w) + .28 * math.sin(2 * w + .4) + .5 * math.sin(7 * w) * math.exp(-14 * t)))
    return out


def vibes(freq: float, dur: float = 1.9) -> list[float]:
    out = []
    for i in range(int(dur * RATE)):
        t = i / RATE
        env = min(1, t / .004) * math.exp(-2.4 * t) * min(1, (dur - t) / .1)
        trem = 1 + .2 * math.sin(TAU * 5.2 * t)
        w = TAU * freq * t
        out.append(env * trem * (math.sin(w) + .3 * math.sin(4 * w) * math.exp(-9 * t)))
    return out


def brush(rnd: random.Random, dur: float, bright: float) -> list[float]:
    out, low = [], 0.0
    for i in range(int(dur * RATE)):
        t = i / RATE
        white = rnd.uniform(-1, 1)
        low += (white - low) * bright
        out.append((white - low) * math.exp(-t / (dur * .28)) * min(1, t / .004))
    return out


def click(rnd: random.Random) -> list[float]:
    out = []
    for i in range(int(.14 * RATE)):
        t = i / RATE
        out.append(rnd.uniform(-1, 1) * math.exp(-t / .004) + .9 * math.sin(TAU * 150 * t) * math.exp(-t / .03))
    return out


def room(rnd: random.Random) -> None:
    low = 0.0
    for i in range(TOTAL):
        low += (rnd.uniform(-1, 1) - low) * .012
        t = i / RATE
        fade = min(1, t / 2, (TOTAL / RATE - t) / 2)
        left[i] += low * .22 * fade
        right[i] += low * .22 * fade * .9


def thud(freq: float = 58, dur: float = .5, knock: float = .5) -> list[float]:
    rnd = random.Random(int(freq * 10))
    out = []
    for i in range(int(dur * RATE)):
        t = i / RATE
        w = TAU * freq * t * (1 + .5 * math.exp(-t / .02))
        out.append(math.sin(w) * math.exp(-t / .11) + knock * rnd.uniform(-1, 1) * math.exp(-t / .006))
    return out


def crash(rnd: random.Random) -> list[float]:
    """A picture frame meets the floor: wood, then glass."""
    out, low = [], 0.0
    glass = [(rnd.uniform(2600, 7200), rnd.uniform(.02, .32), rnd.uniform(.05, .25)) for _ in range(22)]
    for i in range(int(1.3 * RATE)):
        t = i / RATE
        white = rnd.uniform(-1, 1)
        low += (white - low) * .25
        v = low * math.exp(-t / .05) * 1.4 + math.sin(TAU * 70 * t) * math.exp(-t / .09)
        for freq, at, ring in glass:
            if t > at:
                v += .16 * math.sin(TAU * freq * (t - at)) * math.exp(-(t - at) / ring)
        out.append(v)
    return out


def tick(rnd: random.Random, pitch: float = 1900, dur: float = .05) -> list[float]:
    return [(rnd.uniform(-1, 1) * .7 + math.sin(TAU * pitch * i / RATE)) * math.exp(-i / RATE / .006)
            for i in range(int(dur * RATE))]


def bell(freq: float = 2350, dur: float = 1.1) -> list[float]:
    return [(math.sin(TAU * freq * i / RATE) + .5 * math.sin(TAU * freq * 2.76 * i / RATE)) * math.exp(-i / RATE / .22)
            for i in range(int(dur * RATE))]


def sweep(rnd: random.Random, dur: float, lo: float, hi: float, shape: float = 1.0) -> list[float]:
    """Noise through a filter that opens or closes: a page torn out, a carriage thrown back, air going past."""
    out, low = [], 0.0
    n = int(dur * RATE)
    for i in range(n):
        t = i / n
        low += (rnd.uniform(-1, 1) - low) * (lo + (hi - lo) * t)
        out.append(low * math.sin(math.pi * t) ** shape)
    return out


def crumple(rnd: random.Random, dur: float = .55) -> list[float]:
    out, v = [], 0.0
    for i in range(int(dur * RATE)):
        if rnd.random() < .012:
            v = rnd.uniform(-1, 1)
        v *= .93
        out.append(v * math.sin(math.pi * i / (dur * RATE)))
    return out


def hum(rnd: random.Random, dur: float) -> list[float]:
    """Tubes and a transformer."""
    out = []
    for i in range(int(dur * RATE)):
        t = i / RATE
        env = min(1, t / .05, (dur - t) / .03)
        out.append(env * (math.sin(TAU * 120 * t) + .5 * math.sin(TAU * 240 * t + 1) + .25 * math.sin(TAU * 360 * t)
                          + .12 * rnd.uniform(-1, 1) * (1 + math.sin(TAU * 120 * t))))
    return out


def zap(rnd: random.Random) -> list[float]:
    out = []
    for i in range(int(.34 * RATE)):
        t = i / RATE
        gate = 1 if (t < .05 or .09 < t < .13 or t > .17) else 0
        out.append(gate * (rnd.uniform(-1, 1) * math.exp(-t / .09) + math.sin(TAU * 120 * t)
                           * (1 if math.sin(TAU * 60 * t) > 0 else -.4)) * min(1, (.34 - t) / .05))
    return out


def chirp(a: float, b: float, dur: float = .09) -> list[float]:
    n = int(dur * RATE)
    return [math.sin(TAU * (a + (b - a) * i / n) * i / RATE) * math.sin(math.pi * i / n) ** 2 for i in range(n)]


CHORDS = [("F3", "A3", "C4", "E4"), ("F3", "A3", "C4", "E4"), ("D3", "F3", "A3", "C4"), ("C#3", "G3", "Bb3", "E4")]
WALK = [("D2", "F2", "A2", "C3"), ("D2", "E2", "F2", "A2"), ("Bb1", "D2", "F2", "A2"), ("A1", "C#2", "E2", "C#2")]
RISE = ["D4", "F4", "A4", "C5", "E5", "A4", "D5", "F5", "C5", "E5", "A5", "D5", "F5"]
FALL = ["A5", "G5", "F5", "E5", "D5", "C5", "A4", "G4", "F4", "E4", "D4", "C4", "D4"]
pan_of = lambda bay: (bay[0] - 3.5) / 3.5 * .6


def main() -> None:
    rnd = random.Random(96)
    room(rnd)
    cache: dict[tuple, list[float]] = {}
    tone = lambda maker, name, *a: cache.setdefault((maker.__name__, name, a), maker(NOTE[name], *a))
    cut = CUT
    crash_at, tv, desk, out = cut["crash"], cut["tv"], cut["writer"], cut["out"]

    # the moon card, and the crane down past the roof across the street
    for k, name in enumerate(("D3", "A3", "E4", "F4")):
        add(18 + k * 1.5, tone(keys, name, 4.5, .8), .06, pan=-.3 + k * .2)
    add(cut["crane_down"] + 14, sweep(rnd, 2.2, .004, .05, 1.5), .30)
    add(cut["crane_down"], tone(bass, "D2", 2.6), .16)

    # five lit windows on the way down, a note each as the crane passes its floor
    for i, f in enumerate((96, 126, 150, 165, 180)):
        add(f, tone(vibes, RISE[i * 2]), .09, pan=-.4 + i * .2)
    for bar in range(1, cut["bass"] // BAR + 1):
        for k, name in enumerate(CHORDS[bar % 4]):
            add(bar * BAR + k * .35, tone(keys, name), .045, pan=-.25 + k * .15)

    # the bassist. Across the street she is only a thump; in her room, a band; through two floors, a thump again.
    beat = 0
    for f in range(cast.FIRST_NOTE, OFF[(2, 1)], BEAT):
        bar, step = divmod(beat, 4)
        beat += 1
        if crash_at - 2 <= f < cast.CLICKS[0]:              # everybody stops to listen
            continue
        name = WALK[bar % 4][step]
        if f == cast.SPIN:                                 # she lets the bass go round: a beat of air
            add(f + 1, sweep(rnd, .42, .03, .3, .8), .12, pan=-.1)
            add(f + 13, tick(rnd, 260, .08), .14, pan=-.1)  # and catches it
            continue
        if cut["bass"] <= f < crash_at:
            add(f, tone(bass, name), .30)
            add(f + BEAT * .66, brush(rnd, .09, .5), .035, pan=.3)
            if step % 2:
                add(f, brush(rnd, .26, .25), .05, pan=-.2)
            if step == 0:
                for k, chord in enumerate(CHORDS[bar % 4]):
                    add(f + k * .35, tone(keys, chord), .07, pan=-.25 + k * .15)
        else:
            add(f, tone(bass, name, .5), .12 if f > cut["bass"] else .09, pan=-.3)

    # her foot, close
    for f in range(cut["foot"], cut["floor"], BEAT):
        add(f, thud(110, .16, 1.0), .26, pan=-.1)
        add(f, tick(rnd, 420, .07), .12, pan=-.1)

    # down through the floor: the lens goes, the plaster cracks, the lamp below takes the last one
    add(cast.STAMPS[1] + 1, sweep(rnd, .7, .5, .05, .5), .12)
    for f in cast.STAMPS[1:]:
        add(f + 1, tick(rnd, 2600, .05), .07, pan=.1)
        add(f + 2, brush(rnd, .3, .2), .05, pan=.1)
    add(cast.STAMPS[3], tone(vibes, "A5", .5), .05, pan=.1)
    # three rooms at once: each is put down like a card
    add(crash_at + 2, thud(90, .08, .5), .14)
    for k, f in enumerate((crash_at + 6, crash_at + 10)):
        add(f, thud(150 - k * 30, .07, .4), .16, pan=-.5 + k)
        add(f, tick(rnd, 1200, .05), .08, pan=-.5 + k)

    # the foot upstairs, the picture, the floor
    for f in cast.THUMPS:
        add(f, thud(64, .4, .8), .34, pan=-.2)
        add(f + 3, tick(rnd, 700, .08), .06, pan=-.3)       # the frame knocks against the wall
    add(crash_at, crash(rnd), .50, pan=-.25)

    # the television: every click is another channel
    channel = [lambda: sweep(rnd, .55, .5, .5, .3), lambda: tone(keys, "A4", 1.2, 3.0), lambda: tone(vibes, "C5", .6),
               lambda: sweep(rnd, .6, .7, .7, .2), lambda: tone(keys, "E3", 1.2, 3.0), lambda: tone(vibes, "F4", .6)]
    for i, f in enumerate(cast.CLICKS):
        press = f - 3 if f == cast.CLICKS[-1] else f       # the last one is seen: the thumb is down before the cut
        add(press, tick(rnd, 900, .07), .20, pan=.3)
        add(press, thud(180, .08, .3), .10, pan=.3)
        if i < len(cast.CLICKS) - 1:
            add(f + 1, channel[i % len(channel)](), .07 if i % len(channel) not in (0, 3) else .05, pan=.35)

    # the writer: a key for every letter that appears on the wall
    bell_at = BELL
    for f in TYPED[0] + TYPED[1]:
        add(f, tick(rnd, rnd.uniform(1500, 2300)), .12, pan=.25)
        add(f, thud(140, .06, .2), .05, pan=.25)
    add(bell_at, bell(), .06, pan=.25)
    add(bell_at + 2, sweep(rnd, .22, .5, .08), .10, pan=.25)
    add(TYPED[1][-1] + 8, sweep(rnd, .18, .5, .08), .07, pan=.25)
    add(cast.W_RIP - 1, sweep(rnd, .2, .08, .7, .6), .26, pan=.2)      # the page comes out
    add(cast.W_BALL - 6, crumple(rnd), .22, pan=.2)
    add(cast.W_THROW - 1, sweep(rnd, .18, .02, .2), .14, pan=0)        # up over his head
    add(cast.W_THROW + 21, thud(120, .12, .6), .20, pan=.2)            # and his forehead finds the desk

    # the blind: the cord, the slats coming down, and the slats turning on the morning
    pull = cut["last"] - 13
    add(pull, sweep(rnd, .42, .3, .6, .4), .12, pan=-.3)
    for k in range(11):
        add(pull + 1 + k, tick(rnd, 1700 - k * 40, .04), .06, pan=-.1)
        add(cut["back"] + k, tick(rnd, 2200 + k * 90, .04), .07, pan=-.5 + k * .1)
    add(cut["last"] + 1, sweep(rnd, .4, .05, .4, .8), .10)

    # lights out, one note each, and the crane back up
    for i, (bay, f) in enumerate(sorted(OFF.items(), key=lambda kv: kv[1])):
        add(f, click(rnd), .16, pan=pan_of(bay))
        add(f, tone(vibes, FALL[i], 3.0 if bay == (3, 0) else 1.9), .13, pan=pan_of(bay))
    add(cut["out"], sweep(rnd, .5, .02, .25, .8), .16)                  # the lens thrown back

    # the sign
    title = cut["title"]
    for w in range(3):
        add(title + w * BEAT, zap(rnd), .15, pan=-.4 + w * .4)
    add(title + 3, hum(rnd, (END - title - 3) / FPS), .022)
    for f in (title + BEAT + 11, title + BEAT + 14, title + BEAT + 2 + 86, title + BEAT + 2 + 131,
              title + BEAT + 2 + 168, title + BEAT + 2 + 187):
        add(f, tick(rnd, 3000, .04), .05, pan=-.1)                     # the tube that has never been right
    for k, name in enumerate(("D2", "A2", "D3", "F3", "A3", "E4")):
        add(title + 3 * BEAT + k * 1.2, tone(keys, name, 7.0, .5), .085, pan=-.4 + k * .16)
    for f, a, b, pan in ((END - 102, 3400, 4300, -.5), (END - 98, 3600, 4500, -.5), (END - 72, 4100, 3300, .5),
                         (END - 54, 3500, 4400, -.3), (END - 50, 3700, 4600, -.3), (END - 26, 4200, 3400, .4),
                         (END - 12, 3400, 4400, -.6), (END - 8, 3600, 4500, -.6)):
        add(f, chirp(a, b), .035, pan=pan)                             # morning

    peak = max(max(map(abs, left)), max(map(abs, right)))
    gain = .7 / peak
    tail = int(1.2 * RATE)
    frames = bytearray()
    for i in range(TOTAL):
        fade = min(1, (TOTAL - i) / tail)
        frames += struct.pack("<hh", int(math.tanh(left[i] * gain * 1.3) * 26000 * fade),
                              int(math.tanh(right[i] * gain * 1.3) * 26000 * fade))
    out = ROOT / "sound" / "score-placeholder.opus"
    out.parent.mkdir(exist_ok=True)
    with tempfile.TemporaryDirectory() as folder:
        source = Path(folder) / "score.wav"
        with wave.open(str(source), "wb") as file:
            file.setnchannels(2)
            file.setsampwidth(2)
            file.setframerate(RATE)
            file.writeframes(bytes(frames))
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", str(source), "-c:a", "libopus", "-b:a", "128k",
                        "-fflags", "+bitexact", "-flags:a", "+bitexact", str(out)],
                       check=True)
    print(f"wrote {out.relative_to(ROOT)}")


if __name__ == "__main__":
    sys.exit(main())
