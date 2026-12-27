"""Propagate the character's colours and brushwork through the other setups.

The larger landscapes and the optical construction are the editable cels from
the previous take. Keep the camera and hand lettering. Paint into their native
layers, under the construction lines and in the space of each moving object.
"""
from xml.etree import ElementTree as ET
from .paper import (STOCK,scene,group,el,seq,save,path,patch,oval,grain,linear,radial,
                    animate,track,curve,draw_on,ramp,sine,bell,frames,halo,pivot)


def base(name):
    r=ET.parse(STOCK/(name+'.nothing')).getroot()
    for item in r.iter('image'):
        if item.get('href')=='art/river.png':
            item.set('href','orbit/river.png')
    return r


def find(g,name):
    q=g.find('.//group[@id="'+name+'"]')
    if q is None:raise ValueError(name)
    return q


def finish(r,name):
    if name.startswith('art/'):
        for item in r.iter():
            href=item.get('href','')
            if href.startswith('tips/'):item.set('href','../'+href)
    save(r,name+'.nothing')


def constant():
    from .lake import light
    light(distant=True)


def brass():
    r=base('telescope')
    g=find(r,'brass-lip')
    # Three thin planes of the rim. The white break is a reflection of the
    # window-side lamp. It runs down the near edge as the lens turns to us.
    a=group(g,'enamel')
    p=draw_on(a)
    p('M-395 92 C-451 -157 -273 -416 33 -401 Q-170 -394 -278 -281 Q-421 -127 -395 92Z',
      linear((-406,54),(11,-402),'7628555A','DE593885','FF9240BD','E76F3E53'))
    p('M-395 13 C-399 -198 -244 -377 -27 -400','FF6E37A1',14,'rake',(.02,.71,.87,.49,.06))
    p('M-369 -120 Q-294 -339 -78 -379','FFAA53AD',9,'chalk',(.12,.82,.75,.04))
    p('M-291 -268 Q-203 -357 -109 -376','FFD592',5.8,'edge',(.14,.87,.27))
    p('M-386 91 Q-392 72 -392 41','FF9D6FC9',5,'rake')
    p('M99 -382 Q232 -343 328 -224','9072CD73',7.3,'rake',(.14,.9,.21))
    p('M371 -116 C439 65 341 287 177 352','705AB6A4',11,'rake',(.04,.65,.95,.24))
    p('M328 221 Q261 332 155 365','B2ADFF9B',5,'edge',(.1,.8,.23))
    p('M390 -12 Q393 80 367 142','A393EF',4.1,'chalk',(.12,.67,.04))
    p('M257 297 Q235 315 219 325','C8DFFF',3,'edge',(.16,.83,.11))
    ts=frames(432,3)
    slip=group(g,'reflected-light')
    track(slip,'rotate',ts,curve([(0,49),(10,36,-2.8),(43,-12),(80,-6),(171,-9),
                                 (231,0),(330,-11),(390,-13),(431,-52)]),.03)
    track(slip,'opacity',ts,curve([(0,0),(21,.47),(33,.88),(78,.33),(163,.37),
                                  (228,.47),(271,.36),(372,.42),(409,.76),(431,0)]),.005)
    p=draw_on(slip)
    p("M-360 -161 Q-321 -259 -215 -331","FFB44D",26,"velvet",(.09,.89,.82,.04))
    p("M-337 -201 Q-298 -267 -251 -300","FFC773",11,"chalk",(.07,.93,.11))
    p("M-318 -232 Q-302 -254 -283 -273","FFEBB5",4.4,"edge",(.19,1,.07))
    p("M-335 -214 L-333 -219","FFF6CA",3.3,"edge")
    p("M-284 -277 L-265 -293","FFEB92",2.3,"edge")
    glass=find(r,"glass-wash")
    # Short scumbles on the edge, away from the paths inside the eyepiece.
    cold=group(glass,'refraction')
    track(cold,'rotate',ts,curve([(0,-27),(37,3),(80,1),(360,-4),(431,18)]),.03)
    p=draw_on(cold)
    p("M-109 -354 Q-287 -304 -348 -99 Q-264 -277 -109 -354Z","6B7AFB39")
    p("M-307 -211 Q-270 -285 -164 -332","8DD1FF50",14,"rake",(.05,.85,.14))
    p("M225 -256 Q310 -198 349 -64 Q328 -201 225 -256Z","565ED045")
    p("M-335 148 Q-295 259 -123 326","704EDA67",19,"rake",(.12,.87,.04))
    p("M-332 107 Q-294 253 -129 321","798AED7C",5,"rake",(.03,.86,.1))
    p("M-147 317 Q61 350 256 175 Q153 303 -147 317Z","5F64DE27")
    # Slightly more saturated blue in the shadow of the lens.
    palette={'#142960E8':'#1C337CE8','#0F2259D1':'#182575DF','#061137BE':'#0F124FCD'}
    for stop in glass.iter('stop'):
        c=stop.get('stop-color')
        if c in palette:stop.set('stop-color',palette[c])
    finish(r,'telescope')


