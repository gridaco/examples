import assert from "node:assert/strict";
import { readFileSync } from "node:fs";
import { resolve } from "node:path";
import { catalogFile, parseLocalCatalog, pinnedAsset, type Artifact, type Catalog } from "./catalog";
import { films, type FilmConfig, type Slug } from "./film/config";
import { site } from "../www/site.config";

// Only the detail-page stills and browser track live here. The catalog owns the
// cover and preview, so the website cannot accidentally ship a second copy.
export const artworkFile = resolve(import.meta.dir, "../www/public/artwork.json");
export type FilmArtwork = {
  videoSha256: string;
  stills: Record<string, Artifact>;
  captions?: Artifact;
};
export type Artwork = { version: 1; assetBase: string; films: Record<string, FilmArtwork> };

export function artworkAssets(pin: FilmArtwork) {
  return [
    ...Object.values(pin.stills).map(ref => pinnedAsset("still.webp", ref)),
    ...(pin.captions ? [pinnedAsset("captions.en.vtt", pin.captions)] : []),
  ];
}

function record(value: unknown): asserts value is Record<string, unknown> {
  assert(value && typeof value === "object" && !Array.isArray(value), "Invalid artwork record");
}

// A deployed snapshot can have a different selection of films and frames.
export function parseArtwork(value: unknown): Artwork {
  record(value);
  assert.equal(value.version, 1, "Unsupported artwork version");
  assert.equal(value.assetBase, site.media + "/", "Unknown artwork storage");
  record(value.films);
  assert(Object.keys(value.films).length, "Empty artwork manifest");
  for (const [slug, pin] of Object.entries(value.films)) {
    assert(/^film-[a-z0-9]+(-[a-z0-9]+)*$/.test(slug), "Invalid artwork ID");
    record(pin);
    assert(typeof pin.videoSha256 === "string" && /^[a-f0-9]{64}$/.test(pin.videoSha256), "Invalid film digest");
    record(pin.stills);
    for (const [frame, ref] of Object.entries(pin.stills)) {
      assert(/^(0|[1-9][0-9]*)$/.test(frame) && Number.isSafeInteger(Number(frame)), "Invalid still frame");
      record(ref);
    }
    if ("captions" in pin) record(pin.captions);
    artworkAssets(pin as FilmArtwork);
  }
  return value as Artwork;
}

export function artworkKeys(value: unknown) {
  const pins = parseArtwork(value);
  return new Set(Object.values(pins.films).flatMap(artworkAssets).map(file => file.key));
}

export function checkDeployment(catalog: Catalog, artwork: Artwork) {
  assert.deepEqual(Object.keys(artwork.films).sort(), catalog.examples.map(entry => entry.id).sort(),
    "Catalog and artwork selections differ");
  for (const entry of catalog.examples) {
    assert.equal(artwork.films[entry.id].videoSha256, entry.film.video.sha256,
      `Artwork belongs to a different film for ${entry.id}`);
  }
}

export function checkGalleryPins(catalog: Catalog, artwork: Artwork) {
  checkDeployment(catalog, artwork);
  const ids = Object.keys(films).sort() as Slug[];
  assert.deepEqual(Object.keys(artwork.films).sort(), ids, "Incomplete local artwork");
  for (const slug of ids) {
    const { cover, shots, frames, fps, subtitleSource }: FilmConfig = films[slug];
    const pin = artwork.films[slug];
    const entry = catalog.examples.find(item => item.id === slug)!;
    assert(entry.preview && entry.thumbnail, `Missing cover or preview for ${slug}`);
    assert.equal(entry.film.frames, frames);
    assert.equal(entry.film.fps, fps);
    const numbers = shots.map(([frame]) => frame);
    assert(numbers.includes(cover) && numbers.every((n, i) => Number.isSafeInteger(n) && n >= 0 &&
      n < frames && (!i || n > numbers[i - 1])), `Invalid gallery shots for ${slug}`);
    assert.deepEqual(Object.keys(pin.stills), numbers.filter(n => n !== cover).map(String),
      `Detail stills differ from the selected frames for ${slug}`);
    assert.equal(!!pin.captions, !!subtitleSource, `Missing or unexpected captions for ${slug}`);
  }
}

export function pendingArtworkKeys() {
  const value = parseArtwork(JSON.parse(readFileSync(artworkFile, "utf8")));
  checkGalleryPins(parseLocalCatalog(JSON.parse(readFileSync(catalogFile, "utf8"))), value);
  return artworkKeys(value);
}
