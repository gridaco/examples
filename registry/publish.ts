import assert from "node:assert/strict";
import { execFileSync } from "node:child_process";
import { existsSync, mkdirSync, readFileSync, realpathSync, renameSync, statSync, writeFileSync } from "node:fs";
import { dirname, resolve } from "node:path";
import { parse } from "yaml";
import { site } from "../www/site.config";
import { asset, filmAsset, publishAsset, verify, type Filename, type Release } from "./cdn";
import { films, type Slug, type FilmConfig } from "./film/config";
import { checkGallery } from "./film/gallery";
import { output, sha256 } from "./film/prepare";
import { clearTimers } from "./prune";
import { artifact, catalogFile, entryAssets, parseLocalCatalog, type Entry } from "./catalog";
import { orderExamples } from "./order";
import { artworkAssets, artworkFile, checkGalleryPins, parseArtwork, type Artwork, type FilmArtwork } from "./artwork";

const root = resolve(import.meta.dir, "..");
const read = (path: string) => readFileSync(path, "utf8");
const git = (...args: string[]) => execFileSync("git", args, { cwd: root, encoding: "utf8" });

function runtime() {
  const binary = process.env.NOTHING_BIN;
  assert(binary, "Set NOTHING_BIN to the released Nothing npm package's native executable");
  const path = realpathSync(binary);
  const { name, version } = JSON.parse(read(resolve(dirname(path), "../package.json")));
  assert.match(name, /^@nothing-sdk\/runtime-/);
  assert.match(version, /^\d+\.\d+\.\d+$/);
  return { path, version };
}

type Selection = { entry: Entry; artwork: FilmArtwork };

async function prepareEntry(slug: Slug, revision: string, stage: string, release: Release,
  uploads: Map<string, string>, prior?: Selection): Promise<Selection> {
  const { path: binary, version } = runtime();
  const config: FilmConfig = films[slug];
  const { name, shots, frames, fps, cover, subfolder, entrypoint } = config;
  const path = subfolder ? slug + "/" + subfolder : slug;
  const readme = git("show", `${revision}:${slug}/README.md`);
  const match = /^---\r?\n([\s\S]+?)\r?\n---\r?\n/.exec(readme);
  assert(match, `Missing front matter for ${slug}`);
  const data = parse(match[1]);
  assert.equal(data.slug, slug);
  const dir = output(slug);
  mkdirSync(dir, { recursive: true });
  execFileSync("python3", [resolve(root, "registry/film/package.py"), revision, path, resolve(stage, slug),
    resolve(dir, "pending.zip"), entrypoint, binary, String(fps), String(frames)], { cwd: root, stdio: "inherit" });
  renameSync(resolve(dir, "pending.zip"), resolve(dir, "project.zip"));
  async function local(filename: Filename, source = resolve(dir, filename)) {
    const file = asset(filename, await sha256(source), statSync(source).size);
    uploads.set(file.key, source);
    return artifact(file);
  }

  const gallery = resolve(dir, "gallery");
  let thumbnail, preview;
  const artwork: FilmArtwork = { videoSha256: release.videoSha256, stills: {} };
  if (existsSync(gallery)) {
    checkGallery(gallery, { ...config, shots: shots.map(([frame]) => frame) });
    const still = (frame: number) => resolve(gallery, "stills", `${name}-${frame}.webp`);
    thumbnail = await local("thumbnail.webp", still(cover));
    preview = await local("preview.mp4", resolve(gallery, "previews", `${name}.mp4`));
    for (const [frame] of shots) {
      if (frame !== cover) artwork.stills[frame] = await local("still.webp", still(frame));
    }
  } else {
    // A project-only update can reuse the last verified gallery on a clean checkout.
    assert(prior && prior.artwork.videoSha256 === release.videoSha256,
      `Run bun run registry gallery ${slug} <master.mp4> for this cut`);
    ({ thumbnail, preview } = prior.entry);
    artwork.stills = prior.artwork.stills;
  }
  if (config.subtitleSource) {
    const source = git("show", `${revision}:${slug}/${config.subtitleSource}`);
    const track = execFileSync("ffmpeg", [
      "-v", "error", "-xerror", "-f", "srt", "-i", "-", "-map", "0:s:0", "-f", "webvtt", "-",
    ], { input: source, encoding: "utf8" });
    assert(track.startsWith("WEBVTT") && track.includes("-->") &&
      track.split("-->").length === source.split("-->").length, "Caption conversion lost cues");
    writeFileSync(resolve(dir, "captions.en.vtt"), track);
    artwork.captions = await local("captions.en.vtt");
  }
  const entry: Entry = {
    id: slug, type: "film", name: data.name, description: data.description, tags: data.tags,
    source: { repository: site.repository, revision, path },
    entrypoint, runtime: { name: "nothing", testedVersion: version },
    project: await local("project.zip"), thumbnail, preview,
    film: { width: 1920, height: 1080, fps, frames, video: artifact(filmAsset(release)) },
  };
  return { entry, artwork };
}

