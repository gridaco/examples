import assert from "node:assert/strict";
import { readFileSync, renameSync, writeFileSync } from "node:fs";
import { resolve } from "node:path";
import { filmAsset, publishAsset, verify, type Release } from "./cdn";
import { films, type FilmConfig, type Slug } from "./film/config";
import { buildGallery } from "./film/gallery";
import { checkPrepared, output, prepare } from "./film/prepare";
import { clearTimers, exclusive, prune } from "./prune";
import { publishRegistry } from "./publish";
import { catalogFile, entryAssets, parseLocalCatalog } from "./catalog";
import { checkOrder, orderExamples } from "./order";
import { artworkAssets, artworkFile, checkGalleryPins, parseArtwork } from "./artwork";

const manifest = resolve(import.meta.dir, "film/releases.json");
const usage = `bun run registry prepare <slug> <master.mp4>
bun run registry gallery <slug> <master.mp4>
bun run registry publish-video <slug>... [--apply]
bun run registry publish <revision> <staging-directory> [slug...] [--apply]
bun run registry prune [--deployed <releases.json|index.json|artwork.json>]... [--apply]
bun run registry check [--full]
bun run registry order
bun run registry check-gallery`;

function film(value: string): Slug {
  assert(Object.hasOwn(films, value), `Unknown film: ${value}`);
  return value as Slug;
}

function gallerySpec(config: FilmConfig) {
  return { ...config, shots: config.shots.map(([frame]) => frame) };
}

async function publishVideo(slugs: Slug[], apply: boolean) {
  const before = readFileSync(manifest, "utf8");
  const previous: Record<string, Release> = JSON.parse(before);
  const releases = { ...previous };
  for (const slug of slugs) {
    const release = await checkPrepared(slug);
    releases[slug] = release;
    console.log(`${slug} (${release.bytes} bytes)`);
    console.log(filmAsset(release).url);
  }
  if (!apply) {
    console.log("Dry run. Review .media/<slug>/film.mp4 and repeat with --apply to publish.");
    return;
  }

  // Protect both sides of the switch, even when a film was re-pinned between scans.
  clearTimers([...Object.values(previous), ...Object.values(releases)].map(release => filmAsset(release).key));
  for (const slug of slugs) await publishAsset(resolve(output(slug), "film.mp4"), filmAsset(releases[slug]));

  // Move all requested pins together, only after every public checksum matched.
  assert.equal(readFileSync(manifest, "utf8"), before, "Releases changed during publish. Run again.");
  const after = JSON.stringify(releases, null, 2) + "\n";
  if (after !== before) {
    const tmp = manifest + "." + process.pid + ".tmp";
    writeFileSync(tmp, after, { flag: "wx" });
    renameSync(tmp, manifest);
    console.log("Updated registry/film/releases.json");
  }
}

async function main([command, ...args]: string[]) {
  if (!command || command === "--help") return console.log(usage);
  if (command === "order" && !args.length) {
    return exclusive(async () => {
      const before = readFileSync(catalogFile, "utf8");
      const catalog = parseLocalCatalog(JSON.parse(before));
      catalog.examples = orderExamples(catalog.examples);
      const after = JSON.stringify(catalog, null, 2) + "\n";
      if (after === before) return;
      const tmp = catalogFile + "." + process.pid + ".tmp";
      writeFileSync(tmp, after, { flag: "wx" });
      renameSync(tmp, catalogFile);
      console.log("Updated registry catalog order");
    });
  }
  if (command === "check-gallery" && !args.length) {
    const catalog = parseLocalCatalog(JSON.parse(readFileSync(catalogFile, "utf8")));
    checkOrder(catalog.examples);
    checkGalleryPins(catalog, parseArtwork(JSON.parse(readFileSync(artworkFile, "utf8"))));
    return console.log("Verified gallery pins");
  }
  if (command === "check" && (!args.length || args.join(" ") === "--full")) {
    const releases: Record<string, Release> = JSON.parse(readFileSync(manifest, "utf8"));
    const catalog = parseLocalCatalog(JSON.parse(readFileSync(catalogFile, "utf8")));
    checkOrder(catalog.examples);
    const artwork = parseArtwork(JSON.parse(readFileSync(artworkFile, "utf8")));
    const files = [...Object.values(releases).map(filmAsset), ...catalog.examples.flatMap(entryAssets),
      ...Object.values(artwork.films).flatMap(artworkAssets)];
    for (const file of new Map(files.map(file => [file.key, file])).values()) {
      await verify(file, args.length > 0);
    }
    return;
  }
  const apply = args.at(-1) === "--apply";
  if (apply) args.pop();
  if (command === "publish" && args.length >= 2) {
    return exclusive(() => publishRegistry(args[0], args[1], args.slice(2).map(film), apply));
  }
  if (command === "publish-video" && args.length) {
    const run = () => publishVideo(args.map(film), apply);
    return apply ? exclusive(run) : run();
  }
  if (command === "prune") {
    const paths: string[] = [];
    for (let i = 0; i < args.length; i += 2) {
      assert(args[i] === "--deployed" && args[i + 1] && !args[i + 1].startsWith("-"), usage);
      paths.push(args[i + 1]);
    }
    const run = () => prune(manifest, paths, apply);
    return apply ? exclusive(run) : run();
  }
  if (command === "prepare" && !apply && args.length === 2) {
    return exclusive(async () => { console.log(await prepare(film(args[0]), args[1])); });
  }
  if (command === "gallery" && !apply && args.length === 2) {
    const slug = film(args[0]);
    const dest = resolve(output(slug), "gallery");
    return exclusive(async () => {
      buildGallery(args[1], dest, gallerySpec(films[slug]));
      console.log(`Wrote stills and preview to ${dest}`);
    });
  }
  throw new Error(usage);
}

main(process.argv.slice(2)).catch(error => {
  console.error(error.message);
  process.exitCode = 1;
});
