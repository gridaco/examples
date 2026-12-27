"""The cup on the sill. The final three seconds inside the carriage.

The handle and the lamp are on the same sides as in the wide. A passing
wave, the rim of the cup, the reflected passenger and the distant star
live at different depths. All are drawn as curves at the exposure time.
"""
from math import cos, sin, hypot, exp, degrees, atan2
from functools import lru_cache
from random import Random
from .paper import (sheet, save, draw_on, masked, patch, oval, halo, linear, radial,
                    grain, seq, pivot, group, frames, track, sine, ramp, bell, curve)
from .acting import (hair_rim, eye, PROFILE, PROFILE_LOCK, PROFILE_BROW, PROFILE_SMILE)
from .lake import LAST_X, LAST_Y

LENGTH=72
HERE=(LAST_X,LAST_Y)
# Room for the loop right through the move. The reflected point stays fixed
# on the optical axis despite the change of framing and the camera push.
OFFSET=30
IMAGE=(LAST_X-OFFSET,LAST_Y)
RIM=("M158 186 C158 99 285 34 441 34 C602 34 719 106 719 187 "
     "C719 280 596 351 436 351 C286 351 158 280 158 186Z")
BOWL=("M174 183 C174 103 298 45 440 45 C589 45 703 106 703 183 "
      "C703 265 582 328 437 328 C287 328 174 259 174 183Z")
SURFACE=("M182 207 C182 132 302 81 439 81 C580 81 695 136 695 208 "
         "C695 278 586 337 438 337 C295 337 182 276 182 207Z")


def oak(g):
    """Warm pool from the brass base, cobalt falloff toward the seat."""
    patch(g,-150,-170,1156,892,linear((180,383),(734,-40),
          "1C1532",(.35,"492040"),(.72,"A74742"),"FB9142"))
    p=draw_on(g)
    p("M-145 -104 L896 -86 L957 41 L-138 -63Z","261430")
    p("M-115 -150 L996 3 L961 51 L-121 -60Z","693E54")
    p("M-65 -92 L998 32","FD9F68",24,"rake",(.04,.73,.86,.2))
    p("M-117 -63 L987 53","FFB071",7,"chalk",(.12,.82,.83,.04))
    p("M-122 -51 Q76 -32 411 5 L-104 98Z","352247")
    p("M-63 109 L744 206 L-157 161Z","87374E")
    p("M31 4 L642 71 M279 60 L927 116","E57F62",17,"rake",(.08,.6,.87,.07))
    p("M-51 384 L892 507 L923 673 L-188 537Z","211230")
    p("M-48 376 L237 410 M82 418 L910 520","692948",37,"velvet")
    p("M-71 412 L415 475","FC7853",6,"edge",(.01,.75,.02),.56)
    p("M416 389 L986 446 M522 440 L1019 490","FF7952",24,"rake",(.03,.88,.08))
    p("M362 301 L1022 369 M525 356 L969 423","4F1F43",32,"rake",(.02,.61,.97,.12))
    p("M645 325 Q785 343 993 376","DC5545",6,"chalk",(.05,.87,.14))
    # The lamp is only glimpsed, just as the handle is in the wide.
    halo(g,852,31,350,"FFAE4E91")
    oval(g,880,-34,220,132,"6223436D",6)
    oval(g,880,-48,213,128,"752C42",6)
    oval(g,880,-53,213,128,linear((-200,0),(106,105),"B3523A","FFBA61","E5732D"),6)
    p("M671 -8 C728 83 878 96 972 73","FFE8A0",14,"rake",(.05,1,.78,.08))
    p("M683 -19 C734 42 851 73 974 53","FF9032",17,"velvet")
    p("M710 -6 Q767 52 929 56","FFD964",5,"chalk")
    p("M648 78 L956 111 L853 181 L616 240Z","FFA44842")
    p("M685 99 L932 133 M711 156 L916 185","FFBE63",23,"rake",(.27,.87,.09))
    p("M700 166 L928 197","FFDB89",6,"edge",(.02,.93,.03))
    p("M575 266 L915 307 L848 336 L545 318Z","F0764AA8")
    # Only the edge of the lamp pool reaches the lens.
    patch(g,-130,-85,1161,693,radial((852,25),432,"34173416",(.27,"15133892"),
          (.66,"191849C3"),"101133BF"))
    grain(g,-137,-82,1157,682,.78,'slate')
    grain(g,-130,-80,1141,681,.46)
    # The cast shadow runs diagonally back under the loop.
    p("M626 483 L243 214 L-164 261 L-163 582 L553 656Z","1B1235C2")
    p("M257 392 Q41 307 -176 410","130F2D",86,"velvet")
    p("M304 419 Q112 355 -153 448","522460",54,"rake")
    p("M-90 469 L339 530","906291",9,"chalk",(.12,.81,.13))


