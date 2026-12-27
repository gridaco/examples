"""Make original pigment deposits at film resolution. No scans or frame textures."""
from pathlib import Path
import numpy as np
from PIL import Image
from .paper import FILM


def field(rng,size,sx,sy,dy=0):
    h,w=size
    sx,sy=max(1,sx),max(1,sy)
    gh,gw=int(h//sy)+4,int(w//sx)+4
    grid=rng.standard_normal((gh,gw)).astype('f')
    u=np.arange(w,dtype='f')/sx+1
    v=(np.arange(h,dtype='f')[:,None]+dy)/sy+1
    v=np.clip(v,.01,gh-1.01)
    x=u.astype('i')
    y=v.astype('i')
    u=u-x; v=v-y
    u=u*u*(3-2*u); v=v*v*(3-2*v)
    return ((1-v)*(grid[y,x]+u*(grid[y,x+1]-grid[y,x]))+
         v*(grid[y+1,x]+u*(grid[y+1,x+1]-grid[y+1,x]))).astype('f')


def deposit(name,img):
    dest=FILM/'tips'/f'{name}.png'
    dest.parent.mkdir(exist_ok=True,parents=True)
    Image.fromarray(np.uint8(np.clip(img,0,255))).save(dest,compress_level=7)


def tip(name,seed,load,drag,crumb,edge,corner):
    rng=np.random.default_rng(seed)
    size=(168,1000)
    t=np.linspace(0,1,size[1],dtype='f')
    y=np.linspace(-1.,1.,size[0],dtype='f')[:,None]
    wander=1.92*field(rng,size,143,42)+.59*field(rng,size,38,14)
    # A dry edge breaks across the same tuft, but each hair lifts on its own.
    v=y+wander/74
    bristles=field(rng,size,198,1.4,wander)
    tufts=field(rng,size,130,7,wander)
    flecks=field(rng,size,6,3,wander/3)
    particles=field(rng,size,1.6,1.6)
    press=field(rng,size,88,29)
    bank=field(rng,size,460,8,wander)
    depth=(.91-np.abs(v)+.055*tufts+.04*bristles)/edge
    contact=np.minimum(t*.95,1-t+(.038*bank-.021*bristles)*drag)
    body=np.minimum(depth,(contact-corner*v*v)/.032)
    paste=load-(np.abs(v)**1.85)*.63-.38*t*drag
    paste+=bristles*.27+tufts*.17+flecks*.185+particles*.29+press*.11
    alpha=np.clip(body+crumb*particles,0,1)*np.clip(paste,0,1)
    alpha[[0,-1],:]=0
    alpha[:,[0,-1]]=0
    img=np.empty((*size,4),'f');img[:,:,:3]=255;img[:,:,3]=alpha*255
    deposit(name,img)


def grain(name,seed,size,axis):
    rng=np.random.default_rng(seed)
    h,w=size
    y,x=np.mgrid[:h,:w].astype('f')
    # Noisy lithographic dots between larger deposits. These sit in the
    # local space of individual painted forms, underneath the light.
    def cloud(sx,sy):
        from scipy.ndimage import map_coordinates
        angle=axis
        u,v=x*np.cos(angle)-y*np.sin(angle),x*np.sin(angle)+y*np.cos(angle)
        coords=[(v-v.min())/sy,(u-u.min())/sx]
        grid=rng.standard_normal((int(coords[0].max())+3,int(coords[1].max())+3)).astype('f')
        return map_coordinates(grid,coords,order=1)
    salt=cloud(1.15,1.2)
    patches=cloud(19,11)
    body=cloud(78,41)
    fibres=cloud(52,2.2)
    ink=cloud(3.6,2.4)
    dots=np.sin(x*1.43+y*.43+patches*.24)*np.sin(y*1.43-x*.43+body*.3)
    p=salt*5.9+ink*3.6+fibres*2.7+patches*2.3+body*3.1+dots*1.8
    img=np.empty((h,w,4),'f')
    img[:,:,:3]=np.where((p>0)[:,:,None],(255,214,204),(19,6,56))
    img[:,:,3]=np.minimum(59,np.abs(p)*1.8)
    deposit(name,img)


def stardust():
    """Diffuse blue chalk, dithered in the fibres, transparent at every edge."""
    rng=np.random.default_rng(2716)
    size=(384,384)
    y,x=(np.mgrid[:384,:384].astype('f')-191.5)/192
    r=np.hypot(x,y)
    flick=field(rng,size,8,7)
    salt=rng.standard_normal(size).astype('f')
    drift=field(rng,size,46,10)
    u=r*(1+.034*flick+.018*drift)
    strength=.42*np.exp(-5.85*u*u)+.41*np.exp(-23*u*u)+.18*np.exp(-121*u*u)
    tooth=(1+.094*flick+.13*salt+.084*drift)
    amount=np.clip(strength*tooth,0,1)*np.clip((.98-r)*5,0,1)
    rgb=np.zeros((*size,4),'f')
    rgb[:,:,0]=91+strength*147+drift*5
    rgb[:,:,1]=151+strength*93+flick*6
    rgb[:,:,2]=250-strength*12
    rgb[:,:,3]=amount*255+rng.random(size)
    deposit("starlight",rgb)


def make(force=False):
    if force or not (FILM/'tips/starlight.png').exists():stardust()
    tips={'chalk':(3271,1.20,.93,.41,.31,.055),
          'rake':(426, .83,1.46,.29,.44,.018),
          'edge':(619,1.9,.8,.5,.22,.095),
          'velvet':(1231,.69,.15,.13,.71,.15)}
    for name,args in tips.items():
        if force or not (FILM/'tips'/f'{name}.png').exists():tip(name,*args)
    for name,seed,size,slant in [('tooth',41,(860,860),.22),
                                  ('starch',352,(920,810),.86),
                                  ('slate',510,(800,1430),-.12)]:
        if force or not (FILM/'tips'/f'{name}.png').exists():grain(name,seed,size,slant)


if __name__=='__main__':make(True)
