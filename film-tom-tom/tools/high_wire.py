"""The city turns in bands of colour under a high wire."""

import math
import pigment

from common import mix
from cutouts import edge, place
from drawing import paint
from manhattan import halo, tank, windows
from transitions import ease


def full_moon(g, cam):
    # Let the runner jump clean across the face for a few exposures.
    x = 1074 + 1050 * (cam.yaw - math.pi)
    if not -930 < x < 2850:
        return
    p = place(g, (x, 450 + 54 * math.cos(cam.yaw)))
    halo(p, 0, 0, 895, "#FFB43EAB")
    halo(p, 0, 0, 409, "#FFF4AB97")
    disc = ("M-6 -277 C143 -283 281 -156 277 1 C274 156 147 267 -7 273 "
            "C-164 280 -292 152 -278 -13 C-266 -161 -158 -269 -6 -277 Z")
    p.path(disc, fill=paint.radial((-61, -77), 345, [
        (0, "#FFFEE0FF"), (.7, "#FFECB3FF"), (1, "#FFC776FF")]))
    # Let the brush do most of the modelling. A second pass of ochre
    # follows the lower edge, where the moon picks up the city light.
    pigment.lay(p, pigment.CREAM, (-301,-289,298,305), opacity=.84, mask=disc, turn=2)
    crescent = ("M-217 161 C-86 258 133 237 244 110 Q223 174 151 215 "
                "L172 202 C88 280 -105 310 -217 161 Z")
    pigment.lay(p, pigment.OCHRE, (-232, -5, 258, 288), opacity=.23, mask=crescent)
    p.path("M-221 -156 Q-87 -307 61 -258 Q-91 -279 -221 -156 Z "
           "M-227 -120 Q-145 -200 -63 -209 L-129 -182 L-116 -191 Z "
           "M67 243 Q186 200 232 138 Q179 221 67 243 Z", fill="#FFFAD567")
    p.path("M-267 -76 C-213 -256 -20 -316 108 -252 C-38 -315 -224 -238 -267 -76 Z "
           "M-75 254 Q137 314 247 105 Q139 326 -75 254 Z", fill="#FFFECAFF")
    # A quick loaded brush crosses the lower part of the disc.
    p.path("M-615 243 Q-277 187 16 192 L-93 197 Q126 206 236 186 "
           "Q77 218 -384 232 L-275 220 L-639 259 Z "
           "M-99 243 Q179 209 410 217 Q182 220 -99 243 Z", fill="#E26A3946")
    p.path("M101 -176 Q228 -190 511 -206 L327 -190 L448 -189 Q292 -186 101 -176 Z",
           fill="#FFF9C77A")


def blocks(g, cam, f, sink):
    """The nearest cornices move faster than the silhouettes beyond them."""
    full_moon(g, cam)
    blue = ease((cam.yaw - 3.55) / 2.45)
    shade = mix("#44132EFF", "#171435FF", blue)
    rim = mix("#EF6640FF", "#4B80BBFF", blue)
    # Each painted rooftop has a bearing on the circle. The near ones sweep
    # through a wider arc than the far row as the camera tracks down the wire.
    for i, bearing in enumerate((.03, .51, .98, 1.39, 1.90, 2.43, 2.98,
                                 3.51, 3.97, 4.38, 4.88, 5.42, 5.91)):
        x = 960 + math.remainder(cam.yaw - bearing, math.tau) * 1400
        if not -600 < x < 2540:
            continue
        y = 857 + 93 * math.sin(i * 7.55) + 34 * math.sin(cam.yaw) + sink
        wall = place(g, (x, y), -3 * math.sin(i * 1.3))
        w = 290 + (i * 71) % 159
        front = edge([(-w, 2), (w, -5), (w - 5, 466), (-w + 22, 461)], 3 + i, f, 1.4)
        wall.path(front, fill=paint.linear((0, 0), (0, 360), [(0, shade), (1, "#160F25FF")]))
        pigment.lay(wall, pigment.INDIGO, (-w-6,-12,w+7,472), opacity=.35, mask=front, turn=i)
        wall.path(f"M{-w-8} 1 Q-18 -11 {w+12} -12 L{w+9} -4 L{-w-11} 8 Z", fill=rim).transform(opacity=.66)
        wall.path(f"M{-w} 7 L{w} -3 L{w} 24 Q12 15 {-w} 37 Z", fill="#1B0B27A0")
        windows(wall, 27 - w, 58, int(w / 36) * 2, 4, 72, 81, "#FFA84CFF", i + 915, .29, 1.1)
        if i in (1, 4, 8, 12):
            tank(wall, -87, 4, 1.84 + 0.35 * math.sin(i * 4.5), shade)
        else:
            wall.path("M-167 -1 L-173 -60 L-131 -64 L-127 -1 Z M-116 0 L-117 -32 "
                      "L-91 -37 L-87 0 Z M-178 -63 L-126 -70 L-126 -59 L-176 -55 Z", fill=shade)
            wall.path("M-173 -59 L-160 -61 L-159 0 L-168 -2 Z", fill=rim).transform(opacity=.31)


