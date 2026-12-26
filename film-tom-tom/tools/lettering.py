"""Outline the theatre, closing card and typewriter lettering."""

from functools import cache
from pathlib import Path
from typing import NamedTuple

import pigment

TITLE = "Tom Tom"
SUBTITLE = "In a New York Minute"
FONTS = Path(__file__).resolve().parent.parent / "fonts"


class Letter(NamedTuple):
    x: float
    width: float
    outline: str


@cache
def face(label, ribbon=False):
    from fontTools.pens.boundsPen import BoundsPen
    from fontTools.ttLib import TTFont

    if ribbon:
        font = TTFont(FONTS / "specialelite/SpecialElite-Regular.ttf")
        glyphs = font.getGlyphSet()
    elif label:
        font = TTFont(FONTS / "josefinsans/JosefinSans[wght].ttf")
        glyphs = font.getGlyphSet(location={"wght": 580})
    else:
        font = TTFont(FONTS / "limelight/Limelight-Regular.ttf")
        glyphs = font.getGlyphSet()
    cap = BoundsPen(glyphs)
    glyphs["H"].draw(cap)
    return glyphs, font.getBestCmap(), cap.bounds[3]


@cache
def line(text, height, tracking, *, label=False, cutouts=False, ribbon=False):
    """Set these capitals from their ink edges. Loose paper letters have an even gap."""
    from fontTools.pens.boundsPen import BoundsPen
    from fontTools.pens.svgPathPen import SVGPathPen
    from fontTools.pens.transformPen import TransformPen

    glyphs, cmap, cap = face(label, ribbon)
    scale = height / cap
    pen = 0
    letters = []
    for char in text:
        glyph = glyphs[cmap[ord(char)]]
        if char == " ":
            pen += glyph.width * scale + tracking
            continue
        bounds = BoundsPen(glyphs)
        glyph.draw(bounds)
        left, _, right, _ = bounds.bounds
        width = (right - left) * scale
        path = SVGPathPen(glyphs, ntos=lambda v: str(round(v, 2)))
        glyph.draw(TransformPen(path, (scale, 0, 0, -scale, -left * scale, height)))
        if not letters:
            pen = 0 if cutouts else -left * scale
        x = pen if cutouts else pen + left * scale
        letters.append(Letter(x, width, path.getCommands()))
        pen += (width if cutouts else glyph.width * scale) + tracking
    return letters[-1].x + letters[-1].width, tuple(letters)


@cache
def brush_script(text, height):
    """Keep the original joins and cut the whole inscription from one wash."""
    from fontTools.pens.boundsPen import BoundsPen
    from fontTools.pens.svgPathPen import SVGPathPen
    from fontTools.pens.transformPen import TransformPen
    from fontTools.ttLib import TTFont

    with TTFont(FONTS / "yellowtail/Yellowtail-Regular.ttf") as font:
        glyphs = font.getGlyphSet()
        cmap = font.getBestCmap()
        run = []
        bounds = BoundsPen(glyphs)
        x = 0
        for char in text:
            glyph = glyphs[cmap[ord(char)]]
            glyph.draw(TransformPen(bounds, (1, 0, 0, 1, x, 0)))
            run.append((glyph, x))
            x += glyph.width
        left, bottom, right, top = bounds.bounds
        s = height / (top - bottom)
        path = SVGPathPen(glyphs, ntos=lambda v: str(round(v, 2)))
        for glyph, x in run:
            glyph.draw(TransformPen(path, (s, 0, 0, -s, (x-left)*s, top*s)))
        return (right-left)*s, path.getCommands()


def print_letter(g, letter, height, index, base, swatch, strength):
    """Cut a fresh strip of gouache for each letter, in the letter's own coordinates."""
    g.path(letter.outline, fill=base)
    # Sample at a common brush scale even for narrow stems. The cut and
    # direction stay fixed across camera moves and registration changes.
    side = max(95, round(1.6 * height))
    across = max(72, round(side * letter.width / height))
    turn = (1, 3, 0, 1, 2, 3, 1)[index % 7]
    w, h = (side, across) if turn % 2 else (across, side)
    left, top, right, bottom = swatch.bounds
    x = left + (index*157 + 39) % (right-left-w)
    y = top + (index*89 + 81) % (bottom-top-h)
    strip = pigment.cut(swatch, (x, y, x+w, y+h))
    pigment.lay(g, strip, (-4, -8, letter.width+4, height+10),
                mask=letter.outline, turn=turn, opacity=strength)
