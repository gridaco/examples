"""Measure the exported curves, not just the source poses.

Run with Python and Shapely after building the cut. Tests are geometric
regression checks. The final call about the acting is made in playback.
"""
from bisect import bisect_right
from functools import lru_cache
from math import hypot, sin, cos, radians
import xml.etree.ElementTree as ET
from shapely.geometry import Polygon, Point, LineString, box
from shapely import affinity
from shapely.validation import explain_validity
from draw.paper import FILM, K, parse, mix
from draw.gesture import pose, IPD, FOCAL, REACH, NEAR, LAST
from draw.lake import axis
from draw.measure import TARGET, ORIGIN, BASELINE, REACH as DRAWN_REACH


@lru_cache(None)
def keys(node,attribute):
    a=node.find(f'animate[@attributeName="{attribute}"]')
    if a is None:return None
    return tuple(float(k.get('frame')) for k in a),tuple(k.get('value') for k in a),tuple(k.get('ease') for k in a)


def value(node,attribute,frame):
    a=keys(node,attribute)
    geometry=attribute=='d'
    def convert(v):return parse(v) if geometry else float(v)
    if not a:
        return convert(node.get(attribute,'1' if attribute.startswith('scale') else '0'))
    times,v,patterns=a
    i=bisect_right(times,frame)
    if i==len(v):return convert(v[-1])
    if i==0:return convert(v[0])
    j=i-1
    if patterns[j]=='hold':return convert(v[j])
    assert patterns[j]=="linear",(attribute,patterns[j])
    u=(frame-times[j])/(times[i]-times[j])
    av=convert(v[j]); bv=convert(v[i])
    if not geometry:return mix(av,bv,u)
    assert av[0]==bv[0]
    return av[0],tuple(mix(a,b,u) for a,b in zip(av[1],bv[1],strict=True))


@lru_cache(maxsize=4000)
def outline(data):
    commands,pts=data
    xy=[]
    for k,letter in commands:
        if letter=='Z':continue
        if letter in ('M','L'):
            xy.append(pts[k:k+2])
        else:
            origin=xy[-1]
            for i in range(1,13):
                t=i/12; b=1-t
                if letter=='Q':
                    xy.append(tuple(b*b*origin[j]+2*b*t*pts[k+j]+t*t*pts[k+2+j] for j in (0,1)))
                else:
                    xy.append(tuple(b**3*origin[j]+3*b*b*t*pts[k+j]+3*b*t*t*pts[k+j+2]+t**3*pts[k+j+4] for j in (0,1)))
    return Polygon(xy)


def parent_transform(poly,node,t):
    x,y=[value(node,'translate-'+a,t) for a in 'xy']
    rx,ry=[value(node,'scale-'+a,t) for a in 'xy']
    a=radians(value(node,'rotate',t))
    return affinity.affine_transform(poly,[rx*cos(a),-ry*sin(a),rx*sin(a),ry*cos(a),x,y])


