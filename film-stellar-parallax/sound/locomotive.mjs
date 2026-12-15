// Recut Joseph Sardin's Steam Locomotive #2 (BigSoundBank 3018, CC0).
// Run with the path to the 48 kHz stereo MP3 and FFmpeg with libopus on PATH.
import { spawnSync } from "node:child_process";
import { renameSync } from "node:fs";
import { fileURLToPath } from "node:url";

const source = process.argv[2];
if (!source) throw Error("Pass the path to Steam Locomotive #2 as the first argument.");
const rate = 48000, perFrame = rate / 24;
function ffmpeg(args, input) {
  const run = spawnSync("ffmpeg", ["-nostdin", "-v", "error", ...args],
    { input, maxBuffer: 32 * 1024 * 1024, stdio: ["pipe", "pipe", "inherit"] });
  if (run.error) throw run.error;
  if (run.status) throw Error("FFmpeg could not process the locomotive.");
  return run.stdout;
}

// Each row gives film frame, level in dB, low-pass frequency, pan and stereo width.
// Keep the recording at its own speed. Change where we hear it from.
function cut(name, offset, points) {
  const first = points[0][0], last = points.at(-1)[0], count = (last - first) * perFrame;
  const bytes = ffmpeg(["-ss", String(offset), "-i", source, "-t", String(count / rate),
    "-af", "highpass=f=46,equalizer=f=205:t=q:w=0.9:g=-2",
    "-ar", String(rate), "-ac", "2", "-f", "f32le", "-"]);
  if (bytes.length !== count * 8) throw Error("Wrong source duration for " + name);
  const samples = new Float32Array(bytes.buffer, bytes.byteOffset, 2 * count);
  let l = 0, r = 0, index = 0;
  for (let i = 0; i < count; i++) {
    const f = first + i / perFrame;
    if (f >= points[index + 1][0]) index++;
    const a = points[index], b = points[index + 1];
    const t = (f - a[0]) / (b[0] - a[0]), u = t * t * (3 - 2 * t);
    const at = k => a[k] + u * (b[k] - a[k]);
    const gain = 10 ** (at(1) / 20) * Math.min(1, i / 960, (count - i - 1) / 960);
    const k = 1 - Math.exp(-2 * Math.PI * at(2) / rate);
    // Ease the original left bias before placing the engine in the frame.
    l += k * (samples[2 * i] * 0.89 - l);
    r += k * (samples[2 * i + 1] * 1.11 - r);
    const mid = (l + r) / 2, side = (l - r) / 2 * at(4);
    samples[2 * i] = gain * (mid + side) * Math.sqrt(1 - at(3));
    samples[2 * i + 1] = gain * (mid - side) * Math.sqrt(1 + at(3));
  }
  const target = fileURLToPath(new URL(name + ".opus", import.meta.url));
  const temp = fileURLToPath(new URL(name + ".new.opus", import.meta.url));
  ffmpeg(["-f", "f32le", "-ar", String(rate), "-ac", "2", "-i", "pipe:0",
    "-c:a", "libopus", "-b:a", "80k", "-vbr", "on", "-fflags", "+bitexact",
    "-metadata", "comment=Excerpt from Steam Locomotive #2 by Joseph Sardin, BigSoundBank 3018, CC0",
    "-y", temp], samples);
  renameSync(temp, target);
}

// Behind glass. Come closer with the passenger and settle as she speaks.
cut("carriage", 142.91, [
  [0, -45, 900, 0, 0.68], [14, -3, 1650, 0, 0.68],
  [84, -3.6, 2700, 0.08, 0.92], [198, -4.3, 2500, 0.08, 0.92],
  [244, -8, 1300, 0, 0.68], [560, -8, 1300, 0, 0.68],
  [612, -7, 2000, 0.07, 0.8], [785, -7, 2000, 0.07, 0.8],
  [831, -5, 2150, 0.07, 0.8], [871, -7, 2000, 0.07, 0.8],
  [1000, -8, 1700, 0.07, 0.8], [1056, -12, 1000, 0, 0.6],
  [1128, -60, 350, 0, 0.35],
]);

// The engine reaches the platform just as the orbit becomes a measuring mark.
// Its upper frequencies fall away first on the long pull back.
cut("viaduct", 7.32, [
  [3036, -62, 400, -0.32, 0.4], [3058, -14, 1300, -0.32, 0.56],
  [3072, -4.8, 10500, -0.27, 1], [3083, -5.5, 8700, -0.23, 0.94],
  [3120, -6.5, 5700, -0.16, 0.83], [3198, -8, 2750, -0.08, 0.54],
  [3222, -5.8, 1950, 0, 0.45], [3256, -10, 1300, 0.08, 0.36],
  [3300, -16, 860, 0.18, 0.26], [3346, -20, 680, 0.28, 0.2],
  [3360, -48, 520, 0.3, 0.2],
]);

// A beat of hush for the last catch. The wheels carry us out.
cut("window", 193.2, [
  [3360, -28, 800, 0, 0.45], [3364, -8, 1600, 0, 0.72],
  [3570, -8, 1500, 0, 0.72], [3616, -8, 2000, 0.05, 0.82],
  [3678, -14, 880, 0.04, 0.55], [3700, -14, 880, 0.04, 0.55],
  [3768, -3, 1750, 0, 0.74], [3794, -3, 1750, 0, 0.74],
  [3818, -8, 1350, 0, 0.66], [3840, -62, 450, 0, 0.3],
]);
