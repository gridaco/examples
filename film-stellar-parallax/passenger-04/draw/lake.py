"""Train-side moving panorama and the optical axis used by every shot."""
from math import sin, cos, pi
import random
from .paper import (K, W, H, mix, curve, smooth, sine, frames, ramp, bell, scene, sheet,
                    path, patch, oval, draw_on, linear, radial, grain, halo, dry, pivot,
                    group, el, seq, track, animate, save, masked)

# In the traveling painting. All camera motion is expressed as the screen
# position of this one point and the size of the world around it.
SX,SY=780,252


def distant_sky(g):
    rng=random.Random(68)
    patch(g,0,0,1540,850,linear((650,-92),(830,520),
          "090C27",(0.31,"0E174E"),(0.64,"16296C"),(.83,"233DA0"),"54458B"))
    patch(g,0,0,1540,560,radial((499,458),533,"4942A25B","18337000"))
    p=draw_on(g)
    p("M62 410 Q382 106 758 80","222A875B",201,"velvet",(.16,.95,.83,.12))
    p("M418 517 Q896 197 1220 78","432C9D4E",128,"rake",(.15,.86,.5,.2))
    p("M720 460 Q1088 310 1241 184","344F9C63",77,"velvet")
    p("M605 457 C826 441 1116 244 1220 238","423F9C5A",19,"rake",(.07,.92,.37,.02))
    grain(g,0,0,1540,659,.49,'slate')
    for i in range(270):
        x,y=rng.uniform(90,1370),rng.uniform(0,432)
        if (x-SX)**2+(y-SY)**2<100**2:continue
        r=rng.uniform(.19,.66)
        oval(g,x,y,r,r*1.19,rng.choice(['ABC6FF','98A1F3','FFE1BA']),opacity=rng.uniform(.25,.74))
    for i,(x,y,r) in enumerate([(562,151,.9),(709,190,.81),(922,144,.92),
                                (870,298,.82),(1038,210,1.1),(417,272,1)]):
        a=group(g,f'distant-{i}',x,y)
        animate(a,'opacity',[(0,.63),(19+i*6,.83),(35+i*8,.69),(79,.63)],loop=85)
        oval(a,0,0,r*.8,r,"F3F1FF")
        halo(a,0,0,5,'7BBDFF5C',.56)


def peaks(parent,d,base,lights,strokes):
    ridge=masked(parent,d)
    patch(ridge,0,320,2480,220,linear((540,357),(540,522),*base))
    p=draw_on(ridge)
    for i,(paint,mark,width) in enumerate(strokes):
        p(mark,lights[paint],width,'rake' if i%2 else 'chalk',(.28,.85,.77,.21))
    grain(ridge,0,259,2330,350,.28,'slate')
    p=draw_on(parent)
    p(d,lights[0],4,'rake',(.17,.64,.32,.68,.08),.46)


def hills(g):
    far=group(g,'the-pass')
    animate(far,'translate-x',[(0,0),(1980,-322)])
    peaks(far,"M0 441 Q240 421 350 435 C526 457 631 340 771 376 "
          "C862 398 906 439 1021 411 C1143 385 1211 348 1280 375 "
          "Q1503 461 1685 386 L1974 322 L1990 529 L0 529Z",
          ("363E8D","172D6A","1E2360"),("847DC882","5556A590","273983D3"),
          [(0,"M423 447 C602 411 650 338 776 384",17),
           (1,"M602 415 Q692 350 782 387",26),
           (1,"M538 423 Q694 345 738 395",15),
           (2,"M469 465 Q752 349 949 464",48),
           (1,"M818 384 Q914 425 1023 420",13),
           (0,"M1012 427 Q1191 347 1282 379",12),
           (1,"M1298 386 Q1452 451 1629 399",28),
           (2,"M995 475 Q1359 358 1470 457",58)])
    mid=group(g,'blue-fold')
    animate(mid,'translate-x',[(0,0),(1980,-630)])
    peaks(mid,"M0 421 Q181 383 382 419"
          " C470 437 484 383 585 399 C724 422 706 465 856 420 Q977 377 1100 395 "
          "Q1211 411 1278 439 Q1328 452 1411 418 C1590 357 1678 439 1755 432 "
          "Q1894 425 2224 379 L2270 525 L0 525Z",
          ("253074","10194C","0F1643"),("5456A48F","4B4093A1","263275EF"),
          [(0,"M300 422 Q439 449 534 398",16),
           (2,"M443 408 Q520 387 662 422",18),
           (1,"M599 406 Q710 470 855 421",13),
           (0,"M756 476 Q1001 356 1114 404",20),
           (2,"M809 473 Q986 356 1230 443",61),
           (1,"M1120 416 Q1262 441 1341 460",23),
           (2,"M1109 444 Q1308 460 1481 418",30),
           (0,"M1311 450 Q1544 343 1668 425",19),
           (2,"M1334 470 Q1472 373 1804 457",24)])
    p=draw_on(mid)
    p("M0 452 Q193 426 332 474 Q646 414 767 460 Q1031 376 1266 454 C1357 488 1731 347 1968 464 L2130 472 L2122 522 L0 522Z","0A133CB5")
    p("M743 477 Q1132 395 1298 466","373F8953",15,"rake")
    p("M579 470 Q819 464 995 459","544C9A44",14,"velvet")
    p("M0 478 Q285 467 536 481 Q704 453 815 478 Q956 452 1128 474 Q1220 482 1398 460 L2047 456 L2100 515 L0 519Z","0A1231")


