"""Light on paper. Move the highlight by exposing successive painted marks.

The blue of Vega and the gold of its reflection use the same shutter. A glint
can cross a drawing in several exposures without shifting the pigment, the
planet, or the point whose position we measure.
"""

from itertools import cycle
from pathlib import Path

import nothing as n
from nothing.exposure import Sheet


# Five exposures in half a second. Numbers in each performance count cels
# from zero, and brightness is a percentage of the original pigment.
CADENCE = (2, 3, 2, 3, 2)
BROAD = (0.44, 0.97, 1, 0.48)
RIM = (0.45, 1, 0.72, 0.08)
AIR = (0.26, 1, 0.85, 0.15)
CORONA = (0.52, 1, 0.93, 0.52)


class Pulse:
    """Give all the layers of a light a common loop and an unhurried rest."""

    def __init__(self, cels: int, repeat: int):
        sheet = Sheet(zip(range(cels), cycle(CADENCE)))
        self.frames = {cel: start for start, _, cel in sheet.spans()}
        self.duration = sheet.duration
        self.repeat = repeat

    def wash(self, layer, levels: dict[int, int]):
        """Hold each value to the next cue. End on the opening exposure."""
        keys = [(self.frames[cel], value / 100) for cel, value in sorted(levels.items())]
        keys.append((self.duration, levels[0] / 100))
        layer.opacity.hold(keys, repeat=self.repeat, fill="freeze")

    def glint(self, parent, name: str, start: int, levels: tuple[int, ...]):
        """A short accent. Start in darkness and extinguish after the last cel."""
        gleam = parent.group(name=name)
        self.wash(gleam, {0: 0, **dict(enumerate(levels, start)), start + len(levels): 0})
        return gleam


def mark(layer, colour: str, width: float, path: str, pressure=BROAD, tip="scumble"):
    """A fixed, tapered stroke. The last byte of each colour sets pigment density."""
    shape = layer.path(path)
    shape.stroke(colour, width=width).brush(f"brushes/{tip}.png", widths=pressure)
    return shape


def vega() -> n.Scene:
    page = n.Scene(144, 144, fps=24)
    star = page.group(name="vega", at=(72, 72))
    pulse = Pulse(cels=30, repeat=40)

    blue = star.group(name="cold-light")
    pulse.wash(blue, {
        0: 81, 4: 83, 5: 87, 6: 92, 7: 97, 8: 100, 10: 98, 11: 95, 12: 92,
        13: 88, 14: 85, 16: 82, 18: 80, 22: 82, 24: 84, 26: 83, 28: 81,
    })
    mark(blue, "#667AF13F", 109, "M-69 12 Q-16 -23 70 -4")
    mark(blue, "#4787E532", 118, "M22 -69 Q-10 -3 -27 65")
    mark(blue, "#709DFF36", 88, "M-49 -41 Q20 -23 57 40")
    mark(blue, "#72B9FC50", 95, "M-61 40 Q-4 5 48 -56", (.3, 1, .88, .3))
    mark(blue, "#91CCFF63", 77, "M-19 -52 Q14 -15 3 57")
    mark(blue, "#89CEFF6B", 64, "M-49 -4 Q-16 -14 50 10")
    mark(blue, "#9DD7F85F", 61, "M22 36 Q7 4 -25 -41", (.41, .96, 1, .24))
    mark(blue, "#ADF1F880", 41, "M-42 13 Q-10 -1 38 -14")
    mark(blue, "#BCDFFF8E", 32, "M1 44 Q4 -4 -6 -45")
    mark(blue, "#DAF4FF87", 42, "M-23 17 Q-5 -10 26 -13", (.42, 1, .87, .51))
    mark(blue, "#FFFBE7C9", 23, "M-21 -1 Q3 1 20 0")
    mark(blue, "#FFF8CF8C", 11, "M3 -34 Q0 -7 -3 31", (.04, 1, .78, .1), "wash")
    mark(blue, "#FFF4D066", 8, "M-28 -4 Q0 -1 28 2", (.12, .8, .96, .06), "drag")

    # A warm flash, a broken band of blue, then a long cold ray.
    flash = pulse.glint(star, "first-glint", 2, (8, 22, 46, 72, 78, 56, 35, 18, 8))
    mark(flash, "#FFF0A9A0", 34, "M-15 -6 Q0 -1 19 7")
    mark(flash, "#FFF2C1DA", 5, "M-36 -6 Q-4 -2 33 3", (.06, .7, 1, .08), "filbert")

    flecks = pulse.glint(star, "flecks-near-the-point", 4, (9, 25, 54, 76, 64, 37, 18, 8))
    mark(flecks, "#DEF5FEA8", 4.4,
         "M-26 8 Q-17 -6 -6 -19 M-22 13 Q-11 -3 -1 -17 M1 19 Q11 6 20 -6",
         (.12, .94, .78, .08), "drag")
    edge = pulse.glint(star, "edge-of-the-wash", 6, (6, 20, 38, 58, 49, 35, 19, 8))
    mark(edge, "#ADE3FFA5", 3.6,
         "M-31 5 Q-24 -5 -19 -10 M-26 -11 L-19 -19 M-6 -22 Q1 -29 5 -34 "
         "M11 24 Q21 8 30 0 M11 29 Q16 22 18 18", (.09, 1, .72, .06), "drag")
    ray = pulse.glint(star, "last-ray", 6, (12, 29, 55, 72, 60, 44, 32, 18, 10, 4))
    mark(ray, "#C3E5FFE3", 6, "M4 -46 Q-1 -7 -4 41", (.03, .87, 1, .09), "drag")
    mark(ray, "#D8F0FFCC", 2.6, "M2 -24 L5 -42 M-2 20 L-4 37", (.96, .9, .14), "filbert")

    # Leave the white point entirely independent of the glint.
    star.path(
        "M-1 -33 Q2 -6 6 -4 Q10 -2 24 -1 Q6 1 4 5 Q1 10 1 29 "
        "Q-1 9 -5 4 Q-9 1 -26 0 Q-8 -2 -5 -5 Q-2 -9 -1 -33Z",
        fill="#FFF8CEFF",
    ).transform(rotation=7)
    star.path("M-7 -3 Q-5 -8 2 -8 Q9 -7 8 1 Q7 8 0 8 Q-10 7 -7 -3Z", fill="white")
    return page


