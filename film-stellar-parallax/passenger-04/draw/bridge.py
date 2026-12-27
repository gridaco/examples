"""Camera joins around the painted pass. f0 = frame 1896 of the narrated export."""
from math import sin,cos,atan2,hypot,pi,degrees,radians
from pathlib import Path
from os.path import normpath
import xml.etree.ElementTree as ET

shot=Path("orbit")
out=Path(".")
def scene():return ET.Element('scene',width='1920',height='1080',**{'frame-rate':'24'})
def export(tree,f):
    ET.indent(tree)
    ET.ElementTree(tree).write(out/f,encoding='utf-8')
def ease(f,a=0,b=40):
    t=max(0,min(1,(f-a)/(b-a)))
    return t*t*(3-2*t)
def tween(a,b,t):return a+(b-a)*t
def anim(node,attr,values,spl=None):
    for a in node.findall('animate'):
        if a.get('attributeName')==attr:node.remove(a)
    a=ET.Element("animate",attributeName=attr,fill="freeze")
    node.insert(0,a)
    for i,(f,v) in enumerate(values):
        k=ET.SubElement(a,"key",frame=str(f),value=str(round(v,6)))
        if i<len(values)-1:
            k.set("ease","linear" if not spl else "spline")
            if spl:k.set("keySplines",spl)
def track(g,k,fn):
    anim(g,k,[(f,fn(f)) for f in range(41)])
def body(g,x,y,scale):
    track(g,"translate-x",x)
    track(g,"translate-y",y)
    for k in ('scale-x','scale-y'):track(g,k,scale)
def still(g):
    for c in list(g):
        if c.tag=='animate':
            if g.tag=='mesh' and c.get('attributeName')=='points':
                # Preserve UVs. Hold the deformation at the incoming pose.
                del c[2:]
                c[0].set('frame','0')
                c[1].set('frame','40')
                c[1].set('value',c[0].get('value'))
                c[1].attrib.pop('ease',None)
                continue
            g.set(c.attrib['attributeName'],c[0].get("value"))
            g.remove(c)
        else:still(c)
def relocate(g,folder):
    for t in g.iter():
        if 'href' in t.attrib:t.set('href',normpath(folder/t.attrib['href']))
def point(g,f,x,y):
    g.set('translate-x',str(x))
    g.set('translate-y',str(y))
def sequence(g,name,at,src,dur):
    return ET.SubElement(g,'sequence',href=name,begin='0f',dur=f'{dur}f',**{'source-start':src,'translate-x':str(at[0]),'translate-y':str(at[1])})

flight=ET.parse(out/shot/'flight.nothing').getroot()
# The last live brush poses keep playing behind the eyepiece.
for seq in flight.iter('sequence'):seq.set('dur','396f')
export(flight,shot/'flight.nothing')
relocate(flight,shot)
ink=ET.parse(out/shot/'ink.nothing').getroot()
relocate(ink,shot)
for seq in ink.iter('sequence'):seq.set('dur','108f')
for group in ink[:2]:anim(group,"opacity",[(0,1),(72,1),(84,0)])
export(ink,'bearings.nothing')
vx,vy=[float(ink[1].get('translate-'+k)) for k in "xy"]
spline="0.43 0 0.52 1"
# Fly along the two rays. Vega and the optical axis coincide for all 36 frames.
exit=scene()
push=ET.SubElement(exit,"group",id="towards-vega")
cx,cy=960,455
# The nested flight is clipped at its own frame. Keep 32 px of that painting
# beyond the right edge as the eyepiece travels left. The common spline keeps
# the whole push covered and the two ray tips on Vega at every in-between.
zoom=round(max(2.35,(1920-cx+32)/(1920-vx)),6)
for axis,start,end in [('x',vx,cx),('y',vy,cy)]:
    anim(push,'scale-'+axis,[(0,1),(36,zoom)],spline)
    anim(push,'translate-'+axis,[(0,0),(36,end-zoom*start)],spline)
anim(push,'opacity',[(0,1),(12,1),(36,0)])
sequence(push,'orbit/flight.nothing',(0,0),'15s',36)
sequence(push,'bearings.nothing',(0,0),'3s',36)
export(exit,'exit.nothing')

# Follow the first sightline from the little diagram. Bank the orbit around
# the left eye as it becomes Earth. The distant sky continues to move behind it.
opening=scene()
ground,river,dust,exposure,ring,_,_,sol,earth,_,paper=flight
for g in [ground,river,dust,exposure,ring,sol,earth,paper]:still(g)
vega=river.find("group[@id='vega']")
river.remove(vega)
sky=ET.SubElement(opening,'group',id='leaving-the-valley')
sky.extend([ground,river,dust,exposure])
track(sky,'opacity',lambda f:ease(f,0,38))
for g in [river,dust]:
    for k,offset in [('translate-x',-75),('translate-y',102),('rotate',6)]:
        a=float(g.get(k))
        track(g,k,lambda f:a+offset*(1-ease(f)))
