"""From a first-person hand into the construction at 6 cm / 30 cm.

There is just one measuring-hand drawing. As the window drops away, the cuff
shortens and the sight lines attach to the centre of the nail. At full size
one drawing unit is one film pixel.
"""
from math import cos, sin, radians
from .paper import (W, H, K, FILM, sheet, scene, group, pivot, path, patch, draw_on,
                    animate, track, mix, between, masked, grain, oval, linear, halo,
                    curve, ramp, bell, clip, frames, el, seq, save)
from .lake import vista, pane
from .gesture import Pose, pose, hand, sleeve


# Two-dimensional analytical construction in the film's existing coordinates.
# Baseline of 240 pixels, reach of 1200 pixels, plate rolled by 18 degrees.
ORIGIN=(398,637)
BASELINE=240
REACH=1200
DIRECTION=-18
TARGET=(ORIGIN[0]+REACH*cos(radians(DIRECTION)), ORIGIN[1]+REACH*sin(radians(DIRECTION)))
ANGLE=DIRECTION+5
ICON=Pose(87,50,1,0,.10,.28,.425)
UNIT=.839
ROLL=(.38,0,.35,1)


def teaching_eye(g,name,is_left):
    # The aperture closes over the iris. Its centre does not move the point
    # from which the two sightlines leave.
    iris="84D7FF" if is_left else "FFBE56"
    glimmer="D0EDFF" if is_left else "FFE6A5"
    edge="4C85DA" if is_left else "EA6A37"
    if is_left:
        k=[(0,0),(163,0),(171,1),(243,1),(250,0),(379,0),(386,1),(442,1),(449,0)]
    else:
        k=[(0,0),(47,0),(54,1),(171,1),(178,0),(235,0),(243,1),(386,1),(393,0),
           (434,0),(442,1),(493,1),(501,0),(556,0),(565,1),(818,1),(826,0)]
    shut=curve(k)
    ts=sorted({0,1415,*[i for t,_ in k for i in range(max(0,t-9),t+10)]})
    eye=group(g,name,y=(-1 if is_left else 1)*BASELINE/2)
    stage=lambda a,b:[(0,a,'hold'),(456,a,ROLL),(514,b)]
    animate(eye,"rotate",stage(86 if is_left else 90,10 if is_left else 5))
    opened=("M-67 4 Q-38 -43 8 -39 C42 -37 57 -16 67 0 "
            "Q54 21 22 31 C-13 42 -42 28 -67 4Z")
    closed=("M-67 4 Q-31 28 8 25 C41 22 55 15 67 0 "
            "Q57 13 27 22 C-9 32 -40 23 -67 4Z")
    d=lambda t:between(opened,closed,shut(t))
    mass=group(eye,'aperture-'+name)
    track(mass,'opacity',ts,lambda t:1-ramp(shut(t),.58,.98),.006)
    bowl=masked(mass,d,times=ts)
    patch(bowl,-76,-56,154,118,linear((-61,-25),(51,31),"FFF9E4","FFF0D4",glimmer))
    p=draw_on(bowl)
    p("M-63 -22 Q-2 -63 65 -3 Q8 -51 -55 4Z",edge+'82')
    p("M-72 13 Q-26 51 67 7 L74 58 L-64 65Z",iris)
    oval(bowl,0,0,29,32,linear((-23,-16),(17,29),edge,iris,glimmer),-11)
    p("M-27 1 Q-27 -28 5 -31 Q39 -27 26 13 Q19 -9 -7 -2Z","2D1B477D")
    p("M-21 18 Q-3 34 22 20","FFF6D1",8,"rake",(.11,.95,.16))
    oval(bowl,.2,-2,15.3,18,"0B102F",-6)
    oval(bowl,8,-12,5.5,6.6,"FFFFEF",10)
    oval(bowl,-5,9.5,2.1,2.1,glimmer)
    grain(bowl,-82,-70,191,150,.67)
    lash0=("M-74 -5 C-41 -24 -25 -53 23 -40 Q54 -32 70 1 "
           "Q38 -35 14 -34 C-30 -37 -43 -3 -68 8Z")
    lash1=("M-75 -3 C-40 20 2 27 35 17 Q56 11 70 -3 "
           "Q42 34 3 32 C-37 31 -59 16 -75 -3Z")
    p=draw_on(eye,ts)
    p(lambda t:between(lash0,lash1,shut(t)),"FFF6D7")
    p(lambda t:between("M-71 2 Q-35 -37 5 -39 Q47 -37 66 -3",
                      "M-71 1 Q-42 28 3 27 Q43 26 66 1",shut(t)),
      glimmer,5,"chalk",(.33,.87,.69,.12))
    p(lambda t:between("M-43 -18 Q-51 -24 -54 -37 Q-46 -26 -34 -25Z",
                       "M-45 13 Q-51 21 -59 26 Q-49 25 -38 16Z",shut(t)),glimmer)
    p(lambda t:between("M-14 -34 Q-19 -46 -18 -56 Q-14 -45 -6 -38Z",
                       "M-16 25 Q-18 38 -20 43 Q-11 35 -9 27Z",shut(t)),"FFEFCD")
    # Once the lid closes the underside catches more of the eye's colour.
    l=group(eye)
    track(l,'opacity',ts,lambda t:shut(t),.006)
    path(l,"M-54 14 Q-3 52 60 13",iris,w=6,brush="rake",profile=(.05,.84,.23))


