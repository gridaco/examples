// The wheels give us the tempo. All cue positions are film frames at 24 fps.
// Run with Node 22+ and FFmpeg with libopus on PATH. No samples needed.
import { spawnSync } from "node:child_process";
import { fileURLToPath } from "node:url";
import { renameSync } from "node:fs";

const rate = 48000, frames = 3840, samples = frames * (rate / 24);
const tau = 2 * Math.PI, hz = midi => 440 * 2 ** ((midi - 69) / 12);
const stereo = () => new Float32Array(samples * 2);
const carriage = stereo(), notes = stereo();
let seed = 4381;
function noise() {
  seed = (Math.imul(seed, 1664525) + 1013904223) >>> 0;
  return seed / 2147483648 - 1;
}

function rise(x) {
  x = Math.min(1, Math.max(0, x));
  return x * x * (3 - 2 * x);
}

// Follow a room resonance in a band of moving air.
function band(lo, hi) {
  const a = 1 - Math.exp(-tau * lo / rate), b = 1 - Math.exp(-tau * hi / rate);
  let low = 0, high = 0;
  return x => (high += b * (x - high)) - (low += a * (x - low));
}

function air() {
  const body = band(35, 130), floor = band(80, 380), pane = band(420, 1450);
  const swaying = band(0.09, 0.6);
  return () => {
    const swell = 1 + 31 * swaying(noise());
    return (body(noise()) * 0.57 + floor(noise()) * 0.088 + pane(noise()) * 0.016) * swell;
  };
}

const centre = air(), left = air(), right = air();
for (let i = 0; i < samples; i++) {
  const t = i / rate;
  const motor = tau * 54.9 * t + 0.61 * Math.sin(t * 1.2) + 2.9 * Math.sin(t * 0.32);
  const hum = 0.006 * Math.sin(motor) + 0.0029 * Math.sin(motor * 2.006);
  // Let the field recording on A3 supply most of the air in the carriage.
  // The quiet rumble under the drawing stays continuous when A3 falls away.
  const airLevel = 0.36 + 0.64 * rise((t - 43) / 3) - 0.64 * rise((t - 127) / 1.5);
  const mono = centre() * airLevel + hum;
  carriage[2 * i] = mono + left() * 0.53 * airLevel;
  carriage[2 * i + 1] = mono + right() * 0.53 * airLevel;
}

function play(bus, frame, seconds, pan, level, wave) {
  const first = Math.round(frame * rate / 24);
  const end = Math.min(samples - first, Math.round(seconds * rate));
  const l = level * Math.sqrt(1 - pan), r = level * Math.sqrt(1 + pan);
  for (let k = 0; k < end; k++) {
    const v = wave(k / rate) * rise((end - k) / 240);
    const i = (first + k) * 2;
    bus[i] += l * v;
    bus[i + 1] += r * v;
  }
}

// Two wheelsets, with a more distant pair heard through the next carriage.
function joint(frame, gain, pan) {
  const body = band(80, 450), edge = band(800, 3400);
  const f = tau * (89 + 4 * noise());
  play(carriage, frame, 0.37, pan, gain, t => {
    const bang = 0.8 * Math.sin(f * t) + 0.29 * Math.sin(2.26 * f * t);
    const ring = Math.sin(5.4 * f * t) + 0.46 * Math.sin(8.23 * f * t);
    const grit = body(noise()) * 2.8 + edge(noise()) * 0.54;
    return rise(t / 0.003) * (bang * Math.exp(-23 * t) + ring * 0.112 * Math.exp(-33 * t)
      + grit * Math.exp(-54 * t));
  });
}

for (let f = 3.4, n = 0; f < frames; n++) {
  const strength = 0.054 + 0.012 * noise() + 0.018 * (n % 4 === 0);
  joint(f, strength, -0.16);
  joint(f + 2.61 + noise() * 0.13, strength * 0.71, -0.08);
  joint(f + 9.55, strength * 0.36, 0.31);
  joint(f + 12.3, strength * 0.21, 0.36);
  f += 21 + 0.22 * noise() + 0.57 * Math.sin(n * 0.19);
}

