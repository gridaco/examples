"""Move the paint in object space before projecting it into the camera."""

from math import cos, sin, exp
import globe


def grid(cols, rows, width, height):
    verts = [(width * i / cols, height * j / rows) for j in range(rows + 1) for i in range(cols + 1)]
    triangles = []
    for j in range(rows):
        for i in range(cols):
            a = j * (cols + 1) + i
            b = a + cols + 1
            triangles.extend([(a, a + 1, b), (b, b + 1, a + 1)])
    return verts, triangles


def earth(layer, *, distant, hold=False):
    # Match the twelve pixels per degree of the two painted maps. The small
    # impression has a ninth as many samples along each axis.
    pixels = 12 / 9 if distant else 12
    tex, triangles = grid(42 if distant else 63, 30 if distant else 45, 252 * pixels, 180 * pixels)
    for plate, wind in [("atlantic", 0), ("fronts", 5.8)]:
        mesh = layer.mesh(
            plate + ("-far.png" if distant else ".png"), points=tex, triangles=triangles
        )

        def points(f):
            meridian = globe.EAST + (globe.WEST - globe.EAST - wind) * f / 168
            return [
                (round(u, 4), round(v, 4))
                for x, y in tex
                for u, v in [globe._project(x / pixels - 171, 90 - y / pixels, meridian)]
            ]

        samples = [0, 1] if hold else [round(i * 168 / 16) for i in range(17)]
        mesh.points.linear([(f, points(f)) for f in samples], fill="freeze")
        if wind:
            if distant:
                mesh.opacity.linear([(0, 0.76), (168, 0.68)], fill="freeze")
            else:
                mesh.opacity.linear([(0, 0.93), (168, 0.97)], fill="freeze")


# Flow centres from fire.mjs, in the 1800 px full-size impression. The movement
# dies away at the edge of each eddy so its neighbour can turn the other way.
currents = [
    (-286, -374, 166, 0.83),
    (300, -135, 238, -1.29),
    (-148, 370, 237, 1.22),
    (-413, 44, 192, -1.15),
    (442, 279, 135, 0.96),
    (51, -428, 181, 1.11),
    (-133, -23, 134, -0.65),
    (57, 153, 143, 0.68),
]


def convection(layer, *, distant):
    size = 450 if distant else 1800
    tex, triangles = grid(26, 26, size, size)
    mesh = layer.mesh("fire-far.png" if distant else "fire.png", points=tex, triangles=triangles)

    def flow(x, y, f):
        x, y = (x / size - 0.5) * 1800, (y / size - 0.5) * 1800
        dx = dy = 0
        for i, (cx, cy, r, s) in enumerate(currents):
            u, v = x - cx, y - cy
            influence = exp(-1.18 * (u * u + v * v) / (r * r))
            angle = (
                s * influence * (0.73 * sin(f * 0.027 + i * 0.72) + 0.12 * sin(f * 0.073 + i * 2))
            )
            dx += (cos(angle) - 1) * u - sin(angle) * v
            dy += sin(angle) * u + (cos(angle) - 1) * v
        # Broad currents underneath the fine marks, slower than the brush boil.
        dx += 5.1 * sin(0.018 * y + 0.076 * f) * cos(x * 0.012 - f * 0.03)
        dy += 4.9 * sin(0.015 * x - 0.065 * f) * cos(y * 0.011 + f * 0.057)
        return round((x + dx) * 95 / 1800, 4), round((y + dy) * 95 / 1800, 4)

    frames = range(0, 289, 6) if distant else range(84, 205, 4)
    mesh.points.linear([(f, [flow(x, y, f) for x, y in tex]) for f in frames], fill="freeze")
