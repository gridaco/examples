import assert from "node:assert/strict";
import { execFileSync } from "node:child_process";
import { mkdirSync, mkdtempSync, renameSync, rmSync, statSync } from "node:fs";
import { join, resolve } from "node:path";
import { fastStart } from "./video";

export type GallerySpec = {
  name: string;
  shots: number[];
  preview: [number, number]; // zero-based, end exclusive
  fps: number;
  frames: number;
};

function validate({ name, shots, preview, fps, frames }: GallerySpec) {
  assert(typeof name === "string" && /^[a-z0-9]+(-[a-z0-9]+)*$/.test(name), "Invalid gallery name");
  assert(Number.isSafeInteger(fps) && fps > 0, "Invalid frame rate");
  assert(Number.isSafeInteger(frames) && frames > 0, "Invalid frame count");
  assert(Array.isArray(shots) && shots.length > 0, "Missing stills");
  assert(new Set(shots).size === shots.length, "Duplicate still frame");
  for (const frame of shots) {
    assert(Number.isSafeInteger(frame) && frame >= 0 && frame < frames, `Invalid still frame ${frame}`);
  }
  assert(Array.isArray(preview) && preview.length === 2, "Expected a preview range");
  const [start, end] = preview;
  assert(Number.isSafeInteger(start) && Number.isSafeInteger(end) &&
    start >= 0 && start < end && end <= frames && end - start <= fps * 5, "Invalid preview range");
}

function probe(file: string, count: boolean) {
  const args = count ? ["-count_frames"] : ["-select_streams", "v:0"];
  const json = execFileSync("ffprobe", ["-v", "error", "-protocol_whitelist", "file", ...args, "-show_streams", "-of", "json", file], { encoding: "utf8" });
  const { streams } = JSON.parse(json);
  assert.equal(streams.length, 1, `Expected one video stream in ${file}`);
  return streams[0];
}

function budget(file: string, limit: number) {
  const bytes = statSync(file).size;
  if (bytes > limit) console.warn(`${file} is ${bytes} bytes, above the ${limit} byte target`);
}

export function checkGallery(root: string, spec: GallerySpec): void {
  validate(spec);
  const { name, shots, preview: [start, end], fps } = spec;
  for (const frame of shots) {
    const file = resolve(root, "stills", `${name}-${frame}.webp`);
    const image = probe(file, true);
    assert(image.codec_name === "webp" && image.width === 1440 && image.height === 810 &&
      Number(image.nb_read_frames) === 1, `Expected a 1440×810 WebP still at ${file}`);
    budget(file, 150_000);
  }
  const file = resolve(root, "previews", `${name}.mp4`);
  const video = probe(file, true);
  assert(video.codec_name === "h264" && video.pix_fmt === "yuv420p" &&
    video.width === 960 && video.height === 540, `Expected a silent 960×540 H.264 preview at ${file}`);
  assert.equal(Number(video.nb_read_frames), end - start, `Wrong preview frame count in ${file}`);
  assert.equal(video.avg_frame_rate, `${fps}/1`, `Wrong preview rate in ${file}`);
  assert(fastStart(file), `Expected fast-start MP4 at ${file}`);
  budget(file, 500_000);
}

export function buildGallery(master: string, root: string, spec: GallerySpec): void {
  validate(spec);
  const { name, shots, preview: [start, end], fps, frames } = spec;
  const input = resolve(master);
  const source = probe(input, false);
  assert.equal(source.avg_frame_rate, `${fps}/1`, "Master frame rate disagrees with gallery");
  assert.equal(Number(source.nb_frames), frames, "Master frame count disagrees with gallery");

  // Validate the complete set before replacing any published files.
  mkdirSync(root, { recursive: true });
  const stage = mkdtempSync(join(root, ".gallery-"));
  try {
    for (const dir of ["stills", "previews"]) mkdirSync(join(stage, dir));
    const encode = (...args: string[]) => execFileSync("ffmpeg", [
      "-nostdin", "-v", "error", "-xerror", "-protocol_whitelist", "file", "-i", input, "-map", "0:v:0", "-map_metadata", "-1",
      "-map_chapters", "-1", "-an", ...args,
    ], { cwd: stage });
    // Decode once for all stills. Preserve the frame number through FFmpeg's image muxer.
    const select = shots.map(frame => `eq(n,${frame})`).join("+");
    const cwebp = Bun.which("cwebp");
    encode("-vf", `select='${select}',scale=1440:810:flags=lanczos`, "-frames:v", String(shots.length),
      "-fps_mode", "passthrough", "-enc_time_base", `1:${fps}`, "-f", "image2", "-frame_pts", "1",
      ...(cwebp ? ["%d.png"] : ["-c:v", "libwebp", "-quality", "82", `stills/${name}-%d.webp`]));
    if (cwebp) for (const frame of shots) {
      execFileSync(cwebp, ["-quiet", "-q", "82", `${frame}.png`, "-o", `stills/${name}-${frame}.webp`], { cwd: stage });
    }
    encode("-vf", `trim=start_frame=${start}:end_frame=${end},setpts=PTS-STARTPTS,scale=960:540:flags=lanczos`,
      "-r", String(fps), "-c:v", "libx264", "-preset", "slow", "-crf", "25", "-pix_fmt", "yuv420p",
      "-movflags", "+faststart", `previews/${name}.mp4`);
    checkGallery(stage, spec);
    for (const dir of ["stills", "previews"]) mkdirSync(join(root, dir), { recursive: true });
    for (const file of [...shots.map(frame => `stills/${name}-${frame}.webp`), `previews/${name}.mp4`]) {
      renameSync(join(stage, file), join(root, file));
    }
  } finally {
    rmSync(stage, { recursive: true, force: true });
  }
}
