"""Keep the narrator’s copy and the captions on V5 together."""

from pathlib import Path

import nothing as n
from nothing import paint


# One row per paragraph in narrator.md. The end is exclusive. For longer
# paragraphs, name the first words of each new caption and when it appears.
PARAGRAPHS = (
    (242, 327),
    (337, 381),
    (398, 574, (475, "It’s pretty"), (531, "how far")),
    (578, 643),
    (643, 759, (680, "Hide that"), (733, "Hold still")),
    (759, 804),
    (872, 920),
    (946, 1030),
    (1048, 1138),
    (1149, 1300, (1232, "could you")),
    (1300, 1440, (1360, "Or here"), (1391, "Anywhere")),
    (1492, 1584, (1519, "Only one")),
    (1584, 1639),
    (1639, 1743, (1716, "There’s my")),
    # Leave the five notes of the ruler clear.
    (1804, 1884),
    (1895, 2010, (1958, "Vega hardly")),
    (2010, 2071),
    (2086, 2175),
    (2189, 2270),
    (2305, 2440, (2374, "against the stars")),
    (2440, 2511),
    (2511, 2611, (2555, "Vega drifts")),
    (2611, 2668),
    (2668, 2705),
    (2716, 2796),
    (2796, 2929, (2859, "The width")),
    (2929, 3056, (2970, "the farther"), (3017, "before they")),
    (3079, 3217, (3171, "where would")),
    (3259, 3331),
    (3366, 3445),
    (3457, 3552, (3515, "right now")),
    (3552, 3634),
    (3651, 3711),
)


def cues(root: Path):
    """Yield (first frame, exclusive end, words) for playback or a subtitle export."""
    copy = (root / "narrator.md").read_text(encoding="utf-8")
    paragraphs = [p for p in copy.split("\n\n") if p.strip() and not p.startswith("# ")]
    if len(paragraphs) != len(PARAGRAPHS):
        raise ValueError("Give each paragraph in narrator.md one timing row in subtitles.py")

    previous_end = 0
    for text, (first, end, *breaks) in zip(paragraphs, PARAGRAPHS):
        words = " ".join(text.split())
        if first < previous_end or first >= end:
            raise ValueError(f"Check caption timing at frame {first}")
        for frame, phrase in breaks:
            before, found, rest = words.partition(" " + phrase)
            if not found or not first < frame < end:
                raise ValueError(f"Check the caption break at {frame} before {phrase!r} in {text!r}")
            yield first, frame, before
            first, words = frame, phrase + rest
        yield first, end, words
        previous_end = end


def drawing(root: Path) -> n.Drawing:
    """Hold the shade under consecutive lines. Drop it during each pause."""
    scene = n.Scene(1920, 1080, fps=24)
    group = scene.group(name="read-along", opacity=0)
    shade = paint.linear(
        (0, 864), (0, 1080),
        [(0, "#04081E00"), (0.62, "#04081EAD"), (1, "#04081EB7")],
    )
    group.rect(at=(0, 0), offset=(0, 864), anchor=(0, 0), width=1920, height=216, fill=shade)
    title = group.text(
        "", at=(960, 994), font="Avenir Next", size=47, weight=600,
        anchor="middle", fill="#FFF4DDFF",
    )

    # A new line at the previous line’s end replaces its blank on that frame.
    lines = {0: " "}
    for first, end, words in cues(root):
        lines[first] = words
        lines[end] = " "
    visibility = []
    for frame, words in lines.items():
        visible = int(bool(words.strip()))
        if not visibility or visibility[-1][1] != visible:
            visibility.append((frame, visible))
    group.opacity.hold(visibility, fill="freeze")
    title.value.hold(list(lines.items()), fill="freeze")
    return scene.freeze()


def srt(root: Path) -> str:
    """A switchable English track for versions with V5 hidden."""
    def clock(frame):
        seconds, ms = divmod(round(frame * 1000 / 24), 1000)
        minutes, seconds = divmod(seconds, 60)
        hours, minutes = divmod(minutes, 60)
        return f"{hours:02d}:{minutes:02d}:{seconds:02d},{ms:03d}"

    return "\n".join(
        f"{i}\n{clock(first)} --> {clock(end)}\n{words}\n"
        for i, (first, end, words) in enumerate(cues(root), 1)
    )


if __name__ == "__main__":
    print(srt(Path(__file__).resolve().parent.parent), end="")
