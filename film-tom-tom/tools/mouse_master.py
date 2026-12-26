"""A reusable right-profile NCF drawing and a separately directed screen test.

Work in pencil coordinates, with the floor at 274. Each set of four contours
is the alert pose, gather, lift and long reach. The native scene interpolates
the artwork. The shot only knows the names and timing of the actor's controls.
"""

import argparse
from math import cos, radians, sin
from pathlib import Path
import shutil

from drawing import n, paint
import pigment
import mouse_breakdowns as keys

ROOT = Path(__file__).resolve().parents[1]
INK = "#2C161DFF"
FAR = "#311920FF"
AMBER = "#EC9544FF"
RISE = (0, 0.30, 0.65, 1)
SKULL = ((348, 121, 0), (333, 157, 8), (269, 67, -19), (204, 3, -39))
GROUND = 274
FPS = 24


class PoseMix:
    """Keep the drawing unkeyed. The shot chooses where and how long to hold.

    Full poses replace the underlying posture in order. Thus a point can
    blend into a peer without adding both shoulders' displacements twice.
    """

    def __init__(self, g, channels):
        self.channels = channels
        self.extras = (keys.BOW, keys.POINT, keys.PEER, keys.FLINCH, keys.WASH, keys.RUB)
        self.weights = []
        names = ("bow", "point", "peer", "flinch", "wash", "wipe")
        # Suppress competing body poses while the feet are committed.
        free = g.morph("standing")
        free.drive_weight(
            channels["bound"],
            [(0, 1), (3 / keys.BOUND_END, 0), (18 / keys.BOUND_END, 0), (21 / keys.BOUND_END, 1), (1, 1)],
        )
        remaining = [free]
        for name in reversed(names):
            driver = channels[name]
            self.weights.insert(0, self.product(g, name + "Pose", [driver] + remaining))
            inverse = g.morph(name + "Off")
            inverse.drive_weight(driver, [(0, 1), (1, 0)])
            remaining.append(inverse)
        for i in (3, 2, 1):
            w = g.morph("stage" + str(i))
            w.drive_weight(channels["rise"], [(t, int(j == i)) for j, t in enumerate(RISE)])
            self.weights.insert(0, self.product(g, "lift" + str(i), [w] + remaining))

    @staticmethod
    def product(g, name, items):
        if len(items) == 1:
            return items[0]
        result = g.morph(name)
        result.combine(items, by="product")
        return result

    def values(self, original, get, overrides=None):
        overrides = overrides or {}
        return (
            tuple(original)
            + tuple(get(k) for k in self.extras)
            + tuple(get(k) if k else overrides.get(f, original[0]) for f, k, _ in keys.BOUND[1:])
        )


def stops(prop, control, values):
    nkeys = 1 + len(control.weights)
    for morph, value in zip(control.weights, values[1:nkeys], strict=True):
        prop.target(morph, value)
    for (f, _, _), value in reversed(list(zip(keys.BOUND[1:], values[nkeys:], strict=True))):
        prop.target(control.channels["bound"], value, at=f / keys.BOUND_END)


def piece(parent, name, xy=(0, 0), angle=0):
    return parent.group(name=name, at=xy, rotation=angle, pivot=(0, 0))


# Rump, back and shoulder each have their own registration for the brush.
# Each key is a point on the drawing and the bearing of the dry-brush grain.
BACK = ((190, 204, 0), (176, 212, 8), (170, 193, -25), (158, 191, -53))
HIP = ((190, 212, 0), (175, 218, 4), (172, 214, -19), (164, 210, -36))
ARM = ((302, 207, 0), (287, 220, 11), (231, 166, -31), (191, 92, -54))
FIBRE = pigment.Swatch("stock.png", (175, 132, 1055, 704))


