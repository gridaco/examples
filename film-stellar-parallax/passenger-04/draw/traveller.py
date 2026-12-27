"""The silhouette in the aisle. The same model sits in the wide shot.

Hand-drawn sweeps travel from their parting in the hair. The earring has
its own pendulum. The collar, ear and brow have separate attachment points.
"""
from __future__ import annotations
from functools import lru_cache
from math import sin, cos, radians
from .paper import (sheet, scene, path, draw_on, patch, linear, radial, grain,
                    masked, group, pivot, sine, ramp, mix, clip, bell, track,
                    curve, frames, oval, halo, seq, save, animate)
from .acting import hair_rim, hair_flow, earring
from .lake import push
from .gesture import arm, breadth, cuff, forearm_angle, pose


def lamp_overhead(parent,ts,start):
    # A glimpse of the brass of the next car before slipping past the shoulder.
    q=group(parent,'overhead')
    u=lambda t:push(start+t)
    track(q,'translate-x',ts,lambda t:306-435*u(t),.08)
    track(q,'translate-y',ts,lambda t:-26-61*u(t),.08)
    shade=group(q,angle=-25)
    halo(shade,3,6,171,'FF784860',.72)
    oval(shade,0,3,87,27,'F27842',1)
    oval(shade,1,10,76,21,linear((-63,0),(49,-7),"FFA64E","FFE2A8","FFB267"))
    halo(shade,12,16,109,"FFA53E75",.49)
    path(shade,"M-72 13 Q-26 45 74 13","FFDB94",w=5,brush="chalk")


def locks(parent,ts,drive,amplitude,offset,wide=False):
    """Three speeds in the mass of hair and two fine loose strands."""
    slow=hair_flow(ts,drive,6,(216,124),422,amplitude*.88,-1,offset)
    body=("M259 92 C232 11 183 -118 65 -128 C-104 -153 -169 19 -119 121 "
          "C-222 128 -279 222 -255 321 Q-360 347 -318 511 L96 536 "
          "C132 376 242 399 276 295 C286 246 298 128 259 92Z")
    if wide:
        body=("M259 92 C209 77 237 -53 88 -77 C-50 -101 -68 -15 -149 -3 "
              "C-215 8 -173 93 -193 142 C-262 182 -261 262 -255 321 "
              "Q-360 347 -318 511 L96 536 C132 376 242 399 276 295 "
              "C286 246 298 128 259 92Z")
    a=masked(parent,body,times=ts,warp=slow)
    patch(a,-391,-174,741,727,linear((-141,63),(19,403),"271853","100D20","0A081A"))
    p=draw_on(a,ts,slow)
    if wide:
        p("M-226 176 C-123 106 -258 1 -129 -5 Q-91 -17 -3 -65 Q-44 -17 -112 -2 Q-163 7 -135 64Z","382359")
        p("M-193 111 Q-224 13 -127 -9 L-60 -41 Q-116 0 -139 4 Q-202 20 -193 111Z","6454AE")
        p("M-149 76 Q-106 2 -10 -34 Q72 -80 156 -14 Q47 -67 -72 33Z","171331")
        p("M-162 31 C-119 -32 -3 -118 148 -46","44378D",34,"rake",(.13,.77,.94,.05))
    else:
        p("M-95 118 Q-155 -28 -8 -98 Q-90 -22 -65 42Z","31275A")
        p("M-137 144 Q-135 -86 13 -125 C-111 -73 -100 65 -62 99Z","52459D")
    p("M-58 201 C-224 299 -84 422 110 328 C37 465 -239 440 -243 286Z","191034")
    p("M-200 316 Q-245 225 -118 164 Q-191 221 -200 316Z","382169")
    p("M-289 355 Q-113 262 10 316 C-97 304 -280 370 -272 475Z","291C4D")
    p("M-270 318 C-117 300 -46 382 145 315 C37 447 -203 330 -270 361Z","0D091C")
    p("M72 391 Q179 356 226 287 Q125 374 2 364Z","211648")
    p("M-116 12 C-60 -135 121 -135 165 -57","6548AD",27,"rake",(.04,.85,.77,.03))
    p("M-164 368 Q-26 411 100 344","57479B",25,"rake",(.13,.92,.15),.59)
    grain(a,-360,-159,681,705,.5,'slate')
    p=draw_on(parent,ts,slow)
    if wide:
        hair_rim(p,"M-184 57 C-188 -17 -136 17 -73 -32 C-30 -76 63 -109 163 -43",8,"E68473")
        hair_rim(p,"M-225 196 C-147 118 -235 9 -146 -4",8,"9D6494")
        hair_rim(p,"M3 -78 Q151 -110 219 24",5,"C8696C")
    else:
        hair_rim(p,"M-110 95 C-164 -128 113 -231 214 -9",9,"E67A78")
    hair_rim(p,"M-253 313 C-292 118 -81 90 -41 156",7,"EA9282")
    hair_rim(p,"M-316 451 Q-333 337 -218 317",5,"A36491")
    p("M-197 319 Q-271 234 -132 164","5D419D",7,"rake")
    # A flyaway lifting off the crown. Its end travels after the main lock.
    if wide:
        p("M-165 48 C-149 -10 -109 17 -40 -42 Q48 -108 126 -62","D47568",4,"edge",(.11,.86,.91,.05))
        return
    fine=hair_flow(ts,drive,1,(228,70),280,amplitude*1.36,-1,offset+4)
    p=draw_on(parent,ts,fine)
    p("M234 88 C169 60 251 -49 120 -65 C32 -80 5 31 -66 39","AA6494",9,"rake",(.07,.86,.61,.03))
    hair_rim(p,"M232 90 C165 33 258 -34 120 -65 Q44 -76 2 0",4.5)
    p("M220 81 C170 58 224 -36 132 -52","F49A7E",2.2,"edge",(.11,.82,.09))


