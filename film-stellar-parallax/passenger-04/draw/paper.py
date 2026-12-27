"""Small drawing vocabulary for Nothing 0.9.10.

All figure drawings are in pencil units on an 836 x 470.25 field. Controls
sampled here are written as editable path and transform keys in the film.
"""
from __future__ import annotations

import math
import re
import xml.etree.ElementTree as ET
from bisect import bisect_right
from fractions import Fraction
from functools import lru_cache
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
FILM = ROOT / "film"
STOCK = ROOT / "source"
W, H = 836, 470.25
K = 1920 / W
SEC = 24


def fmt(v):
    if isinstance(v, str):
        return v
    if isinstance(v, tuple):
        return " ".join(map(fmt, v))
    v = round(v, 3)
    if not math.isfinite(v):
        raise ValueError(v)
    return str(int(v)) if v == int(v) else str(v)


def el(parent, tag, **attrs):
    return ET.SubElement(parent, tag, {k.replace("_", "-"): fmt(v)
                                      for k,v in attrs.items() if v is not None})


def scene(width=1920, height=1080):
    return ET.Element("scene", {"width":str(width), "height":str(height), "frame-rate":"24"})


def sheet():
    root = scene()
    return root, group(root, scale=K)


def save(root, dst):
    dst = FILM / dst
    dst.parent.mkdir(parents=True,exist_ok=True)
    ET.indent(root)
    ET.ElementTree(root).write(dst,encoding="utf-8")


def mix(a,b,t):
    return a+(b-a)*t


def clip(t):
    return min(1.,max(0.,t))


def smooth(t):
    t=clip(t)
    return t*t*(3-2*t)


def ramp(x,lo,hi):
    return smooth((x-lo)/(hi-lo))


def bell(x,lo,peak,hi):
    return ramp(x,lo,peak)*ramp(x,hi,peak)


def curve(keys):
    """Cubic Hermite through frame,value or frame,value,slope keys.

    Explicit handles can carry speed across a pose. A zero tangent is a settle.
    """
    if isinstance(keys,(int,float)):
        return lambda t: keys
    ts = [k[0] for k in keys]
    assert all(x<y for x,y in zip(ts,ts[1:])), keys

    def sample(t):
        i=bisect_right(ts,t)
        if i==0: return keys[0][1]
        if i==len(ts): return keys[-1][1]
        a,b=keys[i-1],keys[i]
        period=b[0]-a[0]
        u=(t-a[0])/period
        return (mix(a[1],b[1],u*u*(3-2*u)) +
                (a[2] if len(a)>2 else 0)*period*u*(1-u)**2 -
                (b[2] if len(b)>2 else 0)*period*u*u*(1-u))
    return sample


def sine(f,period,offset=0):
    return math.sin(math.tau*(f-offset)/period)


def word(value):
    return ("#"+value.lstrip("#")+"FF")[:9]


def linear(start,end,*colors):
    return ("linear", (*start,*end), colors)


def radial(center,r,*colors):
    return ("radial", (*center,r), colors)


def paint(parent,color):
    p=el(parent,"paint")
    if isinstance(color,str):
        if color.endswith(".png"):
            return el(p,"image",href=color,preserveAspectRatio="xMidYMid slice")
        return el(p,"solid",color=word(color))
    kind,coord,stops=color
    names=("x1","y1","x2","y2") if kind=="linear" else ("cx","cy","r")
    g=el(p,"gradient",type=kind,gradientUnits="userSpaceOnUse",**dict(zip(names,coord)))
    for i,v in enumerate(stops):
        pos,c=v if isinstance(v,tuple) else (i/(len(stops)-1),v)
        el(g,"stop",offset=pos,stop_color=word(c))
    return g


def animate(node,attr,values,ease="linear",loop=None):
    """NCF playback, with all offsets local to this scene."""
    if isinstance(values,(float,str,int)):
        node.set(attr,fmt(values))
        return
    values=list(values)
    if not values: return
    if values[0][0] > 0:
        values.insert(0,(0,values[0][1],"hold"))
    node.set(attr,fmt(values[0][1]))
    if all(v[1]==values[0][1] for v in values): return
    a=el(node,"animate",attributeName=attr,fill="freeze",repeatCount=loop)
    for i,k in enumerate(values):
        typ=k[2] if len(k)>2 else ease
        if i==len(values)-1: typ=None
        sp=typ if isinstance(typ,tuple) else None
        el(a,"key",frame=k[0],value=k[1],ease="spline" if sp else typ,keySplines=sp)
    return a


def simplify(keys,tol):
    """Remove in-betweens within tol of a linear exposure in each axis."""
    def sub(lo,hi):
        if hi-lo<2: return [lo]
        f0,a=keys[lo]
        f1,b=keys[hi]
        best=tol
        mid=None
        for i in range(lo+1,hi):
            tm,v=keys[i]
            t=(tm-f0)/(f1-f0)
            if isinstance(v,(int,float)):
                diff=abs(mix(a,b,t)-v)
            else:
                diff=max(abs(mix(w,x,t)-y) for w,x,y in zip(a,b,v))
            if diff>best: best,mid=diff,i
        return [lo] if mid is None else sub(lo,mid)+sub(mid,hi)
    if len(keys)<3:return keys
    return [keys[i] for i in sub(0,len(keys)-1)+[len(keys)-1]]


def track(node,attr,times,value,tol=.02):
    keys=[(i,float(value(i))) for i in times]
    animate(node,attr,simplify(keys,tol))


def group(parent,name=None,x=0,y=0,scale=1,angle=0,opacity=1,sy=None):
    return el(parent,"group",id=name, translate_x=x if x else None,translate_y=y if y else None,
              scale_x=scale if scale!=1 else None,
              scale_y=sy if sy is not None else scale if scale!=1 else None,
              rotate=angle if angle else None,opacity=opacity if opacity!=1 else None)


