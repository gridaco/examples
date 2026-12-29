import { expect, test } from "bun:test";
import { execFileSync } from "node:child_process";
import { mkdtempSync, rmSync } from "node:fs";
import { tmpdir } from "node:os";
import { join } from "node:path";
import { buildGallery, checkGallery, type GallerySpec } from "./gallery";

const spec: GallerySpec = { name: "test-film", shots: [0, 5], preview: [1, 6], frames: 6, fps: 24 };

test("reject unsafe names, unavailable frames and invalid preview ranges before reading media", () => {
  const cases: Partial<GallerySpec>[] = [
    { name: "../escape" }, { fps: 0 }, { frames: 1.5 }, { shots: [] }, { shots: [1, 1] },
    { shots: [-1] }, { shots: [6] }, { shots: [1.5] }, { preview: [3, 3] },
    { preview: [1, 7] }, { preview: [-1, 2] }, { frames: 121, preview: [0, 121] },
  ];
  for (const change of cases) {
    expect(() => checkGallery(".", { ...spec, ...change })).toThrow(/Invalid|Missing|Duplicate/);
  }
});

test("extract the first and last still and a silent, end-exclusive preview", () => {
  const root = mkdtempSync(join(tmpdir(), "gallery-test-"));
  try {
    const master = join(root, "source.mp4");
    execFileSync("ffmpeg", [
      "-v", "error", "-f", "lavfi", "-i", "testsrc2=size=320x180:rate=24:duration=0.25",
      "-f", "lavfi", "-i", "anullsrc=r=48000:cl=stereo:d=0.25", "-c:v", "libx264", "-c:a", "aac", master,
    ]);
    buildGallery(master, root, spec);
    checkGallery(root, spec);
    expect(() => checkGallery(root, { ...spec, preview: [1, 5] })).toThrow(/frame count/);
    expect(() => buildGallery(master, root, { ...spec, frames: 7 })).toThrow(/frame count/);
    checkGallery(root, spec);
  } finally {
    rmSync(root, { recursive: true, force: true });
  }
});