def gold() -> n.Scene:
    """The thumbnail and each touch of the ruler share this honey light."""
    page = n.Scene(200, 200, fps=24)
    honey = page.group(name="honey", at=(100, 100))
    pulse = Pulse(cels=30, repeat=23)
    pulse.wash(honey, {
        0: 90, 4: 91, 5: 93, 6: 96, 7: 99, 9: 100, 11: 98, 12: 96, 14: 94, 16: 92, 20: 90,
    })
    mark(honey, "#DB71473E", 154, "M-72 -61 Q29 -5 81 49")
    mark(honey, "#FD903D4B", 159, "M-95 27 C-42 -7 1 -9 90 -30")
    mark(honey, "#FFB44162", 137, "M19 90 Q6 -5 -30 -88", (.26, .98, 1, .36))
    mark(honey, "#FFC35469", 115, "M-47 70 Q4 4 61 -66")
    mark(honey, "#FFC26076", 100, "M-54 -32 Q-6 13 57 25")
    mark(honey, "#FFC77173", 76, "M-61 24 Q-17 -6 57 -17", (.3, .91, 1, .44))
    mark(honey, "#FFDA888F", 62, "M20 37 Q-1 0 -15 -36")
    mark(honey, "#FFDE93A9", 35, "M-35 10 Q-7 -2 34 -9")
    tip = pulse.glint(honey, "glancing-gold", 4, (5, 11, 22, 37, 54, 66, 62, 49, 31, 15, 8))
    mark(tip, "#FFF6A99B", 7, "M-36 18 Q-22 -3 -13 -20 M14 16 L31 -8", (.22, 1, .7, .13), "drag")
    return page


def ice() -> n.Scene:
    """Brief narrow streaks in the field of the telescope."""
    page = n.Scene(200, 200, fps=24)
    blue = page.group(name="ice", at=(100, 100))
    pulse = Pulse(cels=25, repeat=26)
    pulse.wash(blue, {
        0: 82, 4: 83, 5: 86, 6: 91, 7: 94, 8: 98, 10: 96, 11: 92, 12: 90,
        13: 87, 15: 84, 18: 82,
    })
    mark(blue, "#7797FF63", 163, "M-87 -58 Q-20 3 81 57")
    mark(blue, "#6BAEF96B", 183, "M56 -90 Q-11 2 -48 82")
    mark(blue, "#91CAFF65", 149, "M-97 23 Q22 -23 97 -7", (.42, 1, 1, .5))
    mark(blue, "#8BD0F680", 105, "M-22 -75 Q-8 -16 33 80")
    mark(blue, "#AADFFF98", 103, "M-56 37 Q-3 14 46 -48")
    mark(blue, "#B9E0FFA2", 69, "M-46 -16 Q-6 10 46 12")
    mark(blue, "#C4F2FFAB", 43, "M-8 43 Q2 -7 5 -47")
    streak = pulse.glint(blue, "blue-streak", 5, (6, 14, 24, 45, 57, 49, 37, 21, 8))
    mark(streak, "#D7F4FFB0", 8, "M-62 -5 Q-12 -3 58 3", (.02, .96, 1, .05), "drag")
    return page


