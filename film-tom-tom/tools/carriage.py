"""The piano's red lip carries the mouse past the writing credit."""

import math

import blue_room
import garret
import lettering
import manhattan
import pigment
import rooftops
import typing_hands
from mouse_cast import step
from common import CUT, mix
from cutouts import edge, place
from drawing import paint
from rat_motion import RUN
from rig import Chan
from transitions import ease

START = 1024
TEAR = 1152

# Track the falling keys on the piano, then let the runner overtake us.
# In desk space y=540 is the warm edge of the platen and x=960 the type guide.
PITCH, FEED, PRINT = 68, 136, 508
BRASS = "#FFB34AFF"
TYPE = "#261427FF"
# Print each letter behind the haunch as the runner clears its column.
# The gap between the words costs one more step on the roller.
ROLE = (1037, 1038, 1040, 1041, 1042, 1044, 1045, 1047, 1048, 1050)
# The right hand finishes DARBY while the left reaches for the return.
# The first N lands on the next accent in City Heat.
WRITERS = (
    ("IAN DARBY", (1058, 1061, 1064, 1067, 1070, 1073, 1077, 1080, 1083)),
    ("NADIA BRANDT", (1092, 1095, 1098, 1102, 1105, 1108, 1111, 1114, 1117, 1120, 1123, 1126)),
)
IMPACTS = {t: ch for text, times in WRITERS for t, ch in zip(times, text, strict=True)}
RETURNS = ((1051, 1055), (1085, 1089))
ROWS = ("QWERTYUIOP", "ASDFGHJKL", "ZXCVBNM")
KEYS = {ch: (960 + 101*(i-(len(row)-1)/2), 810 + j*80)
        for j, row in enumerate(ROWS) for i, ch in enumerate(row)}
KEYS[" "] = (1014, 1047)


def spot(count, letters):
    return 960 + ((letters-1)/2-count)*PITCH


def transport():
    # The ink strikes a stationary page. Move one letter between blows.
    track = Chan(1410).keys([(START, 1410), (1035, 960, "out"), (1052, 960)])
    for _, times in WRITERS:
        home = spot(0, len(times))
        track.key(times[0]-2, home+19, "out").key(times[0]-1, home)
        for n, f in enumerate(times):
            track.key(f, spot(n, len(times))).key(f+2, spot(n+1, len(times)), "out")
    # Centre both names for the reader before the writer takes the page.
    return track.key(1134, 969, "out").key(1135, 960)


CARRIAGE = transport()
PAPER = Chan(PRINT).keys([(1052, PRINT), (1056, PRINT-FEED-6, "out"),
                          (1057, PRINT-FEED), (1085, PRINT-FEED),
                          (1090, PRINT-2*FEED-6, "out"), (1091, PRINT-2*FEED),
                          (1128, PRINT-2*FEED), (1135, PRINT-3*FEED-4),
                          (1137, PRINT-3*FEED)])
LEVER = Chan(0).keys([(1051, 0), (1055, 192, "out"), (1058, 0),
                      (1085, 0), (1089, 296, "out"), (1092, 0)])


def line(g, text, y, f, frames=(), color=TYPE):
    # One centred slug per escapement tooth. Keep the ribbon's uneven
    # impression fixed to the sheet through both carriage returns.
    height = 70
    for n, ch in enumerate(text):
        if ch == " " or (frames and f < frames[n]):
            continue
        width, (slug,) = lettering.line(ch, height, 0, ribbon=True)
        x = 960-spot(n, len(text))
        letter = place(g, (x, y+1.8*math.sin(n*3.67+y)), 1.25*math.cos(n*5.1-y))
        place(letter, (-width/2, -height)).path(slug.outline, fill=color)


def stock(g, f):
    sheet = place(g, (CARRIAGE.at(f), PAPER.at(f)))
    paper = edge([(-645, -828), (650, -811), (634, 469), (-657, 481)], 813, f, 1.5)
    sheet.path(paper, fill=paint.linear((-421, -384), (56, 382), [
        (0, "#FFE19FFF"), (.65, "#FFF4CFFF"), (1, "#F4BB70FF")]))
    pigment.lay(sheet, pigment.CREAM, (-674, -836, 659, 490), mask=paper, opacity=.46)
    sheet.path("M-644 -747 L-621 -427 L-629 334 L-615 281 L-608 -410 Z "
               "M620 -494 L614 376 L629 215 Z", fill="#AD46152E")
    line(sheet, "WRITTEN BY", 0, f, ROLE, "#A8212BFF")
    for row, (name, times) in enumerate(WRITERS, 1):
        line(sheet, name, row*FEED, f, times)