opening.append(vega)
startX,startY=398+1200*cos(radians(-18)),637+1200*sin(radians(-18))
endX,endY=951+1.03*(660*cos(radians(-3))+310*sin(radians(-3))),476+1.03*(660*sin(radians(-3))-310*cos(radians(-3)))
X=lambda f:tween(startX,endX,ease(f))
Y=lambda f:tween(startY,endY,ease(f))
body(vega,X,Y,lambda f:tween(1.28,.824,ease(f)))
track(vega,"rotate",lambda f:-3*ease(f))

S=lambda f:tween(398,1154,ease(f,2,40))
T=lambda f:tween(637,494,ease(f))
A=lambda f:tween(398-120*sin(radians(18)),284,ease(f))-108*sin(pi*ease(f))
B=lambda f:tween(637-120*cos(radians(18)),412,ease(f))-90*sin(pi*ease(f))
D=lambda f:hypot(A(f)-S(f),B(f)-T(f))
opening.append(ring)
body(ring,S,T,lambda f:D(f)/300)
track(ring,"scale-y",lambda f:D(f)/300*tween(1,.425,ease(f)))
track(ring,"rotate",lambda f:degrees(atan2(B(f)-T(f),A(f)-S(f))))
track(ring.find(".//stroke"),"stroke-width",lambda f:tween(6.25,.8,ease(f)**.44))
track(ring,"opacity",lambda f:tween(.66,.75,ease(f)))
first=ET.SubElement(opening,'group',id="first-bearing")
track(first,"opacity",lambda f:1-ease(f,19,36))
progress=lambda f:ease(1056+f,1038,1072)
for w,c in [(12,'#91D8FF21'),(3.5,'#91D8FFFF')]:
    line=ET.SubElement(ET.SubElement(first,'shape'),'line',x1='0',x2='1',y1='0',y2='1')
    for a,fn in [('x1',A),('y1',B),('x2',X),('y2',Y)]:track(line,a,fn)
    shape=first[-1]
    stroke=ET.SubElement(shape,"stroke",**{'stroke-width':str(w),'stroke-linecap':'round'})
    trim=ET.SubElement(stroke,'trim',start='0',end='1')
    track(trim,"end",progress)
    ET.SubElement(ET.SubElement(stroke,"paint"),"solid",color=c)
# Keep the diagram's moving pencil point until the blue ray finds Vega.
# These are the two nested discs from the ruler, in the ray's own space.
ruler=ET.parse(out/'the-ruler.nothing')
def diagram(name):
    return ruler.find('.//group[@id="'+name+'"]')
tip=ET.SubElement(first,'group',id='point-on-the-ray')
body(tip,lambda f:tween(A(f),X(f),progress(f)),lambda f:tween(B(f),Y(f),progress(f)),lambda f:1-.23*ease(f,2,15))
tip.extend(diagram('first-bearing-glint').findall('shape'))
track(tip,'opacity',lambda f:1-ease(f,14,21))

# Register each miniature on the full painting. Both keep moving under the
# same camera as daylight falls away from the near side of Earth.
def reveal(parent,name,delay):
    old=ET.SubElement(parent,'group',id=name)
    track(old,'opacity',lambda f:1-ease(f,delay,delay+9))
    return old

opening.append(sol)
body(sol,S,T,lambda f:tween(.85,166/38,ease(f)))
for layer in ('reflected-light','painted-corona'):
    glow=sol.find('group[@id="'+layer+'"]')
    strength=float(glow.get('opacity','1'))
    track(glow,'opacity',lambda f:strength*ease(f,1,11))
small_sun=reveal(sol,'sun-in-the-ruler',1)
sun_print=diagram('sun').find('sequence')
# The ruler has played 1,056 frames at 24 fps at the handover.
sun_print.set('source-start','44s')
sun_print.set('dur','12f')
small_sun.append(sun_print)

opening.append(earth)
body(earth,A,B,lambda f:tween(1,61/35.5,ease(f)))
small_earth=reveal(earth,'earth-in-the-ruler',0)
small_earth.set('rotate',diagram('the-drawing').get('rotate'))
globe=diagram('the-blue-hour')
still(globe)
small_earth.extend([diagram('first-view').find('shape'),globe])

# Let the paper arrive with the Milky Way as the train recedes.
stock=ET.SubElement(opening,'group',id='sky-paper')
track(stock,'opacity',lambda f:ease(f,4,36))
stock.append(paper)
export(opening,'entry.nothing')
