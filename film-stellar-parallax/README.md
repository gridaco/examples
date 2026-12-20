---
name: How Do We Know How Far Away a Star Is?
slug: film-stellar-parallax
description: A passenger on a night train discovers how astronomers measure the distance to Vega.
tags: [astronomy, parallax, illustration]
framework: N4
homepage: null
---

# How Do We Know How Far Away a Star Is?

Close one eye. Hide a star behind your thumb. Switch eyes. How did the star get out?

From a night train window, a passenger follows that little jump all the way to a measurement of the distance to Vega.

[Narrator’s copy](narrator.md) · [Timed production script](narration.md) · 2 minutes 48 seconds

The narrator’s copy contains just the words to say. The production script pairs those lines with the drawings, measurements and pauses. In the ruler scene, listen for the five notes as the bracket walks up the page. Give them room before “In this case, about thirty centimetres.”

## How to open or run

Open this folder in the [native player](https://github.com/gridaco/nothing/tree/main/runtime) with `nothing-player .` or `n4-player .` on N4. Press play or drag the ruler to a frame below. The arrow keys step through the drawing. Saved edits reload at the current frame.

The film plays with music, train sounds and English captions. There’s no recorded voice. [Read along](narrator.md) or [add your own recording](sound/README.md#record-your-own-reading) on **A2**. To hide the [captions](captions.nothing), add `track V5 off` immediately after the composition line in [composition.timeline](composition.timeline).

To keep that choice across rebuilds, change `CAPTIONS` in [the SDK edit](studio/cut.py).

The [wheels and score](sound/README.md) play on **A1**. Joseph Sardin’s [locomotive recording](sound/README.md#the-locomotive) plays on **A3**. The [sound across the lake](sound/README.md#across-the-lake) comes in on **A4** one second before the cut outside.

### Check the film

Tested with the [published N4 0.9.9 runtime](https://www.npmjs.com/package/@nothing-sdk/n4/v/0.9.9) and the local Nothing build below on Apple silicon with Metal. The review covers 55 film frames, four excerpt frames and two cover frames. At 2505 the two builds differed in 72 pixels by at most two levels per colour channel. The other 60 pairs matched exactly. The captions and closing credit use Avenir Next on macOS. The diagram lettering is drawn by hand.

With the runtime’s `n4` executable on your `PATH`, run these commands from the film folder. Each render writes to a new directory. With the local build, replace `n4` with `"$NOTHING_BIN"`.

```sh
n4 check .
n4 inspect .
mkdir -p renders
n4 render . --strict --frames 0,32,55,56,57,60,66,84,116,132,150,199,232,234,241,265,355,420,516,528,530,535,544,548,576,779,979,993,1056,1065,1066,1068,1078,1112,1512,1824,2256,2348,2505,2564,2614,2698,2748,2916,2947,3010,3037,3288,3360,3684,3728,3768,3782,3888,3996 --out renders/film
n4 check across-the-lake
n4 render across-the-lake --strict --frames 0,324,528,636 --out renders/lake
n4 check thumbnail.nothing
n4 render thumbnail.nothing --strict --frames 0,32 --out renders/cover
```

### Direct a take with the SDK

The player opens the saved scenes directly. Python is for directing a new take. For example, keep the hand on its original path while changing how much weight hangs from the elbow. Preview frames 32, 56 and 535 before saving.

The authoring setup uses Python 3.13.2, the [libnothing Python authoring preview](https://github.com/gridaco/nothing/tree/e1974e376e019d066ee4bc989f7b1141d4573ae2/sdk/python) `0.9.10.dev35` and the [native CLI](https://github.com/gridaco/nothing/tree/e1974e376e019d066ee4bc989f7b1141d4573ae2/runtime) from the same Nothing checkout. The SDK requires Python 3.11 or newer. Set `NOTHING_ROOT` to that checkout and select the matching executable. Run these commands from this film folder.

```sh
export PYTHONPATH="$NOTHING_ROOT/sdk/python/src"
export NOTHING_BIN="$NOTHING_ROOT/runtime/target/release/nothing"
python3 -m studio --check
python3 -m unittest studio.test_film
mkdir -p renders
python3 -m studio --preview renders/joints --frames 32,56,535 --guides --clean
python3 -m studio --preview renders/reach --frames 32,56,535 --tuck .45 --drop .55 --roll-forward .68
```

Use `--guides` to see the centre of the shoulder, the bend of the elbow and the wrist while the camera approaches. These are artists’ landmarks on the three sleeve drawings. They follow the wool and appear only in previews. Compare the two lengths on screen, then check the silhouette with the guides off.

The pose controls run from zero to one. Try more `--tuck` to bring the elbow towards her ribs, more `--drop` to lower it or more `--roll-forward` to turn the shoulder into the reach. Omit `--frames` to follow both attempts and the pullback. Previews leave the open film alone.

Keep a take by setting the defaults on [Pose](studio/passenger.py), then running `python3 -m studio --write`. This validates the proposed film, excerpt and cover before replacing changed files. Keep the player on the frame you’re adjusting. Use `--check` to find edits that differ from the SDK before rebuilding. A rebuild replaces direct edits to the outputs in the table.

| To direct | Edit | Saved outputs |
| --- | --- | --- |
| Timing, reach and cuffs | [Beats](studio/beats.py), [passenger](studio/passenger.py), [wool](studio/knit.py) and [projection](studio/camera.py) | `one-row-back`, `art/inside-hand`, `art/shoulder` |
| Seat, glass and reflected gaze | [Reflection](studio/reflection.py) | `seat-back`, `glass`, `in-the-glass` |
| Brush pressure and light holds | [Painted light](studio/light.py) | `art/vega`, `art/ice`, `art/gold`, `art/amber`, `art/sun`, `art/airglow`, `art/lamplight` |
| Winks, thumbnail landing and five spans | [Ruler](studio/ruler.py) | `switch-eyes`, `lift`, `the-ruler` |
| Annual motion and the half-angle | [Telescope](studio/telescope.py) and [angle](studio/angle.py) | `telescope`, `parallax` |
| The last catch, shoulder settling and tea steam | [Return](studio/return_home.py) | `art/window-passenger`, `this-window`, `over-the-lake`, `one-last-time` |
| Timing, music, reading and English captions | [Cut](studio/cut.py), [narrator’s copy](narrator.md) and [caption breaks](studio/subtitles.py) | Both `composition.timeline` files and `captions` |

All other drawings are direct inputs. Paint the face in [lean.nothing](art/lean.nothing), pose the fingers in [right-hand.nothing](art/right-hand.nothing), and move the perspective cameras in [reach.nothing](art/reach.nothing) or [through-my-eyes.nothing](through-my-eyes.nothing). Rebuild after changing the camera or head keys so the cuff and collar follow. The [cover](thumbnail.nothing) uses the same passenger.

For a version with switchable captions, export the picture with V5 hidden and make a timed text file from the same lines. In a player that loads sidecar subtitles, open the MP4 with the SRT beside it. The commands below leave the player's captions on. Use a fresh output name for each take.

```sh
mkdir -p exports
python3 -m studio --export exports/vega.mp4 --clean
python3 -m studio.subtitles > exports/vega.srt
```

### Follow the film

| Frame | Time | Picture |
| ---: | :--- | :--- |
| 0 | 00:00 | [One row back](one-row-back.nothing) · We look over the passenger’s shoulder. The [cover](thumbnail.nothing) starts here. |
| 32 | 00:01.33 | The elbow clears the sill as she steadies her [right hand](art/right-hand.nothing). |
| 48 → 84 | 00:02 → 00:03.50 | At 56 the upper sleeve overlaps the forearm. Follow the thumbnail past her ear at 66. By 84 we see [through her eyes](through-my-eyes.nothing). |
| 120 → 132 | 00:05 → 00:05.50 | Move from the left eye to the right. Vega peeks out on the right. |
| 145 → 176 | 00:06.04 → 00:07.33 | The wrist dips. At 150 a wedge of sky opens between the fingers. |
| 187 → 199 | 00:07.79 → 00:08.29 | Move back to the left eye. Vega appears on the left. |
| 206 → 234 | 00:08.58 → 00:09.75 | Back in the aisle, her elbow folds in against her ribs. At 232 her fingers open and she smiles. |
| 237 → 254 | 00:09.88 → 00:10.58 | She tucks her chin into the collar. Her eyes look up before her head follows. |
| 276 | 00:11.50 | The head turns back to the window as the right shoulder settles. |
| 286 → 355 | 00:11.92 → 00:14.79 | The seat slips away. Find her [reflection in the pane](in-the-glass.nothing) beside Vega. |
| 420 → 439 | 00:17.50 → 00:18.29 | One eye stays on Vega. Watch the [other eyebrow](art/reflected-passenger.nothing) and the corner of her mouth. |
| 516 → 576 | 00:21.50 → 00:24 | Her shoulder rolls forward. At 528 the elbow follows. At 535 we move in for a second look. |
| 763 → 779 | 00:31.79 → 00:32.46 | Watch the two eyes trade a wink. The hand is 30 cm away. Move back at 835–851. |
| 979 → 993 | 00:40.79 → 00:41.38 | Same trip, bigger shift. The hand is 20 cm away. Move back at 1034–1050. |
| 1056 → 1172 | 00:44 → 00:48.83 | [Follow the nail](lift.nothing) as the [eyes](switch-eyes.nothing) turn overhead. At 1066 the hand passes into the diagram. |
| 1392 → 1512 | 00:58 → 01:03 | Three possible thumbs. One place where both lines meet. |
| 1824 | 01:16 | [The ruler](the-ruler.nothing) · Five copies of the eye spacing reach the thumb. |
| 2256 | 01:34 | Two places in Earth's orbit take the place of two eyes. |
| 2304 → 2698 | 01:36 → 01:52.42 | [Through the telescope](telescope.nothing) · Follow Vega’s drift, then pick out the repeating pattern. |
| 2748 → 2916 | 01:54.50 → 02:01.50 | [Vega’s parallax](parallax.nothing) · Match one radius of the oval to half the angle at Vega. |
| 2930 → 2966 | 02:02.08 → 02:03.58 | [Painted light](#painted-light) · Follow the glint from the centre of Vega to the tip of a ray. |
| 3036 → 3126 | 02:06.50 → 02:10.25 | Listen for the train as the orbit shrinks to 6 cm. A knock lands on the cut to the station at 3072. |
| 3198 → 3288 | 02:13.25 → 02:17 | [Down the line](down-the-line.nothing) · Watch the train cross the viaduct and [read the distance](kilometres.nothing). |
| 3360 | 02:20 | [This window](this-window.nothing) · Find the passenger and Vega again. |
| 3461 | 02:24.21 | [25 light-years](light-years.nothing) · The drawing gives the distance. The captions tell us when the light left Vega. |
| 3600 → 3768 | 02:30 → 02:37 | [One last time](one-last-time.nothing) · Pause at 3670. The thumb crosses the centre of Vega at 3684 and releases it at 3728. |
| 3768 → 3801 | 02:37 → 02:38.38 | [The passenger](art/window-passenger.nothing) settles back. Watch her shoulder drop behind the seat and the steam lift off the cup. |
| 3840 → 3888 | 02:40 → 02:42 | [One lit window](one-window.nothing) · Cut outside. Her window crosses the bridge while Vega stays in place. |
| 3960 → 4023 | 02:45 → 02:47.63 | [Made with Grida](made-with-grida.nothing) · The credit fades in on the right hillside as the last carriage slips out of view. It fades out with Vega, leaving eight frames of black. |

To play just the last 28 seconds, open [across-the-lake](across-the-lake/composition.timeline). The excerpt starts with the last question and cuts outside at its frame **480**.

To review the transition, drag slowly from **1392** (00:58) to **2256** (01:34). At **1512** (01:03), the second sightline leaves one possible thumb. At **1728** (01:12), a copy of the bracket turns. Watch the two pupils as Earth takes their places.

## How it works

The [timeline](composition.timeline) sets a 1920 × 1080 canvas at 24 frames per second. The editor takes the project name from the folder. Frames start at zero. The last frame is 4031.

### The window

Follow [Vega](art/vega.nothing) at (1110, 350) on **V1**. The [landscape](outside.nothing) keeps moving as the train rolls on. During the approach, the [seat back](seat-back.nothing) on **V4** leaves the frame first. The passenger on **V3** and the [near window rim](glass.nothing) on **V2** follow.

The [camera over her shoulder](art/reach.nothing) starts 56 cm behind her eyes, off to her right. It moves forward, clears her cheek, then slides left. At 84 the [next camera](through-my-eyes.nothing) takes over at her left eye with the nail in the same place. The timeline’s `in` values keep the drawings on the train’s clock.

At 145–176, the passenger goes after the star. In [the hand](art/right-hand.nothing), the index finger starts to loosen, the thumb bends and the other knuckles follow. Shape keys carry the nail, creases and shadows with the skin. Try changing the `index` weight at frame 150 from `0.71` to `0` and watch the gap between the fingers.

The `aisle` and `right-view` controls change how much of the fingers we see as we move around the hand. In [the close view](art/inside-hand.nothing), the [cuff](art/ribbed-cuff.nothing) turns at the wrist and the heavy sleeve follows the elbow. At rest the thumbnail is centred at (353, 134) in the hand drawing. The diagram uses that resting pose.

Compare frames 32, 232 and 535. One outline runs from her back over the [shoulder and elbow](art/shoulder.nothing) to the cuff. `reach` folds her arm in as the hand drops. The `wrist-line` keys follow the projected position of the [hand](art/reach.nothing). With `at-the-cuff` set to 1, just the last fold of fabric overlaps the join.

Step from 52 to 62, then from 535 to 550. The shoulder is closer to us than the wrist. As the camera advances, it fills more of the picture. In the sweater drawing, `past-the-elbow` carries the elbow across the frame. `over-the-shoulder` lifts the bend and brings the shoulder towards the collar. The warm edge of the upper sleeve sweeps in front of the shadow on the forearm. Both controls stay at zero in the [wide view](art/window-passenger.nothing).

The [projection](studio/camera.py) samples the wrist through the perspective lens, transforms the result into the sweater drawing and keeps the keys needed for a subpixel join. The [registration tests](studio/test_film.py) check the frames between keys and the thumbnail at the three changes of view.

In [the head drawing](art/lean.nothing), the top of the neck follows the skull and the base stays tucked into the sweater. Skin weights share the motion between those two points. The collar turns while her back rests against the seat.

### A face in the glass

At frame 280, [the pane](in-the-glass.nothing) on **V2** continues the motion of the window. The camera moves past her ear on **V3** and shifts focus to her reflection. Compare the curl above her part and the two freckles at frames 234 and 355. Both portraits use [one drawing of her ear and gold stud](art/gold-stud.nothing). A fading mask lets the lake show through her sweater. The star stays on **V1**.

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

For the last catch, [the view across the lake](over-the-lake.nothing) puts the light at (1308, 337), the same place it occupies in the wide shot. The hand pauses just below it.

### Two eyes, then one Earth

**Watch the wink.** [Two eyes](switch-eyes.nothing) appear on **V4** during the viewer’s turn. At frame 1056 the diagram picks up the very next frame of that drawing. The line between their centres turns through 72° while the eyes stay almost upright. On **V3** the grip and cuff line up with the little drawing at 1066, while the end of the sleeve is still below the frame. The camera now looks down on the first jump.

**Find the ruler.** In [the-ruler.nothing](the-ruler.nothing), the eyes settle at (0, −120) and (0, 120) relative to the tilted drawing. The [thumb](art/thumb.nothing) sits at (1200, 0). Each gold span measures 240 units, exactly the spacing between the eyes. That makes five spans of 6 cm, or 30 cm from the midpoint.

**Keep the two viewpoints.** The first [Earth](art/earth.nothing) leaves a faint copy behind as it moves halfway around the Sun. The two sightlines reappear at the same coordinates. The [lettering](art/labels.nothing) marks the change in time and warns that the angle is exaggerated.

### The train under the diagram

Look just below the caption at frame 1824, then follow the headlight at 3058. The camera follows the train to the right. The [stone arches](art/viaduct.nothing) pass behind the coaches and in front of their reflection. Try hiding **V5** to see the brushwork in the water.

In [the valley](art/viaduct-valley.nothing), the high pass drifts 94 pixels left while the foothills travel 239. The cypress grove in [night.nothing](night.nothing) moves 482 pixels and the closest bank sweeps past by 2820. The centre of the sky stays dark for the sightlines. At 3034 the first light from the station begins to show above the hills.

### From a moving star to a measurement

Look at the trail in [the telescope](telescope.nothing). Three years pass in a few seconds. The trail combines a steady drift with an annual ellipse. The bracket picks out a year. As the drift comes out, the loops lie on top of each other. The marks illustrate the method. The path and background stars are schematic, and the apparent motion is magnified.

Try setting `SUBTRACT` to `0.75` in [the telescope](studio/telescope.py) and previewing 2564, 2614 and 2698. The three loops still miss one another. Set it back to `1.0` to remove the steady drift completely.

At frame 2712, [the measurement](parallax.nothing) takes over the gold radius. The star and the centre of the oval have the same positions in both scenes. The drawing opens out into a triangle. The angle is exaggerated so you can see the gold half next to the centre line. A 6 cm orbit then stays in view across the cut to the station. The writing on the sky gives the distance on that scale.

### One lit window

Watch from frame 3360. The [lake and its three moving banks](art/night-inlet.nothing) sit behind the [carriage](art/night-carriage.nothing). The [passenger](art/window-passenger.nothing) sits between the glass and the [near seats](art/near-upholstery.nothing). Two saved NCF performances give the opening head and sweater a quieter movement here. `nightfall` softens the lamp on her hair and darkens the wool. When she looks up, the loose lock of hair follows a few frames later.

Vega stays at (1308, 337) as the hand comes up. The cut back at 3768 picks up [the same window](this-window.nothing) at local frame 408. The glass, lights and trees have kept moving on their own clocks.

At 3840 we cut [across the lake](one-window.nothing) with Vega still in the same place. At 3888, find the brightest window in the second carriage from the left. Follow its reflection under the arches until the hill hides the train at 3974. The painted sky suggests the Milky Way. The stars are arranged for the shot.

The [closing credit](made-with-grida.nothing) on **V2** pairs “Made with” in warm ivory with the [official white Grida symbol and wordmark](https://grida.co/brand). The seven vector paths come from [Grida’s dark-background SVG](https://github.com/gridaco/grida/blob/42f50f6eeab49b783fdd122a0f6ff0eaef59a90a/editor/public/brand/grida-wordmark-400-dark.svg). They share one scale and fade with the lettering. Pause at frame 3996 to see the logo on the hillside. It stays visible with captions off.

The [closing excerpt](across-the-lake/composition.timeline) shares the drawings, captions and three audio tracks. It starts at frame 3360 of the full film. Subtract 3360 from a film frame to find the same moment in the excerpt.

## Where the numbers come from

The [ESA parallax guide](https://www.esa.int/Science_Exploration/Space_Science/Gaia/How_does_Gaia_study_the_Milky_Way) explains why astronomers use many observations to distinguish the annual apparent motion from a star’s own drift. The two views illustrate the geometry after that separation.

[Vega's Hipparcos measurement](https://iopscience.iop.org/article/10.3847/1538-3881/abdec8/pdf#page=2) gives a parallax of 130.23 milliarcseconds. That is [half the widest apparent shift](https://home.ifa.hawaii.edu/users/barnes/ast110_06/hfts.html) from parallax alone. The film rounds it to 0.13 arcseconds. Distance in parsecs is the reciprocal of parallax in arcseconds, so 1 / 0.13023 gives 7.68 parsecs, about 25 light-years.

The orbit spans about [299 million kilometres](https://ssd.jpl.nasa.gov/astro_par.html). Vega is about 792,000 orbit diameters away. On a drawing with a 6 cm orbit, that puts Vega 47.5 km down the tracks, about 48 km. The script rounds that to “nearly fifty”.

## Artwork

The passenger is painted with NCF paths and tapered brush marks. The folded fingers share one painted shape. Each finger changes its own part of the outline. The hand has a solid silhouette so even the brightest part of Vega can disappear behind it. The [valley](art/valley.nothing) uses broad washes.

In [Marlies van der Wel’s *Charlotte’s Daydream*](https://vimeo.com/379228419#t=21s), watching from behind gives way to a brief view of the face as the light changes. That rhythm informed the return to the aisle. The hand around a glint in [Ordinary Folk’s *Minima: Manifesto*](https://www.ordinaryfolk.co/project/minima-manifesto) at 01:19 informed the spacing of the fingers. The [train window in *Only Yesterday*](https://www.ghibli.jp/gallery/omoide021.jpg) and [profile drawings in *The Tale of the Princess Kaguya*](https://www.ghibli.jp/works/kaguyahime/) were acting references.

Hand studies by [Moa810](https://hatoking.com/) and [Miyuli](https://www.miyuliart.com/) informed the finger shapes. The [WebXR generic hand](https://github.com/immersive-web/webxr-input-profiles/tree/main/packages/assets/profiles/generic-hand) served as a posing model to check the reach and the views from the aisle and both eyes. The model stays outside the film.

Five earlier studies used OpenAI image generation. Three illustrated poses were traced for the first version of the opening. The passenger, arm and camera move have since been rebuilt around the same sightline to Vega. The other studies informed the colours and composition of the carriage and the low horizon beneath the diagrams. In [the viaduct scene](night.nothing), frames 1056–3071, the sky, hills, train, bridge, reflections and trees are editable NCF drawings.

The illustrations were drawn for this film using those references. The closing credit uses [Grida’s official logo](https://grida.co/brand). The only raster images in the project are the four reusable brush tips below.

### Painted light

Play frames 2890–2985 at normal speed. [Vega](art/vega.nothing) brightens from the centre, then a few dry marks catch the light. A longer ray fades last. Step through frames 2947–2952 to see the change. The paths stay fixed. Each exposure changes how much of the paint comes through.

In [Ordinary Folk’s *Minima: Manifesto*](https://www.ordinaryfolk.co/project/minima-manifesto), watch the star near 00:42 and the rim of the disc near 01:24. The 30 fps film often holds a pose there for three frames. Here, at 24 fps, a run of two, three, two, three and two frames gives the same ten changes per second. Longer holds leave quiet moments between glints.

Both views of the orbit share [one painted Sun](art/sun.nothing). The broad amber wash stays still. A short highlight passes from the left shoulder of the disc to the crown. The [scumble brush](art/brushes/scumble.png) leaves gaps for the sky to show through. Each [Earth’s blue fringe](art/airglow.nothing) turns with the planet to keep its lightest edge towards the Sun.

Look for [gold](art/gold.nothing) on the thumbnail at 1099 and at each step of the ruler, [cool blue](art/ice.nothing) in the telescope at 2452 and [amber](art/amber.nothing) on the platform at 3072. The station lamps start at different points in the same loop. Change one lamp’s `source-start` by half a second in [the station scene](down-the-line.nothing) to offset it by 12 film frames.

The [reflection in the glass](art/lamplight.nothing) follows the carriage. The windows on the [far shore](art/valley.nothing) move with the hills and disappear behind the trees. In the [last view inside the carriage](this-window.nothing), watch the pool of light below the shade and its faint reflection on the pane.

The four original [brush tips](art/brushes/) ship with the film. To inspect how the bristles break up, see [make.mjs](art/brushes/make.mjs). To rebuild them, run `node art/brushes/make.mjs` with Node 22 or later (tested with 25.9.0). N4 uses the PNGs directly. See the [brush specification](https://github.com/gridaco/nothing/blob/f76999a960759c9d471033d07f4ffa3513499914/ncf/spec/brush-strokes.md), [Koi Pond](https://github.com/gridaco/nothing/tree/f76999a960759c9d471033d07f4ffa3513499914/n4/examples/koi-pond) and [Offbeat](https://github.com/gridaco/nothing/tree/f76999a960759c9d471033d07f4ffa3513499914/n4/examples/offbeat) for related techniques.
