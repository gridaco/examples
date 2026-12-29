import { expect, test } from "bun:test";
import { readFileSync } from "node:fs";
import { resolve } from "node:path";
import { artworkKeys, pendingArtworkKeys } from "./artwork";
import { catalogFile, pendingKeys } from "./catalog";
import { inventory, plan, productionKeys, protectedAssets, readPins } from "./prune";

const day = 86_400_000;
const now = Date.UTC(2026, 4, 20);
const release = (letter: string) => ({ videoSha256: letter.repeat(64), bytes: 5242880 });
const item = (letter: string, modified = now - 90 * day) => ({
  key: `assets/${letter.repeat(64)}/film.mp4`,
  modified: new Date(modified).toISOString(),
  size: "5.0 MB",
});
const current = JSON.stringify({ "film-one": release("a") });
const localPins = (raw: string, extra?: string, required = ["film-one"]) =>
  protectedAssets(raw, extra, new Set([item("a").key]), new Set(), required).keys;
const pins = localPins(current);
const old = item("b");
const files = inventory(() => ({ items: [item("a"), old] }));
const manifest = resolve(import.meta.dir, "film/releases.json");
const catalog = readFileSync(catalogFile, "utf8");
const artwork = readFileSync(resolve(import.meta.dir, "../www/public/artwork.json"), "utf8");
const artworkUrl = "https://grida-examples.vercel.app/examples/artwork.json";

test("an old upload gets seven full days from its first unreferenced observation", () => {
  const first = plan(files, pins, {}, now);
  expect(first.eligible).toEqual([]);
  expect(first.pending[old.key].since).toBe(now);
  const almost = plan(files, pins, first.pending, now + 7 * day - 1);
  expect(almost.pending).toEqual(first.pending);
  expect(almost.eligible).toEqual([]);
  const expired = plan(files, pins, almost.pending, now + 7 * day);
  expect(expired.eligible).toEqual([old]);
  expect(expired.pending).toEqual({});
  // Losing local state must restart grace, never fall back to the upload date.
  expect(plan(files, pins, {}, now + 30 * day).eligible).toEqual([]);
});

test("shared and deployed pins win over expired timers and clear them on reuse", () => {
  const { pending } = plan(files, pins, {}, now);
  const shared = JSON.stringify({ "film-one": release("a"), "film-two": release("b"), "film-three": release("b") });
  const deployed = JSON.stringify({ "film-one": release("b") });
  for (const protectedSet of [
    localPins(shared),
    localPins(current, deployed),
  ]) {
    const reused = plan(files, protectedSet, pending, now + 8 * day);
    expect(reused).toEqual({ pending: {}, eligible: [] });
    expect(plan(files, pins, reused.pending, now + 9 * day).pending[old.key].since).toBe(now + 9 * day);
  }
});

test("replacement, disappearance and corrupt timestamps cannot inherit old grace", () => {
  const { pending } = plan(files, pins, {}, now);
  const updated = inventory(() => ({ items: [item("a"), item("b", now + day)] }));
  expect(plan(updated, pins, pending, now + 8 * day).pending[old.key].since).toBe(now + 8 * day);
  const missing = inventory(() => ({ items: [item("a")] }));
  expect(plan(missing, pins, pending, now + 8 * day)).toEqual({ pending: {}, eligible: [] });
  pending[old.key].since = 0;
  expect(plan(files, pins, pending, now + 8 * day).eligible).toEqual([]);
});

test("follow Tigris pages and consider only canonical release objects", () => {
  const unrelated = [
    "notes.txt", "assets/other/film.mp4", old.key + ".tmp",
    old.key.replace("assets/", "uploads/"), old.key.replace("film.mp4", "unrelated.zip"),
    old.key.replace("film.mp4", "captions.fr.vtt"), old.key.replace("film.mp4", "other.webp"),
  ].map(key => ({ ...old, key }));
  const scanned = inventory(token => token === "more"
    ? { items: [old] }
    : { items: [item("a"), ...unrelated], paginationToken: "more" });
  expect([...scanned.keys()]).toEqual([item("a").key, old.key]);
  expect(() => inventory(() => ({ items: [], paginationToken: "loop" }))).toThrow(/pagination/);
  expect(() => inventory(() => ({ items: [old, old] }))).toThrow(/duplicate/);
  expect(() => inventory(() => ({ items: [{ ...old, modified: "invalid" }] }))).toThrow(/Invalid/);
});

