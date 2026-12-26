"""Round fenders and curved glass over a shared street projection. Axes along the block, down, across it."""

import math
import pigment
from common import mix
from cutouts import place
from drawing import paint

NIGHT = "#100C20FF"
PEARL = "#FFEAB5FF"
LEMON = "#F7B923FF"
LIGHT = (311, -90, 83)
RADIUS = 20
ROOF = (0, -245, 0)


def plane(g, origin, u, v):
    """Factor a projected piece of paper into two turns and a stretch."""
    a, c = u
    b, d = v
    plus = math.atan2(c - b, a + d)
    minus = math.atan2(c + b, a - d)
    p, q = math.hypot(a + d, c - b) / 2, math.hypot(a - d, c + b) / 2
    flat = place(g, origin, math.degrees((plus + minus) / 2), p + q, p - q)
    return place(flat, (0, 0), math.degrees((plus - minus) / 2))


class Lens:
    """Parallel projection. Turn from broadside through to the headlights."""

    def __init__(self, theta, elevation, scale, target, focus):
        t, h = math.radians(theta), math.radians(elevation)
        self.theta, self.sin, self.scale = t, math.sin(h), scale
        self.u = math.cos(t) * scale, math.sin(t) * math.sin(h) * scale
        self.v = 0, math.cos(h) * scale
        self.w = -math.sin(t) * scale, math.cos(t) * math.sin(h) * scale
        self.x, self.y = 0, 0
        x, y = self(*target)
        self.x, self.y = focus[0] - x, focus[1] - y

    def __call__(self, x, y, z):
        return (
            self.x + self.u[0] * x + self.w[0] * z,
            self.y + self.u[1] * x + self.v[1] * y + self.w[1] * z,
        )

    def steering(self, x, z, heading):
        """Rotate the cab's axes about the midpoint between its axles."""
        if not heading:
            return self
        return Lens(math.degrees(self.theta) + heading, math.degrees(math.asin(self.sin)),
                    self.scale, (x, 0, z), self(x, 0, z))


def footprint(g, pt, back=-310, nose=307, width=120):
    """One shadow on the road, thrown towards the near lane."""
    pen(g, pt)("#07052198", (back - 12, 0, -width),
               (nose - 8, 0, -width), (nose + 3, 0, 54, nose, 0, width),
               (nose - 44, 0, width + 66, back + 93, 0, width + 46, back - 61, 0, width + 37),
               (back - 127, 0, width + 33, back - 35, 0, -width))
    pen(g, pt)("#08051B91", (back + 2, 0, -width + 17),
               (nose, 0, -width + 3), (nose - 29, 0, width + 6),
               (nose - 131, 0, width + 27, back + 11, 0, width + 9),
               (back - 42, 0, width + 7, back - 18, 0, -71, back + 2, 0, -width + 17))


def tyres(g, eye, pt, depth, axles=(-203, 203), radius=49, glint=None):
    # Ground contact stays on the same two circles through the turn.
    # Give the tyres a little width so they read even from head-on.
    dx = 16 * eye.w[0] / eye.u[0]
    dy = (16 * eye.w[1] - dx * eye.u[1]) / eye.v[1]
    k = radius / max(0.001, math.hypot(dx, dy))
    a, b = dy * k, -dx * k
    for axle in axles:
        disc = plane(g, pt(axle, -radius, depth), eye.u, eye.v)
        disc.polygon([(a, b), (dx + a, dy + b), (dx - a, dy - b), (-a, -b)], fill=NIGHT)
        disc.circle(at=(0, 0), r=radius, fill=NIGHT)
        disc.circle(at=(dx, dy), r=radius, fill=NIGHT)
        if depth > 0:
            hub = place(disc, (dx, dy), sx=radius / 49, sy=radius / 49)
            if glint:
                hub.circle(at=(0, 0), r=37, fill="#EDC686FF")
                hub.circle(at=(1.6, -1), r=31, fill=NIGHT)
            hub.circle(at=(0, 0), r=20, fill=glint or "#413762FF")
            hub.path("M-19 1 Q-9 18 18 5 Q12 25 -10 17 Z", fill="#681E3559")


