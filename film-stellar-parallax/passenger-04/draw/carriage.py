"""Return to the passenger. One point of light holds the cut together.

The far sky is registered independently of the window, the reading light,
the passenger and the nearest row. While looking at the star, the camera
travels a little farther relative to the front seats than to the sill.
"""
from __future__ import annotations
from math import pi, cos, sin
from .paper import (W,H,K,fmt,group,draw_on,sheet,scene,seq,track,animate,grain,
                    linear,radial,patch,path,masked,oval,halo,ramp,curve,sine,
                    pivot,frames,clip,bell,mix,save,el)
from .lake import LAST_X,LAST_Y,SX,SY
from .traveller import seated
from .acting import hair_rim


DURATION=480
OPEN=1094
HERE=(LAST_X,LAST_Y)
WINDOW=("M321 171 Q320 115 361 94 L754 -94 Q807 -116 808 -61 "
        "L802 341 Q800 392 752 389 L352 357 Q318 355 320 316Z")
RECEDING=(
    "M168 234 Q168 203 185 190 L269 143 Q284 137 284 171 L284 322 Q284 348 267 347 "
    "L185 340 Q167 339 167 321Z",
    "M92 270 Q92 246 100 239 L138 216 Q146 211 146 234 L146 319 Q146 336 140 335 "
    "L99 331 Q91 330 92 319Z",
    "M49 282 Q49 266 54 263 L74 251 Q79 248 79 263 L79 318 Q79 330 75 330 "
    "L53 328 Q48 327 49 320Z",
    "M23 292 Q23 281 28 279 L37 273 Q40 272 40 281 L40 320 Q40 327 36 327 L24 325Z",
    "M5 300 Q5 293 8 291 L16 286 L15 325 L5 324Z",
)
# The camera remains on the far point through the cut to the hand and back.
# The field is composed on frame 56, with extra bleed on all sides.
approach=curve([(0,-.039,.00054),(65,.006,.0008),(190,.105,.00045),(239,.116),
                (408,.116),(429,.102,-.00104),(479,.008,-.00183)])


def plane(parent,name,ts,depth):
    return pivot(parent,name,HERE,ts,dx=lambda t:-6*depth*approach(t),
                 dy=lambda t:depth*(.42*sine(t,63)+.31*sine(t,117)+.12*sine(t,26)),
                 scale=lambda t:1+depth*approach(t))


def wall(g):
    patch(g,-163,-121,1209,779,linear((192,47),(364,429),"171330","24183E","362047","261943","2F1941"))
    p=draw_on(g)
    p("M-14 282 Q121 167 232 100 L468 -89 L1050 -136 L990 483 L-2 348Z",
      linear((263,-23),(351,368),"241638","1C1232","40263D","3B2251","1C1736"))
    p("M-125 386 L-35 324 L1026 388 L1016 626 L-114 569Z","181431")
    p("M-150 -100 L452 -150 Q126 112 -18 294 L-173 326Z",
      linear((11,-32),(116,289),"101431","27193F","342148","1E1838"))
    p("M810 -125 L1002 -147 L989 479 L786 399Z",
      linear((799,208),(925,210),"372452","211833","191436"))
    p("M-16 297 C41 153 241 11 420 -133","15122C",126,"velvet",(.15,.64,.79,.2))
    p("M189 166 Q460 21 700 -104","87415E",44,"rake",(.04,.82,.18))
    p("M188 194 L609 -34","B46068",17,"rake",(.15,.91,.23))
    p("M843 -104 Q837 131 827 379","623F79",38,"rake")
    p("M832 -20 Q832 190 825 366","352967",18,"chalk")
    p("M-2 295 Q181 137 397 15","75456F",13,"rake",(.04,.93,.14))
    p("M-61 301 Q144 162 617 -135","F4866473",8,"edge",(.12,.91,.11))
    p("M12 276 Q164 149 518 -71","A46482",7,"chalk")
    # Narrow bevels in the painted ribs echo the orbital arc.
    for i,(x,y,l) in enumerate([(13,282,.13),(32,268,.22),(63,241,.32),
                                (107,208,.51),(185,148,.8),(302,63,1.2),(417,-21,1.55)]):
        rib=group(g,x=x,y=y,scale=l)
        a=draw_on(rib)
        a("M-433 -119 Q-83 -284 0 0 L3 17 Q-78 -211 -434 -102Z",
          linear((-226,-114),(-93,-23),"382052","21183A","14132C"))
        a("M-387 -129 Q-116 -248 3 13","402358",16,"chalk",(.14,.85,.77,.14))
        a("M-344 -136 Q-82 -205 5 20","A2586C",4,"rake",(.22,.97,.88,.09))
        a("M-200 -139 Q-64 -103 -6 2","FE905C",2.6,"edge",(.07,.89,.03))
        a("M-119 -84 Q-52 -60 -5 10","6B4774",8,"rake",(.12,.78,.13))
    grain(g,-110,-128,1101,694,.74,'slate')
    # A succession of softly lit bevels. Lighter on the window-facing edge.
    for i,d in enumerate((*RECEDING[::-1],WINDOW)):
        w=(2,3,5,7,11,22)[i]
        p(d,"181128",w*1.94)
        p(d,"56305E",w*1.52)
        p(d,"3B2C71",w*1.25)
        p(d,"AB5D6E",w*.86)
        p(d,"E58769",w*.55)
        p(d,"FFB378",w*.35,'rake')
    p("M306 302 Q303 173 312 131 Q318 99 386 71 L739 -101",
      "B67590",29,"rake",(.03,.93,.79,.52))
    p("M316 294 L317 161 Q318 109 367 87 L730 -87","FA9B66",13,"chalk",(.34,.91,.88,.16))
    p("M309 236 Q303 190 305 154 Q306 103 352 84 L641 -61","FF855A",7,"rake",(.04,.83,.86,.02))
    p("M172 309 Q162 212 181 196 L272 145","F7A171",5,"edge",(.16,.87,.47,.03))
    p("M163 327 Q161 204 176 191 L258 140","AF657F",7,"rake",(.15,.9,.24))
    p("M530 380 L760 393 Q805 399 807 342 L814 -67","FF9268",19,"rake",(.02,.79,.91,.13))
    p("M774 385 Q808 382 809 322 L815 -35","FFAE72",7,"chalk",(.03,.93,.06))