def water(g):
    # Longer, brighter scratches nearby. Texture moves at the lake's rate.
    patch(g,0,483,1540,374,linear((833,478),(796,749),"273976","142665","141643","0C1031"))
    lake=group(g,'ink-on-water')
    animate(lake,'translate-x',[(0,0),(1980,-681)])
    rng=random.Random(744)
    p=draw_on(lake)
    p("M0 485 Q740 483 1289 485 L2150 485","A0A7E474",2,"edge")
    for i in range(227):
        x=rng.uniform(130,1985);y=485+rng.random()**1.62*163
        width=rng.uniform(6,35)*(1+(y-486)*.018)
        p(f'M{x:.2f} {y:.2f} L{x+width:.2f} {y+rng.uniform(-.5,1):.2f}',
          rng.choice(["95A8FF61","3C55AF8C","56429286","080D33A4"]),
          rng.uniform(.52,1.98), "chalk" if i%2 else "edge",(.07,.86,.16))
    p("M0 611 Q755 524 1504 536","4C4BA150",38,"rake",(.05,.55,.78,.24))
    grain(lake,0,480,2295,439,.34,'slate')


def landing(g,x,level,weight,seed,tower=False):
    rng=random.Random(seed)
    town=group(g,x=x,y=level,scale=weight)
    p=draw_on(town)
    p("M-72 1 Q-37 -5 -13 -5 L6 -7 Q62 -1 84 2Z","0D102C")
    for u in range(7):
        if u in (2,4) and rng.random()<.56: continue
        a=-52+u*16+rng.randint(-3,3)
        h=rng.randint(4,9)
        if tower and u==3:
            p(f'M{a} 0 L{a} -23 L{a+4} -39 L{a+9} -23 L{a+11} 0Z',"100E26")
            h=19
        else:
            p(f'M{a} 0 L{a} {-h} L{a+4} {-h-3} L{a+11} {-h} L{a+12} 0Z',"100E26")
        for j in range(rng.choice([1,2,3])):
            c=rng.choice(['FFBC7D','FF9964','FFD689','E58C56'])
            patch(town,a+1+j*3,-h+1,rng.uniform(1.,2.1),rng.uniform(1.,3.4),c)
            if j==0:
                halo(town,a+2,-h+2,9,c+'81',.6)
    glow=group(town)
    halo(glow,0,19,48,'FF985921',.18)
    for i in range(3):
        sh=group(town)
        animate(sh,"opacity",[(0,.48),(6+i*2,.77),(20,.44),(36+i*2,.73),(50,.48)],loop=56)
        a=draw_on(sh)
        for j in range(15):
            y=4+i+rng.random()**2*88
            w=(4+y*.06)*rng.uniform(.58,2.7)
            x0=rng.choice([-49,-17,0,0,0,28,43])+rng.uniform(-4,6)
            a(f'M{x0:.1f} {y:.2f} L{x0+w:.2f} {y+rng.uniform(-1,1):.2f}',
              rng.choice(["EF8A64","FFCB91","FFA84F"]),rng.uniform(.77,2.1),"edge",(.31,1,.66),min(1,1.3*(1-y/110)))