def porcelain(g):
    # A cast ear. The dark edge turns toward the passenger.
    d=("M221 165 C112 89 8 129 26 236 C38 314 114 368 224 403 L242 357 "
       "C158 335 86 284 76 225 C63 163 136 167 195 221Z")
    ear=masked(g,d)
    p=draw_on(ear)
    p(d,linear((134,130),(71,326),"FFCE81","F48A59","AE4D53","604063"))
    p("M40 176 Q97 134 178 181 Q50 160 126 292 C33 244 69 212 40 176Z","632847")
    p("M6 183 C33 305 161 382 224 375 L233 440 L-12 319Z","482559")
    p("M51 219 C67 296 163 348 220 371","F77E57",16,"rake",(.05,.98,.21))
    p("M40 207 Q36 258 117 315","FFC578",18,"chalk",(.1,.77,.05))
    p("M69 163 Q108 129 199 176","FFD891",28,"rake")
    p("M148 136 Q170 163 156 211 L221 243 L238 130Z","732344BB")
    patch(ear,2,104,281,338,linear((138,122),(61,322),
          "44326933","20184CBB","1E1749B4"))
    p("M35 153 Q58 114 145 136","BB88A7",14,"rake",(.07,.67,.14))
    p("M27 223 Q34 297 116 351","8D6AB0",15,"rake",(.12,.83,.16))
    p("M133 178 C78 158 55 204 83 258","906398",8,"chalk",(.14,.92,.58,.04))
    p("M44 253 C40 154 94 135 153 159","F2B789",5,"rake",(.13,.6,.29,.08))
    grain(ear,0,88,261,340,.77)
    p=draw_on(g)
    hair_rim(p,"M221 165 C112 89 8 129 26 236",4,"DA8483")
    p("M76 226 C86 291 181 339 219 350","B27086",3,"edge",(.17,.83,.02))
    d=("M158 185 C157 207 167 236 180 314 Q202 442 219 559 "
       "Q416 644 657 579 L717 210 Q720 198 719 186Z")
    a=masked(g,d)
    p=draw_on(a)
    p(d,linear((186,457),(706,356),"72364E",(.22,"CB634B"),(.51,"FFAD6B"),
               (.79,"FFE9AE"),"FFF1BB"))
    p("M148 202 Q180 291 258 326 C238 416 322 556 234 576 L107 344Z","77324BB9")
    p("M183 229 Q232 340 423 357 Q306 357 228 307Z","B5534D")
    p("M194 274 Q262 348 360 356 L416 571 L296 563Z","F18A52A9")
    p("M388 359 Q525 367 601 332 L553 542 L414 566Z","FFCC85")
    p("M440 361 Q608 355 698 244 Q620 332 523 545 L451 515Z","FFE19C8A")
    p("M678 261 L646 511 L597 518Z","FFF4C5")
    p("M582 323 Q651 299 705 229 L676 330 L627 408Z","FFF6C8")
    p("M184 256 Q208 420 281 579","63264E",69,"velvet")
    p("M209 271 Q242 464 300 560","DE7850",60,"rake",(.17,.76,.91,.05))
    p("M324 323 L407 555 M372 360 L427 512","FFA461",36,"rake")
    p("M582 330 Q549 442 533 543 M644 282 L612 570","FFF4B8",43,"chalk",(.11,.95,.76,.2))
    p("M694 257 Q673 347 656 467","FFFFDD",16,"rake")
    p("M405 386 Q605 366 693 245","FFF5BF",19,"velvet",(.18,.73,.12))
    # The lamp sits behind the cup. The broad front plane sees the seat
    # and the window, interrupted by a narrow band of transmitted light.
    patch(a,117,149,648,473,linear((232,304),(673,414),
          "281944BF",(.23,"221741DC"),(.62,"23194AE7"),(.89,"57204CC0"),"9B38446C"))
    p("M177 261 Q327 442 708 260 Q558 388 451 352 L299 506 L190 471Z","301C516F")
    p("M387 358 Q533 366 639 292 L573 527 L366 522Z","23204E66")
    p("M590 320 Q636 299 693 261 L652 541 L518 573Z",
      linear((566,331),(682,371),"51326B30","B9434665","FF803DB9"))
    p("M659 281 Q665 336 593 529 L667 496 L716 193Z","F16D3E85")
    p("M697 246 Q681 335 639 500","FFAA50",34,"rake",(.07,.82,1,.3))
    p("M702 256 L676 394","FFEE92",8,"edge",(.05,.86,.14))
    p("M586 341 L537 506 M601 331 L573 443","9B506D",34,"rake",(.03,.77,.1))
    p("M224 314 L290 520","604379",33,"rake",(.22,.92,.29))
    p("M199 325 L237 505","966195",14,"chalk",(.01,.82,.05))
    grain(a,115,128,666,479,.62,'starch')
    grain(a,129,177,618,408,.66)
    p=draw_on(g)
    p("M181 315 Q199 432 217 545","884A78",5,"chalk")
    p("M717 212 Q696 345 663 530","FFF4C2",6,"chalk",(.24,.95,.17))
    a=masked(g,RIM)
    p=draw_on(a)
    p(RIM,linear((161,156),(676,292),"AA6D87","E48561","FFC665","FFF1A7"))
    p("M140 214 Q308 402 584 307 Q289 430 140 214Z","F59C5F")
    p("M156 188 C153 280 350 400 586 327","E47651",26,"velvet")
    p("M145 159 Q221 38 385 22","FFF8D3",24,"rake",(.17,.97,.12))
    patch(a,132,15,637,378,linear((414,183),(383,355),
          "25164500",(.69,"42205761"),"3C2052D8"))
    grain(a,136,16,607,357,.63)
    p=draw_on(g)
    hair_rim(p,"M158 186 C158 99 285 34 441 34 C602 34 719 106 719 187",6,"FFDD91")
    belly=masked(g,BOWL)
    p=draw_on(belly)
    p(BOWL,linear((193,139),(675,69),"FFB261",(.35,"FFCA74"),(.76,"D45F39"),"9D4049"))
    p("M379 32 Q300 47 270 140 L515 133 L526 21Z","E66836A5")
    p("M525 25 L534 131 L630 204 L662 47Z","92394AA0")
    p("M201 83 Q304 8 435 47 Q202 112 189 229Z","FFEA93")
    p("M186 143 Q239 44 433 38","FFF1AC",26,"rake",(.11,.84,.29))
    p("M357 69 Q553 34 679 125","FD8B3F",27,"velvet")
    p("M414 36 C555 29 696 93 696 197","873440",19,"rake")
    patch(belly,152,21,567,358,linear((217,162),(643,57),
          "3A21467A","A32C2A1A","42153B62"))
    grain(belly,152,21,567,363,.62)
    return belly


