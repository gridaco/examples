"""The measuring hand.

Local origin (0, 0) is the centre of the right thumbnail throughout. The
camera path, opposing grip, axial wrist turn and soft-tissue folds have
different clocks. All distances used in the sightline experiment are in mm.
"""
from __future__ import annotations

from dataclasses import dataclass
from functools import lru_cache
from math import radians, sin, cos, hypot

from .lake import X0, Y0, LAST_X, LAST_Y, LAST, END, axis, push, eye_change
from .paper import (K, W, H, sine, bell, clip, mix, curve, ramp, group, el,
                    linear, radial, patch, path, grain, save, masked, between, oval,
                    halo, draw_on, sheet, scene, animate, track, frames, pivot, seq)


@dataclass(frozen=True)
class Pose:
    x: float
    y: float
    size: float
    tilt: float
    back: float          # turn toward the back of the hand
    flex: float          # how much of the relaxed fingertips to show
    slant: float         # elbow side of the wrist
    lit: float = 0       # reflected starlight


# The train, star and forearm are drawn at different optical depths.
IPD=60
FOCAL=1500
REACH=300
NEAR=200


def depth(f):
    return mix(REACH,NEAR,ramp(f,804,853))


def parallax(f):
    return eye_change(f)*IPD*FOCAL/depth(f)/K


catch_x=curve([(0,562,1.65),(19,591,1.12),(34,602),(46,588,-2.32),(64,538,-2.79),
               (82,491,-1.52),(92,X0),(145,X0),(158,X0+72,7),
               (169,X0+IPD*FOCAL/REACH/K+1.7),(177,X0+IPD*FOCAL/REACH/K),
               (198,X0+IPD*FOCAL/REACH/K),(206,621,1.7)])
catch_y=curve([(0,204,-2.8),(14,157,-2.7),(29,121,-1.35),(38,114),(48,125,1.63),
               (70,180,2.28),(85,198),(95,179,-2.42),(107,Y0-1.6),(115,Y0),
               (145,Y0),(155,Y0+18),(171,Y0-1),(176,Y0),(198,Y0),(206,211,12)])
second_x=curve([(392,491,3.2),(410,556,1.33),(420,566),(436,518,-3.1),
                (456,471,-1.16),(475,462),(504,478),(543,487),(574,X0)])
second_y=curve([(392,500,-17.3),(403,301,-13.7),(419,175,-2),(427,171),
                (447,225,3.2),(465,252),(496,211),(524,198),(548,204),
                (563,178,-2.8),(576,Y0-2),(584,Y0),(920,Y0),(935,365/K)])
lean=curve([(0,-4.5),(16,-2),(41,1.8),(70,-2.4),(109,-.2),(127,.54),(143,.48),
            (156,-5.1),(172,-1),(185,-.5),(198,.3),(206,3.1),
            (392,-5),(415,1.3),(440,-1.1),(477,2.2),(508,-2),(553,-3.1),
            (579,.7),(586,0),(756,-.2),(823,-2.1),(851,1.0),(858,.5),(930,.1),(936,0)])
grip=curve([(0,.48),(18,.1),(41,.07),(90,.12),(105,.03),(146,.03),
             (154,.9),(161,.63),(172,.05),(196,0),(206,.69),
             (392,.69),(404,.48),(420,.12),(452,.24),(478,.7),(496,.9),
             (517,.31),(536,.55),(565,.11),(581,0),(778,.01),(816,.08),
             (836,.21),(851,.02),(927,.03),(936,0)])
roll=curve([(0,.55),(28,.83),(46,.87),(77,.3),(92,.23),(111,.17),
            (148,.17),(154,.06),(174,.14),(205,.02),
            (392,.62),(407,.66),(444,.44),(461,.22),(492,.04),
            (554,.10),(584,.18),(783,.18),(836,.08),(857,.11),(936,.12)])
# On the return we use the same shape but let the light graze the nail.
last_x=curve([(0,657),(10,661),(47,595,-1.15),(69,LAST_X+3),(82,LAST_X-2),
             (99,LAST_X+1),(114,LAST_X),(127,LAST_X+3),(141,601,3),(158,678),(167,681)])
last_y=curve([(0,603),(10,600),(35,391,-11.04),(59,211,-2.68),
             (75,175,-2.13),(84,LAST_Y-1),(95,LAST_Y+1),(116,LAST_Y+2),
             (126,LAST_Y+7),(143,308,13.5),(163,613),(167,630)])
