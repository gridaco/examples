import assert from "node:assert/strict";
import { readFileSync } from "node:fs";
import { resolve } from "node:path";
import Ajv from "ajv/dist/2020";
import schema from "../www/public/registry/v1/schema.json";
import { site } from "../www/site.config";
import { asset, type Asset, type Filename } from "./cdn";
import { films } from "./film/config";

export const catalogFile = resolve(import.meta.dir, "../www/public/registry/v1/index.json");
export type Artifact = { url: string; sha256: string; bytes: number; contentType: string };
export type Entry = {
  id: string; type: "film"; name: string; description: string; tags: string[];
  source: { repository: string; revision: string; path: string };
  entrypoint: string;
  runtime: { name: "nothing"; testedVersion: string };
  project: Artifact;
  thumbnail: Artifact;
  preview?: Artifact;
  film: { width: number; height: number; fps: number; frames: number; video: Artifact };
};
export type Catalog = { schemaVersion: 1; assetBase: string; examples: Entry[] };

const ajv = new Ajv({ strict: true });
const validate = ajv.compile<Catalog>(schema);

export function artifact({ key, hash, bytes, mime }: Asset): Artifact {
  return { url: key, sha256: hash, bytes, contentType: mime };
}

export function pinnedAsset(name: Filename, ref: Artifact) {
  const file = asset(name, ref.sha256, ref.bytes);
  assert.equal(ref.url, file.key, `Digest/path mismatch for ${name}`);
  assert.equal(ref.contentType, file.mime);
  return file;
}

export function entryAssets(entry: Entry) {
  return [
    pinnedAsset("project.zip", entry.project), pinnedAsset("thumbnail.webp", entry.thumbnail),
    ...(entry.preview ? [pinnedAsset("preview.mp4", entry.preview)] : []),
    pinnedAsset("film.mp4", entry.film.video),
  ];
}

// Extra fields are allowed. Validate relationships that JSON Schema cannot express.
export function parseCatalog(value: unknown): Catalog {
  assert(validate(value), ajv.errorsText(validate.errors));
  const base = new URL(value.assetBase);
  assert.equal(base.href, value.assetBase, "Noncanonical assetBase");
  const ids = new Set<string>();
  const sizes = new Map<string, number>();
  for (const entry of value.examples) {
    assert(!ids.has(entry.id), `Duplicate id ${entry.id}`);
    ids.add(entry.id);
    for (const file of entryAssets(entry)) {
      assert(!sizes.has(file.hash) || sizes.get(file.hash) === file.bytes, "Conflicting sizes");
      sizes.set(file.hash, file.bytes);
    }
  }
  return value;
}

// Only the dedicated bucket can supply pins for this publisher or its pruner.
export function parseLocalCatalog(value: unknown) {
  const catalog = parseCatalog(value);
  assert.equal(catalog.assetBase, site.media + "/", "Unknown registry storage");
  return catalog;
}

export function registryKeys(value: unknown) {
  return new Set(parseLocalCatalog(value).examples.flatMap(entryAssets).map(file => file.key));
}

export function pendingKeys() {
  const catalog = parseCatalog(JSON.parse(readFileSync(catalogFile, "utf8")));
  for (const slug of Object.keys(films)) {
    assert(catalog.examples.some(entry => entry.id === slug), `Missing local release ${slug}`);
  }
  return registryKeys(catalog);
}
