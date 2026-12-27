"""The close-up, the moving reflection and the shared earring.

Artwork is drawn in the pose of the close-up. The camera can move independently.
Upper lids, lower lids, pupils and brows have their own exposure tracks.
"""
from math import radians, sin, cos
from .paper import (K, W, H, ramp, bell, clip, mix, curve, sine, group, pivot, track, animate,
                    sheet, frames, between, draw_on, masked, path, patch, grain, oval, halo,
                    linear, radial, save, seq, el, scene)


def earring(parent,times,at,size,tilt,swing,squash,identifier='ivory'):
    """A pierced tapered ellipse, hinged on the lobe. The heavy end lags."""
    x,y=at
    holder=group(parent,identifier,x=x,y=y,scale=size)
    track(holder,"rotate",times,lambda t:tilt+swing(t),.035)
    metal=group(holder)
    track(metal,'scale-x',times,squash,.001)
    outer=('M-5.5 0 C-16 3 -26 24 -27 45 C-29 76 -19 94 1 96 '
           'C19 97 30 76 28 41 Q26 9 9 0 L5 0 '
           'C18 9 23 27 18 52 Q14 75 2 75 C-13 76 -19 58 -18 35 Q-17 12 -1 0Z')
    gold=masked(metal,outer)
    patch(gold,-34,-4,68,111,linear((-7,0),(22,97),"FFF7E4","FFCD9E","FFF8E2"))
    grain(gold,-34,-5,68,116,.86)
    p=draw_on(gold)
    p("M-20 24 Q-32 90 2 83","FFE6C8",12,"chalk")
    p("M16 26 Q28 63 15 81","FBAD7B",7,"rake")
    p("M-3 88 Q14 86 22 61","FFFFFF",14,"edge",(.36,1,.27))
    p("M-24 77 Q-9 96 7 87","FEBC74",3,"rake")
    oval(metal,-4,2,3,2.3,"FFF2CE",-23)


def hair_flow(times,drive,offset,anchor,reach,amplitude,direction=-1,seed=0):
    """Later and softer at the crown, a traveling wave towards the ends.

    The coefficient is spatial. Control vertices on adjacent ribbons which
    share a root remain coincident even when the free tips move apart.
    """
    ax,ay=anchor
    def wave(t,x,y):
        distance=(x-ax)*direction+.16*max(y-ay,0)
        u=clip(distance/reach)
        u*=u*(2-u)
        p=t-offset-7*u
        v=(.47*sine(p,74,seed)+.29*sine(p,43,11+seed)+.12*sine(p,27,seed)+
           .19*sine(p,107,seed)+drive(p))
        follow=u*amplitude
        return x+follow*(.29*sine(p,63,seed)-.28*v), y+follow*v
    return wave


def catchlight(iris,times,angle,ratio,reveal):
    """A small image of the same star in the open eye, clipped by the lid."""
    surface=group(iris,'in-the-iris',x=-4.8,y=-3.5,scale=ratio,sy=1)
    track(surface,'opacity',times,lambda t:.18+.82*reveal(t),.003)
    glint=group(surface,angle=-angle)
    for a in ('scale-x','scale-y'):
        track(glint,a,times,lambda t:.086+.303*reveal(t),.001)
    seq(glint,'vega-light.nothing',dur=times[-1]+1,x=-85,y=-85)


