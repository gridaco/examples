// Rebuild the brush tips beside this file with Node 22 or later.
// Each strip is a brush dragged over paper at constant pressure. The NCF
// paths supply the gesture, changes of pressure and colour for each mark.
import { writeFileSync } from "node:fs";
import { crc32, deflateSync } from "node:zlib";

let seed = 7321;
function random() {
  seed = (Math.imul(seed, 22695477) + 1) >>> 0;
  return seed / 4294967296;
}

const clamp = x => Math.min(1, Math.max(0, x));

function stroke(name, width, height, load, softness, split) {
  const alpha = new Float32Array(width * height);
  // Overlapping tufts follow the same slight changes of direction.
  for (let i = 0; i < height * 2.3; i++) {
    const lateral = random() * 2 - 1;
    const edge = Math.abs(lateral);
    const reach = 1 - Math.pow(edge, 6) * 0.18;
    const spread = 0.45 + random() * 1.6;
    const start = Math.floor(width * (1 - reach + random() ** 3 * 0.085));
    const end = width * (reach - random() ** 3 * (split * 0.32 + 0.065));
    const strength = load * (0.25 + random() * 0.95)
      * clamp((1 - edge) / softness);
    let ink = random();
    let drift = 0;
    for (let x = start; x < end; x++) {
      const u = x / width;
      drift = 0.98 * drift + 0.19 * (random() - 0.5);
      ink = clamp(ink + (random() - 0.48) * 0.3);
      const bend = Math.sin(u * 9 + 1.5 * lateral) * 0.013
        + Math.sin(u * 20 - lateral * 4) * 0.005;
      const y = height * (0.5 + lateral * 0.46 + bend) + drift;
      const amount = strength * clamp((ink - split * (u + 0.05)) * 1.9);
      for (let j = Math.ceil(y - spread); j <= y + spread; j++) {
        if (j < 0 || j >= height) continue;
        const a = clamp(amount * (1 - Math.abs(y - j) / spread));
        const at = width * j + x;
        alpha[at] += (1 - alpha[at]) * a;
      }
    }
  }
  saveTip(name, width, height, alpha, split);
}

// A soft, dry flat laid on its side. Neighbouring bristles pull in the
// same direction but lose their pigment at different points on the paper.
function scumble(name, width, height) {
  const alpha = new Float32Array(width * height);
  const smooth = t => t * t * (3 - 2 * t);
  const noise = (dx, dy) => {
    const stride = Math.ceil(width / dx) + 1;
    const points = Float32Array.from(
      { length: stride * (Math.ceil(height / dy) + 1) }, random
    );
    return (x, y) => {
      const i = Math.floor(x / dx);
      const j = Math.floor(y / dy);
      const u = smooth(x / dx - i);
      const v = smooth(y / dy - j);
      const row = k => points[k] * (1 - u) + points[k + 1] * u;
      return row(j * stride + i) * (1 - v) + row((j + 1) * stride + i) * v;
    };
  };
  const load = noise(92, 45);
  const drag = noise(54, 5);
  const tuft = noise(28, 1.8);
  const fibre = noise(5.2, 2.2);

  for (let y = 0; y < height; y++) {
    for (let x = 0; x < width; x++) {
      const u = 2 * x / width - 1;
      const v = 2 * y / height - 1;
      const bend = 0.025 * Math.sin(6 * u + v) + 0.017 * Math.sin(13 * u + 4 * v);
      const j = height * (0.5 + 0.45 * (v + bend));
      const rim = clamp(1 - u * u - v * v);
      const ink = 0.54 + 0.43 * (load(x, j) - 0.5)
        + 0.58 * (drag(x, j) - 0.5) + 0.56 * (tuft(x, j) - 0.5);
      const grain = 0.44 * (fibre(x, j) - 0.5) + 0.23 * (random() - 0.5);
      alpha[y * width + x] = clamp(rim ** 2.15 * (ink + grain));
    }
  }
  saveTip(name, width, height, alpha, 0.13);
}

function saveTip(name, width, height, alpha, split) {
  // Each palette entry is white. Its index is the exact 8-bit opacity.
  // Leave the first byte of each scanline at zero (PNG filter None).
  const palette = Buffer.alloc(256 * 3, 255);
  const opacity = Buffer.from(Array.from({ length: 256 }, (_, i) => i));
  const pixels = Buffer.alloc(height * (1 + width));
  for (let i = 0; i < alpha.length; i++) {
    const pos = 1 + i + Math.floor(i / width);
    const tooth = 1.12 - random() ** 4 * (0.54 + split * 0.43);
    pixels[pos] = Math.round(clamp(alpha[i] * tooth) * 255);
  }
  const header = Buffer.alloc(13);
  header.writeUInt32BE(width);
  header.writeUInt32BE(height, 4);
  header[8] = 8;
  header[9] = 3; // Indexed colour.
  writeFileSync(new URL(name + ".png", import.meta.url), Buffer.concat([
    Buffer.from("89504e470d0a1a0a", "hex"),
    chunk("IHDR", header), chunk("PLTE", palette), chunk("tRNS", opacity),
    chunk("IDAT", deflateSync(pixels, { level: 9 })), chunk("IEND", Buffer.alloc(0))
  ]));
}

function chunk(tag, data) {
  const record = Buffer.alloc(data.length + 12);
  record.writeUInt32BE(data.length);
  record.write(tag, 4, "ascii");
  data.copy(record, 8);
  record.writeUInt32BE(crc32(record.subarray(4, -4)), data.length + 8);
  return record;
}

stroke("filbert", 416, 84, 1.8, 0.43, 0.17);
stroke("drag", 640, 110, 1.25, 0.68, 0.72);
stroke("wash", 960, 320, 0.66, 0.72, 0.18);
scumble("scumble", 664, 344);
