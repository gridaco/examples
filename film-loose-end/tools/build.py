"""Loose End: a man knits a scarf, a bird steals the loose end for her nest, and they fight over it.

Run `python3 tools/build.py` to write the scenes and the timeline. Pass scene names to rebuild only those.
Every drawing in the film is computed here and held for two frames.
"""

from __future__ import annotations

import random
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

import nothing as n  # noqa: E402
from nothing import paint  # noqa: E402
from nothing.timeline import Timeline  # noqa: E402

import tex
from close import build_close
from ends import build_coda, build_title
from look import ART, FPS, H, W
from shots import KEEP, LENGTH, T, film
from tree import build_tree
from world import build_world

ROOT = Path(__file__).resolve().parent.parent
SCORE = "sound/score-placeholder.opus"

END = LENGTH                       # the film as cut; the scenes run on the clock of T

# (first frame, scene, marker, what the shot says)
CUT = [
    (T["TITLE"], "title", "title", "The thread writes the title"),
    (T["WANT"], "world", "want", "He knits a scarf and dreams of wearing it"),
    (T["BIRD"], "world", "bird", "A bird sees the loose end"),
    (T["THEFT"], "close", "theft", "She takes it"),
    (T["OUT"], "world", "out", "Out of the window with it"),
    (T["YARD"], "world", "yard", "Under the washing"),
    (T["COST1"], "close", "cost-1", "Row after row, his scarf runs away"),
    (T["WIRE"], "world", "wire", "Over the telephone wire"),
    (T["COST2"], "world", "cost-2", "Shorter still, and he hums"),
    (T["NEST"], "tree", "nest", "She winds it round her cold nest"),
    (T["NOTICE"], "close", "notice", "He finds three rows left"),
    (T["TAUT"], "world", "taut", "The thread snaps tight across the garden"),
    (T["PULL1"], "world", "pull", "He hauls the washing in with it"),
    (T["TREE1"], "tree", "tree-1", "The nest starts to go: she pulls back"),
    (T["SKID1"], "world", "skid-1", "His chair skids"),
    (T["TREE2"], "tree", "tree-2", "The chicks join in"),
    (T["SKID2"], "world", "skid-2", "He is dragged to the window"),
    (T["FACES"], "close", "strain-him", "He strains"),
    (T["FACES"] + 12, "tree", "strain-her", "So do they"),
    (T["TREE3"], "tree", "undone", "The nest comes apart; the smallest falls back into the bare twigs"),
    (T["TURN"], "close", "sees", "He sees it"),
    (T["RUNT"], "tree", "runt", "The smallest, alone in the cold"),
    (T["SOFT"], "close", "turn", "He softens"),
    (T["SNIP"], "close", "snip", "He cuts the thread"),
    (T["FREE"], "tree", "free", "It all lands on the birds"),
    (T["WAVE"], "world", "wave", "He wears what is left"),
    (T["CODA"], "coda", "winter", "Next winter"),
    (T["ENDT"], "title", "end-title", "The title again, and the bird"),
]

BUILDERS = {"title": build_title, "world": build_world, "close": build_close, "tree": build_tree, "coda": build_coda}


def build_overlay():
    """Paper tooth that is re-laid for every drawing, so held pictures stay alive."""
    s = n.Scene(W, H, fps=FPS)
    grain = s.rect(at=(W / 2, H / 2), width=W + 80, height=H + 80, fill=paint.image(ART + "paper.png"))
    rnd = random.Random(5)
    grain.x.hold([(f, W / 2 + rnd.randint(-36, 36)) for f in range(0, END + 1, 2)], fill="freeze")
    grain.y.hold([(f, H / 2 + rnd.randint(-36, 36)) for f in range(0, END + 1, 2)], fill="freeze")
    return s


def main():
    tex.build(ROOT / "art")
    edit = Timeline(W, H, fps=FPS, name="Loose End")
    only = [a for a in sys.argv[1:] if not a.startswith("-")]
    kept = {s: (a, b) for s, a, b in KEEP}
    for start, scene, mark, label in CUT:
        if start not in kept:
            continue                                                   # cut in the edit
        a, b = kept[start]
        edit.place(f"scenes/{scene}.nothing", start=film(a), duration=b - a, source_start=a, track="V1")
        edit.marker(mark, at=film(a), label=label)
    edit.place("scenes/paper.nothing", start=0, duration=END, track="V2")
    if (ROOT / SCORE).exists():
        edit.place(SCORE, start=0, duration=END, track="A1")
    drawings_ = {}
    for name, builder in BUILDERS.items():
        if only and name not in only and (ROOT / f"scenes/{name}.nothing").exists():
            continue
        drawings_[f"scenes/{name}.nothing"] = builder(T).freeze()
    drawings_["scenes/paper.nothing"] = build_overlay().freeze()
    for path, data in edit.files(drawings=drawings_).items():
        target = ROOT / path
        target.parent.mkdir(exist_ok=True)
        target.write_bytes(data)


if __name__ == "__main__":
    main()
