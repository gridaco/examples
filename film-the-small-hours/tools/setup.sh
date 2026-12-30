#!/bin/sh
# setup.sh: write everything this film plays from, using the scripts in tools/.
#
# The scenes, timeline, cover, textures and placeholder score are generated
# and kept out of Git. Run this once after cloning, and again after editing
# a script. It needs:
#   - Python 3.11 or newer with libnothing importable. Set PYTHON to choose
#     the interpreter.
#   - N4_BIN set to an n4 executable, to check the result.
#   - FFmpeg with libopus, for the score.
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
if ! "$PYTHON" -c 'import nothing' 2>/dev/null; then
  echo "setup: $PYTHON cannot import libnothing. From a Nothing checkout, run" >&2
  echo "  $PYTHON -m pip install ./sdk/python" >&2
  echo "or put its sdk/python/src on PYTHONPATH." >&2
  exit 1
fi
if [ -z "${N4_BIN:-}" ] || [ ! -x "$N4_BIN" ]; then
  echo "setup: set N4_BIN to an n4 executable." >&2
  exit 1
fi
if ! ffmpeg -hide_banner -encoders 2>/dev/null | grep -q libopus; then
  echo "setup: FFmpeg with libopus is needed for the score." >&2
  exit 1
fi

"$PYTHON" tools/sound.py
"$PYTHON" tools/build.py
"$N4_BIN" check .
echo "setup: done. Open the folder with n4-player, or render it with tools/render.sh."
