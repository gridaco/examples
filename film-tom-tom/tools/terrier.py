"""The terrier hears the rat before its owner does. Coordinates in the TV card."""

import math

import cutouts
from cast import CHANNELS, CLICKS
from common import mix
from drawing import paint
from rig import Chan

INK = "#0C0A14FF"
TAG = "#FFCD61FF"


def expression(skull, f, rim):
    """Open wide, look past the lifted snout, then follow the rat's jump."""
    surprise = Chan(0).keys([(418, 0), (420, 1, "out"), (422, 1), (426, 0)]).at(f)
    eye = cutouts.place(skull, (-16, -14), 6, 1 + .38*surprise, 1 + .56*surprise)
    if f < 419 or f in (429, 430):
        eye.path("M-6 -1 Q-1 1 4 -1 Q0 4 -6 -1 Z", fill=rim)
    else:
        eye.path("M-3 0 C-4 -4 2 -5 3 -1 Q4 3 0 3 Q-3 3 -3 0 Z", fill="#FFF1BFFF")
        look = Chan(0).keys([(419, -.35), (424, .90), (428, .12), (432, .58)]).at(f)
        eye.ellipse(at=(-1.1, look), rx=1.66, ry=1.87, fill=INK)
    eye.path("M-4 -5 Q0 -9 5 -3 Q1 -7 -4 -5 Z", fill=rim)


