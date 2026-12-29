import assert from "node:assert/strict";
import { execFileSync } from "node:child_process";
import { existsSync, mkdirSync, readFileSync, renameSync, rmdirSync, writeFileSync } from "node:fs";
import { resolve } from "node:path";
import { bucket, filmAsset, verify, type Release } from "./cdn";
import { films } from "./film/config";
import { parseLocalCatalog, pendingKeys, registryKeys } from "./catalog";
import { artworkKeys, checkDeployment, parseArtwork, pendingArtworkKeys } from "./artwork";
import { standalone } from "../www/site.config";

const grace = 7 * 24 * 60 * 60 * 1000;
const managed = /^assets\/[a-f0-9]{64}\/(?:film\.mp4|preview\.mp4|thumbnail\.webp|project\.zip|still\.webp|captions\.en\.vtt)$/;
const local = resolve(import.meta.dir, "../.media");
const stateFile = resolve(local, "prune.json");
type Observation = { since: number; modified: number };
type State = Record<string, Observation>;
type Item = { key: string; size: string; modified: string };
type Page = { items: Item[]; paginationToken?: string };
type Pins = Map<string, ReturnType<typeof filmAsset>>;
type Request = (url: string, init: RequestInit) => Promise<Response>;
type Snapshots = string | string[] | undefined;

// Serialize mutations on the publisher, including the final manifest switch.
export async function exclusive(run: () => Promise<void>) {
  mkdirSync(local, { recursive: true });
  const lock = resolve(local, "publisher.lock");
  mkdirSync(lock);
  try {
    await run();
  } finally {
    rmdirSync(lock);
  }
}

function state(): State {
  if (!existsSync(stateFile)) return {};
  const marks = JSON.parse(readFileSync(stateFile, "utf8"));
  assert(marks && typeof marks === "object" && !Array.isArray(marks), "Invalid prune state");
  return marks;
}

function save(marks: State) {
  const tmp = stateFile + ".tmp";
  writeFileSync(tmp, JSON.stringify(marks, null, 2) + "\n");
  renameSync(tmp, stateFile);
}

// A rollback can reuse an old object without changing its upload date.
export function clearTimers(keys: Iterable<string>) {
  if (!existsSync(stateFile)) return;
  const marks = state();
  let changed = false;
  for (const key of keys) {
    if (Object.hasOwn(marks, key)) {
      delete marks[key];
      changed = true;
    }
  }
  if (changed) save(marks);
}

function objects(...args: string[]) {
  return JSON.parse(execFileSync("tigris", ["objects", ...args, "--json"], {
    encoding: "utf8", maxBuffer: 4 * 1024 * 1024,
  }));
}

export function inventory(page: (token?: string) => Page = token =>
  objects("list", bucket, "--prefix", "assets/", ...(token ? ["--pt", token] : []))) {
  const files = new Map<string, Item>();
  const seen = new Set<string>();
  let token: string | undefined;
  do {
    const result = page(token);
    assert(Array.isArray(result.items), "Incomplete Tigris inventory");
    for (const item of result.items) {
      assert(typeof item.key === "string", "Invalid object key");
      if (!managed.test(item.key)) continue;
      assert(!files.has(item.key) && typeof item.size === "string" && Number.isFinite(Date.parse(item.modified)),
        `Invalid or duplicate inventory entry: ${item.key}`);
      files.set(item.key, item);
    }
    token = result.paginationToken;
    if (token != null) {
      assert(typeof token === "string" && token.length && !seen.has(token), "Invalid Tigris pagination");
      seen.add(token);
    }
  } while (token);
  return files;
}

async function production(path: string, request: Request) {
  const url = standalone(path);
  const response = await request(url, {
    cache: "no-store", headers: { "Cache-Control": "no-cache" },
    redirect: "error", signal: AbortSignal.timeout(15_000),
  });
  assert.equal(response.status, 200, `Production manifest at ${url} returned ${response.status}`);
  return response.json();
}

export async function productionKeys(request: Request = fetch) {
  return registryKeys(await production("/registry/v1/index.json", request));
}

function snapshots(value: Snapshots) {
  return value === undefined ? [] : Array.isArray(value) ? value : [value];
}

