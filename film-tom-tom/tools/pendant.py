"""Heat and ink on the underside of a theatre pendant."""

import pigment
from common import mix
from cutouts import place
from drawing import paint
from rig import Chan
from transitions import ease


# The flex takes the impulse before the heavy shade. Let it swing once
# and return as the performer steps into the pool of light.
SWING = Chan(1).keys([(614, 1), (622, -6), (633, 8), (641, -3.5),
                      (650, 3.5), (661, -1)])
ENAMEL = ("M-59 -211 Q-14 -219 56 -212 L71 -161 "
          "C82 -105 117 -64 216 -34 L237 -26 L243 2 "
          "Q13 36 -246 3 L-241 -23 C-138 -57 -84 -116 -72 -163 Z")
RIM = ("M-243 -20 C-126 -52 162 -56 241 -24 L245 -2 "
       "Q-12 69 -247 2 Z")
MOUTH = ("M-247 1 C-222 -48 204 -55 245 -4 C247 56 -216 61 -247 1 Z")


def room(g, f):
    lift = ease((f-649)/12)
    if lift >= 1:
        return
    # Raked light from the window. The deep teal is the unlit plaster.
    wall = g.group(opacity=1-ease((f-650)/10))
    wall.path("M-340 -21 H2320 V1640 H-340 Z", fill=paint.radial((977, 655), 1150, [
        (0, "#078675FF"), (.58, "#005561FF"), (1, "#121332FF")]))
    pigment.lay(wall, pigment.JADE, (-211, -64, 2138, 1317), turn=1, opacity=.39)
    panes = ("M-71 -51 L283 -22 L-89 733 Z M363 -44 L882 -31 L411 1127 "
             "L-142 1140 Z M937 -43 L1348 -36 L1106 1121 L533 1198 Z")
    wall.path(panes, fill="#6DE9AC32")
    pigment.lay(wall, pigment.JADE, (-121, -57, 1394, 1133), mask=panes, opacity=.46)
    wall.path("M-73 463 Q305 339 2002 57 L1928 100 Q855 271 -12 521 Z "
              "M-18 547 L2047 95 L1996 115 Z", fill="#08213A52")
    glaze = ("M1508 -45 L1654 -36 Q1559 632 1572 1051 L1360 1164 Z "
             "M1722 -38 L2001 -25 L2077 1149 L1624 1161 Z")
    pigment.lay(wall, pigment.BLUE, (1320, -49, 2086, 1177), mask=glaze, turn=1, opacity=.19)
    # The camera backs out of the beam. The lamp at the front of the
    # drawing clears the top edge faster than the silhouette behind it.
    shade = place(g, (960-165*lift, -21-538*lift), SWING.at(f))
    charge = ease((f-631)/4)
    bell = place(shade, (0, 421))
    cone(bell, charge, lift)
    shade.path("M-7 0 Q-1 108 -9 176 L6 182 Q13 91 4 -4 Z", fill="#130D24FF")
    shade.path("M2 -1 Q8 78 0 149 L4 158 Z", fill="#BF805988")
    metal(bell, charge)


def cone(g, charge, lift):
    if charge < .001:
        return
    r = 701 + 842*lift
    wash = g.group(opacity=charge*(1-lift**2))
    wash.circle(at=(0, 163), r=r, fill=paint.radial((0, 0), r, [
        (0, "#FFE09A98"), (.58, "#F3BE3F31"), (1, "#FBC86700")]))
    # Fan out from two fixed points just inside the rolled lip.
    reach = 1050 + 1350*lift
    shape = f"M-226 2 Q{-489-490*lift} 604 {-reach} 1683 H{reach} L224 -5 Z"
    wash.path(shape, fill=paint.linear((0, 0), (-132, 1213), [
        (0, "#FFF3ABEC"), (.39, "#FBD05BB4"), (1, "#FEB64A20")]))
    pigment.lay(wash, pigment.CREAM, (-reach-8, -9, reach+8, 1758), opacity=.28, turn=1, mask=shape)
    wash.path("M-203 -3 L-762 1328 L-147 14 Z M186 1 L521 1305 L219 3 Z "
              "M-109 20 L-157 776 L40 16 Z", fill="#FFFAAD43")


def metal(g, heat):
    # Trumpet bell in blue-black enamel. A rubbed shoulder and a broken
    # line along its rolled brass lip catch the same light as the horns.
    g.path("M-32 -255 L26 -259 L37 -192 L-36 -189 Z", fill="#241024FF")
    g.path("M-22 -252 L13 -255 L4 -210 L-23 -199 Z", fill="#C95520FF")
    g.path("M-21 -248 L-5 -253 L-10 -210 L-17 -219 Z", fill="#FFBE48FF")
    g.path("M-37 -244 L29 -248 L32 -235 L-37 -230 Z", fill="#59132AFF")
    g.path(ENAMEL, fill=paint.linear((-180, -159), (190, -84), [
        (0, "#07091CFF"), (.49, "#2B3850FF"), (.62, "#142038FF"), (1, "#180C23FF")]))
    pigment.lay(g, pigment.CARBON, (-258, -219, 252, 25), opacity=.62, mask=ENAMEL, turn=1)
    glaze = ("M-40 -194 Q-53 -77 -165 -43 L-133 -45 L-165 -31 "
             "L-36 -42 Q-15 -122 -8 -192 Z M5 -172 L-10 -53 L3 -60 Z")
    g.path(glaze, fill="#265C66FF")
    pigment.lay(g, pigment.JADE, (-177, -204, 13, -18), opacity=.57, mask=glaze, turn=1)
    g.path("M-29 -188 Q-60 -58 -139 -36 Q-64 -88 -45 -173 L-54 -132 Z "
           "M-18 -151 Q-42 -74 -67 -61 L-49 -88 L-51 -76 Z", fill="#81CCAF9D")
    g.path("M-59 -209 Q-20 -220 56 -213 L61 -199 Q19 -204 -64 -194 Z "
           "M-68 -179 L66 -188 L69 -181 Q-27 -177 -69 -169 Z", fill="#C2722AFF")
    g.path("M-57 -208 Q-24 -217 18 -212 L-53 -203 Z M-64 -179 L-4 -182 L-49 -176 Z",
           fill="#FFE18BFF")
    g.path(RIM, fill="#DC7026FF")
    pigment.lay(g, pigment.OCHRE, (-252, -51, 251, 56), mask=RIM, opacity=.66)
    g.path("M-223 -23 Q-147 -45 -29 -42 L-161 -31 L-107 -32 L-208 -17 Z "
           "M101 -42 L215 -30 L169 -31 Z", fill="#FFD46BFF")
    g.path(MOUTH, fill="#451129FF")
    lining = place(g, (0, 1), sx=.96, sy=.81)
    lining.path(MOUTH, fill=paint.radial((-17, 3), 241, [
        (0, mix("#BC542AFF", "#FFFEE2FF", heat)), (.71, mix("#853222FF", "#FFDE76FF", heat)),
        (1, mix("#3E1526FF", "#F67C18FF", heat))]))
    pigment.lay(lining, pigment.CREAM, (-258, -50, 260, 59), opacity=.16+.27*heat, mask=MOUTH)
    if heat:
        glow = g.group(opacity=heat, blend_mode="screen")
        glow.blur(21)
        glow.ellipse(at=(0, 5), rx=182, ry=25, fill="#FFA625C1")