def cheek(parent,ts,turn,wide=False):
    """The glancing edge of the right cheek seen from behind."""
    d=("M88 242 Q164 320 132 407 L281 413 Q267 330 266 297 "
       "Q310 283 311 236 L305 194 Q302 125 234 114 L123 159Z")
    if wide:
        d=("M88 242 Q164 320 132 407 L281 413 Q267 330 270 296 "
           "Q333 280 333 239 L343 232 L323 204 Q312 125 234 114 L123 159Z")
    a=masked(parent,d)
    patch(a,69,98,290,341,linear((194,319),(319,237),"3E1228","861E27","D23F2D","F46638"))
    p=draw_on(a)
    p("M291 165 Q317 222 307 254 L299 220Z","F66C3A")
    p("M119 238 L246 254 Q277 249 292 242 Q272 265 302 284 Q271 311 198 316 L99 294Z","8216286C")
    p("M279 257 Q320 276 298 311","80233983",17,'velvet')
    p("M304 185 Q318 254 296 276","FF9A5A",10,"rake")
    grain(a,98,94,254,342,.64)
    p=draw_on(parent)
    if wide:
        p("M308 194 L325 182 L317 169 Q316 179 308 194Z","170B2C")
        p("M307 196 L319 188 L327 205Z","FFDB9D")
        p("M316 193 L320 186 L325 200Z","0C0D26")
        p("M293 182 L316 158 L309 157Z","621830")
        p("M328 212 L342 232 L333 238","FFAE65",4.2,"chalk",(.23,.92,.25))
        p("M324 252 L333 247 L332 254Z","AA2631")
        p("M332 242 Q326 285 278 291","FF9C56",4,"rake")
    else:
        p("M294 149 Q299 171 307 201 L316 197 Q314 203 307 207 L305 214Z","1C0D24")
        p("M306 203 L310 231","FFAF69",2.4,"chalk")
        p("M308 243 Q305 266 290 279","FF9760",4,"rake")
    # Lobe visible under the smaller, hooked curl.
    ear=group(parent,x=271,y=245,angle=9)
    d=("M-22 -20 Q-12 -42 9 -27 Q27 -19 17 3 Q7 31 -10 18 Q-17 7 -22 -20Z")
    p=draw_on(ear)
    p(d,linear((-20,-18),(16,11),"8A192B","CB382C","E35A33"))
    p("M-12 -14 Q2 -27 9 -11 Q1 -22 -7 -3Z","92202A")
    p("M11 -15 Q14 -23 0 -29","FF9555",5,"chalk")
    p("M-1 13 Q5 9 13 7","FF7F43",6,"rake")
    grain(masked(ear,d),-26,-33,51,65,.55)


