"""Two answering horns, one walking bass and the string that takes us downstairs."""

import math

import blue_room
import horns
import kick
import listening
import pigment
from cast import FIRST_NOTE, pulse
from mouse_cast import rat, step
from common import alpha
from cutouts import SOLE, bass, place, point
from drawing import paint
from footlights import MATCH_RADIUS, through_glass
from rig import Chan
from transitions import ease

# Move out to the horns and reverse with the runner when the sax replies.
CAMERA = Chan((960, 540, 1, 0)).keys([
    (452, (960, 540, 1, 0)), (490, (1982, 530, .85, -1.1), "io3"),
    (499, (2040, 531, .855, -.9), "lin"),
    (524, (2365, 579, 1.035, 1.6), "io3"),
    (534, (2416, 590, 1.047, 1.3), "lin"),
    (558, (1660, 590, 1.012, -1.25), "io3"),
    (571, (1460, 584, 1.02, 0), "in"),
])
PULSE = Chan(0).keys([(452, 0), (466, 1.67), (487, 4), (499, 5.5),
                      (521, 8), (538, 10), (554, 12), (579, 15)], ease="lin")


def wing(stage, f):
    """Carry the red velvet round the corner, into a cooler second pool."""
    wall = "M1750 -285 L3820 -433 V1600 H1750 Z"
    stage.path(wall, fill=paint.linear((1750, 0), (3140, 0), [
        (0, "#440D2800"), (.42, "#330C2BFF"), (1, "#180C2BFF")]))
    pigment.lay(stage, pigment.INDIGO, (1950, -280, 3690, 1360), opacity=.28, turn=1)
    for i in range(7):
        strip = place(stage, (2270 + 216*i, 0), i-4)
        strip.path("M-66 -260 Q-105 256 -67 898 L27 907 Q-33 283 19 -269 Z",
                   fill=paint.linear((-99, 0), (19, 0), [(0, "#00031804"), (1, "#11041C8A")]))
        strip.path("M28 -200 Q-5 465 26 802 Q23 490 50 -204 Z", fill="#ED492825")
    boards = "M1717 892 Q2364 860 3800 759 L3811 1600 H1717 Z"
    stage.path(boards, fill=paint.linear((1714, 901), (2356, 918),
               [(0, "#350B2800"), (1, "#260E28FF")]))
    pigment.lay(stage, pigment.WINE, (1870, 732, 3833, 1650), opacity=.3, mask=boards)
    for j in range(4):
        floor = place(stage, (1840, 947 + 109*j))
        floor.path("M1 4 L1840 -124 L1812 -118 Q916 -54 1 4 Z", fill="#D4555A50")


def spot(stage, at, f, brass):
    """The lamp sweeps out its own aperture on the wall, then rakes the floor."""
    x, y = at
    if brass:
        widen = ease((f-458)/29)
        power = .64 + .36 * (1-ease((f-507)/15) + ease((f-536)/18))
        color, edge, wash, angle = "#FFCB51FF", "#FA5422FF", pigment.OCHRE, -1
    else:
        widen = ease((f-465)/23)
        power = .64 + .36 * (ease((f-493)/21) - ease((f-535)/23))
        color, edge, wash, angle = "#76E7D1FF", "#037F91FF", pigment.JADE, 1
    if not widen:
        return
    light = place(stage.group(opacity=power), (x - angle * 85, y))
    # A broad dry brush across the beam, with a narrow second edge.
    swing = angle * (289 + 52 * math.cos(f*.073))
    cone = place(light, (0, 0), sx=widen)
    shape = (f"M{-364} 2 Q-141 21 341 -14 L{swing+80} -1370 "
             f"L{swing-95} -1376 Q{swing-216} -486 -364 2 Z")
    cone.path(shape, fill=paint.linear((0, -1240), (0, 0), [
        (0, alpha(color, .08)), (.65, alpha(edge, .78)), (1, alpha(color, .88))]))
    pigment.lay(cone, wash, (-480, -1378, 491, 40), opacity=.24, mask=shape, turn=1)
    cone.path(f"M-346 -12 L{swing-73} -1272 L-299 -72 Z", fill=alpha(color, .28))
    # Circle clipped at the floor line. The two spots overlap in the duet.
    radius = (.07 + .93 * widen) * (1 + .015 * math.sin(f*.11))
    pool = place(light, (0, -404), -5*angle, radius, 1)
    disc = ("M-357 20 C-384 -216 -206 -411 9 -404 C195 -415 350 -248 355 -22 "
            "C359 225 195 403 -5 400 C-213 404 -351 220 -357 20 Z")
    pool.path(disc, fill=paint.radial((33*angle, -117), 479, [
        (0, color), (.81, edge), (1, alpha(edge, .46))]))
    pigment.lay(pool, wash, (-400, -424, 399, 424), opacity=.36, mask=disc, turn=1)
    pool.path("M-354 -62 Q-322 -375 -6 -404 Q-307 -356 -354 -62 Z "
              "M160 360 Q330 274 353 59 Q348 269 160 360 Z", fill=alpha(color, .54))
    trail = place(cone, (0, 0), sx=angle)
    trail.path("M-356 -6 Q-121 28 346 -12 L103 477 L-981 483 Z",
               fill=paint.linear((0, 0), (0, 460), [(0, alpha(color, .73)), (1, alpha(edge, 0))]))
    trail.path("M-333 0 L-844 395 L-272 5 Z", fill=alpha(color, .3))


