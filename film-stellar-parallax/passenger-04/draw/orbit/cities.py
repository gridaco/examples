"""Window light on the two shores of the Atlantic, in the globe's rotating frame."""

from math import cos, sin
from random import Random

import globe


def draw(layer, first, last):
    # The longest necklace of lights hugs the bend of the American coast.
    # Each shore is a string of separate pools, with occasional dark gaps.
    ports = [
        [
            (-81, 28),
            (-81, 31),
            (-80, 33),
            (-78, 36),
            (-77, 38.6),
            (-76, 39.5),
            (-75, 40),
            (-74.5, 41),
            (-72, 41.8),
            (-71, 42.5),
            (-69, 45.5),
            (-65, 46.5),
        ],
        [
            (-88, 42),
            (-83, 42.5),
            (-81.5, 41.5),
            (-79.5, 43.8),
            (-76, 44),
            (-73.6, 45.5),
            (-71, 46.8),
        ],
        [(-90, 30), (-87, 31), (-84.5, 34), (-81.5, 35), (-79, 36)],
        [(-5, 50.5), (-2, 51.6), (0, 51.4), (4, 51.8), (6, 51.2), (9, 53.5)],
        [(-1, 45.6), (2, 48.7), (4, 50.5), (6.5, 51.2), (10, 48), (9, 45.5)],
        [(-8.4, 42.6), (-8, 41.3), (-8.5, 39), (-6.2, 37.2), (-3, 37.1), (0, 40), (2, 41.8)],
        [(-8, 33), (-6, 34.5), (-1.5, 35.5), (3, 36.3), (9, 36.5)],
        [(-79.6, 21.9), (-72.8, 18.9), (-69.8, 18.7)],
        [(-38.9, -13), (-43, -22), (-46.5, -23), (-49, -26)],
    ]
    hubs = [
        (-74.5, 41),
        (-71, 42.5),
        (-77, 38.6),
        (-88, 42),
        (-79.5, 43.8),
        (-73.6, 45.5),
        (-84.5, 34),
        (0, 51.4),
        (2, 48.7),
        (4, 51.8),
        (-3.7, 40.5),
        (-1.8, 53.5),
        (-6.2, 53.4),
        (-5, 56.2),
        (-21, 65),
        (-17, 15),
        (-4, 6),
        (3, 6.7),
        (-46.5, -23),
    ]
    rng = Random(17)
    broad, glow, sparks, rills, light, cores = marks = [[] for _ in range(6)]
    for _ in range(190):
        base = rng.choice(hubs[:13])
        x = base[0] + rng.gauss(-1, 2.9)
        y = base[1] + rng.gauss(0, 1.8)
        sparks.append((x, y, rng.uniform(0.02, 0.3), rng.uniform(-0.14, 0.14)))
    for shore in ports:
        for (x, y), (u, v) in zip(shore, shore[1:]):
            # The faint lines run in the direction of the coast, never between ports.
            for _ in range(6):
                t = rng.random()
                rills.append(
                    (
                        x + (u - x) * t + rng.gauss(0, 0.22),
                        y + (v - y) * t + rng.gauss(0, 0.15),
                        0.08 * (u - x),
                        0.08 * (v - y),
                    )
                )
        for x, y in shore:
            glow.append((x, y, 0.34, 0.08))
            light.append((x, y, 0.12, -0.04))
    for x, y in hubs:
        broad.append((x, y, 0.28, 0.04))
        glow.append((x - 0.17, y, 0.5, 0.02))
        cores.append((x, y, 0.11, 0.025))
        for i in range(17):
            a = rng.uniform(-0.7, 1.2)
            dx, dy = rng.gauss(0, 0.96), rng.gauss(0, 0.53)
            flecks = light if i % 5 == 0 else sparks
            flecks.append((x + dx, y + dy, 0.2 * cos(a), 0.14 * sin(a)))

    # The first and last samples sit outside the night exposure.
    frames = [round(first + (last - first) * i / 13) for i in range(1, 13)]

    # Match the coastlines' longitude samples exactly, even during the close pass.
    def path(f, flecks):
        meridian = globe.EAST + (globe.WEST - globe.EAST) * (f - first) / (last - first)
        parts = []
        for lon, lat, dx, dy in flecks:
            x, y = globe._project(lon, lat, meridian)
            u, v = globe._project(lon + dx, lat + dy, meridian)
            parts.append(f"M{x:.3f} {y:.3f}L{u:.3f} {v:.3f}")
        return "".join(parts)

    inks = [
        (1.27, "#F274280C"),
        (0.35, "#FF942E21"),
        (0.043, "#FFB441DA"),
        (0.027, "#FFC263AB"),
        (0.058, "#FFBC55D8"),
        (0.088, "#FFF4BBFF"),
    ]
    for flecks, (width, colour) in zip(marks, inks):
        keys = [(f, path(f, flecks)) for f in frames]
        shape = layer.path(keys[0][1])
        shape.stroke(colour, width=width, cap="round")
        shape.d.linear(keys, fill="freeze")