def eye(parent,name,times,center,width,height,angle,lid,gaze,up,*,far=False,
        reveal=None,press=None):
    """Animate the aperture in eye coordinates. Never scale down the iris."""
    e=group(parent,name,x=center[0],y=center[1],scale=width/120,sy=height/60,angle=angle)
    arched="M-60 6 Q-22 -59 34 -30 Q52 -19 60 0 Q39 7 8 14 Q-22 18 -60 6Z"
    if far:
        arched="M-60 6 Q-15 -60 37 -32 Q61 -20 60 0 Q42 2 9 7 Q-28 9 -60 6Z"
    # Keep the aperture simple and inside the lash throughout full closure.
    rest="M-60 6.5 Q-18 21 30 9.5 Q46 6.7 60 .5 Q42 10 12 15.2 Q-28 21 -60 6.5Z"
    lash="M-63 7 Q-22 -62 34 -34 Q54 -24 61 1 Q51 -13 32 -23 Q-14 -50 -63 7Z"
    if far:lash="M-63 7 Q-15 -65 37 -36 Q62 -24 61 1 Q54 -17 33 -26 Q-13 -51 -63 7Z"
    closed="M-63 5 Q-18 19 30 8 Q46 5 62 -1 Q44 11 6 18 Q-33 24 -63 5Z"
    def squeeze(t,x,y):
        # The cheek lifts into the lash. Its outer corner travels farthest.
        return (x+press(t)*4*ramp(x,15,-63),
                y-press(t)*(3.5+5*ramp(x,40,-50)))
    fold=squeeze if press is not None else None
    d=lambda t:between(arched,rest,lid(t))
    white=masked(e,d,times=times,tol=.15,warp=fold)
    track(white,'opacity',times,lambda t:1-ramp(lid(t),.94,1),.002)
    patch(white,-72,-59,153,91,linear((-47,20),(5,-37),'FFF9D9','FFF4E6','E6CEE3'))
    p=draw_on(white)
    p("M-65 3 Q-26 -71 57 -34 L61 -14 Q-5 -51 -65 3Z","AF689A69")
    iris=group(white,name+'-iris')
    track(iris,'translate-x',times,lambda t: (24 if not far else 20)+gaze(t),.12)
    track(iris,'translate-y',times,lambda t:-15+up(t),.1)
    w=23 if not far else 29
    h=24 if not far else 23
    oval(iris,0,0,w,h,linear((-w,-7),(w,14),'151339','292362','423F93'),3)
    oval(iris,1,-4,w*.62,h*.72,"161335")
    p=draw_on(iris)
    p(f"M{-w*.7:.2f} 12 Q0 27 {w*.81:.2f} 10","5D5EE2A0",4,'chalk')
    if reveal is not None:
        oval(iris,-4.8,-3.5,2.4,1.7,'FFFDEB')
        catchlight(iris,times,angle,2*height/width,reveal)
    else:
        oval(iris,-5,-5,2.5 if far else 2,2.4,'FFFDEB')
    # A crease and brow above, a single thick stroke at full closure.
    path(e,lambda t:between(lash,closed,lid(t)),'21142A',times=times,
         tol=.09 if fold else .13,warp=fold)
    crease=group(e,y=-6,opacity=.4)
    path(crease,"M-50 -10 Q-13 -53 34 -36 Q-17 -59 -50 -10Z","702334")
    track(crease,'opacity',times,lambda t:.34*(1-lid(t)),.02)
    if not far:
        path(e,lambda t:between('M-63 7 Q-57 -10 -27 -25 Q-54 -7 -53 -1Z',
                                'M-63 5 Q-51 10.1 -22 14.55 Q-47 14 -54 11.5Z',lid(t)),
             '21142A',times=times,warp=fold)
        if press is not None:
            soft=group(e,'outer-corner')
            track(soft,'opacity',times,press,.003)
            p=draw_on(soft,times,fold)
            p("M-64 15 Q-52 10 -42 16 Q-56 13 -64 15Z","8F242B")
            p("M-61 19 Q-55 15 -49 16","FF8462",2.6,"chalk",(.05,.9,.07),.78)
            p("M-48 2 Q-13 -3 28 -9","FF8057",10,"velvet",(.08,.83,.06),.69)
            p("M-38 22 Q-11 31 13 20","9C2C2980",4,"rake",(.03,.87,.18))
    return e


def hair_rim(p,d,w=8,tone="FFA27E"):
    p(d,tone+"D0",w*1.85,'rake',(.1,.95,1,.8,.15))
    p(d,tone,w,"chalk",(.07,.73,1,.73,.05))