function rush(frame, seconds, gain, pan, low, high) {
  const wind = band(low, high), whistle = band(650, 940);
  play(carriage, frame - seconds * 12, seconds, pan, gain, t => {
    const u = t / seconds;
    return (wind(noise()) + whistle(noise()) * 0.28) * Math.sin(Math.PI * u) ** 3;
  });
}
for (const f of [36, 115, 173, 264, 393, 462, 528, 600, 702, 799, 868, 944, 1022]) {
  rush(f - 1.2, 0.48, 0.11, 0.69, 110, 560);
  rush(f + 1.2, 0.58, 0.092, -0.56, 80, 430);
}
for (const f of [68, 95, 159, 220, 232, 556, 650, 964, 3650, 3740]) {
  rush(f, 0.68, 0.019, 0.11, 510, 3150);
  rush(f + 2, 0.45, 0.013, -0.1, 210, 1390);
}

// Felt hammers. The upper partials go quiet first, leaving two slightly
// different lengths of string ringing together behind the window.
function key(frame, midi, gain = 0.047, pan = 0, decay = 1.1) {
  const w = tau * hz(midi), felt = band(220, 1600);
  play(notes, frame, decay * 6, pan, gain, t => {
    const x = t * w, a = Math.exp(-t / decay);
    const fundamental = 0.68 * Math.sin(x) + 0.32 * Math.sin(1.0013 * x);
    const wood = 0.32 * Math.sin(2.001 * x) + 0.133 * Math.sin(3.008 * x);
    const wire = 0.066 * Math.sin(4.028 * x) + 0.047 * Math.sin(6.095 * x);
    return rise(t / 0.014) * (fundamental * a + wood * a ** 2 + wire * a ** 6)
      + 0.32 * felt(noise()) * rise(t / 0.002) * Math.exp(-67 * t);
  });
}

function bow(frame, duration, pitches, gain = 0.008) {
  const seconds = duration / 24;
  pitches.forEach((midi, i) => {
    const w = tau * hz(midi), phase = Math.PI * noise();
    play(notes, frame + i * 1.58, seconds, i % 2 ? 0.58 : -0.54, gain, t => {
      const x = w * t + 0.18 * Math.sin(3.9 * t + phase);
      const tone = Math.sin(x) + 0.48 * Math.sin(1.003 * x + phase) + 0.26 * Math.sin(2 * x);
      return tone * rise(t / 2.7) * rise((seconds - t) / 3.9);
    });
  });
}

// One note each time Vega slips out. They become the first two notes of a tune.
function phrase(frame, pitches, beats, gain, pan = 0, decay = 1) {
  pitches.forEach((p, i) => key(frame + beats[i], p, gain * (i % 2 ? 0.82 : 1), pan, decay));
}
key(125, 76, 0.023, 0.3, 0.62);
key(192, 71, 0.024, -0.18, 0.82);
phrase(332, [50, 69, 76, 71, 66], [0, 2, 16, 37, 79], 0.042, 0.08, 1.4);
bow(342, 204, [50, 57, 64]);
phrase(771, [76, 71], [0, 72], 0.036, 0.23, 0.71);
key(985, 78, 0.035, 0.32, 1.1);
key(1041, 69, 0.042, -0.25, 1.4);

// The two directions and their one crossing. The answer waits a beat.
bow(1021, 235, [47, 54, 62, 66], 0.012);
phrase(1083, [59, 64, 66], [0, 21, 42], 0.037, -0.31, 1.7);
bow(1241, 226, [43, 50, 59, 64], 0.009);
[1324, 1352, 1379].forEach((f, i) => key(f, 69, 0.026, i * 0.22 - 0.22, 0.33));
phrase(1496, [50, 57, 66, 76, 71], [0, 1, 3, 9, 37], 0.042, 0.09, 1.56);
bow(1496, 173, [50, 57, 66]);
key(1644, 69, 0.03, -0.27, 0.92);
[59, 62, 66, 69, 76].forEach((m, i) => key(1743 + i * 14, m, 0.034, -0.39 + i * 0.18, i < 4 ? 0.43 : 1.74));
key(1812, 50, 0.049, -0.15, 1.7);

