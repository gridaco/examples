"""Make the one stationary streak filter used on the cab and drum.

Run separately to change the glass. Nothing animates and composites
the resulting source image, which is bundled with the other materials.
"""

import math
from pathlib import Path

import numpy as np
from PIL import Image


def diffraction():
    # Six bowed blades with fine vertical filaments through the pupil.
    # Their spacing breaks up the long horizontal ray into narrow glints.
    y, x = np.mgrid[-328:328, -328:328].astype(np.float32)
    d = np.maximum(abs(x), .5*abs(x) + .8660254*abs(y))
    pupil = np.clip(264 - d - .00042*(x*x + y*y - d*d), 0, 1)
    for centre, width in (
        (-162.4, .8), (-143.7, 1.2), (-119.5, 1.1), (-86.2, 1),
        (-36.4, 1.7), (-11, 1.3), (28.2, 1.2), (69.4, 1.5),
        (99.5, 1.1), (147.3, 1.6), (163.3, .8), (229.5, 1.5),
    ):
        pupil *= np.clip(abs(x-centre) - width/2 + .5, 0, 1)
    iris = np.zeros((1536, 1536), dtype=np.float32)
    iris[440:1096, 440:1096] = pupil
    return np.abs(np.fft.fftshift(np.fft.fft2(iris))/pupil.sum())**2


def plate():
    power = diffraction()
    y, x = np.mgrid[-384:384, -768:768].astype(np.float32)
    light = np.zeros((*x.shape, 3), np.float32)
    # Sample the same diffraction pattern at successive wavelengths.
    # Longer wavelengths travel further out along the streak.
    for nm in range(430, 711, 7):
        u, v = x*(566/nm)*.53 + 768, y*(566/nm) + 768
        a, b = u.astype(int), v.astype(int)
        du, dv = u-a, v-b
        band = ((1-dv)*((1-du)*power[b,a] + du*power[b,a+1])
                + dv*((1-du)*power[b+1,a] + du*power[b+1,a+1]))
        for layer, base, lamp in zip(light.transpose(2, 0, 1), (615, 555, 465), (1, .59, .26)):
            layer += lamp * math.exp(-.5*((nm-base)/42)**2) * band/15
    trim = np.clip((768-abs(x))/300, 0, 1) * np.clip((384-abs(y))/140, 0, 1)
    rgb = 255 * trim[:,:,None] * (1-np.exp(-128*light**.47))
    return Image.fromarray(rgb.astype('uint8'))


if __name__ == "__main__":
    plate().save(Path(__file__).resolve().parents[1] / "materials" / "flare.png")
