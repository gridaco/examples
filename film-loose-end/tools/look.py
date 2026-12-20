"""The look of Loose End: gouache on cream paper. Palette, painted patches and brush swathes."""

from __future__ import annotations

import random

from nothing import paint

from kit import hand, spline, washed

W, H, FPS = 1920, 1080, 24

PAPER = "#F3EAD8FF"
INK = "#1B2230FF"
RED, RED_DK = "#E4412BFF", "#B92D20FF"          # the yarn, and nothing else
BLUE, BLUE_DK, BLUE_LT = "#2C4F86FF", "#1D3359FF", "#8FB0CFFF"
OCHRE, OCHRE_DK = "#E3A63AFF", "#C2842AFF"
GREEN, GREEN_DK, SAGE = "#2F6B5BFF", "#204B41FF", "#8DB49FFF"
BLUSH, SKIN, SKIN_DK = "#F2C3AEFF", "#F0B39AFF", "#DE9377FF"
PLUM = "#5A3650FF"
SKY = "#CFE0DAFF"
AUTUMN = ("#C98A2EFF", "#B7772AFF", "#DDAA48FF")    # her tree: it is late in the year
WHITE = "#FBF6EAFF"
BARK, BARK_LT, BARK_DK = "#463842FF", "#5E4C54FF", "#2C222CFF"

ART = "../art/"
WASH, WASH_B, WASH_LT = ART + "wash.png", ART + "wash-b.png", ART + "wash-lt.png"
TIP_FULL = ART + "bristle-full.png"
TIP, TIP_DRY, TIP_WET, TIP_INK = ART + "bristle.png", ART + "bristle-dry.png", ART + "bristle-wet.png", ART + "ink.png"


def patch(parent, pts, color, *, wobble: float = 1.6, seed=0, wash: str | None = WASH, k: float = 1 / 6,
          closed: bool = True):
    """A painted shape: a flat colour with mottle, its outline a little unsteady."""
    fill = washed(color, wash) if wash else color
    return parent.path(spline(hand(pts, wobble, seed), closed, k), fill=fill)


def swath(parent, a, b, color, width: float, *, tip: str = TIP, bow: float = 0, widths=None, progressive=False):
    """One pull of a loaded brush from a to b."""
    mx, my = (a[0] + b[0]) / 2, (a[1] + b[1]) / 2 + bow
    p = parent.path(f"M{a[0]:.1f} {a[1]:.1f} Q{mx:.1f} {my:.1f} {b[0]:.1f} {b[1]:.1f}")
    st = p.stroke(color, width=width)
    kw = {"widths": widths} if widths else {}
    st.brush(tip, type="stretch-progressive" if progressive else "stretch", **kw)
    return p, st


def scrub(parent, box, color, *, rows: int = 4, seed=0, tip: str = TIP, overlap: float = 1.35, slant: float = 18,
          f0: int | None = None, dur: int = 10, lag: int = 2):
    """Fill a box the way a wide brush does: a few overlapping pulls, alternate directions, ragged ends.

    With f0 the pulls are painted on, one after another.
    """
    x0, y0, x1, y1 = box
    rnd = random.Random(repr(seed))
    pitch = (y1 - y0) / rows
    out = []
    for i in range(rows):
        y = y0 + pitch * (i + .5)
        a = (x0 + rnd.uniform(-30, 30), y + rnd.uniform(-8, 8) - slant / 2)
        b = (x1 + rnd.uniform(-40, 40), y + rnd.uniform(-8, 8) + slant / 2)
        if i % 2:
            a, b = b, a
        p, st = swath(parent, a, b, color, pitch * overlap, tip=tip if i % 3 else TIP_DRY, bow=rnd.uniform(-14, 14),
                      progressive=f0 is not None)
        if f0 is not None:
            t = f0 + i * lag
            st.end.linear([(0, 0), (t, 0)] + [(t + j, 1 - (1 - j / dur) ** 3) for j in range(1, dur + 1)],
                          fill="freeze") if t > 0 else st.end.linear(
                [(j, 1 - (1 - j / dur) ** 3) for j in range(0, dur + 1)], fill="freeze")
        out.append((p, st))
    return out


def ink_line(parent, pts, width: float = 4, color: str = INK, closed: bool = False, k: float = 1 / 6, tip=TIP_INK):
    p = parent.path(spline(pts, closed, k))
    st = p.stroke(color, width=width, cap="round", join="round")
    if tip:
        st.brush(tip, type="stretch")
    return p


def finish(scene, grain: str = ART + "paper.png"):
    """Paper tooth over everything."""
    return scene.rect(at=(W / 2, H / 2), width=W + 80, height=H + 80, fill=paint.image(grain))
