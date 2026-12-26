"""The writer's hands. Register individual pads to the typewriter key tops."""

from functools import lru_cache

from common import INK
from cutouts import place
from rig import Chan


# Draw from the back of the left hand. Reflect that drawing for the right
# hand, including its keyboard. The little finger faces the outer edge.
# Each pose holds the knuckle line, then little, ring, middle, index and thumb.
HOME = (666, 996, 555, 931, 631, 894, 716, 881, 792, 921, 857, 1024)
# Push with the pad on the near end. Keep the thumb curled towards the palm.
LEVER = (166, 782, 66, 719, 119, 678, 181, 663, 255, 659, 329, 792)
PUSH = (177, 778, 79, 728, 131, 693, 185, 677, 255, 659, 333, 802)
SHAPES = {
    "W": (635, 962, 523, 876, 607, 810, 686, 839, 757, 884, 821, 993),
    "E": (644, 960, 533, 890, 613, 854, 708, 810, 786, 876, 833, 991),
    "R": (679, 955, 568, 896, 639, 857, 722, 839, 809, 810, 865, 994),
    "T": (754, 948, 638, 884, 719, 846, 807, 836, 910, 810, 929, 999),
    "D": (682, 1002, 565, 941, 657, 915, 758, 890, 821, 939, 873, 1028),
    "A": (642, 995, 556, 890, 628, 900, 702, 893, 777, 933, 832, 1027),
    "N": (632, 1028, 512, 950, 584, 921, 667, 917, 758, 970, 828, 1048),
    "B": (705, 1030, 596, 954, 676, 919, 755, 922, 859, 970, 902, 1054),
    " ": (708, 1005, 599, 941, 678, 898, 757, 891, 834, 932, 906, 1047),
}
SHAPES["Y"] = SHAPES["T"]
SHAPES["I"] = SHAPES["E"]
DIGIT = {"A": 0, "W": 1, "E": 2, "D": 2, "I": 2, "R": 3, "T": 3, "Y": 3, "N": 3, "B": 3, " ": 4}


def shift(pose, dx, dy):
    return tuple(v + (dx if i % 2 == 0 else dy) for i, v in enumerate(pose))


