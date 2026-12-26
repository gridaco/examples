"""Build Tom Tom.

    "$PYTHON" -B tools/build.py                                    # the film folder
    "$PYTHON" -B tools/build.py --out renders/ride --span 320 447  # one shot

The film folder is rewritten in place. A shot needs a new folder.
"""

import argparse
import math
from pathlib import Path
import shutil
from typing import Callable, NamedTuple

import avenue
import bandstand
import carriage
import clocktower
import continuous
import curtain
import cutouts
import garret
import last_dash
import manhattan
import mouse_cast
import orbit
import pigment
import rooftops
import shots
import spotlight
import tenor
from common import CROSSING, CUT, FPS, H, TV_START, W
from cutouts import place
from drawing import n, paint
from mouse_angles import wire_runner
from lettering import TITLE
from rat_motion import BARK
from marquee import marquee
from transitions import ease

ROOT = Path(__file__).resolve().parent.parent
SCORE = "music/city-heat-continuous.opus"
END = 1647
POSTER = 501


def crossing(g, f):
    if f < orbit.STOP:
        orbit.follow(g, f, manhattan.night, garret.attic, marquee, wire_runner)
        return
    t = f - CROSSING
    x, y, z = last_dash.camera(f)
    manhattan.night(g, f, x, y, math.tau)
    world = place(g, (960 - z * x, 540 - z * y), 0, z, z)
    if t < 796:
        rooftops.cable(world, False)
    marquee(world, f)
    # Continue the wire's tangent until the back feet have cleared it.
    if f >= 863:
        last_dash.along(world, f)
        return
    rx, ry = rooftops.run(t)
    cable_x = rx - 600 + orbit.DELTA
    tilt = orbit.grade(cable_x) * (1 - ease((cable_x - orbit.LENGTH) / 88))
    wire_runner(place(world, (rx, ry)), f, yaw=math.tau, pitch=0, slope=tilt, wire=True)


def station(g, f):
    panel = place(g, (0, 0))
    panel.mask().path(cutouts.edge([(-292, -470), (292, -496), (288, 490), (-292, 496)], 41, f))
    panel.path("M-690 -600 H690 V590 H-690 Z", fill="#00AB88FF")
    # Follow the departing mouse for a beat, then move in to read
    # the editor's name. Keep that framing through the exit.
    push = ease((f-499)/31)
    z = .88 + .39*push
    y = 171 - 220*push
    clocktower.dial(place(panel, (0, y), 0, z, z), f - CUT["crash"] + 52)
    curtain.runner(place(panel, (0, y - 318*z), 0, 1.9*z, 1.9*z), f)


def intruder(g, f):
    """The terrier barks. The runner wheels in midair."""
    t = f - TV_START
    if t >= 24:
        return
    # The feet stop first. Pass the lens face on, then snap into reverse
    # with the tip of the tail still on the old arc.
    centre = 264 - 35 * max(0, t - 12)
    yaw = math.pi * ease((t - 9) / 6)
    x = centre + 39 * math.cos(yaw)
    hop = BARK.arc(f)
    p = place(g, (x, 854 - 90 * hop))
    last_dash.shadow(g, centre, 854, 1-.76*hop)
    if f < BARK.push:
        last_dash.encounter(p, f)
    else:
        mouse_cast.rat(p, f, yaw=yaw, pace=1)


def television(frame):
    return shots.build_split(frame, station, intruder)


class Shot(NamedTuple):
    """A shot starts on a film frame. Its drawings run `offset` frames behind."""
    start: int
    name: str
    draw: Callable
    offset: int = 0


# The edit. The drawings keep the clock they were animated on, so moving
# a cut changes its start and its offset by the same amount.
SHOTS = (
    Shot(0, "lookout", continuous.opening),
    Shot(154, "avenue", avenue.traffic, 2),
    Shot(412, "club", bandstand.intro, 2),
    Shot(454, "band", bandstand.play, 2),
    Shot(519, "brass", continuous.brass),
    Shot(563, "reply", bandstand.play, 46),
    Shot(576, "tenor", continuous.reed),
    Shot(616, "answer", tenor.answer, 94),
    Shot(673, "floor", shots.build_floor, 411),
    Shot(706, "pendant", continuous.light),
    Shot(731, "solo", continuous.dance),
    Shot(785, "piano", spotlight.riff, 2),
    Shot(1026, "typewriter", continuous.desk, 2),
    Shot(1142, "writer", carriage.window, -10),
    Shot(1204, "wire", crossing, 503),
    Shot(1456, "channels", television, 1043),
    Shot(1578, "director", curtain.credit, 1043),
)
CREDIT = SHOTS[-1].offset
BLACK = CREDIT + curtain.BLACK


def ink(g):
    g.rect(
        at=(960, 540),
        width=W + 4,
        height=H + 4,
        fill=paint.radial(
            (0, 0), 1210, [(0, "#01001900"), (0.55, "#01011503"), (0.81, "#05001421"), (1, "#04011467")]
        ),
    )