def brush(layer, control, paint, opacity, anchors, box):
    """Use the source pixels as the neutral mesh and turn them with the drawing."""
    left, top, right, bottom = box
    a, b, c, d = paint.bounds
    sx, sy = (right - left) / (c - a), (bottom - top) / (d - b)
    patch = layer.group(at=(left - a * sx, top - b * sy), scale=(sx, sy), pivot=(0, 0))
    mesh = patch.mesh(
        paint.sheet,
        points=pigment.corners(paint.bounds),
        triangles=[(0, 1, 2), (0, 2, 3)],
        opacity=opacity,
    )
    x0, y0, _ = anchors[0]

    def turn(x, y, angle):
        u, v = cos(radians(angle)), sin(radians(angle))
        return [
            (
                a + (x - left + u * (px - x0) - v * (py - y0)) / sx,
                b + (y - top + v * (px - x0) + u * (py - y0)) / sy,
            )
            for px, py in pigment.corners(box)
        ]

    def anchor(k):
        if anchors is HIP:
            return k.hip
        if anchors is ARM:
            x, y, a = k.skull
            return (x - 48, y + 67, a)
        return (k.hip[0], k.hip[1] - 12, k.hip[2])

    poses = control.values(anchors, anchor)
    stops(mesh.points, control, [turn(*pose) for pose in poses])


def contour(g, control, shapes, color, wash=None, opacity=0.4, anchors=BACK, *, accents=()):
    """Cut the moving brushwork to exactly the same contours as the ink."""

    def trace(edge):
        stops(edge.d, control, shapes)
        for name, value in accents:
            edge.d.target(control.channels[name], value)

    trace(g.path(shapes[0], fill=color))
    if wash:
        layer = g.group()
        trace(layer.mask().path(shapes[0]))
        box = (-16, -66, 546, 419) if anchors is BACK else (-36, 15, 492, 395)
        brush(layer, control, wash, opacity, anchors, box)
        brush(layer, control, FIBRE, 0.8, anchors, box)


def head_path(pose, scent=0):
    """Keep the muzzle and its eye registered, without a joint across the throat."""
    x, y, angle = pose
    c, s = cos(radians(angle)), sin(radians(angle))

    def pt(u, v):
        a, b = u - 348, v - 121
        return f"{x+a*c-b*s:.2f} {y+a*s+b*c:.2f}"

    tip = pt(441 + 4 * scent, 113 - 6 * scent)
    return (
        f"C{pt(321,81)} {pt(356,77)} {pt(390,94)} "
        f"C{pt(409,104)} {pt(429,114-5*scent)} {tip} "
        f"Q{pt(441+4*scent,117-6*scent)} {pt(427,124-4*scent)} L{pt(365,154)} "
    )


