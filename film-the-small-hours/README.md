---
name: The Small Hours
slug: film-the-small-hours
description: A title sequence for a film that does not exist. One apartment building at night, where the tenants act out the credits.
tags: [title-sequence, night, character-animation, typography]
framework: N4
homepage: null
---

# The Small Hours

> **Work in progress.** This film is a draft that is still being directed. It needs an unreleased build of Nothing, the score is a placeholder, and the drawing of hands and figures is not final. Only the scripts are kept in the repository. The scenes, timeline, textures and score are generated: run `tools/setup.sh` first.

An apartment building at two in the morning, with four lights still on. A bassist practises on the second floor, and her heel keeps time on the ceiling of the neighbour who is trying to hang a picture. The picture falls, the crash wakes the man asleep in front of his television, and his last click of the remote changes the film's channel to a writer who is getting nowhere. Each of them is doing the job named in their credit.

It is a title sequence for a film that does not exist. The names in the credits are made up. 39 seconds, 1920 × 1080, 24 frames a second.

## How to open or run

This film needs features that are not in a published release yet. It was made and tested with a local checkout of [Nothing](https://github.com/gridaco/nothing) on Apple silicon with Metal: the Python SDK, `libnothing` 0.9.10.dev35, at commit `f9816db3a`, and an `n4` release build made on 2026-12-20, about ninety minutes before that commit. `n4` does not report a version, so the exact commit of the build is not recorded. The credits use Futura, the page uses Courier New, and the rooftop sign uses Didot. All three ship with macOS.

Set `N4_BIN` to your `n4` executable and run these from the film folder. `tools/setup.sh` writes everything the film plays from; see [Rebuild it](#rebuild-it) for what it needs. Each render writes to a new directory.

```sh
tools/setup.sh
"$N4_BIN" check .
"$N4_BIN" render . --frames 40,300,420,456,560,640,725,815,868 --out renders/film
tools/render.sh renders/the-small-hours.mp4
```

[tools/render.sh](tools/render.sh) encodes the film from rendered frames and needs FFmpeg. With this build, `n4 export` writes the shadows darker than `n4 render` does, and most of the wall disappears.

Open the folder in the [N4 native player](https://github.com/gridaco/nothing/tree/main/n4) with `n4-player .` to scrub through it. The [timeline](composition.timeline) carries a marker at every section.

### Follow the film

Every hand-over from one room to the next is made a different way, and the thing that connects the two rooms in the story is the thing that carries the picture there. The kinds are in bold.

| Frame | Time | Picture |
| ---: | :--- | :--- |
| 0 | 00:00 | The moon, where a company mark would be, and a cloud on its way past. |
| 44 → 210 | 00:01.83 → 00:08.75 | One move: the crane comes down past a chimney across the street and a dark sign on the roof, and goes straight on in to the first lit room. |
| 195 | 00:08.12 | The bassist. *Music by* comes up on the wall beside her window, a line to a beat. On 255 she lets the bass go round once. |
| 270 | 00:11.25 | **Hard cut on the beat** to her heel, very close. The floor under it is cut open like a drawing of the building. |
| 285 → 315 | 00:11.88 → 00:13.12 | **Down through the floor.** The lens follows the lamp flex through the boards, the joists, a mouse that bolts, the lath and the cracking plaster, and stops dead under the lamp in the room below. The last stamp swings it, and a fist comes up into the light. |
| 330 | 00:13.75 | **Cut on the stamp** to the outside: two floors, her legs at the top of the frame and a picture going up on the wall under them. *Production design by* is put up on a nail of its own. |
| 375 → 405 | 00:15.62 → 00:16.88 | Her heel lands. The picture and the board slip a little further each time. |
| 413 | 00:17.21 | **Smash cut on the crash** to the one window on black. The music stops. |
| 417 → 421 | 00:17.38 → 00:17.54 | **Split screen.** The rooms above and beside her are shoved in from the wings: the bassist stops, she covers her mouth, the man in front of the television wakes. |
| 447 → 459 | 00:18.62 → 00:19.12 | His remote edits the film: the first click shoves the bassist out of the frame and *Edited by* stands where he was; the second drops her out of it the way her picture fell, and the name is set across the gap. |
| 500 → 522 | 00:20.83 → 00:21.75 | The clicks come faster. Every one is another channel, another colour, and throws his room into another slot of the frame. |
| 531 | 00:22.12 | His thumb, very close. The last click collapses the picture to a line. |
| 543 | 00:22.62 | **Picture fills the frame and clears**: the line swells to snow, and the bands of snow resolve into lines of typing on a page seen from straight above. |
| 559 → 612 | 00:23.29 → 00:25.50 | *Written by* is typed on the page, letter by keystroke, by two fingers. The bell, the carriage thrown back, the name. |
| 633 → 645 | 00:26.38 → 00:26.88 | **The page is the wipe.** A hand takes it out of the machine, the frame tears along the platen, and behind it is the same page in the writer's window, from outside. |
| 677 | 00:28.21 | **Snap pull-back** off her window as she slumps, to the whole building. The other lights go out on the beat. |
| 720 → 750 | 00:30 → 00:31.25 | **Three cuts on three beats** as the rooftop sign comes on: one word as large as the frame will take, two words, the whole roof. |
| 760 | 00:31.67 | Dawn is laid in behind it, a strip of paper at a time. |
| 798 | 00:33.25 | The faulty tube stutters, and the lens goes straight at the one window still lit. |
| 810 | 00:33.75 | **Reverse angle, from inside the room looking out**: the last one awake, from behind, with his cup, and the morning in the window. |
| 842 → 855 | 00:35.08 → 00:35.62 | He pulls the cord. The blind comes down and the lamp goes out. |
| 865 → 871 | 00:36.04 → 00:36.29 | **The blind is the wipe.** The slats turn, three at a time, and behind them is the roof from outside, with the sign still on. |
| 877 → 937 | 00:36.54 → 00:39.04 | *Directed by*, switched on in the sky over the sign, and the lens lifts off the roof into the morning. |

### Rebuild it

Everything is written by the scripts in [tools](tools) with the Python SDK. Nothing is drawn by hand in another tool, and none of the output is kept in Git. [tools/setup.sh](tools/setup.sh) runs the scripts in order and checks the result. It needs Python 3.11 or newer with `libnothing` importable (set `PYTHON` to choose the interpreter), `N4_BIN`, and FFmpeg with `libopus`. Run it again after you edit a script. To run the steps yourself:

```sh
python tools/sound.py
python tools/build.py
```

`sound.py` writes the score. `build.py` writes the eight scenes, the timeline, the cover, the grain, the paper under the remote insert and the television snow. It measures the credits with `n4`, so keep `N4_BIN` set. Run them in this order: `build.py` puts the score on the timeline only if the file is there.

## How it works

**The tenants act the credits.** Nobody in the building knows they are in a title sequence. The bassist is the music credit, the neighbour with the picture is production design, the man with the remote is the editor, and the one at the typewriter is the writer. The four rooms are one chain of cause and effect, so the camera always has a reason to go where it goes next.

**No two hand-overs alike.** The film has ten joins between places, and each is a different kind: a crane and push, a hard cut on the beat, a move down through a section of the floor, a smash cut into a split screen, cuts made by the clicks of a remote inside that split, a picture that collapses to a line and clears into a page, a page that is torn away like a wipe, a snap pull-back, three cuts on three beats, a reverse angle from inside a room, and a blind that turns into a wipe. Shots get shorter towards the middle, where the split screen breaks the pattern of one room at a time, and longer again at dawn.

**Shots that leave the facade are scenes of their own.** One camera moves a whole scene, so every shot that is not of the building is drawn in its own scene in film time and laid over the facade in the timeline only while it is on: [the section through the floor](scenes/floor.nothing), [the split screen](scenes/split.nothing), [the page from above](scenes/desk.nothing) and [the room from inside](scenes/inside.nothing). They are written by [tools/shots.py](tools/shots.py). The rooms in the split screen are the same rooms as on the building, drawn again by the same functions; they stay in step because every puppet keys on film frames.

**Puppets, posed on twos.** [tools/rig.py](tools/rig.py) is a small cut-paper puppet system: flat pieces with pivots, arms and legs that reach for a spot, and pieces that trail on a spring, such as a head and the hem of a skirt. [tools/cast.py](tools/cast.py) holds the performances as key poses. Python works out every piece for every frame and writes a new drawing on every second frame, held, the way drawn animation is shot. Fast actions (the falling picture, the thrown page) go on ones.

**Stacked scenes.** [The sky](scenes/sky.nothing) is on V1 and barely answers the camera. [The building](scenes/facade.nothing) is on V2. V3 holds [the roof across the street](scenes/near.nothing), out of focus, while the crane comes down past it, and then each shot that leaves the facade. [The overlay](scenes/overlay.nothing) on V4 holds the opening card, the last credit, the snow, a vignette and the grain over everything.

**Light is cut paper.** The building is plum brick with mouldings a shade lighter, under a navy sky. Every room has its own lamp and its own hard-edged shape of light. Dawn is a stack of paper strips. Nothing fades: lamps, type and the sign stutter once and are on.

**The clock is musical.** The film runs at 96 beats a minute, so a beat is 15 frames and a bar is 60. [tools/common.py](tools/common.py) holds every cue, and most of them are written as distances from the one before, so a shot can be lengthened or shortened without moving the rest by hand. Cuts, stamps and clicks land on beats, and the score reads the same numbers.

### Try a change

Open [tools/common.py](tools/common.py) and find `CUT["foot"] = CUT["bass"] + 60`. Change `60` to `90` and run both scripts again. The bassist's shot is two beats longer, and every cut, credit, click and keystroke after it, and the score, move with it.

## Sound

[The score](sound/score-placeholder.opus) is a placeholder. [tools/sound.py](tools/sound.py) synthesises it from sine waves and noise: a walking bass, and the heel, the crash, the remote, a key for every typed letter, the blind and the sign. The music stops dead on the crash and does not come back until the first click. It keeps the film's clock, so a real track at 96 BPM can replace it on A1 without moving a frame.
