"""Perspective for the six-month move. Only the orbit lies in the tilted plane.

The Sun and both Earth drawings face the lens. Roll the whole view around
the Sun and tip it about the diameter joining the two observing positions.
Frame numbers here are local to the-ruler.nothing (film frame minus 960).
"""

from dataclasses import dataclass
from math import asin, atan2, cos, degrees, pi, radians, sin, sqrt, tau

from nothing import paint

from . import globe, starfield
from .camera import thin

LEAVE, START, FINISH, LAND = 1056, 1104, 1240, 1252
MID = (START + FINISH) // 2
PULLBACK = 1199
PAN = (536, -50)  # In the tilted drawing's coordinates
MAX_TILT = 85
SPIN_IN, SPIN_OUT = 1086, LAND
NORTH = -13
FIRST, SECOND = "#91D8FFFF", "#FFCE66FF"
RECALL, COMPARE, BOTH = 1226, 1260, 1290


def ease(frame, first, last):
    t = min(1, max(0, (frame - first) / (last - first)))
    return t*t*(3 - 2*t)


def semiaxes(radius, tilt, depth):
    """Foreshortened and transverse radii of a circle in perspective."""
    q = 1 - depth**2
    return radius * cos(tilt) / q, radius / sqrt(q)


def sampled_track(prop, start, samples, error):
    last = len(samples) - 1
    frames = thin(samples, 0, last, error) + [last]
    keys = [(start+i, round(samples[i], 6)) for i in frames]
    prop.linear([(0, keys[0][1]), *keys], fill="freeze")


@dataclass(frozen=True)
class View:
    frame: int

    @property
    def push(self):
        # Stay at the scale of the two viewpoints for the comparison.
        return ease(self.frame, LEAVE, 1137) * (1 - .5*ease(self.frame, PULLBACK, LAND))

    @property
    def crossing(self):
        return ease(self.frame, MID-46, MID) * (1 - ease(self.frame, MID, MID+46))

    @property
    def bank(self):
        return ease(self.frame, LEAVE, 1124) * (1 - .59*ease(self.frame, 1202, LAND))

    @property
    def phase(self):
        # Ease into and out of the six-month trip. Give the foreground
        # passage more screen time to compensate for foreshortening.
        length = FINISH - START
        f = min(length, max(0, self.frame - START))
        edge = min(f, length-f)
        t = (edge**2 / 20 if edge < 10 else edge-5) / (length-10)
        u = t if f <= length/2 else 1-t
        return pi*u + .18*sin(tau*u)

    @property
    def tilt(self):
        return radians(57*self.push + (MAX_TILT-57)*self.crossing)

    @property
    def depth(self):
        # Orbit radius as a fraction of camera distance, projected along z.
        return self.distance_ratio * sin(self.tilt)

    @property
    def distance_ratio(self):
        return .33*self.push + .24*self.crossing

    @property
    def terminator(self):
        # Viewing direction dotted with the direction away from the Sun.
        z = sin(self.phase)*sin(self.tilt)
        q = self.distance_ratio
        return (z-q) / sqrt(1+q*q-2*z*q)

    @property
    def radius(self):
        return 1 + 2.82*self.push + .87*self.crossing

    @property
    def roll(self):
        return -74*self.bank - 10*self.crossing

    @property
    def body(self):
        return 1 + .75*self.push + .36*self.crossing

    @property
    def pan_x(self):
        # Lead the planet, then let it overtake us on the near arc.
        return (PAN[0] + 75*cos(self.phase))*self.push

    @property
    def pan_y(self):
        return PAN[1]*self.push + 120*self.crossing**2 - 58*ease(self.frame, 1202, LAND)

    @property
    def star_offset(self):
        return self.pan_x/3, self.pan_y/3 + 36*self.bank

    def observer(self, r, side):
        """Earth at either observing date, in the tilted drawing."""
        y = side*r*self.radius
        return self.pan_x - y*sin(radians(self.roll)), self.pan_y + y*cos(radians(self.roll))

    def project(self, phase):
        """Return x, y in orbit radii, and the magnification at this depth."""
        m = 1 / (1 - self.depth * sin(phase))
        return -self.radius * m * cos(self.tilt) * sin(phase), -self.radius * m * cos(phase), m

    def ellipse(self):
        """Centre offset and semiaxes of the perspective image of a circle."""
        a, b = semiaxes(self.radius, self.tilt, self.depth)
        return -a * self.depth, a, b

    def angle(self, phase):
        """Angle along the *projected* ellipse, measured from twelve o'clock."""
        phi = atan2(sin(phase) - self.depth, sqrt(1 - self.depth**2) * cos(phase))
        return phi + tau if phase > pi/2 and phi < 0 else phi

    @property
    def travel(self):
        return (self.angle(self.phase) + asin(self.depth)) / tau

    @property
    def facing(self):
        x, y, _ = self.project(self.phase)
        return degrees(atan2(x, -y))


