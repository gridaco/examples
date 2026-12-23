# The sound of the train

The [wheels and piano](ride.opus) run for the first 160 seconds on A1. [The instruments and sound effects](make.mjs) use oscillators, filtered noise and delays. A2 is free for a reading. A recording from the first carriage of a moving train plays on A3. A4 carries the sound out across the lake. A5 holds the [synths and percussion](score.opus).

All six clips play directly in Nothing. They use 48 kHz stereo Opus with variable bitrate, targeting 96 kb/s for A1, 80 kb/s for the train and lake and 128 kb/s for A5. The scripts use FFmpeg with the `libopus` encoder.

Listen to what happens when the star slips out from behind the thumb. A high E answers on one side, a B on the other. They become part of the tune when the first caption names Vega. The same two pitches open a little repeating figure in the telescope passage. At the last catch, a lower note lands as the thumb meets the light. The high E comes back when the star does.

The carriage has a pulse of its own. Each pair of wheelsets crosses a rail joint, then a more distant pair answers. Small changes in speed and timing keep them from looping exactly. As the camera leaves the window, the wheels grow distant. They come back under the scale drawing.

| Film frames at 24 fps | What to listen for |
| --- | --- |
| 125, 192 | The two notes in the opening game |
| 1324, 1352, 1379 | Three places along the same line, played at the same pitch |
| 1743–1799 | One note for each step of the ruler |
| 2452–2640 | The high figure comes round three times |
| 3058–3072 | The engine arrives just before the station comes into view |
| 3216–3259 | The train crosses the viaduct in the pause after the question |
| 3360 | Back inside, with the engine behind glass |
| 3684, 3728 | The last catch and release |
| 3816–4031 | The wheels grow distant and a soft note rings out across the lake |

## Relative Motion

Count the ruler steps. Each takes 14 frames. The wheels cross a joint about every 21 frames, so three steps take as long as two wheel beats. That gives the synth a quicker pulse while the carriage keeps its pace. At 24 fps the first 72 bars of four beats take us to frame 4032. The logo plays in silence.

[Google Lyria 4](https://openrouter.ai/google/lyria-4) generated a 105 BPM instrumental with two interlocking synth patterns, clipped bass and dry percussion. The [edit](score.mjs) brings it to 102.86 BPM without changing pitch. Each `cue` places a bar from the take on a film frame and sets the volume around the dialogue.

| Film frames | Listen for |
| --- | --- |
| 56 → 742 | The beat starts on the fold of the sleeve. It drops out as the viewer holds still. |
| 840 → 1288 | The return switch restarts the beat. The bass pattern changes as the hand turns into a diagram. |
| 1288 → 1512 | Percussion marks the three guesses. The two sightlines meet on a D chord. |
| 1743 → 1799 | The piano takes the beat for five steps while A5 rests. |
| 1904 → 2660 | A second sequence builds through the orbit, recedes beneath the repeating notes and stops before “That’s us.” |
| 2940 → 3036 | The same five piano notes return on the beat. The engine takes over before the platform knock. |
| 3248 → 3638 | A drum pickup leads back inside. The bass comes in at the cut to the window. |
| 3752 → 3976 | After the last word, four bars carry the train behind the hill. |

Add `track A5 off` just below the composition line in either `composition.timeline` to compare. The next build removes direct edits to the timelines. The [closing excerpt](../studio/cut.py) starts 3360 frames into the same file. A5 measures −28.2 LUFS integrated and −10.8 dBTP. The four tracks together without narration measure −25.1 LUFS and −9.5 dBTP.

Playback uses the supplied `score.opus`. The uncut studio MP3 is kept separately. To recut from that take, run `node sound/score.mjs exports/Relative-Motion.mp3` from the film folder. With another recording, adjust the source tempo, first attack and bar numbers. The original take came from Grida FX’s `music.generate` workflow through OpenRouter.

## The locomotive

Joseph Sardin recorded [Steam Locomotive #2](https://bigsoundbank.com/steam-locomotive-2-s3018.html) in Martel, France. BigSoundBank publishes recording 3018 under CC0. Three stereo excerpts play at the original speed. Each one has its own level, tone and position in the stereo field.

| A3 clip | Film frames, end excluded | Start in source |
| --- | --- | --- |
| [Behind the glass](carriage.opus) | 0–1128 | 02:22.910 |
| [Across the viaduct](viaduct.opus) | 3036–3360 | 00:07.320 |
| [Back at the window](window.opus) | 3360–3840 | 03:13.200 |

At frame 3072 a knock coincides with the cut to the platform. Follow the sound from left to right. As the train shrinks, the high frequencies fall away and the stereo image narrows. The carriage fills the frame again at 3360. The engine quiets as the thumb catches Vega, then carries us back to the passenger.

To hear the recording alone, add `track A1 off`, `track A4 off` and `track A5 off` on separate lines after the composition line in `composition.timeline`. If you added a reading, mute A2 too. Remove those lines to restore the mix.

Playback uses the included clips. To recut them, edit the frame numbers and curves in [locomotive.mjs](locomotive.mjs). From the film folder, run `node sound/locomotive.mjs "TRNSteam_Steam locomotive 2 (ID 3018)_BigSoundBank.com.mp3"` with the path to the original 48 kHz stereo MP3. The script replaces all three excerpts. A different source may need different timing.

### Across the lake

[The sound on A4](across.opus) begins at frame 3816, one second before the cut outside. That is frame 456 of the [closing excerpt](../studio/cut.py). It picks up the same recording at 03:32.200, then blends into a quieter stretch at 03:08.100 before anyone in the carriage speaks. The wheels move to the right and lose their sharp edge. A soft B answers the E from the thumb game.

Playback uses the supplied nine-second clip. To rebuild it, run `python3 sound/across.py "TRNSteam_Steam locomotive 2 (ID 3018)_BigSoundBank.com.mp3"` from the film folder with the path to the original recording. The [mix](across.py) was tested with Python 3.12.9, NumPy 2.5.5, SciPy 1.18.1 and FFmpeg 9.1.

## Change a cue

To change the score on A1, edit the frame numbers or notes in [make.mjs](make.mjs). For example, change the final call from `key(3728, 76, 0.025, 0.27, 0.98)` to `key(3728, 64, 0.025, 0.27, 0.98)` to hear the star return an octave lower.

From the film folder, run `node sound/make.mjs` with Node 22 or later and FFmpeg on your path. The script replaces `ride.opus` when encoding finishes. The supplied recording was built with Node 25.9.0 and FFmpeg 9.1.

The 48 kHz wheels and music on A1 measure −28.2 LUFS integrated with a true peak of −11.8 dBTP.

## Record your own reading

The [narrator’s copy](../narrator.md) has just the spoken lines. The [production script](../narration.md) pairs them with the picture. Give the train the first ten seconds. Try to land “thumb” on frame 3684, when the hand covers Vega.

For a single take, save 160 seconds of audio as `sound/voice.m4a`, including the opening silence. With the [SDK workflow](../README.md#direct-a-take-with-the-sdk), set `VOICE = "sound/voice.m4a"` in [cut.py](../studio/cut.py) and run `tools/setup.sh`. This times the same reading in both versions.

To try a take before setting `VOICE`, add this row below the A1 clip in `composition.timeline`. The next build removes it.

```text
[0,3840) A2 sound/voice.m4a
```

To hear the same take in the closing excerpt, add this row below the A1 clip in `across-the-lake/composition.timeline`. The `in` value skips the first 140 seconds of the recording.

```text
[0,480) A2 ../sound/voice.m4a in 3360
```
