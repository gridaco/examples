"""Direct the same cut-paper actor on the film's different contact charts.

The film stages the run from the leading paw, 61 units ahead of the hip.
Rebase once at the hip before projecting the two lanes of feet. Coordinates
in mouse_angles are four times larger than the stage drawings.
"""

from math import atan2, cos, degrees, hypot, pi, radians, sin

from cutouts import place
from mouse_angles import Frame, Pose, brushed, draw, fur, head, leg, tail
from rat_motion import BARK, JUMPS, aperture, keys
from taxi import ROOF
from transitions import ease


def step(
    g,
    f,
    near,
    far,
    *,
    yaw=0,
    pitch=0,
    slope=0,
    pace=1,
    take=0,
    fold=0,
    whip=0,
    flick=0,
    glance=(0, 0),
    rest=0,
    trail=0,
):
    origin = Frame(yaw, pitch, slope).project(-61, 0)
    actor = place(g, origin, 0, 0.25, 0.25)
    extension = ease((near.shoulder - near.hip - 24) / 22)
    pose = Pose(
        yaw,
        pitch=pitch,
        look=near.gaze,
        blink=1 - aperture(f),
        glance=glance[0],
        glance_y=glance[1],
        take=take,
        twitch=flick / 20 + 0.19 * pace * sin((f - 2) * pi / 4),
        fold=max(fold, pace * (0.22 + 0.54 * extension)),
        whip=whip,
        rest=rest,
        trail=trail,
        sweep=0.52 * sin(0.19 * f),
    )
    draw(actor, pose, stride=f, slope=slope, contacts=(far, near))


def rat(g, f, yaw=0.0, *, pace=1.0, pitch=0.0, slope=0.0, poses=None):
    near, far = poses if poses is not None else (keys(f, pace), keys(f, pace, -1))
    air = max((jump.arc(f) for jump in JUMPS), default=0)
    # Read the page above the sill, duck into the impact, then look up
    # again. At the bark the hips spin before the tail clears the dog.
    page = ease((f - 670) / 4) * (1 - ease((f - 675) / 2))
    crush = ease(1 - abs(f - 678) / 3)
    catch = ease(1 - abs(f - 682) / 2)
    swivel = BARK.arc(f)
    rest = 1 - pace if f < 120 or 320 <= f <= 480 or 667 <= f <= 684 else 0
    step(
        g,
        f,
        near,
        far,
        yaw=yaw,
        pitch=pitch,
        slope=slope,
        pace=pace,
        take=0.88 * page - 0.8 * crush + catch + 0.47 * air,
        glance=(0, -1.5 * page),
        fold=crush,
        flick=-23 * crush + 16 * catch,
        rest=rest,
        trail=1.26 * swivel,
    )


def clasp(g, start, end, side, curl, turn):
    # The wrist stays planted as the elbow straightens on the skid.
    dx, dy = end[0] - start[0], end[1] - start[1]
    span = hypot(dx, dy)
    arm = place(g, start, degrees(atan2(dy, dx)))
    color = "#37191DFF" if side > 0 else "#411E24FF"
    bow = 1 + 6 * (1 - ease((span - 13) / 18))
    shape = (
        f"M-2 -4 C4 -7 {span*.6} {bow-4} {span} -2 " f"L{span} 1.6 Q{span*.3} {bow+5} -1 5 Q-8 2 -2 -4 Z"
    )
    brushed(arm, shape, (-10, -10, span + 9, 16), color)
    paw = place(g, end, turn)
    b = 1 + 6 * curl
    paw.path(
        f"M-2 -1.5 C3 -5 11 -4 10 {b-2} Q9 {b+1} 8 {b-1} "
        f"Q8 1 6.9 1.1 Q7 {b+3} 5 {b} L4.5 1.6 Q4 {b+3} 2 {b-1} "
        "Q2 1 -2 1.7 Z",
        fill=color,
    )


def ride(scene, f, car, x, z):
    """Brace the two wrists on the cab and swing the hips around them."""
    import cab_mount

    grip, reach, back, chest_y, hip_y, swing, nod, glance = cab_mount.LOAD.at(f)
    yaw = car.theta + radians(swing)
    gaze = car.theta + radians(glance)
    frame = Frame(yaw, car.sin)
    root = place(scene, car(x + grip, ROOF[1], z), 0, car.scale / 4, car.scale / 4)
    t = ease((f - 317) / 7) * (1 - ease((f - 331) / 7))
    a = Pose(
        yaw,
        0,
        gaze,
        car.sin,
        nod - 4 * t,
        blink=1 - aperture(f),
        twitch=0.76 * ease(1 - abs(f - 323) / 5),
        fold=0.7 * ease(1 - abs(f - 336) / 6),
    )
    pelvis = -4 * (reach + back)
    upper = -4 * (reach - 5 * ease((reach - 15) / 13))
    hip = frame.project(pelvis, 4 * hip_y)
    chest = frame.project(upper, 4 * chest_y)
    # He looks between the paws. Keep the point of the muzzle clear
    # of the far arm in the steep countersteer view.
    skull = frame.project(upper + 46, 4 * chest_y - 50, 39 * t)
    tail(root, Frame(yaw + radians(0.78 * (cab_mount.LOAD.at(f - 6)[5] - swing)), car.sin), hip, a, f)
    for side in (-1, 1):
        heel, pad, toe = cab_mount.KICK.at(f - (2 if side < 0 else 0))
        leg(
            root,
            frame.project(pelvis, 4 * hip_y, side * 25),
            frame.project(pelvis + 4 * heel, 4 * pad, side * 25),
            True,
            (1 + side * cos(yaw)) / 2,
            side,
            a,
            toe,
            ease((-2 - pad) / 8),
        )

    def reach_over(side):
        arms = place(root, (0, 0), 0, 4, 4)
        u, lift, lateral, curl, lifted = cab_mount.wrist(f, side)
        start = frame.project(upper / 4, chest_y - 1, side * 6)
        palm = Frame(car.theta, car.sin).project(u - grip, lift, lateral)
        clasp(arms, start, palm, side, curl, 34 * lifted + 16 * car.sin)

    reach_over(-1)
    fur(root, hip, chest, skull, a)
    reach_over(1)
    head(root, skull, a)


def duck(root, lens, f, near, far, *, exposure):
    # Keep the original toe and wrist registration as each key depresses.
    turn = Frame(lens.theta, lens.sin)
    actor = place(root, turn.project(-61, 0), 0, 0.25, 0.25)
    listen = ease((f - 790) / 4) * (1 - ease((f - 800) / 3))
    recoil = ease(1 - abs(f - 802) / 2)
    dart = ease((f - 804) / 4) * (1 - ease((f - 813) / 5))
    a = Pose(
        lens.theta,
        pitch=lens.sin,
        look=near.gaze - 10 * listen,
        blink=max(recoil, 1 - aperture(exposure - 348)),
        glance=0.7 * listen + dart * 0.5,
        twitch=ease(1 - abs(f - 804) / 2) - 0.55 * ease(1 - abs(f - 810) / 3),
        fold=0.85 * dart + 0.32 * (1 - listen),
    )
    # The shortened run jumps an octave in the contact chart. Let the
    # tail keep swinging on the unbroken clock into the typewriter shot.
    draw(actor, a, stride=exposure, contacts=(far, near))
