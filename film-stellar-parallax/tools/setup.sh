#!/bin/sh
# setup.sh: write the scenes, captions and timelines this film plays from,
# using the Python direction in studio/.
#
# Those files are generated and kept out of Git. Run this once after cloning,
# and again after editing studio/ or a drawing it follows. It needs:
#   - Python 3.11 or newer with libnothing installed. Set PYTHON to choose
#     the interpreter.
#   - The nothing command from the same release, on PATH or in NOTHING_BIN.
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
if ! "$PYTHON" -c 'import nothing.editor' 2>/dev/null; then
  echo "setup: $PYTHON needs libnothing 0.9.10 or newer." >&2
  exit 1
fi
NOTHING_BIN=${NOTHING_BIN:-$(command -v nothing || true)}
if [ -z "$NOTHING_BIN" ] || [ ! -x "$NOTHING_BIN" ]; then
  echo "setup: set NOTHING_BIN to the nothing executable." >&2
  exit 1
fi
export NOTHING_BIN
"$PYTHON" -B -m studio --write
"$NOTHING_BIN" check .
"$NOTHING_BIN" check across-the-lake
echo "setup: done. Open this folder in the player."
