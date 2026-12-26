"""The cab lamp paints across the lens and leaves a follow spot on the curtain."""

import math
from common import mix
from drawing import paint
from transitions import ease


# In Tom Tom the lens sees the lamp glass and the vellum
# head-on at the cut. Keep the same apparent radius in both cameras.
MATCH_RADIUS = 512


def streak(g, point, intensity, reach):
    """The reflection moves across the glass. The filter stays level."""
    if intensity <= 0:
        return
    lens = g.group(at=point, blend_mode="screen", opacity=intensity,
                   scale=(reach, .82 + .34*reach), pivot=(0, 0))
    lens.rect(at=(0, 0), width=1536, height=768, fill=paint.image("flare.png"))


def through_glass(g, f, centre, radius):
    """Pick up the filament, skim the bezel, leave on the brass hoop."""
    if not 376 < f < 419:
        return
    # As the filament fills the frame, stop down on the bright disc.
    # Hold the exposure across the splice, then open onto the stage.
    iris = ease((f-396)/12) - ease((f-410)/8)
    if iris:
        rim = g.group(at=centre, opacity=.95*iris)
        rim.blur(12)
        rim.path(f"M-1200 -780 H1200 V780 H-1200 Z M{-radius} 0 "
                 f"A{radius} {radius} 0 1 0 {radius} 0 "
                 f"A{radius} {radius} 0 1 0 {-radius} 0 Z", fill="#230C21FF")
    # One diffused image of the actual disc. Keep the outline and let
    # the writing emerge through the afterimage as the lens recovers.
    hot = ease((f-380)/10) - ease((f-410)/7)
    if hot:
        veil = spill(g, hot*(.69 + .31*iris), 18 + .18*min(radius, 140))
        veil.circle(at=centre, r=radius+12, fill=mix("#FFED9EFF", "#FFFCEAFF", iris))
    # The hard ray crosses the frame in camera pixels. Its source travels
    # independently of the push and finishes on the upper right rim.
    drift = ease((f-388)/20)
    angle = -.65 + .44*ease((f-409)/11)
    x = centre[0] + radius*(1.04*math.cos(angle)*drift - .37*(1-drift))
    y = centre[1] + radius*(1.04*math.sin(angle)*drift - .22*(1-drift))
    heat = ease((f-376)/12)*(1-ease((f-410)/9))
    reach = .56 + 1.12*ease((f-379)/13) + .73*ease((f-397)/11)
    streak(g, (x, y), heat, reach)


def spill(g, heat, softness):
    """Soften the painted source in camera pixels, then screen it over the shot."""
    patch = g.group(opacity=heat, blend_mode="screen")
    patch.blur(softness)
    return patch
