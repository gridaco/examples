"""Make a portable UHD wink from the live 86-frame shot and its brush tips."""
import argparse
from pathlib import Path
from shutil import copyfile
import xml.etree.ElementTree as ET

from draw.paper import FILM, K


def prepare(destination):
    scene = FILM / "a-thought.nothing"
    timeline = (FILM / "wink" / "composition.timeline").read_text()
    if "../a-thought.nothing" not in timeline or "1920x1080" not in timeline:
        raise ValueError("Check the source and size of film/wink before preparing the insert.")
    drawing = ET.parse(scene)
    sheet = drawing.getroot()
    sheet.set("width", "3840")
    sheet.set("height", "2160")
    # Scale the pencil field once. All nested drawings, coordinates and
    # timings stay in the same units as the shot used in the film.
    group = sheet.find("group")
    for name in ("scale-x", "scale-y"):
        if abs(float(group.get(name)) - K) > .001:
            raise ValueError("The master drawing has a different field scale.")
        group.set(name, f"{2*K:.8f}")

    destination.mkdir(parents=True)
    drawing.write(destination / scene.name, encoding="utf-8")
    # Follow references relative to the drawing that uses them, including
    # the same small star that the passenger sees from the window.
    visited = {scene}
    pending = [scene]
    while pending:
        parent = pending.pop()
        for node in ET.parse(parent).iterfind(".//*[@href]"):
            source = (parent.parent / node.get("href")).resolve(strict=True)
            target = destination / source.relative_to(FILM)
            if source in visited:
                continue
            visited.add(source)
            target.parent.mkdir(parents=True, exist_ok=True)
            copyfile(source, target)
            if source.suffix == ".nothing":
                pending.append(source)
    timeline = timeline.replace("1920x1080", "3840x2160").replace("../a-thought.nothing", scene.name)
    (destination / "composition.timeline").write_text(timeline)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("destination", type=Path, help="new folder for the standalone project")
    prepare(parser.parse_args().destination)
