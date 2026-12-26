# Tom Tom · The gap

The mouse hears something across a gap, leans out, thinks better of it, then jumps.
He settles down to wash his nose and hears it again.

Open `composition.timeline` for the rooftop shot. Open `pencil.nothing` for the
same acting on paper with the camera locked. Both are silent, 168 frames at 24 fps.
`model.nothing` shows the resting and upright poses. `poses.nothing` shows eight
drawings from the action.

## The drawing

Keep `mouse.nothing`, `night.png`, `gouache.png` and `stock.png` together.
The transparent scene is 2800 × 1600. The registration point under the rear foot
is (1360, 1512). The shot supplies the ground shadow, camera and timing.
All 17 controls accept values from 0 to 1 and default to 0.

| Control | Action |
| --- | --- |
| rise | Rest at 0, gather at 0.30, lift the forepaws at 0.65, stand at 1 |
| bow | Hinge at the hips to look down |
| point | Check a step with one forepaw in the air |
| peer | Keep the feet planted and reach over the edge |
| flinch | Pull the chest back between the shoulders |
| wash, wipe | Bring both paws to the nose, then carry them over the muzzle |
| bound | Play the jump from gather to tail recovery |
| listen, twitch, fold | Turn the ears, flick the near ear or sweep both ears back |
| nod, sniff | Tip the head or sample the air with the tip of the nose |
| blink, glance | Close the eye or shift the pupil toward the ear |
| sweep | Lift the end of the tail |
| backlight | Deepen the tail and rim the ear against the red sky |

Postures take over in table order. At full strength each replaces the previous
posture. The jump takes over the body for the push and catch. Keep nod and sniff
near zero during a wipe to preserve paw contact. Let the head follow an ear flick
by two or three frames. Avoid keeping all parts moving at once.

The jump starts on frame 94. The rear toe pushes off at 100, the first front
paw touches down at 109, the weight settles at 115 and the tip finishes at 121.
Move the x and y tracks with the bound control when changing the timing. Scrub
the release and catch with the camera locked before adjusting the pan.

## Direct another take

The following example replays the cues without the set. Run it from the
generated folder using the published Python SDK. Edit `cues.json` or replace
a control in memory before writing the new host. The two existing NCF shots
already contain their keys and do not read the JSON during playback.

```python
from pathlib import Path
import json
import nothing as n

data = json.loads(Path("cues.json").read_text())
shot = n.Scene(1920, 1080, fps=data["fps"])
shot.rect(at=(960, 540), width=1920, height=1080, fill="#FFEACBFF")
floor = shot.group(at=(0, data["floor"]), pivot=(0, 0))
floor.x.linear([tuple(k) for k in data["x"]], fill="freeze")
body = floor.group()
body.y.linear([tuple(k) for k in data["y"]], fill="freeze")
s = data["scale"] / 4
stage = body.group(at=(-1360*s, -1512*s), scale=(s, s), pivot=(0, 0))
mouse = stage.sequence("mouse.nothing", start=0, duration=data["frames"])
for control, track in data["controls"].items():
    mouse.parameter(control, [tuple(k) for k in track])
Path("take.nothing").write_bytes(shot.freeze().ncf())
```

## Check and preview

Use fresh output paths. Tested with the published Nothing CLI and libnothing
0.9.10 on Metal.

```sh
nothing check .
nothing render --strict --frames 0 --out pose-sheet poses.nothing
nothing export --strict . --out The-Gap.mp4
nothing export --strict pencil.nothing --out Motion.mp4
```

This drawing covers the right profile. Turns in depth and repeated strides
still need their own drawings. The sources in `film-tom-tom/tools`
are `mouse_master.py` for the actor, `mouse_breakdowns.py` for keyed drawings
and `mouse_acting.py` for the performance. Paint comes from the film’s two
ImageGen gouache sheets and paper fibres from `stock.py`.