last_lean=curve([(0,11),(23,3),(52,-6),(78,-.3),(94,1.8),(113,.8),(129,-3),(155,-7),(167,1)])
last_flex=curve([(0,1),(29,.93),(58,.27),(82,.035),(104,0),(119,.03),
                 (126,.3),(136,1),(145,.78),(167,.31)])


@lru_cache(maxsize=4096)
def pose(f):
    # Micro-corrections come from shoulder and wrist, not noise on the light.
    dx=.36*sine(f,33)+.53*sine(f,53,6)
    dy=.58*sine(f,43,8)+.24*sine(f,25)
    if f>=LAST:
        t=f-LAST
        return Pose(last_x(t)+dx,last_y(t)+dy,.99+.065*ramp(t,18,85),
                    last_lean(t)+dx,.13+.06*sine(t,94),last_flex(t),
                    .68+.17*sine(t,97),bell(t,72,86,122))
    first=f<206
    x=catch_x(f) if first else second_x(f)
    y=catch_y(f) if first else second_y(f)
    ease=push(f)
    near=depth(f)
    camera_eye=eye_change(f)
    back=clip(roll(f)+camera_eye*.162+.019*sine(f,88))
    bend=.29-.93*(1-ease)+.21*ramp(f,790,850)-.16*camera_eye
    if first:
        bend+=.044*bell(f,2,30,45)-.091*bell(f,40,53,75)
    else:
        bend+=.21*(1-ease)
    size=((.587+.413*ease) if first else (.721+.279*ease))*(REACH/near)
    size*=1+.03*bell(f,134,153,171)-.074*bell(f,35,43,86)
    still=1-.95*max(bell(f,545,612,748),ramp(f,882,936))
    return Pose(x-parallax(f)+dx*still,y+dy*still,size,lean(f)+dx*.57*still,
                back,grip(f),bend,0)


def grip_internal(f,pose_at,idx):
    # Different tendons release in a cascade; the little finger stays close.
    t=f-idx*1.34
    return clip(pose_at(t).flex*(1-.16*idx))


