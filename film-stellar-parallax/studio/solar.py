"""Sol. Hold the contour while the pigment catches and lifts on twos and threes."""

import nothing as n
from nothing import paint


PROFILE = (.16, .93, 1, .82, .22)

# One drawing for the whole Sun, ten times a second.
PRINTS = (0, 2, 1, 3, 1, 2, 3, 0, 1, 3, 2, 0, 3, 1, 0, 3, 1, 2, 0, 2)
FRAMES = [12*i + f for i in range(4) for f in (0, 2, 5, 7, 10)]


def expose(prop, values):
    keys = list(zip(FRAMES, values, strict=True))
    prop.hold([*keys, (48, values[0])], repeat=50, fill="freeze")


def underpainting(star):
    star.rect(at=(0, 0), width=400, height=400, fill=paint.image("brushes/sol-dust.png"))
    for angle, curve, width, colour, tip in [
        (-31, "M-94 -10 C-69 81 34 96 103 -3", 69, "#FB4B2499", "scumble"),
        (170, "M-93 -10 C-76 78 64 93 91 -25", 65, "#FC4A1CA8", "scumble"),
        (7, "M-65 -27 C-68 59 -5 74 62 -1", 29, "#FF6D2DC8", "wash"),
        (98, "M-66 -21 C-69 47 -6 79 70 7", 28, "#FF8C34C9", "wash"),
    ]:
        stroke = star.group(rotation=angle).path(curve).stroke(colour, width=width)
        stroke.brush(f"brushes/{tip}.png", widths=PROFILE)


def corona() -> n.Scene:
    """The sharp bristles and their glow share each exposure."""
    page = n.Scene(256, 256, fps=24)
    light = page.group(name="dry-brush", at=(128, 128))
    # Angle, fixed cubic, width, colour, brush and offset in the ink cycle.
    # Neighbours touch the paper at different phases of the same motion.
    strokes = [
        (-66, "M-59 4 C-33 68 28 62 55 1", 28, "#FFB553EC", "loaded", 8),
        (209, "M-35 -22 C-40 47 32 61 57 9", 15, "#FFCD8BE3", "loaded", 15),
        (-30, "M-35 9 C-24 50 47 54 43 -24", 11, "#FFFFEBFF", "loaded", 2),
        (121, "M-54 -5 C-43 60 -4 38 38 24", 10, "#FFF9DFFF", "loaded", 9),
        (35, "M-48 -8 C-40 47 5 62 72 12", 10, "#FFF2C5F4", "rake", 16),
        (5, "M-61 -6 C-39 68 16 79 79 -8", 20, "#FFE599F8", "rake", 3),
        (60, "M-79 -26 C-72 63 21 86 75 20", 14, "#FFBD65A9", "rake", 10),
        (169, "M-69 -22 C-56 61 31 85 76 6", 20, "#FFE39CFF", "rake", 17),
        (-42, "M-84 16 C-32 90 55 66 73 -21", 18, "#FFBE7795", "rake", 4),
    ]
    for i, (start, end) in enumerate(zip(FRAMES, FRAMES[1:] + [48])):
        cel = light.group(name=f"pigment-{i}")
        # Brush href is fixed. Expose one complete set of tips at a time.
        keys = {0: 0, start: 1, end: 0, 48: int(i == 0)}
        cel.opacity.hold(sorted(keys.items()), repeat=50, fill="freeze")
        for angle, curve, width, colour, tip, offset in strokes:
            phase = (i + offset) % len(FRAMES)
            suffix = f"-{phase}" if phase else ""
            stroke = cel.group(rotation=angle).path(curve).stroke(colour, width=width)
            stroke.brush(f"brushes/sol-{tip}{suffix}.png", widths=PROFILE)
    return page


def surface(star):
    face = star.group(name="photosphere")
    for cel in range(4):
        mark = face.group(name=f"impression-{cel}")
        expose(mark.opacity, [int(p == cel) for p in PRINTS])
        mark.rect(at=(0, 0), width=120, height=120, fill=paint.image(f"brushes/sol-{cel}.png"))


def sun() -> n.Scene:
    page = n.Scene(640, 640, fps=24)
    star = page.group(name="sun", at=(320, 320))
    underpainting(star)
    # Sample the very same paint twice. Light spreads only where ink remains.
    glow = star.sequence("corona.nothing", at=(-128, -128), start=0, duration=2400,
                         blend_mode="screen", opacity=.75)
    glow.blur(5)
    star.sequence("corona.nothing", at=(-128, -128), start=0, duration=2400)
    surface(star)
    return page
