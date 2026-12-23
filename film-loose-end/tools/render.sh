#!/bin/sh
# render.sh <out.mp4> [first] [last] — encode the film from rendered frames, with the score.
#
# The film is drawn on twos: every drawing, camera step and paper change lands on an even
# frame and is held for two. So by default each drawing is rendered once and shown twice
# (STEP=2). STEP=1 renders every frame. SCALE=1280 writes a smaller copy.
#
# `n4 render` writes PNG frames. They are rendered a few seconds at a time, encoded with
# FFmpeg and deleted, so the frames never pile up on disk.
set -e
cd "$(dirname "$0")/.."
: "${N4_BIN:?set N4_BIN to the n4 executable}"
out="${1:?usage: tools/render.sh <out.mp4> [first] [last]}"
begin="${2:-0}"
last="${3:-863}"
hold="${STEP:-2}"
scale="${SCALE:-1920}"
batch=$((60 * hold))
work="$(mktemp -d)"
trap 'rm -rf "$work"' EXIT
: > "$work/list.txt"
first="$begin"
part=0
while [ "$first" -le "$last" ]; do
  stop=$((first + batch - 1))
  [ "$stop" -gt "$last" ] && stop="$last"
  frames="$(seq -s, "$first" "$hold" "$stop" | sed 's/,$//')"
  "$N4_BIN" render . --frames "$frames" --out "$work/frames" >/dev/null
  ffmpeg -v error -y -framerate "24/$hold" -pattern_type glob -i "$work/frames/*.png" \
    -vf "scale=$scale:-2:out_color_matrix=bt709:out_range=tv,format=yuv420p" -r 24 \
    -c:v libx264 -preset slow -crf "${CRF:-17}" -tune animation \
    -colorspace bt709 -color_primaries bt709 -color_trc bt709 "$work/part-$part.mp4"
  rm -rf "$work/frames"
  echo "file 'part-$part.mp4'" >> "$work/list.txt"
  echo "frames $first-$stop"
  first=$((stop + 1))
  part=$((part + 1))
done
if [ -f sound/score-placeholder.opus ]; then
  ffmpeg -v error -y -f concat -safe 0 -i "$work/list.txt" -ss "$(echo "$begin / 24" | bc -l)" -i sound/score-placeholder.opus \
    -map 0:v -map 1:a -c:v copy -c:a aac -b:a 192k -shortest -movflags +faststart "$out"
else
  ffmpeg -v error -y -f concat -safe 0 -i "$work/list.txt" -c copy -movflags +faststart "$out"
fi
echo "wrote $out"
