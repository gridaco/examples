#!/bin/sh
# still.sh <out.jpg> <frames> [tile] [width] — rebuild, render the listed frames of the film and tile them into one JPEG
set -e
cd "$(dirname "$0")/.."
: "${N4_BIN:?set N4_BIN to the n4 executable}"
PY="${PYTHON:-python3}"
out="${1:?usage: tools/still.sh <out.jpg> <frames> [tile] [width]}"
[ -n "$NO_BUILD" ] || "$PY" tools/build.py
work="$(mktemp -d)"
trap 'rm -rf "$work"' EXIT
"$N4_BIN" render . --frames "$2" --out "$work/f" >/dev/null
ffmpeg -v error -y -framerate 1 -pattern_type glob -i "$work/f/*.png" \
  -vf "scale=${4:-640}:-1,tile=${3:-4x3}:padding=4:color=white" -frames:v 1 -q:v 3 "$out"
echo "wrote $out"