test("stop on missing current files, incomplete or invalid release manifests", () => {
  expect(() => plan(new Map(), pins, {}, now)).toThrow(/Missing live/);
  expect(() => plan(files, new Set(), {}, now)).toThrow(/No protected/);
  expect(() => localPins("{}", undefined, [])).toThrow(/Empty/);
  expect(() => localPins(current, "{}")).toThrow(/Empty/);
  expect(() => localPins(current, undefined, ["film-missing"])).toThrow(/Missing release/);
  expect(() => localPins('{"film-one":{"videoSha256":"bad","bytes":42}}')).toThrow(/SHA-256/);
  const different = JSON.stringify({ "film-two": { ...release("a"), bytes: 40 } });
  expect(() => localPins(current, different)).toThrow(/Conflicting/);
});

test("production and pending release assets share the seven-day grace period and reset on reuse", () => {
  const assets = ["project.zip", "thumbnail.webp", "preview.mp4", "still.webp", "captions.en.vtt"]
    .map(name => ({ ...old, key: old.key.replace("film.mp4", name) }));
  const [archive, thumbnail, preview, still, captions] = assets;
  const all = inventory(() => ({ items: [item("a"), old, ...assets] }));
  const first = plan(all, pins, {}, now);
  expect(plan(all, pins, first.pending, now + 7 * day).eligible).toEqual([old, ...assets]);

  const { keys } = protectedAssets(current, undefined, new Set([archive.key, thumbnail.key, still.key]),
    new Set([preview.key, thumbnail.key, captions.key]), ["film-one"]);
  expect(() => plan(files, keys, first.pending, now)).toThrow(/Missing live asset/);
  const used = plan(all, keys, first.pending, now + 8 * day);
  expect(used).toEqual({ eligible: [old], pending: {} });
  const again = plan(all, pins, used.pending, now + 9 * day);
  for (const asset of assets) expect(again.pending[asset.key].since).toBe(now + 9 * day);
});

test("both deployments protect their artwork even when the same film has different stills", async () => {
  const local = pendingArtworkKeys();
  const still = [...local].find(key => key.endsWith("/still.webp"))!;
  const liveArtwork = artwork.replaceAll(still.split("/")[1], "0".repeat(64));
  const live = artworkKeys(JSON.parse(liveArtwork));
  expect(live.has(still)).toBe(false);
  const { keys } = await readPins(manifest, undefined, async (url, init) => {
    expect(init.redirect).toBe("error");
    expect(init.cache).toBe("no-store");
    return new Response(url === artworkUrl ? liveArtwork : catalog);
  });
  for (const key of [...pendingKeys(), ...local, ...live]) expect(keys.has(key)).toBe(true);
});

test("extra rollback snapshots can include a catalog, artwork and legacy film releases", () => {
  const legacy = JSON.stringify({ "film-one": release("b") });
  const keys = localPins(current, catalog);
  const snapshots = protectedAssets(current, [catalog, artwork, legacy], pins, new Set(), ["film-one"]);
  expect(snapshots.keys).toEqual(new Set([...keys, ...pendingArtworkKeys(), old.key]));
  expect(() => localPins(current, '{"version":1,"films":{}}')).toThrow();
});

test("a valid catalog and extra snapshot cannot substitute for missing or invalid live artwork", async () => {
  for (const response of [
    new Response(null, { status: 404 }),
    new Response("<html>Fallback</html>"),
    new Response(catalog),
    new Response(artwork.replace(/"videoSha256": "[a-f0-9]{64}"/, '"videoSha256": "' + "f".repeat(64) + '"')),
    Response.json({ version: 1, assetBase: "https://examples.grida.co/", films: {} }),
  ]) {
    await expect(readPins(manifest, catalogFile, async url =>
      url === artworkUrl ? response : new Response(catalog))).rejects.toThrow();
  }
});

test("missing or malformed production registry blocks even a complete local release", async () => {
  await expect(productionKeys(async () => { throw new Error("Offline"); })).rejects.toThrow(/Offline/);
  for (const response of [
    new Response(null, { status: 404 }),
    new Response(null, { status: 503 }),
    new Response("<html>Fallback</html>"),
    Response.json({}),
    new Response(current),
  ]) {
    await expect(productionKeys(async () => response)).rejects.toThrow();
  }
  expect(() => protectedAssets(current, current, new Set(), pins, ["film-one"])).toThrow(/Empty production/);
});