# An impulse from the near left wall of the cup. Radial distances are
# measured on the surface, before the ellipse is foreshortened.
ORIGIN=(213,277)
ASPECT=.51


def radius(t):
    return 14.9*(t-1)


@lru_cache(60000)
def water(t,x,y):
    dx,dy=x-ORIGIN[0],(y-ORIGIN[1])/ASPECT
    r=max(1,hypot(dx,dy))
    q=r-radius(t)
    ring=exp(-((q+15)/83)**2)*sin(q/20+.82)*bell(t,1,17,54)
    slow=.55*sine(t+.071*x,42,12)+.43*sine(t-.035*y,37,22)
    a=bell(t,-3,23,61)
    return (x+ring*(1.45+dx*1.66/r)+a*slow,
            y+ring*(6.66-2*dy/r)+(a+.29)*(1.2*slow+.41*sine(t+.024*x,23)))


def reflected_window(g,ts):
    # Preserve a border of warm coffee around the cooler reflected sky.
    p=draw_on(g,ts,water)
    d=("M220 232 Q265 126 430 103 Q510 90 604 119 Q637 140 669 174 "
       "L646 267 Q515 341 387 321 L239 314Z")
    p(d,linear((590,101),(544,329),"493053","242050","151844","241531"))
    p("M302 138 Q411 119 514 111 L614 122 L668 174 L640 197 Q447 132 345 199Z",
      linear((550,102),(514,185),"723549","353579","252560"))
    p("M385 127 Q442 84 563 100 Q643 118 679 167 Q601 113 433 122Z","352039")
    p("M472 205 Q543 166 657 189 Q583 168 539 172Z","4C3B9770")
    p("M395 157 Q496 109 586 127 M489 239 Q587 185 666 207","5653A4",23,"rake",(.05,.76,.31),.54)
    p("M466 137 Q515 112 546 118","FF9970",5,"chalk",(.14,.77,.07),.71)
    p("M531 194 Q572 171 635 184","6767CF",3.6,"velvet",(.02,.85,.07),.68)
    # The lamp catches the right wall of the cup, opposite the silhouette.
    p("M600 85 L637 140 Q663 182 638 233 Q611 280 554 321 "
      "L713 253 L723 106Z",linear((606,103),(677,161),"551C35","AC3932","E6763A"))
    p("M634 117 Q701 193 639 253 Q659 222 659 184Z","FFAD52")
    p("M614 103 Q696 178 639 240","FF9F4C",16,"rake",(.21,.92,.13))
    p("M644 143 Q663 179 655 198","FFE28A",9,"edge",(.06,.92,.05))
    p("M610 121 Q643 153 639 193","CC4042",13,"velvet",(.13,1,.04))
    p("M647 191 Q625 242 572 270 M658 226 L616 281","F06F3D",21,"rake",(.16,.74,.09),.72)
    p("M511 93 Q613 98 667 151","FD9D58",5.6,"chalk",(.09,.82,.07),.75)
    for i,(x,y) in enumerate(((490,145),(517,130),(480,184),(500,246),(548,211),
                               (581,235),(615,157),(634,211),(461,165),(569,278))):
        p(f"M{x} {y} L{x+1.2} {y+.05}",("FFEAC2","C9CAFF","C6C2FB")[i%3],
          (1.6,1.1,1.4)[i%3],op=.64)