def eyes():
    r=scene()
    g=group(r,'two-eyes')
    animate(g,'opacity',[(0,0,'hold'),(6,0,ROLL),(18,.97,'hold'),(456,.97,ROLL),
                         (514,1,'hold'),(1375,1,ROLL),(1400,0)])
    for key,a,b in [('translate-x',365,ORIGIN[0]),('translate-y',292,ORIGIN[1]),
                    ('scale-x',.805,1),('scale-y',.805,1),('rotate',-90,DIRECTION)]:
        animate(g,key,[(0,a,'hold'),(456,a,ROLL),(514,b)])
    teaching_eye(g,"left-eye",True)
    teaching_eye(g,"right-eye",False)
    save(r,'switch-eyes.nothing')


def miniature():
    r=scene(310,384)
    h=group(r,'the-nail',x=ICON.x,y=ICON.y,scale=UNIT)
    hand(h,[0],lambda _:ICON)
    sleeve(h,[0],lambda _:ICON,length=lambda _:86)
    save(r,'diagram-hand.nothing')



def handoff():
    r=scene()
    # At the cut we are exactly one frame past the last observation.
    ts=frames(116)
    start=936
    a=group(r,'the-world-below')
    track(a,'opacity',ts,lambda t:1-ramp(t,6,45),.001)
    w=group(a,scale=K)
    pane_ts=frames(47)
    field=pivot(w,'distant-bank',(W*.54,H*.18),pane_ts,
          dy=lambda t:80*ramp(t,1,46),angle=lambda t:-2.4*ramp(t,1,46),
          scale=lambda t:1-.085*ramp(t,1,46))
    vista(field,pane_ts,start,start,fade=lambda t:1-ramp(t,0,12))
    glass=group(w,'near-the-rim')
    track(glass,'opacity',pane_ts,lambda t:1-ramp(t,4,29),.001)
    pane(pivot(glass,'above-the-sill',(W*.57,H*.39),pane_ts,
               scale=lambda t:1+.35*ramp(t,0,30),angle=lambda t:-3*ramp(t,0,33)),
         pane_ts,start)
    initial=pose(start)
    tx,ty=TARGET
    dx=curve([(0,initial.x*K),(4,1110),(37,tx-146,12.3),(58,tx)])
    dy=curve([(0,initial.y*K),(4,365),(37,ty-36),(58,ty)])
    turn=curve([(0,initial.tilt),(16,2.5),(47,ANGLE-3.3),(60,ANGLE)])
    size=curve([(0,initial.size*K),(3,initial.size*K),(30,1.76,-.074),(51,.84*UNIT),(60,.9*UNIT)])
    def reach(t):
        u=ramp(t,1,57)
        return Pose(dx(t),dy(t),size(t),turn(t),mix(initial.back,ICON.back,u),
                    mix(initial.flex,ICON.flex,u)+.36*bell(t,6,22,48),
                    mix(initial.slant,ICON.slant,u))
    h=group(r,'keep-the-nail')
    track(h,'translate-x',ts,dx,.01)
    track(h,'translate-y',ts,dy,.01)
    track(h,'rotate',ts,turn,.01)
    for name in ('scale-x','scale-y'):track(h,name,ts,size,.00015)
    track(h,'opacity',ts,lambda t:1-ramp(t,93,115),.0004)
    hand(h,frames(116,2),reach)
    sleeve(h,ts,reach,offset=start,length=lambda t:mix(499,86,ramp(t,6,39)))
    pin=group(h,'point-of-contact')
    track(pin,"opacity",ts,lambda t:ramp(t,24,43)*(1-ramp(t,53,96)),.001)
    halo(pin,0,0,72,'FFBC49BA',.6)
    p=draw_on(pin)
    p("M-33 -2 L-5 -4 L0 -35 L5 -5 L35 1 L6 5 L-1 35 L-5 5Z","FFDA77")
    oval(pin,0,0,10,10,"FFFCE4")
    save(r,'lift.nothing')


def make():
    eyes()
    miniature()
    handoff()


if __name__=='__main__':make()