def amber() -> n.Scene:
    """The lamps on the platform stretch the light horizontally under the shade."""
    page = n.Scene(200, 200, fps=24)
    pool = page.group(name="lamplight", at=(100, 100))
    pulse = Pulse(cels=40, repeat=6)
    pulse.wash(pool, {
        0: 74, 6: 75, 8: 77, 10: 79, 12: 80, 14: 79, 15: 78, 17: 76, 20: 74, 25: 73,
    })
    mark(pool, "#DB623234", 168, "M-96 9 Q-10 -30 99 11")
    mark(pool, "#ED753837", 144, "M-66 -71 Q16 -10 67 77")
    mark(pool, "#FB90373D", 149, "M70 -66 Q-13 8 -60 80")
    mark(pool, "#FF942568", 115, "M-32 88 Q8 29 23 -79", (.46, 1, .96, .28))
    mark(pool, "#FFB54358", 119, "M-18 -67 Q6 -22 16 73")
    mark(pool, "#FFB03D80", 101, "M-70 -16 Q-8 8 72 1")
    mark(pool, "#FFBC5363", 70, "M44 47 Q3 9 -39 -53")
    mark(pool, "#FFD87880", 72, "M-53 12 Q-13 -11 50 4", (.42, .89, 1, .41))
    mark(pool, "#FFF09D91", 35, "M-31 -7 Q2 -1 31 -7")
    mark(pool, "#FFE59793", 36, "M6 -24 Q-2 -2 -3 31")
    wick = pulse.glint(pool, "under-the-shade", 5, (6, 12, 20, 29, 37, 42, 38, 30, 23, 17, 10, 5))
    mark(wick, "#FFFBB484", 23, "M-24 6 Q1 2 25 5")
    mark(wick, "#FFE18864", 7, "M-38 10 L-6 5 M7 4 L41 0", (.11, .8, 1, .05), "drag")
    return page


def airglow() -> n.Scene:
    """The lower edge of this sheet always faces the Sun in the two orbital views."""
    page = n.Scene(248, 248, fps=24)
    sky = page.group(name="sunward", at=(124, 124))
    pulse = Pulse(cels=35, repeat=32)
    mark(sky, "#328DF71B", 146, "M-95 41 Q-24 -40 84 -58", AIR)
    mark(sky, "#5290EA2D", 91, "M79 -56 Q102 37 1 88", AIR)
    mark(sky, "#377ED81D", 92, "M-37 75 Q-95 22 -39 -57", AIR)
    mark(sky, "#335FD31D", 83, "M-80 -22 Q8 -98 59 -16", AIR)
    rim = mark(sky, "#62C8FF44", 94, "M-72 4 Q-10 87 74 3", AIR)
    pulse.wash(rim, {
        0: 78, 7: 80, 9: 84, 11: 89, 12: 94, 13: 97, 14: 100,
        16: 97, 18: 92, 19: 90, 20: 86, 22: 83, 24: 80, 28: 78,
    })
    mark(sky, "#87D5FF53", 49, "M50 -14 Q55 46 -9 41", AIR)
    mark(sky, "#90C8FF4B", 45, "M-56 -7 Q-40 51 14 40", AIR)
    mark(sky, "#98EAFF30", 13, "M-51 8 Q-34 52 11 41", RIM, "drag")
    mark(sky, "#A2F2FF29", 10, "M14 40 Q40 32 43 -6", (.07, 1, .78, .07), "wash")

    # The Earth occludes the wash. Two finer strokes catch light in front of it.
    sky.sequence("earth.nothing", start=0, duration=2400, at=(-48, -48))
    arc = pulse.glint(sky, "sunlit-air", 10, (5, 16, 28, 41, 56, 65, 58, 43, 31, 23, 15, 9, 4))
    mark(arc, "#ADF3FF9A", 8, "M-41 7 C-32 42 -4 48 23 32", (.07, .62, 1, .16), "drag")
    mark(arc, "#91D7FF93", 4, "M-33 32 Q-22 45 -9 44 M-8 46 Q2 46 9 43",
         (.17, .76, .5, .07), "filbert")
    return page


