"""A painted Atlantic hemisphere for the close pass.

Each coastline is a little drawing in longitude and latitude. The central
meridian moves west, carrying the Atlantic across the disc. The projected
paths share their vertices between exposures, including at the horizon.
"""

from math import cos, radians, sin

FIRST, SECOND = '#91D8FFFF', '#FFCE66FF'


RADIUS = 35.5
EAST, WEST = -12, -77


def _project(lon, lat, meridian):
    """Pin the hidden strip of each continent to the nearest limb."""
    longitude = radians(max(-90, min(90, lon - meridian)))
    latitude = radians(lat)
    x = RADIUS * cos(latitude) * sin(longitude)
    y = -RADIUS * sin(latitude)
    return x, y


def dusk(t):
    """Upper hemisphere closed by the projected great circle at sunset."""
    r = RADIUS
    c = .55228475 * r
    y, h = round(t*r, 3), round(t*c, 3)
    return (f"M{-r} 0 C{-r} {-c} {-c} {-r} 0 {-r} C{c} {-r} {r} {-c} {r} 0 "
            f"C{r} {h} {c} {y} 0 {y} C{-c} {y} {-r} {h} {-r} 0Z")


def thin(samples, first, last, tolerance):
    """Return the required frames of a linear approximation within tolerance."""
    a, b = samples[first], samples[last]
    if last <= first + 1:
        return [first]

    def error(f):
        chord = a + (b-a) * ((f-first)/(last-first))
        return abs(samples[f] - chord)

    split = max(range(first+1, last), key=error)
    if error(split) <= tolerance:
        return [first]
    return thin(samples, first, split, tolerance) + thin(samples, split, last, tolerance)
