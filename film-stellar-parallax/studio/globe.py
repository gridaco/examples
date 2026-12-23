"""A painted Atlantic hemisphere for the close pass.

Each coastline is a little drawing in longitude and latitude. The central
meridian moves west, carrying the Atlantic across the disc. The projected
paths share their vertices between exposures, including at the horizon.
"""

from math import cos, radians, sin

from nothing import paint


RADIUS = 35.5
EAST, WEST = -12, -77


def _project(lon, lat, meridian):
    """Pin the hidden strip of each continent to the nearest limb."""
    longitude = radians(max(-90, min(90, lon - meridian)))
    latitude = radians(lat)
    x = RADIUS * cos(latitude) * sin(longitude)
    y = -RADIUS * sin(latitude)
    return x, y


def position(lon, lat, frame, first, last):
    """Position of a landmark, or None when hidden behind the horizon."""
    t = max(0, min(1, (frame-first)/(last-first)))
    meridian = EAST + (WEST-EAST)*t
    if abs(lon-meridian) <= 90:
        return _project(lon, lat, meridian)


def surface(group, first, last, *, hold=None):
    """Paint in the rotating sphere's frame. Light and air are separate."""
    # Five degrees per key keeps the interpolation error below .04 units.
    frames = [hold] if hold is not None else [round(first + (last-first)*i/13) for i in range(14)]

    def layer(parent, name):
        return parent.group(name=name if hold is None else f"first-{name}")

    def draw(layer, points, fill=None, *, wind=0):
        def path(f):
            t = (f-first)/(last-first)
            meridian = EAST + (WEST-EAST)*t
            projected = [_project(x + wind*t, y, meridian) for x, y in points]
            points_2d = [f"{x:.2f} {y:.2f}" for x, y in projected]
            if fill:
                return "M" + " L".join(points_2d) + "Z"
            return "M" + points_2d[0] + " Q" + " ".join(points_2d[1:])

        keys = [(f, path(f)) for f in frames]
        shape = layer.path(keys[0][1], fill=fill)
        if hold is None:
            shape.d.linear(keys, fill="freeze")
        return shape

    def streak(layer, points, ink, width, tip="drag", wind=0):
        mark = draw(layer, points, wind=wind)
        mark.stroke(ink, width=width).brush(f"art/brushes/{tip}.png", widths=(.08, .86, 1, .08))

    sea = layer(group, "deep-water")
    sea.circle(at=(0, 0), r=RADIUS, fill=paint.radial((-4, 4), 42, [
        (0, "#2854B3FF"), (.62, "#3869C3FF"), (1, "#609BDFFF"),
    ]))
    # Broad, translucent ground under the coastlines.
    for d, width, colour in [
        ("M-31 -7 Q-4 -23 29 -13", 16, "#0F3585DE"),
        ("M-30 7 Q-9 27 29 10", 17, "#77DCE7E9"),
        ("M-29 -4 Q-13 11 30 -6", 15, "#53AECFD9"),
        ("M-20 17 Q-4 35 19 17", 10, "#203B88E3"),
    ]:
        sea.path(d).stroke(colour, width=width).brush(
            "art/brushes/wash.png", widths=(.08, .96, .87, .1))
    streak(sea, [(-83, 20), (-58, 48), (-24, 38)], "#71EDE9CC", 6, "wash")
    streak(sea, [(-61, 8), (-34, 3), (-17, 7)], "#60C4F6AA", 4)
    streak(sea, [(-43, -31), (-20, -45), (-5, -19)], "#54AADBCC", 7, "wash")

    land = layer(group, "either-shore")
    grass = paint.linear((0, -35), (0, 33), [
        (0, "#B8DAD1FF"), (.21, "#79B7ACFF"), (.35, "#ACDEA5FF"),
        (.52, "#62C49CFF"), (.69, "#96D59EFF"), (1, "#B6EAD6FF"),
    ])
    # The Americas, from the Canadian Arctic to Tierra del Fuego.
    draw(land, [
        (-161, 67), (-140, 69), (-124, 73), (-101, 72), (-89, 66), (-94, 59),
        (-82, 52), (-79, 62), (-63, 59), (-55, 51), (-63, 50), (-57, 46),
        (-69, 45), (-74, 40), (-76, 35), (-81, 31), (-80, 25), (-85, 30),
        (-94, 29), (-97, 23), (-94, 18), (-86, 21), (-88, 17), (-83, 15),
        (-84, 11), (-77, 8), (-83, 8), (-89, 14), (-103, 18), (-111, 26),
        (-115, 32), (-115, 26), (-120, 34), (-124, 43), (-123, 49), (-133, 56),
        (-147, 60), (-164, 56),
    ], grass)
    draw(land, [
        (-78, 8), (-72, 12), (-63, 10), (-51, 4), (-49, 0), (-43, -2),
        (-35, -6), (-39, -15), (-41, -22), (-47, -24), (-53, -33), (-57, -37),
        (-64, -41), (-67, -49), (-65, -55), (-73, -52), (-75, -43), (-71, -31),
        (-71, -19), (-77, -13), (-81, -5), (-78, 2),
    ], grass)
    draw(land, [(-84, 22), (-79, 23), (-74, 20), (-78, 20)], "#AAE9BAFF")
    draw(land, [(-74, 19), (-70, 20), (-68, 18), (-72, 18)], "#A5E5BFFF")
    draw(land, [
        (-74, 77), (-51, 83), (-22, 81), (-15, 75), (-24, 69), (-44, 60),
        (-52, 65), (-55, 72),
    ], "#CCDCD6FF")
    # Africa, the Mediterranean and the broken northern coast of Europe.
    draw(land, [
        (-17, 15), (-15, 23), (-9, 30), (-5, 36), (10, 37), (12, 33), (20, 31),
        (24, 32), (32, 31), (37, 22), (43, 12), (51, 12), (47, 4), (41, -3),
        (39, -10), (40, -16), (35, -21), (33, -27), (27, -34), (18, -35),
        (14, -28), (12, -17), (13, -12), (9, -3), (10, 4), (4, 6), (-8, 4),
        (-14, 9),
    ], grass)
    draw(land, [(49, -12), (50, -17), (46, -26), (43, -23), (44, -17)], "#9BDCB5FF")
    draw(land, [
        (-10, 43), (-1, 44), (-5, 49), (4, 52), (10, 56), (15, 54), (25, 59),
        (19, 63), (17, 56), (6, 58), (8, 63), (25, 71), (41, 67), (60, 69),
        (79, 72), (86, 62), (86, 50), (84, 40), (81, 24), (78, 9), (69, 22),
        (57, 26), (55, 17), (44, 12), (36, 26), (35, 36), (26, 37), (23, 41),
        (22, 37), (14, 45), (16, 38), (11, 43), (4, 43), (-1, 39), (-9, 37),
    ], grass)
    draw(land, [(-6, 58), (-3, 57), (1, 51), (-6, 50), (-3, 53)], "#ACE7C5FF")
    draw(land, [(-24, 66), (-15, 66), (-16, 63), (-23, 64)], "#C9EAE7FF")
    # Granulated strokes over the large shapes break up the paper cut edges.
    streak(land, [(-71, 8), (-63, -12), (-39, -7)], "#318D80C8", 7, "wash")
    streak(land, [(-77, 5), (-79, -4), (-70, -19), (-72, -37), (-69, -46)],
           "#F8EBB3E6", 3, "scumble")
    streak(land, [(-66, -15), (-48, -10), (-55, -30)], "#CFE996E5", 6, "wash")
    streak(land, [(-88, 45), (-82, 45), (-74, 47)], "#368F8AB0", 3)
    # Brush tips have finite width, so lift the brush before the coast
    # vanishes at the edge. The continents themselves wrap around the limb.
    east = layer(land, "sahara")
    if hold is None:
        east.opacity.linear([(first, 1), (round(first+.52*(last-first)), 1),
                             (round(first+.72*(last-first)), 0)], fill="freeze")
    streak(east, [(-14, 24), (5, 17), (28, 24)], "#F5DA8DFF", 9, "wash")
    streak(east, [(-9, 29), (8, 24), (30, 29)], "#FFE7ACCA", 4)
    streak(east, [(8, 8), (26, 2), (21, -12)], "#2F907793", 8, "wash")
    streak(east, [(28, -3), (18, -19), (27, -29)], "#E6D793DE", 5, "scumble")
    if hold is None:
        west = layer(land, "pacific")
        west.opacity.linear([(first, 0), (round(first+.58*(last-first)), 0),
                             (round(first+.83*(last-first)), 1)], fill="freeze")
        streak(west, [(-116, 52), (-107, 39), (-100, 27)], "#F5DEABCC", 3.6, "scumble")
        streak(west, [(-119, 1), (-105, -6), (-85, 2)], "#E2F9FBAA", 3, "filbert", wind=5)
        streak(west, [(-118, -37), (-101, -51), (-84, -33)], "#D0F6F590", 6, "wash")

    air = layer(group, "weather-at-sea")
    # High cloud races slightly ahead of the coast. The long hooked marks
    # use pairs of quadratic control and end points on the same sphere.
    for points, width, tip in [
        ([(-85, 34), (-69, 29), (-56, 39), (-48, 47), (-29, 45)], 4.8, "filbert"),
        ([(-75, 31), (-53, 36), (-50, 46)], 2.4, "drag"),
        ([(-43, 51), (-25, 59), (-12, 48)], 3.6, "wash"),
        ([(-58, 25), (-49, 20), (-41, 25), (-31, 32), (-21, 26)], 2.3, "drag"),
        ([(-80, 3), (-61, -5), (-47, 2)], 2.8, "filbert"),
        ([(-61, -5), (-45, 2), (-30, 0)], 1.7, "drag"),
        ([(-38, -7), (-28, -12), (-14, -7)], 2.1, "drag"),
        ([(-79, -17), (-65, -24), (-52, -20)], 2.7, "wash"),
        ([(-59, -41), (-34, -50), (-25, -30), (-19, -22), (-10, -26)], 4.8, "filbert"),
        ([(-44, -44), (-30, -46), (-20, -32)], 2.6, "drag"),
    ]:
        streak(air, points, "#ECFCFFD9", width, tip, wind=7)
