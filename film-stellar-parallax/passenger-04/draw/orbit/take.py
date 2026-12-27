"""Camera pass from the eye diagram to the two observations. Timings are local to the shot, at 24 fps."""

from pathlib import Path
from random import Random
from math import sin, cos, tau, pi, atan2, hypot, exp, log, degrees
import nothing as n
from nothing import paint
import globe
from globe import thin
from projection import convection, earth

N = 288
HOLD = 72  # Leave the nested Sun and Vega playing for the optional diagram.
frames = range(N)
page = n.Scene(1920, 1080, fps=24)


def curve(poses, logspace=False):
    # Shape preserving cubic, with a harmonic tangent through the intermediate poses.
    pairs = sorted(poses.items())
    xs = [x for x, y in pairs]
    ys = [log(y) if logspace else y for x, y in pairs]
    d = [(v - u) / (b - a) for a, b, u, v in zip(xs, xs[1:], ys, ys[1:])]
    vel = [0] + [0 if a * b <= 0 else 2 * a * b / (a + b) for a, b in zip(d, d[1:])] + [0]

    def at(t):
        i = sum(1 for x in xs if x <= t) - 1
        if i < 0 or i == len(xs) - 1:
            return pairs[i if i >= 0 else 0][1]
        h = xs[i + 1] - xs[i]
        u = (t - xs[i]) / h
        z = 1 - u
        y = (
            ys[i] * z * z * (1 + 2 * u)
            + ys[i + 1] * u * u * (1 + 2 * z)
            + h * z * u * (z * vel[i] - u * vel[i + 1])
        )
        return exp(y) if logspace else y

    return at


def track(prop, fn, err=0.06):
    if isinstance(fn, dict):
        fn = curve(fn)
    vals = [fn(f) for f in frames]
    keys = thin(vals, 0, N - 1, err) + [N - 1]
    prop.linear([(f, round(vals[f], 6)) for f in keys], fill="freeze")


def scale(g, fn):
    for p in [g.scale_x, g.scale_y]:
        track(p, fn, 0.0001)


def opacity(g, fn):
    track(g.opacity, fn, 0.0025)


def move(g, x, y):
    track(g.x, x)
    track(g.y, y)


def radial(g, x, y, r, stops):
    return g.circle(at=(x, y), r=r, fill=paint.radial((x, y), r, stops))


def mark(g, tip, pigment, width, d, widths=(0.06, 0.77, 1, 0.71, 0.04)):
    return g.path(d).stroke(pigment, width=width).brush("art/brushes/" + tip + ".png", widths=widths)


def path(q):
    return "M" + " L".join(f"{a:.2f} {b:.2f}" for a, b in q)


def qpath(q):
    return "M" + " Q".join(
        [f"{q[0][0]:.2f} {q[0][1]:.2f}", " ".join(f"{a:.2f} {b:.2f}" for a, b in q[1:])]
    )


def river(x):
    return -234 - 0.65 * x + 0.0001 * x * x + 32 * sin(0.006 * x + 1)


