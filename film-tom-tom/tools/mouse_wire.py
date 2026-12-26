"""Audition a runner on the City Heat wire with the production camera.

Use range(START, STOP) for the original drawing clock, 701 through 848.
The continuous edit plays those drawings on frames 1204 through 1351.
The runner receives the same group and arguments as mouse_angles.wire_runner. The
camera already applies the jump height. The runner supplies the pose and
projects its contacts onto the sloping cable. Place night.png, gouache.png
and stock.png beside the exported cels.
"""

import garret
import manhattan
from common import H, W
from drawing import paint
from marquee import marquee
from build import ink
from orbit import START, STOP, follow


def draw(scene, f, runner):
    """Paint one cel, including the foreground lamps and the film's paper grain."""
    if not START <= f < STOP:
        raise ValueError(f"Wire frame must be in [{START}, {STOP})")
    follow(
        scene,
        f,
        manhattan.night,
        garret.attic,
        marquee,
        runner,
    )
    ink(scene)
    grain = scene.rect(at=(W // 2, H // 2), width=W, height=H, fill=paint.image("stock.png"))
    grain.transform(opacity=0.22)
