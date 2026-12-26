"""The Uptown Palace. Three banks of lamps and a hand-lettered enamel sign."""

import math

import cutouts
import last_dash
import lettering
import pigment as ink
import rooftops
from common import MARQUEE, TV_OFFSET
from cutouts import place
from drawing import paint

NIGHT = "#150F25FF"


def neon(g, x, y, r, color):
    lamp = place(g, (x, y))
    lamp.circle(at=(0, 0), r=r, fill=paint.radial((0, 0), r, [(0, color), (0.32, color[:7] + "49"), (1, color[:7] + "00")]))


# On the continuous cut these two attacks land at 1364 and 1389.
# Each word wakes as the mouse reaches it. When he turns to read the
# whole sign the two sets of letters wink in order. The board stays lit.
TITLE_CUES = (861, 886)
FLICKER = {
    1: (.42, 1),
    2: (.06, 1),
    3: (.65, 1),
    6: (1, .42),
    7: (1, .06),
    8: (1, .65),
}


def billing(g, f):
    """Set two equal words on either side of the centre of the crown."""
    colors = (
        ("#081046FF", ink.BLUE, .63),
        ("#890A2DFF", ink.VERMILION, .78),
    )
    height, tracking, gap = 242, 10, 166
    lines = [lettering.line(word, height, tracking) for word in lettering.TITLE.upper().split()]
    x = 2302 - (sum(width for width, _ in lines) + gap) / 2
    exposure = FLICKER.get(f-last_dash.LOOK, (1, 1))
    for (width, letters), palette, cue, level in zip(lines, colors, TITLE_CUES, exposure, strict=True):
        if f < cue:
            break
        centre = 574 - .021 * (x - 1365)
        neon(g, x + width/2, centre, width * .68, "#FFF2C88C")
        # The offset impression and the gouache share a single exposure.
        layer = g if level == 1 else g.group(opacity=level)
        panel = place(layer, (x, centre - height/2), -1.2)
        for px, _, path in letters:
            place(panel, (px+7, 8)).path(path, fill="#B243236E")
        for i, letter in enumerate(letters):
            lettering.print_letter(place(panel, (letter.x, 0)), letter, height, i, *palette)
        x += width + gap

    # The mouse has cleared the lower panel. Reveal the script in a single
    # sweep as the camera opens, then leave it steady under the blinking type.
    sweep = f - last_dash.LOOK + 6
    if sweep > 0:
        h = 116
        w, path = lettering.brush_script(lettering.SUBTITLE, h)
        tag = place(g, (2302 - .54*w, 770 - h/2 + .0113*w), -1.2, 1.08, 1)
        if sweep < 6:
            x = (w + 60) * sweep / 6
            tag.mask().path(f"M-8 -4 H{x} L{x-60} {h+4} H-8 Z")
        tag.path(path, fill="#240D2BFF")
        ink.lay(tag, ink.WINE, (-3, -4, w+3, h+4), opacity=.44, mask=path)


def enamel(g, path, base, swatch, box, strength, turn=0):
    """Follow the rolled edge or the length of the metal with the brush."""
    g.path(path, fill=base)
    ink.lay(g, swatch, box, mask=path, opacity=strength, turn=turn)


def scaffold(g):
    """Open ironwork against the sky. The catwalk carries on to the next roof."""
    iron, rust = "#100D24FF", "#9D4D40FF"
    # Far tie rods sit in the cool of the building. Leave generous sky
    # between bays, especially below the mouse on his way out.
    back = place(g, (1228, 111), -1.35)
    for i in range(7):
        p = place(back, (i*305, 0))
        p.path("M0 10 L8 4 L316 279 L305 282 Z M305 0 L311 6 L-1 287 L-6 279 Z",
               fill="#191537FF")
        p.path("M0 853 L14 841 L310 1156 L293 1163 Z M302 837 L317 849 L2 1184 L-9 1170 Z",
               fill=iron)
    for i in range(8):
        p = place(back, (i*305, 0))
        p.path("M-10 -18 L10 -18 L15 1460 L-13 1460 Z M-34 -3 L36 -3 L35 21 L-33 21 Z",
               fill=iron)
        p.path("M6 -16 L10 -17 L10 295 L6 240 Z M-10 866 L-1 865 L-8 1158 Z", fill=rust)
    back.path("M-33 -4 L2169 -8 L2168 10 L-33 15 Z M-10 64 L2142 59 L2142 65 L-9 72 Z "
              "M-11 131 L2141 125 L2140 135 L-10 142 Z M-44 1108 L2181 1095 L2180 1129 L-43 1143 Z",
              fill=iron)
    back.path("M-32 -4 L2167 -8 L2166 -5 L1139 -1 L1185 -3 L-26 1 Z "
              "M-40 1108 L2181 1095 L1489 1107 L1517 1104 L-40 1116 Z", fill=rust)
    # Service ladder, one slack power lead, then the shadow from the deck.
    ladder = place(g, (1083, 191), -.45)
    for i in range(20):
        rung = place(ladder, (0, i*69))
        rung.path("M-1 0 L96 -2 L95 7 L-2 10 Z", fill=iron)
        rung.path("M0 0 L94 -2 L91 1 L3 3 Z", fill=rust)
    ladder.path("M-7 1400 L-6 17 Q-7 -66 80 -65 L162 -66 L162 -49 L79 -50 "
                "Q9 -52 8 20 L9 1400 Z M84 1400 L82 10 Q82 -30 117 -30 L154 -30 L154 -16 "
                "L120 -16 Q96 -16 97 13 L100 1400 Z", fill=iron)
    g.path("M1040 989 Q1393 1290 1824 961 Q1395 1307 1040 998 Z "
           "M2440 975 Q2920 1302 3510 941 Q2926 1320 2440 986 Z", fill=iron)
    g.path("M3389 857 L4380 853 L4412 1510 L3620 1520 L3616 903 L3390 917 Z "
           "M3411 896 L3444 895 L3626 1074 L3619 1108 Z", fill=iron)