def folded_fingers(g,times,pose_at):
    """The outer contour is the bend of the finger, not its tip.
    Each distal phalanx turns back behind the near side of the thumb.
    Draw the four fingers from back to front before painting the palm.
    """
    # At the measuring angle the index tucks under the web, the middle
    # carries the silhouette, and the last two fall away toward the wrist.
    for j in (3,2,1,0):
        name=('index','middle','ring','little')[j]
        layer=group(g,name)

        @lru_cache(None)
        def joint(t):
            a=pose_at(t)
            loose=grip_internal(t,pose_at,j)
            turn=a.back-.10
            x=(-50.2,-62.6,-59.4,-43.2)[j]+turn*(39,49,48,39)[j]
            x-=(4.1,5.8,4.7,3.6)[j]*loose
            y=(84,109,134,155.5)[j]+(-2.6,-1.4,.3,.3)[j]*loose+3*turn
            slope=(-.045,.04,-.075,-.2)[j]+(.032,.033,-.01,-.038)[j]*loose
            return x,y,slope,1-.23*turn,loose

        def move(t,x,y):
            u,v,slope,width,_=joint(t)
            return u+width*x-slope*.43*y,v+slope*(x-12)+y*(1,.995,.94,.86)[j]

        contour=(
            "M49 -18 C35 -19 20 -19.4 11.5 -15.2 C5.4 -12.3 -.5 -6 0 1.8 "
            "C.5 9.6 6.7 14.8 15.5 15.4 Q27 16 49 14Z",
            "M49 -15 Q25 -17.5 13 -14.4 C5 -12.8 -.2 -8.2 0 1 "
            "C.15 9 5 14.3 14.7 15.4 Q27 16.3 49 14Z",
            "M49 -15 Q28 -15.7 13.6 -14.6 C5 -14 0 -8 0 -.8 "
            "C-.3 9 6.5 15 14 15.7 Q25 17 49 14Z",
            "M49 -15 Q27 -16.4 12 -14.6 C3.8 -13.2 -.8 -6 0 2 "
            "C.9 10 6.2 13.6 15 12.3 Q28 10 49 9Z"
        )[j]
        finger=masked(layer,contour,times=times,warp=move,tol=.055)
        p=draw_on(finger,times,move,.055)
        # The light grazes the outer knuckle. A low crescent of reflected
        # light and a single contact shadow separate the stacked bends.
        y=(84,109,134,155.5)[j]
        p(contour,linear((-59,y-16),(-47,y+15),"F5844E","CE4930","942C36"))
        p(("M-2 -1 Q5 10 24 6.5","M-2 2 C4 8 15 11.8 26 8",
           "M-2 -2 Q7 11 24 8","M-2 1 Q6 10 23 6")[j]+
          " L47 8 L53 24 L-3 24Z","78203B66")
        p("M-2 -6 Q6 -18 18 -15 Q6 -12 1 1Z","FFAA6145")
        p("M.4 3 C-.6 -5.5 4 -11.6 13 -14.9","FFBB75",(2.6,2.2,1.7,1.25)[j],
          "chalk",(.03,.91,.42,.02),.88-.095*j)
        p("M.5 1 Q2 -9 14 -13","FF914D",6,"rake",(.03,.58,.025),.74)
        if j:
            p("M6 -14 Q15 -11 31 -16","7D19338C",5,"velvet",(.02,.91,.25))

        # The proximal curve of the nail is just visible at the inside
        # edge. Its free end is buried in the grip, behind the palm.
        # Slide the plate under the thumb as the hand rotates.
        def bed(t,x,y):
            _,_,_,_,loose=joint(t)
            turn=pose_at(t).back-.10
            root=(11.7,14.3,12.65,10)[j]+loose*(4.7,4.7,4.2,3.1)[j]
            root-=min(0,turn)*36
            skew=(-.37,-.08,.16,.35)[j]
            return move(t,root+x+skew*y,y*.8-1)
        nail=group(finger,'nail-'+name)
        p=draw_on(nail,times,bed,.035)
        p("M0 -.2 C0 -5 2.4 -7.4 8 -7.6 L16 -7 Q19 0 16 7 "
          "L8 7.5 C3.4 7.2 .2 5 0 -.2Z",("F18B6A","EE8568","E67862","DB6658")[j])
        p("M1.8 4 Q-.3 -5 5.8 -6.2 Q2 -3 1.8 4Z","FFBE8DC0")
        p("M.3 1 Q1 6.5 7.5 7.4","8F2C38",1.35,"chalk",(.02,.83,.15))
        grain(finger,-92,j*27+41,192,79,.62)
        # Cast the near thumb's shadow back across the tucked nails.
        p=draw_on(finger,times,lambda t,x,y:around_wrist(pose_at(t),x,y))
        p(thenar_edge(pose_at),"641C3582",11,"velvet",(.3,.86,1,.94,.28))


# Side silhouette first, then the dorsal silhouette after the wrist rotates.
# Work from the nail down to the two sides of the wrist and into a small
# overlap under the sleeve. Corresponding Bezier handles keep the thumb pad
# round while its far side disappears in perspective.
EDGE=("M-18 0 C-18 -12 -10 -17 0 -17 Q17 -17 19 1 Q20 14 17 28 Q17 45 28 56 "
      "Q53 65 57 85 Q60 90 62 103 Q62 110 62 115 Q62 123 60 135 Q59 150 58 159 "
      "Q58 182 68 218 L76 267 L-43 267 Q-20 193 -30 163 Q-36 146 -44 128 "
      "Q-50 110 -37 86 Q-19 57 -18 42 Q-17 24 -18 0Z")
DORSAL=("M-15 0 C-15 -12 -9 -16 0 -16 Q15 -16 16 1 Q17 16 14 29 Q12 43 26 47 "
        "Q67 46 69 71 Q78 78 76 92 Q85 103 78 112 Q80 124 69 134 Q63 146 59 155 "
        "Q56 184 68 218 L76 267 L-43 267 Q-23 180 -38 150 Q-49 132 -45 120 "
        "Q-49 101 -37 86 Q-21 62 -18 43 Q-15 26 -15 0Z")


def forearm_angle(a):
    return -a.slant*mix(72,46,ramp(a.slant,-.24,.17))


def around_wrist(a,x,y):
    # Tip stays pinned. Flex at the interphalangeal joint, then fade the
    # deformation into the base of the thumb before rotating the wrist.
    thumb=ramp(x,38,15)*ramp(x,-41,-21)
    x+=thumb*bell(y,0,38,82)*(1.2+5.4*a.flex-2.27*a.back)
    down=ramp(y,81,187)
    z=radians(forearm_angle(a)*down)
    d=mix(118,134,ramp(a.slant,-.24,.17))
    return 14+(x-14)*cos(z)-(y-d)*sin(z), d+(x-14)*sin(z)+(y-d)*cos(z)


