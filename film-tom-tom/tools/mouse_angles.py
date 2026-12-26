"""Tom Tom • redraw the profile mouse through a turn.

Pencil units match mouse_master. Positive yaw goes from the right profile
through the nose to the left. The floor below the hip is the pivot. Pose
the body and the skull separately, then cut the overlaps in camera order.
"""

from dataclasses import dataclass
from math import atan2, cos, degrees, hypot, pi, radians, sin, sqrt

from common import mix
from cutouts import place
from mouse_master import AMBER, FIBRE
import pigment
from rat_motion import aperture, keys
from transitions import ease


def lerp(a, b, t):
    return a + (b - a) * t


def pt(x, y):
    return f"{x:.2f} {y:.2f}"


def brushed(g, shape, box, color="#391A1CFF", swatch=pigment.INDIGO, strength=0.54):
    g.path(shape, fill=color)
    layer = g.group()
    layer.mask().path(shape)
    pigment.lay(layer, swatch, box, opacity=strength)
    pigment.lay(layer, FIBRE, box, opacity=0.8)
    return layer


@dataclass(frozen=True)
class Pose:
    yaw: float = 0
    rise: float = 0
    gaze: float | None = None
    pitch: float = 0  # sine of camera elevation
    look: float = 0  # chin angle in degrees
    cock: float = 0  # tilt across the screen
    blink: float = 0
    glance: float = 0
    twitch: float = 0
    fold: float = 0
    sniff: float = 0
    sweep: float = 0
    inhale: float = 0
    take: float = 0  # open on surprise, narrow on a flinch
    glance_y: float = 0
    rest: float = 0  # settle the tail against the ground
    whip: float = 0  # follow through when the wrists stop
    trail: float = 0  # delay the turn of the tail in a reverse

    @property
    def face(self):
        return self.yaw if self.gaze is None else self.gaze


# Place the eyes on opposite sides of the bridge. The far eye slips into
# the narrowing sliver of cheek just before it disappears behind the nose.
def eye(g, direction, c, s, a, pitch, nose):
    visible = (
        ease((0.81 * direction * c + s - 0.04) / 0.43)
        if s < 0
        else ease((0.81 * direction * c + s - 0.20) / 0.52)
    )
    if visible <= 0.045 or a.blink >= 0.98:
        return
    front = max(0, s)
    w = lerp(1, 0.68, front**3) * sqrt(visible)
    x = 23 * c - direction * 20 * s - 5 * c * front**2 + 10 * c * (1 - visible) * max(0, -s * 2)
    y = -10 + front * (5 + 0.18 * a.look) + pitch * (17 * s + direction * 11 * c)
    # The muzzle hides the inner edge of the far eye as the chin rises.
    if direction * c < 0 and s > 0:
        offset = abs(nose[1] - y)
        gap = sqrt(max(0, 1 - (offset / 23) ** 2))
        limit = nose[0] + (17 + 2 * abs(c)) * gap
        x = lerp(x, -direction * max(abs(x), limit), ease((25 - offset) / 8))
    angle = direction * (26 * abs(c) + 18 * front - 48 * pitch * front)
    opening = (1 - a.blink) * (1 + 0.12 * front) * sqrt(visible)
    h = place(g, (x, y), angle, w, opening * (1 + 0.33 * a.take))
    aperture = "M-17 2 C-19 -15 2 -17 15 -6 C23 5 12 13 0 13 Q-15 12 -17 2 Z"
    h.path(aperture, fill="#FFECC1FF")
    ink = h.group()
    ink.mask().path(aperture)
    # At a glance both pupils travel together. Relax the small inward
    # bias of the resting front view when the eyes pick a side.
    focus = 3.2 - 2.25 * ease(abs(a.glance))
    pupil = 7.2 * c + focus * direction * front + a.glance * 5
    p = place(
        ink,
        (pupil, -1 + 0.104 * a.look + front * (3 + 0.08 * a.look) + pitch * 5 + 2.7 * a.glance_y),
        -angle * 0.92,
    )
    p.ellipse(at=(0, 0), rx=8, ry=10.8, fill="#170E16FF")