def space():
    rng = Random(786)
    page.rect(at=(960, 540), width=1920, height=1080, fill="#040820FF")
    field = page.group(name="the-river")
    roll = curve({0: -3, 34: 0, 80: 15, 122: -5, 160: -7, 216: 4, 250: 5, 287: 1.5})
    x = curve({0: 951, 40: 971, 87: 1050, 119: 972, 167: 897, 205: 930, 287: 946})
    y = curve({0: 476, 42: 519, 80: 577, 135: 555, 188: 502, 247: 520, 287: 538})
    sky_scale = curve({0: 1.03, 46: 1.04, 87: 1.07, 125: 1.14, 165: 1.11, 223: 0.94, 287: 0.95})

    def sky(g, factor):
        move(g, lambda t: 960 + (x(t) - 960) * factor, lambda t: 540 + (y(t) - 540) * factor)
        track(g.rotation, roll)
        scale(g, lambda t: 1 + (sky_scale(t) - 1) * factor)

    sky(field, 1)
    field.rect(at=(0, 0), width=2944, height=2112, fill=paint.image("river.png"))
    scumble = field.group(name="interstellar-wash", opacity=0.29)
    for i in range(100):
        x0 = rng.uniform(-1330, 550)
        x1 = x0 + rng.uniform(95, 800)
        width = rng.uniform(16, 222)
        drift = rng.gauss(0, 116)
        colour = rng.choice(
            [
                "#8DD9F459",
                "#537BEE58",
                "#B2D2FC43",
                "#EBAEFF36",
                "#658CFE50",
                "#4BC2EA44",
                "#B7BAFF37",
                "#080D33A1",
                "#080B2F75",
            ]
        )
        q = [
            (u, river(u) + drift + rng.gauss(0, 16))
            for u in [x0 + (x1 - x0) * s / 4 for s in range(5)]
        ]
        mark(scumble, rng.choice(["scumble", "wash", "drag"]), colour, width, qpath(q))
    for d, w, c in [
        ("M-1170 -70 Q-530 -100 -220 -330 Q49 -490 353 -695", 220, "#37309F45"),
        ("M-1080 180 Q-586 -117 22 -557", 107, "#4531AB4B"),
        ("M-1490 602 Q-765 403 -390 85 Q-67 -53 273 -371", 160, "#4288D655"),
        ("M-1349 744 Q-644 478 -156 40 Q-8 -91 220 -233", 57, "#9A93EF45"),
        ("M-1076 717 Q-750 511 -355 137", 98, "#263E9058"),
        ("M-747 806 Q329 525 1269 -241", 375, "#343CA452"),
        ("M-491 809 Q647 447 1526 -471", 161, "#6171AE3F"),
        ("M158 635 Q779 351 1361 -74", 63, "#313E9759"),
    ]:
        mark(scumble, "wash", c, w, d)
    # Two quiet layers of stellar depth. The dust clouds sit behind the near points.
    near = page.group(name="pinpricks")
    sky(near, 1.32)
    knots = [(-954, 37), (-517, 23), (-340, -7), (-175, -6), (52, 8), (389, 0)]
    for size, pigment, count, channel in [
        (0.6, "#DDDFF493", 3300, 2300),
        (1.12, "#FFE5C695", 1074, 1000),
        (1.35, "#A7D0F9CC", 534, 660),
        (1.86, "#E9F5FFF4", 189, 105),
        (2, "#FFE5ABF2", 77, 85),
        (2.65, "#C8ECFFE3", 35, 10),
    ]:
        shapes = []
        for i in range(count + channel):
            if i < count:
                a = rng.uniform(-1380, 1380)
                b = rng.uniform(-930, 930)
            else:
                j, k = rng.choice(knots)
                a = rng.gauss(j, 115)
                b = river(a) + rng.gauss(k, 70)
            if hypot(a - 655, b + 326) < 84:
                continue
            s = size * rng.uniform(0.72, 1.23)
            shapes.append(
                f"M{round(a)} {round(b)}l{s:.1f} -{s:.1f} {s:.1f} {s:.1f} -{s:.1f} {s:.1f}Z"
            )
        (near if size >= 1.8 else field).path(" ".join(shapes), fill=pigment)
    for j, (xx, yy, rr) in enumerate(
        [
            (-908, -243, 0.86),
            (-654, -88, 0.56),
            (-381, 233, 0.56),
            (-310, -429, 0.56),
            (-196, -207, 0.72),
            (24, -346, 0.54),
            (175, 332, 0.66),
            (660, 43, 0.77),
            (784, -93, 0.54),
            (-467, 45, 1.13),
            (526, -444, 0.5),
            (414, -177, 0.64),
            (-773, 141, 0.7),
            (920, 306, 0.68),
        ]
    ):
        glow = near.group(at=(xx, yy), rotation=11 * j, scale=(rr, rr))
        radial(
            glow,
            0,
            0,
            39,
            [
                (0, "#F6E5B4E6" if j % 3 == 0 else "#F8FCFFFF"),
                (0.13, "#71BCF59E"),
                (0.45, "#4386E745"),
                (1, "#2C61C000"),
            ],
        )
        glow.path("M0 -11 Q1 -1 8 0 Q1 1 0 10 Q-1 1 -8 0 Q-1 -1 0 -11Z", fill="#D9F4FFF4")
        glow.circle(at=(0, 0), r=2, fill="#FFF8E5FF")
    vega = field.group(at=(660, -310), name="vega")
    scale(vega, {0: 0.8, 84: 0.9, 169: 0.78, 209: 1, 250: 1.05, 287: 1.2})
    vega.sequence("art/vega.nothing", at=(-72, -72), start=0, duration=N + HOLD)
    shutter = page.group(name="exposure")
    opacity(
        shutter, {0: 0.17, 65: 0.16, 87: 0.48, 130: 0.90, 167: 0.88, 212: 0.10, 235: 0.03, 287: 0.13}
    )
    shutter.rect(at=(960, 540), width=1920, height=1080, fill="#03051BFF")

    return x, y, sky_scale, roll