def reflected_passenger(g,ts):
    """The passenger from below. In the horizontal mirror the chin sits
    above the eye, her crown drops under the near lip, the hoop points up."""
    face=group(g,"a-small-reflection")
    # The reflection brightens as the carriage clears the passing shadow.
    track(face,'opacity',ts,lambda t:.65-.16*bell(t,7,17,30)+.14*bell(t,16,40,74),.003)
    def form(t,x,y):
        lean=bell(t,-15,31,80)
        u,v=x-350,y-205
        return water(t,347+.963*u+(.25+.064*lean)*v+.12*t+4.1*lean,
                     213-(.18+.057*lean)*u+.958*v-4.2*lean+.46*sine(t,56))
    def wave(t,x,y):
        reach=ramp(x,357,207)
        return form(t,x,y+reach*(3*sine(t+.17*y,60)+1.6*sine(t-.09*x,39)))
    p=draw_on(face,ts,wave)
    p("M154 156 C230 121 302 138 335 166 Q365 196 406 249 Q438 275 476 260 "
      "C550 251 574 314 537 367 L148 389Z",
      linear((269,181),(413,322),"210F2A","120E26","0E0B1E"))
    p("M191 178 Q256 164 301 190 L316 118 L187 142Z","351635")
    p("M390 262 Q488 299 483 247 C534 254 562 319 533 344Z","322562")
    p("M429 258 Q528 237 549 311","B45C64",6,"rake",(.12,.81,.03))

    # From the pane to the horizontal mirror. Project the original profile
    # before displacing its individual features with the reflected ray.
    def profile(t,x,y):
        return form(t,668-.59*x,330-.581*y)
    def flowing(t,x,y):
        return wave(t,668-.59*x,330-.581*y)
    p=draw_on(face,ts,profile)
    p("M482 306 L620 237 Q595 376 723 422 L533 490 Q522 369 448 341Z",
      linear((295,184),(304,121),"4C1435","75213B","B43531"))
    p("M497 315 L621 243 Q583 308 613 373Z","49112CAF")
    side=masked(face,PROFILE,times=ts,warp=profile,tol=.06)
    side.set('id','mirrored-profile')
    patch(side,263,102,207,211,linear((329,249),(443,163),
          "641746",(.41,"A52C45"),(.85,"DA4F3F"),"E5734A"))
    p=draw_on(side,ts,profile,.062)
    p("M423 190 Q457 105 488 127 Q530 205 638 233 L632 131 L467 30Z","88233BA1")
    p("M570 279 Q598 247 611 263 Q600 258 589 278Z","781631")
    p("M410 207 L384 232 L387 249 L398 231Z","FFA46F93")
    p("M392 244 Q398 235 410 239 Q409 245 397 249Z","80172F")
    p("M399 254 Q442 233 500 246","FF9B6B",29,"rake",(.03,.81,.65,.04),.42)
    p("M402 354 Q418 354 458 345","FF9465",5,"rake")
    p(PROFILE_BROW,"50122E")
    p(PROFILE_SMILE,"63142A")
    grain(side,272,85,209,257,.58)
    p=draw_on(face,ts,profile)
    hair_rim(p,"M397 318 Q399 358 428 350 Q495 340 567 301",3.4,"FF955D")
    p("M407 211 L384 229 Q380 234 386 250","FFAF6E",3,"chalk",(.18,.85,.1))
    p("M455 107 Q431 127 411 190","FF935B",5.3,"rake",(.21,.85,.14))

    # Keep the iris round. Use the local slope at the eye to rotate both lids
    # and their mask together while a ripple passes under them.
    view=group(face,'from-below',scale=.59,sy=-.581)
    track(view,'translate-x',ts,lambda t:profile(t,476,189)[0],.04)
    track(view,'translate-y',ts,lambda t:profile(t,476,189)[1],.04)
    def slope(t):
        i,j=profile(t,511,189)
        x,y=profile(t,439,189)
        return degrees(atan2(y-j,x-i))
    track(view,'rotate',ts,slope,.05)
    eye(view,'still-looking',ts,(0,0),94,45,-7,lambda t:.103+.094*bell(t,0,16,39),
        lambda t:1+.95*bell(t,4,35,67),lambda t:6.2+1.4*sine(t,61,17))

    p=draw_on(face,ts,flowing)
    p(PROFILE_LOCK,"15102D")
    p("M485 114 C613 92 588 227 883 119 Q716 199 602 181 Q553 159 485 114Z","332E6F")
    p("M471 81 C539 -16 670 154 809 60 Q701 131 618 91 Q523 50 471 81Z","413281")
    p("M466 93 C580 72 662 246 872 111","493899",17,"rake",(.05,.89,.46,.11))
    p("M489 95 Q588 288 706 220 Q766 185 888 206","94608C",2,"chalk")
    p("M512 117 Q543 228 624 200 Q751 262 937 143","723B77",6.5,"rake")
    hair_rim(p,"M410 127 Q438 -12 648 60 Q715 79 811 55",4.6,'E57069')
    p=draw_on(face,ts,wave)
    p("M173 188 Q192 111 282 123 Q352 147 379 106 L366 64 L145 83Z","B2352E")
    p("M183 166 Q219 109 299 128 Q240 128 198 175Z","FF752C")
    p("M187 177 Q221 110 293 127 Q350 137 378 101","FFAB61",9,"rake",(.08,.81,.03))
    def swing(t,x,y):
        return form(t,x+1.7*ramp(y,166,113)*sine(t,56,9),y)
    p=draw_on(face,ts,swing)
    p("M322 164 C302 151 282 105 302 107 C321 109 334 152 326 164 "
      "C328 146 311 114 304 117 Q292 123 322 164Z","FFDEA6")
    p("M301 135 Q287 105 309 111","FFFBDF",4.3,"chalk",(.08,.89,.1))


