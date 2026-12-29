import assert from "node:assert/strict";
import { execFileSync } from "node:child_process";
import { createHash } from "node:crypto";
import { site } from "../www/site.config";

export const bucket = "grida-examples";
export type Release = { videoSha256: string; bytes: number };
export const formats = {
  "project.zip": "application/zip",
  "thumbnail.webp": "image/webp",
  "preview.mp4": "video/mp4",
  "film.mp4": "video/mp4",
  "still.webp": "image/webp",
  "captions.en.vtt": "text/vtt",
} as const;
export type Filename = keyof typeof formats;
export type Asset = ReturnType<typeof asset>;
type Request = (url: string, init: RequestInit) => Promise<Response>;
const headers = { Origin: site.origin, "Accept-Encoding": "identity" };
const cache = "public, max-age=31536000, immutable";

export function asset(name: Filename, hash: string, bytes: number) {
  assert(Object.hasOwn(formats, name), "Unrecognized asset");
  assert(/^[a-f0-9]{64}$/.test(hash), "Invalid SHA-256 for " + name);
  assert(Number.isSafeInteger(bytes) && bytes > 0, "Invalid asset size");
  const key = `assets/${hash}/${name}`;
  return { name, key, hash, mime: formats[name], bytes, url: `${site.media}/${key}` };
}

export function filmAsset({ videoSha256, bytes }: Release) {
  return asset("film.mp4", videoSha256, bytes);
}

function put(file: Asset, source: string) {
  execFileSync("tigris", [
    "objects", "put", bucket, file.key, source,
    "--access", "public", "--content-type", file.mime, "--cache-control", cache, "--json",
  ], { stdio: "inherit" });
}

// Only an explicit 404 permits upload. Other failures must not replace a public object.
export async function verify(file: Asset, full: boolean, upload?: () => void, request: Request = fetch) {
  const { url, mime, hash } = file;
  const head = () => request(url, { method: "HEAD", headers, redirect: "error" });
  let response = await head();
  if (response.status === 404 && upload) {
    upload();
    response = await head();
  }
  assert.equal(response.status, 200, `HEAD ${url} returned ${response.status}`);
  const size = Number(response.headers.get("content-length"));
  assert(size >= 16 && file.bytes === size, `Bad size for ${url}`);
  assert.match(response.headers.get("cache-control") ?? "", /\bimmutable\b/, url);
  const tail = await request(url, { headers: { ...headers, Range: `bytes=${size - 16}-` }, redirect: "error" });
  assert.equal(tail.status, 206, `Range request failed for ${url}`);
  assert.equal(tail.headers.get("content-range"), `bytes ${size - 16}-${size - 1}/${size}`, url);
  assert.equal(tail.headers.get("content-type")?.split(";")[0], mime, url);
  assert.equal(tail.headers.get("access-control-allow-origin"), "*", url);
  assert.equal((await tail.arrayBuffer()).byteLength, 16, url);

  if (full) {
    const body = await request(url, { headers, redirect: "error" });
    assert.equal(body.status, 200, `GET ${url}`);
    assert(body.body);
    const digest = createHash("sha256");
    for await (const chunk of body.body) digest.update(chunk);
    assert.equal(digest.digest("hex"), hash, `Checksum mismatch for ${url}`);
  }
  console.log(`Verified ${url} (${size} bytes${full ? ", SHA-256 matched" : ""})`);
}

export async function publishAsset(source: string, file: Asset) {
  await verify(file, true, () => put(file, source));
}
