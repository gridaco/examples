"""Make one translucent sheet of paper. Keep it still under the moving film grain."""

import numpy as np
from PIL import Image

from common import H, W


def _unit(field):
    return (field - field.mean()) / field.std()


def _noise(rng, size):
    """Interpolate a coarse field of dye into the sheet."""
    cells = rng.standard_normal((round(H/size), round(W/size)), dtype=np.float32)
    if size == 1:
        return cells
    sheet = Image.fromarray(cells).resize((W, H), Image.Resampling.BICUBIC)
    return _unit(np.asarray(sheet))


def _light(height):
    """A raised edge catches the light from the upper left."""
    dy, dx = np.gradient(height)
    return _unit(-dy - .6*dx)


def _fibres(rng, count, length):
    """Scatter tapered, slightly bent fibres with subpixel coverage."""
    sheet = np.zeros((H, W), dtype=np.float32)
    x, y = rng.uniform(0, W, count), rng.uniform(0, H, count)
    angle = rng.uniform(0, np.pi, count)
    span = length * rng.uniform(.35, 1.65, count)
    dx, dy = span * np.cos(angle), span * np.sin(angle)
    bend = rng.normal(0, .14, count)
    height = rng.uniform(.25, 1.2, count)
    for t in np.linspace(-1, 1, 2*length + 1):
        bow = bend * (1 - t*t)
        u = (x + dx*t/2 - dy*bow) % W
        v = (y + dy*t/2 + dx*bow) % H
        i, j = u.astype(int), v.astype(int)
        weight = height * (1 - .8*t*t)
        for col, wx in ((i, 1-(u-i)), ((i+1) % W, u-i)):
            for row, wy in ((j, 1-(v-j)), ((j+1) % H, v-j)):
                np.add.at(sheet, (row, col), weight*wx*wy)
    # Soften the raised edge over a pixel to keep it from sparkling.
    for axis in (0, 1):
        sheet = .70*sheet + .15*(np.roll(sheet, 1, axis) + np.roll(sheet, -1, axis))
    return _unit(sheet)


def generate():
    """Return a repeatable straight-alpha RGBA overlay for normal compositing."""
    rng = np.random.default_rng(8027)
    dye = .54*_noise(rng, 104) + .36*_noise(rng, 36) + .21*_noise(rng, 17)
    folds = _noise(rng, 20) + .34*_noise(rng, 10) + .11*_noise(rng, 5)
    relief = dye + .52*_light(abs(folds)) + .36*_light(abs(_noise(rng, 9)))
    for count, length, strength in ((26500, 22, .47), (131000, 5, .22)):
        pulp = _fibres(rng, count, length)
        relief += strength * (_light(pulp) + .55*pulp)
    relief += .28*_light(_noise(rng, 2)) + .21*_noise(rng, 1)

    # White specks lift the silhouettes quickly. Give the dark side of
    # each crease more opacity to carry texture through the lit rooms.
    tone = _unit(relief)
    opacity = np.where(tone > 0, tone*4.5, -tone*13)
    ink = (tone > 0).astype('uint8') * 255
    rgba = Image.fromarray(ink).convert("RGBA")
    rgba.putalpha(Image.fromarray(np.rint(opacity).clip(0, 25).astype('uint8')))
    return rgba