def lamps(g):
    """Enamel shades hang over the top return, well clear of the lettering."""
    for x, y, angle in ((1571, 249, -6), (2298, 202, -1), (3036, 222, 4)):
        shade = place(g, (x,y), angle)
        shade.path("M-39 1 L-41 -50 Q-40 -92 0 -92 Q40 -92 37 -43 L23 -42 "
                   "Q23 -79 0 -79 Q-28 -79 -26 -47 L-26 0 Z", fill=NIGHT)
        shade.path("M14 -56 L46 -56 L55 -31 Q93 -19 103 8 Q43 21 -43 10 "
                   "Q-39 -21 7 -31 Z", fill="#100D20FF")
        shade.path("M-36 3 Q-20 -22 25 -25 L12 -22 L3 -11 Z M-39 -50 Q-39 -94 5 -90 "
                   "Q-31 -88 -34 -52 Z", fill="#845061FF")
        shade.path("M-40 10 Q15 -1 102 8 Q48 32 -40 10 Z", fill="#FFCA63FF")
        shade.ellipse(at=(28, 14), rx=22, ry=7, fill="#FFF5C0FF")
        neon(shade, 29, 18, 105, "#FFBE538F")


def palace(g):
    """A scalloped, hand-painted panel bolted to the steelwork."""
    scaffold(g)
    # A curved lintel and cut-away corners leave the two end posts proud.
    shell = ("M1159 893 L1168 422 L1215 413 L1220 317 L1415 300 L1455 253 "
             "Q1810 251 2133 215 Q2307 187 2461 208 Q2744 229 3155 218 L3197 262 "
             "L3382 268 L3390 363 L3432 374 L3439 877 Z")
    enamel(g, shell, "#68142BFF", ink.VERMILION, (1155,187,3446,890), .70, 2)
    g.path("M1221 317 L1415 300 L1455 253 Q1810 251 2133 215 Q2307 187 2461 208 "
           "Q2744 229 3155 218 L3197 262 L3382 268 L3381 283 L3188 277 L3147 235 "
           "Q2762 248 2460 220 Q2300 207 2136 231 Q1800 269 1464 269 L1422 318 "
           "L1221 331 Z", fill="#F5AE53FF")
    g.path("M1223 321 L1414 301 L1455 253 L1731 248 L1570 256 L1591 254 "
           "L1460 260 L1419 307 Z M2026 228 Q2269 168 2618 219 Q2310 185 2159 215 Z",
           fill="#FFE8A1CD")
    recess = ("M1217 885 L1220 434 Q1299 423 1303 359 L1467 346 L1509 308 "
              "Q2290 246 3082 275 L3124 310 L3295 315 Q3300 377 3381 382 L3379 882 Z")
    enamel(g, recess, "#230D28FF", ink.WINE, (1212,246,3390,890), .53)
    face = ("M1243 878 L1241 454 Q1317 441 1320 377 L1474 364 L1514 327 "
            "Q2330 265 3074 295 L3117 329 L3278 333 Q3288 396 3360 403 L3358 875 Z")
    enamel(g, face, paint.radial((2280, 554), 1190, [
        (0, "#FFF4CDFF"), (.62, "#FFDF9AFF"), (1, "#EA9444FF")]),
        ink.CREAM, (1214,259,3379,892), .70, 2)
    # Cast lip. A second dry pass follows the arc of the glass.
    g.path("M1241 454 Q1317 441 1320 377 L1474 364 L1514 327 Q2330 265 3074 295 "
           "L3117 329 L3278 333 Q3288 396 3360 403 Q3282 404 3267 348 L3111 344 "
           "L3064 312 Q2276 293 1525 354 L1485 393 L1339 405 Q1322 458 1265 476 "
           "L1243 831 Z", fill="#983D2775")
    ink.pin(g, ink.CREAM, [(1260,354),(3354,256),(3345,592),(1264,686)],
            mask="M1327 443 Q1691 304 2944 329 L2620 348 L2737 348 Q1551 407 1302 636 Z",
            opacity=.42)
    for x, flip in ((1169, 1), (3432, -1)):
        post = place(g, (x, 0), 0, flip)
        enamel(post, "M-17 891 L-24 461 L-2 407 L46 397 L61 457 L58 887 Z",
               "#1B1435FF", ink.BLUE, (-28,393,67,899), .51, 1)
        enamel(post, "M-21 465 L-1 411 L44 400 L57 452 L19 459 L23 803 L7 858 "
               "L3 462 Z M38 481 L52 475 L47 805 Z", "#DA7734FF", ink.OCHRE,
               (-27,396,64,865), .62)
        post.path("M-20 463 L0 410 L9 409 Z M3 462 L11 460 L9 734 Z", fill="#FFE99CFF")


