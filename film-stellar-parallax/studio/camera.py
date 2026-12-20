"""Match an illustrated cuff on two planes of the aisle camera.

The hand lives in the perspective scene. Its wrist is also the end of a
continuous piece of cloth painted on the nearer passenger. Project once
per exposure, then retain only the keys needed for a subpixel match.
"""

from bisect import bisect_right
from xml.etree import ElementTree as ET

from nothing.animation import Spline

from . import beats

SEAT = (96, 95)
MAGNIFICATION = 1.01
WRIST = (860, 440)  # bind point in the sweater drawing
HAND_ORIGIN = (920, 160)  # nail in inside-hand.nothing
TIP_SCALE = .747   # inside-hand units per brush unit
BIND_SCALE = .25   # sweater units per brush unit
# The cuff drops below the frame as she turns to the glass.
VISIBLE = ((0, beats.NEAR), (beats.BACK, 254), (468, beats.CLOSE))


def progress(u, ease):
    """Evaluate the outgoing timing curve in the native camera drawing."""
    if ease == 'hold':
        return 0.
    if ease == 'linear' or u == 0:
        return u

    def cubic(t, a, b):
        return 3*t*(1-t)*((1-t)*a + t*b) + t**3

    lo, hi = 0., 1.
    for _ in range(24):
        t = (lo + hi) / 2
        if cubic(t, ease.x1, ease.x2) < u:
            lo = t
        else:
            hi = t
    return cubic((lo + hi) / 2, ease.y1, ease.y2)


class Curve:
    """One column of acting beats drives both an SDK track and the projection."""

    def __init__(self, rows, column=1, default=beats.EASE):
        self.values = [(row[0], row[column]) for row in rows]
        self.frames = [t for t, _ in self.values]
        self.ease = [row[-1] if isinstance(row[-1], (str, Spline)) else default
                     for row in rows[:-1]]

    def apply(self, prop):
        prop.animate(self.values, ease=self.ease, fill="freeze")

    def __call__(self, frame):
        i = bisect_right(self.frames, frame) - 1
        if i < 0:
            return self.values[0][1]
        a, x = self.values[i]
        if i == len(self.ease):
            return x
        b, y = self.values[i + 1]
        return x + (y - x) * progress((frame-a)/(b-a), self.ease[i])

    @classmethod
    def read(cls, node, attribute):
        """Read an authored track, leaving the source drawing in the artist's hands."""
        track = node.find(f'animate[@attributeName="{attribute}"]')
        if track is None:
            raise ValueError(f"Expected {attribute} keys on {node.get('id', node.tag)}")
        rows = []
        for key in track:
            ease = key.get("ease", "linear")
            if ease == "spline":
                ease = Spline(*map(float, key.attrib["keySplines"].split()))
            rows.append((int(key.attrib["frame"]), float(key.attrib["value"]), ease))
        return cls(rows)


def thin(samples, first, last, tolerance):
    """Return the required frames of a linear approximation within tolerance."""
    a, b = samples[first], samples[last]
    if last <= first + 1:
        return [first]

    def error(f):
        chord = a + (b-a) * ((f-first)/(last-first))
        return abs(samples[f] - chord)

    split = max(range(first+1, last), key=error)
    if error(split) <= tolerance:
        return [first]
    return thin(samples, first, split, tolerance) + thin(samples, split, last, tolerance)


class Aisle:
    def __init__(self, root, wrist):
        # The native perspective camera remains editable in its owning scene.
        source = ET.parse(root / "art/reach.nothing").getroot()
        lens, plane = source.find("camera"), source.find("plane")
        self.center = (int(source.get("width"))/2, int(source.get("height"))/2)
        self.focal = (2 * self.center[0] * float(lens.get("focal-length-mm"))
                      / float(lens.get("sensor-width-mm")))
        drawing = plane.find("sequence")
        scale = float(drawing.get("scale-x"))
        if scale != float(drawing.get("scale-y")):
            raise ValueError("Keep the hand scale uniform in art/reach.nothing")
        self.units = TIP_SCALE * scale
        self.offset = tuple(float(drawing.get("translate-"+axis)) + scale*origin
                            for axis, origin in zip("xy", HAND_ORIGIN))
        self.camera = [Curve.read(lens, 'position-'+axis) for axis in 'xyz']
        self.hand = [Curve.read(plane, 'translate-'+axis) for axis in 'xyz']
        self.truck, self.rise, self.zoom = [Curve(beats.SEAT, i, beats.MOVE) for i in (1, 2, 3)]
        self.wrist = [Curve(wrist, i) for i in (1, 2, 3)]
        self.fold = Curve(beats.FOLD)
        self.width = Curve(beats.WIDTH)
        self.length = Curve(beats.LENGTH)

    def seat(self, t):
        return (SEAT[0] + MAGNIFICATION*self.truck(t), SEAT[1] + MAGNIFICATION*self.rise(t),
                MAGNIFICATION*self.zoom(t))

    def project(self, t):
        """Cuff centre on screen and pixels per brush unit at that depth."""
        x, y, z = (v(t) for v in self.camera)
        px, py, pz = (v(t) for v in self.hand)
        scale = self.focal / (z - pz)
        xw, yw, _ = self.wrist
        return (self.center[0] + scale*(px - x + self.offset[0] + self.units*xw(t)),
                self.center[1] + scale*(py - y + self.offset[1] + self.units*yw(t)), scale*self.units)

    def bind(self, t):
        x, y, scale = self.project(t)
        tx, ty, zoom = self.seat(t)
        ratio = scale / (zoom * BIND_SCALE)
        return ((x-tx)/zoom - WRIST[0], (y-ty)/zoom - WRIST[1],
                self.wrist[2](t) + self.fold(t), ratio*self.width(t), ratio*self.length(t))

    def attach(self, bone):
        samples = {t: self.bind(t) for start, stop in VISIBLE for t in range(start, stop+1)}
        for axis, prop in enumerate((bone.x, bone.y, bone.rotation, bone.scale_x, bone.scale_y)):
            values = {t: v[axis] for t, v in samples.items()}
            keys = []
            for start, stop in VISIBLE:
                tolerance = (.12, .12, .06, .0015, .0009)[axis]
                frames = thin(values, start, stop, tolerance) + [stop]
                keys.extend((t, round(values[t], 6)) for t in frames)
            prop.linear(keys, fill="freeze")
