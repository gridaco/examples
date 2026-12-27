# Vega · Passenger 04C

On a night train, a passenger tries to hide Vega behind her thumb. A change of eye becomes a ruler. The same star holds its place through the final three shots.

This cut runs for 4,111 frames at 24 fps, 2 minutes and 51.29 seconds. The picture is 1920 × 1080. It includes music, train sounds and [English captions](English.srt). The narration track is empty.

## Play the project

[Build the film](#from-source) once after cloning, then open **film/composition.timeline** in Nothing. The generated film folder is self-contained. To watch with switchable captions, follow the MP4 export steps below.

Listen for the change at frame 459. The train carries the opening alone until the first instruction. To hear the carriage in isolation, add `track A5 off` just below the composition line in **film/composition.timeline**. A1 carries the train, A5 carries the score and A2 is free for your own recording.

Direct edits in the film folder play immediately. Rebuilding regenerates that folder. Save changes to the drawings, print recipes or cut list before rebuilding.

### A wink on its own

Open **film/wink/composition.timeline** for the silent 86-frame shot at 24 fps. The main timeline uses this same scene at frames 306–391. Keep the approach and release when cutting it into a reel. The far eye finds Vega, the near lid closes for 22 frames, and the smile and earring settle after it opens. The catchlight peaks at local frame 39, film frame 345.

### Compare the last camera angle

In the main edit the hand comes down and we see the passenger and Vega reflected in her coffee. The ripples settle just before the cut to the sky above the train. The two alternatives share the main drawings, sound, captions and end mark. Keep their folders inside **film**.

| Open in Nothing | Cup close-up | What follows |
| --- | --- | --- |
| **film/composition.timeline** | 3760–3831, three seconds after the hand comes down | Vega holds its position as we cut to the night sky. |
| film/coffee-before/composition.timeline | 3544–3591, two seconds before the hand rises | The hand covers Vega, then we return to the seat. |
| film/window-seat/composition.timeline | None | The hand comes down and we return to the seat. |

Both close-ups share **the-cup.nothing**. Edit the camera and ripples in **draw/cup.py**, the main cut in **cut.timeline** and the alternatives in **build.py**. A common profile, brow and lock of hair link the glass and the coffee.

## From source

The source tree includes the original brush recipes, the reusable diagram and landscape drawings and the nested Grida end mark. The live orbit is built from the coastline, projection, lighting and camera files in draw/orbit. No rendered video or linked working directory is required.

These commands use Python 3.12, Node 24 or newer and the published Nothing 0.9.10 runtime on an Apple silicon Mac. Run these commands in the directory containing build.py.

```sh
python3 -m venv .venv
.venv/bin/python -m pip install -r requirements.txt
npm install --prefix .runtime libnothing@0.9.10
export NOTHING_BIN="$PWD/.runtime/node_modules/@nothing-sdk/runtime-darwin-arm64/native/nothing"
.venv/bin/python -B build.py
.venv/bin/python -B check_drawing.py
"$NOTHING_BIN" check film
"$NOTHING_BIN" check film/wink
"$NOTHING_BIN" check film/window-seat
"$NOTHING_BIN" check film/coffee-before
"$NOTHING_BIN" export film --strict --out picture.mp4
```

If Nothing is already installed, use its published executable directly. The logo uses Helvetica Neue Bold on macOS. Run build.py with --repaint after editing a pigment recipe. The first run makes all of the prints.

The [edit](cut.timeline) uses two stereo Opus files at 48 kHz. The [train](source/sound/train.opus) and [score](source/sound/score.opus) share the same 112-frame extension around the Sun. The two alternate endings use the same tracks. To try a reading locally, place a recording in the generated **film/sound/** folder and add it to A2 in **film/composition.timeline**. The build only uses the tracks in **cut.timeline**.

To add selectable English captions, use FFmpeg and FFprobe. This command copies the exported picture and audio, adds the subtitles, checks every video timestamp and decodes the complete file. Choose a new file name for each export.

```sh
.venv/bin/python master.py picture.mp4 Vega-04C.mp4
```

For the alternate ending or the standalone wink, export the corresponding timeline directly. The last command removes the silent track from the excerpt without changing the picture.

```sh
"$NOTHING_BIN" export film/window-seat --strict --out window.mp4
.venv/bin/python master.py window.mp4 Vega-04C-Window.mp4
"$NOTHING_BIN" export film/wink --strict --out shot.mp4
ffmpeg -i shot.mp4 -map 0:v:0 -c:v copy -movflags +faststart wink.mp4
```

To hand off a self-contained 3840 × 2160 project, run the following after any edits to the close-up. Choose a fresh destination folder. The script reads the current drawing and its brush tips, preserves the native keys and doubles the drawing field. The exported project is a snapshot and travels independently of the feature.

```sh
.venv/bin/python -B prepare_wink.py reviews/Wink-UHD
"$NOTHING_BIN" check reviews/Wink-UHD
"$NOTHING_BIN" export reviews/Wink-UHD --strict --out wink-uhd.mp4
```

## Where to make changes

| Film frames | Shot | Source |
| --- | --- | --- |
| 0–205 | Follow the shoulder past the scarf and move into the passenger’s view. | draw/traveller.py, draw/gesture.py, draw/lake.py |
| 206–305 | A reflection in the window. The shore moves behind the face. | draw/acting.py · reflection |
| 306–391 | Hold one eye on Vega through a wink. | source/wink, draw/acting.py · portrait |
| 392–935 | The hand at two distances. | draw/gesture.py · pose, draw/measure.py · eyes |
| 936–1051 | Pull the window out from under the hand. | draw/measure.py · handoff |
| 1052–1895 | Find the thumb and measure five eye spacings. | source/the-ruler.nothing, draw/measure.py |
| 1896–1935 | The left eye becomes Earth. | draw/bridge.py |
| 1936–2295 | Fly past the coast and across the Sun. Retrace the orbit. | draw/orbit/take.py, projection.py, cities.py, ink.py |
| 2296–2703 | Settle into the telescope and separate drift from annual motion. | draw/bridge.py, source/telescope.nothing, draw/finish.py |
| 2704–3143 | Measure the angle and shrink the baseline. | source/parallax.nothing |
| 3064–3351 | Pull away from the station and cross the bridge. | source/down-the-line.nothing, draw/horizon |
| 3352–3591 | Return to the passenger. | draw/carriage.py, source/light-years.nothing |
| 3592–3759 | The light reaches the nail. | draw/gesture.py · last_x and last_y, draw/lake.py |
| 3760–3831 | The passenger and Vega appear in the coffee. | draw/cup.py |
| 3832–4015 | One window by the lake. | source/one-window.nothing, draw/finish.py |
| 4016–4110 | The nested Grida signature at its original speed. | source/grida-logo-motion |

The opening gesture is drawn around the centre of the right thumbnail. The shoulders and wrist are projected into the same view to shape the sleeve. The scarf crosses the armhole in front.

The middle finger forms the outer edge of the fist. The index curls into the web of the thumb and the little finger tucks under the ring finger. Each fingertip turns into the palm on a slight delay. The base of the thumb hides the free edges of the nails. Only a sliver of each nail bed can appear along the inside of the grip. Scrub frames 816–935 to check the close view and both changes of eye.

The centre of the thumbnail stays pinned when the forearm rotates and when the sleeve shortens into the construction. The 60 mm baseline gives a 300 px shift at 300 mm and a 450 px shift at 200 mm in the illustrative camera. The small corrections from the passenger’s hand are intentional.

The head, near curl, back wave, loose strand, collar and ivory hoop have separate curves. The silhouette returns at a smaller scale in the carriage. The sky, train side, passenger and front seats move at different depths. Vega stays within three pixels of (1308, 337) through the long shot and the final hand. The distant train carries the same sightline.

For a silent 12-second orbit excerpt, open **film/orbit**. The longer nested project in **film/orbit/film** adds the last 72 frames of the construction. Both use the same moving globe, clouds and solar surface.

## Checks and credits

The generated film, alternate edits and nested sequences use published Nothing 0.9.10. The drawing check samples the exported Bézier keys for contour intersections, fingertip attachment, shoulder contact, scarf overlap, wrist coverage, the two distances and the point of contact. It measures how much of each nail remains visible after the palm and nearer fingers cover it. It checks the acting in close-up, the two reflections and the alignment of Vega at the cuts. During the push into the telescope, it verifies that the sky covers the frame and that the eyepiece stays centred on Vega. Review expressions and silhouettes during playback as well.

Developed on Apple M2 Pro with Metal, Python 3.12.9, libnothing 0.9.10, Node 25.9.0 and FFmpeg 9.1. See requirements.txt for the drawing dependencies.

The score edits an instrumental generated with Google Lyria 4 for this film. The train track uses excerpts of Joseph Sardin’s [Steam Locomotive #2](https://bigsoundbank.com/steam-locomotive-2-s3018.html), BigSoundBank recording 3018, published under CC0. The [Grida symbol license](source/grida-logo-motion/LICENSE-symbol) accompanies the original nested logo animation.