def sun() -> n.Scene:
    page = n.Scene(640, 640, fps=24)
    star = page.group(name="sun", at=(320, 320))
    pulse = Pulse(cels=40, repeat=27)

    # Keep the sky visible through the outer strokes.
    far = star.group(name="reflected-colour")
    mark(far, "#DD675725", 412, "M-316 19 Q-31 -32 293 64", (.64, .94, 1, .68))
    mark(far, "#D2715126", 372, "M69 -283 Q-109 -31 -42 300", (.72, .95, 1, .54))
    mark(far, "#CE554520", 304, "M-221 156 C-111 -83 38 -126 249 -106", CORONA)
    mark(far, "#B9605021", 293, "M228 -141 Q148 101 -93 232", CORONA)
    mark(far, "#E7893F32", 298, "M-209 -125 Q-39 -65 168 170", CORONA)
    mark(far, "#FA863127", 307, "M140 207 Q-44 13 -140 -203", CORONA)
    mark(far, "#EA7A3717", 262, "M-172 203 Q-12 -4 175 -224", CORONA)
    mark(far, "#FF8B393A", 256, "M-207 53 Q-56 -69 220 -65", CORONA)
    mark(far, "#FC864438", 204, "M207 -88 Q20 88 -168 110", CORONA)

    glow = star.group(name="light-on-paper")
    pulse.wash(glow, {
        0: 90, 4: 91, 6: 93, 8: 95, 10: 97, 12: 99, 14: 100, 16: 99,
        18: 97, 20: 94, 22: 92, 25: 90, 28: 89, 35: 90,
    })
    mark(glow, "#EA725228", 149, "M-54 132 C-163 81 -158 -65 -30 -138", CORONA)
    mark(glow, "#FF835324", 169, "M100 -123 C181 -38 135 111 17 146", CORONA)
    mark(glow, "#F3924430", 136, "M-101 -35 Q-60 -104 94 -77", CORONA)
    mark(glow, "#F38B3725", 141, "M104 18 Q92 107 -51 87", CORONA)
    mark(glow, "#FFAF3453", 176, "M-145 57 Q-99 -61 111 -90", CORONA)
    mark(glow, "#FF9C3442", 156, "M-84 121 Q60 78 112 -70", CORONA)
    mark(glow, "#FFB94776", 148, "M-120 -41 Q-24 26 114 39", CORONA)
    mark(glow, "#FFAA3460", 142, "M68 -117 Q-63 -22 -73 93", CORONA)
    mark(glow, "#FFA13776", 91, "M48 83 Q99 14 46 -57", CORONA)
    mark(glow, "#FFAC4073", 96, "M-43 -84 Q-108 -10 -33 56", CORONA)

    haze = star.group(name="corona")
    mark(haze, "#FFB534AA", 132, "M-80 -17 Q0 14 80 12", (.58, 1, .97, .58))
    mark(haze, "#FFCF4A99", 144, "M35 -77 Q-14 -2 6 81", (.62, .93, 1, .78))
    mark(haze, "#FFD269A0", 64, "M-62 23 Q-57 -44 10 -56", CORONA)
    mark(haze, "#FFBB60B3", 54, "M79 -3 Q37 -73 -24 -45", CORONA)
    mark(haze, "#FFBC57AD", 64, "M57 -7 Q53 63 -15 46", CORONA)
    mark(haze, "#FFAD3DC5", 71, "M-68 -15 Q-48 53 16 45", CORONA)
    mark(haze, "#FFDC7754", 11, "M-39 26 C-52 -2 -32 -48 11 -41", (.09, .81, 1, .31), "drag")
    mark(haze, "#FFBD4959", 14, "M-14 44 C19 50 45 28 42 -12", (.38, 1, .62, .02), "drag")
    mark(haze, "#FFD65DA0", 15, "M-28 -27 Q6 -56 33 -17", (.22, .87, .7, .1), "wash")
    mark(haze, "#FFC45BA1", 13, "M33 -9 Q40 21 13 33", (.25, 1, .91, .21), "wash")

    # Stagger the starts by four cels to carry the eye clockwise around the disc.
    left = pulse.glint(star, "near-the-rim", 2, (5, 14, 24, 39, 60, 77, 82, 74, 57, 39, 26, 14, 6))
    mark(left, "#FFE2758B", 16, "M-38 10 Q-43 -25 -11 -37", (.16, .86, 1, .29), "wash")
    mark(left, "#FFF0B6A8", 6, "M-43 2 Q-44 -17 -29 -31 M-25 -35 Q-19 -40 -9 -41",
         (.04, .91, .82, .16), "drag")
    top = pulse.glint(star, "crown", 6, (5, 12, 23, 41, 62, 80, 84, 73, 56, 37, 21, 10, 4))
    mark(top, "#FFCF6276", 17, "M-31 -33 Q3 -58 38 -24", (.15, .87, .74, .3), "wash")
    mark(top, "#FFF5BBCE", 5, "M-27 -36 Q-15 -46 6 -43 M13 -42 Q21 -39 28 -34",
         (.04, .81, .77, .21), "drag")
    mark(top, "#FFE985A3", 4, "M-38 -35 Q-28 -46 -18 -47 M-8 -51 Q2 -52 14 -49",
         (.1, .73, 1, .05), "filbert")
    right = pulse.glint(star, "afterglow", 10, (5, 14, 25, 40, 54, 60, 57, 45, 32, 22, 16, 10, 6, 3))
    mark(right, "#FFDF828F", 10, "M-3 -50 C21 -47 52 -32 47 11", (.09, .85, .76, .01), "drag")
    mark(right, "#FFEC9FBF", 4, "M16 -48 Q37 -40 46 -19 M49 -12 L50 -4", (.06, .8, .42, .03), "drag")

    disc = star.group(name="hot-centre")
    disc.path(
        "M-33 -5 C-31 -22 -18 -37 4 -34 C25 -33 34 -17 34 2 Q33 18 22 26 "
        "Q11 36 -6 34 C-24 32 -38 16 -33 -5Z", fill="#FFD469FF",
    )
    mark(disc, "#FFD964F0", 10, "M-31 2 Q-27 -28 4 -34 Q28 -32 33 -1", (.05, .92, .87, 1, .08), "wash")
    mark(disc, "#FFF59ADB", 36, "M-35 3 Q0 -24 32 -12", CORONA)
    mark(disc, "#FFA343CC", 16, "M-28 15 Q-9 38 20 24", (.24, .73, 1, .11), "wash")
    mark(disc, "#FFE996F9", 10, "M-31 -7 Q-25 -28 1 -31", (.23, 1, .8, .05), "filbert")
    mark(disc, "#FFF9CDFF", 5, "M-26 -13 Q-20 -25 -6 -26", (.31, 1, .96, .66), "filbert")
    mark(disc, "#FFF0A090", 31, "M-20 -2 Q-1 -25 27 -17", CORONA)
    mark(disc, "#FFA142CC", 8, "M6 29 Q25 22 29 7", RIM, "drag")
    mark(disc, "#FFF5B5FF", 6, "M-27 -13 Q-16 -30 -5 -27", RIM, "drag")
    return page