def thenar_edge(pose_at):
    return lambda t:between(
        "M-30 163 Q-36 146 -44 128 Q-50 110 -37 86 Q-19 57 -18 42",
        "M-38 150 Q-49 132 -45 120 Q-49 101 -37 86 Q-21 62 -18 43",
        pose_at(t).back)


def hand(parent,times,pose_at,named=True):
    wrist=group(parent,"measuring-hand" if named else None)
    folded_fingers(wrist,times,pose_at)
    def form(t):return between(EDGE,DORSAL,pose_at(t).back)
    def follow(t,x,y):return around_wrist(pose_at(t),x,y)
    body=masked(wrist,form,times=times,warp=follow,tol=.075)
    patch(body,-195,-34,429,356,linear((-48,11),(68,126),"FF925C","E66442","C44931","9A3031"))
    p=draw_on(body,times,follow,tol=.09)
    # warm plane on the flexor pad, cool plane turning onto the back
    p(lambda t:between(
        "M14 -13 Q22 35 20 52 Q46 91 37 116 L43 274 L134 275 L105 -31Z",
        "M10 -13 Q18 35 13 52 Q13 74 17 103 L7 274 L134 275 L105 -31Z",pose_at(t).back),
       linear((6,39),(72,151),"C74332","A8332E","872236"))
    p(lambda t:between(
        "M-27 9 Q-8 63 -8 76 Q-4 91 -17 114 L-16 256 L-58 265 L-87 75Z",
        "M-20 9 Q-8 63 -8 66 Q-1 90 -20 109 L-26 256 L-58 265 L-87 75Z",pose_at(t).back),
       linear((-45,117),(-7,117),"FFA565","FF7843","FC7844"))
    p("M-30 81 Q-22 74 -17 55 L-13 72 Q-9 92 -25 99 L-68 148 L-77 112Z","FFAA5AA6")
    p("M-49 118 L-27 89 L-2 92 L-32 109 L-42 148Z","FFA36966")
    p("M-7 182 L9 125 L27 110 L16 203Z","F56A364A")
    p(lambda t:between(
        "M24 47 Q50 54 63 83 L47 71 L30 68Z",
        "M14 39 Q60 42 76 66 L61 58 L30 58Z",pose_at(t).back),"FF8356")
    p("M-18 19 Q-17 28 -8 55 L-30 93 L-58 96 L-23 22Z","FFA15CC9")
    p("M-27 94 Q-30 120 -18 162","FFE69762",17,"rake",(.1,1,.18))
    p("M26 58 Q50 93 42 146","73253E70",28,"velvet",(.03,.79,.43))
    p("M6 58 L10 92 L-13 120","F37A4C9F",15,"rake",(.07,.92,.11))
    p("M-18 47 L-21 87 L-47 125","FFCA7759",16,"chalk")
    p("M-7 48 Q7 44 16 52","94302E91",3,"chalk",(.1,1,.26))
    p("M-9 45 Q6 41 13 46","9B332F91",1.4,"edge",(.12,.84,.15))
    p("M-7 48 Q3 46 14 50 Q7 46 -7 48Z","83202775")
    p("M-4 53 Q1 50 8 54","FF8A5B",2.4,"rake",(.05,.83,.1))
    p("M4 25 Q9 30 15 34","F3976D",5.2,"rake",(.14,.9,.06),.74)
    p("M20 32 Q14 40 17 53 L10 50Z","B7382EAA")
    # Knuckle creases on the dorsal break, visible when the arm goes out.
    ridges=group(body)
    track(ridges,"opacity",times,lambda t:ramp(pose_at(t).back,.21,.76),.01)
    p=draw_on(ridges,times,follow)
    p("M42 69 L63 65 L71 70 L60 69Z","853031")
    p("M46 93 Q58 87 73 92 L66 97Z","8A292E99")
    p("M42 119 Q61 113 78 117 L70 121Z","78213A58")
    p("M54 134 Q68 109 73 75","D05140",19,"rake")
    grain(body,-144,-23,333,284,.79)
    # Light on leading edge, broken up by dry pigment.
    p=draw_on(wrist,times,follow)
    p(lambda t:between("M-44 128 Q-50 110 -37 86 Q-19 57 -18 42 Q-17 24 -18 0",
                       "M-45 120 Q-49 101 -37 86 Q-21 62 -18 43 Q-15 26 -15 0",pose_at(t).back),
        "FFBE75",5,"chalk",(.03,.93,.55,.07))
    p(lambda t:between("M-18 0 C-18 -12 -10 -17 0 -17 Q17 -17 19 1",
                       "M-15 0 C-15 -12 -9 -16 0 -16 Q15 -16 16 1",pose_at(t).back),
      "FFF2B4",4.1,"edge",(.25,.95,.92,.38))
    # Registration stays in the nail, even on the frames that hide Vega.
    n=group(wrist,"thumbnail" if named else None)
    track(n,"scale-x",times,lambda t:1-.16*pose_at(t).back,.002)
    track(n,"rotate",times,lambda t:1.7-5.9*pose_at(t).back-6.5*pose_at(t).flex,.07)
    p=draw_on(n)
    p("M-11 7 Q-14 -9 -6 -11 Q11 -17 12 4 Q13 14 8 15 Q-10 18 -11 7Z","A8342E")
    nd="M-11 6 Q-12 -9 -7 -11 Q2 -14 8 -10 C12 -7 13 6 10 10 Q-1 15 -10 10Z"
    p(nd,linear((-9,-9),(4,14),"FFD49A","FB9D75","E7725C"))
    p("M-8 10 Q-1 8 8 9 Q4 13 -8 10Z","FFC19AB2")
    p("M-9 3 Q-11 -8 -4 -11 Q-8 -6 -7 6Z","FFE7AE")
    p("M-9 12 Q-1 16 10 10","FCA585",2,"chalk",(.16,.88,.34))
    p("M-11 7 Q-14 -13 0 -12","FFDF9C",2.2,"rake",(.17,1,.18))
    p("M-8 22 Q-1 20 7 22","FB8759",4,"rake")
    grain(masked(n,nd),-15,-15,32,30,.54)
    if max(pose_at(t).lit for t in times)>0:
        glint=group(n,"arrival")
        track(glint,"opacity",times,lambda t:pose_at(t).lit,.002)
        halo(glint,-2,-7,41,'FFEA7C88',.42)
        path(glint,nd,"FFE8A864")
        dry=draw_on(glint)
        dry("M-16 4 Q-19 -16 -1 -16 Q13 -15 17 -3","FFF9D9",6,"chalk",(.04,.94,.08))
        oval(glint,-7,-8,2.5,3.7,"FFFDF0")
    return wrist