def chairs(g, f, *, bend=0):
    """The players stand on different lines of the same raked stage."""
    beat = PULSE.at(f)
    players = ((horns.sax, 2965, 870, -1.16), (horns.trumpet, 1936, 906, 1.025))
    for _, x, y, size in players:
        spot(g, (x, y), f, size > 0)
    bells = []
    for draw, x, y, size in players:
        performer = place(g, (x, y), 0, size, abs(size))
        performer.path("M-143 0 Q0 -11 171 0 Q22 17 -143 0 Z", fill="#140C23D8")
        performer.path("M-129 1 L-52 1 L-236 208 L-397 291 Z "
                       "M56 0 L161 1 L74 69 L-143 231 Z", fill="#190D2573")
        if draw is horns.sax:
            a, b = draw(performer, beat, bend=bend)
        else:
            a, b = draw(performer, beat)
        bells.append((x+a*size, y+b*abs(size)))
    return bells


QUAVER = ("M4 -5 L5 -43 L11 -44 C12 -33 39 -32 22 -9 Q25 -24 10 -26 "
          "L11 2 C8 13 -16 16 -16 6 Q-16 -3 4 -5 Z")
PAIR = ("M-16 -4 L-16 -40 L22 -47 L22 -4 C21 7 -2 11 -2 1 "
        "Q-2 -7 17 -9 L17 -32 L-11 -27 L-11 2 C-15 14 -36 15 -36 7 "
        "Q-36 -2 -16 -4 Z")
HONEY = ("#FFBD28FF", "#FFF4B7FF")
IVORY = ("#FFF2C1FF", "#FFFFFFFF")
MINT = ("#54E6CCFF", "#BEFFF1FF")


def glyph(g, p, angle, size, palette, pair):
    """Cut a quaver or a beamed pair, with a narrow lip of ink on the unlit edge."""
    if size < .05:
        return
    body, glint = palette
    note = place(g, p, angle, size, size)
    path = PAIR if pair else QUAVER
    place(note, (1.4, 1.6), sx=1.08, sy=1.05).path(path, fill="#270D27FF")
    note.path(path, fill=body)
    if pair:
        note.path("M-16 -40 L22 -47 L18 -44 L-14 -37 L-15 -18 Z "
                  "M-33 4 Q-31 0 -16 -3 Q-26 -2 -33 4 Z M2 0 Q3 -6 16 -8 Z", fill=glint)
    else:
        note.path("M-14 4 Q-10 -4 5 -5 L5 -41 L8 -42 L7 -1 Q-5 -3 -14 4 Z", fill=glint)


