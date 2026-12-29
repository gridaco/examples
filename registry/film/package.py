"""Make a repeatable release ZIP from Git plus reviewed, generated Film files."""

from io import BytesIO
import json
from pathlib import Path, PurePosixPath
import re
import subprocess
import sys
import tarfile
from tempfile import TemporaryDirectory
from zipfile import ZIP_DEFLATED, ZipFile, ZipInfo


def require(condition, message):
    if not condition:
        raise ValueError(message)


def generated(source, tree, tracked):
    # A rebuild can leave old frames or private work in the output directory.
    if source == "film-grida-logo-motion":
        return
    require(tree.is_dir() and not tree.is_symlink(), f"Missing clean generated tree {tree}")
    if source == "film-tom-tom":
        timeline = tree / "composition.timeline"
        cover = tree / "thumbnail.nothing"
        yield timeline
        yield cover
        folder = tree / "scenes"
        expected = {"stock.png", "flare.png", "gouache.png", "night.png"}
        for edit in (timeline, cover):
            expected.update(re.findall(r"scenes/([\w-]+\.nothing)\b", edit.read_text()))
    elif source == "film-stellar-parallax/passenger-04":
        folder = tree / "film"
        # Passenger copies source/ into film/, then generates the reviewed cut.
        expected = {name[7:] for name in tracked if name.startswith("source/")}
        expected.update(Path(__file__).with_name("passenger-04.files").read_text().splitlines())
    else:
        raise ValueError(f"Choose generated files explicitly for {source}")
    require(folder.is_dir() and not folder.is_symlink(), f"Missing generated folder {folder}")
    for path in folder.rglob("*"):
        require(not path.is_symlink(), f"Unexpected link {path}")
        if path.is_dir():
            continue
        name = path.relative_to(folder).as_posix()
        require(name in expected, f"Unexpected file {path}")
        expected.remove(name)
        yield path
    require(not expected, f"Missing generated files {sorted(expected)}")


def package(revision, source, tree, output, entry, runtime, fps, frames):
    require(re.fullmatch("[a-f0-9]{40}", revision), "Use a full Git commit ID")
    archive = subprocess.check_output(["git", "archive", "--format=tar", revision, "LICENSE", source])
    files = {}
    require(not tree.is_symlink(), f"Unexpected staging link {tree}")
    tree = tree.resolve()
    with tarfile.open(fileobj=BytesIO(archive)) as tar:
        for member in tar:
            if member.isdir() or member.name.endswith("/.gitignore"):
                continue
            require(member.isfile(), f"Unsupported Git object {member.name}")
            name = member.name.removeprefix(source + "/")
            require(name not in files, f"Duplicate {name}")
            data = tar.extractfile(member).read()
            if source != "film-grida-logo-motion" and name != "LICENSE":
                staged = tree / name
                require(staged.is_file() and staged.resolve() == staged and staged.read_bytes() == data,
                        f"Staged source differs from {revision}: {name}")
            if name == "README.md":
                title = re.search(rb"^# .+$", data, re.M)
                require(title, "Missing README title")
                pos = title.end()
                data = (data[:pos] + f"\n\n> Open `{entry}` directly in Grida Film. The project is already built. "
                        "Rebuilding from source can overwrite your edits.\n".encode() + data[pos:])
            files[name] = (data, bool(member.mode & 0o111))

    for path in generated(source, tree, files):
        name = path.relative_to(tree).as_posix()
        require(path.is_file() and not path.is_symlink() and name not in files, f"Invalid file {name}")
        # A second copy of the source sound or scripts must match the approved cut.
        if name.startswith(("film/sound/", "film/art/brushes/")) and path.suffix != ".png":
            require(path.read_bytes() == files["source/" + name[5:]][0], f"Modified copy {name}")
        if name == "film/composition.timeline":
            require(path.read_bytes() == files["cut.timeline"][0], "Modified Passenger cut")
        if name == "film/English.srt":
            require(path.read_bytes() == files["English.srt"][0], "Modified captions")
        files[name] = (path, False)

    require({"README.md", "LICENSE", entry} <= files.keys(), "Incomplete install tree")
    seen = set()
    with ZipFile(output, "w") as out:
        for name, (data, executable) in sorted(files.items()):
            parts = PurePosixPath(name).parts
            require(not name.startswith("/") and all(not s.startswith(".") for s in parts)
                    and "\\" not in name and ":" not in name and name.casefold() not in seen,
                    f"Unsafe or colliding archive name {name}")
            seen.add(name.casefold())
            info = ZipInfo(name, (2026, 1, 1, 0, 0, 0))
            info.create_system = 3
            info.external_attr = (0o100755 if executable else 0o100644) << 16
            out.writestr(info, data if isinstance(data, bytes) else data.read_bytes(),
                         compress_type=ZIP_DEFLATED, compresslevel=6)

    with TemporaryDirectory() as tmp, ZipFile(output) as archive:
        archive.extractall(tmp)
        timeline = Path(tmp) / entry
        text = timeline.read_text()
        require(re.search(rf"^composition fps {fps}/1 size 1920x1080\b", text, re.M), "Wrong format")
        ends = re.findall(r"^\[\d+,(\d+)\) V\d+\s", text, re.M)
        require(ends and max(map(int, ends)) == frames, "Wrong edit length")
        projects = [timeline.parent]
        if "thumbnail.nothing" in files:
            projects.append(Path(tmp) / "thumbnail.nothing")
        for project in projects:
            report = json.loads(subprocess.check_output([runtime, "check", str(project)], cwd=tmp))
            require(report["missingFamilies"] == [], f"Missing fonts {report['missingFamilies']}")
        print(f"Checked {entry} · {frames} frames · {len(files)} files")


if __name__ == "__main__":
    _, commit, source, tree, output, entry, binary, fps, frames = sys.argv
    package(commit, source, Path(tree), Path(output), entry, binary, int(fps), int(frames))