def ear(g, side, c, s, a, pitch):
    depth = side * c
    front, back = max(s, 0), max(-s, 0)
    x = -10 * c - 22 * s * side - 5 * c * depth
    y = max(-24, -19 + 7 * depth + pitch * (21 * depth - 9 * s))
    # The leaf turns edge-on over the far side of the skull. Use a
    # separate outer contour for the back of the ear in the reverse view.
    width = 0.95 - 0.59 * ease(-depth * 1.32) - 0.25 * ease(back * 2) * ease(depth) + 0.1 * back
    light = ease((depth + 0.42 + front * 0.83 - back * 0.65) / 1.1)
    angle = (
        14 * s
        + 55 * max(0, -depth)
        - 27 * back
        + 20 * a.twitch * (1 if side > 0 else -0.55)
        - 31 * a.fold
    )
    # At the rear, the back face of the leaf rolls past the viewer.
    direction = side
    shape = "M0 0 C-26 11 -67 14 -72 -26 C-78 -65 -43 -73 -19 -46 Q-3 -28 0 0 Z"
    tilt = side * angle
    if s < 0:
        tilt = side * lerp(
            angle, 99 - 10 * a.twitch + 25 * a.fold, ease(back * (1.28 if depth > 0 else 0.94))
        )
    leaf = place(g, (x, y), tilt, direction * width, 1)
    tint = mix("#491F2CFF", "#C76151FF", light)
    layer = brushed(leaf, shape, (-82, -65, 5, 15), tint, pigment.WINE, 0.31)
    layer.path("M-76 -16 C-84 -62 -43 -77 -22 -49 Q-62 -74 -70 -16 Z", fill=AMBER).transform(opacity=0.4)
    layer.path("M-2 -4 Q-2 -21 -24 -45 Q-8 -31 -2 -4 Z", fill="#6B2A36BF")


def head(g, center, a, *, eyes_only=False):
    c, s = cos(a.face), sin(a.face)
    front = max(0, s)
    back = max(0, -s)
    pitch = a.pitch
    turn = 1 - abs(c)
    h = place(g, center, a.cock + a.look * c)
    near = 1 if c >= 0 else -1
    # The tip describes a different arc from the crown. Turn the bridge
    # under the cheek in back view and bury the button behind the cheek.
    u = abs(c)
    x = (82 + 4 * a.sniff) * u * (1 - 0.68 * back**1.6)
    y = -7 - 6 * a.sniff + 37 * front**3 - 10 * back + (a.look * (0.46 + 0.98 * front) + pitch * 46) * s
    # Seen over the taxi roof the muzzle points down between the paws.
    y += 25 * ease((pitch - 0.14) / 0.44) * front**2
    # Turn the snout around the outside of the far cheek.
    x *= 1 + front**3 * (1 - u) * 0.56
    if eyes_only:
        # A second exposure of the same eyes through the tank shadow.
        for direction in (-1, 1):
            eye(h, direction, c, s, a, pitch, (x, y))
        return
    # Lift the leading ear out of the outline just before the head-on
    # key. Paint both behind the crown through the exact change of side.
    ear(h, -near, c, s, a, pitch)
    behind = abs(c) < 0.32
    if behind:
        ear(h, near, c, s, a, pitch)
    side = place(h, (0, 0), 0, near, 1)
    tip = pt(x, y)

    cheek = 34 + 6 * abs(s)
    muzzle = (
        f"M-33 -16 C-26 -48 7 -53 {pt(32+4*turn,-27-8*turn)} "
        f"C{pt(51-6*turn,-17+turn*y*.44)} {pt(71*u+18*turn,y-1)} {tip} "
        f"Q{pt(x+1,y+4)} {pt(x-11*u+7*turn,y+11-12*turn)} "
        f"Q{pt(19+14*turn,29+7*turn)} {pt(-3,33+5*turn)} "
        f"C-26 30 -47 12 -33 -16 Z"
    )
    # A cap fills in the forehead and opposite cheek independently of
    # the foreshortening muzzle. The same ink joins the back of the neck.
    cap = (
        f"M{-cheek} -10 C{-cheek} -55 {cheek} -57 {cheek} -9 "
        f"Q{cheek+1} 27 0 38 Q{-cheek-4} 26 {-cheek} -10 Z"
    )
    box = (-52, -57, 96, max(51, y + 12))
    if back and x > 38:
        snout = side.group()
        brushed(snout, muzzle, box)
        snout.circle(at=(x, y), r=5.3 * ease((x - 38) / 10), fill="#1B0E18FF")
    layer = brushed(side, cap, box)
    if not back:
        if turn > 0.11 and y > 32:
            chin = f"M-36 -4 Q-34 25 {tip} Q{pt(42+x*.33,20)} 35 -5 Z"
            brushed(side, chin, (-52, -55, 95, 90))
        if u > 0.21:
            layer = brushed(side, muzzle, box)
        if turn > 0.11:
            layer = brushed(side, cap, box)
    layer.path(
        "M-32 -22 Q-17 -52 28 -36 Q3 -41 -15 -31 L-5 -38 Q-18 -36 -32 -22 Z", fill=AMBER
    ).transform(opacity=0.68 * u)
    if front > 0.4:
        bridge = side.group(opacity=0.53 * ease((front - 0.4) / 0.56))
        bridge.mask().path(cap)
        bridge.path(f"M-9 36 C-11 14 {pt(x-7,y+11)} {tip} " f"Q{pt(x+11,y+16)} 10 38 Z", fill="#844341AD")
    eyes = h.group()
    if front > 0.55:
        eyes.mask().path(cap)
    for direction in (-1, 1):
        eye(eyes, direction, c, s, a, pitch, (x, y))
    if not behind:
        ear(h, near, c, s, a, pitch)
    if not back:
        h.circle(at=(near * x, y), r=5.3, fill="#1B0E18FF")