def bearings(star, r, tilt, reach):
    """Draw each observation from Earth to Vega in the star's local frame."""
    a = radians(tilt)
    for side, colour, name, draws in [
        (-1, FIRST, "first-bearing", [(1038, 1072), (RECALL, LAND)]),
        (1, SECOND, "second-bearing", [(COMPARE, BOTH)]),
    ]:
        start = draws[0][0]
        samples = []
        for f in range(start, BOTH+1):
            v = View(f)
            ex, ey = v.observer(r, side)
            sx, sy = v.star_offset
            x, y = ex - reach - sx, ey - sy
            progress = ease(f, *(draws[-1] if f >= RECALL else draws[0]))
            samples.append((x*cos(a)-y*sin(a), x*sin(a)+y*cos(a), progress))

        beam = star.group(name=name)
        if side < 0:
            beam.opacity.linear([(0, 1), (1094, 1), (1116, 0), (RECALL-1, 0),
                                 (RECALL, 1)], fill="freeze")
        for width, pigment in [(12, colour[:7]+"21"), (3.5, colour)]:
            line = beam.line((samples[0][0], samples[0][1]), (0, 0))
            for axis, i in [(line.x1, 0), (line.y1, 1)]:
                sampled_track(axis, start, [s[i] for s in samples], .18)
            stroke = line.stroke(pigment, width=width, cap="round", end=0)
            sampled_track(stroke.end, start, [s[2] for s in samples], .0004)
        point = beam.group(name=name+"-glint")
        for axis, i in [(point.x, 0), (point.y, 1)]:
            sampled_track(axis, start, [s[i]*(1-s[2]) for s in samples], .3)
        glints = [(0, 0)]
        for t, end in draws:
            glints.extend([(t, 0), (t+5, 1), (end, 1), (end+7, 0)])
        point.opacity.linear(glints, fill="freeze")
        point.circle(at=(0, 0), r=36, fill=paint.radial((0, 0), 36, [
            (0, "#FFFFEAFF"), (.19, colour), (.5, colour[:7]+"5B"), (1, colour[:7]+"00")
        ]))
        point.circle(at=(0, 0), r=5, fill="#FFFCEDFF")