def shot(name,first,length):
    root=ET.parse(FILM/(name+'.nothing')).getroot()
    arm=root.find('.//group[@id="measuring-hand"]/..')
    hand=arm.find('group[@id="measuring-hand"]')
    palm=hand.find('group/mask/shape/path')
    digits=('index','middle','ring','little')
    fingers=[hand.find(f'group[@id="{q}"]/group/mask/shape/path') for q in digits]
    nails=[hand.find(f'.//group[@id="nail-{q}"]/shape/path') for q in digits]
    thumbnail=hand.find('group[@id="thumbnail"]')
    shape=thumbnail.findall('shape/path')[1]
    sleeve=arm.find('group[@id="linen"]')
    cloth=ET.parse(FILM/'cream.nothing').find('group/group/mask/shape/path')
    assert cloth is not None
    sleeve_base=outline(value(cloth,'d',0))
    crop=sleeve.find('group/mask/shape/path')
    curved=sleeve.find('group[@id="joined-sleeve"]/group/mask/shape/path')
    largest_sliver=0
    issues={}
    for t in range(length):
        f=first+t
        def require(test,kind):
            if not test:
                issues.setdefault(kind,[]).append(f)
        trace=outline(value(palm,'d',t))
        require(trace.is_valid,'contour '+explain_validity(trace))
        if not trace.is_valid:continue
        cuticle=parent_transform(outline(value(shape,'d',t)),thumbnail,t)
        require(cuticle.is_valid and trace.contains(cuticle),'thumbnail')
        require(cuticle.contains(Point(0,0)),'registration')
        garment=outline(value(curved,'d',t)) if curved is not None else sleeve_base
        require(garment.is_valid,'elbow '+explain_validity(garment))
        if not garment.is_valid:continue
        if crop is not None:garment=garment.intersection(outline(value(crop,'d',t)))
        garment=parent_transform(garment,sleeve,t)
        require(garment.is_valid and garment.intersects(trace),'cuff')
        # The two cut vertices at the lower edge are under the cuff.
        commands,v=value(palm,'d',t)
        base=LineString([v[i:i+2] for i,k in commands if k=='L'])
        require(garment.buffer(.03).covers(base),'wrist seam')
        combined=trace.union(garment)
        for j,finger in enumerate(fingers):
            q=outline(value(finger,'d',t))
            require(q.is_valid,'finger outline')
            nail=outline(value(nails[j],'d',t))
            require(nail.is_valid and q.contains(nail),'outside nail '+digits[j])
            # The left contour belongs to the bent joint. The tips and
            # the free edges of the nails turn behind the thumb on the right.
            exposed=q.difference(combined)
            sliver=nail.difference(combined)
            require(trace.contains(Point(max(nail.exterior.coords))),
                    'exposed fingertip '+digits[j])
            require(nail.difference(trace).area<.26*nail.area,'full plate '+digits[j])
            require(sliver.area<=.09*exposed.area+.01,'wide nail '+digits[j])
            if sliver.area>.1:
                require(sliver.distance(trace)<.01,'isolated nail '+digits[j])
            if name=='second-reach' and f==851 and j<2:
                require(sliver.area>.015*exposed.area,'missing nail edge '+digits[j])
            if name=='second-reach' and 874<=f<=912:
                require(sliver.area<.1,'nail visible through turn '+digits[j])
            largest_sliver=max(largest_sliver,sliver.area/max(exposed.area,1))
            require(q.intersection(trace).area>q.area*.095,'floating digit '+str(j))
            combined=combined.union(q)
        require(combined.geom_type=='Polygon' and not combined.interiors,'gaps')
        if name in ('reach','second-reach','last-time'):
            tip=parent_transform(Point(0,0),arm,t)
            a=pose(f)
            require(hypot(tip.x-a.x,tip.y-a.y)<.04,'sightline')
            star=Point(*axis(f)[:2])
            target=parent_transform(cuticle,arm,t)
            if f in [*range(107,121),*range(584,644),*range(731,860),*range(930,936),*range(LAST+82,LAST+120)]:
                require(target.buffer(1).covers(star),'Vega alignment')
            if f in (132,659,873):
                shift=(star.x-tip.x)*K
                exact=FOCAL*IPD/(NEAR if f==873 else REACH)
                print(f'  f{f} shift {shift:.2f}px, ideal {exact:.1f}px')
                require(abs(shift-exact)<2,'optical shift')
        if name=='lift' and 60<=t<93:
            tip=parent_transform(Point(0,0),arm,t)
            require(hypot(tip.x-TARGET[0],tip.y-TARGET[1])<.03,'meeting point')
    for k,i in issues.items():print(f'  {name} {k}: {len(i)} frames, {i[0]}..{i[-1]}')
    print(f'{name}: {length} drawings, maximum visible nail share {largest_sliver:.1%}, {len(issues)} flags.')
    return issues


def projected(root):
    parents={c:e for e in root.iter() for c in e}
    def get(path,t):
        node=path
        poly=outline(value(node,'d',t))
        while node in parents:
            node=parents[node]
            poly=parent_transform(poly,node,t)
        return poly
    return get


def check_join():
    """Read the shoulder, front scarf and wrist in the same camera space."""
    gate=box(0,0,1920,1080)
    for name,lo,hi in [('reach',0,60),('second-reach',12,30)]:
        root=ET.parse(FILM/(name+'.nothing')).getroot()
        shape=projected(root)
        upper=root.find('.//group[@id="joined-sleeve"]/group/mask/shape/path')
        lower=root.find('.//group[@id="over-the-shoulder"]/group/mask/shape/path')
        back=root.find('.//group[@id="jacket"]/shape/path')
        layers=list(root.find('group'))
        def layer(identifier):
            return layers.index(root.find(f'group/group[@id="{identifier}"]'))
        assert layer('near-the-window')<layer('reach')<layer('scarf-and-hoop')<layer('moquette')
        for t in range(lo,hi+1):
            cloth=shape(upper,t)
            collar=shape(lower,t).intersection(gate)
            assert cloth.intersection(shape(back,t)).area>150000, (name,t,'armhole')
            assert collar.area and cloth.intersection(collar).area>.12*collar.area, (name,t,'overlap')
        print(f'{name} shoulder: projected contact through frames {lo}–{hi}.')