def passenger_window(parent,x,y,scale,*,detail):
    """The lit compartment is the second one from the tail in all three views."""
    a=group(parent,'the-second-car',x=x,y=y,scale=scale)
    p=draw_on(a)
    p("M-7.4 -6.6 Q-6 -7.5 1 -7.3 L7 -7 L7 7 L-7 7Z",
      linear((-4,-4),(6,5),'FFCE73','FFE5A8','FF9858'))
    p("M-7 7 L-7 2 Q-6 1 -4 1 C-7 0 -5 -4 -2 -3 Q1 -3 1 -1 "
      "Q2 .4 0 1.3 L2 4 L3 7Z","311431")
    p("M-6 6 Q-5 1 0 2 L-1 4Z","F34621")
    p("M-.4 2 Q2 1 2.5 6 L0 6Z","FFD58E")
    p("M-6.9 5 L6.7 5 L7.1 8 L-7 8Z","702C35")
    if detail:
        p("M-6.3 -7 L7.5 -7 L7.5 -3 L-6.7 -5Z","FF8B38B8")
        p("M-5 0 Q-4 -3 0 -2","663252",.81)
        p("M5 5 L4.5 .9","9E453D",.79)
        p("M2.6 1 Q2.4 -1 4.6 -1 Q7 -1 6.4 1Z","FFFBE2")
    halo(a,3,-1,15,'FFAE495A',.34)
    return a


def underneath():
    valley=base('art/viaduct-valley')
    sky=find(valley,'ultramarine')
    find(valley,'sky-grain').set("opacity",".59")
    p=draw_on(sky)
    p("M-45 771 C291 720 363 892 573 797","4A51AB30",47,"rake",(.17,.63,.08))
    p("M-34 769 Q148 744 341 810 Q170 767 -34 769Z","647CD823")
    p("M1438 842 C1668 839 1852 721 2087 734","7559BE2B",57,"rake",(.05,.87,.19))
    p("M1619 844 Q1798 798 1952 750","5855C244",13,"chalk",(.1,.82,.35))
    # The tone follows each ridge, under the near silhouette.
    q=draw_on(find(valley,'the-pass'))
    q("M518 989 Q704 912 879 955 Q713 926 518 989Z","7475C681")
    q("M566 973 Q708 912 879 957","8472BA7F",11,"chalk",(.08,.8,.13))
    q("M1190 946 Q1260 973 1380 982 Q1265 989 1190 946Z","6659B570")
    q("M1550 985 C1768 934 1874 892 2093 933","7E70C28C",17,"rake",(.12,.73,.75,.06))
    q=draw_on(find(valley,'foothills'))
    q("M-32 942 Q98 877 279 952 Q98 903 -32 942Z","726CD449")
    q("M492 1003 Q636 939 767 985 Q662 965 492 1003Z","5F5ABB5C")
    q("M1551 956 Q1763 978 1893 938","6354AA75",17,"rake",(.21,.81,.1))
    finish(valley,'art/viaduct-valley')
    r=base('art/viaduct')
    train=find(r,'the-six-carriages')
    car=train.find('group[@translate-x="104"]')
    for item in list(car.findall("shape")):
        if (item.find('path') is not None and item[0].get('d','').startswith('M48 -15 C48')):
            car.remove(item)
    passenger_window(car,51.5,-19,.49,detail=False)
    finish(r,'art/viaduct')


