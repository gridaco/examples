"""Three seconds of silent explanation after the reel, in the original film's handwriting."""

from math import cos, hypot, sin, radians
from pathlib import Path

import nothing as n
from nothing.animation import seconds

from take import ex, ey, sx, sy, er, N, HOLD, space
from globe import FIRST, SECOND


def make_overlay():
    overlay = n.Scene(1920, 1080, fps=24)
    last = N - 1
    dx, dy, zoom, roll = space()
    angle = radians(roll(last))
    vx = dx(last) + zoom(last) * (660 * cos(angle) + 310 * sin(angle))
    vy = dy(last) + zoom(last) * (660 * sin(angle) - 310 * cos(angle))
    ax, ay = 2 * sx(last) - ex(last), 2 * sy(last) - ey(last)
    bx, by = ex(last), ey(last)

    def fade(layer, start, end):
        layer.opacity.linear([(0, 0), (start, 0), (end, 1)], fill="freeze")

    labels = overlay.group(name="half-a-year")
    fade(labels, 1, 15)
    labels.sequence("art/labels.nothing", start=0, duration=HOLD, source_start=seconds(1300, 24))
    name = overlay.group(name="find-vega", at=(vx, vy))
    fade(name, 14, 27)
    name.sequence("art/vega-name.nothing", at=(-77, -171), start=0, duration=HOLD)

    def sight(name, x, y, radius, ink, start):
        g = overlay.group(name=name)
        fade(g, start, start + 6)
        g.circle(at=(x, y), r=radius).stroke(ink, width=2.4)
        length = hypot(vx - x, vy - y)
        ux, uy = (vx - x) / length, (vy - y) / length
        for width, colour in [(12, ink[:7] + "22"), (3.15, ink)]:
            line = g.line((x + ux * radius, y + uy * radius), (vx - ux * 12, vy - uy * 12))
            st = line.stroke(colour, width=width, cap="round", end=0)
            st.end.linear(
                [(0, 0), (start + 1, 0), (start + 6, 0.13), (start + 19, 0.92), (start + 23, 1)],
                fill="freeze",
            )

    sight("first-look", ax, ay, er(last) * 0.86 * 40 / 35.5, FIRST, 6)
    sight("second-look", bx, by, er(last) * 1.19, SECOND, 26)
    Path("ink.nothing").write_bytes(overlay.freeze().ncf())
    Path("film/composition.timeline").write_text(
        f"#timeline 0.9\ncomposition fps 24/1 size 1920x1080\n"
        f"[0,{N+HOLD}) V1 ../flight.nothing\n[{N},{N+HOLD}) V2 ../ink.nothing\n"
    )


if __name__ == "__main__":
    make_overlay()
