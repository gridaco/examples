---
name: Tom Tom
slug: film-tom-tom
description: A mouse follows the sound of jazz through New York at night in this cut-paper title sequence.
tags: [title-sequence, night, character-animation, typography]
framework: Nothing
homepage: null
---

# Tom Tom

Two eyes open in the dark. A mouse follows the sound of a jazz band from the roof of a yellow cab to the keys of a piano. A discarded page sends him racing across the wire to a rooftop billboard, where **TOM TOM** lights up one word at a time.

[Mouse studies](mouse.md) · [Paint sheets](materials/README.md) · 1 minute 8.63 seconds

This is the title sequence for an imaginary film, cut to one uninterrupted take of *City Heat*. The names on the van, drum, typewriter page and clock are placeholders.

## How to open or run

The scenes, timeline, cover and paper texture are written by [Python scripts](tools/) and kept out of Git. Build them once after cloning. You need Python 3.11 or newer and Node 24 or newer. From this folder on an Apple silicon Mac, install the released tools and run [setup](tools/setup.sh). It uses Futura, Didot and Courier New from macOS. The other [fonts](fonts/) are bundled.

```sh
npm install --prefix .local/nothing libnothing@0.9.10
python3 -m venv .local/python
.local/python/bin/python -m pip install libnothing==0.9.10 numpy==1.26.4 pillow==10.4.0 fonttools==4.59.1
export NOTHING_BIN="$PWD/.local/nothing/node_modules/@nothing-sdk/runtime-darwin-arm64/native/nothing"
export PYTHON="$PWD/.local/python/bin/python"
tools/setup.sh
```

