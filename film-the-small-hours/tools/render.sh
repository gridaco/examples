#!/bin/sh
# render.sh <out.mp4> — encode the film from rendered frames, with the score.
#
# `n4 render` writes PNG frames. This renders them a few seconds at a time, encodes
# each batch with FFmpeg and deletes it, so the frames never pile up on disk.
set -e
cd "$(dirname "$0")/.."
: "${N4_BIN:?set N4_BIN to the n4 executable}"
out="${1:?usage: tools/render.sh <out.mp4>}"
last=$(( $(python3 -c 'import sys; sys.path.insert(0, "tools"); import common; print(common.END)') - 1 ))
step=126
work="$(mktemp -d)"
trap 'rm -rf "$work"' EXIT
: > "$work/list.txt"
first=0
part=0
while [ "$first" -le "$last" ]; do
  stop=$((first + step - 1))
  [ "$stop" -gt "$last" ] && stop="$last"
  frames="$(seq -s, "$first" "$stop" | sed 's/,$//')"
  "$N4_BIN" render . --frames "$frames" --out "$work/frames" >/dev/null
  ffmpeg -v error -y -framerate 24 -pattern_type glob -i "$work/frames/*.png" \
    -vf "scale=out_color_matrix=bt709:out_range=tv,format=yuv420p" \
    -c:v libx264 -preset slow -crf 19 -tune grain \
    -colorspace bt709 -color_primaries bt709 -color_trc bt709 "$work/part-$part.mp4"
  rm -rf "$work/frames"
  echo "file 'part-$part.mp4'" >> "$work/list.txt"
  echo "frames $first-$stop"
  first=$((stop + 1))
  part=$((part + 1))
done
ffmpeg -v error -y -f concat -safe 0 -i "$work/list.txt" -i sound/score-placeholder.opus \
  -map 0:v -map 1:a -c:v copy -c:a aac -b:a 192k -shortest -movflags +faststart "$out"
echo "wrote $out"