def torso(g, rise):
    backs = (
        "M154 220 C151 187 189 131 234 133 C279 133 319 181 320 111 ",
        "M143 221 C137 184 171 140 224 143 C268 145 297 179 307 143 ",
        "M134 208 C126 170 156 134 201 118 C235 106 245 92 239 67 ",
        "M118 213 C108 173 130 146 161 112 C186 84 203 47 176 13 ",
    )
    throats = (
        "C346 164 332 194 316 215 C298 238 286 213 268 214 C241 215 214 251 182 253 Q157 249 154 220 Z",
        "C326 198 317 216 302 231 C277 248 265 224 245 226 C211 229 189 260 168 253 Q146 249 143 221 Z",
        "C277 111 286 144 252 170 C231 185 223 209 204 226 C186 242 160 257 144 240 Q137 230 134 208 Z",
        "C221 51 249 81 224 124 C206 154 214 190 200 212 C185 236 158 254 137 242 Q124 232 118 213 Z",
    )
    coat = tuple(back + head_path(key) + throat for back, key, throat in zip(backs, SKULL, throats))
    coat = rise.values(coat, lambda k: k.back + head_path(k.skull) + k.throat)
    # The muzzle moves first. A smaller pitch travels through the neck.
    accents = [
        ("sniff", backs[0] + head_path(SKULL[0], 1) + throats[0]),
        ("nod", backs[0] + head_path((351, 130, 9)) + throats[0]),
    ]
    contour(g, rise, coat, "#391A1CFF", pigment.INDIGO, 0.54, accents=accents)
    inside = g.group()
    trim = inside.mask().path(coat[0])
    stops(trim.d, rise, coat)
    for name, value in accents:
        trim.d.target(rise.channels[name], value)
    # One warm reflected plane from the ribs to the underside of the jaw.
    flank = (
        "M173 194 C206 150 237 143 268 181 Q299 224 331 163 C347 143 393 139 441 112 L453 254 L146 275 Z",
        "M151 201 C170 160 219 152 255 192 Q279 230 320 186 C339 174 388 179 427 162 L431 266 L142 273 Z",
        "M148 182 C183 131 204 162 241 116 Q253 95 295 75 C314 64 333 50 354 29 L365 252 L142 264 Z",
        "M122 177 C159 123 194 139 203 64 Q205 39 235 -2 C248 -25 261 -41 271 -62 L314 258 L130 256 Z",
    )
    flank = rise.values(flank, lambda k: k.flank)
    shade = inside.group(opacity=0.70)
    contour(shade, rise, flank, "#955249FF", pigment.WINE, 0.34)
    rim = (
        "M155 205 Q193 108 276 140 Q215 125 181 165 L200 150 Q180 159 155 205 Z",
        "M146 204 Q167 120 256 146 Q194 132 162 174 L179 157 Q157 175 146 204 Z",
        "M132 200 Q125 149 204 116 Q154 144 140 171 L156 150 Q142 164 132 200 Z",
        "M115 200 Q110 160 166 105 Q130 149 123 169 L133 149 Q120 174 115 200 Z",
    )
    contour(inside, rise, rise.values(rim, lambda k: k.rim), AMBER)


def hind(g, rise, near):
    # Keep the sole as a distinct drawing for the plant. In flight the
    # extended toes are painted into the leg, including every in-between.
    x, y = (180, 274) if near else (243, 270)
    foot = piece(g, "nearPad" if near else "farPad", (x, y))
    pad = foot.group(at=(-x, -y), pivot=(0, 0))
    toes = rise.values(((x, y, 0),) * 4, lambda k: k.toe if near else k.other)
    for i, prop in enumerate((foot.x, foot.y, foot.rotation)):
        stops(prop, rise, [t[i] for t in toes])
    foot.opacity.target(rise.channels["air"], 0)
    shift = "hock" if near else "heel"
    foot.y.target(rise.channels[shift], y - 32)
    foot.x.target(rise.channels[shift], x - 23)
    if near:
        thigh = (
            f"M157 247 C146 214 177 171 209 174 C256 180 239 244 156 259 {keys.ankle('145 269')} Q142 255 157 247 Z",
            f"M149 249 C128 212 161 180 205 186 C251 192 220 249 152 259 {keys.ankle('145 269')} Q141 255 149 249 Z",
            f"M146 247 C119 202 151 163 189 170 C223 175 209 226 153 259 {keys.ankle('145 269')} Q144 256 146 247 Z",
            f"M146 249 C103 211 133 158 168 155 C208 151 212 202 154 254 {keys.ankle('146 269')} Q143 261 146 249 Z",
        )
        pad.path(
            "M156 243 Q166 240 162 247 Q153 258 153 265 Q175 262 180 274 Q161 275 137 274 C138 267 153 261 156 243 Z",
            fill=INK,
        )
        contour(
            g,
            rise,
            rise.values(thigh, lambda k: k.thigh),
            "#421D1EFF",
            pigment.CARBON,
            0.57,
            HIP,
            accents=[
                (
                    shift,
                    f"M137 219 C141 184 189 166 205 177 C248 190 226 229 133 227 {keys.ankle('122 237')} Q119 223 137 219 Z",
                )
            ],
        )
        pad.path(
            "M161 265 Q169 266 171 274 Q166 267 161 265 M155 266 Q162 268 164 274 Q159 268 155 266 Z",
            fill="#DC87619C",
        )
    else:
        leg = (
            f"M193 218 Q246 160 254 212 Q244 237 200 259 {keys.ankle('191 266')} Q181 257 193 218 Z",
            f"M182 227 Q233 172 236 217 Q227 247 199 259 {keys.ankle('191 266')} Q180 256 182 227 Z",
            f"M165 198 Q229 134 227 205 Q222 228 198 258 {keys.ankle('191 266')} Q167 246 165 198 Z",
            f"M156 182 Q215 125 210 196 Q207 222 197 255 {keys.ankle('191 266')} Q160 238 156 182 Z",
        )
        contour(
            g,
            rise,
            rise.values(leg, lambda k: k.shank),
            FAR,
            accents=[
                (
                    shift,
                    f"M175 195 Q228 157 250 200 Q240 211 177 227 {keys.ankle('168 234')} Q158 225 175 195 Z",
                )
            ],
        )
        pad.path(
            "M187 245 L201 243 Q196 259 205 260 Q212 262 223 260 Q236 259 243 270 Q210 271 188 267 Q185 264 187 245 Z",
            fill=FAR,
        )
        pad.path("M227 261 Q234 263 236 270 Q232 264 227 261 Z", fill="#DD8E6D95")


