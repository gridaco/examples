import { expect, test } from "bun:test";
import { artworkKeys, checkGalleryPins, parseArtwork } from "./artwork";
import { parseLocalCatalog } from "./catalog";
import index from "../www/public/registry/v1/index.json";
import artwork from "../www/public/artwork.json";

test("website pins verify offline and exclude thumbnails and hover clips", () => {
  const catalog = parseLocalCatalog(index);
  checkGalleryPins(catalog, parseArtwork(artwork));
  const keys = artworkKeys(artwork);
  for (const entry of catalog.examples) {
    expect(keys.has(entry.thumbnail.url)).toBe(false);
    expect(keys.has(entry.preview!.url)).toBe(false);
  }
  for (const key of keys) expect(key).toMatch(/\/(still\.webp|captions\.en\.vtt)$/);
});

test("reject a missing still, mismatched video, invalid host, or wrong digest", () => {
  const catalog = parseLocalCatalog(index);
  const load = () => parseArtwork(structuredClone(artwork));
  const id = catalog.examples[0].id;
  const frame = Object.keys(artwork.films["film-tom-tom"].stills)[0];
  const missing = load();
  delete missing.films["film-tom-tom"].stills[frame];
  expect(() => checkGalleryPins(catalog, missing)).toThrow(/Detail stills/);
  const wrong = load();
  wrong.films[id].videoSha256 = "a".repeat(64);
  expect(() => checkGalleryPins(catalog, wrong)).toThrow(/different film/);
  expect(() => artworkKeys({ ...artwork, assetBase: "https://other.invalid/" })).toThrow(/storage/);
  const bad = load();
  bad.films["film-tom-tom"].stills[frame].sha256 = "a".repeat(64);
  expect(() => artworkKeys(bad)).toThrow(/Digest/);
});