def pen(g, pt):
    """Draw a brush contour, projecting its control points with the camera."""
    def draw(color, start, *segments):
        def pair(x, y, z):
            a, b = pt(x, y, z)
            return f"{a:.3f} {b:.3f}"

        path = ["M", pair(*start)]
        for seg in segments:
            path.append({3: "L", 6: "Q", 9: "C"}[len(seg)])
            path.extend(pair(*seg[j:j + 3]) for j in range(0, len(seg), 3))
        contour = " ".join(path) + " Z"
        g.path(contour, fill=color)
        return contour

    return draw


def hood(g, eye, pt, cab, color, reverse, y, enamel):
    """Draw the entire lower silhouette first, then wash in the enamel."""
    brush = pen(g, pt)
    amber = "#DD8424FF" if cab else mix(color, NIGHT, 0.24)
    shade = "#BC5827FF" if cab else mix(color, NIGHT, 0.49)
    light = "#FDCC4CFF" if cab else mix(color, "#AAC8D8FF", 0.10)
    belt = paint.linear(pt(50, y - 8, 114), pt(50, -28, 114), [
        (0, color), (0.42, amber), (1, shade)
    ])
    brush(belt, (-313, y + 11, 58),
          (-302, y - 26, -70, -263, y - 16, -111),
          (-139, y - 1, -122, 158, y - 13, -111, 270, y - 12, -110),
          (306, y - 11, -110, 317, y + 8, -111, 312, -50, -88),
          (311, -38, -65, 307, -34, 103),
          (258, -41, 119, -141, -31, 121, -280, -46, 111),
          (-313, -48, 109, -318, y + 29, 108, -313, y + 11, 58))
    # Long strokes across the hood. The seams bow outward towards the lamps.
    top = paint.linear(pt(120, y, -115), pt(174, y, 114), [
        (0, color), (0.32, light), (0.84, color), (1, amber)
    ])
    deck = brush(top, (-302, y + 2, 110),
          (-329, y - 5, 58, -309, y - 24, -102, -284, y - 12, -109),
          (-125, y - 7, -115, 144, y - 9, -107, 261, y - 13, -111),
          (287, y - 16, -112, 306, y - 7, -108, 307, y + 18, -105),
          (316, y + 11, -10, 315, y + 19, 105),
          (297, y - 12, 115, 279, y - 9, 111, 253, y - 8, 114),
          (143, y - 13, 120, -180, y + 12, 118, -302, y + 2, 110))
    # The base colour moves with the metal, even in the headlamp close-up.
    pigment.pin(g, enamel, [
        pt(-342, y - 4, -152), pt(367, y - 4, -152),
        pt(367, y - 4, 155), pt(-342, y - 4, 155)
    ], opacity=.58, mask=deck)
    # The hood line curls out over each wheel well at the front.
    flank = plane(g, pt(0, 0, 115), eye.u, eye.v)
    sidewash = paint.linear((-80, y - 1), (-70, -29), [(0, color), (0.6, amber), (1, shade)])
    side = (f"M-305 {y+4} C-287 {y-19} -234 {y-9} -164 {y+1} "
               f"Q-60 {y+13} 176 {y-3} Q318 {y-25} 307 -72 "
               "Q300 -35 255 -43 Q248 -101 204 -101 "
               "Q158 -102 148 -38 L-145 -38 Q-157 -105 -204 -101 "
               f"Q-251 -99 -257 -42 Q-322 -41 -305 {y+4} Z")
    flank.path(side, fill=sidewash)
    if cab:
        pigment.lay(flank, pigment.cut(enamel, (18, 138, 600, 293)),
                    (-320, -150, 320, -29), opacity=.48, mask=side)
        lower = flank.group()
        lower.mask().path(side)
        pigment.lay(lower, pigment.VERMILION, (-330, -103, 326, -24), opacity=.43,
                    mask="M-317 -78 Q-221 -106 -31 -76 L-64 -79 Q87 -61 307 -94 V-21 H-317 Z")
    else:
        pigment.lay(flank, pigment.CARBON, (-320, -150, 320, -29), opacity=.28, mask=side)
    flank.path(f"M-305 {y+3} C-270 {y-19} -142 {y+22} 168 {y-3} "
               f"Q-123 {y+30} -305 {y+3} Z", fill=light)
    flank.path("M-297 -49 Q-216 -25 298 -55 Q-148 -18 -297 -49 Z",
               fill="#47172F77")
    if cab:
        brush("#FFE28465", (117, y - 5, -75),
              (191, y - 10, -112, 298, y - 24, -112, 302, y - 2, -99),
              (277, y - 14, -95, 232, y - 7, -75, 117, y - 5, -75))
        brush("#B9491F8E", (119, y - 9, 75),
              (253, y - 23, 70, 303, y - 6, 58),
              (252, y - 7, 54, 161, y - 6, 65))
        fender = brush("#FFCF51C4", (92, y + 1, 110),
              (204, y - 23, 71, 307, y - 26, 68, 309, y + 17, 106),
              (291, y - 25, 112, 248, y - 10, 113, 92, y + 1, 110))
        pigment.pin(g, pigment.cut(pigment.CREAM, (49, 736, 592, 1034)), [
            pt(69, y - 19, 32), pt(342, y - 19, 32),
            pt(342, y + 6, 138), pt(69, y + 6, 138)
        ], opacity=.45, mask=fender)
        # A thin dark fold under a broken highlight describes the rolled edge.
        brush("#AC49299D", (139, y - 4, 73), (213, y - 17, 64, 278, y - 9, 69),
              (223, y - 13, 66, 139, y - 4, 73))
        brush("#FFECA47F", (147, y - 2, 84), (231, y - 21, 88, 263, y - 15, 93),
              (233, y - 14, 94), (202, y - 10, 92, 147, y - 2, 84))
        flank.path("M-266 -51 C-263 -125 -150 -122 -147 -45 "
                   "C-167 -122 -249 -112 -266 -51 Z M145 -56 Q151 -110 217 -106 "
                   "Q158 -101 145 -56 Z", fill="#BF5529A7")
        # Broken strokes pick out the two high points of the fenders.
        flank.path("M124 -123 Q167 -137 208 -132 L181 -129 L190 -127 Z "
                   "M218 -132 Q253 -137 283 -128 L269 -123 L244 -128 Z "
                   "M-285 -90 Q-271 -110 -215 -106 L-250 -99 L-245 -96 Z",
                   fill="#FFE07A91")
        for j in range(5):
            a = -119 + 46 * j
            b = -100 - j * 1.2
            flank.path(f"M{a} {b} l23 -1 l-1 22 l-22 1 Z "
                       f"M{a + 22} {b + 21} l23 -1 l-1 21 l-21 1 Z", fill=NIGHT)
    # On the turn into the lens, the front apron passes in front of both
    # tyres. Tuck the tread under the curved edge of the wheel well.
    if cab and eye.theta > math.radians(70):
        tuck = min(1, (math.degrees(eye.theta)-70)/18)
        tyres(g, eye, pt, 103-13*tuck*tuck*(3-2*tuck), glint=LEMON)
    # Give the end facing the viewer a different temperature from the side.
    nose = plane(g, pt(309, y, 0), eye.w, eye.v)
    lip = ("M-111 34 Q-110 -7 -77 -4 Q-10 6 77 -5 Q114 -6 113 35 "
           "L110 73 Q20 101 -107 75 Z")
    nose.path(lip, fill=paint.linear((0, -1), (0, 90), [(0, amber), (1, shade)]))
    if cab:
        pigment.lay(nose, pigment.cut(pigment.VERMILION, (648, 744, 1214, 1054)), (-120, -13, 122, 96),
                    opacity=.58, mask=lip)
    else:
        pigment.lay(nose, enamel, (-120, -13, 122, 96), opacity=.5, mask=lip)
    if reverse:
        nose.path("M-95 70 Q-20 78 104 67 Q99 86 -95 70 Z", fill="#D2A2AE79")
        for a in (-89, 89):
            nose.ellipse(at=(a, 38), rx=11, ry=14, fill="#FF4F37FF")
        return
    if cab:
        nose.path("M-54 17 Q-3 25 54 15 Q63 65 39 63 Q7 71 -41 62 Q-58 61 -54 17 Z", fill=NIGHT)
        for a in range(-42, 45, 12):
            nose.path(f"M{a} 23 q2 23 -1 37 l-3 -2 q0 -23 4 -35 Z", fill="#D69262FF")
        nose.path("M-51 17 L-13 20 L-24 23 Z M5 20 Q34 15 56 16 L19 22 Z", fill="#F2BF78FF")
        bumper = "M-119 63 Q-16 78 117 66 L115 78 Q-2 95 -119 73 Z"
        nose.path(bumper, fill="#FFC56BFF")
        pigment.lay(nose, pigment.cut(pigment.OCHRE, (16, 150, 610, 231)),
                    (-121, 60, 120, 92), opacity=.54, mask=bumper)
        nose.path("M-119 63 Q-5 75 116 65 Q71 76 -114 68 Z", fill="#FCDB91B5")
        flank.path("M274 -53 Q301 -52 309 -59 L309 -46 Q281 -43 274 -53 Z", fill="#F1B262FF")
    for sign in (-1, 1):
        lamp = plane(g, pt(LIGHT[0], y + 35, sign * LIGHT[2]), eye.w, eye.v)
        if cab:
            lamp.path("M-28 8 C-32 -41 30 -46 30 1 Q28 31 0 32 Q-22 31 -28 8 Z", fill="#C55418FF")
            lamp.circle(at=(0, 0), r=26, fill="#863226FF")
            lamp.path("M-28 0 C-30 -29 23 -45 29 1 C18 -29 -22 -24 -28 0 Z", fill=PEARL)
            lamp.circle(at=(0, 0), r=RADIUS, fill=PEARL)
            pigment.lay(lamp, pigment.CREAM, (-22, -22, 22, 22), opacity=.42,
                        mask="M0 -20 C27 -20 27 20 0 20 C-27 20 -27 -20 0 -20 Z")
            lamp.path("M-15 -5 Q-10 -19 10 -14 Q-5 -12 -15 -5 Z", fill="#FFFFF4FF")
            lamp.circle(at=(0, 0), r=56, fill=paint.radial((0, 0), 56, [
                (0, "#FFFFDB58"), (0.47, "#FFCC4933"), (1, "#FF982500")
            ]))
        else:
            lamp.circle(at=(0, 0), r=13, fill="#F4B76BFF")