def outdoors(parent,ts):
    # One traveling view through all the windows. A single compound mask
    # keeps the hills and shoreline continuous between the mullions.
    a=masked(parent," ".join((WINDOW,*RECEDING)))
    sc=lambda t:.773+.035*approach(t)
    far=group(a,"twenty-five-years")
    track(far,'translate-x',ts,lambda t:LAST_X-SX*sc(t),.009)
    track(far,'translate-y',ts,lambda t:LAST_Y-SY*sc(t),.009)
    for attr in ("scale-x","scale-y"):track(far,attr,ts,sc,.00003)
    seq(far,'across-water.nothing',dur=DURATION,offset=OPEN)
    seq(far,'vega-light.nothing',dur=DURATION,offset=OPEN,x=SX-85,y=SY-85)
    seq(far,'passing.nothing',dur=DURATION,offset=OPEN)
    # A trace of warm reflected light, carried by the pane.
    p=draw_on(a)
    p("M98 194 Q222 78 519 -39 L389 346 L73 352Z","91558F13")
    p("M335 98 L401 72 L332 342Z","B987A51D")
    p("M685 -21 Q650 125 611 216","837BFF17",81,"velvet",(.54,.41,.07))
    p("M389 72 L330 348","7985FA20",13,"rake",(.84,.49,.08))
    p("M790 -23 Q772 123 776 352","928BE32B",39,"rake")
    p("M381 210 L352 330","B693F123",4,"edge")
    p("M594 8 L473 48","EEB58245",7,"rake",(.12,.93,.13))
    p("M516 37 L577 17","FFB87245",3,"chalk")
    for i,(x,y,s) in enumerate(((255,296,.16),(212,299,.1),(631,238,.75),(573,263,.35))):
        reflection=group(a,x=x,y=y,scale=s,opacity=.086)
        path(reflection,"M-39 9 Q-35 -16 0 -18 Q35 -15 39 9 Q6 12 -39 9Z","F99470")
        halo(reflection,0,-4,75,"FFAC6A56",.48)
    patch(a,-114,166,433,204,linear((-12,265),(320,271),"180F2CCF","22163C86","150F251B"))


