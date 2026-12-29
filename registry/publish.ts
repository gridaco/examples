import assert from "node:assert/strict";
import { execFileSync } from "node:child_process";
import { copyFileSync, existsSync, mkdirSync, readFileSync, realpathSync, renameSync, statSync, writeFileSync } from "node:fs";
import { dirname, resolve } from "node:path";
import { parse } from "yaml";
import { site } from "../www/site.config";
import { asset, filmAsset, publishAsset, verify, type Filename, type Release } from "./cdn";
import { films, type Slug, type FilmConfig } from "./film/config";
import { checkGallery } from "./film/gallery";
import { output, sha256 } from "./film/prepare";
import { clearTimers } from "./prune";
import { artifact, catalogFile, entryAssets, parseCatalog, registryKeys, type Entry } from "./catalog";

const root = resolve(import.meta.dir, "..");
const web = resolve(root, "www/public");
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

async function prepareEntry(slug: Slug, revision: string, stage: string, release: Release): Promise<Entry> {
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
  checkGallery(web, { ...config, shots: shots.map(([frame]) => frame) });
  copyFileSync(resolve(web, `stills/${name}-${cover}.webp`), resolve(dir, "thumbnail.webp"));
  copyFileSync(resolve(web, `previews/${name}.mp4`), resolve(dir, "preview.mp4"));
  execFileSync("python3", [resolve(root, "registry/film/package.py"), revision, path, resolve(stage, slug),
    resolve(dir, "pending.zip"), entrypoint, binary, String(fps), String(frames)], { cwd: root, stdio: "inherit" });
  renameSync(resolve(dir, "pending.zip"), resolve(dir, "project.zip"));
  async function local(filename: Filename) {
    const file = resolve(dir, filename);
    return artifact(asset(filename, await sha256(file), statSync(file).size));
  }
  return {
    id: slug, type: "film", name: data.name, description: data.description, tags: data.tags,
    source: { repository: site.repository, revision, path },
    entrypoint, runtime: { name: "nothing", testedVersion: version },
    project: await local("project.zip"),
    thumbnail: await local("thumbnail.webp"),
    preview: await local("preview.mp4"),
    film: { width: 1920, height: 1080, fps, frames, video: artifact(filmAsset(release)) },
  };
}

export async function publishRegistry(ref: string, stage: string, slugs: Slug[], apply: boolean) {
  const revision = git("rev-parse", "--verify", "--end-of-options", ref + "^{commit}").trim();
  const manifest = resolve(root, "registry/film/releases.json");
  const snapshot = read(manifest);
  const releases: Record<string, Release> = JSON.parse(snapshot);
  const current = () => existsSync(catalogFile) ? read(catalogFile) : undefined;
  const before = current();
  const previous = before ? parseCatalog(JSON.parse(before)).examples : [];
  const all = Object.keys(films) as Slug[];
  const selected = new Set(slugs.length ? slugs : all);
  const examples: Entry[] = [];
  const uploads = new Map<string, string>();
  for (const slug of all) {
    const entry = selected.has(slug) ? await prepareEntry(slug, revision, stage, releases[slug])
      : previous.find(item => item.id === slug);
    assert(entry, `Missing registry entry for ${slug}. Include it in this publish.`);
    assert.deepEqual(entry.film.video, artifact(filmAsset(releases[slug])), `Republish ${slug} with the new video`);
    examples.push(entry);
    if (selected.has(slug)) {
      for (const file of entryAssets(entry)) {
        if (file.name !== "film.mp4") uploads.set(file.key, output(slug));
        console.log(`${file.bytes} bytes  ${file.url}`);
      }
    }
  }
  const catalog = { schemaVersion: 1, assetBase: site.media + "/", examples };
  const keys = registryKeys(catalog);
  const next = JSON.stringify(catalog, null, 2) + "\n";
  const plan = resolve(root, ".media/registry.json");
  if (!apply) {
    writeFileSync(plan, next);
    return console.log("Dry run. Review .media/registry.json and each project.zip before repeating with --apply.");
  }
  assert(existsSync(plan) && read(plan) === next, "Registry differs from dry run. Review a new dry run first.");
  clearTimers([...(before ? registryKeys(JSON.parse(before)) : []), ...keys]);
  for (const file of examples.flatMap(entryAssets)) {
    const dir = uploads.get(file.key);
    if (dir) await publishAsset(dir, file);
    else await verify(file, true);
  }
  assert(current() === before && read(manifest) === snapshot, "Release pins changed during publish. Try again.");
  if (next !== before) {
    const tmp = catalogFile + "." + process.pid + ".tmp";
    writeFileSync(tmp, next, { flag: "wx" });
    renameSync(tmp, catalogFile);
  }
  console.log("Verified registry. Review www/public/registry/v1/index.json before deploying www.");
}
