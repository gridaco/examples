"""Clock, palette and small colour helpers shared by the film's tools."""

from __future__ import annotations

FPS, BEAT, BAR = 24, 15, 60          # Original drawing grid. Score cues use playback frames.
W, H = 1920, 1080

INK = "#0D0A0BFF"


def rgb(color: str) -> tuple[int, int, int]:
    return tuple(int(color[i:i + 2], 16) for i in (1, 3, 5))


def alpha(color: str, a: float) -> str:
    return color[:7] + f"{round(a * 255):02X}"


def mix(a: str, b: str, t: float) -> str:
    return "#" + "".join(f"{round(x + (y - x) * t):02X}" for x, y in zip(rgb(a), rgb(b))) + "FF"


def shade(color: str, k: float) -> str:
    return mix("#000000FF", color, k)

# ---------------------------------------------------------------- the cut
CUT = {"crane_down": 44, "push": 110, "bass": 210}
CUT["foot"] = CUT["bass"] + 60             # the close shot of her foot: four stamps
CUT["floor"] = CUT["foot"] + 60            # the wide shot of two floors, on the fifth
CUT["hang"] = CUT["floor"] - 30            # the neighbour started on her picture while we were looking at the lamp
CUT["crash"] = CUT["hang"] + 113
CUT["drop"] = CUT["crash"] - 15
CUT["tv"] = CUT["crash"] + 12
CUT["thumb"] = CUT["crash"] + 118
CUT["writer"] = CUT["thumb"] + 12
CUT["side"] = CUT["writer"] + 96
CUT["out"] = CUT["side"] + 38
CUT["title"] = CUT["out"] + 43             # on the beat
CUT["dawn"] = CUT["title"] + 40
CUT["inside"] = CUT["title"] + 90
CUT["last"] = CUT["inside"] + 45
CUT["back"] = CUT["last"] + 10
assert (CUT["title"] - CUT["bass"]) % 15 == 0


# the writer's credit is typed on the page: a keystroke for every frame here (a space is a keystroke too),
# the job first, the bell and the carriage, and then the name
TYPED = ([CUT["writer"] + d for d in (16, 18, 20, 23, 25, 27, 29, 32, 34, 36)],
         [CUT["writer"] + d for d in (44, 46, 48, 50, 53, 55, 58, 60, 62, 64, 67, 69)])


# The final two scenes keep their original performance clock.
# Only the edit moves them. The clicks and the hand stay on the same drawing.
# The last ensemble hit is at 44.99s. The hand lands on that exact frame.
TV_START = 953
CROSSING = TV_START - 810
MARQUEE = (859, 876, 892)
TV_OFFSET = TV_START - CUT["crash"]