def fore(g, rise, near):
    # Draw through the wrist. Carry the toes off the ground as the elbow
    # folds, then turn the pads inwards underneath the chest.
    if near:
        limb = (
            "M263 182 C260 151 327 148 320 202 Q313 229 335 260 Q339 263 345 261 Q356 259 364 272 Q358 272 353 272 Q350 266 344 265 Q350 269 350 272 Q338 273 330 272 C307 242 268 229 263 182 Z",
            "M258 200 C254 162 316 174 309 213 Q302 243 333 259 Q340 262 346 261 Q357 261 363 272 Q360 272 354 272 Q351 265 345 265 Q350 269 351 272 Q340 273 330 272 C298 257 264 253 258 200 Z",
            "M216 136 C224 105 266 104 255 143 Q248 169 244 182 Q263 174 278 171 Q297 169 293 197 Q292 201 289 198 Q286 187 282 185 Q286 192 284 202 Q281 205 280 201 C271 168 183 262 216 136 Z",
            "M174 76 C183 40 209 42 206 70 Q205 85 199 99 Q212 91 223 85 Q237 80 238 108 Q237 114 234 111 Q232 101 227 99 Q231 108 228 115 Q225 118 224 112 C219 80 148 179 174 76 Z",
        )
        contour(g, rise, rise.values(limb, lambda k: k.fore), "#391A1CFF", pigment.INDIGO, 0.54, ARM)
    else:
        limb = (
            "M256 191 Q294 170 304 209 Q288 241 301 263 Q318 260 323 273 L311 273 Q308 266 305 267 L309 273 L292 273 Q283 231 256 191 Z",
            "M251 204 Q281 176 292 213 Q262 251 298 262 Q318 258 323 273 L312 273 Q308 266 305 267 L309 273 L292 273 Q242 249 251 204 Z",
            "M218 132 Q251 107 254 137 Q242 157 248 161 Q296 124 303 166 L299 169 Q296 159 292 157 L294 170 L289 171 Q204 213 218 132 Z",
            "M201 69 Q220 50 232 69 Q229 92 233 84 Q249 59 253 97 L249 101 Q247 91 243 90 L244 104 L240 106 Q197 139 201 69 Z",
        )
        contour(g, rise, rise.values(limb, lambda k: k.far), FAR)