@dataclass(frozen=True)
class Frame:
    """Camera over the floor. Only the contact points use the wire slope."""

    yaw: float
    pitch: float
    slope: float = 0

    def project(self, x, y, z=0):
        c, s = cos(self.yaw), sin(self.yaw)
        return (
            x * c - z * s,
            y * sqrt(1 - self.pitch**2) + self.pitch * (x * s + z * c) + self.slope * x,
        )


def between(a, b, t):
    return tuple(lerp(u, v, t) for u, v in zip(a, b))


def fur(g, hip, chest, skull, a):
    """Draw from the rump over the neck and back along the belly.
    Pin the breaks to the projected shoulder and both sides of the skull.
    The camera sees the narrow edge of the bib before it turns out of sight.
    """
    c, s = cos(a.yaw), sin(a.yaw)
    sign = 1 if c >= 0 else -1
    x, y = hip
    flap = place(g, hip, 0, sign, 1)
    q, b = (chest[0] - x) * sign, chest[1] - y
    u, v = (skull[0] - x) * sign, skull[1] - y
    r = a.rise
    # Front and rear have straighter sides than the receding three-quarter.
    profile = min(1, abs(c) * 1.3)
    b = min(b, 92)
    # fmt: off
    arch=min(41,q*.41)
    low=((-43,12),(-47,-32),(arch-38,-73),(arch,-66),
         (arch+max(12,(q-arch)*.58),-60),(q-1,b-19),(u-32,v-8),
         (u-32,v-11),(u+15,v-8),
         (u+27,v+31),(q+34,b+5),(q+16,b+33),
         (q+4,b+56),(q-11,b+34),(q-24,b+31),
         (q-52,b+40),(29,64),(-9,53),
         (-33,49),(-44,43),(-43,12))
    up=((-48,6),(-52,-36),(-27,-68),(-16,-87),
        (q-9,b-12),(u-13,v+54),(u-29,v+12),
        (u-36,v-11),(u+18,v+1),
        (u+25,v+43),(q+31,b-19),(q+27,b+8),
        (q+26,b+25),(q+10,b+48),(q+16,b+61),
        (q+22,b+86),(45,47),(-6,54),
        (-25,58),(-47,39),(-48,6))
    reverse = ease((-s-.54)/.46)*(1-r)
    span=lerp(57,51,r)+6*reverse
    high=lerp(-44,-33,r)+18*reverse
    # When seen from above the back runs all the way to the crown.
    top=min(v+14,-38)
    shoulder=min(b,top+45,-3)
    # Seamless convex rump when the far shoulder passes behind the hips.
    shoulder=lerp(shoulder,min(-42,top+15),reverse)
    waist=lerp(shoulder+42,min(-34,shoulder+6),reverse)
    end=((-span,5),(-span,high),(-29-22*reverse,waist),(-35-3*reverse,shoulder),
        (-35+9*reverse,shoulder-16),(u-11-7*reverse,top+32-19*reverse),(u-23,top+4),
        (u,top-18),(u+23,top+4),
        (u+11+7*reverse,top+32-19*reverse),(35-9*reverse,shoulder-16),(35+3*reverse,shoulder),
        (29+22*reverse,waist),(span,high),(span,5),
        (span,36),(29,53),(0,53),
        (-29,53),(-span,36),(-span,5))
    # fmt: on
    coords = [pt(*between(k, between(lo, hi, r), profile)) for k, lo, hi in zip(end, low, up)]
    sections = ((0, 1, "M"), (1, 4, "C"), (4, 7, "C"), (7, 9, "Q"), (9, 21, "C"))
    contour = " ".join(cmd + " ".join(coords[start:stop]) for start, stop, cmd in sections) + " Z"
    # In a dive the leading shoulder must travel with the reach.
    layer = brushed(flap, contour, (-92, -284, 321, 164))
    belly = layer.group(opacity=(0.62 - 0.39 * a.pitch) * ease((s + 0.72) / 1.08))
    mid = lerp(12, 7, r) * profile
    # Broad reflection across the lower ribs, narrowing under the chin.
    underside = (
        f"M-19 34 Q-17 -13 {pt(q-17,b+10)} "
        f"Q{pt(u-8,v+40)} {pt(u-14,v+10)} L{pt(u+18,v+8)} "
        f"Q{pt(q+26+42*profile,b+34)} {pt(q+17+40*profile,b+47)} "
        f"C{pt(q+14+21*profile,b+62)} {pt(28+mid,56)} {pt(0,53)} Q-13 47 -19 34 Z"
    )
    brushed(belly, underside, (-70, -248, 297, 129), "#955249FF", pigment.WINE, 0.36)
    # Only the leading contour catches the warm edge of the key light.
    rim = (
        f"M{coords[0]} C{coords[1]} {coords[2]} {coords[3]} "
        f"Q{pt(lerp(-1,-37,r),lerp(-67,-47,r))} {pt(-36,-23)} "
        f"L-27 -35 Q-41 -19 {coords[0]} Z"
    )
    layer.path(rim, fill=AMBER).transform(opacity=0.83 * ease((profile - 0.38) * 2))
    edge = (
        f"M{coords[3]} C{coords[4]} {coords[5]} {coords[6]} "
        f"Q{pt(u-16,v+44)} {pt(q-13,b-15)} Q{pt(q-7,b-6)} {coords[3]} Z"
    )
    layer.path(edge, fill=AMBER).transform(opacity=0.62 * ease((profile - 0.46) * 2) * r)