def fringe(parent,ts,drive,amplitude,offset):
    # Reflecting ultramarine on the underside, a thin orange edge on the top.
    main=hair_flow(ts,drive,0,(266,112),360,amplitude*.73,-1,offset+7)
    d=("M-196 200 C-140 -28 -27 -65 108 3 C165 31 183 66 241 75 "
       "C363 91 309 206 269 216 Q298 277 233 278 "
       "C133 286 93 172 -27 218 C-104 251 -143 296 -215 264Z")
    a=masked(parent,d,times=ts,warp=main)
    patch(a,-247,-111,607,490,linear((109,-35),(48,276),"170F30","10091F","0D081B"))
    p=draw_on(a,ts,main)
    p("M283 96 C277 161 304 180 228 212 Q306 210 312 119Z","27214E")
    p("M220 78 C293 95 326 155 270 191 Q305 147 253 103Z","3B2B73")
    p("M-116 30 Q61 -27 137 50 C163 82 224 86 266 101 C147 70 77 8 -116 30Z","2B205F")
    p("M-143 43 C9 -13 107 15 163 57 Q38 -69 -143 43Z","4744A4")
    p("M-66 57 C89 45 85 145 204 169 Q124 167 85 116 Q44 67 -66 57Z","272057")
    p("M-21 60 C76 75 66 119 172 155","5146A7",11,"rake",(.06,.87,.69,.04))
    p("M194 151 C270 103 151 64 103 28 Q234 55 227 110 Q221 132 194 151Z","211743")
    p("M-14 6 Q62 -21 162 54","73529D",13,"rake",(.12,.88,.08))
    p("M235 88 C308 103 308 178 253 192","4B409F",18,"rake",(.14,.73,.76,.07))
    p("M-106 246 C34 164 77 161 219 244 L300 185 L299 270 L239 311 L87 282Z","120A22")
    grain(a,-237,-106,582,441,.56,'slate')
    p=draw_on(parent,ts,main)
    hair_rim(p,"M-118 34 Q7 -81 130 19 Q190 70 241 75 C331 87 328 157 284 201",10,"FF956D")
    hair_rim(p,"M-75 32 C34 -52 147 49 214 68 Q260 75 286 97",4.5,"FFC08C")
    p("M205 58 C299 65 342 135 295 188","DB6C6E",3.1,'chalk',(.09,.92,.6,.07))
    p("M294 115 Q336 157 301 187","FFBA86",3.6,'rake',(.03,.89,.15))
    # The lower curl unlocks, settles, then moves with the carriage.
    sweep=hair_flow(ts,drive,4,(270,220),289,amplitude,-1,offset+19)
    low=("M272 207 C289 235 267 266 235 272 C134 290 86 171 -18 221 "
         "C-64 243 -95 312 -174 296 C-131 282 -120 215 -66 199 "
         "C93 133 152 260 235 243 Q262 238 272 207Z")
    a=masked(parent,low,times=ts,warp=sweep)
    p=draw_on(a,ts,sweep)
    p(low,"16112D")
    p("M-157 301 C-19 136 90 180 177 245 C63 201 9 161 -112 318Z","36297C")
    p("M144 239 Q254 294 274 212 Q249 307 138 261Z","252454")
    p("M-28 203 C102 135 195 314 264 232","443897",14,'rake',(.16,.92,.77,.16))
    p("M-103 272 Q-2 149 102 222","4C429C",27,'chalk',(.04,.75,.27))
    grain(a,-193,126,531,215,.66,'slate')
    p=draw_on(parent,ts,sweep)
    p("M-91 257 C56 66 188 347 267 247","423A88",6,'rake',(.02,.91,.87,.04))
    p("M2 215 C104 158 161 285 234 269 Q267 262 276 229","A26282",2.7,'chalk',(.05,.5,.8,.07))
    hair_rim(p,"M255 265 Q286 248 272 207",2.9,"E7806C")
    p("M75 163 C129 174 227 275 265 211","0D091B",3.2,'edge',(.21,.78,.05))