# The foreground horizon stays under the lens while the optical axis pivots from Earth to the Sun.
sx = curve(
    {
        0: 1154,
        32: 1150,
        54: 1207,
        78: 1223,
        90: 1047,
        110: 792,
        139: 528,
        160: 406,
        201: 599,
        220: 624,
        250: 641,
        287: 586,
    }
)
sy = curve(
    {0: 494, 41: 484, 70: 504, 84: 528, 105: 580, 127: 595, 154: 557, 205: 549, 238: 541, 287: 546}
)
sr = curve(
    {
        0: 166,
        45: 172,
        70: 188,
        81: 202,
        92: 277,
        104: 535,
        121: 727,
        139: 755,
        162: 615,
        176: 449,
        198: 75,
        214: 27,
        231: 24,
        245: 25,
        287: 68,
    },
    True,
)
ex = curve(
    {
        0: 284,
        23: 311,
        45: 375,
        58: 393,
        68: 475,
        78: 914,
        88: 1400,
        95: 1516,
        106: 1393,
        122: 1110,
        130: 1081,
        148: 1188,
        173: 1445,
        184: 1468,
        210: 1350,
        229: 1268,
        250: 1172,
        287: 840,
    }
)
er = curve(
    {
        0: 61,
        25: 78,
        43: 151,
        56: 312,
        67: 696,
        77: 1348,
        84: 1595,
        91: 1441,
        101: 938,
        112: 384,
        124: 158,
        142: 97,
        165: 74,
        182: 43,
        200: 16,
        220: 11,
        237: 11,
        255: 16,
        287: 48,
    },
    True,
)
rim = curve(
    {
        0: 351,
        25: 427,
        40: 491,
        54: 505,
        65: 463,
        78: 240,
        85: 153,
        99: 198,
        115: 302,
        125: 395,
        135: 391,
        151: 331,
        169: 286,
        184: 353,
        203: 556,
        224: 638,
        242: 665,
        287: 692,
    }
)


def ey(f):
    return er(f) + rim(f)


def az(f):
    return degrees(atan2(ex(f) - sx(f), sy(f) - ey(f))) % 360


def polar(x, y, r, theta):
    return x + r * cos(theta), y + r * sin(theta)