def landing(g, cam, far):
    """An illuminated opening on the receding theatre or the club."""
    from orbit import LENGTH
    x = LENGTH if far else 0
    u, v, depth = cam.view(x, 0, 0)
    if depth < cam.radius or abs(cam.s) < .001:
        return
    centre = cam.project((u, v, depth))
    k = cam.focal / depth
    aspect = abs(cam.s)
    if aspect < .002:
        return
    post = place(g, centre, 0, k, k)
    post.path("M-7 -7 Q-1 -12 7 -7 L12 472 L-10 477 Z", fill="#1B1024FF")
    post.path("M-11 -8 Q-2 -14 12 -9 L9 6 L-11 6 Z M-7 8 L-4 7 L-8 123 Z", fill="#FFBA58FF")
    post.path("M-3 306 Q-14 394 -111 451 L-86 451 Q-11 400 2 339 Z",
              fill="#230F27FF")
    p = place(post, (0, 461), (3 if far else -2), aspect, 1)
    p.path("M-365 1600 L-412 -3 Q-169 -2 427 -16 L397 1670 Z",
           fill=paint.linear((-180, 0), (151, 510), [(0, "#501332FF"), (1, "#1C1034FF")]))
    p.path("M-434 -20 L454 -31 L449 -6 L-422 1 Z", fill="#1B1024FF")
    p.path("M-428 -18 L-370 -23 Q17 -21 461 -36 L448 -28 Z", fill="#FFA663FF")
    for i in range(-2, 3):
        w = place(p, (i * 154, 61 - i * 1.5))
        w.path("M-43 232 L-49 44 C-49 -11 46 -15 45 39 L41 231 Z",
               fill=paint.linear((0, 2), (7, 220), [(0, "#FF923FFF"), (1, "#B43747FF")]))
        w.path("M-41 79 L46 71 L49 83 L-47 91 Z M-7 1 L5 -2 L7 230 L-4 235 Z", fill="#481230FF")


def support_post(g, cam, x, y):
    """One square-cut post continues through the wire at the top of the jump."""
    a, b, depth = cam.view(x, y, 0)
    if depth < cam.radius * .25:
        return
    k = cam.focal / depth
    u, v = cam.project((a, b, depth))
    if not -60 * k < u < 1920 + 60 * k:
        return
    p = place(g, (u, v), 0, k, k)
    # Keep the cable in front. One sliver of sunset separates the
    # upright from the dark roofs as the lens comes round to profile.
    pole = "M-10 -35 L9 -36 Q8 133 16 644 L-13 647 Z"
    p.path(pole, fill="#1B1023FF")
    pigment.lay(p, pigment.INDIGO, (-15, -36, 17, 381), opacity=.58, mask=pole, turn=1)
    p.path("M-10 -35 L-6 -35 L-8 74 L-10 185 Z", fill="#93454AFF")


# Three mouth-blown shapes. The glass always sits behind the ferrule.
GLASS = (
    "M-19 29 C-18 60 -50 65 -52 105 C-57 179 60 180 51 99 C48 65 18 59 19 28 Z",
    "M-17 30 C-14 69 -46 72 -45 109 C-43 182 53 162 47 109 C44 63 17 69 17 30 Z",
    "M-19 28 C-21 63 -60 65 -55 107 C-49 174 57 171 54 99 C50 62 19 64 18 28 Z",
)


