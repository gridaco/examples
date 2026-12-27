"""Add English captions to a Nothing export without re-encoding picture or sound.

Usage: python master.py picture.mp4 release.mp4
"""
from pathlib import Path
from fractions import Fraction
import argparse
import json
import subprocess

ROOT = Path(__file__).resolve().parent
NCF = ROOT / "film"
FRAMES = 4111
RATE = 24


def ffmpeg(*args):
    return subprocess.check_output(["ffmpeg", "-v", "error", "-xerror", "-nostdin", *args])


def probe(path, *args):
    return json.loads(subprocess.check_output(
        ["ffprobe", "-v", "error", *args, "-of", "json", path]
    ))


def streams(f):
    return probe(f, "-show_streams")["streams"]


def content(path, stream):
    return ffmpeg("-i", path, "-map", "0:"+stream+":0", "-c", "copy",
                  "-f", "hash", "-hash", "sha256", "-")


def cues(path):
    return ffmpeg("-i", path, "-map", "0:s:0", "-f", "srt", "-")


def pts(path, stream):
    stamps = probe(path, "-select_streams", stream+":0",
                   "-show_entries", "packet=pts")["packets"]
    return sorted(int(p["pts"]) for p in stamps)


def check(ok, reason):
    if not ok:
        raise ValueError(reason)


def verify(picture, text, out):
    v, a, s = streams(out)
    check((v["codec_name"], v["width"], v["height"], v["r_frame_rate"], int(v["nb_frames"]))
          == ("h264", 1920, 1080, "24/1", FRAMES), "Unexpected picture format")
    step = Fraction(v["time_base"])
    check([t*step for t in pts(out, "v")] == [Fraction(i, RATE) for i in range(FRAMES)],
          "Video must have consecutive presentation timestamps")
    check(a["codec_name"] == "aac" and a["channels"] == 2 and a["sample_rate"] == "48000",
          "Expected stereo AAC at 48 kHz")
    check(abs(float(a["duration"])-FRAMES/RATE) < 1/48000, "Mix length")
    check(content(out, "v") == content(picture, "v"), "Encoded picture changed")
    check(content(out, "a") == content(picture, "a") and pts(out, "a") == pts(picture, "a"),
          "AAC payload or timing changed")
    check(s["codec_name"] == "mov_text" and s["tags"]["language"] == "eng" and
          not s["disposition"]["forced"] and s["disposition"]["default"], "Selectable English CC")
    subs = cues(out)
    check(subs == cues(text) and len(subs.strip().split(b"\n\n")) == 50,
          "Caption times or text changed")
    ffmpeg("-threads", "3", "-i", out, "-map", "0:v", "-map", "0:a", "-f", "null", "-")
    print("Verified 4,111 frames, stereo AAC, 50 optional English captions and full decode.")


def master(picture, out):
    picture, out = Path(picture), Path(out)
    text = NCF/"English.srt"
    if out.exists():
        raise FileExistsError(out)
    check(int(streams(picture)[0]["nb_frames"]) == FRAMES, "Incomplete render")
    tmp = out.with_name(out.stem+".pending.mp4")
    out.parent.mkdir(exist_ok=True, parents=True)
    ffmpeg("-n", "-i", picture, "-i", text,
           "-map", "0:v:0", "-map", "0:a:0", "-map", "1:s:0",
           "-c:v", "copy", "-c:a", "copy", "-c:s", "mov_text",
           "-disposition:s:0", "default", "-metadata:s:s:0", "language=eng",
           "-metadata:s:s:0", "handler_name=English CC",
           "-metadata", "title=How Do We Know How Far Away a Star Is?",
           "-movie_timescale", "48000", "-movflags", "+faststart", tmp)
    verify(picture, text, tmp)
    tmp.rename(out)
    print(out.resolve(), out.stat().st_size)


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("picture", type=Path)
    ap.add_argument("output", type=Path)
    args = ap.parse_args()
    master(args.picture, args.output)