def sol():
    core = page.group(name="sol")
    move(core, sx, sy)
    scale(core, lambda f: sr(f) / 38)
    # Keep a cool pool around the far point. Underpaint the wide strands once.
    spill = core.group(name="reflected-light")
    scale(spill, {0: 0.79, 68: 0.78, 87: 0.83, 107: 1, 287: 1})
    radial(
        spill,
        0,
        0,
        252,
        [
            (0, "#FFE779FF"),
            (0.17, "#FFB728CA"),
            (0.28, "#F6711480"),
            (0.51, "#E3302236"),
            (0.83, "#FF4D290C"),
            (1, "#9C5B4D00"),
        ],
    )
    base = core.group(name="painted-corona")
    opacity(base, {0: 0.86, 84: 0.86, 113: 0.68, 163: 0.7, 197: 1, 287: 1})
    base.sequence("art/sun.nothing", at=(-320, -320), start=0, duration=N + HOLD)
    fresh = core.group(name="solar-chromosphere")
    opacity(fresh, {0: 0.92, 70: 0.95, 96: 1, 169: 1, 195: 0.83, 210: 0.4, 287: 0.7})
    radial(
        fresh,
        0,
        0,
        65,
        [
            (0, "#FFFCDEFF"),
            (0.54, "#FFD954FF"),
            (0.61, "#FF952BA6"),
            (0.68, "#FF602953"),
            (0.81, "#D333222A"),
            (1, "#FD4D2900"),
        ],
    )
    radial(
        fresh,
        0,
        0,
        39.1,
        [
            (0, "#FFFEECFF"),
            (0.28, "#FFF6BEFF"),
            (0.57, "#FFF3ADFF"),
            (0.78, "#FFDD76FF"),
            (0.94, "#FFB038F8"),
            (0.987, "#FFF87FED"),
            (1, "#FFF17A00"),
        ],
    )
    screen = fresh.group(name="granulation")
    track(screen.rotation, {0: -16, 80: -6, 174: 7, 287: 16})
    for distant in [True, False]:
        layer = screen.group(name="far-pigment" if distant else "near-pigment")
        if distant:
            opacity(layer, {0: 1, 88: 1, 99: 0.5, 109: 0, 173: 0, 184: 0.5, 194: 1, 287: 1})
        else:
            opacity(layer, {0: 0, 88: 0, 99: 0.5, 109: 1, 173: 1, 184: 0.5, 194: 0, 287: 0})
        convection(layer, distant=distant)
        hairs = layer.group(name="far-drag" if distant else "near-drag", opacity=0.8)
        track(hairs.rotation, {0: 16, 90: 5, 166: -11, 220: -14, 287: -21})
        hairs.rect(
            at=(0, 0),
            width=148,
            height=148,
            fill=paint.image("aureole-far.png" if distant else "aureole.png"),
        )
    # A combed, incandescent surface under the fast dry outer brush.
    pools = fresh.group(name="undertow")
    track(pools.rotation, {0: -30, 97: -8, 170: 5, 287: 36})
    rng = Random(50)
    for i in range(75):
        a = rng.uniform(0, tau)
        r = rng.uniform(7, 38)
        h = rng.uniform(0.14, 0.76)
        twist = rng.uniform(-0.8, 0.8)
        q = [polar(0, 0, r + twist * j + 0.8 * sin(i + j), a + j * h / 2) for j in range(-2, 3)]
        tip = rng.choice(["wash", "scumble", "drag", "sol-rake-2", "sol-loaded-4"])
        ink = rng.choice(
            ["#FFF7B554", "#FFD25C44", "#FFFBE950", "#FFF7BD84", "#FFAC3D31", "#FF763522"]
        )
        mark(pools, tip, ink, rng.uniform(2, 9), qpath(q))
    # The little streaks at the limb turn more slowly than the camera.
    wind = fresh.group(name="prominence")
    track(wind.rotation, {0: 9, 112: 2, 181: -4, 287: -18})
    for i in range(38):
        a = rng.uniform(0, tau)
        r = rng.uniform(38, 46)
        h = rng.uniform(0.18, 0.68)
        q = [polar(0, 0, r + sin(i + j) * 1.22, a + j * h / 2) for j in range(-2, 3)]
        ink = rng.choice(["#FFFDEAEC", "#FFEA99BE", "#FFE08BB6", "#FFF8B083", "#FF6D338A"])
        trace = wind.group()
        mark(
            trace,
            rng.choice(["sol-rake", "drag", "sol-rake-4", "sol-loaded-2"]),
            ink,
            rng.uniform(0.7, 4),
            qpath(q),
        )
        # Vary deposits on twos and threes, independent of the 24 fps camera.
        if i % 3 == 0:
            phase = Random(41 + i)
            trace.opacity.hold(
                [(round(k * 2.4), phase.uniform(0.47, 1)) for k in range(121)], fill="freeze"
            )
    # Soft core. Hold detail at the edge when the planet crosses it.
    radial(
        fresh,
        -5,
        -3,
        35,
        [(0, "#FFFFF130"), (0.4, "#FFFCDE23"), (0.72, "#FFF7C408"), (1, "#FFEAB000")],
    )
    return core