def vehicle(g, eye, kind, x, z, travel, facing=1):
    cab = kind == "cab"
    reverse = facing < 0
    color = {"cab": LEMON, "coupe": "#177F83FF", "sedan": "#A3314AFF", "van": "#474E90FF"}[kind]
    enamel = {"cab": pigment.OCHRE, "coupe": pigment.JADE,
              "sedan": pigment.WINE, "van": pigment.BLUE}[kind]

    def pt(i, j, k):
        return eye(x + i, j, z + k)

    y = -105 if kind == "coupe" else -125
    footprint(g, pt)
    tyres(g, eye, pt, -109)
    hood(g, eye, pt, cab, color, reverse, y, enamel)
    if not cab or eye.theta <= math.radians(70):
        tyres(g, eye, pt, 103, glint=LEMON if cab else None)
    # Wrap the windows and the roof around the same pair of shoulders.
    low, high, back, end = (-127, 206, -61, 115) if reverse else (-216, 142, -127, 74)
    roof = -211 if cab else -182
    if kind == "van":
        low, high, back, end = (-227, 291, -150, 270) if reverse else (-290, 221, -253, 156)
        roof = -234
    brush = pen(g, pt)
    glass = paint.linear(pt(0, roof, 85), pt(0, y, 100), [
        (0, NIGHT), (0.63, "#392442FF"), (1, "#29182DFF")
    ])
    if kind == "van":
        brush(NIGHT, (low, y, 98), (back, roof, 75), (end, roof, -63),
              (high, y, -101), (high, y, 103))
    side_window = brush(glass, (low, y, 99),
          (back - 9, roof - 4, 90, back, roof + 8, 76),
          (end, roof - 7, 91, end, roof + 7, 76),
          (high - 4, y - 33, 97, high, y - 4, 97),
          (high - 19, y + 3, 115, low + 15, y + 8, 109, low, y, 99))
    if cab:
        pigment.pin(g, pigment.INDIGO, [
            pt(low-25, roof-26, 81), pt(high+24, roof-26, 81),
            pt(high+24, y+19, 106), pt(low-25, y+19, 106)
        ], opacity=.64, mask=side_window)
    screen = brush(paint.linear(pt(high, y, -80), pt(high, y, 100), [
        (0, "#5B3764FF"), (0.58, "#261C43FF"), (1, "#121127FF")
    ]), (high, y, 100),
          (high, y - 21, 101, end + 24, roof + 11, 82, end - 5, roof, 71),
          (end, roof, -74), (high, y - 20, -100, high, y + 1, -100),
          (high + 17, y + 10, -86, high + 7, y + 14, 71, high, y, 100))
    if cab:
        pigment.pin(g, pigment.INDIGO, [
            pt(end-14, roof-14, -114), pt(high+24, y+19, -114),
            pt(high+24, y+19, 116), pt(end-14, roof-14, 116)
        ], opacity=.68, mask=screen)
    if kind == "van":
        a, b = (-99, high) if reverse else (low, 53)
        brush(mix(color, NIGHT, 0.2), (a, y, 103), (b, y, 99),
              (end - 9 if reverse else b, roof + 3, 84), (back if not reverse else a, roof, 84))
    else:
        brush(color, (high - 14, y + 1, 102),
              (high - 12, y - 27, 96, end - 6, roof + 11, 79, end - 16, roof + 3, 75),
              (end + 2, roof + 1, 75), (high + 8, y - 33, 94, high, y + 1, 100))
        brush(color, (-22, y + 3, 104), (-28, roof + 5, 87), (-16, roof + 4, 88), (-11, y + 4, 104))
        brush("#74649260", (low + 20, y - 2, 102),
              (back, roof + 18, 75, back + 26, roof + 7, 80),
              (back + 70, roof + 9, 77), (back + 49, y, 109))
    if cab:
        shift = 41 * math.cos(2 * eye.theta) + 15 * math.sin(travel / 245)
        # A passing window rolls across the raked glass. The cut line of
        # the windscreen stays still while this second sheet travels.
        reflection = g.group()
        reflection.mask().path(screen)
        sweep = pen(reflection, pt)
        stripe = sweep("#A386AE84", (end + 9, roof + 10, shift - 30),
              (end + 14, roof + 12, shift + 28),
              (high + 3, y - 22, shift + 32, high + 8, y + 6, shift - 1),
              (high + 7, y + 7, shift - 44), (high, y - 7, shift - 6, end + 9, roof + 10, shift - 30))
        pigment.pin(reflection, pigment.INDIGO, [
            pt(end-2, roof-5, shift-57), pt(high+17, y+20, shift-57),
            pt(high+17, y+20, shift+39), pt(end-2, roof-5, shift+39)
        ], opacity=.42, mask=stripe)
        sweep("#FFDCA289", (end+8, roof+2, shift-42), (end+10, roof+3, shift-38),
              (high-6, y-18, shift-31, high+7, y+8, shift-58),
              (high-3, y-8, shift-39, end+8, roof+2, shift-42))
        # A patch of passing window light breaks up on the dusty paint.
        brush("#FFE58B50", (high + 7, y + 7, shift - 39), (high + 8, y + 6, shift + 5),
              (206, y - 13, shift + 2, 227, y, shift + 7),
              (211, y, shift - 11), (266, y, shift + 4),
              (255, y, shift - 5), (227, y - 11, shift - 28, 180, y - 1, shift - 27))
    top = paint.linear(pt(back, roof, -88), pt(end, roof, 89), [
        (0, mix(color, PEARL, 0.21)), (0.44, color), (1, mix(color, NIGHT, 0.12))
    ])
    canopy = brush(top, (back - 23, roof + 14, 55),
          (back - 6, roof - 5, -94, back - 1, roof - 1, -84),
          (back + 51, roof - 9, -94, end - 24, roof - 5, -92, end + 9, roof, -81),
          (end + 38, roof + 18, -61, end + 24, roof, 69, end + 3, roof + 5, 78),
          (end - 23, roof - 3, 92, back + 21, roof - 4, 97, back - 23, roof + 14, 55))
    pigment.pin(g, pigment.cut(enamel, (45, 108, 558, 492)) if cab else enamel, [
        pt(back-38, roof, -112), pt(end+52, roof, -112),
        pt(end+52, roof, 116), pt(back-38, roof, 116)
    ], opacity=.55, mask=canopy, turn=2)
    if cab:
        brush("#FFDE7892", (back - 11, roof, -5), (back + 23, roof - 8, -56),
              (back + 2, roof, -37), (back + 14, roof + 2, -62),
              (back + 63, roof, -79), (back + 24, roof, -82), (back + 2, roof, -68))
        # Sign stays level. The feet land on this same surface at LAND.
        r = ROOF[1]
        brush("#91203675", (-53, -210, -31), (62, -210, 20),
              (60, -211, 71, -47, -213, 81, -111, -211, 54),
              (-137, -210, 25, -96, -210, -3, -53, -210, -31))
        brush("#783129FF", (-76, -209, 17), (-72, r, 28, -47, r, 27),
              (35, r, 28), (75, r, 32, 73, -211, 11),
              (50, -207, 41, -48, -207, 49, -76, -209, 17))
        brush("#C45724FF", (42, r + 5, 26), (50, r, -22),
              (73, r - 5, -19, 86, -210, -13, 71, -209, 19),
              (62, -206, 28, 55, -207, 30), (56, r + 15, 29, 42, r + 5, 26))
        sign = brush("#FFEBB4FF", (-67, r + 9, 8),
              (-72, r - 3, -29, -56, r - 2, -32, -31, r - 2, -32),
              (55, r - 4, -34, 65, r, -23, 61, r + 6, 10),
              (58, r + 9, 33, 36, r + 4, 34, -19, r + 4, 32),
              (-51, r + 1, 31, -67, r + 5, 27, -67, r + 9, 8))
        pigment.pin(g, pigment.CREAM, [
            pt(-87, r, -52), pt(85, r, -52), pt(85, r, 54), pt(-87, r, 54)
        ], opacity=.55, mask=sign)
        brush("#FFAA4CFF", (-68, r + 6, 15), (-62, r + 4, 38, 38, r + 9, 35),
              (74, r + 8, 29, 59, r + 4, -23), (72, r + 19, 32, 53, r + 12, 36),
              (-56, r + 16, 39, -67, r + 13, 22))