def desk_light(g):
    g.path("M-1024 -935 H3180 V1540 H-1024 Z", fill=paint.radial((985, 349), 1320, [
        (0, "#E54524FF"), (.67, "#94202DFF"), (1, "#400E2AFF")]))
    pigment.lay(g, pigment.WINE, (-385, -291, 2467, 1429), opacity=.53)
    cast = "M-282 299 L843 -88 L2257 431 L2236 1056 L216 1301 Z"
    g.path(cast, fill="#FF56264D")
    pigment.lay(g, pigment.VERMILION, (-286, -90, 2267, 1308), mask=cast, opacity=.44)


def shell(g):
    body = ("M186 1202 L233 671 Q231 579 322 573 Q791 559 1601 568 "
            "Q1671 572 1683 654 L1741 1206 Z")
    g.path("M19 1211 L232 626 L1660 663 L1972 1220 Z", fill="#230C2CAE")
    g.path(body, fill=paint.linear((291, 613), (349, 1165), [
        (0, "#28536AFF"), (.39, "#142243FF"), (1, "#0E0B20FF")]))
    pigment.lay(g, pigment.INDIGO, (180, 534, 1748, 1230), mask=body, turn=2, opacity=.59)
    g.path("M214 1028 L235 670 Q237 581 311 582 Q263 602 259 664 L242 802 "
           "L241 745 Z M1651 618 Q1680 738 1686 1025 L1662 904 Z", fill="#658CA387")
    # The enamel picks up the amber light between the keys. Leave enough
    # value here to separate the fingers even when they cross a key shadow.
    g.path("M325 1022 L346 793 Q345 765 379 762 L1575 755 L1608 1015 Z",
           fill=paint.linear((939, 753), (959, 1031), [
               (0, "#150E27FF"), (.62, "#482339FF"), (1, "#372038FF")]))
    # Two spools, the red ribbon and a fan of dormant typebars.
    for x in (509, 1411):
        spool = place(g, (x, 691))
        spool.ellipse(at=(0, 6), rx=93, ry=59, fill="#130C22FF")
        spool.ellipse(at=(0, -3), rx=76, ry=45, fill="#5F1C37FF")
        spool.ellipse(at=(0, -6), rx=60, ry=34, fill="#231226FF")
        spool.path("M-67 -13 Q-33 -63 49 -33 Q-25 -51 -67 -13 Z", fill="#F36A48FF")
        spool.ellipse(at=(0, -7), rx=14, ry=9, fill=BRASS)
    basket = place(g, (960, 789))
    basket.path("M-300 -27 C-277 -263 254 -271 302 -30 L115 -27 Q15 -148 -119 -24 Z",
                fill="#0C091DFF")
    for i in range(-12, 13):
        a = i*.112
        basket.path(f"M{104*math.sin(a)} {-27-54*math.cos(a)} "
                    f"l{167*math.sin(a)} {-113*math.cos(a)} l5 1 Z",
                    fill="#947181FF" if i%2 else "#443954FF")
    g.path("M459 668 Q500 641 531 649 L953 551 L1392 639 Q1449 635 1472 665 "
           "L1410 656 L961 575 L513 663 Z", fill="#A22235FF")
    g.path("M514 652 L918 562 L540 650 Z M1100 587 L1437 644 L1399 641 Z", fill="#FF7554FF")


def keyboard(g, f):
    ivory = []
    for ch, (x, y) in KEYS.items():
        press = max((1-abs(f-t)/2 for t, k in IMPACTS.items() if k == ch), default=0)
        z = 10*max(0, press)
        if ch == " ":
            g.path(f"M596 {1033+z} L1321 {1029+z} L1330 {1067+z} L592 {1071+z} Z",
                   fill="#A2563DFF")
            g.path(f"M602 {1031+z} L1320 {1029+z} L1324 {1053+z} L604 {1058+z} Z",
                   fill="#FBD079FF")
            continue
        g.ellipse(at=(x, y+14), rx=43, ry=34, fill="#241126FF")
        cap = place(g, (x, y+z), 2.4*math.sin(x))
        cap.path("M-39 0 C-40 -45 40 -46 40 0 C39 44 -39 43 -39 0 Z", fill="#C27540FF")
        cap.path("M-37 0 C-37 -42 38 -45 38 -1 C36 38 -36 40 -37 0 Z",
                 fill=mix("#FFDB8BFF", "#FC7633FF", z/10))
        ivory.append(f"M{x-36} {y+z} c0 -41 73 -43 73 -1 c-2 38 -72 39 -73 1 Z")
        cap.path("M-32 -9 Q-14 -38 19 -24 Q-10 -32 -32 -9 Z", fill="#FFF9CCFF")
        cap.text(ch, at=(0, 11), font="Courier New", weight=700, size=35, anchor="middle", fill=TYPE)
    pigment.lay(g, pigment.OCHRE, (453, 750, 1470, 1024), mask=" ".join(ivory), opacity=.24)


