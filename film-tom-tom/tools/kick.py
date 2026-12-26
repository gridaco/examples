"""The drum is stationary. Track out of the lamp, crane over the pedal and arc right."""

import math

import blue_room
import pigment
from cutouts import place
from drawing import paint
from rig import Chan
from taxi import plane
from transitions import ease

INK = "#110C20FF"
F = 2550
DEPTH = 695
DRUM = (426, 563)
FIRST_HIT = 420
# Y goes down the stage and Z comes towards us. The lens comes up from
# footlight height, sees the left hoop edge-on, then reveals the right side.
TILT = math.radians(19)


def world(x, y, depth):
    """Lift a point from the wide composition onto its plane in the set."""
    k = 1 - depth/F
    return (x-960)*k, (y-540)*k, depth


def sub(a, b):
    return tuple(x-y for x, y in zip(a, b))


def crane_eye(f, pan=0):
    """Dolly back around the barrel and finish in the horn camera's plane."""
    swing = ease((f-404)/45)
    dolly = 1 - (1-min(1, (f-409)/43))**2
    crane = ease((f-411)/23) - ease((f-431)/21)
    return -1150*(1-swing)+pan, 288*(1-swing)-287*crane, 1250+1300*dolly


class Crane:
    def __init__(self, f, pan=0, *, match_radius=None):
        self.f = f
        if match_radius and f < 426:
            # Approach the original arc from the normal of the drumhead.
            # The projected skin matches the lamp on 410. Ease out of that
            # pose in world space so the stand and curtains move with it.
            dx, dy, dz = world(*DRUM, DEPTH)
            distance = 325*(F-DEPTH)/match_radius
            axial = (dx-distance*math.sin(TILT), dy, dz+distance*math.cos(TILT))
            t = ((f-410)/16)**3
            self.eye = tuple(a+(b-a)*t for a, b in zip(axial, crane_eye(426)))
        else:
            self.eye = crane_eye(f, pan)
        track = 1-ease((f-418)/35)
        target = tuple(a*track for a in world(*DRUM, DEPTH))
        target = target[0]+pan, target[1], target[2]
        dx, dy, dz = sub(target, self.eye)
        self.pan = pan
        self.yaw = math.atan2(dx, -dz)
        self.pitch = math.atan2(dy, math.hypot(dx, dz))

    def __call__(self, xyz):
        x, y, z = sub(xyz, self.eye)
        a, b = self.yaw, self.pitch
        x, w = x*math.cos(a)+z*math.sin(a), x*math.sin(a)-z*math.cos(a)
        y, w = y*math.cos(b)-w*math.sin(b), y*math.sin(b)+w*math.cos(b)
        return 960 + F*x/w + self.pan, 540 + F*y/w

    def card(self, parent, at, depth):
        """A tangent plane through a painted layer, registered at its centre."""
        x, y = at
        o = self(world(x, y, depth))
        u = sub(self(world(x+1, y, depth)), o)
        v = sub(self(world(x, y+1, depth)), o)
        return place(plane(parent, o, u, v), (-x, -y))

    def barrel(self, x=0, y=0, depth=0):
        a = TILT
        dx, dy, dz = world(*DRUM, DEPTH)
        k = 1 - DEPTH/F
        return self((dx+k*(x*math.cos(a)-depth*math.sin(a)), dy+k*y,
                     dz+k*(x*math.sin(a)+depth*math.cos(a))))


def hoop(lens, depth):
    """Each hoop has its own projected basis, including the signature and hooks."""
    centre = lens.barrel(depth=depth)
    u = sub(lens.barrel(1, 0, depth), centre)
    v = sub(lens.barrel(0, 1, depth), centre)

    def pt(x, y):
        return (centre[0] + u[0]*x + v[0]*y, centre[1] + u[1]*x + v[1]*y)

    def rim(angle, r=354):
        return pt(r*math.sin(angle), -r*math.cos(angle))

    return centre, u, v, pt, rim


