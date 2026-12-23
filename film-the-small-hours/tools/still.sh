#!/bin/sh
# still.sh <out-dir> <frames> [view]  — rebuild and render frames of the whole film for review
set -e
cd "$(dirname "$0")/.."
: "${N4_BIN:?set N4_BIN to the n4 executable}"
PY="${PYTHON:-python3}"
if [ -n "$3" ]; then "$PY" tools/build.py --view "$3"; else "$PY" tools/build.py; fi
"$N4_BIN" check . >/dev/null
rm -rf "$1"
"$N4_BIN" render . --frames "$2" --out "$1" | tail -1