def platen(g, f):
    x = CARRIAGE.at(f)
    bar = place(g, (x, 540))
    roll = "M-1661 0 Q-42 5 1657 -3 L1663 80 Q-262 73 -1662 81 Z"
    bar.path(roll, fill=paint.linear((0, 1), (0, 81), [
        (0, "#7E2035FF"), (.22, "#280E26FF"), (1, "#0E0A1DFF")]))
    pigment.lay(bar, pigment.CARBON, (-1666, -9, 1665, 87), mask=roll, opacity=.43)
    bar.path("M-1661 0 Q-4 5 1657 -3 L1660 5 L-1660 10 Z", fill="#DE4F36FF")
    bar.path("M-1172 19 L1066 15 L631 21 L-721 22 Z M-1120 68 L1047 72 L1048 77 L-1122 75 Z",
             fill="#784456CF")
    light = ease((f-1030)/9)
    bar = bar.group(opacity=light)
    for side in (-1, 1):
        collar = place(bar, (side*759, 33), sx=side)
        collar.path("M-41 -75 L19 -72 L20 -57 L45 -54 L42 51 L12 53 L10 71 L-41 72 Z", fill=TYPE)
        collar.path("M-36 -73 L-25 -70 L-22 33 L-32 14 Z M0 -55 L36 -54 L41 -42 L0 -45 Z", fill="#CB684BFF")
    bar.path("M-737 13 L734 12 L734 18 L-737 22 Z", fill="#C58455FF")
    for dx in (-514, 502):
        bar.path(f"M{dx} 2 l41 -2 l4 35 l-42 -1 Z", fill="#171023FF")
        bar.path(f"M{dx+2} 3 l37 1 l1 5 l-34 2 Z", fill="#937976FF")
    lever = place(g.group(opacity=light), (281+LEVER.at(f), 659))
    lever.path("M-31 36 Q-56 2 -37 -26 L255 -104 L263 -73 Z", fill="#120F25FF")
    lever.path("M-27 -25 L247 -100 L87 -51 L-22 -17 Z", fill="#F5B869FF")


def strike(g, f):
    if f < 1054:
        return
    # The slug swings up out of its own slot and lifts the ribbon against the paper.
    when = min(IMPACTS, key=lambda k: abs(k-f))
    key = IMPACTS[when]
    flight = {-1: .44, 0: 1, 1: .28}.get(f-when, 0) if key != " " else 0
    guide = place(g, (960, 553-30*flight))
    guide.path("M-70 -27 L-51 -31 L-43 4 L42 4 L46 -32 L62 -33 L56 26 L-59 25 Z",
               fill="#391531FF")
    guide.path("M-49 6 L47 5 L46 12 L-47 13 Z M-65 -26 L-55 -28 L-53 -17 Z", fill=BRASS)
    guide.path("M-85 8 L84 5 L85 29 L-83 32 Z", fill="#B5252EFF")
    if flight:
        foot = 960+(KEYS[key][0]-960)*.35
        x = foot+(960-foot)*flight
        y = 730-222*flight
        g.path(f"M{foot-6} 743 L{x-4} {y} h11 L{foot+7} 745 Z", fill="#0D0B1DFF")
        g.path(f"M{x-13} {y-18} h26 v41 h-26 Z", fill="#201A2BFF")
        g.path(f"M{x-10} {y-14} h5 v29 h-4 Z", fill="#FFC275FF")


def run_x(f):
    return 145 + 48*(f-START)