def shell(g, front, rear):
    # Bridge corresponding points on the two ellipses. Only the strips
    # beyond the silhouette of the nearer head will be visible.
    face, back = front[-1], rear[-1]
    box = [rim(math.tau*i/48) for rim in (face, back) for i in range(48)]
    left, top = map(min, zip(*box))
    right, bottom = map(max, zip(*box))
    # Envelope of the two hoops, with the dry brush running along the shell.
    def sweep(points):
        line = []
        for x, y in points:
            while len(line) >= 2:
                a, b = line[-2]
                c, d = line[-1]
                if (c-a)*(y-b) > (x-a)*(d-b):
                    break
                line.pop()
            line.append((x, y))
        return line[:-1]
    box.sort()
    path = "M" + " L".join(f"{x:.2f} {y:.2f}" for x, y in sweep(box)+sweep(reversed(box)))+" Z"
    g.path(path, fill=paint.linear((left, top), (left, bottom), [
        (0, "#FEBD53FF"), (.32, "#CC3E29FF"), (.68, "#7E1F32FF"), (1, "#2D1130FF")]))
    pigment.lay(g, pigment.WINE, (left, top, right, bottom), mask=path, opacity=.42, turn=1)
    back_rim = plane(g, *rear[:3])
    back_rim.circle(at=(0, 0), r=354, fill=INK)
    back_rim.circle(at=(0, 0), r=342, fill="#9F392FFF")
    back_rim.circle(at=(0, 0), r=334, fill=paint.linear((0, -334), (0, 334), [
        (0, "#E65325FF"), (.61, "#972C37FF"), (1, "#2B102AFF")]))
    pigment.lay(back_rim, pigment.WINE, (-338, -338, 338, 338), turn=1, opacity=.41,
                mask="M0 -334 A334 334 0 1 1 0 334 A334 334 0 1 1 0 -334 Z")
    for i in range(8):
        a = math.radians(13+45*i)
        g.polygon([face(a-.016), back(a-.016), back(a+.017), face(a+.018)], fill=INK)
        g.polygon([face(a-.012), back(a-.012), back(a-.005), face(a-.002)], fill="#FFB04AFF")


def vellum(g, f, front, *, print_on_hit=False):
    face = plane(g, *front[:3])
    face.circle(at=(0, 0), r=354, fill=INK)
    face.circle(at=(0, 0), r=344, fill=paint.linear((-198, -273), (184, 300), [
        (0, "#FFB443FF"), (1, "#7B2B36FF")]))
    face.circle(at=(0, 0), r=334, fill="#652331FF")
    skin = face.group()
    skin.mask().circle(at=(0, 0), r=325)
    skin.circle(at=(14, 18), r=323, fill=paint.radial((48, -48), 401, [
        (0, "#FFF2C7FF"), (.57, "#FED898FF"), (1, "#F39842FF")]))
    pigment.lay(skin, pigment.CREAM, (-333, -334, 334, 334), opacity=.48, turn=2)
    skin.path("M-298 106 C-238 256 -105 313 42 294 C-87 317 -258 251 -298 106 Z "
              "M-231 -182 Q-140 -302 8 -285 Q-147 -294 -231 -182 Z", fill="#FFF7C45C")
    for angle in range(13, 360, 45):
        lug = place(face, (0, 0), angle)
        lug.path("M-12 -356 Q5 -362 15 -357 L10 -326 Q4 -321 -10 -325 Z", fill="#331327FF")
        lug.path("M-8 -355 L8 -356 L6 -342 L-7 -341 Z", fill="#D07441FF")
    # The lamp slides over the metal only, never across the lettering.
    gleam = place(face, (0, 0), -43 + 111*ease((f-411)/37))
    gleam.path("M-292 -170 Q-253 -255 -151 -309 L-183 -289 L-171 -293 Q-230 -259 -256 -217 "
               "L-255 -225 L-265 -213 L-263 -221 Z M-136 -313 L-87 -333 L-114 -319 Z",
               fill="#FFDF94DB")
    # Start on the felt contact. During the entrance the actual skin
    # clips the lettering, including its shadow, inside the brass hoop.
    if not print_on_hit or f >= FIRST_HIT:
        age = f-FIRST_HIT if print_on_hit else None
        mark = place(skin if print_on_hit else face, (0, -12), -6)
        blue_room.signature(mark, age=age)
    return skin


