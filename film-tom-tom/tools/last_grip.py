"""A last pull on the foot of the E. Time is relative to the brass hit."""

from math import pi, hypot

from mouse_angles import Pose, brushed, head
from cutouts import place
from rat_motion import aperture
from rig import Chan
from transitions import ease


# Head centre and hip centre relative to the grip. The heavier hips
# overshoot the shoulders on the catch and trail the failed pull-up.
HANG = Chan((0, 28, 0, 65)).keys([
    (-12, (-14, 17, -42, 41)), (-6, (-7, 26, -26, 58), "in"),
    (0, (4, 32, 11, 74), "lin"), (3, (6, 24, 22, 59), "out"),
    (6, (2, 14, 12, 44)), (10, (-2, -5, -9, 25), "out"),
    (12, (-2, -4, -13, 25)), (14, (-3, 5, -14, 32), "in"),
    (17, (-5, 36, -15, 75), "lin"), (19, (-2, 33, -6, 70)),
    (22, (1, 34, 5, 71)), (26, (7, 35, 15, 69), "lin"),
])
# Turn from the ledge to the audience as the first paw comes off.
FACE = Chan((.46, -14)).keys([
    (-10, (.46, -14)), (1, (.62, -6)), (8, (.81, -17)),
    (12, (.73, -9)), (15, (.52, 5)), (16, (.19, 8), "lin"),
    (18, (0, 4)), (22, (0, 4)), (27, (-.23, -9)),
])
KICK = Chan(0).keys([(-9, -37), (-3, 23), (2, -18), (6, 45), (10, -53),
                     (14, 51), (18, -22), (22, 11), (26, 63)])
LOOSE = Chan((-17, -2)).keys([(13, (-17, -2)), (15, (-29, 9)),
                              (18, (-28, 40)), (21, (-24, 55)), (26, (-30, 17))])
INK = "#342032FF"
RIM = "#B4754AFF"


def reach(g, t, side, x, y, fall):
    """Grip the same part of the serif until the fingers roll clear."""
    wx, wy = LOOSE.at(t) if side < 0 else (17+2.5*fall, -2+fall)
    elbow = max(0, 26-y)*.48
    sx, sy = x+side*7, y+12
    ex, ey = wx+side*(9+elbow), (sy+wy)/2+elbow
    arm = arm_shape(sx, sy, ex, ey, wx, wy)
    place(g,(side*.8,-.55)).path(arm,fill=RIM)
    g.path(arm,fill=INK)
    loose = ease((t-(13 if side<0 else 22))/2)
    paw = place(g,(wx,wy),fall*7+side*(loose*55-5),side,1)
    # Three fingers hook over the top of a stroke that is only four
    # units high. Open them a little further as the paw slips.
    height = -3.3-2.2*loose
    grip = (f"M-3 2 Q-5 {height} -3 {height+.4} Q-2 {height+.2} -1 -1 "
            f"Q-1 {height-1.5} .5 {height-1} Q2 {height-1} 2 -.9 "
            f"Q2 {height} 3.4 {height+.1} Q5 {height} 4 1.7 Q1 6 -3 2 Z")
    place(paw,(0,-.65)).path(grip,fill=RIM)
    paw.path(grip,fill=INK)


def arm_shape(sx, sy, ex, ey, wx, wy):
    # Cut across the tangent of the bent arm, even when the wrist swings
    # level with the shoulder. A horizontal offset would pinch it shut.
    edges = [[], []]
    for i in range(13):
        a = i/12
        b = 1-a
        x = b*b*sx + 2*b*a*ex + a*a*wx
        y = b*b*sy + 2*b*a*ey + a*a*wy
        dx = b*(ex-sx) + a*(wx-ex)
        dy = b*(ey-sy) + a*(wy-ey)
        k = (4.2-2*a)/max(.1,hypot(dx,dy))
        for edge, sign in zip(edges, (-1, 1)):
            edge.append(f"{x-sign*dy*k:.2f} {y+sign*dx*k:.2f}")
    return "M" + " L".join(edges[0]+edges[1][::-1]) + " Z"


def hang(letter, t):
    if t > 31:
        return
    # The E's bottom stroke occupies y=188..200 in letter coordinates.
    # The last fingers release at +22. Accelerate in the same frame space.
    fall = max(0, t-22)
    g = place(letter, (76, 195 + 9.8*fall**2), 0, 2.65, 2.65)
    x, y, u, v = HANG.at(t)
    turn, tilt = FACE.at(t)
    # The tip is still swinging left when the haunch goes right.
    lag = HANG.at(t-5)[2]-u
    tail = place(g, (u, v+9), -4*fall - .58*lag)
    # Follow the swing with the root first and leave the tip aloft
    # for another three drawings on the way down.
    tip = 11 + .38*(HANG.at(t-8)[3]-v) - 2*fall
    drop = 48 + .23*(HANG.at(t-5)[3]-v) - fall
    loop = (f"M-3 0 C-7 {drop*.82} 18 {drop+14} 48 {drop-4} "
            f"C70 {drop-17} 68 {tip-10} 89 {tip} "
            f"C68 {tip-12} 68 {drop-19} 47 {drop-6} "
            f"C20 {drop+9} 0 {drop*.82} 3 0 Z")
    brushed(tail,loop,(-14,-30,98,88),"#AA5950FF",strength=.34)
    for side in (-1, 1):
        foot = place(g, (u+side*8, v+4), KICK.at(t-1.5*side)-side*17, side)
        shape = ("M-5 -2 Q-7 5 -3 12 Q-1 18 -1 20 Q0 23 6 23 "
                 "Q12 24 10 22 Q13 20 8 19 L4 18 C2 11 10 7 6 -3 Z")
        place(foot,(.75,-.42)).path(shape,fill="#7F453CFF")
        foot.path(shape,fill=INK)
    # The flank, feet and head merge. Only the edge facing the type catches gold.
    body = (f"M{x-9} {y} C{x-8} {y+17} {u-19} {v-15} {u-16} {v+4} "
            f"C{u-14} {v+23} {u+16} {v+21} {u+16} {v+3} "
            f"C{u+17} {v-11} {x+8} {y+19} {x+9} {y} Z")
    place(g, (-.85, -.6)).path(body, fill="#835044FF")
    brushed(g,body,(-85,-32,74,100),INK,strength=.34)

    for side in (-1, 1):
        reach(g,t,side,x,y,fall)

    # The head leads the failed pull, then checks the audience before
    # the other paw lets go. The ears trail the falling skull.
    look = ease((t-13)/5)
    effort = ease(1-abs(t-8)/4)
    skull = place(g,(x,y),0,.312,.312)
    pose = Pose(pi/2-turn, rise=1, look=-21+24*look, cock=tilt,
                glance=.35-.49*look, blink=1-aperture(558+t),
                twitch=.42*ease(1-abs(t-19)/3)+.04*fall,
                fold=.43*effort-.41*ease(fall/4))
    head(skull,(0,0),pose)
