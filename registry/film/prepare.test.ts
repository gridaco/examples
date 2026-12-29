import { expect, test } from "bun:test";
import { execFileSync } from "node:child_process";
import { mkdtempSync, readFileSync, rmSync, statSync, writeFileSync } from "node:fs";
import { tmpdir } from "node:os";
import { join } from "node:path";
import { checkPrepared, prepare } from "./prepare";
import { films } from "./config";

test("prepare is reusable and publication rejects a changed receipt or wrong film", async () => {
  const slug = "film-grida-logo-motion";
  const { fps, frames } = films[slug];
  const temp = mkdtempSync(join(tmpdir(), "media-test-"));
  const source = join(temp, "test.mp4");
  const dir = join(temp, "stage");
  try {
    execFileSync("ffmpeg", [
      "-v", "error", "-f", "lavfi", "-i", `color=black:s=1920x1080:r=${fps}`,
      "-frames:v", String(frames), "-c:v", "libx264", "-preset", "ultrafast", source,
    ]);
    const result = await prepare(slug, source, dir);
    const file = join(dir, "film.mp4");
    const original = statSync(file);
    expect(original.size).toBe(result.bytes);
    expect(await prepare(slug, source, dir)).toEqual(result);
    expect(statSync(file).mtimeMs).toBe(original.mtimeMs);
    await expect(checkPrepared("film-tom-tom", dir)).rejects.toThrow(/settings/);
    const path = join(dir, "prepared.json");
    const receipt = JSON.parse(readFileSync(path, "utf8"));
    // A previously prepared output can be reused without publishing its old sidecar.
    receipt.release.captionsSha256 = "1".repeat(64);
    writeFileSync(path, JSON.stringify(receipt));
    expect(await checkPrepared(slug, dir)).toEqual({ videoSha256: result.videoSha256, bytes: original.size });
    receipt.release.videoSha256 = "0".repeat(64);
    writeFileSync(path, JSON.stringify(receipt));
    await expect(checkPrepared(slug, dir)).rejects.toThrow(/Prepared files changed/);
  } finally {
    rmSync(temp, { recursive: true, force: true });
  }
}, 20_000);
