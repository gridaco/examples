"""Where every shot of Loose End starts, in frames. The picture and the score are both cut to this table.

All cuts fall on a half beat (6 frames) of the 120 BPM score.
"""

T = dict(TITLE=0, WANT=42, BIRD=90, THEFT=126, OUT=192, YARD=216, COST1=246, WIRE=264, COST2=294, NEST=312, NOTICE=372,
         TAUT=432, PULL1=462, TREE1=492, SKID1=516, TREE2=540, SKID2=564, FACES=588, TREE3=612, TURN=642, RUNT=660,
         SOFT=684, SNIP=720, FREE=744, WAVE=786, CODA=816, ENDT=876, END=924)

# The edit. Every scene is drawn on the clock of T (the "source"); the film is cut from it by trimming shots, as an
# editor would: (frames off the head, frames off the tail). A shot trimmed to nothing is dropped.
# The fight gets faster shot by shot: 24, 18, 18, 12, then a flash of each face. The third "he hasn't noticed" goes.
TRIM = {T["COST2"]: (18, 0), T["SKID1"]: (0, 6), T["TREE2"]: (0, 6), T["SKID2"]: (12, 0), T["FACES"]: (6, 0),
        T["FACES"] + 12: (6, 0), T["SNIP"]: (6, 0)}            # and the scissors come in already at the thread


def _keep():
    starts = sorted({v for k, v in T.items() if k != "END"} | {T["FACES"] + 12}) + [T["END"]]
    out = []
    for a, b in zip(starts, starts[1:]):
        h, t = TRIM.get(a, (0, 0))
        if a + h < b - t:
            out.append((a, a + h, b - t))          # (shot start, source in, source out)
    return out


KEEP = _keep()
LENGTH = sum(b - a for _, a, b in KEEP)


def film(f):
    """Where source frame f lands in the film, or None if it was cut out."""
    pos = 0
    for _, a, b in KEEP:
        if a <= f < b:
            return pos + (f - a)
        pos += b - a
    return pos if f >= T["END"] else None


def placed(start):
    """The film frame where the shot that starts at source frame `start` begins, or None if it was dropped."""
    for s, a, b in KEEP:
        if s == start:
            return film(a)
    return None
