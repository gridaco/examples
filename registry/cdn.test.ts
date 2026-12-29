import { expect, test } from "bun:test";
import { createHash } from "node:crypto";
import { filmAsset, verify } from "./cdn";

const content = "a sample of video data";
const hash = createHash("sha256").update(content).digest("hex");
const video = filmAsset({ videoSha256: hash, bytes: content.length });

function fakeCDN(status: number, getBody = content) {
  let uploads = 0;
  const upload = () => { uploads++; status = 200; };
  const request = async (_url: string, init: RequestInit) => {
    if (init.method === "HEAD") return new Response(null, { status, headers: {
      "content-length": String(content.length), "cache-control": "public, max-age=31536000, immutable",
    } });
    if (new Headers(init.headers).has("range")) {
      return new Response(content.slice(-16), { status: 206, headers: {
        "content-range": `bytes ${content.length - 16}-${content.length - 1}/${content.length}`,
        "access-control-allow-origin": "*", "content-type": "video/mp4",
      } });
    }
    return new Response(getBody);
  };
  return { upload, request, uploads: () => uploads };
}

test("address only the film MP4 by SHA-256", () => {
  expect(video.key).toBe(`assets/${hash}/film.mp4`);
  expect(video.mime).toBe("video/mp4");
  expect(() => filmAsset({ videoSha256: hash, bytes: 0 })).toThrow("size");
  expect(() => filmAsset({ videoSha256: "oops", bytes: 12 })).toThrow("SHA-256");
});

test("an absent object uploads once, a retry verifies and reuses it", async () => {
  const cdn = fakeCDN(404);
  await verify(video, true, cdn.upload, cdn.request);
  await verify(video, true, cdn.upload, cdn.request);
  expect(cdn.uploads()).toBe(1);
});

test("a failed HEAD or corrupted object cannot trigger an overwrite", async () => {
  for (const status of [403, 500, 200]) {
    const cdn = fakeCDN(status, "corrupt");
    await expect(verify(video, true, cdn.upload, cdn.request)).rejects.toThrow(status === 200 ? /Checksum/ : /HEAD/);
    expect(cdn.uploads()).toBe(0);
  }
});

test("reject a server that ignores byte ranges", async () => {
  const cdn = fakeCDN(200);
  await expect(verify(video, false, undefined, (url, init) =>
    init.method === "HEAD" ? cdn.request(url, init) : Promise.resolve(new Response(content))
  )).rejects.toThrow("Range request");
});