def rail(parent):
    p=draw_on(parent)
    # The window seal and a quiet wedge of brass.
    p("M704 -72 L374 90 Q320 113 321 167 L320 314 Q321 356 352 357 L747 389 Q801 396 802 339 L808 -58",
      "513B7F",7,"rake",(.35,.66,.84,.09,.66,.99,.18))
    p("M315 311 L316 158 Q319 103 374 83 L661 -56","FFA165",5,"edge",(.06,.88,.75,.05))
    p("M314 289 L315 155 Q314 110 367 84 L472 29","FFC885",5,"chalk",(.31,.72,.9,.04))
    p("M337 336 L338 165 Q337 113 372 98","4443968C",11,"rake",(.04,.82,.24))
    p("M564 382 L750 389 Q804 392 805 334 L815 -34","FFA06A",8,"chalk",(.01,.85,.93,.11))
    p("M713 388 Q776 397 792 377 Q803 362 805 328","FFD18B",6,"rake",(.15,.71,.83,.04))
    # Window table in three planes. Reflected light tapers towards the aisle.
    p("M236 345 L803 392 L983 463 L273 419Z",
      linear((441,357),(440,408),"80506B","724055","432445","211635"))
    p("M286 372 L848 420 L873 459 L244 405Z","291F4A")
    p("M276 356 L562 377 L763 405 L403 379Z","543764")
    p("M401 372 L526 374 L625 395 L324 373Z","F6814D7E")
    p("M359 361 L723 388","FAA16C",11,"chalk",(.14,.92,.86,.04))
    p("M356 369 L586 390 M377 368 L675 390","F5794C",18,"rake",(.11,.87,.43,.05))
    p("M446 368 L821 397","FFC37F",4,"rake",(.17,.91,.21))
    p("M299 378 L827 423","932F48",9,"rake")
    p("M382 380 L658 403","EF9670",4,"edge",(.21,.85,.07))
    p("M342 384 L779 419","504486",17,"rake")
    p("M605 398 L782 411","E3A8A54D",4,"chalk")
    halo(parent,483,366,82,"F9873A71",.39)


def ceiling(g):
    for i,(x,y,s) in enumerate(((5,292,.067),(9,282,.082),(13,270,.111),
                      (17,253,.155),(25,228,.208),(31,192,.292),(38,131,.446),
                      (47,27,.703))):
        a=group(g,x=x,y=y,scale=s,angle=-2.2)
        p=draw_on(a)
        p("M-104 -12 Q-82 -102 -3 -102 Q103 -98 103 -14 Q41 39 -104 -12Z",
          linear((-5,-90),(-5,3),"21153D","591F39","E86938"))
        p("M-104 -5 Q-96 -52 -43 -69 Q55 -104 98 -12 Q102 -1 95 1 Q-1 16 -104 -5Z",
          radial((-32,15),118,"FFE4AA","FFBA65","FF8340"))
        p("M-109 -8 Q11 3 98 -8","FFF0B1",9,"chalk",(.18,.9,.87,.05))
        p("M-92 -19 Q-14 -85 71 -57","FFF3B9",19,"rake",(.12,.8,.14))
        p("M-108 -6 Q-95 -85 4 -83 Q79 -81 107 -13","FFA25D",6,"chalk")
        halo(a,0,-16,208,"FF973D7D",.43)
        halo(a,-21,-17,95,"FFCA657D",.39)

def seat(g,x,y,size,angle,light=1,kind=1):
    a=group(g,x=x,y=y,scale=size,angle=angle)
    edge=("M-13 284 L3 72 C6 13 28 -2 92 -1 L220 1 "
          "Q267 2 280 59 L307 198 L306 284 L-13 284Z")
    b=masked(a,edge)
    p=draw_on(b)
    p(edge,linear((3,-20),(276,122),"553D80","352866","251D50","171536"))
    p("M-12 216 L-12 -39 L127 -29 L131 2 Q39 1 32 56 L12 235Z",
      linear((12,12),(29,155),"994D61","4D2B60","271E4B"))
    p("M-4 154 Q16 22 61 12 Q17 11 0 17Z","5F457F")
    p("M226 3 Q282 44 263 198 L305 217 L263 2Z","171333AC")
    p("M87 6 C43 12 36 39 32 76 L22 218 L80 21Z","704E8D50")
    p("M43 35 Q104 2 262 26 Q263 -22 209 -24 L63 -24Z","583B80")
    p("M14 160 Q17 74 40 28 Q73 -4 192 5","A2698956",17,"rake",(.04,.86,.59,.04))
    p("M30 103 Q51 30 104 1","855086",11,"rake",(.01,.66,.12))
    p("M45 20 Q89 -4 251 8","BD6B836E",18,"chalk",(.13,.66,.92,.04))
    p("M21 111 Q15 25 69 12 L175 3","EB875F",4.2,"edge",(.16,.7,.11))
    if kind:
        for i in range(21):
            u=54+i%7*31+i//7*8+kind
            v=31+22*(i%2)+i//7*47
            p(f"M{u} {v} L{u+3} {v+11}",'AF65783D',2.7,'chalk')
    grain(b,-24,-17,353,316,.67,'slate')
    if light<1:patch(b,-30,-29,359,331,'141334',1-light)
    p=draw_on(a)
    if light>.4:
        p("M4 72 C4 13 27 0 91 -1 L216 1 Q267 2 279 56","FB986F",5,'rake',(.06,.72,.89,.54,.03),light)
        p("M8 47 Q21 5 66 3 L199 0","FFBF7E",2.5,'edge',(.07,.92,.11),light)
    p("M7 168 Q12 13 51 9 Q87 -5 201 3","855090",3.8,"rake",(.1,.73,.93,.17),.64)
    return a