def tail(g, rise, sweep, backlight):
    """Carry both edges of a tapered brush around two hand-drawn cubics."""

    def ribbon(line):
        from math import hypot

        def offset(i, width):
            x, y = line[i]
            a, b = line[max(i - 1, 0)]
            c, d = line[min(i + 1, 6)]
            w = width / hypot(c - a, d - b)
            return f"{x+(b-d)*w:.2f} {y+(c-a)*w:.2f}"

        widths = (10, 8, 6, 4, 3, 2, 0)
        top = [offset(i, w) for i, w in enumerate(widths)]
        bottom = [offset(i, -w) for i, w in enumerate(widths)][::-1]

        def curves(points):
            return "C" + " ".join(points[1:4]) + " C" + " ".join(points[4:7])

        return "M" + top[0] + " " + curves(top) + " " + curves(bottom) + " Z"

    low = ((170, 211), (115, 259), (48, 274), (19, 232), (-10, 185), (45, 133), (111, 154))
    gather = ((157, 215), (110, 266), (36, 272), (17, 224), (-9, 164), (57, 121), (108, 145))
    lift = ((147, 217), (101, 269), (46, 268), (19, 237), (-9, 195), (55, 125), (114, 157))
    high = ((136, 212), (109, 286), (45, 268), (22, 246), (-8, 213), (47, 168), (108, 188))
    flick = ribbon(((170, 211), (115, 259), (48, 271), (17, 227), (-15, 170), (21, 99), (84, 108)))
    lines = rise.values((low, gather, lift, high), lambda k: k.tail, keys.TAIL_RETURN)
    shapes = [ribbon(line) for line in lines]
    base = g.path(shapes[0], fill="#CE7860FF")
    layer = g.group()
    for path in (base, layer.mask().path(shapes[0])):
        stops(path.d, rise, shapes)
        path.d.target(sweep, flick)
    pigment.lay(layer, pigment.WINE, (-188, -25, 202, 295), opacity=0.35)
    pigment.lay(layer, FIBRE, (-188, -25, 202, 295), opacity=1)
    shadow = layer.group(opacity=0)
    shadow.opacity.target(backlight, 0.68)
    shadow.rect(at=(0, 134), width=400, height=350, fill="#351327FF")


def face(g, rise, blink, glance, listen, backlight):
    """Turn one skull around its occiput. Draw the near ear over the crown."""
    mount = piece(g, "head", SKULL[0][:2])
    heads = rise.values(SKULL, lambda k: k.skull)
    for i, prop in enumerate((mount.x, mount.y, mount.rotation)):
        stops(prop, rise, [pose[i] for pose in heads])
        prop.target(rise.channels["nod"], (351, 130, 9)[i])
    skull = mount.group(at=(-348, -121), pivot=(0, 0))
    ear = piece(skull, "backEar", (354, 89))
    ear.rotation.target(listen, 28)
    ear.rotation.target(rise.channels["fold"], -34)
    rear = "M-12 4 C-31 -25 -38 -48 -25 -50 C-12 -51 8 -24 5 0 Z"
    ear.path(rear, fill="#47202AFF")
    pigment.lay(ear, pigment.CARBON, (-43, -56, 12, 7), opacity=0.40, mask=rear)
    skull.path("M335 89 Q357 78 397 98 Q366 85 354 88 L365 86 Q352 86 341 91 Z", fill=AMBER)
    nose = piece(g, "nose", (440, 114))
    # Lock the button to the interpolated muzzle even between widely
    # spaced angles. Its arc differs from the rotation of the ears.
    points = [tuple(map(float, keys.pin(p, (92, -7)).split())) for p in heads]
    stops(nose.x, rise, [p[0] for p in points])
    stops(nose.y, rise, [p[1] for p in points])
    nose.x.target(rise.channels["sniff"], 444)
    nose.y.target(rise.channels["sniff"], 108)
    nose.x.target(rise.channels["nod"], 443)
    nose.y.target(rise.channels["nod"], 138)
    nose.circle(at=(0, 0), r=5.2, fill="#1B0E18FF")
    eye = piece(skull, "eye", (381, 111), 27)
    aperture = "M-17 2 C-19 -15 2 -17 15 -6 C23 5 12 13 0 13 Q-15 12 -17 2 Z"
    eye.scale_y.target(blink, 0.03)
    eye.opacity.target(blink, 0)
    eye.opacity.target(blink, 1, at=0.93)
    eye.path(aperture, fill="#FFECC1FF")
    mask = eye.group()
    mask.mask().path(aperture)
    iris = piece(mask, "iris", (9, -3), -26)
    iris.x.target(glance, -5)
    iris.y.target(glance, -5)
    iris.ellipse(at=(0, 0), rx=8.4, ry=13.1, fill="#170E16FF")
    leaf = piece(skull, "nearEar", (343, 105))
    leaf.rotation.target(listen, 8)
    leaf.rotation.target(rise.channels["twitch"], 27)
    leaf.rotation.target(rise.channels["fold"], -32)
    leaf.rotation.target(rise.channels["rise"], 6)
    shell = "M0 0 C-26 11 -67 14 -72 -26 C-78 -65 -43 -73 -19 -46 Q-3 -28 0 0 Z"
    leaf.path(shell, fill="#C66250FF")
    pigment.lay(leaf, pigment.WINE, (-82, -65, 4, 14), opacity=0.31, mask=shell)
    pigment.lay(leaf, FIBRE, (-82, -64, 5, 15), opacity=0.95, mask=shell)
    warm = leaf.group(opacity=0)
    warm.opacity.target(backlight, 1)
    warm.path(shell, fill="#380F2487")
    warm.path("M-70 -16 C-84 -62 -43 -76 -22 -49 Q-62 -77 -70 -16 Z", fill=AMBER)
    leaf.path("M-4 -5 Q-5 -21 -23 -43 Q-9 -31 -4 -5 Z", fill="#6B2A36BF")