def leg(g, top, foot, hind, near, side, a, toes=0, airborne=False, tuck=0):
    """Paint thigh through hock, then turn the foot in its own plane."""
    c, s = cos(a.yaw), sin(a.yaw)
    # Set the pad on its heel. While on two legs the forepaws curl
    # inside the shoulder and let a little daylight under the elbow.
    dx, dy = foot[0] - top[0], foot[1] - top[1]
    length = max(3, hypot(dx, dy))
    ex, ey = dx / length, dy / length
    # Work in screen space along the shank. Keep the knee round even
    # as the toe passes beneath it on the way to the next step.
    rotation = degrees(atan2(-ex, ey))
    color = mix("#311920FF", "#421D1EFF", near)
    if not hind and not airborne and toes == 0:
        # On the held pose the elbow goes out as the wrist comes in.
        # Build the hand around that wrist throughout the rise.
        x, y = top
        wx, wy = foot
        elbow = ((x + wx) / 2 - (23 + 4 * tuck) * c - 16 * s * side * tuck, (y + wy) / 2 + 35 * tuck)
        w = 15 + 4 * abs(c) - 3 * tuck
        wrap = (
            f"M{pt(x-w,y+4)} C{pt(x-w,y-19)} {pt(x+w+5,y-23)} {pt(x+w,y+5)} "
            f"Q{pt(elbow[0]+16,elbow[1]-12*tuck)} {pt(wx+8,wy+3)} "
            f"Q{pt(wx,wy+11)} {pt(wx-9,wy+3)} "
            f"Q{pt(elbow[0]-16,elbow[1]+13*tuck)} {pt(x-w,y+4)} Z"
        )
        if tuck > 0.5:
            # Roll the elbow outward, then bring the wrist back up to the bib.
            # This contour includes the folds on both sides of the elbow.
            ex, ey = elbow
            out = 1 if c + side * s > 0 else -1
            fold = (
                f"M{pt(x-w*out,y)} C{pt(x-w*out,y-17)} {pt(x+w*out,y-18)} {pt(x+w*out,y)} "
                f"Q{pt(x+out*w,y+12)} {pt(ex+out*13,ey-17)} "
                f"Q{pt(wx+out*2,wy-13)} {pt(wx+out*6,wy-8)} "
                f"L{pt(wx+out*4,wy+5)} "
                f"C{pt(wx-out*13,wy-6)} {pt(ex+out*11,ey+11)} {pt(ex,ey+5)} "
                f"Q{pt(ex-out*13,ey+1)} {pt(x-w*out,y)} Z"
            )
            wrap = fold
        brushed(g, wrap, (x - 135, y - 60, x + 155, y + 168), color, pigment.INDIGO, 0.54)
        # A single cut between the two curled tips.
        dx = (29 - 19 * tuck) * c - side * s * (8 - 15 * tuck)
        dy = (1 - tuck) * s * a.pitch * 23 + tuck * 13
        grasp = place(g, (wx, wy), 0, -1 if dx < 0 else 1, 1)
        dx = abs(dx)
        shape = (
            f"M-9 4 Q-14 -11 0 -11 Q{pt(dx+10,-12)} {pt(dx+7,dy+4)} "
            f"L{pt(dx+3,dy+4)} Q{pt(dx+1,dy-1)} {pt(dx-2,dy-3)} "
            f"L{pt(dx-2,dy+5)} Q{pt(dx-8,dy+5)} {pt(dx-9,dy+1)} "
            f"Q0 2 -9 4 Z"
        )
        grasp.path(shape, fill=color)
        return

    limb = place(g, top, rotation)
    if hind:
        bend = (15 * c - 10 * s * side) * (1 - 0.75 * airborne)
        w = 24 + 10 * abs(c) - 6 * ease((-s - 0.5) / 0.46) * (1 - a.rise)
        shape = (
            f"M-9 {length+4} C-15 {length-21} {bend-w-9} 28 {bend-w} -9 "
            f"C{bend-w+8} -51 {bend+w+9} -47 {bend+w} -3 "
            f"C{bend+w-2} 26 13 {length-24} 7 {length+3} Q-3 {length+9} -9 {length+4} Z"
        )
        brushed(limb, shape, (-87, -64, 87, 165), color, pigment.CARBON, 0.57)
    else:
        bend = c * (-17 + 3 * airborne) - tuck * (12 * c + 16 * side * s)
        w = 13 + 7 * abs(c)
        shape = (
            f"M-8 {length+2} C-12 {length-16} {bend-w} {length*.49} {-w} 0 "
            f"C{-w+2} -28 {w+4} -21 {w} 4 "
            f"Q{bend+12} {length*.58} 8 {length+1} Q0 {length+8} -8 {length+2} Z"
        )
        brushed(limb, shape, (-78, -42, 80, 152), color, pigment.INDIGO, 0.52)
    # The pad is foreshortened across the end views, never reflected
    # upside-down. Swing the toes past the ankle with the free leg.
    direction = c - side * s * (0.52 if hind else 0.25)
    tip = radians(toes)
    px = cos(tip) * direction
    py = sin(tip) + cos(tip) * s * a.pitch
    px *= 32 if hind else 27
    py *= 32 if hind else 27
    sign = 1 if px >= 0 else -1
    pad = place(g, foot, 0, sign, 1)
    if abs(py) > abs(px) * 0.6 and airborne > 0.4:
        fl = place(g, foot, degrees(atan2(py, px)), 0.36 + 0.54 * min(1, hypot(px, py) / 32), 0.95)
        fl.path("M-6 4 Q-13 -7 1 -9 Q22 -12 31 3 Q24 9 -6 4 Z", fill=color)
        return
    w = abs(px) * 0.84
    drop = py
    # In profile, the back of the foot rounds down into a long low palm.
    padshape = f"M-8 5 Q-13 -15 2 -12 Q{pt(w+9,drop-12)} {pt(w+8,drop+5)} Q{pt(w*.35,drop+6)} -8 5 Z"
    pad.path(padshape, fill=color)
    ink = pad.group()
    ink.mask().path(padshape)
    ink.path(
        f"M{pt(w-12,drop-5)} Q{pt(w-4,drop-4)} {pt(w-2,drop+5)} "
        f"Q{pt(w-7,drop-3)} {pt(w-12,drop-5)} Z",
        fill="#DD8B6266",
    )