def distance(g):
    p=draw_on(g)
    p("M-46 318 L54 321 L362 510 L-121 512Z","12112B")
    p("M-27 335 L40 335 L194 493 L-42 500Z",linear((9,342),(94,507),"231330","392A51","1E1432"))
    for i in range(7):
        v=334+4.7*1.71**i
        s=(v-322)/168
        p(f"M-65 {v:.1f} L{28+169*s:.1f} {v:.1f}","C4655C67",max(1,6*s),"chalk")
    for i,(x,y,size) in enumerate(((-12,301,.165),(3,302,.218),(23,305,.285),
                                   (45,308,.34),(70,311,.399),(106,314,.493),(154,318,.591))):
        seat(g,x,y,size,1.2,.21+.085*i,kind=0)
    # The shadow beneath the seats recedes into the vestibule.
    p("M-36 310 L-2 367 Q43 397 93 443 L155 507 L53 532 L-125 343Z","120E25")
    p("M-52 391 L-7 370 L107 454 L44 464 L-36 456Z","1F1431")
    p("M-13 359 L131 477","121027",33,"velvet",(.02,.83,.58))
    p("M-26 368 L8 370 M-18 392 L28 393 M-16 426 L54 424","64405C",4,"rake")
    # A small gap of darkness between the rows.
    p("M-55 386 Q-11 369 -4 320 L-28 310 L-96 319Z","120D23")


def reading_lamp(g,x,y,s=1):
    stand=group(g,'reading-light',x=x,y=y,scale=s)
    p=draw_on(stand)
    oval(stand,10,71,68,5.4,"4E254A91",5)
    halo(stand,1,64,38,'FF912E78',.67)
    oval(stand,0,70,28,4.3,"622A3B",4)
    oval(stand,0,68,25,3.2,"FF9958",4)
    p("M-20 67 Q-9 66 -6 62 L-3 4 L4 3 L6 63 L18 68Z",
      linear((-7,1),(7,1),"AC4939","FFD08C","F09843","8E373D"))
    p("M-3 64 L-2 17","FFE999",1.7,"edge")
    p("M3 48 L4 6","C74C2F",4,"rake")
    p("M-17 69 L11 71","FFDA91",2,"rake")
    halo(stand,0,2,102,"FF682F6C",.64)
    d="M-42 12 C-42 -12 -24 -32 -1 -32 Q38 -31 42 12 Q0 17 -42 12Z"
    a=masked(stand,d)
    p=draw_on(a)
    p(d,radial((-8,19),55,"FFF2BB","FFC667","FF8840"))
    p("M-36 12 Q-33 -24 -7 -33 L-52 -16Z","FFA03E")
    p("M-26 9 Q-24 -29 0 -30 Q-18 -25 -26 9Z","FFB456")
    p("M17 -34 L29 17 L23 17Z","EE744C7E")
    p("M-29 -18 Q11 -50 36 -9","FFBB64",12,"rake")
    p("M-39 10 Q-35 -25 -2 -30","FFB882",6,"chalk")
    grain(a,-51,-42,105,64,.69,'starch')
    p=draw_on(stand)
    p("M-41 11 Q-3 8 42 11 Q31 18 -3 16 Q-30 16 -41 11Z","FFEDB3")
    p("M-44 13 Q0 9 44 13","FFF8C4",3,"chalk")
    p("M-43 12 Q-39 -27 -5 -31","FFE393",3,"rake")
    halo(stand,-8,7,50,"FFCF6A83",.32)