def dog(g, f):
    """Keep the paws planted as the chest springs up. The ears go first."""
    place = cutouts.place
    channel = next(name for start, name in reversed(CHANNELS) if f >= start)
    room, light = cutouts.CHANNEL_LIGHT[channel]
    flick = f - max((k for k in CLICKS if k <= f), default=-100)
    rim = mix(light, "#FFF6D8FF", .35)
    # Backlight the terrier. Let the left edge follow the man's trouser
    # seam, with the toe of the shoe in front of the pool of light.
    pool = mix(room, light, .84 if flick in (0,2) else .68)
    g.path("M408 708 L518 713 L514 870 L315 870 L315 853 L415 853 "
           "Q425 832 366 821 L345 795 L352 793 L334 753 Z", fill=pool)
    g.path("M430 710 L446 710 L428 854 L424 854 Z M483 712 L500 712 L510 854 L506 854 Z",
           fill=mix(INK, pool, .56))
    # A short, broken stroke under the paws and a wash under the haunch.
    g.path("M360 855 Q387 850 434 850 Q484 848 495 855 L479 856 "
           "L491 858 Q434 861 397 857 L383 858 L391 856 Z", fill="#120D2366")

    # A quick intake of breath, a pair of barks and the recoil.
    lift = Chan(0).keys([(419, 0), (424, 1.0, "io"), (426, 1.05),
                         (429, .93), (436, 1)]).at(f)
    ear = Chan(0).keys([(417, 0), (419, 1), (421, .55), (424, 1),
                        (427, .74), (431, 1)]).at(f)
    nod = Chan(-2).keys([(417, -2), (420, 11), (422, 5),
                         (425, 39, "out"), (429, 18), (434, 27),
                         (443, 17), (450, 4), (466, 13)]).at(f)
    jaw = Chan(0).keys([(422, 0), (425, 1, "out"), (428, 0), (432, .91, "out"), (435, 0)]).at(f)
    tick = (0, .8, 1, .4, .15)[flick] if 0 <= flick < 5 else 0
    if f >= 466:
        # Follow the mouse up the ledge. One last bark answers the leap.
        nod += Chan(0).keys([(466,0), (475,15), (483,5), (495,20),
                             (499,11), (504,35), (509,-2), (521,14), (534,0)]).at(f)
        jaw = Chan(0).keys([(499,0), (503,.95), (508,0)]).at(f)
        lift += Chan(0).keys([(466,0), (482,-.16), (493,0), (499,-.24),
                              (504,.11), (510,-.17), (520,0), (534,-.19)]).at(f)
    x, y = 419-21*lift, 816-51*lift
    # Tail and far foreleg. The hindquarters stay on the floor.
    wag = 15*math.sin((f-422)*.82)*max(0, min(1, (452-f)/12))
    if f >= 466:
        wag = 19*math.sin((f-466)*.56)
    tail = place(g, (465,836), -76 + lift*(76+wag))
    tail.path("M-6 0 C18 -3 18 -23 22 -34 Q33 1 2 7 Z", fill=INK)
    # A sliver of light keeps the two forepaws distinct from the shoe.
    cx, cy = x+11, y+16
    g.path(f"M{cx-12} {cy-2} L{cx-4} {cy+7} L397 852 L379 852 "
           "Q378 845 390 845 Z", fill=INK)
    wash = mix(INK, light, .24)
    coat = paint.radial((455, 793), 48, [(0, wash), (1, INK)])
    g.path(f"M{x-9} {y+4} L{x+13} {y-9} Q{x+36} {y-17+49*lift} 456 801 "
           "Q478 804 476 838 Q475 853 456 854 L425 854 Q425 846 437 845 "
           f"L{cx+7} {cy+7+26*lift} L414 854 L395 854 Q394 846 405 846 "
           f"L{cx-7} {cy+8} Q{x-12} {y+20} {x-9} {y+4} Z", fill=coat)
    g.path("M452 800 Q473 802 476 826 Q470 806 452 800 M465 805 "
           "L473 815 L470 813 L475 822 Z", fill=mix(INK, light, .72))
    g.path("M439 834 Q445 817 464 817 Q448 820 443 830 L448 826 L441 836 "
           "L443 831 Z M428 850 Q432 844 442 848 Q432 846 428 850 Z", fill=wash)
    g.path("M425 852 Q426 847 434 845 Q426 823 453 816 Q433 825 439 846 Z",
           fill=mix(INK, light, .62))
    g.path("M365 820 Q390 824 397 830 L393 831 Q377 829 365 820 Z", fill=rim)
    g.path("M396 823 L391 845 Q381 845 379 852 Q377 842 388 841 Z", fill=rim)
    g.path("M402 824 L406 845 Q396 847 395 853 Q391 846 402 843 Z", fill=rim)
    # Two small ears with separate hinges, a terrier beard and an opening jaw.
    skull = place(g, (x, y), nod+3*tick)
    far = place(skull, (-12,-18), (1-ear)*58-13)
    far.path("M-9 5 L-12 -25 Q5 -17 9 3 Z", fill=INK)
    face = paint.radial((-10, -30), 31, [(0, wash), (1, INK)])
    skull.path("M-47 -9 L-24 -13 Q-19 -31 3 -26 Q19 -24 18 -6 L24 3 "
               "L18 1 L21 10 L11 9 L-8 14 L-19 3 L-37 3 L-41 7 "
               "L-41 2 L-47 5 Z", fill=face)
    skull.path("M-50 -13 Q-45 -15 -41 -11 L-46 -4 Q-51 -6 -50 -13 Z", fill=INK)
    skull.path("M-49 -11 Q-47 -14 -43 -12 L-47 -11 Z "
               "M-23 -16 Q-16 -30 2 -26 Q-13 -27 -23 -16 Z", fill=rim)
    skull.path("M-45 -8 L-26 -13 L-31 -10 L-18 -12 Q-29 -7 -45 -8 Z "
               "M-21 0 Q-12 5 5 0 L0 4 L9 2 L-3 8 L0 5 L-10 8 Z",
               fill=mix(INK, light, .43))
    near = place(skull, (5,-15), (1-ear)*62+tick*32)
    near.path("M-5 1 Q-3 -21 8 -34 L15 -3 L11 4 Z", fill=INK)
    near.path("M6 -26 L8 -12 L3 -6 Z", fill=rim)
    chin = place(skull, (-16,1), -35*jaw)
    chin.path("M2 -2 L-25 1 L-22 11 L-19 6 L-14 10 L4 6 Z", fill=INK)
    expression(skull, f, rim)
    # A warm collar stays legible through all seven channels.
    skull.path("M-11 11 Q7 11 20 -1 L22 5 Q9 17 -9 17 Z", fill="#FF5736FF")
    skull.circle(at=(-8,19), r=3.6, fill=TAG)
