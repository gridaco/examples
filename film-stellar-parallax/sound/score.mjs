// Spot the original Lyria 4 take against the 24 fps edit, at its recorded pitch.
// Run from the film folder with Node 22+ and FFmpeg with libopus.
import { spawnSync } from "node:child_process";
import { renameSync } from "node:fs";
import { fileURLToPath } from "node:url";

const source = process.argv[2];
if (!source) throw Error("Pass the path to Relative-Motion.mp3");
const rate = 48000, frame = rate / 24, end = 4032;

function ffmpeg(args, input) {
  const result = spawnSync("ffmpeg", ["-nostdin", "-v", "error", ...args],
    { input, maxBuffer: 96 * 1024 * 1024, stdio: ["pipe", "pipe", "inherit"] });
  if (result.error) throw result.error;
  if (result.status !== 0) throw Error("FFmpeg could not process the score.");
  return result.stdout;
}

// The take runs at 105 BPM. Fit three beats to two wheel joints (42 frames)
// without changing pitch. The first attack lands 77 ms into the retimed take.
const beat = 14, bar = 4 * beat;
const tempo = (60 * 24 / beat) / 105;
const pickup = Math.round(0.077 * rate);
const pcm = ffmpeg(["-i", source, "-af",
  `atempo=${tempo},highpass=f=56,equalizer=f=250:t=q:w=1:g=-1.5,equalizer=f=2100:t=q:w=0.75:g=-2.25`,
  "-ar", String(rate), "-ac", "2", "-f", "f32le", "-"]);
const take = new Float32Array(pcm.buffer, pcm.byteOffset, pcm.length / 4);
const mix = new Float32Array(end * frame * 2);

// Count the source bars from zero. Each pair gives a film frame and a level
// in dB. Fade in linear amplitude so the gaps are silent.
const off = -Infinity;
function cue(sourceBar, anchor, points) {
  const offset = pickup + (sourceBar * bar - anchor) * frame;
  if (points[0][0] * frame + offset < 0 || points.at(-1)[0] * frame + offset > take.length / 2)
    throw Error("The source does not cover the cue at frame " + anchor);
  for (let j = 1; j < points.length; j++) {
    const [start, a] = points[j - 1], [stop, b] = points[j];
    const from = 10 ** (a / 20), to = 10 ** (b / 20);
    for (let i = start * frame; i < stop * frame; i++) {
      const t = (i - start * frame) / ((stop - start) * frame);
      const gain = from + (to - from) * t * t * (3 - 2 * t);
      mix[2 * i] += gain * take[2 * (i + offset)];
      mix[2 * i + 1] += gain * take[2 * (i + offset) + 1];
    }
  }
}

// The elbow clears the sill. Bring the pulse in before the first eye switch.
// Pull it away on “hold still” so the viewer can make the jump.
cue(0, 56, [
  [55, off], [56, -9], [110, -8], [124, -13], [136, -12], [181, -10],
  [192, -13], [212, -9], [236, -9], [244, -12], [329, -11], [343, -13],
  [383, -9], [405, -12], [525, -12], [560, -9], [584, -11],
  [690, -12], [724, -14], [742, off],
]);

// Pick up the return switch. The bass pattern changes at frame 1064 as
// the camera turns overhead. Strip it back to ticks for the three guesses.
cue(14, 840, [
  [831, off], [840, -8], [870, -11], [934, -9], [980, -13], [1055, -12],
  [1064, -12], [1100, -14], [1195, -14], [1284, -12], [1289, off],
]);
cue(30, 1288, [
  [1283, off], [1288, -11], [1310, -13], [1388, -13], [1400, -10],
  [1462, -9], [1484, off],
]);

// Both lines meet on D. Hand the beat to the five notes on A1.
cue(37, 1512, [
  [1508, off], [1512, -9], [1524, -12], [1640, -13], [1706, -14], [1734, off],
]);

// The ruler sets the new downbeat. Open out to the orbit, then bring
// the sequence down under the telescope figure. Leave “That’s us” clear.
cue(32, 1820, [
  [1816, off], [1820, -12], [1878, -10], [1904, off],
]);
cue(34, 1904, [
  [1897, off], [1904, -12], [1980, -13], [2056, -14], [2072, -10],
  [2100, -12], [2260, -11], [2280, -9], [2317, -12], [2436, -13],
  [2452, -16], [2576, -14], [2644, -13], [2660, off],
]);

// The ruler returns on the beat. The platform knock takes over from the kit.
cue(49, 2744, [
  [2724, off], [2744, -12], [2796, -14], [2876, -14], [2926, -12],
  [2940, -14], [2998, -14], [3025, -11], [3036, off],
]);

// Count in from the viaduct. Give the last line to the passenger.
cue(58, 3248, [
  [3238, off], [3248, -11], [3268, -13], [3330, -10], [3360, -12],
  [3400, -13], [3444, -10], [3460, -12], [3598, -12], [3638, off],
]);

// Four bars from the release to the last carriage disappearing behind the hill.
cue(68, 3752, [
  [3745, off], [3752, -10], [3780, -9], [3836, -10], [3864, -14],
  [3940, -15], [3976, -16], [4018, off],
]);

const path = name => fileURLToPath(new URL(name, import.meta.url));
const tmp = path("score.new.opus");
ffmpeg(["-f", "f32le", "-ar", String(rate), "-ac", "2", "-i", "pipe:0",
  "-c:a", "libopus", "-b:a", "128k", "-vbr", "on", "-fflags", "+bitexact",
  "-metadata", "title=Relative Motion",
  "-metadata", "comment=Google Lyria 4, edited for the Vega film", "-y", tmp], mix);
renameSync(tmp, path("score.opus"));