def reflection(g,ts):
    surface=masked(g,SURFACE)
    surface.set('id','black-coffee')
    patch(surface,146,62,603,311,radial((436,273),292,"281432","371023","6B2024","AB3622"))
    reflected_window(surface,ts)
    reflected_passenger(surface,ts)
    p=draw_on(surface,ts,water)
    # Skimming specular strokes on the lip follow the wave as it returns.
    p("M205 217 Q229 287 401 311 Q503 323 579 300","AA4464",24,"velvet",
      (.02,.48,.27,.53,.07),.64)
    p("M238 245 Q272 279 347 284 M418 305 Q522 328 600 276","BC7281",6,"rake",
      (.03,.61,.08),.71)
    p("M415 314 Q484 328 552 309","F9AA79",2.6,"chalk",(.08,.67,.1))
    p("M486 225 Q527 213 619 191 M491 232 L561 218","7465B8",19,"velvet",(.05,.52,.03),.68)
    grain(surface,113,46,650,342,.54,'slate')
    grain(surface,150,61,577,295,.48)
    star=group(surface,'in-the-cup')
    track(star,'translate-x',ts,lambda t:water(t,*IMAGE)[0],.035)
    track(star,'translate-y',ts,lambda t:water(t,*IMAGE)[1],.035)
    track(star,'scale-y',ts,lambda t:1+.16*bell(t,19,29,40)*sine(t,8),.001)
    track(star,'opacity',ts,lambda t:.94-.29*bell(t,22,29,37),.004)
    seq(star,'vega-light.nothing',dur=LENGTH,x=-85,y=-85)
    rings(surface,ts)
    # A warm edge and an uneven line of foam keep the sky inside the drink.
    p=draw_on(surface)
    p("M184 183 C232 63 516 40 647 133","722022",28,"velvet")
    p("M227 267 C315 356 631 360 693 202","852531",30,"rake",(.06,.73,.86,.27))
    p("M196 161 C268 71 432 61 561 99","ED6B38",13,"rake",(.03,.86,.65,.04))
    p("M558 97 Q607 109 648 134","FFBB58",6,"chalk",(.17,.86,.11))
    rng=Random(25)
    for start,stop,count in ((-.69,.24,15),(.95,1.39,8),(3.54,4.29,18),(4.9,5.43,10)):
        for i in range(count):
            angle=rng.uniform(start,stop)
            depth=1-rng.uniform(.018,.049)
            x=438+254*depth*cos(angle)
            y=208+125*depth*sin(angle)
            r=rng.uniform(.64,2.4)
            oval(surface,x,y,r,r*.61,rng.choice(['D95A2E','DD7345','FFAA45','F8934F']),
                 opacity=rng.uniform(.32,.82))
    p=draw_on(g)
    p("M183 201 C194 113 360 63 519 87","5A172D",3.4,"edge",(.12,.85,.73,.07))
    p("M332 90 C492 59 637 104 676 161","FFAC53",5.3,"rake",(.14,.6,.85,.07))
    p("M183 213 C178 139 312 80 435 82","E78042",3.1,"chalk",(.13,.86,.12))
    p("M193 226 Q222 270 252 284","832033",4,"rake")
    p("M619 111 Q684 142 691 185","FFE28D",5,"rake",(.04,.94,.03))