def pivot(parent,name,center,times,dx=0,dy=0,angle=0,scale=1,sy=None):
    """Use a local pivot, holding paint in the form's own coordinates."""
    cx,cy=center
    a=group(parent,name)
    def place(key,c,v,tol):
        if callable(v): track(a,key,times,lambda t:c+v(t),tol)
        elif v+c!=(1 if key.startswith("scale") else 0):
            a.set(key,fmt(c+v))
    place("translate-x",cx,dx,.03)
    place("translate-y",cy,dy,.03)
    place("rotate",0,angle,.005)
    place("scale-x",0,scale,.00015)
    place("scale-y",0,scale if sy is None else sy,.00015)
    return group(a,x=-cx,y=-cy)


def seq(parent,href,start=0,dur=4800,offset=0,x=0,y=0,scale=1,sy=None):
    return el(parent,"sequence",href=href,begin=f"{start}f",dur=f"{dur}f",source_start=f"{Fraction(offset,24)}s",
              translate_x=x,translate_y=y,scale_x=scale,scale_y=scale if sy is None else sy)


def patch(parent,x,y,w,h,c,opacity=1):
    s=el(parent,"shape",translate_x=x,translate_y=y,opacity=opacity if opacity!=1 else None)
    el(s,"rect",width=w,height=h,anchor_u=0,anchor_v=0)
    if not isinstance(c,str):
        kind,coord,colors=c
        shifted=tuple(value - ((x,y)[i%2] if i<2 or kind=="linear" else 0)
                      for i,value in enumerate(coord))
        c=(kind,shifted,colors)
    paint(el(s,"fill"),c)
    return s


def oval(parent,x,y,a,b,c,angle=0,opacity=1):
    s=el(parent,"shape",translate_x=x,translate_y=y,rotate=angle if angle else None,opacity=opacity)
    el(s,"ellipse",rx=a,ry=b)
    paint(el(s,"fill"),c)
    return s


def halo(parent,x,y,r,c,opacity=1):
    code=word(c)
    a=int(code[7:],16)
    fade=[(pos,code[1:7]+f"{round(a*factor):02X}") for pos,factor in (
        (0,1),(.19,.82),(.4,.49),(.61,.215),(.81,.05),(1,0))]
    return oval(parent,x,y,r,r,radial((0,0),r,*fade),opacity=opacity)


# Small absolute path grammar. All control vertices have a corresponding
# vertex in each breakdown, allowing the player to interpolate in camera.
@lru_cache(maxsize=12000)
def parse(d):
    tokens=re.findall(r"[MLQCZ]|-?(?:\d*\.)?\d+", d)
    form=[]
    pts=[]
    for t in tokens:
        if t in ("M","L","Q","C","Z"):
            form.append((len(pts),t))
        else:
            pts.append(float(t))
    if len(pts)%2 or not form or form[0][1]!="M":
        raise ValueError(d)
    return tuple(form),tuple(pts)


def pathtext(form,xy):
    z=[]
    j=0
    for i,v in enumerate(xy):
        while j<len(form) and form[j][0]==i:
            z.append(form[j][1]); j+=1
        z.append(fmt(v))
    return " ".join(z+[t[1] for t in form[j:]])


def realkeys(d,times=None,warp=None,tol=.12):
    if isinstance(d,str) and warp is None:
        return d
    data=[]
    proto=None
    for t in times:
        item=d(t) if callable(d) else d
        if isinstance(item,str): form,xy=parse(item)
        else: form,xy=item
        if proto is not None:
            assert (form,len(xy))==proto,(item,t)
        proto=form,len(xy)
        if warp is not None:
            xy=tuple(k for x,y in zip(xy[::2],xy[1::2]) for k in warp(t,x,y))
        data.append((t,xy))
    return [(t,pathtext(proto[0],v)) for t,v in simplify(data,tol)]


def between(a,b,t):
    fa,p=parse(a)
    fb,q=parse(b)
    assert fa==fb and len(p)==len(q),(a,b)
    return fa,tuple(mix(x,y,t) for x,y in zip(p,q))


def path(parent,d,c=None,*,times=None,warp=None,opacity=1,w=0,
         brush=None,profile=None,cap="round",tol=.12):
    s=el(parent,"shape",opacity=opacity if opacity!=1 else None)
    p=el(s,"path")
    animate(p,"d",realkeys(d,times,warp,tol))
    if c is None: return s
    if w:
        k=el(s,"stroke",stroke_width=w,stroke_linecap=cap,stroke_linejoin="round",
             stroke_profile_widths=profile if brush else None)
        paint(k,c)
        if brush: el(k,"brush",href=f"tips/{brush}.png",type="stretch")
    else:
        paint(el(s,"fill"),c)
    return s


def masked(parent,d,**kw):
    a=group(parent)
    path(el(a,"mask",type="geometry"),d,**kw)
    return a


def grain(parent,x,y,w,h,amt=.7,tip="tooth"):
    return patch(parent,x,y,w,h,f"tips/{tip}.png",amt)


def draw_on(parent,times=None,warp=None,tol=.12):
    """Bind both line and fill to the same local contour animation."""
    def draw(d,c=None,w=0,brush=None,profile=None,op=1):
        return path(parent,d,c,times=times,warp=warp,tol=tol,w=w,brush=brush,profile=profile,opacity=op)
    return draw


def dry(parent,d,w,c,**kw):
    return path(parent,d,c,w=w,brush="chalk",profile=(.1,.72,1,.6,.08),**kw)


def frames(duration,step=1):
    return sorted({*range(0,duration,step),duration-1})