def drawing():
    actor = n.Scene(2800, 1600, fps=FPS)
    g = actor.group(name="mouse", at=(740, 416), scale=(4, 4), pivot=(0, 0))
    names = (
        "rise",
        "blink",
        "glance",
        "listen",
        "sweep",
        "backlight",
        "twitch",
        "fold",
        "sniff",
        "nod",
        "point",
        "peer",
        "flinch",
        "bow",
        "wash",
        "wipe",
        "bound",
    )
    c = {name: g.morph(name, min=0, max=1, weight=0) for name in names}
    # The two hind feet fold underneath on different frames. Hide the
    # short, planted pads once the long airborne outlines take over.
    for name, curve in (
        ("air", [(0, 0), (5, 0), (6, 1), (17, 1), (18, 0), (21, 0)]),
        ("hock", [(0, 0), (1, 0.69), (2, 1), (3, 0), (21, 0)]),
        ("heel", [(0, 0), (1, 1), (2, 0.52), (3, 0), (18, 0), (19, 0.56), (20, 0.33), (21, 0)]),
    ):
        c[name] = g.morph(name)
        c[name].drive_weight(c["bound"], [(t / keys.BOUND_END, w) for t, w in curve] + [(1, 0)])
    rise = PoseMix(g, c)
    tail(piece(g, "tail"), rise, c["sweep"], c["backlight"])
    hind(piece(g, "farHind"), rise, False)
    fore(piece(g, "farFore"), rise, False)
    torso(piece(g, "coat"), rise)
    hind(piece(g, "haunch"), rise, True)
    fore(piece(g, "nearFore"), rise, True)
    face(g, rise, c["blink"], c["glance"], c["listen"], c["backlight"])
    return actor


def paper(scene, shade="#FFEACBFF"):
    scene.rect(at=(960, 540), width=1920, height=1080, fill=shade)
    scene.rect(at=(960, 540), width=1920, height=1080, fill=paint.image("stock.png")).transform(
        opacity=0.24
    )


