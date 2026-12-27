---
name: How Do We Know How Far Away a Star Is?
slug: film-stellar-parallax
description: A passenger on a night train discovers how astronomers measure the distance to Vega.
tags: [astronomy, parallax, illustration]
framework: Nothing
homepage: null
---

# How Do We Know How Far Away a Star Is?

Close one eye. Hide a star behind your thumb. Switch eyes. How did the star get out?

From a night train window, a passenger follows that little jump all the way to a measurement of the distance to Vega.

[Build the illustrated cut](passenger-04/README.md#from-source) · 2 minutes 51.29 seconds

[Passenger 04C](passenger-04/README.md) follows the passenger from a wink at the window to a close pass by the Sun. Watch her hand turn into a diagram, then look for Vega in the coffee as she lowers her hand. This cut includes the music, train sounds and English captions. The drawings, sound and build instructions are in **passenger-04/**.

## Original cut

[Narrator’s copy](narrator.md) · [Timed production script](narration.md) · 2 minutes 51.63 seconds

The narrator’s copy contains just the words to say. The production script pairs those lines with the drawings, measurements and pauses. In the ruler scene, listen for the five notes as the bracket walks up the page. Give them room before “In this case, about thirty centimetres.”

### How to open or run

The timelines, captions and 23 of the scenes are written by [Python scripts](studio/) and kept out of Git. Build them once after cloning. You need Python 3.11 or newer and Node 24 or newer. From this folder on an Apple silicon Mac, install the released tools and run [setup](tools/setup.sh).

```sh
npm install --prefix .local/nothing libnothing@0.9.10
python3 -m venv .local/python
.local/python/bin/python -m pip install libnothing==0.9.10
export NOTHING_BIN="$PWD/.local/nothing/node_modules/@nothing-sdk/runtime-darwin-arm64/native/nothing"
export PYTHON="$PWD/.local/python/bin/python"
tools/setup.sh
```

Then open the folder in the [native player](https://github.com/gridaco/nothing/tree/main/runtime/hosts/native) with `nothing-player .`. The player is built from the Nothing source. Press play or drag the ruler to a frame below. The arrow keys step through the drawing. Saved edits reload at the current frame. To watch without the player, export an MP4.

```sh
mkdir -p exports
"$NOTHING_BIN" export . --strict --out exports/film.mp4
```

Run setup again after editing `studio/` or a drawing it follows. It replaces direct edits to the generated files. Below, the name of a generated scene links to the script that draws it.

The film plays with music, train sounds and English captions. [Read along](narrator.md) or [add your own recording](sound/README.md#record-your-own-reading) on **A2**. To hide the [captions](studio/subtitles.py), set `CAPTIONS` to `False` in [the cut](studio/cut.py) and run setup. For a quick look without them, add `track V5 off` immediately after the composition line in `composition.timeline`. The next build removes that line.

The [wheels and piano cues](sound/README.md) play on **A1**. Joseph Sardin’s [locomotive recording](sound/README.md#the-locomotive) plays on **A3**. The [sound across the lake](sound/README.md#across-the-lake) comes in on **A4** one second before the cut outside.

Listen for the electronic pulse as the camera moves past the passenger’s shoulder. [Relative Motion](sound/README.md#relative-motion) on **A5** fits three beats between every two pairs of wheel clicks. Add `track A5 off` after the composition line to hear the original mix. Try it at **00:44** as the hand turns into a diagram.

### Check the film

Tested with [Nothing 0.9.10](https://github.com/gridaco/nothing/releases/tag/v0.9.10) on an Apple M2 Pro with Metal, using `@nothing-sdk/runtime-darwin-arm64` 0.9.10, `libnothing` 0.9.10 and Python 3.12.7. The film, excerpt and cover pass `nothing check`. Thirty frames across the film match 0.9.9 pixel for pixel. The captions use Avenir Next on macOS. The logo uses Helvetica Neue Bold. The diagram lettering is drawn by hand.

The closer review of both orbital views with the painted Sun was made on 0.9.9. It covers frames 1826–3321 with captions off and 18 frames with captions on. The 45 solar textures were generated with Node 25.9.0. The [electronic score](sound/score.mjs) was cut with Node 25.9.0 and FFmpeg 9.1 from a Google Lyria 4 take made with Grida CLI 0.16.0 and FX 0.15.0.

After setup, run these commands from the film folder. Each render writes to a new directory.

```sh
"$NOTHING_BIN" check .
"$NOTHING_BIN" inspect .
mkdir -p renders
"$NOTHING_BIN" render . --strict --frames 0,32,55,56,57,60,66,84,116,132,150,199,232,234,241,265,355,420,516,528,530,535,544,548,576,779,979,993,1056,1065,1066,1068,1078,1112,1512,1824,2256,2348,2505,2564,2614,2698,2748,2916,2947,3010,3037,3288,3360,3684,3728,3768,3782,3888,3996,4023,4024,4025,4064,4080,4096,4118 --out renders/film
"$NOTHING_BIN" check across-the-lake
"$NOTHING_BIN" render across-the-lake --strict --frames 0,324,528,636,663,664,665,704,720,736,758 --out renders/lake
"$NOTHING_BIN" check thumbnail.nothing
"$NOTHING_BIN" render thumbnail.nothing --strict --frames 0,32 --out renders/cover
```

### Direct a take with the SDK

The [scripts](studio/) direct the generated scenes. For example, keep the hand on its original path while changing how much weight hangs from the elbow. Preview frames 32, 56 and 535 before saving.

Use the tools from [setup](#how-to-open-or-run), with `NOTHING_BIN` and `PYTHON` still set. Run these commands from this film folder.

```sh
"$PYTHON" -m studio --check
"$PYTHON" -m unittest studio.test_film
mkdir -p renders
"$PYTHON" -m studio --preview renders/joints --frames 32,56,535 --guides --clean
"$PYTHON" -m studio --preview renders/reach --frames 32,56,535 --tuck .45 --drop .55 --roll-forward .68
```

Use `--guides` to see the centre of the shoulder, the bend of the elbow and the wrist while the camera approaches. These are artists’ landmarks on the three sleeve drawings. They follow the wool and appear only in previews. Compare the two lengths on screen, then check the silhouette with the guides off.

The pose controls run from zero to one. Try more `--tuck` to bring the elbow towards her ribs, more `--drop` to lower it or more `--roll-forward` to turn the shoulder into the reach. Omit `--frames` to follow both attempts and the pullback. Previews leave the built film alone.

Keep a take by setting the defaults on [Pose](studio/passenger.py), then running `tools/setup.sh`. This validates the proposed film, excerpt and cover before replacing changed files. Keep the player on the frame you’re adjusting. Use `--check` to find direct edits that a rebuild would replace. The table lists every generated file.

| To direct | Edit | Generated files |
| --- | --- | --- |
| Timing, reach and cuffs | [Beats](studio/beats.py), [passenger](studio/passenger.py), [wool](studio/knit.py) and [projection](studio/camera.py) | `one-row-back`, `art/inside-hand`, `art/shoulder` |
| Seat, glass and reflected gaze | [Reflection](studio/reflection.py) | `seat-back`, `glass`, `in-the-glass` |
| Brush pressure and light holds | [Painted light](studio/light.py) | `art/vega`, `art/ice`, `art/gold`, `art/amber`, `art/airglow`, `art/lamplight` |
| Brush movement and halftone animation | [Sun](studio/solar.py) and [printing screens](art/brushes/solar.mjs) | `art/sun`, `art/corona` |
| Winks, thumbnail landing, five spans and the six-month journey | [Ruler](studio/ruler.py), [orbit](studio/orbit.py), [globe](studio/globe.py) and [starfield](studio/starfield.py) | `switch-eyes`, `lift`, `the-ruler` |
| Annual motion and the half-angle | [Telescope](studio/telescope.py) and [angle](studio/angle.py) | `telescope`, `parallax` |
| The last catch, shoulder settling and tea steam | [Return](studio/return_home.py) | `art/window-passenger`, `this-window`, `over-the-lake`, `one-last-time` |
| Timing, music, reading and English captions | [Cut](studio/cut.py), [narrator’s copy](narrator.md) and [caption breaks](studio/subtitles.py) | Both `composition.timeline` files and `captions` |

All other drawings are direct inputs. Paint the face in [lean.nothing](art/lean.nothing), pose the fingers in [right-hand.nothing](art/right-hand.nothing), and move the perspective cameras in [reach.nothing](art/reach.nothing) or [through-my-eyes.nothing](through-my-eyes.nothing). Run setup after changing the camera or head keys so the cuff and collar follow. The [cover](thumbnail.nothing) uses the same passenger.

For a version with switchable captions, export the picture with V5 hidden and make a timed text file from the same lines. In a player that loads sidecar subtitles, open the MP4 with the SRT beside it. The commands below leave the player's captions on. Use a fresh output name for each take.

```sh
mkdir -p exports
"$PYTHON" -m studio --export exports/vega.mp4 --clean
"$PYTHON" -m studio.subtitles > exports/vega.srt
```

### Follow the film

| Frame | Time | Picture |
| ---: | :--- | :--- |
| 0 | 00:00 | [One row back](studio/passenger.py) · We look over the passenger’s shoulder. The [cover](thumbnail.nothing) starts here. |
| 32 | 00:01.33 | The elbow clears the sill as she steadies her [right hand](art/right-hand.nothing). |
| 48 → 84 | 00:02 → 00:03.50 | At 56 the upper sleeve overlaps the forearm. Follow the thumbnail past her ear at 66. By 84 we see [through her eyes](through-my-eyes.nothing). |
| 120 → 132 | 00:05 → 00:05.50 | Move from the left eye to the right. Vega peeks out on the right. |
| 145 → 176 | 00:06.04 → 00:07.33 | The wrist dips. At 150 a wedge of sky opens between the fingers. |
| 187 → 199 | 00:07.79 → 00:08.29 | Move back to the left eye. Vega appears on the left. |
| 206 → 234 | 00:08.58 → 00:09.75 | Back in the aisle, her elbow folds in against her ribs. At 232 her fingers open and she smiles. |
| 237 → 254 | 00:09.88 → 00:10.58 | She tucks her chin into the collar. Her eyes look up before her head follows. |
| 276 | 00:11.50 | The head turns back to the window as the right shoulder settles. |
| 286 → 355 | 00:11.92 → 00:14.79 | The seat slips away. Find her [reflection in the pane](studio/reflection.py) beside Vega. |
| 420 → 439 | 00:17.50 → 00:18.29 | One eye stays on Vega. Watch the [other eyebrow](art/reflected-passenger.nothing) and the corner of her mouth. |
| 516 → 576 | 00:21.50 → 00:24 | Her shoulder rolls forward. At 528 the elbow follows. At 535 we move in for a second look. |
| 763 → 779 | 00:31.79 → 00:32.46 | Watch the two eyes trade a wink. The hand is 30 cm away. Move back at 835–851. |
| 979 → 993 | 00:40.79 → 00:41.38 | Same trip, bigger shift. The hand is 20 cm away. Move back at 1034–1050. |
| 1056 → 1172 | 00:44 → 00:48.83 | [Follow the nail](studio/ruler.py) as the [eyes](studio/ruler.py) turn overhead. At 1066 the hand passes into the diagram. |
| 1392 → 1512 | 00:58 → 01:03 | Three possible thumbs. One place where both lines meet. |
| 1824 | 01:16 | [The ruler](studio/ruler.py) · Five copies of the eye spacing reach the thumb. |
| 2016 → 2200 | 01:24 → 01:31.67 | Earth passes in front of the Sun at 2132 and reaches the opposite side of its orbit at 2200. |
| 2212 → 2304 | 01:32.17 → 01:36 | The first sightline reaches Vega. The second meets it at 2250. Hold both views. |
| 2304 → 2428 | 01:36 → 01:41.17 | [Through the telescope](studio/telescope.py) · Vega jumps from the blue mark to the gold one at 2362. |
| 2428 → 2698 | 01:41.17 → 01:52.42 | Follow Vega’s drift, then pick out the repeating pattern. |
| 2748 → 2916 | 01:54.50 → 02:01.50 | [Vega’s parallax](studio/angle.py) · Match one radius of the oval to half the angle at Vega. |
| 2930 → 2966 | 02:02.08 → 02:03.58 | [Painted light](#painted-light) · Follow the glint from the centre of Vega to the tip of a ray. |
| 3036 → 3126 | 02:06.50 → 02:10.25 | Listen for the train as the orbit shrinks to 6 cm. A knock lands on the cut to the station at 3072. |
| 3198 → 3288 | 02:13.25 → 02:17 | [Down the line](down-the-line.nothing) · Watch the train cross the viaduct and [read the distance](kilometres.nothing). |
| 3360 | 02:20 | [This window](studio/return_home.py) · Find the passenger and Vega again. |
| 3461 | 02:24.21 | [25 light-years](light-years.nothing) · The drawing gives the distance. The captions tell us when the light left Vega. |
| 3600 → 3768 | 02:30 → 02:37 | [One last time](studio/return_home.py) · Pause at 3670. The thumb crosses the centre of Vega at 3684 and releases it at 3728. |
| 3768 → 3801 | 02:37 → 02:38.38 | [The passenger](studio/return_home.py) settles back. Watch her shoulder drop behind the seat and the steam lift off the cup. |
| 3840 → 3888 | 02:40 → 02:42 | [One lit window](one-window.nothing) · Cut outside. Her window crosses the bridge while Vega stays in place. |
| 3974 → 4023 | 02:45.58 → 02:47.63 | The train slips behind the hill. Vega fades last. The logo starts as soon as the star disappears. |
| 4024 → 4118 | 02:47.67 → 02:51.58 | [Grida logo motion](grida-logo-motion/composition.timeline) · Three compasses draw the symbol. At 4072 it slides left to reveal the name. |

To play the last 31.63 seconds, open the `across-the-lake` folder. The excerpt starts with the last question, cuts outside at frame **480** and plays the logo at **664**.

To review the transition, drag slowly from **1392** (00:58) to **2256** (01:34). At **1512** (01:03), the second sightline leaves one possible thumb. At **1728** (01:12), a copy of the bracket turns. Watch the two pupils as Earth takes their places.

## How it works

The [cut](studio/cut.py) writes the timeline. It sets a 1920 × 1080 canvas at 24 frames per second. The editor takes the project name from the folder. Frames start at zero. The last frame is 4118.

### The window

Follow [Vega](studio/light.py) at (1110, 350) on **V1**. The [landscape](outside.nothing) keeps moving as the train rolls on. During the approach, the [seat back](studio/reflection.py) on **V4** leaves the frame first. The passenger on **V3** and the [near window rim](studio/reflection.py) on **V2** follow.

The [camera over her shoulder](art/reach.nothing) starts 56 cm behind her eyes, off to her right. It moves forward, clears her cheek, then slides left. At 84 the [next camera](through-my-eyes.nothing) takes over at her left eye with the nail in the same place. The timeline’s `in` values keep the drawings on the train’s clock.

At 145–176, the passenger goes after the star. In [the hand](art/right-hand.nothing), the index finger starts to loosen, the thumb bends and the other knuckles follow. Shape keys carry the nail, creases and shadows with the skin. Try changing the `index` weight at frame 150 from `0.71` to `0` and watch the gap between the fingers.

The `aisle` and `right-view` controls change how much of the fingers we see as we move around the hand. In [the close view](studio/passenger.py), the [cuff](art/ribbed-cuff.nothing) turns at the wrist and the heavy sleeve follows the elbow. At rest the thumbnail is centred at (353, 134) in the hand drawing. The diagram uses that resting pose.

Compare frames 32, 232 and 535. One outline runs from her back over the [shoulder and elbow](studio/passenger.py) to the cuff. `reach` folds her arm in as the hand drops. The `wrist-line` keys follow the projected position of the [hand](art/reach.nothing). With `at-the-cuff` set to 1, just the last fold of fabric overlaps the join.

Step from 52 to 62, then from 535 to 550. The shoulder is closer to us than the wrist. As the camera advances, it fills more of the picture. In the sweater drawing, `past-the-elbow` carries the elbow across the frame. `over-the-shoulder` lifts the bend and brings the shoulder towards the collar. The warm edge of the upper sleeve sweeps in front of the shadow on the forearm. Both controls stay at zero in the [wide view](studio/return_home.py).

The [projection](studio/camera.py) samples the wrist through the perspective lens, transforms the result into the sweater drawing and keeps the keys needed for a subpixel join. The [registration tests](studio/test_film.py) check the frames between keys and the thumbnail at the three changes of view.

In [the head drawing](art/lean.nothing), the top of the neck follows the skull and the base stays tucked into the sweater. Skin weights share the motion between those two points. The collar turns while her back rests against the seat.

### A face in the glass

At frame 280, [the pane](studio/reflection.py) on **V2** continues the motion of the window. The camera moves past her ear on **V3** and shifts focus to her reflection. Compare the curl above her part and the two freckles at frames 234 and 355. Both portraits use [one drawing of her ear and gold stud](art/gold-stud.nothing). A fading mask lets the lake show through her sweater. The star stays on **V1**.

The [three-quarter view](art/reflected-passenger.nothing) has its own clock. Subtract 280 from the film frame to find a key in this drawing. The `both-lids` action plays an ordinary blink. The `wink` control closes one eye. At film frame 400, `squint` nearly closes the other one too. By 420 she has it figured out.

Try giving her a confident wink. In `squint`, change the weights at local frames 118 and 120 from `0.935` and `0.95` to `0.15` each. Play film frames 390–440. The other eye stays open, and the very same smile takes on a different meaning.

### A camera between the eyes

Scrub **120–132** slowly. When you close one eye and open the other, you see the two ends of this trip. The film shows the positions in between so you can follow the change. Her grip holds still. A little more of the shaded side of her fingers comes into view.

The [perspective camera](through-my-eyes.nothing) moves 60 mm sideways. Its lens projects a focal length of 1500 pixels on this canvas. A point at depth `d` in millimetres shifts by `1500 × 60 / d` pixels in the opposite direction.

| Distance from the eyes | Shift on screen |
| --- | ---: |
| Thumb at 20 cm | 450 px |
| Thumb at 30 cm | 300 px |
| Glass at 72 cm | 125 px |
| Reflected light at 144 cm | 62.5 px |

Try changing the camera’s `position-x` key at frame 132 from `60` to `30`. The thumb, rim and reflection will each travel half as far. Restore `60` to line up the next catch. To change just her reach, try the `translate-y` key at frame 155 in `thumb-at-the-window`. Raising the value from `369` to `409` deepens the dip.

For the last catch, [the view across the lake](studio/return_home.py) puts the light at (1308, 337), the same place it occupies in the wide shot. The hand pauses just below it.

### Two eyes, then one Earth

**Watch the wink.** [Two eyes](studio/ruler.py) appear on **V4** during the viewer’s turn. At frame 1056 the diagram picks up the very next frame of that drawing. The line between their centres turns through 72° while the eyes stay almost upright. On **V3** the grip and cuff line up with the little drawing at 1066, while the end of the sleeve is still below the frame. The camera now looks down on the first jump.

**Find the ruler.** In [the ruler scene](studio/ruler.py), the eyes settle at (0, −120) and (0, 120) relative to the tilted drawing. The [thumb](art/thumb.nothing) sits at (1200, 0). Each gold span measures 240 units, exactly the spacing between the eyes. That makes five spans of 6 cm, or 30 cm from the midpoint.

**Keep the two viewpoints.** As Earth leaves the first position, a faint copy holds the same view of the Atlantic. Five gold marks divide the half orbit into six months. They are 30° apart in the orbital plane. Perspective makes their spacing on screen uneven. As the camera pulls back, the diagram settles 60 pixels lower above the captions. Adjust `COMPARISON_DROP` in [the ruler](studio/ruler.py) to change the framing of both the diagram and the telescope entrance. The camera settles at frame 2212. Follow the blue line from the first Earth and the gold line from the second. Both reach Vega by frame 2250. The triangle holds for 54 frames.

Watch Vega between frames 2016 and 2212. The star and its [handwritten name](art/vega-name.nothing) travel together. Vega follows a third of the camera’s horizontal pan to suggest depth. The [painted sky](studio/starfield.py) turns around it as the train slips away.

**Pass in front of the Sun.** At frame 2132 the camera is nearly level with the orbit. The [globe](studio/globe.py) projects coastlines and cloud bands onto a circle. The city lights use the same coordinates as the land and come on as that part of Earth turns away from the Sun. The drawing slows Earth’s spin so you can follow the coasts during the six-month trip.

Try changing `MAX_TILT` in [the orbit](studio/orbit.py) from 85° to 68°. At the closest point, the camera looks down into a wider oval and the Sun clears the edge of Earth. In perspective the centre of the oval moves away from the Sun. The gold stroke uses the angle around that shifted centre to keep its tip on Earth.

### The train under the diagram

Look just below the caption at frame 1824, then follow the headlight at 3058. The camera follows the train to the right. The [stone arches](art/viaduct.nothing) pass behind the coaches and in front of their reflection. Try hiding **V5** to see the brushwork in the water.

In [the valley](art/viaduct-valley.nothing), the high pass drifts 94 pixels left while the foothills travel 239. The cypress grove in [night.nothing](night.nothing) moves 482 pixels and the closest bank sweeps past by 2820. The centre of the sky stays dark for the sightlines. At 3034 the first light from the station begins to show above the hills.

### From a moving star to a measurement

Follow the two sightlines into [the telescope](studio/telescope.py). Its rim turns to face us by frame 2340. The blue ring marks the first observation. At frame 2362 Vega shifts to the gold ring, leaving a faint image at the first position. The handwritten [“6 months”](art/six-months.nothing) from the orbit now spans the two observations. Look at the stars around Vega to see which one moved.

At frame 2428 the trail begins at the blue ring. It catches up to the gold position at 2454 and follows Vega through the rest of three years. The trail combines a steady drift with an annual ellipse. The bracket picks out a year. As the drift comes out, the loops lie on top of each other. The path and stars are schematic, and the apparent motion is magnified.

Try setting `SUBTRACT` to `0.75` in [the telescope](studio/telescope.py) and previewing 2564, 2614 and 2698. The three loops still miss one another. Set it back to `1.0` to remove the steady drift completely.

At frame 2712, [the measurement](studio/angle.py) takes over the gold radius. The star and the centre of the oval have the same positions in both scenes. Vega’s apparent path turns edge-on and fades. Earth’s orbit opens out on the left, with the far Earth emerging from behind the Sun. At frame 2856 the two positions are ready for the sightlines. The angle is exaggerated so you can see the gold half next to the centre line. A 6 cm orbit then stays in view across the cut to the station. The writing on the sky gives the distance on that scale.

### One lit window

Watch from frame 3360. The [lake and its three moving banks](art/night-inlet.nothing) sit behind the [carriage](art/night-carriage.nothing). The [passenger](studio/return_home.py) sits between the glass and the [near seats](art/near-upholstery.nothing). Two saved NCF performances give the opening head and sweater a quieter movement here. `nightfall` softens the lamp on her hair and darkens the wool. When she looks up, the loose lock of hair follows a few frames later.

Vega stays at (1308, 337) as the hand comes up. The cut back at 3768 picks up [the same window](studio/return_home.py) at local frame 408. The glass, lights and trees have kept moving on their own clocks.

At 3840 we cut [across the lake](one-window.nothing) with Vega still in the same place. At 3888, find the brightest window in the second carriage from the left. Follow its reflection under the arches until the hill hides the train at 3974. The painted sky suggests the Milky Way. The stars are arranged for the shot.

The final row `[4024,4119) V1 grida-logo-motion` plays a [nested composition](grida-logo-motion/composition.timeline). Nothing opens the folder’s own timeline and renders its symbol and lettering together. Both cuts use the same 95 silent frames. Edit [the scenes](grida-logo-motion/scenes/) to change both endings.

The folder adapts the three active scenes from [Grida Logo Motion](https://github.com/gridaco/examples/tree/50691a0504dc4f93ed650ad7814bdf6afa19b560/film-grida-logo-motion) for this film. Both layers scale to 48% around the centre of the frame. The animation keeps the original timing at 24 fps. The lettering starts at frame 48 of the logo. Slightly heavier strokes keep the compasses visible at the smaller size. Checked on Nothing 0.9.10.

The [closing excerpt](studio/cut.py) shares the drawings, captions and four audio tracks. It starts at frame 3360 of the full film. Subtract 3360 from a film frame to find the same moment in the excerpt.

## Where the numbers come from

The [ESA parallax guide](https://www.esa.int/Science_Exploration/Space_Science/Gaia/How_does_Gaia_study_the_Milky_Way) explains why astronomers use many observations to distinguish the annual apparent motion from a star’s own drift. The two views illustrate the geometry after that separation.

[Vega's Hipparcos measurement](https://iopscience.iop.org/article/10.3847/1538-3881/abdec8/pdf#page=2) gives a parallax of 130.23 milliarcseconds. That is [half the widest apparent shift](https://home.ifa.hawaii.edu/users/barnes/ast110_06/hfts.html) from parallax alone. The film rounds it to 0.13 arcseconds. Distance in parsecs is the reciprocal of parallax in arcseconds, so 1 / 0.13023 gives 7.68 parsecs, about 25 light-years.

The orbit spans about [299 million kilometres](https://ssd.jpl.nasa.gov/astro_par.html). Vega is about 792,000 orbit diameters away. On a drawing with a 6 cm orbit, that puts Vega 47.5 km down the tracks, about 48 km. The script rounds that to “nearly fifty”.

## Artwork

The passenger is painted with NCF paths and tapered brush marks. The folded fingers share one painted shape. Each finger changes its own part of the outline. The hand has a solid silhouette so even the brightest part of Vega can disappear behind it. The [valley](art/valley.nothing) uses broad washes.

In [Marlies van der Wel’s *Charlotte’s Daydream*](https://vimeo.com/379228419#t=21s), watching from behind gives way to a brief view of the face as the light changes. That rhythm informed the return to the aisle. The hand around a glint in [Ordinary Folk’s *Minima: Manifesto*](https://www.ordinaryfolk.co/project/minima-manifesto) at 01:19 informed the spacing of the fingers. The [train window in *Only Yesterday*](https://www.ghibli.jp/gallery/omoide021.jpg) and [profile drawings in *The Tale of the Princess Kaguya*](https://www.ghibli.jp/works/kaguyahime/) were acting references.

Hand studies by [Moa810](https://hatoking.com/) and [Miyuli](https://www.miyuliart.com/) informed the finger shapes. The [WebXR generic hand](https://github.com/immersive-web/webxr-input-profiles/tree/main/packages/assets/profiles/generic-hand) served as a posing model to check the reach and the views from the aisle and both eyes. The model stays outside the film.

Five earlier studies used OpenAI image generation. Three illustrated poses were traced for the first version of the opening. The passenger, arm and camera move have since been rebuilt around the same sightline to Vega. The other studies informed the colours and composition of the carriage and the low horizon beneath the diagrams. In [the viaduct scene](night.nothing), frames 1056–3071, the sky, hills, train, bridge, reflections and trees are editable NCF drawings.

The illustrations were drawn for this film using those references. The closing animation traces [Grida’s symbol](https://grida.co/brand) ([symbol license](grida-logo-motion/LICENSE-symbol)). Four reusable brush tips, five solar prints and two sets of animated brush tips supply the raster detail.

### Painted light

Play frames 2890–2985 at normal speed. [Vega](studio/light.py) brightens from the centre, then a few dry marks catch the light. A longer ray fades last. Step through frames 2947–2952 to see the change. The paths stay fixed. Each exposure changes how much of the paint comes through.

In [Ordinary Folk’s *Minima: Manifesto*](https://www.ordinaryfolk.co/project/minima-manifesto), watch the star near 00:42 and the rim of the disc near 01:24. The 30 fps film often holds a pose there for three frames. Here, at 24 fps, a run of two, three, two, three and two frames gives the same ten changes per second. Longer holds leave quiet moments between glints.

Both orbital views share [one painted Sun](studio/solar.py). Watch the rim while the camera holds still at frames 2250–2303. The curves stay in place as the pigment catches and lifts along each stroke. The [corona](studio/solar.py) has twenty drawings over two seconds. The Sun places the same drawing twice. A blurred copy with Screen blending casts light under the sharp marks, so the glow follows the wettest paint.

The [texture generator](art/brushes/solar.mjs) makes four impressions of the disc, one halftone wash and twenty variations of each brush. The loaded brush lays down broad paint. The rake leaves gaps between bristles. A moving noise field bends the tufts and varies how much pigment they leave behind. The generator samples the field around a circle to close the loop. Nothing 0.9.10 reads a fixed file per brush, so each drawing selects its own pair of brush types at different phases along the rim. [The upstream proposal](https://github.com/gridaco/nothing/issues/214) describes how to author displacement directly.

Change `tufts` or `deposit` and run `node art/brushes/solar.mjs` from the film folder to rebuild all 45 PNGs. To change the curves or their phase offsets, edit [`corona`](studio/solar.py) and run `tools/setup.sh`.

Look for [gold](studio/light.py) on the thumbnail at 1099 and at each step of the ruler, [cool blue](studio/light.py) in the telescope at 2452 and [amber](studio/light.py) on the platform at 3072. The station lamps start at different points in the same loop. Change one lamp’s `source-start` by half a second in [the station scene](down-the-line.nothing) to offset it by 12 film frames.

The [reflection in the glass](studio/light.py) follows the carriage. The windows on the [far shore](art/valley.nothing) move with the hills and disappear behind the trees. In the [last view inside the carriage](studio/return_home.py), watch the pool of light below the shade and its faint reflection on the pane.

The four original [brush tips](art/brushes/) ship with the film. To inspect how the bristles break up, see [make.mjs](art/brushes/make.mjs). To rebuild them, run `node art/brushes/make.mjs` with Node 22 or later (tested with 25.9.0). Nothing uses the PNGs directly. See the [brush specification](https://github.com/gridaco/nothing/blob/f76999a960759c9d471033d07f4ffa3513499914/ncf/spec/brush-strokes.md), [Koi Pond](https://github.com/gridaco/nothing/tree/v0.9.10/runtime/examples/koi-pond) and [Offbeat](https://github.com/gridaco/nothing/tree/v0.9.10/runtime/examples/offbeat) for related techniques.