def tail(g, cam, hip, a, time=None):
    """Turn the arc of the tail out of plane and let the last third trail."""
    c, s = cos(a.yaw), sin(a.yaw)
    pts = []
    if time is None or a.rest:
        # On the floor the loop travels around the far heel. It only
        # touches the floor at the bottom of the sweep.
        flick = a.sweep
        side = [
            (-31, 12),
            (-81, 92),
            (-176, 87),
            (-188, 30),
            (-200, -27),
            (-139, -80 - 21 * flick),
            (-83, -46 - 38 * flick),
        ]
        front = [
            (0, 12),
            (-36, 94),
            (-138, 82),
            (-162, 47),
            (-186, 12),
            (-150, -41),
            (-87, -31 - 16 * flick),
        ]
        rear = [(0, 4), (12, 56), (-61, 66), (-41, 87), (-21, 108), (63, 94), (112, 73 + 22 * flick)]
        heel = [(23, 10), (40, 74), (88, 90), (127, 74), (166, 58), (160, -9), (114, -6 - 17 * flick)]
        for i, (x, y) in enumerate(side):
            u, v = cam.project(x, y)
            v -= a.pitch * x * s * 0.35
            # Lower the curl under the nose on all fours. Let the end
            # slip behind the body over a wider arc than the tail root.
            dest, weight = (
                (front, ease(1 - abs(c) / 0.91)) if s >= 0 else (rear, ease((-s - 0.55) / 0.45))
            )
            if s < 0 and c < 0:
                # In this quarter the tip swings around the outside ankle
                # before it trails back across the floor. A direct tween
                # would fold the returning end of the curve over itself.
                u, v = between((u, v), heel[i], ease((-s - 0.42) / 0.36))
                u, v = between((u, v), rear[i], ease((-s - 0.78) / 0.22))
            else:
                if s < 0:
                    v += ease((-s - 0.44) / 0.43) * i * 9
                u, v = between((u, v), dest[i], weight)
            if s > 0:
                v += (0, 0, 2, 20, 37, 56, 54)[i] * ease((s - 0.48) / 0.44) * (1 - a.rise)
                # Tuck the loop behind the hips at the change of side.
                v -= 42 * ease(1 - abs(c + 0.5) / 0.21) * ease(i / 1.5)
            pts.append((hip[0] + u, hip[1] + v))
    if time is not None:
        floor, pts = pts, []
        for i in range(7):
            wave = time * 0.49 - 0.91 * i
            reach = i / 6
            x = -27 - 42 * i
            y = 6 + reach * (32 * sin(wave) + 11)
            z = reach * (44 * sin(wave * 0.51) + 22 * sin(i * 0.8))
            # The heels go past the wrists on a skid. The tail continues
            # its arc while the spine is already coming down.
            if a.whip:
                arc = 2.45 * a.whip
                x = -27 - 252 * sin(arc * reach) / arc
                y -= 252 * (1 - cos(arc * reach)) / arc
            turn = Frame(cam.yaw - a.trail * reach, cam.pitch, cam.slope) if a.trail else cam
            # The hips have already spun away from the dog. Let the tip
            # hang below the feet before it catches up on the far side.
            y += 155 * a.trail * reach**1.6
            u, v = turn.project(x, y, z)
            # Show more of the arc at the end of the cable, including
            # the brief overlap with the hind feet as we pass behind.
            u += s**3 * (0, 12, 31, 22, -11, -45, -27)[i]
            v += ease((-s - 0.65) / 0.35) * reach * 96
            point = (hip[0] + u, hip[1] + v)
            pts.append(between(point, floor[i], a.rest) if floor else point)
    # At the side change, the attachment sits on the silhouette. Move
    # it to the centre of the haunches only as the back comes fully around.
    if s < 0:
        shift = 32 * c * ease(1 - abs(s + 0.67) / 0.29)
        pts[0] = (pts[0][0] - shift, pts[0][1])
    pts[3] = between(pts[2], pts[4], 0.5)

    # Two tapered Béziers. The tip narrows to one painted point.
    def edge(i, wind):
        x, y = pts[i]
        p, q = pts[max(0, i - 1)], pts[min(6, i + 1)]
        dx, dy = q[0] - p[0], q[1] - p[1]
        k = wind * (9.6, 8, 6, 4.4, 3, 1.9, 0)[i] / max(1, hypot(dx, dy))
        return pt(x - dy * k, y + dx * k)

    def ribbon(width):
        upper = " ".join(edge(i, width) for i in range(1, 7))
        lower = " ".join(edge(i, -width) for i in range(5, -1, -1))
        return f"M{edge(0, width)} C{upper} C{lower} Z"

    # A thin ink edge keeps the warm taper readable over the red sky.
    x, y = hip
    g.path(ribbon(1.36), fill="#391021DE")
    g.circle(at=pts[0], r=9, fill="#9E4F44FF")
    brushed(g, ribbon(1), (x - 400, y - 230, x + 400, y + 240), "#C87159FF", pigment.WINE, 0.38)


