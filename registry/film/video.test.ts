import { expect, spyOn, test } from "bun:test";
import { mkdtempSync, rmSync, writeFileSync } from "node:fs";
import { tmpdir } from "node:os";
import { join } from "node:path";
import { validateFilm, validateProbe } from "./video";

const spec = { frames: 4, fps: 1, silent: true, captions: false };
function fixture(): Parameters<typeof validateProbe>[0] {
  return {
    streams: [{
      codec_name: "h264", codec_type: "video", width: 1920, height: 1080,
      pix_fmt: "yuv420p", start_pts: 0, duration_ts: 8, time_base: "1/2", nb_frames: "4",
    }],
    packets: [0, 4, 2, 6].map(pts => ({ stream_index: 0, pts, size: "8000" })),
    format: { size: "33000", duration: "4" },
  };
}

test("allows reordered silent frames but rejects duplicates, gaps and truncation", () => {
  const film = fixture();
  validateProbe(film, spec);
  for (const pts of [0, 3, 5]) {
    film.packets[1].pts = pts;
    expect(() => validateProbe(film, spec)).toThrow(/timestamps/);
  }
  film.packets.pop();
  expect(() => validateProbe(film, spec)).toThrow(/count/);
  expect(() => validateProbe(film, { ...spec, frames: 301 })).toThrow(/minutes/);
});

test("checks picture, audio and optional caption streams", () => {
  const film = fixture();
  const sound = { ...spec, silent: false, captions: true };
  expect(() => validateProbe(film, sound)).toThrow(/streams/);
  const clock = { start_pts: 0, time_base: "1/48000", duration_ts: 192000, nb_frames: "8" };
  film.streams.push(
    { ...clock, codec_name: "aac", codec_type: "audio", channels: 2, sample_rate: "48000" },
    { ...clock, codec_name: "mov_text", codec_type: "subtitle" },
  );
  validateProbe(film, sound);
  expect(() => validateProbe(film, spec)).toThrow(/streams/);
  film.streams[1].duration_ts -= 500;
  expect(() => validateProbe(film, sound)).toThrow(/Audio duration/);
  film.streams[0].width = 1080;
  expect(() => validateProbe(film, sound)).toThrow(/16:9/);
});

test("warns on sustained load or a burst spanning a two-second boundary", () => {
  const film = fixture();
  const warning = spyOn(console, "warn").mockImplementation(() => {});
  try {
    film.format.size = "1800000";
    film.packets[0].size = film.packets[1].size = "760000"; // Exactly 2s apart.
    validateProbe(film, spec);
    expect(warning).not.toHaveBeenCalled();
    film.packets[0].size = "8000";
    film.packets[2].size = "760000"; // Burst at 1s and 2s.
    validateProbe(film, spec);
    expect(warning).toHaveBeenCalledTimes(1);
    validateProbe({ ...fixture(), format: { duration: "4", size: "1810000" } }, spec);
    expect(warning).toHaveBeenCalledTimes(2);
  } finally {
    warning.mockRestore();
  }
});

test("rejects moov inside or after media data before calling FFmpeg", () => {
  const dir = mkdtempSync(join(tmpdir(), "film-test-"));
  try {
    const path = join(dir, "late.mp4");
    writeFileSync(path, "\x00\x00\x00\x0cfreemoov\x00\x00\x00\x08mdat\x00\x00\x00\x08moov");
    expect(() => validateFilm(path, spec)).toThrow(/fast-start/);
    writeFileSync(path, "\x00\x00\x00\x01mdat");
    expect(() => validateFilm(path, spec)).toThrow(/Truncated/);
  } finally {
    rmSync(dir, { recursive: true });
  }
});