def landscape():
    r=scene(1540,850)
    distant_sky(group(r,'indigo'))
    # Cloud fragments are directional strokes, leaving a long clean corridor.
    mist=group(r,'cloudbanks')
    animate(mist,'translate-x',[(0,0),(1980,-94)])
    p=draw_on(mist)
    p("M188 259 Q353 244 461 283 Q533 299 594 287","7373CA90",20,"rake",(.17,.81,.88,.34,.04))
    p("M221 256 Q393 235 480 282","F2A88831",7,"rake")
    p("M898 327 Q1057 318 1222 247","525CB288",29,'rake',(.11,.68,.93,.07))
    p("M1056 310 Q1159 292 1268 233","E9A6B923",12,'chalk')
    hills(r)
    water(r)
    town=group(r,'shore')
    animate(town,'translate-x',[(0,0),(1980,-979)])
    for i,x in enumerate([122,358,540,753,829,1047,1257,1413,1589,1644,1772,2016,2210,2447]):
        landing(town,x,483,[.4,.73,.56,.89,.43,.71,.96][i%7],i*6+28,tower=i in (1,5,8,11))
    save(r,'across-water.nothing')

def light(distant=False):
    """Four points on a faintly unstable halo. Centre is pinned on every key."""
    half=72 if distant else 85
    r=scene(half*2,half*2)
    g=group(r,x=half,y=half,scale=1.442 if distant else 1)
    glow=group(g,'bloom')
    animate(glow,'opacity',[(0,.82),(12,.96),(20,.87),(31,.75),(52,.94),(78,.82)],loop=48)
    # The largest translucent mark must fit inside the nested scene.
    # The distant instance has a tighter crop (144 px) and a larger core.
    radius=48 if distant else 60
    patch(glow,-radius,-radius,2*radius,2*radius,
          "../tips/starlight.png" if distant else "tips/starlight.png",.87)
    p=draw_on(glow)
    p("M-33 10 Q-4 -1 32 -11","BAD9FF55",36,"velvet",(.01,.85,1,.47,.01))
    p("M-3 32 Q1 0 2 -34","98B8FFA3",8,"rake",(.02,1,.01))
    p("M-31 1 Q-6 3 33 -2","D6ECFF60",4,"rake",(.05,1,.01))
    if distant:
        p("M-38 7 Q-6 -19 18 -27","899FFD61",19,"rake",(.03,.85,.14))
        p("M-24 26 Q12 13 26 -29","939BFF48",21,"velvet",(.08,.94,.14))
        p("M-23 -21 Q-5 10 31 17","ADB8FB43",23,"rake",(.04,.92,.11))
    # Light flicks on twos and threes. The solid centre is never animated.
    for i in range(3):
        a=group(g,angle=2.1*i-3)
        keys=[(j,(.33,.7,.16,.47)[(j//2+i*5)%4],"hold") for j in (0,2,5,7,10,12,15,18,21,23,26,28,30,33,36)]
        animate(a,'opacity',keys,loop=87)
        p=draw_on(a)
        p("M-1 -24 Q-1 -8 0 0 Q1 8 1 24","FFF4DB",3.6,"rake",(.14,.47,.97,.66,.05))
        p("M-20 0 Q-3 1 23 -1","FFF8E0",4.1,"chalk",(.07,.65,1,.5,.07))
    core=group(g,'heart',angle=4)
    track(core,'scale-y',range(0,116,4),lambda i:1+.05*sine(i,54)+.035*sine(i,20))
    path(core,'M0 -21 C2 -4 3 -2 17 0 C3 2 2 2 0 20 C-2 3 -2 2 -17 0 C-3 -2 -2 -3 0 -21Z','FFF5DC')
    oval(core,0,0,3.7,3.6,"FFFFFF")
    if distant:
        for brush in r.iter('brush'):
            brush.set("href","../"+brush.get("href"))
        save(r,'art/vega.nothing')
    else:
        save(r,'vega-light.nothing')


def cypress(g,x,y,h,seed):
    a=group(g,x=x,y=y,scale=h/120)
    p=draw_on(a)
    slant=seed%5-2
    p("M-3 10 L-1 -107 L2 -77 L3 8Z","080C23")
    c=group(a,angle=slant*1.33)
    p=draw_on(c)
    p("M-1 -120 Q0 -103 4 -88 L3 -85 Q10 -62 7 -47 L8 -43 Q6 -20 0 -7 Q-9 -25 -8 -43 L-9 -40 Q-10 -55 -6 -76 L-8 -73 Q-3 -91 -1 -120Z",
      linear((-9,-80),(6,-85),"131235","070C24","090E2C"))
    p("M-2 -113 Q-5 -79 -6 -54 Q-7 -37 -1 -18","30326C",5.4,"rake",(.15,.78,.98,.07))
    p("M-1 -83 Q4 -40 -2 -21","171C42",8,"chalk")
    p("M3 -95 Q5 -67 6 -49","474279",2,"chalk",(.1,.88,.21))
    p("M-2 -98 Q-6 -68 -9 -56 M-5 -57 Q-6 -39 -1 -24","1E285C",4,"rake",(.03,.88,.64,.07))
    p("M1 -108 Q4 -69 7 -47 M2 -71 Q6 -54 8 -38","101332",6,"chalk",(.05,.8,.89,.16))
    p("M-1 -74 L-3 -41 L-2 -25","070D23",3.3,"edge",(.09,.76,.04))


def foreground():
    r=scene(1540,850)
    rng=random.Random(66)
    # Alternating clear water and clumps of trees on the near bank.
    for k,begin in enumerate([0,485,970,1455]):
        a=group(r,'bank-'+str(k))
        animate(a,"translate-x",[(0,begin*8.4),(1980,(begin-1980)*8.4)])
        for i,x in enumerate((993,1986,2875,4000)):
            x=x+55*(k%2)
            b=group(a,x=x,y=613+rng.randint(-21,21))
            for j in range((3,2,1,4)[i]):
                cypress(b,30*j+rng.randint(-16,6),2,rng.uniform(101,182),k*4+j)
            p=draw_on(b)
            p("M-289 28 Q-132 6 -63 1 Q13 -6 62 -5 Q134 -4 285 28 L352 158 L-325 157Z","090C24")
            p("M-251 22 Q-83 -18 193 8","292C6077",12,"rake",(.08,1,.51,.09))
    # At this speed a nearby pole reads as a passing transparent streak.
    for i,f in enumerate([29,91,174,218,294,357,424,510,598,696,803,899,991,1070,1176,
                           1245,1370,1435,1518,1610,1697,1788,1864,1930]):
        a=group(r,'pole-'+str(i),y=0,opacity=.52)
        animate(a,"translate-x",[(0,1840,"hold"),(f,1840),(f+10,-270)])
        patch(a,-112,0,212,850,linear((-112,0),(100,0),
              "090B2200",(.27,"090B2234"),(.58,"090B2285"),(.72,"090B228D"),"090B2200"))
        patch(a,24,0,22,850,linear((24,0),(46,0),"25254200","3536785C","24234100"))
    save(r,'passing.nothing')


# In the observation shot a 1500 pixel lens sees 6 cm at 30 cm as 300 px.
# Closer to the eye the apparent shift grows to exactly 450 px.
X0,Y0=1110/K,350/K
LAST_X,LAST_Y=1308/K,337/K
LAST=3592
END=3760


def eye_change(f):
    return (ramp(f,120,132)-ramp(f,187,199)+ramp(f,643,659)-ramp(f,715,731)
            +ramp(f,859,873)-ramp(f,914,930))


def push(f):
    return ramp(f,29,92) if f<206 else ramp(f,402,464)


def axis(f):
    q=push(f)
    a=1-q
    if 206<=f<306:
        # Wider parallax in the window. The lamp travels with the glass.
        return 331-29*ramp(f,206,305),121-16*ramp(f,206,305),.993
    if f>=LAST:
        return LAST_X,LAST_Y,1.02
    if 392<=f<936:return X0+95*a,Y0-28*a,.92+.104*a
    return X0+158*a,Y0-53*a,.92+.08*a


def pane(parent,ts,start,shade=1):
    # Preserve sky registration when changing eyes. Shift just the window rim.
    def position(f):
        if f>=LAST:return (-64,0,1.07,0)
        if 206<=f<306:return (-81-48*ramp(f,206,305),-83,1.255,0)
        u=1-push(f)
        if start==392:return (-60+184*u-54*eye_change(f),-12-41*u,1+.09*u,-1.0*u)
        return (-60+360*u-54*eye_change(f),-12+9*u,1+.051*u,-1.35*u)
    g=group(parent,"carriage-glass")
    for i,name in enumerate(['translate-x','translate-y','scale-x','scale-y','rotate']):
        j=[0,1,2,2,3][i]
        track(g,name,ts,lambda t:position(t+start)[j],.01 if j>1 else .08)
    # Wall on the aisle side. It sweeps left as we move past the shoulder.
    patch(g,-460,-175,466,946,linear((-355,231),(0,112),"181025","2D1933","381A31"))
    patch(g,-460,-338,1660,340,linear((129,-115),(133,20),"15152B","351935"))
    grain(g,-456,-31,459,632,.42)
    halo(g,-117,28,172,"F7844C6D",.7)
    a=draw_on(g)
    a("M-212 18 L-40 6 Q-24 10 -21 52 L-31 475","8B5261",19,"rake")
    a("M-17 423 L-13 22","E3847140",8,"chalk",(.04,.75,.85,.17))
    seq(g,'rim.nothing',dur=ts[-1]+1,offset=start)
    light=group(parent,'faint-carriage-lights',opacity=.64)
    track(light,'translate-x',ts,lambda t:position(t+start)[0]*.45,.1)
    track(light,'translate-y',ts,lambda t:position(t+start)[1]*.82,.1)
    p=draw_on(light)
    p("M60 35 Q179 4 331 20","FF7A3759",41,"velvet")
    p("M105 32 L261 19","FFB770A3",8,"chalk",(.04,.94,.61,.07))
    p("M272 17 L285 17","FFCF8DA1",5,"chalk")
    p("M735 26 Q783 18 963 16","FFB77061",22,"rake",(.16,1,.44,.06))
    p("M793 34 L685 431","9C99FF1D",93,"velvet",(.87,.5,.14))
    p("M821 41 L758 273","AFBDEE17",3,"chalk")


def rim():
    r=scene(1260,680)
    # Glazing, lacquered wood and the short flat of warm light on the bottom edge.
    p=draw_on(r)
    p("M-6 -13 L1162 -13 L1162 45 Q148 4 79 46 Q38 69 41 137 L36 377 "
      "Q38 443 95 446 Q691 452 1229 416 L1252 677 L-5 677Z",
      linear((45,-20),(127,519),"281633","693449","231531","502539","241635"))
    p("M961 402 L961 128 Q964 50 904 28 L840 -18 L1168 -19 L1191 517 L915 500 Q960 462 961 402Z","19132E")
    for d,w,c in [
        ("M13 388 L15 131 Q12 44 65 26 Q111 10 635 22",52,"98566CAA"),
        ("M34 428 Q42 153 48 93 Q55 40 98 36 C258 11 611 29 862 31",14,"5A479B"),
        ("M31 393 L39 134 Q40 44 97 40 Q151 29 421 25",8,"AF687F"),
        ("M27 289 L27 99 Q30 47 77 27 Q134 7 232 18",17,"FFAB7C"),
        ("M21 419 Q26 201 30 105 Q31 30 116 21 L267 16",8,"FFC590"),
        ("M850 22 Q962 20 960 127 L954 347",18,"E6987E"),
        ("M866 24 Q961 24 957 152 L953 358",6,"FFC38A"),
        ("M37 377 Q43 439 87 449 Q493 456 990 425",17,"E57957"),
        ("M26 376 Q31 443 80 450 Q649 452 977 435",12,"F9B878"),
        ("M130 468 Q599 454 961 445",19,"C06A6C"),
        ("M523 448 Q768 439 943 432",4,"FFD89D")]:
        p(d,c,w,"chalk",(.21,.9,.91,.69,.11))
    p("M46 374 L50 103 Q58 50 97 44 Q362 23 691 31","3C429695",8,"rake")
    p("M108 457 L948 435","FFB075AE",9,"rake",(.12,.65,1,.89,.24))
    p("M47 470 L972 446 L1175 625 L97 595Z","1E1C3C")
    save(r,"rim.nothing")


def vista(parent,ts,start,offset,near=True,fade=None,foreground_shift=True):
    """One pin through the stylised sky and the star. No star texture on the hand."""
    world=group(parent,'along-the-shore')
    angles=lambda t:axis(t+start)
    sc=lambda t:angles(t)[2]
    track(world,'translate-x',ts,lambda t:angles(t)[0]-SX*sc(t),.025)
    track(world,'translate-y',ts,lambda t:angles(t)[1]-SY*sc(t),.025)
    for name in ('scale-x','scale-y'):
        track(world,name,ts,sc,.00008)
    seq(world,'across-water.nothing',dur=ts[-1]+1,offset=offset)
    v=group(world,'fixed-reference')
    seq(v,'vega-light.nothing',dur=ts[-1]+1,offset=offset,x=SX-85,y=SY-85)
    if fade is not None:
        track(v,'opacity',ts,fade,.001)
    if near:
        passage=group(world,'trackside')
        if foreground_shift:
            track(passage,'translate-x',ts,lambda t:-5*eye_change(t+start),.1)
        seq(passage,'passing.nothing',dur=ts[-1]+1,offset=offset)


def outside(name,start,end,offset):
    r,g=sheet()
    ts=frames(end-start)
    vista(g,ts,start,offset)
    pane(g,ts,start)
    save(r,name+'.nothing')


def make():
    landscape()
    light()
    foreground()
    rim()
    outside('dusk',0,206,0)
    outside('reflections',206,306,206)
    outside('observations',392,936,392)
    outside('over-water',3592,3760,1334)


if __name__=='__main__':make()