def across():
    r=base('down-the-line')
    sky=find(r,'the-long-night')
    p=draw_on(sky)
    # Folds that turn with the hills. Strong shapes beneath the loose brush.
    p("M-21 448 C402 432 807 576 1270 515 Q619 543 -24 470Z","D07A803B")
    p("M-22 437 Q206 468 419 459","FF9F7B64",12,"rake",(.11,.58,.07))
    p("M1391 494 C1511 453 1797 409 2001 434","B569AE47",32,"rake",(.03,.93,.34))
    p("M1535 464 Q1735 417 1841 439","F2A18D51",11,"chalk",(.17,.72,.21))
    p=draw_on(find(r,'high-pass'))
    p("M-43 602 Q165 440 473 548 Q220 503 -43 602Z","7C7AC449")
    p("M1349 572 Q1683 343 2114 495 Q1698 380 1349 572Z","6A63B34F")
    p("M1398 570 Q1745 375 2052 488","AC88B489",8,"rake",(.07,.79,.06))
    p=draw_on(find(r,'blue-hills'))
    p("M-77 480 Q302 575 614 622 Q393 611 -77 480Z","6573BC67")
    p("M181 586 Q394 610 529 691 Q364 636 181 586Z","252F7646")
    p("M1618 664 Q1902 505 2264 520 Q2003 540 1618 664Z","797BC053")
    p("M1019 601 Q1091 561 1329 623","6768B473",16,"rake",(.08,.92,.06))
    car=find(r,'carriages').find('group[@translate-x="-1001"]')
    passenger_window(car,121.4,-41.6,1,detail=True)
    finish(r,'down-the-line')


def afterglow():
    r=base('one-window')
    # A final stroke of warmth in the valley. Let the mountains turn indigo.
    p=draw_on(find(r,'the-pass'))
    p("M317 819 C478 773 650 788 902 806","F3986848",13,"rake",(.11,.86,.13))
    p("M906 814 Q1133 763 1267 720","6858B456",21,"rake",(.13,.95,.17))
    p("M211 808 L408 843 L273 835Z","575DB267")
    p=draw_on(find(r,'the-bank'))
    p("M-19 706 Q132 727 178 863 Q113 750 -19 706Z","353D857A")
    p("M1080 983 Q1175 788 1355 790 Q1166 840 1080 983Z","28236387")
    p("M1460 745 Q1630 663 1770 670 Q1631 689 1460 745Z","342D7566")
    p("M1560 705 Q1681 661 1761 672","665AAC6B",10,"rake",(.15,.89,.09))
    train=find(r,'night-train')
    window=group(train,'the-second-car',x=-252,y=-10)
    track(window,'opacity',frames(184,3),curve([(0,.13),(28,.33),(59,.88),(75,.25),(107,.38),(128,.16),(153,.10)]),.01)
    p=draw_on(window)
    p("M-26 0 L24 0","FFC0737A",11,"velvet",(.05,.67,.07))
    p("M-9 0 L6 0","FFD48A",4,"rake",(.15,.85,.17))
    oval(window,0,0,1.9,2,'FFF6C3')
    halo(window,0,-1,24,"FF7E3158",.33)
    finish(r,'one-window')


def make():
    constant()
    brass()
    underneath()
    across()
    afterglow()
