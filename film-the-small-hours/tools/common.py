"""Clock, palette and small colour helpers shared by the film's tools."""

from __future__ import annotations

FPS, BEAT, BAR = 24, 15, 60          # 96 beats a minute at 24 frames a second
W, H = 1920, 1080

WALL_TOP, WALL_LOW = "#2A1825FF", "#1B0F18FF"
TRIM, TRIM_HI, TRIM_EDGE = "#311D2CFF", "#402439FF", "#613A57FF"
RECESS, DARK_GLASS, BAR_INK = "#06060EFF", "#0A0B1EFF", "#090A17FF"
IRON, IRON_RIM = "#06060FFF", "#202247FF"
INK = "#0D0A0BFF"
GOLD, GOLD_DIM = "#E9C977FF", "#A08A58FF"

AMBER = ("#F6C25AFF", "#D9822BFF")
HONEY = ("#F2D48AFF", "#C99A45FF")
RED = ("#E2463FFF", "#9E1F2BFF")
ROSE = ("#E3568CFF", "#A72A63FF")
TEAL = ("#3FBFB0FF", "#17756FFF")
BLUE = ("#6C9BE6FF", "#2C4E9EFF")
STRAW = ("#F3E6B0FF", "#CDB168FF")

WIN_W, WIN_H = 190, 300
FLOOR = WIN_H / 2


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
END = CUT["back"] + 72                     # 39 seconds
assert (CUT["title"] - CUT["bass"]) % 15 == 0
COLS, ROWS = 8, 4
COL0, PITCH_X, ROW0, PITCH_Y = 400, 380, 980, 440
ROOF = 740


def wx(c: float) -> float:
    return COL0 + c * PITCH_X


def wy(r: float) -> float:
    return ROW0 + r * PITCH_Y


# (column, floor): (colours, who lives there, where the lamp sits in the room)
LIT = {
    (2, 1): (RED, "bassist", (30, -110)),
    (2, 2): (TEAL, "hanger", (40, -120)),
    (4, 2): (BLUE, "viewer", (60, -10)),
    (5, 3): (AMBER, "writer", (40, -40)),
    (3, 0): (AMBER, "director", (0, -20)),
}
BLIND = {(3, 1), (3, 2), (5, 2), (4, 3)}      # no window here: bare wall, where a credit is painted
LAST = (3, 0)                                 # the light that outlasts the night

# five windows are lit when the film arrives. They go out in the order the film leaves them.
OFF = {(5, 3): CUT["out"] + 8, (4, 2): CUT["out"] + 18, (2, 2): CUT["out"] + 26, (2, 1): CUT["out"] + 32, LAST: CUT["last"]}

# the writer's credit is typed on the page: a keystroke for every frame here (a space is a keystroke too),
# the job first, the bell and the carriage, and then the name
TYPED = ([CUT["writer"] + d for d in (16, 18, 20, 23, 25, 27, 29, 32, 34, 36)],
         [CUT["writer"] + d for d in (44, 46, 48, 50, 53, 55, 58, 60, 62, 64, 67, 69)])
BELL = TYPED[0][-1] + 3