def coat(parent,ts,drive,extend=1,*,crossing=None):
    g=group(parent,"jacket")
    p=draw_on(g)
    d=("M-217 588 Q-206 391 -37 372 Q94 363 196 306 L276 341 "
       "Q375 360 405 591 L419 768 L-258 783Z")
    p(d,linear((255,394),(343,478),"8F291F","D24222","FA8B4E"))
    neck="296 341" if crossing is not None else "332 314"
    p(f"M-87 387 Q211 399 {neck} Q157 361 72 523 L-123 673Z","300D24")
    p("M120 481 Q128 393 277 351 Q185 416 195 546Z","7B1A25")
    p("M202 489 Q269 384 346 379","F87136",24,"rake",(.15,.81,.28))
    grain(masked(g,d),-264,279,716,550,.79)
    if crossing is not None:
        # The actual deltoid is part of the continuous, moving cream sleeve.
        # Only the orange fabric and the hoop cross it on the camera side.
        scarf(crossing,ts,drive,extend)
        return
    # Sloping shoulder. Lies under the upper arm in the reach, seen in the wide.
    b=group(g)
    f=extend if callable(extend) else lambda t:extend
    track(b,"translate-y",ts,lambda t:-22*f(t)+2*sine(t,97),.14)
    d=("M172 581 C209 467 232 404 299 389 C380 370 408 436 436 553 "
        "L468 664 L206 658Z")
    a=masked(b,d)
    p=draw_on(a)
    p(d,linear((244,407),(365,571),"FFF1CD","FFC59B","F18471"))
    p("M273 427 Q329 362 389 460 Q388 428 334 382 L289 389Z","FFEACA")
    p("M280 411 Q233 500 248 590 Q246 521 277 467Z","B5627B")
    p("M348 440 L351 464 M302 475 L308 495 M374 490 L381 507 M332 520 L340 543","DD512E",7,"edge")
    p("M211 550 Q256 385 336 393","FFF4CF",30,"rake")
    grain(a,173,363,301,313,.57)
    scarf(g,ts,drive)


def scarf(g,ts,drive,reach=None):
    # From the back the folds of the orange scarf cross the body.
    def flow(t,x,y):
        w=ramp(x,256,-207)
        pull=ramp(x,132,347)*reach(t-2) if reach else 0
        return (x+1.2*w*drive(t-4)+6*pull,
                y+2*sine(t,83,7)+w*(6*drive(t-5)+2*sine(t,47))-12*pull)
    turn=("Q354 344 338 391 Q322 428 184 490 Q99 493 74 456 " if reach else
          "Q363 348 348 395 Q255 389 193 367 Q112 371 74 456 ")
    drape=("M-279 630 C-206 440 -81 458 78 372 Q199 266 297 326 "+
           turn+"Q25 576 -83 604 L-153 695Z")
    a=masked(g,drape,times=ts,warp=flow)
    patch(a,-300,262,727,452,linear((140,292),(187,437),"F24B24","FF742F","CB331F","6E202A"))
    p=draw_on(a,ts,flow)
    p("M-172 569 C-87 403 158 443 286 343 Q246 369 170 380 L2 527Z","921820")
    p("M-95 470 Q84 402 198 343 Q103 369 91 365 L-127 413Z","FF5021")
    p("M181 357 Q338 278 384 437 C304 368 242 351 181 357Z","F65222")
    p("M103 371 C249 255 309 337 358 364","FF8D40",29,"rake",(.12,.89,.71,.25))
    p("M-123 499 Q-5 479 157 370","FF6B27",19,"velvet")
    p("M149 381 Q281 287 361 413","923322",18,"rake")
    if reach:
        p("M128 385 Q276 337 365 393 L241 522 L121 507Z",
          linear((216,372),(233,447),"B42C19","7F1422","31112A"))
        p("M134 388 Q233 347 306 378 Q219 353 173 399 L95 462Z","EA4D1B")
        p("M110 433 Q236 364 294 383","551321",19,"rake",(.02,.98,.06))
    grain(a,-310,281,708,436,.83)
    p=draw_on(g,ts,flow)
    hair_rim(p,"M-97 440 Q37 406 78 371 C155 299 303 270 346 371",5,"FFAA5E")
    p("M245 319 Q288 322 302 336","FFD48F",3.1,"rake")
    p("M180 375 Q250 331 335 396","FF732FB3",5,"chalk",(.05,.82,.03))
    if reach:
        overlap(g,ts,drive,reach)