def bulb(sock, i):
    glass = GLASS[i % len(GLASS)]
    sock.path(glass, fill="#FFBE44FF")
    # Each frost pattern travels with its bulb. Alternate cuts from the
    # cream swatch keep the stroke width legible on these small shapes.
    x, y = 26 + (137*i) % 310, 662 + (59*i) % 225
    patch = pigment.cut(pigment.CREAM, (x, y, x+254, y+319))
    pigment.lay(sock, patch, (-60, 23, 61, 162), mask=glass, opacity=.90, turn=i)
    sock.path(glass, fill=paint.radial((-7, 113), 81, [
        (0, "#FFFDEDC2"), (.46, "#FFF9B34C"), (.71, "#FFCB5612"), (1, "#F55919BF")]))
    # Loose, broken chalk along one side, ochre settling into the other.
    inside = sock.group()
    inside.mask().path(glass)
    inside.path("M19 37 Q25 60 45 81 C70 114 46 161 3 164 L-16 149 "
                "Q21 152 33 125 L28 130 Q52 97 19 63 Z", fill="#F3972D64")
    inside.path("M-39 118 C-47 91 -27 70 -17 65 Q-34 85 -31 98 L-34 92 Z "
                "M-35 109 Q-34 127 -9 145 Q-34 139 -38 120 Z "
                "M-19 136 L-28 122 Q-20 134 -11 137 Z", fill="#FFFEDEEF")
    inside.path("M-23 37 L22 31 L28 53 L-1 47 L7 51 L-22 49 Z", fill="#DC5F2A99")

    socket = "M-30 -24 Q-6 -22 29 -26 L24 38 Q5 34 -26 41 Z"
    sock.path(socket, fill="#251128FF")
    pigment.lay(sock, pigment.WINE, (-32, -28, 33, 44), opacity=.53, mask=socket, turn=i)
    sock.path("M-28 -6 Q-10 -2 26 -9 L26 1 Q-4 7 -28 4 Z M-25 29 L25 24 "
              "L24 32 Q-16 34 -24 38 Z", fill="#1B0D25FF")
    sock.path("M-24 6 L18 1 L11 5 L18 4 L-20 11 Z M-25 33 L-8 32 L-23 37 Z "
              "M-27 -19 L-22 -18 L-25 -9 Z", fill="#DB7550C5")


def festoon(g, f):
    """Pass under two runs of theatre lamps between the lens and the animal."""
    for moment, slant in ((746, 1), (806, -1)):
        t = f - moment
        if abs(t) > 15:
            continue
        x = 960 + 194*t
        y = -55 + slant*22*t
        p = place(g, (x, y), -slant*13, 1.14, 1.14)
        # The centre line is a parabola. Compute the hanger heights from
        # the same rise that sets the control point, including at the ends.
        centre, half, rise = 159, 1950, 1150
        low, high = centre-rise, centre+rise
        flex = (f"M{-half} {low-15} Q0 {high-18} {half} {low-14} "
                f"L{half} {low+15} Q0 {high+14} {-half} {low+17} Z")
        p.path(flex, fill="#190D25FF")
        pigment.lay(p, pigment.INDIGO, (-1960, low-22, 1960, 201), mask=flex, opacity=.81)
        p.path("M-911 -78 Q-616 85 -310 139 Q-556 104 -766 -5 L-729 8 Z "
               "M-149 166 Q188 188 523 85 Q230 186 -149 166 Z "
               "M538 81 Q750 12 1001 -131 Q781 -1 702 25 L744 7 Z", fill="#ED975971")
        sockets = []
        for i, a in enumerate((-982, -641, -327, 2, 322, 663, 986)):
            z = centre - rise*(a/half)**2
            angle = 13*slant-5*math.sin(.2*f-i*1.61)
            sockets.append((a, z, angle, i + slant))
            # Spill across the cord, then paint the glass into that light.
            halo(place(p, (a, z), angle), 0, 107, 270, "#FF973FA0")
        for a, z, angle, index in sockets:
            bulb(place(p, (a, z), angle), index)