def moving_van(g, eye, x, z):
    """A box truck with the signwriter's lettering on its near side."""
    from typesetting import set_line

    def pt(i, j, k):
        return eye(x + i, j, z + k)

    brush = pen(g, pt)

    axles = (-175, 463)
    footprint(g, pt, -320, 560, 130)
    tyres(g, eye, pt, -128, axles, 62)
    # The signwriter left parallel brush tracks on the roll-top truck.
    box = plane(g, pt(0, 0, 126), eye.u, eye.v)
    wash = paint.linear((-56, -453), (21, -43), [
        (0, "#C34C4DFF"), (0.22, "#9F2541FF"), (1, "#5B1238FF")
    ])
    board = ("M-318 -70 L-327 -379 Q-327 -408 -303 -410 "
             "Q-35 -418 291 -407 Q319 -406 319 -380 L323 -71 L543 -70 "
             "L541 -49 L-311 -50 Z")
    box.path(board, fill=wash)
    pigment.lay(box, pigment.VERMILION, (-336,-424,558,-44), opacity=.27, mask=board)
    box.path("M-319 -369 Q-325 -401 -298 -400 Q-132 -405 299 -395 "
             "Q-171 -396 -291 -395 Q-313 -396 -319 -369 Z "
             "M-297 -125 Q-9 -129 301 -120 L302 -115 Z",fill="#FFC17D99")
    roof = paint.linear(pt(0, -425, -126), pt(0, -393, 126), [
        (0, "#C9444AFF"), (0.34, "#CB4C4AFF"), (1, "#A82749FF")
    ])
    lid = brush(roof, (-319, -402, 122), (-322, -412, -130, -293, -413, -126),
          (158, -419, -136, 276, -407, -126, 309, -398, -120),
          (355, -384, -36, 312, -401, 123), (149, -415, 134, -288, -415, 120, -319, -402, 122))
    pigment.pin(g, pigment.WINE, [
        pt(-341, -406, -155), pt(368, -406, -155),
        pt(368, -406, 147), pt(-341, -406, 147)
    ], opacity=.47, mask=lid)
    brush("#5B1432FF", (313, -399, 125), (309, -398, -120),
          (328, -395, -122, 318, -66, -123), (321, -66, 126))
    cab = plane(g, pt(0, 0, 117), eye.u, eye.v)
    cab.path("M314 -61 L316 -223 Q315 -281 378 -272 "
             "L432 -271 Q491 -274 509 -168 C557 -161 579 -135 568 -61 Z", fill=wash)
    cab.path("M339 -163 L341 -218 Q339 -256 383 -248 L415 -249 "
             "Q469 -256 490 -160 Z", fill=NIGHT)
    cab.path("M352 -164 Q378 -250 412 -249 L436 -247 L376 -163 Z",fill="#59466DFF")
    brush(NIGHT, (443, -260, 111), (449, -273, -108),
          (487, -266, -125, 513, -164, -120), (504, -161, 118),
          (476, -246, 119, 443, -260, 111))
    brush("#96729561", (451, -249, 10), (452, -244, 55),
          (513, -164, 69), (511, -168, 39))
    brush(roof, (313, -252, 112), (309, -261, -92, 343, -269, -118),
          (466, -291, -148, 477, -254, -105), (497, -236, -19, 465, -253, 117),
          (341, -282, 126, 313, -252, 112))
    brush("#B13947FF", (499, -164, 117), (504, -174, -121),
          (571, -173, -119, 567, -116, -121), (568, -122, 106), (565, -159, 117, 499, -164, 117))
    brush("#F6816180", (502, -163, 100), (559, -178, 78, 565, -136, 107),
          (551, -159, 97, 502, -163, 100))
    brush("#611632FF", (564, -134, 117), (564, -149, -121), (562, -66, -119), (562, -61, 117))
    for side in (-86, 86):
        plane(g, pt(564, -106, side), eye.w, eye.v).circle(at=(0, 0), r=13, fill="#FFCE80FF")
    tyres(g, eye, pt, 108, axles, 62)
    set_line(box, "PRODUCTION DESIGN", (0, -337), font="Futura", size=41, tracking=4, fill=LEMON)
    for line, y in (("HENRIK", -250), ("SOLBERG", -166)):
        set_line(box, line, (0, y), font="Futura", weight=700, size=88, tracking=8, fill=PEARL)