def scarf_paint(g,ts,warp):
    p=draw_on(g,ts,warp)
    d=("M-38 423 C99 337 156 472 299 464 C428 458 620 300 725 355 "
       "Q769 372 779 459 L823 582 L-101 577Z")
    body=masked(g,d,times=ts,warp=warp)
    patch(body,-45,290,910,240,linear((361,370),(393,509),"F75A26","E1441E","8D2326"))
    a=draw_on(body,ts,warp)
    a("M-67 472 Q57 337 187 466 L282 512 L-130 551Z","501828")
    a("M-12 473 Q56 379 207 480 Q174 379 12 378 L-65 462Z","2B1B2CC9")
    a("M326 490 C500 468 607 368 687 386 Q761 401 777 497 L714 524 L310 579Z",
      linear((589,423),(505,505),"B83520","6E1922","401326"))
    a("M402 477 Q697 320 755 432 Q731 377 658 372 Q600 380 402 477Z","FA5D28")
    a("M264 474 C410 478 650 279 743 371","FF852E",34,"rake",(.01,.72,.90,.56))
    a("M325 500 C418 446 675 322 728 375","F46C25",29,"velvet",(.01,1,.97,.45))
    a("M-20 411 Q89 374 180 420","FF712F",19,"chalk",(.01,1,.93,.04))
    a("M-48 412 C69 325 188 468 316 463","FFB47A",16,"edge",(.05,.3,.76,.02))
    a("M620 399 Q695 359 766 442","80212695",32,"velvet")
    grain(body,-60,140,900,501,.87)
    hair_rim(p,"M239 463 C411 499 597 298 718 350 Q749 363 762 389",6)
    hair_rim(p,"M-7 408 Q54 365 131 402",5)