def overlap(parent,ts,drive,reach):
    """The second turn of the scarf, caught by the seam of the near shoulder.

    The neck end lifts with the coat. The hanging end drags behind by a few
    exposures. Keep the long sweep in front of the sleeve and under the hoop.
    """
    g=group(parent,'over-the-shoulder')
    def pull(t,x,y):
        loose=ramp(y,350,527)
        u=reach(t-2-5*loose)
        swing=loose*(5.8*drive(t-5)+3*sine(t,66,11))
        return (x+u*(6+11*loose)+swing,
                y+2*sine(t,83,7)-u*(12+10*loose)+swing*.47)
    p=draw_on(g,ts,pull)
    # A narrow contact shadow follows the lower lip around the shoulder.
    p("M334 345 C407 399 309 447 254 493 L159 588 L128 471Z","611C3F57")
    p("M347 357 C385 421 269 446 215 514","712644",28,"velvet",(.03,.73,.84,.07),.73)
    d=("M238 316 C301 306 352 336 355 371 C362 414 307 434 266 461 "
       "Q209 503 175 577 L61 581 C72 469 162 423 235 406 "
       "C335 382 319 350 238 316Z")
    fold=masked(g,d,times=ts,warp=pull)
    patch(fold,45,261,332,379,linear((264,312),(303,431),
          "FC6422",(.38,"ED4B1A"),(.73,"F76927"),"AA2425"))
    a=draw_on(fold,ts,pull)
    a("M221 317 Q318 330 321 371 Q310 353 249 333Z","FF7728")
    a("M304 328 Q373 361 338 400 Q306 433 210 464 Q373 380 304 328Z","C7371C")
    a("M103 485 Q315 411 315 376 Q305 427 155 504Z","931E22")
    a("M155 438 C283 404 373 379 291 326","FFA636",26,"rake",(.06,.91,.75,.11),.84)
    a("M87 497 C194 409 306 419 326 364","F84D21",22,"rake")
    a("M166 533 C231 454 332 435 361 381","781529",38,"velvet")
    a("M179 466 Q311 424 329 401","FC7133",6,"edge",(.09,.68,.03))
    grain(fold,24,280,400,344,.92)
    hair_rim(p,"M244 316 C301 308 353 340 355 372 Q356 398 326 415",4.7,"FFAD60")
    p("M153 434 Q300 393 301 373","FFAB54",7,"chalk",(.08,.82,.07))


def seated(parent,ts,*,look,drive,swing,breath,offset=0,amplitude=12,extend=1,wide=False,
           front=None):
    """Registration at base of the neck. Shared between aisle and wide views."""
    b=pivot(parent,'breathing',(134,360),ts,dy=breath,angle=lambda t:.13*breath(t))
    head=pivot(b,'looking',(212,305),ts,
               dx=lambda t:.54*look(t)+drive(t)*1.35,dy=lambda t:drive(t)*1.9,
               angle=look)
    locks(head,ts,drive,amplitude,offset,wide)
    cheek(head,ts,look,wide)
    fringe(head,ts,drive,amplitude,offset)
    over=None
    if front is not None:
        over=pivot(front,'collar',(134,360),ts,dy=breath,angle=lambda t:.13*breath(t))
    coat(b,ts,drive,extend,crossing=over)
    # The hoop is on the camera side of the cowl.
    h=pivot(b if over is None else over,'on-the-lobe',(212,305),ts,
            dx=lambda t:.54*look(t)+drive(t)*1.35,dy=lambda t:drive(t)*1.9,
            angle=look)
    earring(h,ts,(279,261),.777,27,
            lambda t:swing(t)-look(t)*.52,
            lambda t:.77+.058*sine(t,42,offset)+.019*look(t))
    return b


