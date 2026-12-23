"""A wider patch of the night sky for the turn towards the orbital plane.

Coordinates are relative to the centre of the lens. There is extra sky on
all four sides for the pan. The long strokes lead towards the gap above
the Sun, leaving darker paper behind Vega and the returning sightlines.
"""

from random import Random

from nothing import paint


def clouds(sky):
    """Build up light in short, broken passes over two broad indigo washes."""
    def sweep(colour, width, d, tip="scumble"):
        stroke = sky.path(d).stroke(colour, width=width)
        stroke.brush(f"art/brushes/{tip}.png", widths=(.14, .84, 1, .38, .08))

    sweep("#2B51A360", 923, "M-1720 586 Q-800 312 616 -1002")
    sweep("#54358150", 715, "M-1630 160 C-810 240 -520 -89 417 -951")
    sweep("#3458AD50", 566, "M-1456 522 Q-642 58 280 -755", "wash")
    sweep("#58429A68", 490, "M-1116 256 Q-688 -158 -143 -338")
    sweep("#4D8BCD57", 393, "M-1323 332 Q-757 173 -175 -340")
    sweep("#4BA4DF6C", 344, "M-677 -10 C-389 -144 -312 -244 197 -633")
    sweep("#8D92CB53", 255, "M-1040 202 C-808 93 -636 -63 -303 -165")
    sweep("#8C73B98E", 208, "M-450 -223 Q-96 -348 122 -678")
    sweep("#6C8CCE60", 172, "M-1577 409 Q-1127 265 -803 57", "wash")
    sweep("#98B2F05D", 126, "M-1108 213 C-731 83 -705 -23 -360 -129")
    sweep("#839BDF7D", 102, "M-522 -180 Q-305 -222 -165 -384 M-120 -391 Q0 -456 127 -681")
    sweep("#F3C0B66A", 96, "M-825 44 Q-695 -46 -600 -37")
    sweep("#FEDDAB5A", 84, "M-365 -206 Q-227 -270 -177 -352")

    # A fork of dark dust, then two slivers of light on its lower lip.
    sweep("#0D154297", 158, "M-1006 198 Q-637 -70 -440 -123 Q-204 -221 55 -584")
    sweep("#050B2A87", 69, "M-827 130 Q-702 -12 -534 -41 Q-447 -46 -335 -205", "wash")
    sweep("#1010318D", 61, "M-681 8 C-390 -50 -338 -297 -39 -410")
    sweep("#9CDBFF74", 55, "M-964 191 Q-812 108 -745 95 M-671 46 Q-562 -42 -460 -46")
    sweep("#BBA1E569", 43, "M-380 -132 Q-310 -143 -261 -216 M-197 -268 L-84 -388", "drag")

    # Carry just a trace of the brushwork across the other side of the shot.
    sweep("#263F8D61", 479, "M-480 731 Q586 268 1415 -554")
    sweep("#3E519734", 377, "M46 613 Q573 301 1092 -143", "wash")
    sweep("#5B499439", 298, "M341 295 Q578 164 807 -19")
    sweep("#396AA441", 152, "M484 305 Q974 -18 1276 -391")


def stars(sky):
    """Lay fine diamond flecks in the wash, with denser knots along the fold."""
    rng = Random(2124)
    knots = [(-1130, 233), (-926, 163), (-730, 12), (-602, -34),
             (-465, -185), (-265, -284), (-98, -436), (90, -596)]
    # Paint one path per size and pigment, as in the last shot over the lake.
    for r, colour, loose, clustered in [
        (.8, "#C0DEFF80", 740, 580), (1, "#B9D4FFA6", 384, 220),
        (1.4, "#B6D6FFD5", 183, 64), (1.6, "#FFDDABB6", 88, 56),
        (2, "#D7E6FAE2", 63, 14), (2.7, "#FFF2C7C9", 18, 5),
    ]:
        dots = []
        for i in range(loose + clustered):
            if i < loose:
                x, y = rng.uniform(-1450, 1450), rng.uniform(-830, 830)
            else:
                a, b = rng.choice(knots)
                dx = rng.gauss(0, 80)
                x, y = a + dx, b - .62*dx + rng.gauss(0, 42)
            if 472 < x < 719 and -480 < y < -211:
                continue  # keep the pointer above Vega clear
            dots.append(f"M{round(x)} {round(y)}l{r} -{r} {r} {r} -{r} {r}Z")
        sky.path(" ".join(dots), fill=colour)

    # The brightest few have a pool of blue around a warm pinprick.
    halo = paint.radial((0, 0), 29, [
        (0, "#DCF3FFC4"), (.13, "#67B1F787"), (.48, "#4386E731"), (1, "#2C61C000"),
    ])
    for x, y, scale, tilt in [
        (-1011, 212, .72, 3), (-773, -449, .52, -8), (-734, 97, .86, 11),
        (-463, -298, .61, -3), (-324, 262, .42, 5), (-194, -362, .86, 8),
        (-135, -410, .47, -3), (236, -277, .6, 7), (598, 65, .68, -2),
        (674, -157, .39, 5), (946, -124, .56, 8), (981, 313, .62, -11),
    ]:
        point = sky.group(at=(x, y), rotation=tilt, scale=(scale, scale))
        point.circle(at=(0, 0), r=29, fill=halo)
        point.path("M0 -12 Q1 -1 9 0 Q1 1 0 11 Q-1 1 -10 0 Q-1 -1 0 -12Z", fill="#CBECFFF2")
        point.circle(at=(0, 0), r=2.2, fill="#FFF3CEFF")


def draw(group):
    group.rect(at=(0, 0), width=2900, height=1660, fill=paint.radial((-374, -242), 1510, [
        (0, "#142054FF"), (.35, "#0B1541FF"), (.78, "#060D2BFF"), (1, "#050920FF"),
    ]))
    clouds(group.group(name="milky-way"))
    stars(group.group(name="distant-clusters"))