// The orbit broadens. A little repeating high figure traces the annual return.
bow(1904, 232, [43, 50, 62, 69], 0.012);
phrase(1984, [47, 59, 64, 66], [0, 3, 23, 44], 0.041, -0.04, 1.7);
bow(2076, 257, [45, 52, 59, 64], 0.013);
phrase(2142, [61, 69, 71], [0, 21, 42], 0.032, 0.24, 1.6);
key(2213, 76, 0.039, 0.29, 1.8);
bow(2280, 210, [47, 54, 62, 66], 0.009);
bow(2450, 250, [43, 50, 59, 64], 0.01);
for (let i = 0; i < 3; i++) {
  phrase(2452 + i * 78, [76, 71, 66], [0, 17, 32], 0.029, i * 0.25 - 0.25, 0.73);
}
phrase(2720, [50, 57, 64, 66], [0, 2, 4, 6], 0.034, 0.06, 2);
bow(2790, 280, [47, 54, 61, 66], 0.009);

// The measuring marks pick up speed and turn back into rail joints.
phrase(2940, [59, 62, 66, 69, 76], [0, 14, 28, 42, 56], 0.029, 0.1, 0.83);
bow(3032, 192, [43, 50, 59, 66], 0.012);
phrase(3074, [55, 62, 69], [0, 18, 35], 0.034, -0.12, 1.7);
bow(3186, 233, [45, 52, 59, 64], 0.012);
rush(3218, 4.9, 0.087, 0.38, 100, 590);
rush(3254, 4.6, 0.064, -0.37, 75, 510);
phrase(3334, [50, 57, 66, 76, 71, 66], [0, 2, 5, 37, 58, 100], 0.04, -0.08, 1.8);
bow(3348, 267, [50, 57, 64, 66], 0.008);
key(3684, 62, 0.028, 0.1, 0.69);
key(3728, 76, 0.025, 0.27, 0.98);

// A shared chamber for the instruments. Each delay returns a little of
// every other line, with a shorter decay at the top.
const taps = [1637, 1973, 2237, 2521, 2801, 3163].map(n => ({ ring: new Float32Array(n), at: 0, last: 0 }));
for (let i = 0; i < samples; i++) {
  let l = 0, r = 0;
  for (let j = 0; j < taps.length; j++) {
    const tap = taps[j];
    tap.last += (tap.ring[tap.at] - tap.last) * 0.41;
    if (j % 2) r += tap.last;
    else l += tap.last;
  }
  const shared = 2 * (l + r) / taps.length;
  for (let j = 0; j < taps.length; j++) {
    const tap = taps[j];
    tap.ring[tap.at] = notes[2 * i + (j % 2)] * (j > 2 ? -1 : 1) + 0.77 * (shared - tap.last);
    tap.at = (tap.at + 1) % tap.ring.length;
  }

  const t = i / rate;
  // Leave the wheels inside the train as the camera pulls away across the lake.
  const outside = rise((t - 126.5) / 1.5) - rise((t - 139.87) / 0.3);
  const train = (0.92 - 0.63 * rise((t - 40) / 9) + 0.63 * rise((t - 123) / 10))
    * (1 - 0.75 * outside);
  const fade = rise(t / 0.5) * rise((160 - t) / 2.2);
  const gain = 1.65 * fade;
  carriage[2 * i] = gain * (carriage[2 * i] * train + notes[2 * i] + l * 0.124);
  carriage[2 * i + 1] = gain * (carriage[2 * i + 1] * train + notes[2 * i + 1] + r * 0.124);
}

const target = fileURLToPath(new URL("ride.opus", import.meta.url));
const tmp = fileURLToPath(new URL("ride.new.opus", import.meta.url));
// Keep the Ogg stream serial stable across identical builds.
const result = spawnSync("ffmpeg", ["-nostdin", "-v", "error", "-f", "f32le", "-ar", String(rate),
  "-ac", "2", "-i", "pipe:0", "-c:a", "libopus", "-b:a", "96k", "-vbr", "on",
  "-fflags", "+bitexact", "-y", tmp],
  { input: carriage, stdio: ["pipe", "inherit", "inherit"] });
if (result.error) throw result.error;
if (result.status) throw Error("FFmpeg could not finish the soundtrack.");
renameSync(tmp, target);