def catwalk(g, f):
    """A narrow tray of bulbs under the lip of the inspection walk."""
    # The projecting end of the deck follows the last 290 units of
    # cable. The mouse's contact line becomes horizontal at x=1320.
    deck = ("M1031 895 Q1176 881 1320 864 Q2241 868 3516 855 L3508 955 "
            "Q2211 980 1323 966 L1036 996 Z")
    enamel(g, deck, NIGHT, ink.INDIGO, (1024,849,3520,1004), .42)
    enamel(g, "M1070 904 L1320 876 L3478 867 L3471 936 Q2162 965 1324 950 L1076 977 Z",
           "#661125FF", ink.VERMILION, (1060,859,3483,981), .64)
    g.path("M1031 895 Q1176 881 1320 864 Q2235 868 3515 855 L3514 864 L2532 873 "
           "L2578 871 L1320 873 L1034 903 Z M1320 946 L2520 944 L2147 950 Z",
           fill="#F09B49FF")
    g.path("M1036 996 L1323 966 Q2211 980 3508 955 L3451 987 Q2097 1021 1325 997 "
           "L1085 1021 Z", fill="#120B20FF")

    def rise(x):
        return max(0, 1320-x) * .11

    # The same three banks light across the walk on the approach.
    pitch = 87.5
    for i in range(27):
        t = i / 26
        x = 1138 + i*pitch
        y = 912 - 12*t + 24*t*(1-t) + rise(x)
        socket = place(g, (x, y))
        socket.circle(at=(0, 3), r=22, fill="#310D23D6")
        socket.path("M-22 -1 C-21 -31 21 -27 22 -1 Q12 -19 -4 -16 Z", fill="#FFA558BF")
        if f >= MARQUEE[i // 9] - 8:
            neon(socket, 0, 1, 70 + 9*math.cos(.4*f-.8*i), "#FF8D18FF")
            socket.path("M-14 0 Q-13 -14 1 -14 Q15 -13 14 2 C11 19 -14 17 -14 0 Z",
                        fill="#FFE690FF")
            socket.path("M-12 -1 Q-6 -18 9 -9 Q-2 -11 -12 4 Z", fill="#FFFDE2FF")
        else:
            socket.circle(at=(0, 0), r=12, fill="#942D24FF")
    for x in (1049, 1138+8.5*pitch, 1138+17.5*pitch, 3494):
        bracket = place(g, (x, 916 - (x-1049)*.004 + rise(x)))
        bracket.path("M-13 -48 L14 -48 L12 50 L-12 49 Z", fill=NIGHT)
        bracket.path("M-9 -47 L-4 -46 L-7 33 Z", fill="#9B5142FF")
        for y in (-27, 24):
            bracket.circle(at=(0, y), r=5, fill="#C58055FF")


def marquee(g, f):
    """One continuous strip holds the title, the running feet and the TV sill."""
    palace(g)
    lamps(g)
    # Keep the lettering on the painted board as the camera passes.
    billing(g, f)
    catwalk(g, f)
    room = place(g, (rooftops.WINDOW, 0))
    room.mask().path(cutouts.outside("viewer", f - TV_OFFSET))
    rooftops.living_room(room, f - TV_OFFSET)