Then open the folder in the [native player](https://github.com/gridaco/nothing/tree/main/runtime/hosts/native) with `nothing-player .`. The player is built from the Nothing source. The timeline carries a marker at every shot. To watch without the player, export an MP4.

```sh
mkdir -p exports
"$NOTHING_BIN" export . --strict --out exports/tom-tom.mp4
```

### Check the film

Tested with [Nothing 0.9.10](https://github.com/gridaco/nothing/releases/tag/v0.9.10) on an Apple M2 Pro with Metal, using `@nothing-sdk/runtime-darwin-arm64` 0.9.10, `libnothing` 0.9.10, Python 3.12.7, NumPy 1.26.4, Pillow 10.4.0 and fontTools 4.59.1. The full export of 1,647 frames at 1920 × 1080 and 24 frames per second produced no diagnostics.

```sh
"$NOTHING_BIN" check .
mkdir -p renders
"$NOTHING_BIN" render . --strict --frames 20,57,164,229,340,411,412,435,530,606,690,760,816,1050,1118,1181,1279,1364,1389,1425,1484,1540,1583 --out renders/film
```

### Work on one shot

Give the first frame and the exclusive end to build a short project in a new folder. The excerpt keeps its part of the score. Its frames start at zero and the drawing filenames keep the film’s frame numbers.

```sh
"$PYTHON" -B tools/build.py --out renders/ride --span 320 447
"$NOTHING_BIN" export --strict renders/ride --out renders/ride.mp4
```

Each frame on V1 is an independent `.nothing` drawing. To correct one frame, edit its drawing in the built project. To keep a change, edit the script and run `tools/setup.sh` again. The next build replaces everything in `scenes/`.

| To direct | Edit | Span |
| --- | --- | --- |
| The first look and the launch | [lookout.py](tools/lookout.py), [listening.py](tools/listening.py) | `0 154` |
| Steps along the street sign | `CONTACTS` in [avenue.py](tools/avenue.py) | `154 240` |
| The headlamp becoming the drum, and the music credit | [footlights.py](tools/footlights.py), [kick.py](tools/kick.py), `signature` in [blue_room.py](tools/blue_room.py) | `362 482` |
| The trumpet and the sax solo | `LEAD` and `BREATH` in [continuous.py](tools/continuous.py), `ACTION` in [tenor.py](tools/tenor.py) | `519 685` |
| The dancer’s turn | `LIGHT` and `TURN` in [continuous.py](tools/continuous.py), [spotlight.py](tools/spotlight.py) | `706 785` |
| Heels and mouse on the keys | `STEPS` and `DODGE` in [ivories.py](tools/ivories.py) | `785 890` |
| Typing and carriage returns | `ROLE` and `WRITERS` in [carriage.py](tools/carriage.py), `SHAPES` in [typing_hands.py](tools/typing_hands.py) | `1010 1166` |
| The run around the wire | [orbit.py](tools/orbit.py), [rat_motion.py](tools/rat_motion.py) | `1204 1352` |
| The billboard, the skid and the turn | `billing` and `FLICKER` in [marquee.py](tools/marquee.py), `BRAKE` and `PLANT` in [last_dash.py](tools/last_dash.py) | `1344 1456` |
| The split screen and the last credit | `PLUCKS`, `RUN`, `PHRASE` and `EXITS` in [crescendo.py](tools/crescendo.py), `REGISTER` in [curtain.py](tools/curtain.py) | `1456 1647` |

Some drawings keep the clock they were animated on. Add 23 to the frames in [ivories.py](tools/ivories.py) to find them in the film. Subtract 503 from the film’s frame for the wire and [last_dash.py](tools/last_dash.py), and 1043 for [crescendo.py](tools/crescendo.py) and [curtain.py](tools/curtain.py).

## Follow the film

| Frames | Time | Picture |
| ---: | :--- | :--- |
| 0–153 | 00:00.00 | The eyes dart. The mouse turns towards the city and listens at 45–57. He drops to all fours, runs at 67 and springs from the edge at 131. Behind him the sign reads **Grida Studios presents**. |
| 154–411 | 00:06.42 | He lands on the [street sign](tools/avenue.py) and the letters of UNIVERSE turn upright below A FILM BY. He pushes off at 204 and catches the cab at 229. His [paws](tools/cab_mount.py) grip the roof sign. The camera trails the lane change by eight frames and moves in until the [headlamp](tools/footlights.py) matches the drum. |
| 412–518 | 00:17.17 | The beater touches the drum at 422 and the [music credit](tools/blue_room.py) appears. The [camera](tools/kick.py) rises past the cymbal to the band. |
| 519–575 | 00:21.62 | The mouse stops. Cut to the [trumpet](tools/horns.py), then back to the listening mouse. |
| 576–615 | 00:24.00 | In [close-up](tools/tenor.py), the saxophonist takes a breath in the break, picks up at 594 and bends down on 606. |
| 616–705 | 00:25.67 | The wide shot follows the reply down to the bass. The mouse plants his feet at 681, flinches at the stamp and slips under the raised shoe. |
| 706–784 | 00:29.42 | The [lamp](tools/pendant.py) catches the [dancer](tools/solo.py). Her turn follows the brass passage into the drum fill. |
| 785–1025 | 00:32.71 | Her heel meets the [keys](tools/ivories.py) at 800, 812, 825 and 838. The mouse stops on 816 and slips under the arch on 834. He jumps at 974 and lands at 988. |
| 1026–1141 | 00:42.75 | WRITTEN BY appears behind the running mouse from 1039. The [writer’s hands](tools/typing_hands.py) type IAN DARBY from 1060, return the carriage and type NADIA BRANDT from 1090 to 1118. The thumb closes over the page. |
| 1142–1203 | 00:47.58 | The [discarded paper](tools/garret.py) clips the mouse’s ear at 1181 and bounces into the basket at 1191. He leaps from the sill at 1194. |
| 1204–1361 | 00:50.17 | The camera circles the [wire](tools/orbit.py). He clears the post against the moon at 1279 and lands at 1287. |
| 1362–1407 | 00:56.75 | The first TOM on the [marquee](tools/marquee.py) lights up at 1364 and the second at 1389. He skids at 1403 and stops under the final M at 1407. |
| 1408–1455 | 00:58.67 | The camera pulls back with his turn. *In a New York Minute* lights up from 1411 through 1416. The two TOMs blink in turn and settle at 1425. He takes a step at 1435 and spots the dog at 1449. |
| 1456–1510 | 01:00.67 | The [terrier](tools/terrier.py) sends him back the other way. The clock drops in and the bassist slides across, already playing. The mouse lands on the clock at 1484. |
| 1511–1549 | 01:02.96 | The lower left [row](tools/crescendo.py) rises. The pianist lands the first note at 1514. The trumpet opens the upper right row on the accent at 1533. The mouse leaps at 1538. |
| 1550–1577 | 01:04.58 | The TV changes colour on the clicks at 1550, 1556, 1561 and 1565. From 1557 the five panels leave three frames apart. The clock drops last. |
| 1578–1646 | 01:05.75 | The mouse dangles from the final E of **Directed by Universe**. He [stretches](tools/last_grip.py) on the last chord at 1583, pulls himself up at 1593 and drops after 1605. The credit fades at 1621. |

## How it works

**The headlamp becomes the drum.** The far lamp glints first. As the cab turns, the reflection on the near lamp climbs onto the rim. Compare 411 and 412. The [cab camera](tools/avenue.py) finishes square to the glass. The [stage camera](tools/kick.py) starts on the axis of the barrel, at a distance chosen to project the drum skin at the same 512-pixel radius. Nothing screens a [diffraction plate](materials/flare.png) over the scene and keeps its long ray horizontal. Only the spill from the lamp and the edge of the exposure mask are blurred.

**Paint travels with the drawing.** [Two gouache sheets](materials/README.md) hold eight colours. [pigment.py](tools/pigment.py) selects a rectangle of paint and places its corners on the drawing. Nothing draws each patch through a mask. In [the taxi](tools/taxi.py), the hood follows the body and the reflection crosses the glass. The ivory on each piano key moves with that lever. V2 holds only a faint paper texture and the opening fade.

**One lens for the street.** [The lens](tools/taxi.py) projects three directions onto the drawing. The street, shopfronts, windscreens and wheels all share that projection, and the van’s lettering turns with its body. Change the elevation in `camera()` in [avenue.py](tools/avenue.py) to see the tops of the vehicles widen while the windows get shorter.

**Signs at both ends.** The [lookout](tools/lookout.py) and the [marquee](tools/marquee.py) bookend the run. The [lettering](tools/lettering.py) outlines Limelight and Josefin Sans once, then masks a different strip of paint inside each capital. The brush marks stay attached as the camera pulls back. Adjust `height`, `tracking` and `gap` in `billing` to change the title.

**A mouse with a head of his own.** The [drawing code](tools/mouse_angles.py) turns the head separately from the body. The head turns before the body, and the eyes before the head. The [mouse studies](mouse.md) show him from every side.

**One drawing at a time.** Each cel is a separate scene on the timeline. On this machine, stacking the complete TV shot in one scene passed `check` but lost the Metal device on export. Separate cels avoid that and can be replaced one by one.

**Try changing the paper edge.** In [cutouts.py](tools/cutouts.py), change the divisor in `(f//4) % 3` in `edge()` from 4 to 8. The same three tracings now alternate half as often. The corners of each cut stay fixed where objects meet.

## Sound

[City Heat](music/city-heat-continuous.opus) is one instrumental take generated with Lyria 4. The film plays it on A1 from the first sample at its original speed, with no music edits or added effects. The recording lasts 68.616 seconds and the 1,647 frames round it up to the next frame. The last 432 samples of each channel are silent. The closing chord lands on frame 1583.

[continuous.py](tools/continuous.py) fits the picture to this take. It gives the trumpet the ascending reply, lets the saxophonist breathe in the break and tightens the typing to keep every keystroke on its accent. To cut the picture to another performance, start there and with `SHOTS` in [build.py](tools/build.py), which lists every shot and its first frame.

## Lettering and paint

| Material | Where it appears | License |
| --- | --- | --- |
| [Limelight](https://fonts.google.com/specimen/Limelight) | TOM TOM, the street sign and the director’s name | [SIL Open Font License](fonts/limelight/OFL.txt) |
| [Josefin Sans](https://fonts.google.com/specimen/Josefin+Sans) | Small capitals | [SIL Open Font License](fonts/josefinsans/OFL.txt) |
| [Yellowtail](https://fonts.google.com/specimen/Yellowtail) | *In a New York Minute* | [Apache 2.0](fonts/yellowtail/LICENSE.txt) |
| [Special Elite](https://fonts.google.com/specimen/Special+Elite) | The typewriter page | [Apache 2.0](fonts/specialelite/LICENSE.txt) |
| [Gouache sheets](materials/README.md) | Every painted surface | Generated for this film. [Prompts](materials/prompts.txt) |