def orbit_line():
    # When the drawing reappears, the traveller is the right endpoint of a diameter.
    # Rotate around the Sun and swing the plane back under the viewer.
    angle = lambda f: degrees(atan2(ey(f) - sy(f), ex(f) - sx(f)))
    dist = lambda f: hypot(ey(f) - sy(f), ex(f) - sx(f))

    def ellipse():
        a = page.group()
        move(a, sx, sy)
        track(a.rotation, angle)
        size = curve(
            {0: 0.425, 24: 0.48, 57: 0.58, 140: 0.05, 205: 0.10, 230: 0.22, 249: 0.36, 287: 0.82}
        )
        track(a.scale_x, lambda f: dist(f) / 300, 0.001)
        track(a.scale_y, lambda f: size(f) * dist(f) / 300, 0.001)
        return a

    first = ellipse()
    opacity(first, {0: 0.75, 26: 0.5, 52: 0, 200: 0, 237: 0, 266: 0.28, 286: 0.67})
    far = first.circle(at=(0, 0), r=300).stroke("#AFD6FFF0", width=2)
    track(far.width, {0: 0.80, 43: 0.42, 210: 0.5, 246: 0.9, 287: 3.4})
    # One long golden half-turn, painted on the way back out.
    arc = ellipse()
    opacity(arc, {0: 0, 209: 0, 228: 0.55, 244: 0.86, 270: 1, 287: 1})
    for width, pigment in [(9, "#FAAC2028"), (2.6, "#FFDD81FF")]:
        st = arc.path("M-300 0 C-300 165.69 -165.69 300 0 300 C165.69 300 300 165.69 300 0").stroke(
            pigment, width=width, cap="round", start=0.999
        )
        track(st.start, {0: 0.999, 210: 0.999, 230: 0.76, 248: 0.45, 268: 0, 287: 0}, 0.0004)
        track(st.width, lambda f: width * 300 / dist(f), 0.01)
    for m in range(1, 6):
        a = pi * m / 6
        lamp = arc.group(at=(300 * cos(a), 300 * sin(a)))
        opacity(lamp, {0: 0, 225 + m * 7: 0, 230 + m * 7: 1})
        lamp.circle(at=(0, 0), r=3.6, fill="#FFFBE1FF")
    then = page.group(name="first-look")
    move(then, lambda f: 2 * sx(f) - ex(f), lambda f: 2 * sy(f) - ey(f))
    opacity(then, {0: 0, 255: 0, 268: 0.78, 287: 0.86})
    scale(then, lambda f: 0.86 * er(f) / 35.5)
    planet = then.group(rotation=-13)
    earth(planet, distant=True, hold=True)
    then.circle(at=(0, 0), r=40).stroke("#9ADEFFFF", width=1.8)