def cloth():
    """The unbent sleeve seen from the passenger's eye."""
    r=scene(920,1100)
    linen(group(r,x=460,y=82))
    save(r,'cream.nothing')


def linen(g,times=None,warp=None):
    """One pattern, including the folds and stitches, in material coordinates."""
    outside=("C105 107 139 156 156 194 Q177 252 192 281 "
             "Q217 336 250 431 C288 519 304 587 311 622 " if warp else
             "C104 107 164 198 182 281 Q195 329 209 366 Q282 478 311 622 ")
    inside=("Q-241 414 -217 349 C-199 302 -179 290 -168 222 " if warp else
            "Q-225 366 -177 243 ")
    silhouette=("M-81 23 C-75 -14 -40 -33 -4 -35 Q67 -36 84 28 "+
                outside+"Q353 743 427 980 L-416 997 "
                "C-324 754 -318 588 -262 474 "+inside+
                "Q-170 202 -146 179 Q-124 163 -119 118 Q-103 69 -81 23Z")
    a=masked(g,silhouette,times=times,warp=warp)
    p=draw_on(a,times,warp)
    p(silhouette,linear((-125,167),(167,258),"FFF4D9",(.31,"FFD0AC"),(.76,"FFA682"),"E87770"))
    p("M-93 41 Q-21 -88 81 3 L196 198 L81 114 Q50 64 -25 58 L-43 165 L-133 246Z","FFC8AA")
    p("M12 -34 Q84 -14 75 37 Q104 116 159 167 Q91 47 54 48Z","F3977D")
    p("M-63 61 Q-12 -1 47 16 Q71 24 90 63 Q72 34 50 33 L11 32 Q-23 31 -63 61Z",
      linear((-55,28),(92,36),"E6A490","8B5C99","C75C66"))
    p("M-77 54 Q-8 -22 56 21 Q22 -16 -10 -9 L-66 16Z","FFE5BC")
    p("M-91 46 Q-62 -42 0 -31 Q55 -46 96 45 Q16 -36 -91 46Z","FFF9E9")
    p("M-91 48 Q-24 -33 63 1","FFFEEB",29,"rake",(.17,.75,.84,.03))
    p("M-65 58 Q-7 -8 49 13","FFC79D",12,"rake")
    p("M-30 28 Q12 5 54 25","AF6490",14,"chalk",(.02,.82,.11))
    p("M59 20 Q76 34 96 66","E5786D",8,"edge",(.09,.92,.03))
    # Broad patches of colour describe the roll of each fold.
    p("M-88 53 C-37 35 -10 44 23 59 Q-28 47 -51 87 L-156 246 L-210 213Z","FFF3DE")
    p("M-137 105 Q-73 38 1 42 Q-66 65 -128 137Z","F8BAA1")
    p("M-17 62 Q33 76 85 173 Q32 108 -17 62Z","ED978D")
    p("M-229 280 Q-107 160 -42 133 Q-94 141 -185 211Z","70428F")
    p("M-175 194 Q-83 149 -39 131 L-177 243Z","A881B4C9")
    p("M-206 308 Q-101 139 -16 136 Q-117 205 -118 305 Q-229 450 -303 577Z","FFE9C4")
    p("M-122 278 Q-74 187 -20 144 L-63 186Z","FEBE9A")
    p("M102 111 Q121 219 190 320 L150 195Z","C45774B3")
    p("M-309 514 Q-64 206 49 216 Q-24 252 -87 399 Q-71 314 -309 514Z","FFD7AD")
    p("M-180 468 Q-52 329 21 328 Q-91 391 -180 468Z","F49886")
    p("M-41 100 L-123 207 M91 85 L141 205","CF5A7F",13,"rake",(.03,.99,.17),.64)
    p("M-117 174 Q-88 92 -40 53","FFF4DE",31,"chalk",(.24,.86,.08))
    p("M-32 64 Q24 83 62 162","FFF4E096",29,"rake",(.06,.91,.13))
    p("M-90 53 Q-98 125 -144 195","FFEDD5",32,"rake")
    p("M-146 211 Q-43 87 2 143","FFE4CB",33,"velvet")
    p("M-172 211 Q-132 166 -44 134","85559A",13,"rake",(.31,.96,.22))
    p("M-267 445 Q-164 232 -46 158","FFF4D9C3",37,"rake")
    p("M168 202 Q101 135 100 87 M186 340 Q117 237 78 80","E38787",46,"rake")
    p("M-107 301 Q-68 220 -10 162 M-247 389 Q-147 268 -94 246","FFEDD3",21,"rake")
    p("M-163 528 L-34 395 M-105 451 L31 320","EE9896",38,"rake",(.03,.93,.7,.02))
    if warp:
        # Turn the light around the sleeve head. The seam and the shadow roll
        # over the same cloth as the stitches, never pasted over the scarf.
        p("M-236 374 C-146 320 79 291 255 412 Q271 530 319 605 "
          "C222 449 121 423 73 413 Q-58 354 -236 374Z","E883735F")
        p("M-229 376 Q-54 265 187 374 Q24 335 -67 352Z","FFEFD683")
        p("M-191 372 C-98 319 117 297 255 416","AC4F69",14,"rake",(.11,.26,.76,.14),.65)
        p("M-207 376 C-84 314 117 308 250 418","FFF7DB",5,"chalk",(.09,.84,.35,.06),.8)
        p("M-164 389 Q-55 334 142 369","F0A486",19,"rake",(.16,.85,.03))
        p("M211 231 Q137 310 100 316 Q186 306 210 290Z","D056634F")
        p("M-196 280 Q-149 216 -48 188 Q-127 200 -110 241Z","D2869392")
        p("M-191 277 Q-129 215 -43 188","E78B83",15,"rake",(.02,.83,.08),.82)
        p("M-190 266 Q-149 221 -118 219","FFF9D3",19,"chalk",(.22,.91,.04))
        p("M237 379 Q128 329 77 335","E2757E",29,"velvet",(.24,.84,.04))
        p("M-149 458 Q-39 368 128 392","FFF6D9",31,"rake",(.09,.89,.12))
        p("M-214 355 Q-122 307 -31 323","FFF5D3",14,"chalk",(.11,.72,.03))
    # Vermilion running stitches fan out from the cuff.
    for i,(x,y,length) in enumerate([
        (-35,65,7),(-6,91,10),(29,77,9),(62,94,8),(-68,112,8),
        (-32,132,10),(13,139,10),(53,158,11),(92,138,10),
        (-9,178,12),(-65,205,13),(90,207,12),(37,203,14),(-110,258,13),
        (-30,242,14),(5,271,13),(57,264,13),(121,258,13),(160,301,14),
        (-84,308,15),(-33,331,16),(36,343,13),(111,341,16),
        (-136,382,17),(-58,414,18),(6,401,18),(158,398,19),(90,423,19),
        (-206,462,18),(-155,502,21),(-31,511,20),(51,493,17),(205,477,19),
        (-107,569,19),(11,587,20),(119,542,21),(174,623,18),(254,574,23)]):
        dx=(x/(200+.7*y)+.08+.046*sine(i,4))*length
        mark=f"M{x} {y} L{x+dx:.2f} {y+length}"
        p(mark,("E94B32","D53F34","EE533A","D93521")[i%4],length*.229,"edge",(.59,1,.68),.91)
        p(mark,"DB392494",length*.108)
    grain(a,-418,-57,854,1056,.66,'starch')
    grain(a,-421,-43,859,1040,.69)
    p=draw_on(g,times,warp)
    p("M-175 237 Q-155 193 -129 155 Q-104 66 -82 23 C-68 -22 -23 -40 8 -34 Q55 -33 76 3",
      "FFFAD9",9,"chalk",(.13,.61,.47,.94,.2))
    p("M-128 155 Q-100 66 -82 22 Q-64 -31 1 -34","FFEECD",3.6,"edge",(.18,.68,1,.51))