def check_eyes():
    """Read back the animated masks. A shut eye should never reveal its fill."""
    for scene, length, eyes in [
        ("a-thought", 86, {"close-eye": [(27,48)], "far-eye": []}),
        ("in-the-pane", 100, {"watch": [(16,18)]})
    ]:
        root=ET.parse(FILM/(scene+'.nothing')).getroot()
        for name,holds in eyes.items():
            eye=root.find('.//group[@id="'+name+'"]')
            level=eye.find('group')
            aperture=level.find('mask/shape/path')
            iris=level.find('group[@id="'+name+'-iris"]')
            shut={f for a,b in holds for f in range(a,b+1)}
            for t in range(length):
                shape=outline(value(aperture,'d',t))
                assert shape.is_valid, (scene,name,'lid contour',t)
                if t in shut:
                    assert value(level,'opacity',t)==0, (scene,name,'light leak',t)
                if scene=='a-thought':
                    assert (value(level,'opacity',t)==0)==(t in shut), (name,'closure',t)
                    if name=='far-eye':
                        assert shape.area>3500 and value(level,'opacity',t)==1, ('other eye',t)
                    if t>=18:
                        assert abs(value(iris,'translate-x',t)-(24 if name=='close-eye' else 20))<2
                        assert abs(value(iris,'translate-y',t)+15)<2
                if shape.area>910:
                    center=Point(value(iris,'translate-x',t),value(iris,'translate-y',t))
                    assert shape.distance(center)<17, (scene,name,'gaze',t)
            print(f'{scene} {name}: {length} apertures, {len(shut)} shut, no leaks.')
        if scene=='a-thought':
            shape=projected(root)
            face=root.find('.//group[@id="lift"]/../mask/shape/path')
            collar=root.find('.//group[@id="cowl"]/group/mask/shape/path')
            brow=root.find('.//group[@id="brow-far"]/group/shape/path')
            smile=root.find('.//group[@id="answer"]/shape/path')
            shine=root.find('.//group[@id="in-the-iris"]')
            for t in range(length):
                skin=shape(face,t)
                assert skin.distance(shape(collar,t))>20, ('chin clearance',t)
                assert skin.covers(shape(brow,t)),('brow outside temple',t)
                assert shape(smile,t).is_valid and skin.covers(shape(smile,t)),('lip contour',t)
            assert max(range(length),key=lambda t:value(shine,'opacity',t))==39


def check_return():
    """Follow Vega through the actual camera transforms on either side of the insert."""
    from draw.lake import SX, SY, LAST_X, LAST_Y
    root=ET.parse(FILM/'this-window.nothing').getroot()
    parents={child:parent for parent in root.iter() for child in parent}
    star=root.find('.//group[@id="twenty-five-years"]')
    shifts=[]
    target=Point(LAST_X*K,LAST_Y*K)
    for t in [*range(240),*range(408,480)]:
        point=Point(SX,SY)
        g=star
        while g.tag!='scene':
            point=parent_transform(point,g,t)
            g=parents[g]
        shifts.append(target.distance(point))
    assert max(shifts)<3, 'Vega wanders off the mark'
    print(f'Window: maximum displacement of Vega {max(shifts):.2f}px, including rail movement.')


def check_cup():
    """Follow the reflected features and the sightline through the moving water."""
    from draw.lake import LAST_X, LAST_Y, END
    from draw.cup import LENGTH
    # The early edit moves the insert. It should never appear twice.
    for folder,start,count in [(FILM,END,LENGTH),(FILM/'coffee-before',3544,48),
                               (FILM/'window-seat',None,0)]:
        lines=(folder/'composition.timeline').read_text().splitlines()
        shots=[line.replace('../','') for line in lines if 'the-cup.nothing' in line]
        markers=[line.split('"')[0].strip() for line in lines if line.startswith('marker cup ')]
        if count:
            assert shots==[f'[{start},{start+count}) V1 the-cup.nothing'], folder
            assert markers==[f'marker cup range [{start}f,{start+count}f)'], folder
        else:
            assert not shots and not markers, folder
        if folder!=FILM:
            assert f'[{END},{END+LENGTH}) V1 ../this-window.nothing in 408' in lines, folder
    root=ET.parse(FILM/'the-cup.nothing').getroot()
    project=projected(root)
    parents={child:parent for parent in root.iter() for child in parent}
    handle=root.find('.//group[@id="porcelain"]//mask/shape/path')
    water=root.find('.//group[@id="black-coffee"]/mask/shape/path')
    head=root.find('.//group[@id="mirrored-profile"]/mask/shape/path')
    eye=root.find('.//group[@id="still-looking"]/group/mask/shape/path')
    star=root.find('.//group[@id="in-the-cup"]')
    target=Point(LAST_X*K,LAST_Y*K)
    offsets=[]
    for t in range(LENGTH):
        surface,face,white=(project(p,t) for p in (water,head,eye))
        assert surface.is_valid and face.is_valid and white.is_valid, ('ripple',t)
        assert surface.contains(face) and face.contains(white), ('reflection',t)
        assert project(handle,t).bounds[0]>40, ('cropped handle',t)
        point=Point(0,0)
        node=star
        while node in parents:
            point=parent_transform(point,node,t)
            node=parents[node]
        assert surface.contains(point), ('Vega outside the cup',t)
        offsets.append(target.distance(point))
    # The train jolts the reflection between the cuts. Both edits need
    # to come to rest on the same point as the view out of the window.
    seams=[offsets[i] for i in (0,47,71)]
    assert max(seams)<3 and 5<max(offsets)<20, ('star registration',seams)
    print(f'Coffee: {LENGTH} reflected poses, maximum offset at cuts {max(seams):.2f}px.')