def draw(g, a, *, stride=None, slope=0, wire=False, contacts=None, eyes_only=False):
    """One exposure, with optional running contacts on the production clock."""
    cam = Frame(a.yaw, a.pitch, slope)
    c, s = cos(a.yaw), sin(a.yaw)
    up = a.rise
    reverse = ease((-s - 0.5) / 0.46) * (1 - up)
    moving = stride is not None
    if moving:
        if contacts is None:
            contacts = (keys(stride, 1, -1), keys(stride, 1, 1))
        p = contacts[1]
        # Four pencil units per unit on the paw chart.
        x, y = (p.hip + 61) * 4, p.haunch * 4
        q, b = (p.shoulder + 61) * 4, p.chest * 4
    else:
        x, y = 0, -76
        q, b = lerp(104, 16, up), lerp(-95, -189, up) - a.inhale
    hip, chest = cam.project(x, y), cam.project(q, b)
    skull = cam.project(q + lerp(55, 19, up), b - lerp(51, 81, up))
    skull = (
        skull[0] + 16 * (cos(a.face) - c),
        skull[1] + a.pitch * 16 * (sin(a.face) - s) + reverse * 23,
    )
    if eyes_only:
        return head(g, skull, a, eyes_only=True)

    def appendage(side, hind):
        w = (1 + side * c) * 0.5
        if moving:
            step = contacts[int(side > 0)]
            tx, ty, tip = step[8:11] if hind else step[5:8]
            pad = cam.project(4 * (tx + 61), 4 * ty + 2, side * (5 if wire else 23))
            air = ease((-2 - ty) / 8)
        elif hind:
            pad = cam.project(lerp(-29, -8, up) - 19 * side * c, -6, (42 - 15 * up) * side)
            tip, air = 0, 0
        else:
            pad = cam.project(
                lerp(116 + 18 * side * c, 34 - 5 * side * c, up),
                lerp(-6, -179 + 5 * side * c, up) - a.inhale,
                side * lerp(21, 15, up),
            )
            tip, air = 0, 0
        anchor = (
            cam.project(x, y + 7, side * (26 - 8 * reverse))
            if hind
            else cam.project(q, b - 13, side * 19)
        )
        leg(g, anchor, pad, hind, w, side, a, tip, air, 0 if hind else up)

    # Send paws around the far contour. A back view keeps the curled
    # fingers behind the chest, and the tail emerges in front of the hip.
    if s >= -0.67:
        tail(g, cam, hip, a, stride)
    far = -1 if c >= 0 else 1
    order = [(i, j) for i in (far, -far) for j in (True, False)]

    def in_front(side, hind):
        return side * c + s * (-1.1 if hind else 1.3) > 0

    for side, hind in order:
        if not in_front(side, hind):
            appendage(side, hind)
    if s < -0.66 and up < 0.35:
        head(g, skull, a)
    fur(g, hip, chest, skull, a)
    for side, hind in order:
        if in_front(side, hind):
            appendage(side, hind)
    if s >= -0.66 or up >= 0.35:
        head(g, skull, a)
    if s < -0.67:
        tail(g, cam, hip, a, stride)


def wire_runner(g, f, *, yaw, pitch, slope, wire):
    p = keys(f, 1)
    turn = Frame(yaw, pitch, slope)
    root = place(g, turn.project(-61, 0), 0, 0.25, 0.25)
    a = Pose(
        yaw,
        pitch=pitch,
        look=p.gaze,
        blink=1 - aperture(f),
        fold=0.52 + 0.14 * sin(f * pi / 4),
        twitch=0.27 * sin((f - 2) * pi / 4),
    )
    draw(root, a, stride=f, slope=slope, wire=wire)
