import { expect, test } from "bun:test";
import { readFileSync } from "node:fs";
import { catalogFile, parseCatalog, parseLocalCatalog, pendingKeys, registryKeys } from "./catalog";
import { productionKeys } from "./prune";
import { site } from "../www/site.config";

const load = () => JSON.parse(readFileSync(catalogFile, "utf8"));

test("the production and local catalogs protect every asset including project ZIPs", async () => {
  const catalog = load();
  const expected = new Set<string>();
  for (const entry of catalog.examples) {
    for (const ref of [entry.film.video, entry.thumbnail, entry.preview, entry.project]) {
      if (ref) expected.add(ref.url);
    }
  }
  expect(pendingKeys()).toEqual(expected);
  const live = await productionKeys(async (url, init) => {
    expect(url).toBe("https://grida-examples.vercel.app/examples/registry/v1/index.json");
    expect(init.redirect).toBe("error");
    return Response.json(catalog);
  });
  expect(live).toEqual(pendingKeys());
  expect(live.has(catalog.examples[0].project.url)).toBe(true);
});

test("custom asset base paths resolve independently of the catalog and cannot drive pruning", () => {
  const data = load();
  const example = data.examples[0];
  data.examples = [example];
  delete example.preview;
  data.assetBase = "https://example.org/registry/files/";
  data.extra = "additive";
  const catalog = parseCatalog(data);
  expect(new URL(example.project.url, catalog.assetBase).href).toBe(data.assetBase + example.project.url);
  expect(() => parseLocalCatalog(data)).toThrow(/storage/);
  expect(() => registryKeys(data)).toThrow(/storage/);
  data.assetBase = site.media + "/";
  expect(registryKeys(data).size).toBe(3);
});

test("reject malformed registry, wrong artifact type, unsafe paths and mismatched digests", () => {
  for (const edit of [
    (x: any) => x.schemaVersion++,
    (x: any) => x.examples.push(x.examples[0]),
    (x: any) => x.examples = [],
    (x: any) => x.assetBase = "https://example.org/path",
    (x: any) => x.examples[0].project.bytes = 0,
    (x: any) => x.examples[0].entrypoint = "../composition.timeline",
    (x: any) => x.examples[0].entrypoint = "/composition.timeline",
    (x: any) => x.examples[0].project.url = "https://example.org/project.zip",
    (x: any) => x.examples[0].project.sha256 = "f".repeat(64),
    (x: any) => x.examples[0].preview = x.examples[0].film.video,
    (x: any) => x.examples[0].thumbnail.contentType = "video/mp4",
  ]) {
    const copy = load();
    edit(copy);
    expect(() => parseCatalog(copy)).toThrow();
  }
});
