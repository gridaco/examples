"""Make the nine-second exterior cue from Steam Locomotive #2 (CC0).

Run python3 sound/across.py path-to-the-recording.mp3 with NumPy, SciPy
and FFmpeg with libopus available. Playback uses the included stereo Opus directly.
The first second overlaps the end of the ride inside the carriage.
"""

from pathlib import Path
import subprocess as sp
import sys
import numpy as np
from scipy import signal
from scipy.interpolate import PchipInterpolator

D = Path(__file__).resolve().parent
rate = 48000
src = sys.argv[1]


def decode(file, sec, length):
    buf = sp.check_output(
        [
            "ffmpeg",
            "-nostdin",
            "-v",
            "error",
            "-ss",
            str(sec),
            "-i",
            str(file),
            "-t",
            str(length),
            "-ar",
            str(rate),
            "-ac",
            "2",
            "-f",
            "f32le",
            "-",
        ]
    )
    x = np.frombuffer(buf, np.float32).reshape(-1, 2).astype(np.float64)
    assert x.shape[0] == rate * length
    return x


def smooth(x):
    u = np.clip(x, 0, 1)
    return u * u * (3.0 - 2.0 * u)


def filt(x, f, mode="lowpass", order=2):
    return signal.sosfilt(
        signal.butter(order, f, btype=mode, output="sos", fs=rate), x, axis=0
    )


# Continue the recorded carriage, down to the sample. A3 began 20 seconds
# earlier at 193.200. Pre-roll a second for the filters to settle.
# Joseph Sardin, Steam Locomotive #2, BigSoundBank 3018, CC0.
t = np.arange(rate * 9) / rate - 1
x = decode(src, 211.2, 10)
# Stay in sync for the join, then match the next two wheelsets to a quieter
# stretch of the same track before voices enter the recording.
switch = smooth((np.arange(rate * 10) / rate - 2.6) / 0.72)[:, None]
y = decode(src, 185.5, 10)
x = x * np.cos(switch * np.pi / 2) + y * np.sin(switch * np.pi / 2)
x = filt(x, 53, "highpass") * [0.89, 1.11]
mid = x.mean(1)
side = (x[:, 0] - x[:, 1]) * 0.5


# The near window closes in the first second. Across the lake, the high
# edge of wheel-on-rail falls away ahead of its low, broad resonance.
def curve(knots):
    return PchipInterpolator(*zip(*knots))(t)


distance = curve(
    [(-1, 0), (0, 0.21), (1, 0.34), (3, 0.52), (4.6, 0.74), (5.6, 1), (8, 1)]
)
pan = curve(
    [
        (-1, 0),
        (-0.36, -0.08),
        (0, -0.17),
        (1.6, 0.015),
        (3.6, 0.29),
        (5.6, 0.57),
        (8, 0.57),
    ]
)
loud = curve(
    [
        (-1, -13.1),
        (-0.61, -11.9),
        (0, -13.4),
        (1, -13.8),
        (2.42, -15.1),
        (3.5, -17.8),
        (4.65, -19.7),
        (5.6, -26.5),
        (6.9, -41),
        (8, -58),
    ]
)
gain = 10 ** (loud / 20) * smooth((t + 1) / 0.36) * smooth((7.46 - t) / 1.27)


def distant(x):
    base = filt(x, 1170)[rate:]
    far = filt(x, 440)[rate:]
    return (1 - distance) * base + distance * far


body = distant(mid)
air = distant(side) * (0.34 - 0.23 * distance)
direct = np.stack(
    [(body + air) * np.sqrt(1.0 - pan), (body - air) * np.sqrt(1.0 + pan)], axis=1
)
train = direct * gain[:, None]


# Low reflections arriving back from the far bank. The direct sound goes
# away before the last of these. No separate atmospheric recording.
def reflected(x, times):
    mono = filt(x.mean(axis=1), 790)
    reflections = np.zeros_like(x)
    for i, (ms, vol) in enumerate(times):
        n = round(ms * rate / 1000)
        reflections[n:, i % 2] += mono[:-n] * vol
    return reflections


train += reflected(
    train,
    [(132, 0.13), (157, 0.12), (250, 0.087), (286, 0.07), (411, 0.049), (376, 0.052)],
)
train *= smooth((7.42 - t) / 0.9)[:, None]
# The final E in the passenger's hand gets a soft answer.
# A soft B above middle C, the second pitch in the opening game. Keep
# the sympathetic ring of felt and strings and leave out hammer attack.
u = np.maximum(t - 3.125, 0)
p = 2 * np.pi * 440 * 2 ** (2 / 12) * u
amp = 0.0105 * smooth(u / 0.22) * np.exp(-u / 1.27) * smooth((7.58 - t) / 1.37)
ring = amp * (
    0.66 * np.sin(p) + 0.34 * np.sin(1.0013 * p) + 0.21 * np.sin(2.006 * p) * np.exp(-u)
)
answer = np.column_stack((ring * 0.97, ring * 1.03))
answer += reflected(
    answer,
    [
        (41, 0.19),
        (49, 0.19),
        (119, 0.15),
        (128, 0.13),
        (186, 0.09),
        (224, 0.08),
        (276, 0.06),
        (369, 0.05),
    ],
)
answer *= smooth((7.62 - t) / 0.58)[:, None]
coda = train + answer
assert not np.any(coda[int(8.7 * rate) :])

# Keep the timeline playable while rebuilding.
tmp = D / "across.new.opus"
sp.run(
    [
        "ffmpeg",
        "-v",
        "error",
        "-nostdin",
        "-y",
        "-f",
        "f32le",
        "-ar",
        str(rate),
        "-ac",
        "2",
        "-i",
        "pipe:0",
        "-c:a",
        "libopus",
        "-b:a",
        "80k",
        "-vbr",
        "on",
        "-fflags",
        "+bitexact",
        "-metadata",
        "title=One window across the lake",
        "-metadata",
        "comment=Steam Locomotive #2 by Joseph Sardin, BigSoundBank 3018, CC0, with original score.",
        str(tmp),
    ],
    input=coda.astype("<f4").tobytes(),
    check=True,
)
tmp.replace(D / "across.opus")
