"""Build and audition the film from the project folder with python -m studio."""

import argparse
import os
from pathlib import Path
import shutil
import subprocess
import tempfile

from nothing.editor import Project

from . import angle, cut, light, passenger, reflection, return_home, ruler, telescope

ROOT = Path(__file__).resolve().parent.parent
REVIEW = "0,32,48,56,60,66,84,226,232,241,516,528,535,544,548,556,576"


def build(root, pose, captions=cut.CAPTIONS, *, guides=False):
    return {
        **passenger.build(root, pose, guides=guides),
        **light.build(root),
        **return_home.build(root),
        **reflection.build(root),
        **ruler.build(root),
        **telescope.build(root),
        **angle.build(root),
        **cut.build(root, captions=captions),
    }


def stage(folder, drawings):
    """Validate a take before touching any scene open in the player."""
    for name, data in drawings.items():
        path = folder / name
        path.parent.mkdir(exist_ok=True, parents=True)
        path.write_bytes(data)
    for pattern in ("*.nothing", "art/*.nothing", "art/brushes/*.png", "sound/*"):
        for source in ROOT.glob(pattern):
            copy = folder / source.relative_to(ROOT)
            if source.is_file() and not copy.exists():
                copy.parent.mkdir(exist_ok=True, parents=True)
                shutil.copy2(source, copy)
    shutil.copytree(ROOT / cut.LOGO, folder / cut.LOGO)
    for entry in (folder, folder / "across-the-lake", folder / "thumbnail.nothing"):
        Project.open(entry)


def install(path, data):
    """Swap completed files in dependency order. Leave unchanged shots alone."""
    path.parent.mkdir(exist_ok=True, parents=True)
    with tempfile.NamedTemporaryFile(dir=path.parent, delete=False) as f:
        f.write(data)
    pending = Path(f.name)
    try:
        pending.chmod(0o644)
        pending.replace(path)
    finally:
        pending.unlink(missing_ok=True)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument("--check", action="store_true", help="check the saved edit (default)")
    mode.add_argument("--write", action="store_true", help="update the live scenes and both cuts")
    mode.add_argument("--preview", type=Path, metavar="DIR", help="render a take to a new directory")
    mode.add_argument("--export", type=Path, metavar="FILE", help="render a full take to a new MP4")
    parser.add_argument("--clean", action="store_true", help="hide V5 for this preview or export only")
    parser.add_argument("--guides", action="store_true", help="show shoulder, elbow and wrist on previews")
    parser.add_argument("--frames", help="comma-separated frames for --preview")
    parser.add_argument("--tuck", type=float, help="elbow toward ribs (0 to 1)")
    parser.add_argument("--drop", type=float, help="elbow weight (0 to 1)")
    parser.add_argument("--roll-forward", type=float, help="shoulder roll (0 to 1)")
    args = parser.parse_args()
    take = {k: v for k, v in vars(args).items()
            if k in ("tuck", "drop", "roll_forward") and v is not None}
    if (take or args.clean) and not (args.preview or args.export):
        parser.error("Use --preview or --export for temporary changes")
    if (args.frames or args.guides) and not args.preview:
        parser.error("Use --preview for guides and selected frames")
    drawings = build(ROOT, passenger.Pose(**take), captions=cut.CAPTIONS and not args.clean,
                     guides=args.guides)
    with tempfile.TemporaryDirectory(prefix="vega-") as tmp:
        stage(Path(tmp), drawings)
        if args.preview or args.export:
            command = "render" if args.preview else "export"
            frames = ["--frames", args.frames or REVIEW] if args.preview else []
            subprocess.run([os.environ.get("NOTHING_BIN", "nothing"), command, tmp, "--strict",
                            *frames, "--out", args.preview or args.export], check=True)
            return
        changed = [name for name, data in drawings.items()
                   if not (ROOT / name).exists() or (ROOT / name).read_bytes() != data]
        if changed and not args.write:
            raise SystemExit("Out of sync with the studio direction:\n" + "\n".join(changed))
        for name in changed:
            install(ROOT / name, drawings[name])
            print("Updated", name)
    print(f"Checked {len(drawings)} outputs, the full film, the excerpt and the cover.")


if __name__ == "__main__":
    main()