def place_mouse(scene, x, floor, scale, length, shadow=True, **controls):
    # Register the copy to the ball of the supporting foot.
    if shadow:
        contact = scene.group(at=(x - 155 * scale, floor), scale=(scale, scale), pivot=(0, 0))
        contact.path("M95 1 Q127 -2 208 -6 L192 -4 L288 -3 Q164 5 95 1 Z", fill="#783E2D48")
        contact.path("M112 1 L170 -2 L204 0 Q180 3 112 1 Z", fill="#4C261E66")
        forefeet = contact.group()
        forefeet.path("M211 -3 L367 -6 L396 -2 L351 -2 L371 0 L238 0 Z", fill="#622D2457")
        rise = controls.get("rise", 0)
        if isinstance(rise, list):
            forefeet.opacity.linear([(t, max(0, min(1, 4 - 10 * r))) for t, r in rise], fill="freeze")
        elif rise > 0.30:
            forefeet.transform(opacity=0)
        if any(controls.get(k, 0) for k in ("bow", "wash", "wipe", "point", "peer", "bound")):
            forefeet.transform(opacity=0)
    root = scene.group(
        at=(x - 340 * scale, floor - (104 + GROUND) * scale), scale=(scale / 4, scale / 4), pivot=(0, 0)
    )
    copy = root.sequence("mouse.nothing", start=0, duration=length)
    for key, value in controls.items():
        copy.parameter(key, value)
    return copy


def model():
    sheet = n.Scene(1920, 1080, fps=FPS)
    paper(sheet)
    place_mouse(sheet, 435, 917, 2.35, 1)
    place_mouse(sheet, 1488, 917, 2.35, 1, rise=1)
    return sheet


def poses():
    sheet = n.Scene(1920, 1080, fps=FPS)
    paper(sheet)
    poses = (
        (182, 0, 0.94, dict(point=1, listen=0.7)),
        (217, 0, 1, dict(rise=1, twitch=0.2)),
        (188, 0, 0.98, dict(bow=1)),
        (207, 0, 0.99, dict(flinch=1, fold=1)),
        (172, 0, 0.90, dict(peer=1, sniff=0.55)),
        (246, -86, 0.76, dict(bound=8 / keys.BOUND_END, fold=0.8)),
        (230, 0, 1, dict(wash=1, wipe=0.95, blink=1)),
        (230, 0, 1, dict(wash=0.94, wipe=0.31, listen=1, twitch=0.6)),
    )
    for i, (x, dy, size, pose) in enumerate(poses):
        floor = (434, 903)[i // 4]
        place_mouse(sheet, i % 4 * 480 + x, floor + dy, size, 1, shadow=dy == 0, **pose)
    return sheet


def copy_paints(folder):
    """Keep the angle, stride and profile studies on the film's paint sheets."""
    for name in pigment.SHEETS:
        shutil.copyfile(ROOT / "materials" / name, folder / name)
    if (ROOT / "art/stock.png").exists():
        shutil.copyfile(ROOT / "art/stock.png", folder / "stock.png")
    else:
        import stock

        stock.generate().save(folder / "stock.png")


def build(folder):
    from nothing.timeline import Timeline
    import mouse_acting

    folder.mkdir(parents=True, exist_ok=False)
    copy_paints(folder)
    for filename, make in (
        ("mouse", drawing),
        ("model", model),
        ("poses", poses),
        ("crossing", lambda: mouse_acting.take(place_mouse, paper, True)),
        ("pencil", lambda: mouse_acting.take(place_mouse, paper, False)),
    ):
        (folder / (filename + ".nothing")).write_bytes(make().freeze().ncf())
    cut = Timeline(1920, 1080, fps=FPS, name="The gap")
    cut.place("crossing.nothing", start=0, duration=mouse_acting.LENGTH)
    (folder / "composition.timeline").write_bytes(cut.index())
    mouse_acting.write_cues(folder / "cues.json")
    shutil.copyfile(Path(__file__).with_name("mouse_profile.md"), folder / "README.md")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("output", type=Path)
    build(parser.parse_args().output)