def cuff(a,f):
    y=215-10*a.flex+15*ramp(-a.slant,.07,.59)+6*sine(f,89)
    return around_wrist(a,14,y)


def breadth(a):
    return 1-.073*ramp(-a.slant,.2,.58)


def sleeve(parent,times,pose_at,offset=0,length=None,fit=None):
    g=group(parent,'linen')
    track(g,'translate-x',times,lambda t:cuff(pose_at(t),t+offset)[0],.045)
    track(g,'translate-y',times,lambda t:cuff(pose_at(t),t+offset)[1],.045)
    track(g,'rotate',times,lambda t:forearm_angle(pose_at(t)),.035)
    track(g,'scale-x',times,lambda t:breadth(pose_at(t)),.0008)
    # There is no mask surface below the bottom of the camera gate.
    first,last=(37,144) if offset==LAST else (6 if offset==392 else 0,times[-1]+1)
    if len(times)==1:last=2400
    if fit:
        until,warp=fit
        tailoring=group(g,'joined-sleeve')
        if first:
            animate(tailoring,'opacity',[(0,0,'hold'),(first,1)])
        linen(tailoring,frames(until+1),warp)
        return g
    cloth=g
    if length:
        def cut(t,x,y):return x,y+ramp(y,1,55)*(length(t)-91)
        d="M-258 -80 L255 -80 L236 57 Q104 96 22 93 Q-101 92 -234 56Z"
        cloth=masked(g,d,times=times,warp=cut)
        p=draw_on(g,times,cut)
        p("M-102 82 Q-6 102 104 87","FFEBB5",3.7,"chalk",(.01,.89,.07))
    seq(cloth,'cream.nothing',start=first,dur=last-first,x=-460,y=-82)
    return g


def arm(parent,start,dur,pose_fn=pose,*,fit=None):
    ts=frames(dur)
    keys=frames(dur,2)
    pt=lambda t:pose_fn(start+max(0,t))
    h=group(parent,"reach")
    if start==LAST:animate(h,"opacity",[(0,0,"hold"),(26,1,"hold"),(155,0)])
    for attr,field,tol in (("translate-x","x",.023),("translate-y","y",.023),
                          ("scale-x","size",.00012),("scale-y","size",.00012),("rotate","tilt",.007)):
        track(h,attr,ts,lambda f:getattr(pt(f),field),tol)
    hand(h,keys,pt)
    sleeve(h,ts,pt,start,fit=fit)
    return h


def play(name,start,dur):
    r,g=sheet()
    arm(g,start,dur)
    save(r,name+'.nothing')


def make():
    cloth()
    play("last-time",LAST,END-LAST)


if __name__=='__main__':make()