def framing(f):
    # Match the piano's running surface, pass behind the rising paper
    # and pull out to reveal the platen under the animal's paws.
    # Keep the saddle of each thumb in shot, even at full spacebar travel.
    z = Chan(3).keys([(START, 3), (1036, 2.47, "in"), (1046, 1.45), (1056, .95),
                      (1115, .97), (1142, 1.13), (1152, 1.14)]).at(f)
    floor = 840-300*ease((f-1026)/28)-19*ease((f-1116)/27)
    floor -= 45*ease((f-1047)/10)*(1-ease((f-1115)/25))
    # Follow the extra line of feed, leaving space below the second name.
    floor += 145*ease((f-1128)/8)
    follow = run_x(f) + 153/z
    cx = follow + (960-follow)*ease((f-1034)/12)
    return 960-z*cx, floor-540*z, z


def pickup(g, t, *, behind):
    """A side pinch, drawn around the right edge of the moving sheet."""
    # The fingertips reach beyond the paper first. Plant the pad before
    # pulling. Both halves travel on the sheet's transform from then on.
    reach = Chan((560, 190, 27)).keys([
        (-7, (560, 190, 27)), (-4, (125, 54, 22)), (-2, (0, 0, 13), "out"),
        (0, (0, 0, 13)), (6, (0, 0, 13))])
    x, y, roll = reach.at(t)
    hand = place(g, (1598+x, 203+y), roll)
    ink = "#100B17FF"
    if behind:
        # Group the lower fingers in shadow, with a separate index taper.
        hand.path("M154 -33 C93 -35 55 -70 -18 -60 L-112 -47 "
                  "C-150 -41 -149 -14 -116 -14 L-38 -16 "
                  "C-66 -7 -98 -10 -110 2 C-123 18 -103 27 -79 27 "
                  "Q-78 48 -49 51 Q-31 71 2 76 Q55 93 147 81 Z", fill=ink)
        hand.path("M112 -32 Q200 -34 618 61 L611 245 L99 77 Z", fill=ink)
        hand.path("M111 -39 L161 -37 L144 97 L101 82 Z", fill="#FFE9B9FF")
        hand.path("M136 -48 Q353 -39 659 32 L650 291 Q428 186 119 103 Z", fill="#171223FF")
        return
    # One uninterrupted contour from the thumb tip into the thenar pad.
    # The tip rolls down, casting a shorter shadow as it touches the sheet.
    lift = ease((-t-1)/3)
    thumb = place(hand, (54, -8), 13*lift)
    shape = ("M45 -16 C18 -20 -23 -41 -70 -35 Q-81 -34 -103 -41 "
             "C-137 -53 -159 -24 -130 -2 Q-102 20 -72 24 "
             "C-38 36 -24 68 26 66 L43 61 Z")
    if t >= -4:
        shadow = place(thumb, (-1, 6+12*lift))
        shadow.path(shape, fill="#80282038")
    thumb.path(shape, fill=ink)


def desk(g, f, *, exposure=None):
    k = f-TEAR-2
    x, y, z = framing(f)
    if k >= 0:
        window_view(g, CUT["side"]+k+2)
    elif f < 1036:
        manhattan.night(g, f-348, blue_room.location(f-348)+136, 758)
    lens = place(g, (x, y), 0, z, z)
    # Keep the edge of the frame attached to the sheet and the platen.
    split = (0, 31, 117, 258, 465, 728, 1040)[max(0, min(k, 6))]
    up, down = place(lens, (0, -split)), place(lens, (0, .85*split))
    if f >= 1036:
        wash = up.group()
        wash.mask().path("M-810 -600 H2672 V540 H-810 Z")
        desk_light(wash)
    if k >= -7:
        pickup(up, k, behind=True)
    stock(up, f)
    down.path("M-1092 540 H2797 V1501 H-1092 Z", fill="#210D24FF")
    machine = down.group(opacity=ease((f-START)/11))
    shell(machine)
    if y + 765*z <= 1080:
        keyboard(machine, f)
    platen(down, f)
    if f < 1068:
        # Repeat the footfalls, keeping the tail on the piano's clock.
        i = (f-348-600) % len(RUN)
        actor = place(lens, (run_x(f), 540), sx=1.70, sy=1.70)
        step(actor, f if exposure is None else exposure, RUN[i], RUN[i-1])
    strike(down, f)
    typing_hands.play(down, f)
    if k >= -7:
        pickup(up, k, behind=False)


def window_view(g, t):
    cx, cy, z = garret.camera(t)
    manhattan.night(g, t, cx, cy)
    world = place(g, (960-z*cx, 540-z*cy), 0, z, z)
    garret.attic(world, t)
    rooftops.cable(world, True)
    if t >= 668:
        garret.dodge(world,t)


def window(g, f):
    if f < TEAR+9:
        desk(g, f)
    else:
        window_view(g, CUT["side"]+f-TEAR)
