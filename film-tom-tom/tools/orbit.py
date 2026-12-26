"""A moving camera on the wire between the attic and the marquee.

Use a pinhole projection for the rooftops, lamp standards and cable. Keep
the drawing of the mouse in the plane of focus. Its joints turn with the
same bearing as the camera and the animation remains two-dimensional.
"""

import math

import high_wire
import pigment

from common import CROSSING, INK
from cutouts import place
from rat_motion import MOON
from transitions import ease

START, STOP = 701, 706 + CROSSING
LENGTH = 16 * (CROSSING + 20) + 640
DELTA = LENGTH - 720


def sag(x):
    t = min(1, max(0, x / LENGTH))
    return 398 * t * (1 - t)


def grade(x):
    """Local slope at the foot of the runner."""
    return 398 / LENGTH * (1 - 2 * x / LENGTH)


def distance(k):
    """Ease down from the jump and run out at the same speed at the far end."""
    u, v = min(k, 16), max(k - (CROSSING - 14), 0)
    # 16 units per frame on the open wire and 36 at either end.
    return 16 * k + 20 * u - 0.625 * u * u + min(v, 20) ** 2 / 2 + max(0, v - 20) * 20


def bearing(f):
    # A constant angular speed through the two end-on views. The camera
    # tangentially joins and leaves the previous side-on travelling shot.
    t = max(0, min(1, (f - 709) / (STOP - 713)))
    r = 0.156
    turn = t * t / (2 * r) if t < r else (1 - r - (1 - t) ** 2 / (2 * r) if t > 1 - r else t - r / 2)
    return math.tau * turn / (1 - r)


class Camera:
    def __init__(self, f, scale, sx, sy):
        self.x = distance(f - 700)
        self.y = sag(self.x)
        self.yaw = bearing(f)
        self.c, self.s = math.cos(self.yaw), math.sin(self.yaw)
        self.cx, self.cy = sx, sy
        self.focal = 1140
        self.radius = self.focal / scale
        self.pitch = 0.18 * min(1, abs(self.s) * 2.5)

    def view(self, x, y, z):
        dx, dy = x - self.x, y - self.y
        d = dx * self.s + z * self.c
        return dx * self.c - z * self.s, dy + self.pitch * d, self.radius - d

    def project(self, p):
        x, y, d = p
        return self.cx + self.focal * x / d, self.cy + self.focal * y / d

    def face(self, g, pts, color):
        # Clip at the near plane before dividing so neither rail folds
        # backwards through the lens in the two end-on views.
        ring = [self.view(*p) for p in pts]
        out = []
        near = self.radius * 0.16
        for a, b in zip(ring[-1:] + ring[:-1], ring):
            if (a[2] < near) != (b[2] < near):
                t = (near - a[2]) / (b[2] - a[2])
                out.append(self.project(tuple(u + (v - u) * t for u, v in zip(a, b))))
            if b[2] >= near:
                out.append(self.project(b))
        if len(out) < 3:
            return
        xs, ys = zip(*out)
        if min(xs) < 1930 and max(xs) > -10 and min(ys) < 1090 and max(ys) > -10:
            g.polygon(out, fill=color)

    def strip(self, g, y, z, h, width, color):
        points = [x * LENGTH / 120 for x in range(121)]
        far = [(x, sag(x) + y, z) for x in points]
        near = [(x, sag(x) + y + h, z + width) for x in reversed(points)]
        self.face(g, far + near, color)

    def wire_paint(self, g):
        # Pin the wash to short lengths of the sagging wire. The strokes
        # follow its foreshortening and turn edge-on with the ribbon.
        opacity = .79 * ease(abs(self.c)/.24)
        if not opacity:
            return
        for i in range(40):
            a, b = i*LENGTH/40, (i+1)*LENGTH/40
            corners = [self.view(x, sag(x)+y, 0) for x, y in
                       ((a, 1), (b, 1), (b, 17.7), (a, 17.7))]
            if min(v[2] for v in corners) < self.radius*.16:
                continue
            quad = [self.project(v) for v in corners]
            xs, ys = zip(*quad)
            if min(xs) > 1930 or max(xs) < -10 or min(ys) > 1090 or max(ys) < -10:
                continue
            top = 17 + (i*67) % 469
            band = pigment.cut(pigment.CARBON, (642, top, 1240, top+118))
            pigment.pin(g, band, quad, opacity=opacity)
            u = (b-a)/10
            at = a + u*(.5+i*7%4)
            self.face(g, [(x, sag(x)+y, 0) for x, y in
                          ((at, 1.2), (at+4*u, 1), (at+u, 2.2), (at+1.5*u, 2.5), (at, 4))],
                      "#FF925346")

    def wire(self, g):
        # Turn the black ribbon edge-on at the same rate as the mouse.
        # Its narrow upper edge keeps the silhouette clear end-on.
        self.strip(g, 0, 0, 18, 0, INK)
        self.wire_paint(g)
        self.strip(g, 0, -4, 0, 8, "#593048FF")
        self.strip(g, 0, 0, 1.8, 0, "#A5504DFF")