def paper():
    """Paint the paper texture once and keep it in art/."""
    texture = ROOT / "art/stock.png"
    if not texture.exists():
        import stock
        texture.parent.mkdir(exist_ok=True)
        stock.generate().save(texture)
    return texture


def cel(fn, frame, source):
    """Draw one film frame. Return the scene and the frame to read from it."""
    if fn is shots.build_floor:
        # Keep the camera and spring tracks on the floor clock. Only
        # expose this frame's mouse under the shoe. Keeping all 28
        # masked poses in one scene exhausted the GPU.
        return fn(source), source
    if fn is television:
        # The pan, zoom and channel jumps still run on the TV clock.
        scene = fn(source)
        fading = source >= curtain.TURN
        ink(scene.group(opacity=1-ease((source-curtain.TURN)/9)) if fading else scene)
        return scene, source
    scene = n.Scene(W, H, fps=FPS)
    fn(scene, source)
    if fn is not curtain.credit:
        ink(scene)
    return scene, 0


def export(folder, first=0, stop=END):
    """Expose the painted cels on V1. Nothing owns playback, layering and sound."""
    from nothing.animation import seconds
    from nothing.timeline import Timeline

    if not 0 <= first < stop <= END:
        raise ValueError(f"Choose a frame span within [0, {END})")
    scenes = folder / "scenes"
    if folder == ROOT:
        # Clear the last build. Everything in scenes/ comes from this script.
        shutil.rmtree(scenes, ignore_errors=True)
    else:
        folder.mkdir(parents=True, exist_ok=False)
    scenes.mkdir()
    for sheet in pigment.SHEETS:
        shutil.copyfile(ROOT / "materials" / sheet, scenes / sheet)
    if first < 419 and stop > 363:
        shutil.copyfile(ROOT / "materials/flare.png", scenes / "flare.png")
    shutil.copyfile(paper(), scenes / "stock.png")
    if folder != ROOT:
        (folder / SCORE).parent.mkdir()
        shutil.copyfile(ROOT / SCORE, folder / SCORE)

    edit = Timeline(W, H, fps=FPS, name=TITLE)
    poster = min(max(POSTER, first), stop - 1)
    for i, (start, name, fn, offset) in enumerate(SHOTS):
        end = SHOTS[i + 1].start if i + 1 < len(SHOTS) else END
        start, end = max(start, first), min(end, stop)
        if start >= end:
            continue
        print(f"{name} [{start}, {end})", flush=True)
        edit.marker(name, at=start-first, label=name.title())
        # Keep cels independent so a drawing can be replaced without editing
        # its neighbours or evaluating hundreds of hidden layers every frame.
        for frame in range(start, end):
            still = frame >= BLACK or (fn is shots.build_floor and frame - offset >= 295)
            hold = end - frame if still else 1
            scene, source = cel(fn, frame, frame - offset)
            path = f"scenes/{name}-{frame:04d}.nothing"
            (folder / path).write_bytes(scene.freeze().ncf())
            edit.place(path, start=frame-first, duration=hold, source_start=source)
            if frame <= poster < frame + hold:
                cover = n.Scene(W, H, fps=FPS)
                cover.sequence(path, start=0, duration=1, source_start=seconds(source + poster - frame, FPS))
                (folder / "thumbnail.nothing").write_bytes(cover.freeze().ncf())
            if hold > 1:
                break

    # Only fine paper tooth is common to all surfaces. The colour and
    # direction of each brush stroke are part of the underlying drawing.
    overlay = n.Scene(W, H, fps=FPS)
    tooth = overlay.rect(at=(960, 540), width=W, height=H, fill=paint.image("stock.png"))
    start = CREDIT + curtain.TURN
    tooth.opacity.linear([(0, .22), (start, .22), (start+9, 0)], fill="freeze")
    black = overlay.rect(at=(960, 540), width=W, height=H, fill="#000000FF")
    black.opacity.linear([(0, 1), (5, 0)], fill="freeze")
    (scenes / "stock.nothing").write_bytes(overlay.freeze().ncf())
    edit.place("scenes/stock.nothing", start=0, duration=stop-first, track="V2", source_start=first)
    # The finished stereo master goes directly to A1, with no mix in between.
    edit.place(SCORE, start=0, duration=stop-first, track="A1", source_start=first)
    (folder / "composition.timeline").write_bytes(edit.index())


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--out", type=Path, help="A new folder. Leave it out to write the film folder")
    parser.add_argument("--span", nargs=2, type=int, metavar=("FIRST", "STOP"), help="Build part of the film")
    args = parser.parse_args()
    if args.span and args.out is None:
        parser.error("choose a new folder with --out")
    try:
        export(args.out or ROOT, *(args.span or ()))
    except ValueError as exc:
        parser.error(str(exc))


if __name__ == "__main__":
    main()