def rings(g,ts):
    wave=group(g,'rail-joint')
    # Two adjacent moving crests, caught first in the window, then the lamp.
    def travel(t,x,y):
        r=max(.5,radius(t))
        return ORIGIN[0]+r*x,ORIGIN[1]+r*y*ASPECT
    def arc(ts,delay):
        mark=group(wave)
        track(mark,'opacity',ts,lambda t:bell(t,delay+3,delay+15,delay+37)*
              (.64 if not delay else .37),.006)
        p=draw_on(mark,ts,lambda t,x,y:travel(t-delay,x,y),.15)
        p("M.1736 -.9848 Q.5321 -.9216 .766 -.6428 Q.999 -.37 1 0","594692",22,"velvet",
          (.02,.51,.89,.37,.04))
        p("M.489 -.832 Q.73 -.698 .857 -.479 Q.976 -.295 .982 -.048",
          "241F50",11,"rake",(.03,.75,.91,.06))
        p("M.4226 -.9063 Q.6737 -.7892 .8192 -.5736 Q.9547 -.3865 .9903 -.1392",
          "FEC78B" if not delay else "B28FB6",4.3,"rake",(.03,.78,.37,.81,.09))
        p("M.766 -.6428 Q.88 -.522 .9336 -.3584","FFE4A5",1.5,"edge",(.04,.83,.05))
        p("M.9925 -.1219 Q1.016 .073 .9659 .2588","E37568",4,"chalk",(.04,.64,.12))
    arc(ts,0)
    arc(ts,3.3)
    mark=group(wave)
    track(mark,'opacity',ts,lambda t:.66*bell(t,23,29,37),.003)
    def shine(t,x,y):
        X,Y=water(t,*IMAGE)
        return X+x,Y+y+1.6*sine(t,6,.05*x)
    p=draw_on(mark,ts,shine)
    p("M-29 5 Q-2 11 19 4 M-8 -7 L15 -10","FFF8E8",4.1,"chalk",(.01,.93,.06))
    p("M-15 11 Q8 14 27 8","7E9EDF",6,"rake",(.14,.81,.03))