@lru_cache(maxsize=2)
def score(right):
    from carriage import IMPACTS, KEYS, LEVER as handle, RETURNS

    track = Chan(shift(HOME, -105, 245))
    beats = [(t, k) for t, k in IMPACTS.items() if (k in "IYBN ") == right]
    for i, (t, k) in enumerate(beats):
        # Aim the pad a frame ahead. Keep the tip on the cap while the
        # knuckles bob and the neighbouring fingers lift in counterpoint.
        x, y = KEYS[k]
        for dt in (-1, 0, 1):
            pose = list(SHAPES[k])
            pose[1] += (0, 8, 2)[dt + 1]
            for j in range(5):
                if j == DIGIT[k]:
                    pose[2 + j * 2] = 1920 - x if right else x
                    pose[3 + j * 2] = y + (-7, 10, -2)[dt + 1]
                elif not dt:
                    pose[3 + j * 2] -= 9 if abs(DIGIT[k] - j) == 1 else 4
            track.key(t + dt, tuple(pose))
        if i + 1 < len(beats):
            pause = beats[i + 1][0] - t
            if 7 <= pause < 18:
                track.key(t + pause // 2, HOME)

    if right:
        track.key(1046, shift(HOME, -90, 230)).key(1054, HOME, "out")
        track.key(1125, HOME)
        track.key(1129, shift(HOME, -108, -30), "in")
        track.key(1132, shift(HOME, -315, -186), "lin")
        track.key(1135, shift(LEVER, -109, -38), "lin")
        track.key(1139, shift(LEVER, -640, -260))
    else:
        track.key(1046, shift(HOME, -380, 200))
        track.key(1049, shift(LEVER, -24, 86))
        for start, stop in RETURNS:
            for f in range(start, stop + 1):
                u = (f - start) / (stop - start)
                curl = tuple(a + (b - a) * u for a, b in zip(LEVER, PUSH))
                track.key(f, shift(curl, handle.at(f), 0))
        track.key(1059, HOME)
        track.key(1081, shift(HOME, -120, -38), "in")
        track.key(1093, HOME)
        track.key(1131, shift(HOME, -30, 12))
        track.key(1140, shift(HOME, -171, 320), "in")
    return track


def pose_at(f, right):
    """Carry the idle fingers through each strike. The active pad stays pinned."""
    from carriage import IMPACTS

    track = score(right)
    if not (1057 <= f <= 1127) or (not right and 1081 <= f <= 1093):
        return track.at(f)
    before, at, after = (track.at(t) for t in (f - 1, f, f + 1))
    pose = [(a + 2 * b + c) / 4 for a, b, c in zip(before, at, after)]
    for t in (f - 1, f, f + 1):
        key = IMPACTS.get(t)
        if key and (key in "IYBN ") == right:
            start = 2 + 2 * DIGIT[key]
            pose[start : start + 2] = at[start : start + 2]
    return pose


def contour(pose):
    """Trace one unbroken outline from the little finger to the thumb.

    The pad is the contact, not a joint. Fan the webbing partway towards
    the reaching fingers and turn each cap with the direction of its shaft.
    """
    x, y = pose[:2]
    pads = [(a-x, b-y) for a, b in zip(pose[2::2], pose[3::2])]
    bases = [root + .32*(tip-root) for root, (tip, _) in
             zip((-81, -29, 24, 78), pads)]
    webs = (24, 6, 5)
    edges = []
    lights = []
    for j, ((tx, ty), root, r) in enumerate(zip(pads, bases, (14, 16, 17, 16.5))):
        # A fingertip turns more upright as the finger curls down onto
        # the front row. Keep the tangent continuous around the fingertip.
        slope = .58*(tx-root)/max(76, -ty) + (-.10, -.035, .025, .12)[j]
        half = r/(1+slope*slope)**.5

        def tip(side, length=0):
            return f"{tx+half*(side+slope*length):.2f} {ty+half*(side*slope-length):.2f}"

        left, right = tip(-1), tip(1)
        cap = f"C{tip(-1,1.34)} {tip(1,1.34)} {right}"
        # This is the very same curve as the outside of the pad. The
        # return runs inside the ink so no key colour can leak through.
        lights.append(f"M{left} {cap} C{tip(.91,1.03)} {tip(-.82,1.14)} {left} Z")
        if j == 0:
            start = f"M-82 153 C-105 110 -114 84 {root-19} 32"
        else:
            prev = bases[j-1]
            mid = (prev+root)/2
            h = webs[j-1]
            start = f"C{mid-6} {h+5} {mid+6} {h+5} {root-21} {h-10}"

        rise = min(38, -ty*.36)
        a = webs[j-1]-10 if j else 32
        b = webs[j]-10 if j<3 else 29
        bend = (-4, -2, 0, 4)[j]
        up = f"C{root-21+bend} {a+(.35*(ty-a))} {tip(-1,-rise/r)} {left}"
        down = f"C{tip(1,-rise/r)} {root+21+bend} {b+(.35*(ty-b))} {root+21} {b}"
        edges.append(f"{start} {up} {cap} {down}")

    tx, ty = pads[-1]
    end = f"{tx+15} {ty+14}"
    cap = f"C{tx+3} {ty-33} {tx+33} {ty-9} {end}"
    # Broad thenar pad. Let the web open up when the thumb hits space.
    web = 57 + ty*.41
    edges.append(f"C{bases[-1]+21} {web+18} {tx-45} {ty+4} {tx-14} {ty-13} {cap} "
                 f"C{tx-11} {ty+47} 108 133 77 152 L-82 153 Z")
    lights.append(f"M{tx-14} {ty-13} {cap} C{tx+27} {ty-7} {tx+3} {ty-25} {tx-14} {ty-13} Z")
    return " ".join(edges), " ".join(lights)


def hand(g, pose):
    h = place(g, pose[:2])
    shape, lights = contour(pose)
    h.path("M-82 141 L77 141 L36 477 L-157 474 Z", fill="#181326FF")
    h.path(shape, fill=INK)
    h.path(lights, fill="#F6AC63FF")
    h.path("M-88 133 Q-22 152 87 131 L80 151 Q-5 171 -87 152 Z", fill="#FFE0A6FF")


def play(g, f):
    if not 1042 <= f <= 1140:
        return
    for right in (False, True):
        pose = pose_at(f, right)
        layer = place(g, (1920, 0), sx=-1) if right else g
        hand(layer, pose)