def volley(stage, f, bells, string, *, reply=False):
    """Trade short phrases. The arcs terminate at the moving instrument bells."""
    reed, brass = bells
    gold = brass[0]+15, brass[1]
    blue = reed[0]-12, reed[1]-17

    def phrase(first, last, src, c1, c2, dest, size, hue, pair=False, tilt=0):
        if not first < f < last:
            return
        t = (f-first)/(last-first)
        v = 1-t
        p = tuple(v**3*a + 3*v*v*t*b + 3*v*t*t*c + t**3*d
                  for a, b, c, d in zip(src, c1, c2, dest))
        # A breath on the attack and a short, sharp swallow on the landing.
        swell = ease((f-first)/3)*ease((last-f)/3)*(.74+.26*math.sin(t*math.pi))
        turn = tilt + 22*math.sin(t*4.9+.4)
        glyph(stage, p, turn, size*swell, hue, pair)

    # The bass pluck vaults over the ivory jacket, a staggered rising arpeggio.
    phrase(454, 485, string, (1640, 107), (2000, 36), gold, 2.1, HONEY, True)
    phrase(458, 488, string, (1652, 181), (1913, 42), gold, 1.6, IVORY)
    phrase(462, 492, string, (1670, 193), (1987, 63), gold, 1.8, HONEY, tilt=-12)
    phrase(468, 496, string, (1602, 333), (1980, 17), gold, 1.38, IVORY, True)
    # Trumpet high, sax low. A second exchange in tighter, syncopated time.
    phrase(487, 502, gold, (2400, 43), (2554, 77), blue, 1.85, HONEY, True)
    phrase(491, 505, gold, (2410, 181), (2494, 107), blue, 1.53, IVORY)
    phrase(495, 509, gold, (2381, 251), (2515, 178), blue, 1.84, HONEY)
    phrase(502, 516, blue, (2568, 655), (2410, 730), gold, 2.03, MINT, True, -9)
    phrase(505, 519, blue, (2580, 540), (2380, 614), gold, 1.52, IVORY)
    phrase(509, 522, blue, (2542, 674), (2339, 533), gold, 1.46, MINT)
    if not reply:
        phrase(516, 530, gold, (2457, 82), (2569, 151), blue, 2.12, HONEY, True)
        phrase(519, 533, gold, (2311, 193), (2500, 243), blue, 1.82, IVORY, tilt=5)
        phrase(523, 536, gold, (2350, 275), (2420, 332), blue, 1.49, HONEY)
    # The low answer passes just above the runner's ears. It is the last
    # pluck, not a loose note, that opens the gap through the floorboards.
    phrase(518 if reply else 526, 554, blue, (2432, 968), (1740, 978), string, 2.04, MINT, True, -6)
    phrase(530, 557, blue, (2378, 853), (1900, 954), string, 1.83, IVORY)
    phrase(533, 561, blue, (2442, 737), (1936, 843), string, 1.5, MINT, True)
    phrase(537, 564, blue, (2380, 617), (1814, 763), string, 1.4, IVORY)


def sprint(stage, f, *, reply=False):
    # The skid takes the weight off the front feet. Turn through front
    # view once, then accelerate out in the opposite direction.
    stop = ease((f-508)/7)
    go = ease((f-537)/6)
    turn = ease((f-528)/9)
    pace = 1-stop+go
    run = min(f, 508)-455
    run += sum(1-ease((k-508)/7) for k in range(509, min(f, 515)+1))
    run -= sum(ease((k-537)/6) for k in range(538, f+1))
    # As the face swings past the lens, the toes pivot about a fixed
    # pelvis. Compensate for the nose registration in the running cels.
    x = 666 + 27.2*run - 1.7*61*(1-math.cos(math.pi*turn))
    y = 1029 - .04*max(0, x-800)
    # A rake of footlights on the apron catches the paws at the edge of
    # the drum shadow. It stays in the boards' coordinates on the pan.
    stage.path("M-86 1017 Q1288 1008 2689 899 L2861 981 Q732 1058 -92 1098 Z",
               fill=paint.linear((220, 948), (1890, 969),
                                  [(0, "#FF874868"), (1, "#FF923212")]))
    shadow = place(stage, (x, y-2), sx=1.75, sy=.23)
    shadow.ellipse(at=(-43*math.cos(math.pi*turn), 0), rx=89, ry=60,
                   fill=paint.radial((0, 0), 83, [(0, "#150620D1"), (1, "#13032000")]))
    pose = place(stage, (x, y), -2.6, 1.7, 1.7)
    if 514 <= f <= 537:
        # The high answer stops him mid-stride. He tracks it across the
        # stage with his head, then the returning low phrase sends him back.
        lift = ease((f-514)/4)*(1-ease((f-532)/5))
        yaw = math.pi*turn
        search = math.pi*ease((f-525)/10)
        pivot = place(pose, (61*(1-math.cos(yaw)), -5.18*math.sin(yaw)))
        # The answer lands at his feet. Fold the ears back and follow
        # the descending note with the nose before turning to the bass.
        duck = ease(1-abs(f-525)/4) if reply else 0
        listening.stand(pivot,f-104,lift-.32*duck,yaw,search,look=-39*lift+19*duck,pitch=.085,
                        glance=(-1.1*ease((f-523)/2),-.7*lift+1.3*duck),tilt=7*lift,
                        take=.72*lift-1.16*duck, curl=.76*lift, ears=.8*duck,
                        flick=-23*duck if reply else 24*ease(1-abs(f-522)/3),breath=1.5*lift)
    else:
        rat(pose, f-104, math.pi*turn, pace=pace, pitch=.085)