def tea(g,x,y,ts):
    table=group(g,'on-the-sill',x=x,y=y)
    oval(table,-5,0,27,2.2,"60204287",4)
    p=draw_on(table)
    p("M-10 -15 Q-24 -19 -20 -10 Q-19 -5 -11 -5","F5AA72",2.8)
    p("M-14 -20 L-11 -1 Q-5 1 9 0 L13 -19Z",
      linear((-15,-8),(15,-6),"DF7451","FFA269","FFE7AB"))
    p("M-14 -18 Q1 -16 12 -18 Q2 -23 -14 -18Z","914238")
    p("M-10 -17 Q-2 -16 13 -18","FFE7B3",1.7)
    p("M-9 -13 L-8 -3","D96849",4.7,"chalk")
    p("M7 -17 L4 -4","FFF7BF",3.7,"rake")
    p("M-16 0 L8 1","FFE69D",2.4,"rake")
    for i in (0,1):
        def curl(t,u,v):
            k=ramp(v,-18,-72)
            return u+k*(6*sine(t+.46*v,65,43*i)+4*sine(t+.8*v,119,21*i)), v-3*k*sine(t,84,10*i)
        a=group(table)
        track(a,"opacity",ts,lambda t:.16+.095*sine(t,68,27*i),.013)
        p=draw_on(a,ts,curl,tol=.34)
        p(("M3 -20 C0 -31 -9 -34 -4 -44 Q3 -57 -9 -68",
           "M-5 -20 C-10 -34 -4 -42 -1 -53 Q-1 -65 -12 -74")[i],
          "FFCCAD",5.2,"velvet",(.05,.73,.52,.02))


def passenger(g,ts):
    # Linger on the stillness of the face, not the mechanism of the experiment.
    look=curve([(0,3.6),(27,2.1),(51,-3.9),(67,-3.4),(112,-2.7),(136,-4.7),
                (176,-5.7),(201,-4.8),(228,-2),(241,-3.2),(407,-3.3),
                (422,.5),(432,1.1),(453,-4.8),(469,-5),(479,-4.7)])
    swing=curve([(0,-5),(12,2),(27,-1),(47,5),(61,-2),(77,.6),(125,.3),(138,-2),
                 (152,.9),(173,-.5),(195,1),(220,-2),(231,2.6),(242,-1),(407,-5),
                 (414,3.7),(425,-2.5),(435,1.3),(449,5),(463,-1.8),(474,1.1),(479,.8)])
    drive=lambda t:(.76*bell(t,2,31,56)-.66*bell(t,34,56,79)+.56*bell(t,113,135,164)
                    -.61*bell(t,155,178,214)+.65*bell(t,195,219,239)
                    -.91*bell(t,396,414,435)+.79*bell(t,428,451,478))
    breath=lambda t:2.74*sine(t,104,27)+1.19*sine(t,73)+9*bell(t,405,436,465)
    a=group(g,'last-seat',x=293,y=257,scale=.296)
    seated(a,ts,look=look,drive=drive,swing=swing,breath=breath,
           offset=-19,amplitude=16.4,wide=True,extend=lambda t:.37*bell(t,380,405,439))
    # A little of the fabric hangs in the aisle, catching the passing light.
    def curl(t,x,y):
        u=ramp(x,313,117)
        return x+2.6*u*drive(t-6),y+(1-u)*breath(t)*.23+u*(2.2*sine(t,84,.21*x)+1.9*drive(t-5))
    drape=("M351 349 Q333 332 289 352 C234 382 196 334 150 360 "
           "Q125 373 117 405 C148 345 227 405 296 367 Q330 346 351 349Z")
    p=draw_on(g,ts,curl,tol=.26)
    p(drape,linear((219,354),(223,393),"FF7D2E","EE4B1C","A21F26"))
    p("M120 396 C146 348 179 364 239 371 Q133 330 120 396Z","EC4E24")
    p("M197 363 C256 381 277 366 329 349","FFBD6F",5,"rake",(.07,.79,.14))
    p("M130 381 Q153 338 221 360","FF952D",4.2,"chalk",(.19,.92,.08))
    grain(masked(g,drape,times=ts,warp=curl,tol=.24),85,310,273,139,.75)


def make():
    r,g=sheet()
    ts=frames(DURATION,3)
    middle=plane(g,'oak-and-velvet',ts,1)
    wall(middle)
    outdoors(middle,ts)
    rail(middle)
    ceiling(middle)
    distance(middle)
    tea(middle,427,371,ts)
    reading_lamp(middle,480,306,.989)
    near=plane(g,'the-passenger',ts,1.12)
    passenger(near,ts)
    seats=plane(g,'between-rows',ts,1.28)
    seat(seats,116,369,.98,-.1,.98)
    seat(seats,371,388,.991,1.2,.67)
    front=plane(g,'another-row',ts,1.58)
    seat(front,570,403,1.32,2.25,.61)
    seat(front,770,391,1.46,2.04,.57)
    save(r,'this-window.nothing')


if __name__=='__main__':make()
