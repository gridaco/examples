#!/bin/sh
# setup.sh: write Tom Tom into this folder from the drawings in tools/.
#
# The scenes, timeline, cover and paper texture are generated and kept out of
# Git. Run this once after cloning, and again after editing a script. It needs:
#   - Python 3.11 or newer with libnothing, NumPy, Pillow and fontTools. Set
#     PYTHON to choose the interpreter.
#   - The nothing command from the same release, on PATH or in NOTHING_BIN.
#   - Futura, Didot and Courier New, which come with macOS.
set -eu
cd "$(dirname "$0")/.."

if [ -z "${PYTHON:-}" ]; then
  for candidate in python3.13 python3.12 python3.11 python3; do
    if command -v "$candidate" >/dev/null 2>&1 &&
      "$candidate" -c 'import sys; sys.exit(sys.version_info < (3, 11))' 2>/dev/null; then
      PYTHON=$candidate
      break
    fi
  done
fi
if [ -z "${PYTHON:-}" ]; then
  echo "setup: no Python 3.11 or newer found. Set PYTHON." >&2
  exit 1
fi
if ! "$PYTHON" -c 'import nothing, numpy, PIL, fontTools' 2>/dev/null; then
  echo "setup: $PYTHON needs libnothing, NumPy, Pillow and fontTools." >&2
  exit 1
fi
NOTHING_BIN=${NOTHING_BIN:-$(command -v nothing || true)}
if [ -z "$NOTHING_BIN" ] || [ ! -x "$NOTHING_BIN" ]; then
  echo "setup: set NOTHING_BIN to the nothing executable." >&2
  exit 1
fi
export NOTHING_BIN
"$PYTHON" -B tools/build.py
"$NOTHING_BIN" check . >/dev/null
echo "setup: done. Open this folder in the player."