def intro(g, f):
    cam = kick.Crane(f, match_radius=MATCH_RADIUS)
    # Floor, feet, vellum and cymbal stand occupy different depths. The
    # front lamp travels across the skin and onto the bassist's back wall.
    g.path("M-8 -8 H1930 V1090 H-8 Z", fill="#530D26FF")
    wall = cam.card(g, (1230, 540), -340)
    blue_room.curtains(wall)
    wing(wall, f)
    if f > 422:
        chairs(cam.card(g, (1950, 823), -96), f)
    frame = round(223 + (f-452)*1.17)
    player = place(cam.card(g, (1350, 740), 0), (1050, -37), 0, 1.14, 1.14)
    bass(player, frame, backdrop=False)
    blue_room.varnish(player, frame)
    kick.drum(g, cam, print_on_hit=True)
    if f > 430:
        sprint(cam.card(g, (420, 1029), 920), f)
    kick.ride(g, cam)
    if f < 419:
        centre = cam.barrel()
        through_glass(g, f, centre, 325*math.dist(centre, cam.barrel(1)))


def play(g, f, *, bend=0, reply=False):
    frame = round(223 + (f-452)*.887)
    x, y, z, roll = CAMERA.at(f)
    # Push right through the red string. Catch the centre line before
    # accelerating so the two edges split around the same point on the cut.
    push = ease((f-559)/19)
    rock = math.sin(math.tau * (frame-FIRST_NOTE)/60)
    lean = -4.3 + 1.5*rock - 1.3*pulse(frame, phase=FIRST_NOTE)
    a, b = point((376, SOLE), (0, -296), lean)
    x += (1050 + 1.14*a - x)*push
    y += (-37 + 1.14*b - y)*push
    z *= 16**(push**2)
    lens = place(g, (960, 540), roll, z, z)
    stage = place(lens, (-x, -y))
    stage.path("M0 -380 H3800 V0 H0 Z", fill="#500D26FF")
    blue_room.curtains(stage)
    wing(stage, f)
    bells = chairs(stage, f, bend=bend)
    player = place(stage, (1050, -37), 0, 1.14, 1.14)
    bass(player, frame, backdrop=False)
    blue_room.varnish(player, frame)
    volley(stage, f, bells, (1050 + 1.14*a, -37 + 1.14*b), reply=reply)
    # The drum is nearest the lens and clears the proscenium first.
    if x - 1040/z < 1060 - .19*(x-960):
        kick.drum(stage, kick.Crane(f, x-960))
    if f < 571:
        sprint(stage, f, reply=reply)


# On the floor's native camera clock, the foot comes down at 276 and
# 290. Put the runner behind the shoe so her lifted heel reveals it.
def below(g, f):
    from rat_motion import REST, RUN

    if not 267 <= f < 295:
        return
    scale = 3.42
    glance = (0, 0)
    flick = 0
    take = fold = 0
    if 270 <= f <= 281:
        # Dig in just short of the toe. The eye goes up before the nose.
        # On the stamp, shut the eye, flatten the ears and load the hocks.
        x = 1228
        watch = ease((f-271)/3)*(1-ease((f-274)/2))
        duck = ease(f-275)*(1-ease((f-277)/3))
        ready = ease((f-279)/2)
        glance = (0, -1.9*ease((f-270)/2) + 2.6*ease((f-277)/2))
        take = ease((f-270)/2)*(1-ease((f-274)/2)) - .86*duck - .72*ready
        fold = max(duck, .68*ready)
        flick = 19*duck - 22*ease(1-abs(f-279)/2)
        p = REST._replace(wrist=-36, shoulder=-33-9*watch+5*ready,
                          chest=-22-13*watch+8*duck+5*ready,
                          gaze=-36*watch+8*duck-5*ready,
                          haunch=-22+6*duck+4*ready)
        far = p._replace(wrist=-29, heel=-61)
        pace = 0
    elif f == 282:
        # One long push. The trailing toes are just peeling off the floor.
        x = 1120
        p = RUN[7]._replace(heel=-96, haunch=-23, chest=-20)
        far = RUN[6]._replace(heel=-92, pad=-4)
        pace = 1
    else:
        # Four exposures per bound. Advance the wrist and heel by exactly
        # the distance travelled during their two planted exposures.
        if f < 270:
            x = 1228 + scale*(31 + 42*(269-f))
            phase = (f-269) % 4
        else:
            x = 1120 - scale*42*(f-282)
            phase = (f-283) % 4
        p = (RUN[0]._replace(wrist=-5), RUN[2]._replace(wrist=-47),
             RUN[4]._replace(heel=-39), RUN[6]._replace(heel=-81))[phase]
        far = RUN[2*phase-1]
        pace = 1

    g.ellipse(at=(x+154, 818), rx=147+24*pace, ry=10, fill="#48102775")
    root = place(g, (x, 821), 0, scale, scale)
    # Register the blink at 364 to the heel strike at 276.
    step(root, f+88, p, far, yaw=math.pi, pace=pace, take=take,
         fold=fold, flick=flick, glance=glance,
         rest=(1-pace)*ease((f-269)/4)*(1-ease((f-278)/4)))