def check_bank():
    """Keep the first sightline attached while the camera turns into the orbit."""
    entry=ET.parse(FILM/'entry.nothing')
    flight=ET.parse(FILM/'orbit/flight.nothing')
    def location(doc,body,t):
        node=doc.find('.//group[@id="'+body+'"]')
        point=parent_transform(Point(0,0),node,t)
        if body=='vega' and doc is flight:
            point=parent_transform(point,doc.find('group[@id="the-river"]'),t)
        return point
    assert location(entry,'sol',0).distance(Point(*ORIGIN))<.01
    assert location(entry,'vega',0).distance(Point(*TARGET))<.01
    assert abs(location(entry,'earth',0).distance(Point(*ORIGIN))-BASELINE/2)<.01
    for body in ['sol','earth','vega']:
        assert location(entry,body,40).distance(location(flight,body,0))<.01, body
    for name,start,end in [('sun-in-the-ruler',1,0),('earth-in-the-ruler',1,0),('sky-paper',0,1)]:
        node=entry.find('.//group[@id="'+name+'"]')
        levels=[value(node,'opacity',t) for t in range(41)]
        assert levels[0]==start and levels[-1]==end
        assert all(0<=(b-a)*(end-start)<.18 for a,b in zip(levels,levels[1:])), name
    print('Orbit: Earth, Sun and Vega registered. Planet paint and paper change gradually.')


def check_lens():
    """The lens, the outgoing rays and the moving sky must stay registered."""
    sky=ET.parse(FILM/'exit.nothing').find('group[@id="towards-vega"]')
    lens=ET.parse(FILM/'telescope.nothing').find('.//group[@id="the-eyepiece"]')
    star=ET.parse(FILM/'bearings.nothing').find('group[@id="find-vega"]')
    # With a shared monotone easing, the edges and centre move between their
    # two endpoint values. Coverage at both keys implies coverage throughout.
    for axis,size in [('x',1920),('y',1080)]:
        location='translate-'+axis
        anchor=float(star.get(location))
        tracks=[node.find(f'animate[@attributeName="{key}"]') for node,key in
                ((sky,'scale-'+axis),(sky,location),(lens,location))]
        for track in tracks:
            assert [int(key.get('frame')) for key in track]==[0,36]
            assert track[0].get('ease')=='spline'
            assert track[0].get('keySplines')==tracks[0][0].get('keySplines')
        _,a,_,b=map(float,tracks[0][0].get('keySplines').split())
        assert 0<=a<=b<=1
        for i in range(2):
            scale,offset,centre=[float(track[i].get('value')) for track in tracks]
            assert offset<=0 and offset+scale*size>=size, (axis,i,'sky edge')
            assert abs(anchor*scale+offset-centre)<.002, (axis,i,'lens alignment')
    print('Telescope: full sky coverage through the push, Vega on the optical axis.')


def main():
    assert DRAWN_REACH/BASELINE==REACH/IPD==5
    flags=[]
    for args in [('reach',0,206),('second-reach',392,544),('last-time',LAST,168),
                 ('lift',936,116),('diagram-hand',0,1)]:
        flags.extend(shot(*args))
    if flags:raise SystemExit('Review flagged frames.')
    check_join()
    check_eyes()
    check_return()
    check_cup()
    check_bank()
    check_lens()
    print('All drawing and baseline checks passed.')


if __name__=='__main__':main()
