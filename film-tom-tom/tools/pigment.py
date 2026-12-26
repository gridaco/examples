"""Cut paint from two four-colour sheets. Nothing samples and composites each patch.

The source points are pixels of the swatches in materials/. Keep a strip of bleed
around each swatch for filtering. Patches are local to the receiving cel.
"""

from typing import NamedTuple



class Swatch(NamedTuple):
    sheet: str
    bounds: tuple[int, int, int, int]


SHEETS = ("gouache.png", "night.png")
OCHRE = Swatch(SHEETS[0], (12, 12, 615, 615))
INDIGO = Swatch(SHEETS[0], (639, 12, 1242, 615))
CREAM = Swatch(SHEETS[0], (12, 639, 615, 1242))
VERMILION = Swatch(SHEETS[0], (639, 639, 1242, 1242))
JADE = Swatch(SHEETS[1], OCHRE.bounds)
CARBON = Swatch(SHEETS[1], INDIGO.bounds)
BLUE = Swatch(SHEETS[1], CREAM.bounds)
WINE = Swatch(SHEETS[1], VERMILION.bounds)


def cut(paint, box):
    x0, y0, x1, y1 = box
    left, top, right, bottom = paint.bounds
    if not (left <= x0 < x1 <= right and top <= y0 < y1 <= bottom):
        raise ValueError(f"Brush sample {box} outside {paint}")
    return Swatch(paint.sheet, box)


def corners(rect):
    left, top, right, bottom = rect
    return [(left, top), (right, top), (right, bottom), (left, bottom)]


def lay(g, paint, box, *, opacity, mask=None, turn=0):
    """Lay a wash within the local bounds, optionally cut to a drawn contour."""
    pin(g, paint, corners(box), opacity=opacity, mask=mask, turn=turn)


def pin(g, paint, quad, *, opacity, mask=None, turn=0):
    """Carry a brush mark on four projected corners, clockwise from top left."""
    if not opacity:
        return
    layer = g.group()
    if mask:
        layer.mask().path(mask)
    mesh = layer.mesh(paint.sheet, points=corners(paint.bounds), triangles=[(0, 1, 2), (0, 2, 3)],
                      opacity=opacity)
    turn %= 4
    pose = quad[turn:] + quad[:turn]
    mesh.points.hold([(0, pose), (1, pose)], fill="freeze")
