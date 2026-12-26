"""Set one tracked line of system type. Nothing measures the letters."""

import os
from functools import lru_cache

from drawing import n

NOTHING = os.environ.get("NOTHING_BIN", "nothing")
GOLD = "#E9C977FF"


@lru_cache(maxsize=256)
def letters(copy: str, font: str, size: float, weight: int, tracking: float):
    """x positions for each letter of a tracked line, from its left edge. Text has no letter-spacing."""
    from nothing.typography import measure
    out, pen, space = [], 0.0, size * .34
    for word in copy.split(" "):
        line = measure(word, font=font, size=size, weight=weight, executable=NOTHING)
        placed = line.draw(n.Scene(100, 100), at=(0, 0), fill="#FFFFFFFF")
        for i, piece in enumerate(placed):
            out.append((piece.text, pen + piece.x + i * tracking))
        pen += line.advance + len(placed) * tracking + space
    return out, pen - space - tracking


def set_line(parent, copy, at, *, font, size, weight=400, tracking=0, fill=GOLD):
    """Centre one tracked line on `at` and return its width."""
    marks, width = letters(copy, font, size, weight, tracking)
    left = at[0] - width / 2
    for ch, x in marks:
        parent.group(at=(left + x, at[1])).text(
            ch, at=(0, 0), font=font, size=size, weight=weight, anchor="middle", fill=fill)
    return width