def pedal(g, lens, front, skin):
    # Move the beater round a fixed spindle in depth. The tip and its
    # shadow converge on the vellum on the attacks.
    swing = Chan(29).key(410, 29)
    for beat in (FIRST_HIT, 434, 447, 461, 475, 489):
        swing.key(beat-4, 33).key(beat, 0, "in").key(beat+5, 20, "out")
    a = math.radians(swing.at(lens.f))
    gap = 209*math.sin(a)
    h = 408-209*math.cos(a)
    shade = skin.group(opacity=.51-.002*gap)
    shade.blur(1.8+.04*gap)
    shade.path(f"M-118 418 L{-118-.74*gap} {h+.38*gap} h12 L-104 418 Z", fill="#782226FF")
    shade.ellipse(at=(-111-.74*gap, h+.38*gap), rx=29, ry=28, fill="#782226FF")
    pivot = lens.barrel(-111, 408, 26)
    tip = lens.barrel(-111, h, gap+26)
    face = plane(g, pivot, *front[1:3])
    face.path("M-79 22 Q-65 15 -18 8 L-14 -8 L9 -12 L19 9 L43 19 L41 26 L-80 29 Z", fill=INK)
    face.path("M-14 -8 L9 -12 L12 -6 L-4 -6 Z M14 8 L39 19 L20 15 Z", fill="#D06638FF")
    dx, dy = sub(tip, pivot)
    length = math.hypot(dx, dy)
    k = math.hypot(*front[2])
    rod = place(g, pivot, math.degrees(math.atan2(dx, -dy)), k, length/209)
    rod.path("M-8 0 L-5 -209 H5 L8 0 Z", fill=INK)
    rod.path("M1 -202 L4 -192 L4 -23 Z", fill="#D46034FF")
    felt = place(g, tip, 0, k, k)
    felt.path("M-27 4 C-30 -31 11 -39 24 -15 Q34 4 20 22 C1 38 -25 28 -27 4 Z", fill=INK)
    felt.path("M-17 -21 Q5 -35 22 -16 Q33 -1 22 17 Q22 -9 -17 -21 Z", fill="#BF472AFF")
    felt.path("M-9 -23 Q6 -30 19 -16 L9 -19 L11 -17 Z", fill="#FFB355FF")


def drum(g, lens, *, print_on_hit=False):
    front = hoop(lens, 0)
    rear = hoop(lens, -318)
    p = plane(g, *front[:3])
    p.path("M-278 429 Q84 399 301 425 Q95 477 -739 529 Z", fill="#1A1123A9")
    p.path("M-193 224 L-274 419 L-253 421 L-141 280 Z "
           "M154 245 L259 434 L278 435 L222 201 Z", fill=INK)
    p.path("M-260 399 L-223 315 L-249 390 Z M223 328 L266 426 L258 419 Z", fill="#E95F38FF")
    shell(g, front, rear)
    skin = vellum(g, lens.f, front, print_on_hit=print_on_hit)
    pedal(g, lens, front, skin)


def ride(g, lens):
    """The low edge of a ride cymbal is the nearest object to the lens."""
    # Parallax carries the stand out to the left, below the swinging brass.
    root = world(-305, 318, 1020)
    x, y, z = root
    if lens(root)[0] < -430:
        return
    stand = lens.card(g, (-305, 318), 1020)
    grip = place(stand, (-305, 318))
    grip.path("M-11 -42 L8 -45 L12 751 L-14 810 Z M-20 481 L23 481 L27 529 L-22 534 Z", fill=INK)
    grip.path("M2 -33 L6 -17 L6 473 L3 389 Z M8 500 L11 518 L10 698 Z", fill="#E57C40FF")
    # A small rocking motion changes the crescent of light on the edge.
    angle = math.radians(-13 + 3*math.sin((lens.f-420)*.51))
    a, b = math.cos(angle), math.sin(angle)
    u = sub(lens((x+a, y+b, z)), lens(root))
    v = sub(lens((x-.13*b, y+.13*a, z+1)), lens(root))
    cymbal = plane(g, lens(root), u, v)
    disc = "M-202 0 C-202 -256 202 -271 202 0 C202 252 -202 262 -202 0 Z"
    cymbal.path(disc, fill=paint.linear((-187, -22), (202, 35), [
        (0, "#FBAC33FF"), (.54, "#A22A24FF"), (1, "#FFCB52FF")]))
    pigment.lay(cymbal, pigment.OCHRE, (-213, -210, 213, 210), opacity=.45, mask=disc)
    cymbal.path("M-201 0 C-201 252 202 255 202 0 C200 227 -174 233 -201 0 Z "
                "M65 156 Q153 121 182 50 Q151 137 65 156 Z", fill="#FFEFA1FF")
    grip = place(lens.card(g, (-305, 318), 1020), (-305, 318), math.degrees(angle))
    grip.path("M-43 0 Q-17 -3 -14 -14 L-8 -15 L-7 -29 L7 -28 L10 -14 Q21 -4 42 1 "
              "Q2 9 -43 0 Z", fill=INK)
    grip.path("M2 -21 Q17 -9 24 -7 L3 -12 Z", fill="#FC9749FF")
