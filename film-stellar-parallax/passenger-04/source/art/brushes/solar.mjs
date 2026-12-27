// The Sun's printing screens and moving brush tips. Run with Node 22+ beside make.mjs.
// Each palette entry contains the colour and opacity of a load of ink.
import { writeFileSync } from "node:fs";
import { crc32, deflateSync } from "node:zlib";

function chunk(name, data) {
  const bytes = Buffer.alloc(12 + data.length);
  bytes.writeUInt32BE(data.length);
  bytes.write(name, 4, "ascii");
  data.copy(bytes, 8);
  bytes.writeUInt32BE(crc32(bytes.subarray(4, -4)), data.length + 8);
  return bytes;
}

const clamp = x => Math.min(1, Math.max(0, x));
const smooth = t => t * t * (3 - 2 * t);
const ramp = (a, b, x) => smooth(clamp((x - a) / (b - a)));
const mix = (a, b, t) => a + (b - a) * t;

function print(name, size, span, inks, pixel, height = size) {
  const rgb = Buffer.alloc(768), alpha = Buffer.alloc(256);
  for (let i = 0; i < 256; i++) {
    const j = inks.findIndex(stop => i <= stop[0]);
    const [a, c] = inks[Math.max(j - 1, 0)], [b, d] = inks[j];
    const ink = k => Math.round(mix(c[k], d[k], (i - a) / (b - a || 1)));
    for (let k = 0; k < 3; k++) rgb[3 * i + k] = ink(k);
    alpha[i] = ink(3);
  }
  const pixels = Buffer.alloc((size + 1) * height);
  for (let row = 0; row < height; row++) {
    const y = ((row + .5) / height - .5) * span;
    for (let col = 0; col < size; col++) {
      const x = ((col + .5) / size - .5) * span;
      pixels[row * (size + 1) + 1 + col] = Math.round(pixel(x, y));
    }
  }
  const header = Buffer.alloc(13);
  header.writeUInt32BE(size);
  header.writeUInt32BE(height, 4);
  header[8] = 8;
  header[9] = 3;
  writeFileSync(new URL(name + ".png", import.meta.url), Buffer.concat([
    Buffer.from("89504e470d0a1a0a", "hex"), chunk("IHDR", header),
    chunk("PLTE", rgb), chunk("tRNS", alpha),
    chunk("IDAT", deflateSync(pixels, { level: 9 })), chunk("IEND", Buffer.alloc(0))
  ]));
}

// Keep the same large patches of pigment under the changing brushwork.
let seed = 2132;
function random() {
  seed = (Math.imul(seed, 1664525) + 1013904223) >>> 0;
  return seed / 4294967296;
}
const tooth = Float32Array.from({ length: 256 * 256 }, () => 2 * random() - 1);
function noise(x, y) {
  const i = Math.floor(x), j = Math.floor(y);
  const u = smooth(x - i), v = smooth(y - j);
  const at = (a, b) => tooth[(a & 255) + (b & 255) * 256];
  return mix(mix(at(i, j), at(i + 1, j), u), mix(at(i, j + 1), at(i + 1, j + 1), u), v);
}

// Print through a slanted screen. A little ink bleeds at the edge of a dot.
function screen(x, y, pitch, pressure) {
  const u = (.914 * x - .406 * y) / pitch, v = (.406 * x + .914 * y) / pitch;
  const d = Math.hypot(u - Math.round(u), v - Math.round(v));
  return ramp(-.08, .08, pressure - d);
}

// The hottest part of the paper is almost clear. The fine screen only
// catches in the warm paint at the edge of the impression.
const fire = [
  [0, [245, 84, 37, 0]], [65, [255, 155, 59, 130]], [128, [255, 201, 99, 252]],
  [178, [255, 229, 159, 255]], [222, [255, 245, 211, 255]], [255, [255, 253, 243, 255]]
];
function photosphere(x, y, cel) {
  const r = Math.hypot(x, y);
  const lift = noise(x / 4 + 29 * cel, y / 4 - 17 * cel);
  const paper = noise(x * 1.7, y * 1.7);
  const edge = r - 37 - .38 * lift - .44 * noise(x / 6, y / 6) - .22 * paper;
  const heat = 269 - 49 * (Math.hypot(x + 3, y + 8) / 40) ** 3
    - 111 * ramp(-1, 1.2, edge) - 98 * ramp(0, 5, edge);
  const pressure = .34 + .08 * lift;
  const dots = screen(x, y, 1.86, pressure) - .34;
  const grain = 8 * paper + 9 * lift + 16 * (random() - .5);
  return clamp((heat + (grain + 25 * dots) * ramp(261, 180, heat)) / 255)
    * 255 * ramp(10, 1, edge);
}
for (let cel = 0; cel < 4; cel++) {
  print("sol-" + cel, 480, 120, fire, (x, y) => photosphere(x, y, cel));
}