// A checkout can be ahead of production. No snapshot may replace either live manifest.
export async function readPins(manifest: string, deployed: Snapshots, request: Request = fetch) {
  const [index, art] = await Promise.all([
    production("/registry/v1/index.json", request).then(parseLocalCatalog),
    production("/artwork.json", request).then(parseArtwork),
  ]);
  checkDeployment(index, art);
  const live = registryKeys(index);
  const artwork = artworkKeys(art);
  assert(live.size && artwork.size, "Missing production registry or artwork");
  const pending = pendingKeys();
  const localArtwork = pendingArtworkKeys();
  assert(pending.size && localArtwork.size, "Missing local registry or artwork");
  const extra = snapshots(deployed).map(path => readFileSync(path, "utf8"));
  return protectedAssets(readFileSync(manifest, "utf8"), extra,
    new Set([...live, ...artwork]), new Set([...pending, ...localArtwork]));
}

export function protectedAssets(current: string, deployed: Snapshots,
  live: Set<string>, pending: Set<string>, required = Object.keys(films)) {
  assert(live.size, "Empty production registry");
  const keys = new Set([...live, ...pending]);
  const videos: Pins = new Map();
  function addReleases(releases: Record<string, Release>, expected: string[]) {
    assert(releases && !Array.isArray(releases) && Object.keys(releases).length, "Empty release manifest");
    for (const slug of expected) assert(Object.hasOwn(releases, slug), `Missing release: ${slug}`);
    for (const [slug, release] of Object.entries(releases)) {
      assert(/^film-[a-z0-9]+(-[a-z0-9]+)*$/.test(slug), `Bad slug: ${slug}`);
      const file = filmAsset(release);
      assert(!videos.has(file.key) || videos.get(file.key)?.bytes === file.bytes, "Conflicting film sizes");
      videos.set(file.key, file);
      keys.add(file.key);
    }
  }
  addReleases(JSON.parse(current), required);
  for (const raw of snapshots(deployed)) {
    const extra = JSON.parse(raw);
    if (Object.keys(extra).every(slug => slug.startsWith("film-"))) {
      addReleases(extra, []);
      continue;
    }
    const extraKeys = Object.hasOwn(extra, "schemaVersion") ? registryKeys(extra) : artworkKeys(extra);
    assert(extraKeys.size, "Empty deployment snapshot");
    for (const key of extraKeys) keys.add(key);
  }
  return { keys, videos };
}

export function plan(files: Map<string, Item>, pins: Set<string>, previous: State, now: number) {
  assert(pins.size, "No protected releases");
  for (const key of pins) assert(files.has(key), `Missing live asset: ${key}`);
  const pending: State = {};
  const eligible: Item[] = [];
  for (const item of files.values()) {
    const { key } = item;
    if (!managed.test(key) || pins.has(key)) continue;
    const prior = previous[key];
    const modified = Date.parse(item.modified);
    // Object age alone never proves seven days without a reference.
    const since = prior?.modified === modified && Number.isSafeInteger(prior.since) &&
      prior.since >= modified && prior.since <= now ? prior.since : now;
    if (now - since >= grace) eligible.push(item);
    else pending[key] = { since, modified };
  }
  return { pending, eligible };
}

function remove(key: string) {
  assert(managed.test(key), "Refusing unmanaged key");
  const result = objects("delete", bucket, key, "--yes");
  assert(!result.errors?.length && result.deleted?.some((item: Item) => item.key === key),
    `Tigris did not confirm deletion: ${key}`);
  console.log(`Deleted ${key}`);
}

export async function prune(manifest: string, deployed: Snapshots, apply: boolean) {
  const scan = async () => {
    const pins = await readPins(manifest, deployed);
    // Persist re-use even if another object fails verification or deletion later.
    if (apply) clearTimers(pins.keys);
    return pins;
  };
  const pins = await scan();
  const files = inventory();
  const previous = state();
  const { pending, eligible } = plan(files, pins.keys, previous, Date.now());
  for (const [key, { since }] of Object.entries(pending)) {
    const status = !apply && previous[key]?.since !== since
      ? "Would start 7-day grace" : `Wait until ${new Date(since + grace).toISOString()}`;
    console.log(`${status}  ${key}`);
  }
  for (const { key, size } of eligible) console.log(`Eligible  ${size}  ${key}`);
  console.log(`${pins.keys.size} protected, ${Object.keys(pending).length} waiting, ${eligible.length} eligible`);
  if (!apply) return console.log("Dry run. Use --apply to record first sightings and delete eligible assets.");

  if (eligible.length) {
    for (const file of pins.videos.values()) await verify(file, false);
    const fresh = inventory();
    assert.deepEqual(fresh, files, "Inventory changed. Run prune again.");
  }
  const recheck = async () => assert.deepEqual(await scan(), pins, "Release references changed. Run prune again.");
  for (const { key } of eligible) {
    await recheck();
    remove(key);
  }
  await recheck();
  if (existsSync(stateFile) || Object.keys(pending).length) save(pending);
}