def animate(sky, r, tilt, star, anchor, reach):
    """Author sparse 2D tracks. The sightlines stay in the original drawing."""
    views = [View(f) for f in range(LEAVE, LAND + 1)]

    def track(prop, value, error=.25):
        sampled_track(prop, LEAVE, [value(v) for v in views], error)

    def scale(group, value):
        for axis in group.scale_x, group.scale_y:
            track(axis, value, .0015)

    camera = sky.group(name="over-the-orbit")
    track(camera.x, lambda v: v.pan_x)
    track(camera.y, lambda v: v.pan_y)
    track(camera.rotation, lambda v: v.roll, .03)

    # Carry the distant star through a third of the pan. Ease its name
    # away from the top edge as the orbit banks beneath it.
    track(star.x, lambda v: v.star_offset[0])
    track(star.y, lambda v: v.star_offset[1])
    # The night sky turns about Vega, sharing its motion. The train
    # remains on the original horizon beneath the painted sky.
    heavens = star.group(name="beyond-the-lake")
    track(heavens.opacity, lambda v: ease(v.frame, LEAVE, 1108), .003)
    track(heavens.rotation, lambda v: -5*v.bank - 2*v.crossing, .015)
    scale(heavens, lambda v: 1 + .106*v.push + .054*v.crossing)
    starfield.draw(heavens.group(at=(960-anchor[0], 540-anchor[1])))
    bearings(star, r, tilt, reach)

    def projection(name):
        ring = camera.group(name=name)
        track(ring.x, lambda v: r*v.ellipse()[0], .08)
        track(ring.scale_x, lambda v: v.ellipse()[1], .001)
        track(ring.scale_y, lambda v: v.ellipse()[2], .001)
        return ring

    # The far half goes behind the Sun. The half that Earth travels
    # has to cross its disc on the camera side.
    far = projection("behind-the-sun")
    orbit = far.circle(at=(0, 0), r=r).stroke("#ADC5EEA6", width=2.5)
    track(orbit.width, lambda v: 2.5 - 1.37*v.push, .01)

    centre = camera.group(name="sun")
    scale(centre, lambda v: .85 + 1.64*v.push + 1.21*v.crossing)
    track(centre.rotation, lambda v: -tilt - v.roll, .03)
    centre.sequence("art/sun.nothing", at=(-320, -320), start=0, duration=2400)

    ring = projection("projected-orbit")
    trail = ring.group(name="halfway-round")
    track(trail.rotation, lambda v: degrees(asin(v.depth)), .022)
    # Trim in the circle's own coordinates. The ellipse's centre is no
    # longer the Sun, so half a year need not occupy half the projected path.
    c = .55228475 * r
    path = trail.path(f"M0 {-r} C{-c} {-r} {-r} {-c} {-r} 0 C{-r} {c} {-c} {r} 0 {r} "
                      f"C{c} {r} {r} {c} {r} 0 C{r} {-c} {c} {-r} 0 {-r}")
    line = path.stroke("#FFE499FF", width=3, cap="round", end=0)
    track(line.end, lambda v: v.travel, .00012)
    track(line.width, lambda v: 3 - 1.43*v.push, .012)

    # Five marks divide the journey between the two observations into
    # six months. Each mark travels with the orbit after the Earth passes it.
    for month in range(1, 6):
        phase = pi * month/6
        tick = camera.group(name=f"month-{month}")
        track(tick.x, lambda v: r*v.project(phase)[0], .15)
        track(tick.y, lambda v: r*v.project(phase)[1], .15)
        scale(tick, lambda v: (.58 + .57*v.push)*v.project(phase)[2])
        track(tick.opacity, lambda v: ease(v.phase, phase-.04, phase+.035), .0001)
        tick.circle(at=(0, 0), r=10, fill=paint.radial((0, 0), 10, [
            (0, "#FFD96DC2"), (.36, "#FFAD2F62"), (1, "#F3A32300")
        ]))
        tick.circle(at=(0, 0), r=3.9, fill="#9C592AFF")
        tick.circle(at=(0, 0), r=2.9, fill="#FFF4C8FF")

    past = camera.group(name="first-view")
    track(past.y, lambda v: -r*v.radius)
    scale(past, lambda v: v.body*(1 - .19*ease(v.frame, START, START+36)*v.push))
    past.circle(at=(0, 0), r=36, fill="#0A1740FF").stroke("#94CDFFFF", width=1.35)
    memory = past.group(name="earlier-earth")
    track(memory.rotation, lambda v: NORTH - tilt - v.roll, .03)
    memory.opacity.linear([(0, 0), (START - 8, 0), (START, .74), (START + 24, .48),
                           (RECALL-8, .48), (RECALL+4, .95), (COMPARE+10, .74)], fill="freeze")
    globe.surface(memory, SPIN_IN, SPIN_OUT, hold=START)

    earth = camera.group(name="six-month-journey")
    track(earth.x, lambda v: r*v.project(v.phase)[0], .08)
    track(earth.y, lambda v: r*v.project(v.phase)[1], .08)
    track(earth.rotation, lambda v: v.facing, .055)
    scale(earth, lambda v: v.body*v.project(v.phase)[2])
    planet(earth, views, track, tilt)
    for body, t, colour in [(past, RECALL, FIRST), (earth, COMPARE, SECOND)]:
        ring = body.group(name="date-"+str(t))
        ring.opacity.linear([(0, 0), (t-6, 0), (t+4, 1), (t+22, .84)], fill="freeze")
        for axis in ring.scale_x, ring.scale_y:
            axis.linear([(0, .81), (t-6, .81), (t+4, 1.10), (t+11, 1)], fill="freeze")
        ring.circle(at=(0, 0), r=44).stroke(colour, width=2.1)


def dusk(t):
    """Upper hemisphere closed by the projected great circle at sunset."""
    r = globe.RADIUS
    c = .55228475 * r
    y, h = round(t*r, 3), round(t*c, 3)
    return (f"M{-r} 0 C{-r} {-c} {-c} {-r} 0 {-r} C{c} {-r} {r} {-c} {r} 0 "
            f"C{r} {h} {c} {y} 0 {y} C{-c} {y} {-r} {h} {-r} 0Z")