def rim(g,ts):
    p=draw_on(g)
    p("M185 224 C234 354 604 381 690 238","D67157",14,"velvet",(.05,.86,.93,.1),.56)
    p("M173 183 C173 260 284 329 437 329 C583 328 702 267 703 185","FFB578",4.1,
      "chalk",(.09,.75,.48,.93,.42,.95,.12))
    p("M189 255 C270 359 522 388 660 292","E2876E",5,"rake",(.21,.86,.95,.18))
    p("M495 346 C604 342 719 274 719 187","FFCE7A",5,"edge",(.12,.82,.91,.14))
    p("M554 320 Q652 290 690 233","FFF6B9",9,"rake",(.17,.93,.13))
    p("M176 228 C211 302 338 363 524 337","855386",9,"rake",(.04,.83,.16))
    p("M232 83 Q274 59 324 49","FFE492",3.1,"chalk",(.06,.84,.09))
    # Steam curls out from the back third of the cup and dissipates.
    for i in range(2):
        steam=group(g)
        track(steam,'opacity',ts,lambda t:.18+.067*sine(t,63,33*i),.004)
        def slip(t,x,y):
            h=ramp(y,165,-102)
            return (x+h*(13*sine(t+.11*y,67,30*i)+19*sine(t+.061*y,95)),
                    y-5*h*sine(t+.16*x,73))
        p=draw_on(steam,ts,slip,.23)
        p(("M509 184 C509 121 442 107 455 53 C480 7 478 -15 437 -81",
           "M309 158 Q308 127 327 95 Q353 47 298 10 Q269 -14 313 -85")[i],
          "FFF3DC",31 if i else 46,"velvet",(.02,.49,.8,.31,.03))
        p(("M507 174 C510 114 433 103 462 47 Q494 1 450 -34",
           "M315 115 Q355 53 312 22 Q260 -21 318 -84")[i],
          "FFE6D5",6.2,"rake",(.02,.44,.31,.11))


def make():
    root,g=sheet()
    ts=frames(LENGTH)
    drift=curve([(0,-.036,.0006),(21,-.014,.0013),(50,.032,.0013),(71,.049,.0005)])
    def place(layer,depth):
        return pivot(g,layer,HERE,ts,
                     dx=lambda t:.32*sine(t,60,4)*depth,
                     dy=lambda t:(.46*sine(t,39)+.29*sine(t,23,8))*depth,
                     scale=lambda t:1+drift(t)*depth)
    oak(place('sill',.58))
    china=group(place('porcelain',1),x=OFFSET)
    belly=porcelain(china)
    reflection(belly,ts)
    rim(china,ts)
    save(root,'the-cup.nothing')


if __name__=='__main__':make()