// A warm underpainting with a coarser screen. The outer indigo stays
// registered as drier, lighter marks cross it.
print("sol-dust", 800, 400, [
  [0, [56, 79, 195, 0]], [47, [80, 96, 186, 67]], [87, [162, 55, 80, 128]],
  [130, [255, 93, 45, 211]], [185, [255, 138, 60, 248]], [255, [255, 214, 102, 255]]
], (x, y) => {
  const r = Math.hypot(x, y);
  const stain = noise(x / 18, y / 16);
  const tooth = noise(x * 1.4, y * 1.4);
  const radius = r + (9 * stain + .14 * x - .09 * y) * ramp(35, 112, r);
  const dot = screen(x, y, 2.96, .30 + .1 * stain) - .3;
  const grain = 8 * dot + 7 * tooth + 15 * (random() - .5);
  const light = 90 * ramp(158, 47, radius) + 119 * ramp(79, 31, radius);
  return clamp((light + grain) / 255) * 255 * ramp(162, 84, radius);
});

// Long gaps split a flat brush into uneven tufts. Each line of paint
// runs out at a different place along the same gesture.
const tufts = [
  [-.84, .043, .26, .84], [-.61, .074, .13, .93], [-.42, .03, .35, .64],
  [-.15, .15, .04, .85], [.10, .055, .09, .77], [.37, .082, .23, .96],
  [.51, .03, .07, .64], [.79, .048, .15, .73],
];

// Use the same tufts for a loaded brush and a dry one. Leave the gaps
// between the dry tufts open so the warm layer below can show through.
function deposit(u, v, loaded) {
  const drift = .032 * noise(16*u, 3*v) + .024 * noise(256*u, 41*v);
  let ink = 0;
  for (const [track, width, start, end] of tufts) {
    const d = Math.abs(v - track - drift - .12 * track * (u - .5));
    const size = loaded ? 1.6 * width + .072 : width;
    if (d > size * 1.45) continue;
    const touch = loaded ? start * .35 : start;
    const lift = loaded ? .44 + .56 * end : end;
    const load = ramp(touch, touch + .16, u) * ramp(lift, lift - .2, u);
    const paint = .67 + .62 * noise(33*u, track * 20) + .32 * noise(130*u, 16*v);
    ink = Math.max(ink, ramp(1.45, .35, d / size) * load * paint);
  }
  return ink;
}

// Walk a circle through the noise so that the last drawing leads into
// the first. Warp the bristles along and across the stroke separately.
// A finer, faster field breaks up the pigment without moving the contour.
const white = [[0, [255, 255, 255, 0]], [255, [255, 255, 255, 255]]];
for (const tip of ["rake", "loaded"]) {
  const loaded = tip === "loaded";
  for (let cel = 0; cel < 20; cel++) {
    const t = cel * Math.PI / 10;
    const s = Math.sin(t), c = Math.cos(t);
    const name = "sol-" + tip + (cel ? "-" + cel : "");
    print(name, 576, 1, white, (x, y) => {
      const u = x + .5, v = y + .5;
      const wave = Math.sin(2*t + 9*u + .6*v);
      const tuft = noise(4*u + 1.4*s, 6*v + 2.2*c);
      const grain = noise(11*u + 1.5*c, 22*v + 1.5*s);
      const drag = .056 * Math.cos(t + 2.5*v) + .034 * noise(3*u + 2*c, 5*v + 2*s);
      const bend = .032 * wave + .033 * tuft + .014 * grain + .012 * noise(26*u + 9*cel, 9*v);
      const spread = 1 + .14 * wave + .12 * tuft;
      const ink = deposit(u + drag, 2 * (y + bend) / spread, loaded)
        * ramp(.01, .13, u) * ramp(.97, .77, u);
      if (!ink) return 0;
      const pressure = .5 + .5 * Math.cos(2*t + 8*u - 2*v);
      const cover = ramp(-.86, .16, .53*grain + .74*tuft + .65*pressure - .24);
      const alpha = clamp(1.5 * ink + .89 * (random() - .74));
      return 255 * clamp(alpha * (.65 + .80*pressure + .26*tuft) * (.08 + .92*cover));
    }, 88);
  }
}