def lamplight() -> n.Scene:
    """On the glass the reflection is long, broken, and much slower to fade."""
    pane = n.Scene(2260, 1280, fps=24)
    mark(pane, "#FF9B451E", 186, "M269 189 L1271 105 M1559 75 L1950 32", RIM, "wash")
    mark(pane, "#EF9E5232", 48, "M261 162 L741 127 M757 126 L872 119 M1628 109 L1937 83",
         (.8, 1, .91, .7), "filbert")
    mark(pane, "#FFC77050", 37, "M267 164 L728 128 M757 125 L876 118 M1863 91 L1978 84",
         (1, .8, .8), "drag")
    glow = pane.group(name="yellow-in-the-pane")
    pulse = Pulse(cels=45, repeat=12)
    pulse.wash(glow, {
        0: 78, 3: 80, 6: 83, 8: 85, 10: 88, 11: 90, 13: 93, 15: 95,
        16: 93, 18: 90, 21: 87, 24: 84, 26: 80, 29: 78, 32: 76,
    })
    mark(glow, "#FF9A3431", 140, "M176 202 Q443 131 798 133")
    mark(glow, "#FFC46042", 65, "M209 169 Q413 147 774 125", (.33, 1, .9, .24))
    mark(glow, "#FFCB632F", 68, "M717 137 Q793 113 924 120")
    mark(glow, "#F9A73D33", 106, "M1614 118 Q1817 64 2017 83")
    mark(pane, "#92B9F010", 116, "M1456 738 L1679 92 M1517 817 L1764 62", RIM, "drag")
    mark(pane, "#FFCE8752", 6, "M627 836 L645 835 M777 171 L898 160", RIM, "filbert")
    return pane


def build(root: Path) -> dict[str, bytes]:
    paintings = {
        "vega": vega, "gold": gold, "ice": ice, "amber": amber,
        "airglow": airglow, "sun": sun, "lamplight": lamplight,
    }
    return {f"art/{name}.nothing": paint().freeze().ncf() for name, paint in paintings.items()}
