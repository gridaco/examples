import assert from "node:assert/strict";
import { execFileSync } from "node:child_process";
import { closeSync, fstatSync, openSync, readSync } from "node:fs";
import { resolve } from "node:path";

export type FilmSpec = { frames: number; fps: number; silent: boolean; captions: boolean };

type Stream = {
  codec_name: string;
  codec_type: string;
  time_base: string;
  duration_ts: number;
  start_pts: number;
  nb_frames: string;
  width?: number;
  height?: number;
  display_aspect_ratio?: string;
  pix_fmt?: string;
  channels?: number;
  sample_rate?: string;
  side_data_list?: { rotation?: number }[];
};

type Probe = {
  streams: Stream[];
  packets: { stream_index: number; pts: number; size: string }[];
  format: { duration: string; size: string };
};

// Walk top-level boxes by offset. A 'moov' byte sequence inside media doesn't count.
export function fastStart(path: string) {
  const fd = openSync(path, "r");
  try {
    const { size } = fstatSync(fd);
    const header = Buffer.alloc(16);
    let moov = false;
    for (let pos = 0; pos < size; ) {
      const read = readSync(fd, header, 0, 16, pos);
      assert(read >= 8, "Truncated MP4 header");
      const type = header.toString("ascii", 4, 8);
      const short = header.readUInt32BE();
      const extended = short === 1;
      if (extended) assert(read === 16, "Truncated MP4 extended size");
      const bytes = extended ? Number(header.readBigUInt64BE(8)) : short || size - pos;
      assert(bytes >= (extended ? 16 : 8) && pos + bytes <= size, "Invalid MP4 box size");
      if (type === "moov") moov = true;
      if (type === "mdat") return moov;
      pos += bytes;
    }
    return false;
  } finally {
    closeSync(fd);
  }
}

// Keep the probe checks independent of the encoder and testable with small packet lists.
export function validateProbe({ streams, packets, format }: Probe, spec: FilmSpec) {
  const { frames, fps, silent, captions } = spec;
  const duration = frames / fps;
  assert(Number.isSafeInteger(frames) && duration > 0 && fps > 0 && duration <= 300, "Invalid length or over five minutes");
  assert(Math.abs(Number(format.duration) - duration) <= 1e-6, "MP4 duration differs from the timeline");

  const expected = ["video:h264"];
  if (!silent) expected.push("audio:aac");
  if (captions) expected.push("subtitle:mov_text");
  assert.deepEqual(streams.map(s => s.codec_type + ":" + s.codec_name).sort(), expected.sort(), "Unexpected streams or codecs");

  const ticks = streams.map(s => {
    const [n, d] = s.time_base.split("/").map(Number);
    assert(n > 0 && d > 0, "Invalid time base");
    return n / d;
  });
  const vi = streams.findIndex(s => s.codec_type === "video");
  const video = streams[vi];
  assert(video.width === 1920 && video.height === 1080 && video.pix_fmt === "yuv420p"
    && (!video.display_aspect_ratio || video.display_aspect_ratio === "16:9")
    && !video.side_data_list?.some(side => (side.rotation ?? 0) % 180), "Expected 16:9 1080p yuv420p");
  const audio = streams.find(s => s.codec_type === "audio");
  if (audio) {
    assert(audio.channels === 2 && audio.sample_rate === "48000", "Expected stereo audio at 48 kHz");
    assert(audio.start_pts === 0 && Math.abs(audio.duration_ts * ticks[streams.indexOf(audio)] - duration) <= 1 / 48000, "Audio duration or start differs from the timeline");
  }

  // B-frames can arrive out of order. Check presentation time, including the last frame.
  const timed = packets.map(p => ({ index: p.stream_index, time: p.pts * ticks[p.stream_index], bytes: Number(p.size) }));
  timed.sort((a, b) => a.time - b.time);
  const picture = timed.filter(p => p.index === vi);
  assert(picture.length === frames && Number(video.nb_frames) === frames, "Incorrect frame count");
  assert(Math.abs(video.duration_ts * ticks[vi] - duration) < 1e-9
    && picture.every((p, i) => Math.abs(p.time - i / fps) < 1e-9), "Nonconsecutive video timestamps or wrong frame rate");

  // Measure all tracks in sliding half-open two-second windows, including short bursts.
  let left = 0, bytes = 0, peak = 0;
  for (const packet of timed) {
    bytes += packet.bytes;
    while (packet.time - timed[left].time >= 2 - 1e-9) bytes -= timed[left++].bytes;
    peak = Math.max(peak, bytes);
  }
  const average = Number(format.size) / duration / 1e6;
  // 3.6 Mbps equals 27 decimal MB per minute.
  if (average * 8 > 3.6 || peak * 4 > 6e6) {
    console.warn(`Media budget exceeded: ${(average * 8).toFixed(2)} Mbps average, ${(average * 60).toFixed(2)} MB/min, ${(peak * 4 / 1e6).toFixed(2)} Mbps peak over 2s`);
  }
}

export function validateFilm(path: string, spec: FilmSpec): void {
  assert(fastStart(path), "Expected a fast-start MP4 with moov before mdat");
  const input = ["-v", "error", "-protocol_whitelist", "file", "-i", resolve(path)];
  const report = execFileSync("ffprobe", [
    ...input, "-of", "json", "-show_entries", "stream:stream_side_data=rotation:packet=stream_index,pts,size:format=size,duration",
  ], { encoding: "utf8", maxBuffer: 16 * 1024 * 1024 });
  validateProbe(JSON.parse(report), spec);
  execFileSync("ffmpeg", ["-nostdin", "-xerror", ...input, "-map", "0:v", "-map", "0:a?", "-f", "null", "-"]);
}