def panorama(g, cam, f):
    """The nearer roofs travel on their own arcs."""
    # The express lane of the camera crosses a row of chimneys and dormers.
    # Avoid filling the clear band of sky in which the silhouette reads.
    sink = 920 * (1 - ease((f - 707) / 17) * ease((STOP - 1 - f) / 15))
    high_wire.blocks(g, cam, f, sink)


def follow(g, f, skyline, attic, cinema, wire_runner):
    k = f - 700
    a = bearing(f)
    end = STOP - f
    # Frame the rat a little off centre in profile, head-on when the
    # camera is above the wire. Match the focal length at both joins.
    u = ease((k - 2) / 15)
    v = ease((end - 1) / 16)
    close = u * v
    z = (
        (3.43 - 0.06 * k) * (1 - u)
        + (2.86 + 0.1 * end) * u * (1 - v)
        + (4.53 + 2.68 * math.sin(a) ** 2) * close
    )
    sx = 960 - (151 * z * (1 - close) + 104 * close) * math.cos(a)
    sy = 835 - 143 * close + 22 * math.sin(a) + 69 * u * (1 - v)
    # Pull out ahead of the turn. The buildings, lamps and moon take
    # over the frame. Come close again just for the flying silhouette.
    profile = 1 - abs(math.sin(a))
    scale = 1.96 + 0.24 * profile + 1.15 * math.exp(-((f - 776) / 11)**2)
    z += (scale - z) * close
    sx += 208 * math.cos(a) * close
    sy += (44 - 135 * math.sin(a)**2) * close
    c = Camera(f, z, sx, sy)
    tx = c.x + 600 + (960 - sx) / z - DELTA * ease((k - 15) / (STOP - 730))
    ty = 864 + c.y - (sy - 540) / z
    skyline(g, 700 + min(k, 5), tx, ty, a)
    if a > 0 and a < math.tau:
        panorama(g, c, f)
        high_wire.landing(g, c, False)
        high_wire.landing(g, c, True)
    if k < 14:
        wall = place(g, (sx - (c.x + 600) * z, sy - (864 + c.y) * z), sx=z, sy=z)
        attic(wall, f)
        wall.path("M588 1146 L584 859 L623 862 L615 1160 Z", fill=INK)
    x = distance(776 - 700) - 44
    high_wire.support_post(g, c, x, sag(x))
    c.wire(g)
    if end <= 8:
        cinema(place(g, (sx - (c.x + 600 - DELTA) * z, sy - (864 + c.y) * z), sx=z, sy=z), f)
    slope = grade(c.x)
    # The mouse clears the post and lands on the brass accent. Place each
    # contact on the sloping wire. Tilting the whole cel towards the screen
    # would make the legs float on the end views.
    pose = place(g, (sx, sy - 65 * z * MOON.arc(f)), 0, z, z)
    wire_runner(pose, f, yaw=a, pitch=c.pitch, slope=slope, wire=True)
    high_wire.festoon(g, f)
