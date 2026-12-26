"""Generate independent angle proofs beside the continuous cut.

All the timing lives here or in the production exposure sheets. Each host
gets fresh NCF cels. Nothing handles the paint, masks, compositing and export.
"""

import argparse
from math import cos, radians, sin, pi, tau
from pathlib import Path

from nothing.timeline import Timeline
import avenue
import cab_mount
from cutouts import place
from drawing import n, paint
import ivories
from mouse_angles import Pose, draw, wire_runner
from mouse_master import copy_paints, paper
from build import ink
import mouse_wire
import spotlight
from rig import Chan
from transitions import ease


def show(scene, x, y, scale, a):
    shade = place(scene, (x, y), 0, scale, scale)
    length = (1 - a.rise) * cos(a.yaw)
    shade.ellipse(
        at=(length * 55, 0), rx=85 + abs(length) * 73, ry=5 + 3 * abs(sin(a.yaw)), fill="#59243835"
    )
    draw(shade, a)


def turntable(scene, i):
    """Travel at 2.5 degrees per exposure through both changing silhouettes."""
    angle = i * tau / 144
    paper(scene)
    for j in range(2):
        phase = i + j * 25
        blink = max(0, 1 - abs(phase - 46) * 0.56, 1 - abs(phase - 138) * 0.56)
        ear = ease(1 - abs(phase - 20) / 5) - 0.58 * ease(1 - abs(phase - 24) / 5)
        twitch = ear + 0.8 * ease(1 - abs(phase - 91) / 4)
        a = Pose(
            angle,
            rise=j,
            pitch=0.06,
            look=-18 * j + 4 * sin(phase * pi / 26),
            twitch=twitch,
            blink=blink,
            sweep=sin(phase * pi / 38) * 0.5,
        )
        show(scene, 475 + 955 * j - 25 * cos(angle), 827, 1.87, a)


def angles(scene, raised, offset=0):
    """Hold pose and gaze fixed for a direct comparison across bearings."""
    paper(scene)
    for i in range(8):
        a = (i + offset) * pi / 4
        x, y = 240 + 480 * (i % 4), 421 + 514 * (i // 4)
        show(
            scene,
            x - 24 * cos(a),
            y,
            1 if raised else 0.96,
            Pose(a, int(raised), pitch=0.055, look=-23 * raised),
        )


# The front look heard at the opening, then the turn back over the
# shoulder at the marquee. Keep the head out in front of the pelvis.
LOOK = Chan(0).keys(
    [
        (0, 0),
        (12, 4),
        (17, -12),
        (21, -49),
        (25, -43),
        (29, -30),
        (33, 5),
        (38, -31),
        (44, -15),
        (51, -22),
        (60, -12),
        (67, 7),
        (73, 3),
        (78, -4),
        (86, -40),
        (91, -32),
        (108, -36),
        (113, -44),
        (119, -12),
        (126, -5),
    ]
)
EARS = Chan(0).keys(
    [
        (0, 0),
        (5, 0.72),
        (8, 0.21),
        (20, 0.11),
        (23, 0.9),
        (27, 0.08),
        (36, -0.5),
        (41, 0.82),
        (44, 0.29),
        (53, 0.44),
        (60, 0.11),
        (65, -0.36),
        (73, 0.13),
        (76, 0.98),
        (80, 0.23),
        (90, 0.55),
        (95, 0.33),
        (107, 0.2),
        (111, 0.95),
        (115, 0.37),
        (125, 0),
    ]
)


def acting(scene, f):
    paper(scene)
    turn = pi / 2 * (1 - ease((f - 32) / 10))
    face = pi / 2 * (1 - ease((f - 29) / 8))
    rise = 1 - 0.17 * ease(1 - abs(f - 31) / 5) - ease((f - 57) / 10)
    if f >= 72:
        t = f - 72
        turn = -2.84 * ease((t - 6) / 11) * (1 - ease((t - 40) / 11))
        face = -2.72 * ease((t - 3) / 10) * (1 - ease((t - 39) / 9))
        rise = ease((t - 4) / 9) * (1 - ease((t - 44) / 9))
    blinks = (13, 30, 60, 82, 114)
    close = max(0, 1 - min(abs(f - t) for t in blinks) * 0.68)
    scent = sum(ease(1 - abs(f - t) / 2) for t in (6, 10, 46, 50, 71, 95, 99, 104, 123))
    a = Pose(
        turn,
        rise,
        face,
        look=LOOK.at(f),
        cock=-6 * ease(1 - abs(f - 25) / 8),
        blink=close,
        glance=0.55 * ease((f - 30) / 5) * cos(face),
        twitch=EARS.at(f),
        sniff=scent,
        sweep=0.75 * sin(f * 0.15),
        inhale=rise * (2 * sin(0.31 * f) + 3 * scent),
    )
    show(scene, 960 - 93 * cos(turn), 929, 2.22, a)


def elevations(scene):
    """Contact study at the pitch and bearings of the continuous review cut."""
    paper(scene)
    samples = []
    for f in (152, 227, 269, 311, 327):
        lens = avenue.camera(f)
        if f < 227:
            samples.append(Pose(lens.theta, pitch=lens.sin))
        else:
            *_, swing, nod, gaze = cab_mount.LOAD.at(f)
            a = lens.theta + radians(cab_mount.HEADING.at(f))
            samples.append(Pose(a + radians(swing), 0, a + radians(gaze), lens.sin, nod))
    for f in (820, 855, 877):
        yaw, elevation, *_ = ivories.TRACKING.at(f)
        samples.append(Pose(radians(yaw), pitch=sin(radians(elevation))))
    for i, a in enumerate(samples):
        draw(place(scene, (229 + 480 * (i % 4), 322 + (i // 4) * 503), 0, 0.94, 0.94), a)


def wire(scene, i):
    mouse_wire.draw(scene, i, wire_runner)


def stock_finish(scene):
    ink(scene)
    scene.rect(at=(960, 540), width=1920, height=1080, fill=paint.image("stock.png")).transform(
        opacity=0.22
    )


def cab(scene, f):
    """Try the skid on the actual roof sign, using the two pinned wrists."""
    avenue.traffic(scene, f)
    stock_finish(scene)


def piano(scene, f):
    spotlight.riff(scene, f)
    stock_finish(scene)


SCENES = {
    "turn": (turntable, range(144)),
    "listen": (acting, range(132)),
    "wire": (wire, range(mouse_wire.START, mouse_wire.STOP)),
    "taxi": (cab, range(245, 357)),
    "piano": (piano, range(811, 902)),
}


def build(folder, shots):
    folder.mkdir(parents=True, exist_ok=False)
    copy_paints(folder)

    def cel(name, fn, *args):
        scene = n.Scene(1920, 1080, fps=24)
        fn(scene, *args)
        (folder / name).write_bytes(scene.freeze().ncf())

    for name, raised in (("standing", True), ("low", False)):
        cel(f"{name}.nothing", angles, raised)
        cel(f"{name}-inbetweens.nothing", angles, raised, 0.5)
    cel("elevated.nothing", elevations)
    timeline = Timeline(1920, 1080, fps=24, name="Mouse • angle tests")
    offset = 0
    for kind in shots:
        draw_scene, frames = SCENES[kind]
        for f in frames:
            name = f"{kind}-{f:03d}.nothing"
            cel(name, draw_scene, f)
            timeline.place(name, start=offset, duration=1)
            offset += 1
    (folder / "composition.timeline").write_bytes(timeline.index())


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("output", type=Path)
    ap.add_argument("shots", nargs="+", choices=tuple(SCENES))
    args = ap.parse_args()
    build(args.output, args.shots)