def world():
    import cities

    p = page.group(name="earth")
    move(p, ex, ey)
    scale(p, lambda f: er(f) / globe.RADIUS)
    R = globe.RADIUS
    # A veil of scattering. The atmospheric thickness is in camera pixels.
    halo = p.group()
    opacity(halo, {0: 1, 53: 0.9, 77: 0.5, 105: 0.15, 119: 0, 162: 0, 179: 0.74, 219: 1, 287: 1})
    radial(
        halo,
        0,
        0,
        58,
        [
            (0, "#2580FA00"),
            (0.55, "#1673F996"),
            (0.616, "#5FD6FF8B"),
            (0.66, "#458AFF4E"),
            (0.77, "#226FE52D"),
            (1, "#06238D00"),
        ],
    )
    disk = p.group(name="living-world")
    disk.mask().circle(at=(0, 0), r=R)
    tilt = curve({0: -21, 43: -14, 64: -1, 82: 8, 117: -20, 179: -24, 232: -15, 287: -13})
    w = disk.group()
    track(w.rotation, tilt)
    earth(w, distant=True)
    detail = w.group(name="atlantic-detail")
    opacity(detail, {0: 0, 31: 0, 48: 0.50, 60: 1, 109: 1, 122: 0.54, 137: 0, 287: 0})
    earth(detail, distant=False)
    # Let the pigments retain their value differences in the half-light.
    light = disk.group(name="evening", blend_mode="multiply")
    light.blur(0.68)
    track(light.rotation, az, 0.025)
    term = curve(
        {
            0: -0.29,
            29: 0.05,
            52: 0.47,
            69: 0.81,
            84: 0.96,
            99: 0.985,
            110: 1,
            161: 1,
            172: 0.86,
            198: 0.22,
            222: -0.15,
            287: -0.28,
        }
    )
    opacity(light, {0: 0.81, 40: 0.97, 66: 1, 172: 1, 192: 0.88, 263: 0.46, 287: 0.27})
    for softness, colour in [
        (0.09, "#536BC052"),
        (0.052, "#2D44875A"),
        (0.022, "#26457D70"),
        (-0.01, "#1427569C"),
        (-0.05, "#151F46C7"),
        (-0.102, "#142459AC"),
    ]:
        keys = [(f, globe.dusk(min(1, term(f) + softness))) for f in [*range(0, N - 1, 2), N - 1]]
        light.path(keys[0][1], fill=colour).d.linear(keys, fill="freeze")
    # A field of light always on the same coast as Earth tumbles away.
    night = disk.group(name="city-windows")
    track(night.rotation, tilt)
    opacity(night, {0: 0, 28: 0.08, 48: 0.52, 65: 0.96, 83: 1, 100: 0.83, 116: 0.23, 132: 0, 287: 0})
    # Thin reflected violet in the high atmosphere. Keep the midnight shadows cool.
    radial(
        night,
        -3,
        -9,
        43,
        [(0, "#04052D20"), (0.62, "#233A8527"), (0.88, "#385A9822"), (1, "#275BD300")],
    )
    cities.draw(night, 0, 168)
    flecks = Random(718)
    for lon, lat, size in [
        (-74, 41, 1.4),
        (-72, 42, 1.0),
        (-77, 39, 0.86),
        (-81, 32, 1.3),
        (-5, 51, 1.64),
        (-9, 39, 0.96),
        (2, 49, 1.56),
        (-72, 46, 1.0),
        (-84, 43, 1.38),
        (-85, 36, 1.0),
    ]:
        glow = night.group()
        move(
            glow,
            lambda f: globe._project(
                lon, lat, globe.EAST + (globe.WEST - globe.EAST) * min(f / 168, 1)
            )[0],
            lambda f: globe._project(
                lon, lat, globe.EAST + (globe.WEST - globe.EAST) * min(f / 168, 1)
            )[1],
        )
        radial(
            glow,
            0,
            0,
            size * 1.64,
            [
                (0, "#FFF5BCA1"),
                (0.14, "#FFB34C89"),
                (0.34, "#FF8C2747"),
                (0.7, "#FB4C190F"),
                (1, "#F86E1400"),
            ],
        )
        # Broken warm pools instead of identical bright dashes at every port.
        for j in range(4):
            y = flecks.gauss(0, 0.21)
            x = flecks.gauss(0, 0.23)
            turn = flecks.uniform(-0.65, 0.22)
            pts = [
                (x + k * 0.38, y + k * turn * 0.53 + flecks.uniform(-0.17, 0.17)) for k in (-1, 0, 1)
            ]
            mark(
                glow,
                "scumble" if j % 2 else "drag",
                "#FFE18474",
                flecks.uniform(0.14, 0.49),
                qpath(pts),
            )

    shadow = disk.group(name="transit")
    opacity(
        shadow, {0: 0, 81: 0, 107: 0.18, 120: 0.64, 143: 0.77, 164: 0.72, 178: 0.19, 194: 0, 287: 0}
    )
    radial(
        shadow,
        0,
        0,
        R,
        [(0, "#040922F2"), (0.8, "#050C25F0"), (0.93, "#0B1430FF"), (1, "#242040FF")],
    )
    edge = p.group(name="air")
    opacity(
        edge,
        {
            0: 1,
            53: 0.94,
            73: 0.79,
            91: 0.64,
            105: 0.45,
            124: 0.24,
            158: 0.21,
            175: 0.9,
            195: 1,
            287: 1,
        },
    )
    radial(
        edge,
        0,
        0,
        36.3,
        [
            (0, "#1248BA00"),
            (0.8, "#0847A500"),
            (0.935, "#387AE416"),
            (0.965, "#5190FF59"),
            (0.977, "#A2ECFFEB"),
            (0.981, "#57C7FF94"),
            (1, "#2C73CD00"),
        ],
    )
    air = p.group(name="daybreak")
    track(air.rotation, az, 0.025)
    opacity(
        air,
        {0: 0.87, 59: 0.88, 74: 1, 99: 0.94, 120: 0.23, 143: 0.08, 168: 0.25, 195: 0.96, 287: 0.94},
    )
    for w, col in [(4, "#569DFC47"), (1.35, "#6FCAFFE9"), (0.38, "#F8FFF3F6")]:
        q = [polar(0, 0, 35.52, pi / 2 + i * 1.38 / 90) for i in range(-90, 91)]
        mark(air, "wash" if w > 1 else "filbert", col, w, path(q), (0.05, 0.52, 1, 0.96, 0.53, 0.04))
    # Dry pale strands broken by the same pressure variations as the painted sky.
    for i in range(34):
        a = pi / 2 + flecks.uniform(-1.01, 1.01)
        span = flecks.uniform(0.046, 0.27)
        r = 35.5 + flecks.uniform(-0.51, 0.40)
        q = [
            polar(0, 0, r + 0.028 * sin(j * 0.55 + i) + j * 0.009, a + span * j / 12)
            for j in range(-6, 7)
        ]
        tip = flecks.choice(["drag", "wash", "sol-rake-2"])
        ink = flecks.choice(["#FFE5A49B", "#B8F6FF8E", "#FFFEECD7", "#81AFF5B8"])
        mark(air, tip, ink, flecks.uniform(0.11, 0.48), path(q))
    crest = air.group()
    opacity(
        crest,
        {
            0: 0.07,
            54: 0.28,
            67: 0.56,
            72: 1,
            81: 0.19,
            84: 0.14,
            97: 0.96,
            103: 1,
            109: 0.77,
            123: 0.09,
            184: 0,
            287: 0,
        },
    )
    radial(
        crest,
        0,
        35.6,
        11,
        [
            (0, "#FFFCDEF8"),
            (0.11, "#FFE5AAAF"),
            (0.36, "#FF853F41"),
            (0.72, "#FF6D1417"),
            (1, "#FD602600"),
        ],
    )
    for scale1, col in [(3.6, "#FF8D4885"), (1.5, "#FFDC83D6"), (0.52, "#FFF9D5FF")]:
        mark(crest, "wash", col, scale1, "M-17 31.1 Q0 40.05 17 31.1")
    # Let a sliver of amber catch the backlit silhouette as it leaves the disc.
    penumbra = p.group()
    opacity(penumbra, {0: 0, 107: 0, 135: 1, 168: 1, 184: 0, 287: 0})
    penumbra.circle(at=(0, 0), r=35.48).stroke("#FFDC8DCA", width=0.56)
    # Sunlight gathers on a single point of the atmosphere as we round the limb.
    contact = page.group(name="grazing-light")

    def dist(f):
        return hypot(ex(f) - sx(f), ey(f) - sy(f))

    move(
        contact,
        lambda f: ex(f) + (sx(f) - ex(f)) * er(f) / dist(f),
        lambda f: ey(f) + (sy(f) - ey(f)) * er(f) / dist(f),
    )
    opacity(
        contact,
        {
            0: 0,
            55: 0,
            67: 0.29,
            71: 0.97,
            74: 0.86,
            78: 0.06,
            85: 0.05,
            90: 0.19,
            94: 0.95,
            99: 0.74,
            106: 0.08,
            113: 0,
            287: 0,
        },
    )
    track(contact.rotation, az, 0.1)
    scale(contact, {0: 0.6, 76: 1, 100: 1.52, 287: 1.1})
    radial(
        contact,
        0,
        0,
        290,
        [
            (0, "#FFFFEFFF"),
            (0.10, "#FFEDABCF"),
            (0.30, "#FFB34E76"),
            (0.60, "#F855292A"),
            (1, "#FA342300"),
        ],
    )
    for width, col in [(186, "#FF975090"), (57, "#FFCC77D6"), (17, "#FFFAE1FE")]:
        mark(contact, "scumble", col, width, "M-410 -68 Q-7 65 428 -60")
    return p


def make_flight():
    space()
    orbit_line()
    sol()
    world()
    page.rect(at=(960, 540), width=1920, height=1080, fill=paint.image("stock.png"))
    Path("flight.nothing").write_bytes(page.freeze().ncf())
    Path("composition.timeline").write_text(
        f"#timeline 0.9\ncomposition fps 24/1 size 1920x1080\n[0,{N}) V1 flight.nothing\n"
    )


if __name__ == "__main__":
    import sys

    if "--sky" in sys.argv:
        space()
        page.rect(at=(960, 540), width=1920, height=1080, fill=paint.image("stock.png"))
        Path("sky.nothing").write_bytes(page.freeze().ncf())
    else:
        make_flight()
