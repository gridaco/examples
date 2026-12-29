import assert from "node:assert/strict";
import { execFileSync } from "node:child_process";
import { createHash } from "node:crypto";
import { existsSync, mkdirSync, readFileSync, renameSync, statSync, writeFileSync } from "node:fs";
import { resolve } from "node:path";
import { films, type Slug, type FilmConfig } from "./config";
import { validateFilm } from "./video";

const root = resolve(import.meta.dir, "../..");
export const output = (slug: Slug) => resolve(root, ".media", slug);
const captionFile = (slug: Slug, path: string) => resolve(root, slug, path);

export async function sha256(file: string) {
  const hash = createHash("sha256");
  for await (const chunk of Bun.file(file).stream()) hash.update(chunk);
  return hash.digest("hex");
}

const encoder = [
  "-map_metadata", "-1", "-map_chapters", "-1",
  "-c:v", "libx264", "-preset", "medium", "-crf", "23",
  "-maxrate", "3500k", "-bufsize", "7000k", "-threads:v", "5",
  "-pix_fmt", "yuv420p", "-fps_mode", "passthrough",
  "-movflags", "+faststart", "-movie_timescale", "48000",
];
const ffmpeg = (...args: string[]) => execFileSync("ffmpeg", [
  "-v", "error", "-nostdin", "-xerror", "-protocol_whitelist", "file", ...args,
]);

function cues(file: string) {
  return ffmpeg("-i", file, "-map", "0:s:0", "-f", "srt", "-");
}

function settings(slug: Slug) {
  const film: FilmConfig = films[slug];
  const subtitles = film.subtitleSource && captionFile(slug, film.subtitleSource);
  const options = [
    "-map", "0:v:0", ...encoder, "-g", String(4 * film.fps),
    ...(film.silent ? ["-an"] : ["-map", "0:a:0", "-c:a", "aac", "-b:a", "128k", "-ar", "48000", "-ac", "2"]),
    ...(subtitles ? ["-map", "1:s:0", "-c:s", "mov_text", "-metadata:s:s:0", "language=eng", "-disposition:s:0", "default"] : []),
  ];
  const spec = { frames: film.frames, fps: film.fps, silent: film.silent, captions: !!subtitles };
  const recipe = createHash("sha256").update(JSON.stringify({ slug, spec, options }))
    .update(subtitles ? readFileSync(subtitles) : "").digest("hex");
  return { subtitles, options, spec, recipe };
}

async function inspect(slug: Slug, path: string) {
  const { subtitles, spec } = settings(slug);
  validateFilm(path, spec);
  if (subtitles) {
    const expected = cues(subtitles);
    assert(expected.includes("-->") && cues(path).equals(expected), "Embedded captions differ from the project");
  }
  return { videoSha256: await sha256(path), bytes: statSync(path).size };
}

export async function prepare(slug: Slug, master: string, dir = output(slug)) {
  const video = resolve(dir, "film.mp4");
  const pending = resolve(dir, "pending.mp4");
  const receipt = resolve(dir, "prepared.json");
  const { subtitles, options, recipe } = settings(slug);
  const input = resolve(master);
  assert(statSync(input).isFile() && !input.startsWith(dir + "/"), "Supply a separate local master file");
  const masterSha256 = await sha256(input);
  const version = execFileSync("ffmpeg", ["-version"], { encoding: "utf8" }).split("\n")[0];
  if (existsSync(receipt)) {
    const cache = JSON.parse(readFileSync(receipt, "utf8"));
    if (cache.masterSha256 === masterSha256 && cache.recipe === recipe && cache.version === version &&
        existsSync(video) && await sha256(video) === cache.release.videoSha256) {
      console.log(`Reusing ${video}`);
      return checkPrepared(slug, dir);
    }
  }

  mkdirSync(dir, { recursive: true });
  console.log(`Encoding ${slug} from ${input}`);
  ffmpeg("-y", "-threads", "3", "-i", input, ...(subtitles ? ["-i", subtitles] : []), ...options, pending);
  const release = await inspect(slug, pending);
  renameSync(pending, video);
  writeFileSync(receipt, JSON.stringify({ masterSha256, recipe, version, release }, null, 2) + "\n");
  console.log(`Ready to review at ${video}`);
  return release;
}

// Repeat the checks at publish time so the operator reviews exactly what goes live.
export async function checkPrepared(slug: Slug, dir = output(slug)) {
  const receipt = JSON.parse(readFileSync(resolve(dir, "prepared.json"), "utf8"));
  assert.equal(receipt.recipe, settings(slug).recipe, "Encoding settings or captions changed. Prepare again.");
  const release = await inspect(slug, resolve(dir, "film.mp4"));
  // Old receipts may list extra files. Only the reviewed MP4 is published.
  assert(release.videoSha256 === receipt.release.videoSha256 && release.bytes === receipt.release.bytes,
    "Prepared files changed. Prepare again.");
  return release;
}
