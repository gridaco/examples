---
name: Loose End
slug: film-loose-end
description: A short painted story without words. A man knits himself a long red scarf for winter; a bird steals the loose end to wrap her nest, and the tug-of-war ends when he sees who it was for.
tags: [short-film, character-animation, illustration, brush, story]
framework: N4
homepage: null
---

# Loose End

> **Work in progress.** This film is a draft that is still being directed. It needs an unreleased build of Nothing, the score is a placeholder, and the animation is not final. Only the scripts are kept in the repository. The scenes, timeline, textures and score are generated: run `tools/setup.sh` first.

A man knits a long red scarf and dreams of wearing it in the snow. A bird at the window sees the loose end, takes it in her beak and flies. Row after row, his scarf comes undone while she carries the thread across the garden and over the telephone wire to her tree. There she winds it round a nest of three cold chicks. He finds three rows left, follows the thread and pulls. She pulls back, and the chicks join in. When the nest comes apart and the smallest chick is left shivering in bare twigs, he softens and cuts the thread. Next winter he wears the short scarf he has, and the birds have the red nest.

There are no words in it. The title is written by the thread at the start and again at the end. 36 seconds (864 frames), 1920 × 1080, 24 frames a second, drawn on twos.

## How to open or run

This film needs features that are not in a published release yet. It was made and tested with a local checkout of [Nothing](https://github.com/gridaco/nothing) on Apple silicon with Metal: the Python SDK, `libnothing` 0.9.10.dev35, at commit `f9816db3a`, and an `n4` release build made from that checkout on 2026-12-20. `n4` does not report a version, so the exact commit of the build is not recorded. The film uses no fonts.

Set `N4_BIN` to your `n4` executable and run these from the film folder. `tools/setup.sh` writes everything the film plays from; see [Rebuild it](#rebuild-it) for what it needs. Each render writes to a new directory.

```sh
tools/setup.sh
"$N4_BIN" check .
"$N4_BIN" render . --frames 30,70,150,250,330,420,500,540,590,610,640,660,680,710,750,800,850 --out renders/stills
tools/render.sh renders/loose-end.mp4
SCALE=1280 tools/render.sh renders/loose-end-720p.mp4
```

[tools/render.sh](tools/render.sh) encodes the film from rendered frames and needs FFmpeg. Every drawing in the film is held for two frames, so the script renders each drawing once and shows it twice; `STEP=1 tools/render.sh …` renders every frame instead and gives the same picture. With this build `n4 export` writes darker shadows than `n4 render`, so the script does not use it.

Open the folder in the [N4 native player](https://github.com/gridaco/nothing/tree/main/n4) with `n4-player .` to scrub through it. The [timeline](composition.timeline) carries a marker at every shot.

### Follow the film

The score is at 120 beats a minute, so a beat is 12 frames. Every cut is on a half beat. The shot table lives in [tools/shots.py](tools/shots.py): the scenes are drawn on the clock of that table, and the film is then cut from them as an editor would, by trimming frames off the head or tail of a shot (`TRIM`). The timeline places each shot with its own source in-point, and the score drops any cue that falls in a trimmed frame. That is how the fight gets faster shot by shot without re-timing a drawing.

| Frame | Time | Picture |
| ---: | :--- | :--- |
| 0 | 00:00 | A red thread writes "loose end" and is pulled away. |
| 42 | 00:01.75 | He knits a long red scarf. A thought bubble: him in the snow, the scarf streaming. The ball of yarn is nearly used up. |
| 90 | 00:03.75 | Wide: a bird lands on the sill and sees the loose end on the floor. |
| 126 | 00:05.25 | Close on the floor: she hops in, looks, pecks, takes the end; rows unzip as she pulls; she flies. |
| 192 | 00:08 | Out of the window with it. He knits on, humming, and does not notice. |
| 216 | 00:09 | Over the garden, under the washing. |
| 246 | 00:10.25 | Close on the floor: row after row races off the end of his scarf. |
| 264 | 00:11 | Over the telephone wire; the birds on it duck. |
| 294 | 00:12.25 | Her tree, autumn. Three cold chicks in a bare nest; she winds the red round it on three beats, and they are warm. |
| 354 | 00:14.75 | Close: three rows left. Shock. He follows the thread with his eyes, grits his teeth, grabs it. |
| 414 | 00:17.25 | The thread snaps tight through the washing and under the wire birds, who slide into a heap. |
| 444 | 00:18.5 | He hauls in, hand over hand. The washing rides in; the long johns land on his head. |
| 474 | 00:19.75 | The nest starts to come undone; she takes hold. |
| 498 | 00:20.75 | She pulls; his chair skids, and the long johns fly off. |
| 516 | 00:21.5 | The chicks take hold behind her, one by one. |
| 534 | 00:22.25 | His chair is dragged to the window. |
| 546 / 552 | 00:22.75 / 00:23 | Both of them, everything they have. |
| 558 | 00:23.25 | Too much: she and the two big chicks are yanked off along the thread, the last red comes off the nest, and the smallest loses its hold and falls back into bare twigs. |
| 588 | 00:24.5 | His face: he stops, shades his eyes and peers out. |
| 606 | 00:25.25 | Through his spectacles, from the whole tree in to the smallest: alone, shivering, a tear, a cheep. |
| 630 | 00:26.25 | It hurts to see. He looks down at the little he has knitted, back out at the tree, nods, and takes the scissors from the pocket on the arm of his chair. |
| 666 | 00:27.75 | Snip, eyes shut; then the smile. |
| 684 | 00:28.5 | Everything lands on the tree: the birds come back, the thread falls on them in a heap, a sock for good measure, and they pop up out of it. |
| 726 | 00:30.25 | He puts what is left of the scarf round his neck: a collar. She comes to the sill, and he nods to her. |
| 756 | 00:31.5 | Next winter: him in the snow with his collar of a scarf, the bare tree with the fat red nest, the three grown birds. The smallest flies over and lands on his hat. |
| 816 → 864 | 00:34 → 00:36 | The title again; the bird lands on the end of the thread. |

### Rebuild it

Every scene is written by [tools/build.py](tools/build.py) with the Python SDK, and every texture is written by [tools/tex.py](tools/tex.py). Nothing is drawn by hand in another tool, no image comes from anywhere else, and none of the output is kept in Git. [tools/setup.sh](tools/setup.sh) runs the scripts in order and checks the result. It needs Python 3.11 or newer with `libnothing` importable (set `PYTHON` to choose the interpreter), `N4_BIN`, and FFmpeg with `libopus`. Run it again after you edit a script. To run the steps yourself, write the score first, because `build.py` puts it on the timeline only if it is there:

```sh
python tools/sound.py
python tools/build.py
```

`build.py` writes the scenes, the timeline and, when they are missing, the brush tips and paper in `art/`. `python tools/build.py world close` rebuilds only the scenes named. `sound.py` writes the placeholder score and needs FFmpeg with `libopus`. Both use only the standard library besides `nothing`.

## How it works

**It is cel animation.** The knitter, the birds, the chicks, the thread and the scarf are not rigs that the engine moves. Python works out every drawing, and each shape holds a drawing for two frames and then switches to the next. [tools/kit.py](tools/kit.py) has the small pieces this needs: poses that blend with an ease, a `Part` that collects one outline per frame, and `hand()`, which redraws an outline with a slightly different wobble every six frames so that held poses stay alive. [tools/knitter.py](tools/knitter.py), [tools/bird.py](tools/bird.py) and the `Chick` in [tools/tree.py](tools/tree.py) turn a pose (lean, head, eyes, mouth, hands, wings) into outlines. Close shots are drawn at their own size with their own detail, not enlarged from the wide.

**One idea per shot.** Each shot says one thing: what he wants, the theft, what it costs him, the fight, the turn. The cost is told by cross-cutting her flight with his scarf getting shorter. The fight is cut faster as it goes. The turn is shot and reverse shot (his face, what he sees, his face), and the softening is held.

**The paint is the engine's brush.** Walls and hills are flat shapes with a wash image multiplied in. Floor, light, clouds and grass are strokes with a tonal brush tip. A paper grain over everything changes every second frame.

**Red is the thread.** Red is used for nothing else: the title, the scarf, the thread, the nest.

One thing to change: in `tools/look.py`, set `RED` to another colour. The title, scarf, thread and nest all follow. Another: in [tools/shots.py](tools/shots.py), move a cut or trim a shot; the picture and the score follow.

### Files

Everything here except `tools/` and this README is written by `tools/setup.sh`.

| Path | What it is |
| :--- | :--- |
| `composition.timeline` | The cut: 28 shots from five scenes, the paper overlay, the score. |
| `scenes/title.nothing` | The title, written by the thread, at both ends. |
| `scenes/world.nothing` | The cutaway house, the garden, the wire and the hill, on the clock of the shot table. Most wide shots are taken from it. |
| `scenes/close.nothing` | The close shots: the theft on the floor, his shock, his face at the window, the scissors. |
| `scenes/tree.nothing` | Her tree: the nest, the chicks, the tug-of-war, the smallest alone, the landing. |
| `scenes/coda.nothing` | Next winter. |
| `scenes/paper.nothing` | Paper grain over everything. |
| `art/` | Brush tips, washes and paper, written by `tools/tex.py`. |
| `sound/score-placeholder.opus` | A guide score, synthesised by `tools/sound.py` to the same frame numbers. |
| `tools/` | `shots.py` (the cut), `build.py` (scenes and timeline), `world.py`, `close.py`, `tree.py`, `ends.py`, `title.py` (one builder per scene), `knitter.py`, `bird.py`, `sets.py`, `stage.py`, `kit.py`, `look.py` (characters, sets and drawing helpers), `sound.py`, `tex.py`, `render.sh`, `still.sh` (renders listed frames into one contact sheet). |

## Credits

Story, drawings and code were made for this example. The score is a placeholder. Any resemblance of the knitter to a real person is a coincidence.