def seat_front(parent,ts,start):
    seat=group(parent,'moquette')
    track(seat,'translate-x',ts,lambda t:-421*push(t+start)-(.0 if not start else 39),.12)
    track(seat,'translate-y',ts,lambda t:122*push(t+start),.12)
    d="M-212 314 Q-50 303 52 316 Q113 320 133 378 L230 639 L-184 700Z"
    a=masked(seat,d)
    p=draw_on(a)
    p(d,linear((1,311),(27,508),"754883","3E286D","1F204D"))
    p("M-159 329 Q30 306 79 338 Q130 347 169 497 L208 474 L121 303 L-102 274Z","995676")
    p("M-133 318 Q41 300 88 328 Q126 350 153 424","FFAE7D",15,"rake",(.2,.89,.91,.22))
    p("M-74 312 Q87 310 105 342 Q131 393 153 499","C17287",9,"chalk")
    for i in range(18):
        x=-44+(i%5)*37+(i//5)*16
        y=331+(i//5)*48+(i%2)*18
        p(f"M{x} {y} L{x+8} {y+22}","FFA07679",4.5,"chalk")
    grain(a,-168,274,489,359,.64,'slate')
    p=draw_on(seat)
    hair_rim(p,"M-119 305 Q-19 304 50 314 C103 320 119 335 145 410",5,"FFAD7D")


def sleeve_fit(start,camera,breath,reach):
    """Project the sleeve between two moving frames of reference.

    The cuff inherits the turn of the wrist. At the other end the armhole
    inherits the *passenger's* camera, breathing and shoulder rise. Each row
    below gives a centre and a cross-section of the cloth. A bent elbow drops
    through the bottom of the shot as we pass her shoulder. Once out of view
    the remainder of the pattern agrees exactly with the first-person view.
    """
    @lru_cache(None)
    def sections(t):
        f=t+start
        a=pose(f)
        u=push(f)
        px,py,s=camera(t)
        lift=reach(t)
        z=radians(.13*breath(t))
        x,y=176+10*lift,87-33*lift
        sx=px+s*(134+x*cos(z)-y*sin(z))
        sy=py+s*(360+breath(t)+x*sin(z)+y*cos(z))
        x,y=cuff(a,f)
        tilt=radians(a.tilt)
        cx=a.x+a.size*(x*cos(tilt)-y*sin(tilt))
        cy=a.y+a.size*(x*sin(tilt)+y*cos(tilt))
        angle=tilt+radians(forearm_angle(a))
        c,b=cos(angle),sin(angle)
        turn=ramp(u,.065,.79)
        ex=mix(cx,sx,.39-.30*turn)
        ey=mix(cy,sy,.39-.22*turn)+28+163*turn
        if start:
            # The elbow starts below the wrist when she lifts from her lap.
            ey+=114*ramp(t,17,0)
        w=a.size/.59
        # The cross-section rolls away from us along the upper arm, then
        # fans out where the linen gathers at the rounded shoulder cap.
        rows=[
            (54,cx-54*b*a.size,cy+54*c*a.size,103*c*breadth(a)*a.size,103*b*breadth(a)*a.size),
            (134,mix(cx,ex,.54),mix(cy,ey,.53),w*(42+17*turn),w*(35-32*turn)),
            (242,ex,ey,w*(48+12*turn),w*(44-26*turn)),
            (339,mix(ex,sx,.41),mix(ey,sy,.43)-3*s,47*s,66*s),
            (455,sx+16*s,sy,71*s,76*s),
            (578,sx-16*s,sy+66*s,82*s,45*s),
            (760,sx-64*s,sy+161*s,106*s,16*s),
            (1000,sx-118*s,sy+257*s,127*s,3*s)]
        return rows,cx,cy,c,b,a.size,breadth(a),ramp(u,.81,.48)

    def warp(t,x,y):
        if y<=54:return x,y
        rows,cx,cy,c,b,k,across,weight=sections(t)
        if not weight:return x,y
        i=next(i for i in range(1,len(rows)) if y<=rows[i][0])
        l,r=rows[i-1],rows[i]
        before,after=rows[max(0,i-2)],rows[min(i+1,len(rows)-1)]
        gap=r[0]-l[0]
        h=(y-l[0])/gap
        def section(j):
            d0=gap*(r[j]-before[j])/(r[0]-before[0])
            d1=gap*(after[j]-l[j])/(after[0]-l[0])
            return (mix(l[j],r[j],h*h*(3-2*h))+
                    h*(1-h)*((1-h)*d0-h*d1))
        X,Y,dx,dy=map(section,range(1,5))
        v=x/(83+.37*y)
        # Send the projected position back through the cuff transform so
        # thumb, wrist, hem, weave and every stitch share a single gesture.
        X+=dx*v-cx
        Y+=dy*v-cy
        return (mix(x,(X*c+Y*b)/(k*across),weight),mix(y,(Y*c-X*b)/k,weight))
    return (57 if start else 77),warp


def shoulder(name,start,duration):
    r,g=sheet()
    keys=frames(100 if not start else 85,2)
    lamp_overhead(g,keys,start)
    camera=group(g,'near-the-window')
    u=lambda t:push(t+start)
    if not start:
        look=curve([(0,3,-.27),(18,-.38,-.14),(26,-3.2),(38,-2.1),(50,-3.9),(64,-1.7),(91,3.1)])
        swing=curve([(0,-3.2),(13,4.6),(24,-2),(32,3.6),(45,1.8),(57,6),(71,-1.5),(84,1.3)])
        drive=lambda t:-.71*bell(t,-11,7,23)+.64*bell(t,8,28,45)-.56*bell(t,34,51,70)+.98*bell(t,43,65,82)
        dx,dy=0,3
        size,slide,lift=1,821,28
    else:
        look=curve([(0,5.3),(9,1.6,-.69),(20,-3.8),(31,-2.8),(49,-3.9),(68,1.1),(84,2.1)])
        swing=curve([(0,-8.4),(12,5.1),(26,-1.5),(34,5),(46,-.3),(54,3.9),(76,0)])
        drive=lambda t:.82*bell(t,-11,9,24)-.84*bell(t,13,26,44)+.48*bell(t,34,57,77)
        dx,dy=-248,-45
        size,slide,lift=1.43,748,-12
    def project(t):
        return dx-slide*u(t)+5*ramp(t,0,34),dy+lift*u(t)-6*ramp(t,0,38),size+.71*u(t)
    breath=lambda t:1.73*sine(t,96,29)+1.3*sine(t,61,14)
    extend=curve([(0,0),(9 if start else 15,.75,.046),(18 if start else 28,1.05),
                  (33 if start else 44,.97),(63,1)])
    arm(g,start,duration,fit=sleeve_fit(start,project,breath,extend))
    front=group(g,'scarf-and-hoop')
    for layer in (camera,front):
        track(layer,'translate-x',keys,lambda t:project(t)[0],.05)
        track(layer,'translate-y',keys,lambda t:project(t)[1],.05)
        for attr in ['scale-x','scale-y']:
            track(layer,attr,keys,lambda t:project(t)[2],.0003)
        animate(layer,'opacity',[(0,1,'hold'),(61 if start else 82,0)])
    seated(camera,keys,look=look,drive=drive,swing=swing,
           breath=breath,offset=13 if start else 0,amplitude=13.7,extend=extend,front=front)
    seat_front(g,keys,start)
    save(r,name+'.nothing')


def make():
    shoulder("reach",0,206)
    shoulder("second-reach",392,544)


if __name__=='__main__':make()