const snapshot = (path: string) => existsSync(path) ? read(path) : undefined;

export async function publishRegistry(ref: string, stage: string, slugs: Slug[], apply: boolean) {
  const revision = git("rev-parse", "--verify", "--end-of-options", ref + "^{commit}").trim();
  const manifest = resolve(root, "registry/film/releases.json");
  const releasesBefore = read(manifest);
  const releases: Record<string, Release> = JSON.parse(releasesBefore);
  const indexBefore = snapshot(catalogFile);
  const artBefore = snapshot(artworkFile);
  const previous = indexBefore ? parseLocalCatalog(JSON.parse(indexBefore)).examples : [];
  const oldArt = artBefore ? parseArtwork(JSON.parse(artBefore)).films : {};
  const all = Object.keys(films) as Slug[];
  const selected = new Set(slugs.length ? slugs : all);
  const examples: Entry[] = [];
  const artwork: Artwork = { version: 1, assetBase: site.media + "/", films: {} };
  const uploads = new Map<string, string>();
  for (const slug of all) {
    const old = previous.find(item => item.id === slug);
    const prior = old && oldArt[slug] ? { entry: old, artwork: oldArt[slug] } : undefined;
    const item = selected.has(slug)
      ? await prepareEntry(slug, revision, stage, releases[slug], uploads, prior) : prior;
    assert(item, `Missing pins for ${slug}. Include it in this publish.`);
    assert.deepEqual(item.entry.film.video, artifact(filmAsset(releases[slug])), `Republish ${slug} with the new video`);
    examples.push(item.entry);
    artwork.films[slug] = item.artwork;
  }
  const catalog = parseLocalCatalog({ schemaVersion: 1, assetBase: site.media + "/", examples });
  catalog.examples = orderExamples(catalog.examples);
  checkGalleryPins(catalog, parseArtwork(artwork));
  const files = new Map([...examples.flatMap(entryAssets), ...Object.values(artwork.films).flatMap(artworkAssets)]
    .map(file => [file.key, file]));
  for (const file of files.values()) console.log(`${file.bytes} bytes  ${file.url}`);

  const documents = [
    { path: catalogFile, before: indexBefore, plan: "registry.json", data: catalog },
    { path: artworkFile, before: artBefore, plan: "artwork.json", data: artwork },
  ].map(({ path, before, plan, data }) => ({
    path, before, plan: resolve(root, ".media", plan), next: JSON.stringify(data, null, 2) + "\n",
  }));
  if (!apply) {
    for (const { plan, next } of documents) writeFileSync(plan, next);
    return console.log("Dry run. Review .media/registry.json, artwork.json and each project.zip before repeating with --apply.");
  }
  for (const { plan, next } of documents) {
    assert(snapshot(plan) === next, "Pins differ from dry run. Review a new dry run first.");
  }
  const oldFiles = [...previous.flatMap(entryAssets), ...Object.values(oldArt).flatMap(artworkAssets)];
  clearTimers([...oldFiles.map(file => file.key), ...files.keys()]);
  for (const file of files.values()) {
    const source = uploads.get(file.key);
    if (source) await publishAsset(source, file);
    else await verify(file, true);
  }
  assert(read(manifest) === releasesBefore && documents.every(doc => snapshot(doc.path) === doc.before),
    "Release pins changed during publish. Try again.");
  // Deploy both JSON files in one website release, only after all objects verify.
  for (const { path, before, next } of documents) {
    if (next === before) continue;
    const tmp = path + "." + process.pid + ".tmp";
    writeFileSync(tmp, next, { flag: "wx" });
    renameSync(tmp, path);
  }
  console.log("Verified registry and artwork. Review both sets of pins before deploying www.");
}