def portrait():
    root,g=sheet()
    # The line ends at 25, the next begins at 49. In the silence, one eye
    # closes on Vega. A delayed smile and the weight of the hoop carry us out.
    times=frames(86)
    ha=frames(86,2)
    press=curve([(0,0),(25,0),(27,.48,.29),(30,1),(38,.72),(48,.62),
                 (50,.48,-.23),(52,0),(85,0)])
    reveal=curve([(0,0),(25,0),(32,.29,.074),(39,1),(46,.74),(55,.21),
                  (64,.1),(78,0),(85,0)])
    smile=curve([(0,.18),(17,.04),(23,0),(30,.19,.054),(40,.81,.029),
                 (47,.9,.009),(60,1),(70,.94),(81,.83),(85,.81)])
    drive=lambda t:(-.62*bell(t,-13,1,18)+.48*bell(t,7,21,31)-
                    1.1*bell(t,20,30,47)+.29*bell(t,31,45,60)+
                    .71*bell(t,47,59,79)-.23*bell(t,64,80,96))
    # Booth and the lamp well behind her.
    patch(g,-15,-16,W+30,H+32,linear((205,0),(798,436),"301A31","49253C","172B70","323D8A"))
    p=draw_on(g)
    p("M536 -51 L646 -18 L512 408 L477 234Z","201E4E")
    p("M760 -18 Q719 259 688 344","6960A880",27,"velvet")
    p("M784 -35 Q734 252 700 344","F3977550",7,"chalk")
    halo(g,46,51,164,'FF8C3477',.76)
    p('M-18 73 Q-22 11 39 14 Q82 15 93 73 Q22 83 -18 73Z',linear((36,12),(36,72),'FF9E44','FFD691'))
    halo(g,40,72,89,'FFD567A1',.8)
    grain(g,-10,-10,868,520,.65,'slate')
    seat=group(g)
    track(seat,"translate-x",ha,lambda t:mix(1,-17,ramp(t,0,86)))
    p=draw_on(seat)
    p("M516 291 Q665 265 888 304 L890 490 L530 493Z",linear((686,282),(706,442),"50377C","332965","201D45"))
    p("M545 298 Q697 253 877 306","FFB795",10,"chalk",(.03,.7,.84,.55))
    p("M575 295 Q702 260 858 309","AF5E74",17,'rake')
    for i in range(16):
        x=725+(i%4)*34+i%3*4; y=323+(i//4)*40
        p(f"M{x} {y} L{x+1} {y+9}","DB827850",3.2,"chalk")
    # Acquire the point once. Small counter-rotations keep fixation while the
    # head tilts, including while the near iris is hidden by the wink.
    iris_lead=curve([(0,-6),(7,-5.8),(10,1.9),(14,1),(22,.4),(31,1.55),
                     (47,1.34),(61,-.2),(75,.24),(85,.32)])
    up=curve([(0,7),(7,6.6),(10,-.5),(16,.91),(22,1.4),(31,-.85),
              (45,-.34),(61,1.6),(74,.92),(85,1.14)])
    base=pivot(g,'closer',(469,231),times,
          curve([(0,-11,.35),(21,-4,.32),(40,1,.07),(76,6,.15),(85,7.3,.15)]),
          curve([(0,9,-.16),(29,-1,-.3),(45,-3,-.04),(85,-7,-.08)]),
          scale=curve([(0,.961,.0016),(18,.999,.0029),(36,1.062,.0016),
                       (48,1.071,.00025),(85,1.088,.00036)]))
    head=pivot(base,'tilt',(384,320),times,
          curve([(0,-5,.27),(18,2),(22,1),(29,5),(41,3),(48,3.4),(62,-2),(79,0),(85,-.5)]),
          curve([(0,4,-.23),(19,-7),(23,-5,.71),(30,.7),(41,-2),(48,-1.4),(61,-4),(78,-1),(85,-1.5)]),
          curve([(0,1.54,-.065),(20,-2.4),(23,-2.02,.34),(30,3.58),(41,2.66),
                 (48,2.89),(61,-1.66),(74,-.48),(85,-.96)]))
    # Far masses behind neck, then temple, forelock and independent wisps.
    far=hair_flow(ha,drive,5,(537,102),252,11,1,19)
    p=draw_on(head,ha,far)
    p("M189 -153 C622 -155 704 9 588 128 Q838 189 711 317 Q642 401 573 411 L154 542 L-264 408 L-176 52Z",
      linear((342,42),(571,369),'100925','140E27','0E0A1B'))
    p("M587 144 C719 151 750 237 699 289 Q713 166 584 127Z","221B55")
    p("M667 175 Q732 241 655 297 Q694 284 709 246 Q729 212 667 175Z","4336A253")
    p("M575 393 C605 216 806 373 729 191 Q792 294 680 357 L628 386Z","45398B")
    p("M575 393 C605 216 806 373 729 191","6860BB",22,'rake',(.15,.38,.51,.89,.1))
    hair_rim(p,"M593 149 C739 152 792 262 677 348",6.5)
    hair_rim(p,"M520 -51 C668 2 649 66 596 114",11)
    p("M598 129 C668 80 665 -24 568 -62","D58F8D",2.4,'chalk')
    # The neck rotates out of the orange cowl.
    neck=masked(head,"M347 241 Q388 421 338 502 L470 517 Q431 414 525 337 L536 285Z")
    patch(neck,332,237,280,313,linear((464,323),(415,477),"371329","8E2830","BF3930"))
    grain(neck,324,212,256,306,.49)

    face_d=("M224 84 Q340 -80 492 24 C537 45 575 129 592 189 Q610 254 563 346 "
            "Q557 360 543 363 C498 374 404 356 356 314 C332 343 275 326 275 296 "
            "Q277 264 335 283 L217 212Z")
    skin=masked(head,face_d)
    patch(skin,235,-51,414,448,linear((234,329),(572,63),"A62A30","B93C38","CE4D3C","DB5640"))
    p=draw_on(skin)
    p("M261 55 L461 3 Q335 97 319 191 Q291 233 337 286 L256 272Z","86222F85")
    p("M286 299 C279 284 324 281 337 302 Q294 291 300 311 Q292 307 286 299Z","7E2528")
    p("M290 301 Q303 287 331 305","933235",5,"rake")
    p("M498 116 Q502 183 552 223 Q513 186 508 117Z","A02A2C")
    p("M497 104 Q505 22 547 75 L582 129 Q540 72 504 132Z","85203430")
    p("M430 234 Q497 230 492 286 Q449 318 389 259Z","F96F5212")
    p("M358 252 Q433 221 487 248","FF795641",73,"velvet",(.03,.97,.93,.04))
    p("M508 266 Q530 265 566 268","F46F5443",42,"rake",(.03,.8,.81,.04))
    p("M547 222 Q541 246 524 241 Q518 239 536 229Z","852729")
    p("M546 218 Q549 223 543 226","FE8066AD",2.4,'edge')
    p("M475 10 C554 14 599 179 601 212","FF9876C9",21,'rake')
    grain(skin,211,-50,441,467,.73)
    cheek=pivot(skin,'lift',(381,238),times,
                dx=lambda t:2*press(t),dy=lambda t:-7*press(t)-3*smile(t))
    track(cheek,'opacity',times,lambda t:.43*press(t)+.28*smile(t),.005)
    p=draw_on(cheek)
    p("M333 248 Q393 212 448 241","FF754A",61,"velvet",(.03,.67,.97,.08))
    p("M348 237 Q376 225 418 222","FF966A",27,"rake",(.07,.83,.12),.77)
    # The shoulder of light is broad at the cheek and falls off by the mouth.
    light=group(skin,'passing-light')
    track(light,'translate-x',ha,lambda t:690-8.4*t)
    track(light,'opacity',ha,lambda t:.38*bell(t,12,34,59))
    patch(light,-176,-35,380,460,linear((-128,92),(143,150),
          "FFAD5E00",(.46,"FF986473"),(.74,"FFD27772"),"FFC47000"))
    p=draw_on(head)
    hair_rim(p,"M497 28 Q555 69 578 145",2.4,'FFA77F')
    # Faster shut than open. The other eye reads as a held look throughout.
    near_lid=curve([(0,.13),(7,.083),(12,.023),(17,.054),(22,.006),
                    (24,.22,.26),(26,.89,.23),(27,1),(48,1),
                    (50,.87,-.172),(52,.36,-.224),(55,.024),(62,.112),
                    (77,.068),(85,.078)])
    far_lid=curve([(0,.074),(9,.02),(18,.052),(26,.01),(32,.093),
                   (39,.026),(52,.036),(57,0),(66,.069),(79,.035),(85,.041)])
    eye(head,'close-eye',times,(395,190),124,58,-11,near_lid,iris_lead,up,press=press)
    eye(head,'far-eye',times,(539,158),63,53,-28,far_lid,lambda t:iris_lead(t)*.82,
        up,far=True,reveal=reveal)

    for j,lid in enumerate((near_lid,far_lid)):
        brow=pivot(skin if j else head,('brow-near','brow-far')[j],((403,142),(520,91))[j],times,
                   dx=lambda t:-5.9*bell(t,16,32,61) if j else 0,
                   dy=lambda t:((7.5*lid(t)+4*press(t)) if not j else
                                -8.3*bell(t,16,32,61))-4.5*bell(t,4,13,23)-3*bell(t,50,56,68),
                   angle=lambda t:(-2.8*lid(t)-2.9*press(t) if not j else
                                   4.2*bell(t,21,34,62))+2*bell(t,50,58,73))
        brow_d=("M323 165 Q367 97 420 116 Q444 124 462 150 Q382 132 323 165Z",
                "M494 116 Q501 56 530 64 L538 78 Q520 78 494 116Z")[j]
        path(brow,brow_d,'4B1926')
        b=masked(brow,brow_d)
        grain(b,304 if j==0 else 498,52 if j==1 else 101,165,76,.38)
    d0="M531 289 Q538 275 549 276 Q555 277 555 284 Q554 289 546 290 Q526 296 531 289Z"
    d1="M505 281 Q530 294 546 279 Q557 269 555 275 Q549 290 536 293 Q517 296 505 281Z"
    lips=group(head,'answer')
    def pull(t,x,y):
        one_side=press(t)*ramp(x,550,516)
        return x-one_side*3.5,y-3.8*one_side
    path(lips,lambda t:between(d0,d1,smile(t)),'682026',times=times,tol=.045,warp=pull)
    track(lips,'translate-y',times,lambda t:-2.7*smile(t),.04)
    # Foreground hair, one connected silhouette and two counter-moving ribbons.
    front=hair_flow(ha,drive,1,(482,29),430,18,seed=10)
    hair=("M-139 530 C14 483 173 439 290 481 Q311 370 278 309 Q259 260 336 285 "
          "Q300 231 322 188 C381 102 454 100 503 -47 L132 -159 Q63 -89 110 108 "
          "Q4 108 -95 167Z")
    body=masked(head,hair,times=ha,warp=front)
    patch(body,-178,-177,729,701,linear((285,-40),(267,486),'100D25','19112A','0D0A19'))
    grain(body,-140,-115,712,631,.41)
    p=draw_on(head,ha,front)
    p("M109 109 Q75 9 249 -64 Q173 40 163 91Z","171035")
    p("M-23 141 C66 58 216 178 308 39 Q353 -35 423 -45 Q336 17 313 76 Q272 143 146 123 Q48 102 -23 141Z","2A2562")
    p("M-56 301 C109 134 267 346 331 164 C286 308 121 186 -6 350Z","271F58")
    p("M-18 332 Q64 229 167 248 Q82 256 34 375 L12 391Z","1C1842")
    p("M-6 313 C96 238 234 291 298 236","483692",26,'rake',(.08,.78,.92,.12))
    p("M-28 321 C126 184 239 336 314 207","6446A3",10,'rake',(.68,.54,.95,.11))
    hair_rim(p,"M-46 354 C80 164 208 322 300 226",5.3)
    p("M217 137 C291 111 405 160 509 -55 Q462 41 378 93 Q341 121 217 137Z","33245A")
    p("M135 197 C164 104 412 175 495 -37 Q435 81 342 111 Q153 140 135 197Z","55447D")
    hair_rim(p,"M339 115 C430 83 464 43 506 -51",7)
    hair_rim(p,"M-51 155 Q4 94 147 113",10)
    p("M124 93 Q156 16 280 -34","4C3A9B",26,"rake",(.04,.64,.94,.05))
    p("M66 299 C200 184 234 319 313 208","5649AA98",29,"rake",(.06,.95,.82,.13))
    p("M102 128 C345 124 254 78 409 -6","5440AEC0",19,"chalk",(.05,.95,.82,.24))
    p("M161 318 Q181 309 246 307","271D4963",43,"rake",(.1,1,.2))
    p("M89 123 Q163 48 267 15","39337F",38,"rake",(.02,.77,.39,.01))
    fly=hair_flow(ha,drive,7,(442,53),386,22,seed=15)
    p=draw_on(head,ha,fly)
    p("M-58 218 C20 39 230 186 354 5 Q243 166 109 142 Q3 136 -58 218Z","151027")
    p("M127 231 C161 97 361 205 496 -32 Q425 89 289 133 Q143 153 127 231Z","151028")
    p("M134 208 C178 128 318 178 404 74","B88199",2,"chalk",(.04,.89,.92,.03))
    hair_rim(p,"M-33 243 Q53 97 177 126",3.4,"B16888")
    # The earring travels with the face, gravity catches up slightly later.
    earring(head,times,(324,319),1.39,32,
            lambda t:1.4*sine(t,59)+4.6*drive(t-6)-1.4*bell(t,67,76,86),
            lambda t:.94+.042*sine(t,63)-.034*press(t-3))
    collar=group(base,'cowl')
    track(collar,'translate-y',ha,lambda t:6+5*bell(t,18,31,59)+1.7*sine(t,62,7))
    scarf_paint(collar,ha,hair_flow(ha,drive,8,(610,300),460,6,-1,20))
    g=group(collar)
    p=draw_on(g)
    sleeve="M524 499 Q664 402 746 451 Q834 470 852 500Z"
    p(sleeve,'FFE9D8')
    hair_rim(p,'M558 479 Q661 423 765 458',9,'FFDFBD')
    save(root,'a-thought.nothing')

# Shared construction in the two mirrors, the pane and the coffee.
PROFILE=("M470 96 Q428 126 411 199 Q410 209 401 217 L384 229 Q380 234 386 250 "
         "Q392 279 398 321 Q401 353 420 351 Q519 339 582 288 C623 299 646 254 598 244 "
         "L579 246 Q622 112 499 91Z")
PROFILE_BROW="M432 139 Q468 87 526 145 Q482 128 432 139Z"
PROFILE_SMILE="M401 288 Q416 294 429 281 Q422 293 413 294 Q400 295 401 288Z"
PROFILE_LOCK=("M451 106 C504 -28 656 85 737 56 Q805 30 889 42 L885 159 "
              "C687 222 632 285 527 181 Q498 119 451 106Z")


def reflection():
    """A second view of her own reflection; the glass carries the viewer's gaze
    to the iris. Her reflected head looks left, camera still on the train."""
    r,g=sheet()
    ts=frames(100)
    hs=frames(100,2)
    drift=curve([(0,-4,.52),(25,5,.16),(48,9),(76,-1),(99,-7,-.34)])
    dip=curve([(0,5,.34),(16,9),(36,3,-.17),(47,2),(67,-8),(88,0),(99,0)])
    tilt=curve([(0,3),(22,1.8),(46,0),(69,2),(83,2.4),(99,1.9)])
    follow=lambda f:.5*bell(f,-13,16,33)-.7*bell(f,30,54,65)+.48*bell(f,55,78,103)
    # Whole figure as one ghost through which the hills remain visible.
    fog=group(g,"in-the-glass")
    track(fog,'opacity',ts,lambda t:.49-.23*bell(t,-20,-2,18)+.037*sine(t,102,28),.001)
    fall=el(fog,'mask',type='alpha')
    patch(fall,-80,-40,1111,572,linear((440,42),(619,486),"FFFFFFE2",(.49,"FFFFFFD9"),(.82,"FFFFFF77"),"FFFFFF08"))
    portrait=pivot(fog,'breathing',(495,324),ts,
                    lambda t:drift(t)+14-31*ramp(t,0,103),dip,tilt,
                    scale=lambda t:.916+.106*ramp(t,-36,110))
    wave=hair_flow(hs,follow,0,(453,94),374,15,1,4)
    p=draw_on(portrait,hs,wave)
    hair=("M346 456 Q395 362 355 329 Q312 271 359 211 C409 149 356 98 455 58 "
          "Q524 14 616 52 C739 99 807 37 968 3 L984 504 L402 511Z")
    p(hair,linear((520,62),(608,387),"160F3B","1C1336","0C0D1F"))
    p("M481 94 C465 208 304 190 353 297 Q331 229 426 198 Q481 175 481 94Z","302C66")
    hair_rim(p,"M344 431 Q291 373 332 301 Q285 245 370 190 Q387 167 394 107",3.7,'754576')
    p("M608 173 C746 328 854 100 974 209 L903 255 Q739 316 608 173Z","352965")
    # Head and a soft pool of warm pigment against the window.
    p=draw_on(portrait)
    p("M488 299 L626 202 Q590 367 704 430 L533 490 Q517 390 446 345Z",
      linear((558,300),(603,392),"501122","D84333"))
    skin=masked(portrait,PROFILE)
    patch(skin,352,64,378,325,linear((613,318),(409,169),"AE2732","E15A45","FF835E"))
    p=draw_on(skin)
    p("M423 190 Q457 105 488 127 Q530 205 638 233 L632 131 L467 30Z","903044A1")
    p("M570 279 Q598 247 611 263 Q600 258 589 278Z","93302F")
    p("M410 207 L384 232 L387 249 L398 231Z","FFA98693")
    p("M392 244 Q398 235 410 239 Q409 245 397 249Z","8B242A")
    p("M399 254 Q442 233 500 246","FF9B6B5D",52,"rake",(.03,.81,.65,.04))
    p("M402 354 Q418 354 458 345","FF9465",5,"rake")
    grain(skin,361,52,387,359,.79)
    # Local mirror for the near eye. The iris points upstage toward the real star.
    view=group(portrait,x=476,y=189,scale=-1,sy=1)
    blink=curve([(0,.15),(10,.13),(14,.37),(16,1),(18,1),(22,.18),
                 (37,.02),(55,0),(81,.02),(85,.15),(96,.09)])
    pan=curve([(0,0),(6,0),(9,7),(18,6),(24,2),(39,2),(42,7),
               (62,7),(71,5),(81,6),(85,1),(94,5)])
    up=curve([(0,14),(6,13),(10,5),(16,3),(19,0),(33,0),(41,1),
              (45,-3),(60,-3),(74,3),(82,5),(87,0),(96,0)])
    eye(view,"watch",ts,(0,0),94,45,-7,blink,pan,up)
    brow=pivot(skin,"thinking",(483,132),ts,
               dy=lambda t:blink(t)*4-9*bell(t,24,41,57)+3*ramp(t,72,82),
               angle=lambda t:-6*bell(t,52,65,89))
    path(brow,PROFILE_BROW,"451727")
    rest="M401 288 Q406 281 411 289 Q415 293 408 294 Q397 297 401 288Z"
    pleased=PROFILE_SMILE
    path(portrait,lambda t:between(rest,pleased,ramp(t,41,66)*(.96-.42*ramp(t,83,98))),
         "741B26",times=ts)
    edge=hair_flow(hs,follow,2,(445,107),367,13,1,14)
    p=draw_on(portrait,hs,edge)
    p(PROFILE_LOCK,"15102D")
    p("M485 114 C613 92 588 227 883 119 Q716 199 602 181 Q553 159 485 114Z","332E6F")
    p("M471 81 C539 -16 670 154 809 60 Q701 131 618 91 Q523 50 471 81Z","413281")
    p("M466 93 C580 72 662 246 872 111","493899",32,'rake',(.05,.89,.46,.11))
    hair_rim(p,"M405 128 Q438 -12 648 60 Q715 79 811 55",9,'E57069')
    p("M489 95 Q588 288 706 220 Q766 185 888 206","94608C",3,"chalk")
    p("M512 117 Q543 228 624 200 Q751 262 937 143","723B77",11,"rake")
    p("M516 22 Q594 14 688 83","C87275",3,"chalk")
    earring(portrait,ts,(582,288),1.18,26,
        lambda t:-1.8*tilt(t)+5*follow(t-7)+1.9*sine(t,49),lambda t:.98+.036*sine(t,43))
    p=draw_on(portrait,hs,edge)
    p("M290 535 C351 405 423 385 533 417 Q659 381 776 444 L872 537Z","FFEECE")
    p("M350 538 C411 438 487 363 598 375 Q701 379 757 340 Q841 313 977 348 L988 446 Q816 366 686 431 Q600 461 542 422 Q429 441 412 535Z","F84F25")
    p("M415 523 C453 407 610 359 670 380 Q579 454 523 512Z","AB3A27")
    hair_rim(p,"M398 472 Q476 362 612 378 Q731 373 787 328",12,'FFBD81')
    # The dark real head and halo pass on the camera side of the glass.
    near=group(g,'edge-of-frame')
    track(near,'translate-x',ts,lambda t:50-62*ramp(t,-7,84),.04)
    flow=hair_flow(hs,follow,1,(123,40),303,12,-1,6)
    p=draw_on(near,hs,flow)
    p("M-123 -109 Q-19 -85 112 54 Q185 161 62 275 Q-41 333 137 584 L-179 592Z","100D24")
    p("M26 10 Q196 109 51 245 Q122 149 26 10Z","292354")
    p("M31 311 Q60 413 137 515 L-61 506 L-61 417Z","2D2249")
    hair_rim(p,"M-3 -41 Q274 110 63 274 Q-38 334 121 522",10,'FF935F')
    p("M118 75 Q161 159 122 218","FC8C5D",4,"edge",(.18,.78,.29))
    p("M-45 387 Q27 195 69 232","423B889D",16,"rake")
    # Light streak stays at glass depth instead of swimming with the face.
    shear=group(g,'glass-lights')
    track(shear,'translate-x',hs,lambda t:-87*ramp(t,-34,108))
    p=draw_on(shear)
    p("M527 29 Q786 8 941 -41","FFAB7A66",18,"rake",(.02,.66,.9,.17))
    p("M590 22 L743 2","FFD8896B",6,"edge",(.1,.77,.27))
    p("M519 48 L399 422","C1DEFF10",63,"rake",(.08,.8,.13))
    p("M567 0 L496 187","FFC29012",8,"rake")
    save(r,'in-the-pane.nothing')