def planet(earth, views, track, tilt):
    """Keep north steady while the Sun-facing edge sweeps around the disc."""
    def axis(v):
        return NORTH - tilt - v.roll - v.facing

    globe_view = earth.group(name="the-blue-hour")
    globe_view.circle(at=(0, 0), r=54, fill=paint.radial((0, 0), 54, [
        (0, "#193196FF"), (.60, "#2B7FFFDC"), (.66, "#458AFF90"),
        (.75, "#368DF731"), (1, "#06238D00"),
    ]))
    world = globe_view.group(name="atlantic")
    track(world.rotation, axis, .04)
    globe.surface(world, SPIN_IN, SPIN_OUT)

    # Paint four overlapping bands of twilight. Their common local +y
    # axis points to the Sun, independent of the spin of the continents.
    twilight = globe_view.group(name="twilight")
    track(twilight.opacity, lambda v: .24 + .76*v.push, .005)
    for softness, colour in [(.12, "#19388747"), (.04, "#10245865"),
                             (-.04, "#06184169"), (-.12, "#040E3950")]:
        samples = [min(1, v.terminator+softness) for v in views]
        frames = thin(samples, 0, len(samples)-1, .006) + [len(samples)-1]
        keys = [(LEAVE+i, dusk(samples[i])) for i in frames]
        shadow = twilight.path(keys[0][1], fill=colour)
        shadow.d.linear(keys, fill="freeze")

    night = globe_view.group(name="coastal-lights")
    track(night.rotation, axis, .04)
    coast_lights(night, views, axis, SPIN_IN, SPIN_OUT)

    # Scattered light in the thin shell. One broad wash, then the narrow
    # white-hot edge that comes into view in front of the Sun.
    globe_view.circle(at=(0, 0), r=36, fill=paint.radial((0, 0), 36, [
        (0, "#1248BA00"), (.68, "#082B8000"), (.93, "#5588E43D"),
        (.975, "#78CDFFA0"), (1, "#B2F4FFE8")
    ]))
    glow = globe_view.group(name="sunrise")
    track(glow.opacity, lambda v: .36 + .64*v.crossing, .01)
    dawn = glow.group(name="light-over-the-limb", at=(0, 35.5))
    track(dawn.opacity, lambda v: ease(v.terminator, .82, 1), .01)
    dawn.circle(at=(0, 0), r=25, fill=paint.radial((0, 0), 25, [
        (0, "#FFFAD9F8"), (.19, "#FFDA7EAE"), (.47, "#FF984545"), (1, "#FFAE4000")
    ]))
    dry = dawn.path("M-11 -1.8 Q0 2 11 -1.8").stroke("#FFF6AEF0", width=4.7)
    dry.brush("art/brushes/wash.png", widths=(.05, .9, 1, .71, .05))
    for tip, width, pigment, d in [
        ("wash", 9, "#8EBFFF8D", "M-36 -8 C-44 34 20 64 37 1"),
        ("filbert", 4, "#8DF6FEF0", "M-35 6 C-30 46 26 48 36 5"),
        ("drag", 2.4, "#FFFADFFF", "M-26 24 Q-5 46 25 26"),
        ("wash", 3.4, "#FFE5A6FF", "M-21 29 Q-3 42 18 31"),
        ("filbert", 1.2, "#FFFDE0FF", "M-20 31 Q-8 38 5 36"),
    ]:
        glow.path(d).stroke(pigment, width=width).brush(
            f"art/brushes/{tip}.png", widths=(.04, .93, 1, .76, .04))


def coast_lights(night, views, axis, first, last):
    """Bring up a few lights along the Atlantic as each coast turns away."""
    halo = paint.radial((0, 0), 1.8, [(0, "#FFE3A5E6"), (.29, "#FFB6428C"), (1, "#FF7D1600")])
    for lon, lat, size in [
        (-74, 41, 1), (-71, 42, .6), (-76, 39, .72), (-80, 26, .69),
        (-87, 42, .86), (-84, 34, .49), (-73, 46, .58), (-66, 18, .46),
        (-47, -24, .95), (-43, -23, .78), (-58, -34, .99), (-56, -35, .46),
        (-39, -13, .58), (-35, -8, .5), (-72, -33, .57), (-77, -12, .8),
        (0, 51, .87), (2, 49, .72), (5, 52, .64), (-4, 40, .65), (-9, 39, .42),
    ]:
        light = night.group(scale=(size, size))
        light.circle(at=(0, 0), r=1.8, fill=halo)
        light.circle(at=(0, 0), r=.23, fill="#FFF4BDFF")
        light.path("M-.94 .52 l.3 -.24 .11 .22Z M.52 -.42 l.1 .26 .23 -.3Z "
                   "M-.36 -.56 l-.29 -.12 .18 .31Z M.3 .45 l.47 -.22 -.31 .43Z",
                   fill="#FFD084F5")
        xs, ys, powers = [], [], []
        for v in views:
            point = globe.position(lon, lat, v.frame, first, last)
            if point is None:
                xs.append(xs[-1] if xs else 0)
                ys.append(ys[-1] if ys else 0)
                powers.append(0)
                continue
            x, y = point
            a = radians(axis(v))
            # Of the point's three coordinates, y faces the light source
            # in the drawing and z faces the camera.
            sunward = x*sin(a) + y*cos(a)
            z = sqrt(max(0, globe.RADIUS**2 - x*x - y*y))
            t = v.terminator
            darkness = t*z - sqrt(max(0, 1-t*t))*sunward
            xs.append(x)
            ys.append(y)
            powers.append(ease(darkness, 1, 12) * ease(z, 1, 8) * v.push)
        for prop, samples, error in [(light.x, xs, .07), (light.y, ys, .07), (light.opacity, powers, .025)]:
            sampled_track(prop, LEAVE, samples, error)
