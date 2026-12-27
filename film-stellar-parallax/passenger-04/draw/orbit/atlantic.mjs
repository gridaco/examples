// Unwrapped coast-to-coast plate, 12 pixels per degree. projection.py wraps it back onto Earth.
import {readFileSync} from 'node:fs'
import {noise as n, random, plate, mix, bell, clamp, ramp} from './pigment.mjs'
const west=-171, density=12, W=252*density, H=180*density
const coast=JSON.parse(readFileSync(new URL('shores.json',import.meta.url),'utf8'))
const land=new Uint8Array(W*H)
function polygon(points,ink) {
  const path=points.map(([lon,lat])=>[(lon-west)*density,(90-lat)*density])
  for(let y=0;y<H;y++){
    const cuts=[]
    for(let j=0;j<path.length;j++) {
      const [x0,y0]=path[j], [x1,y1]=path[(j+1)%path.length]
      if((y0>y)!==(y1>y))cuts.push(mix(x0,x1,(y-y0)/(y1-y0)))
    }
    cuts.sort((a,b)=>a-b)
    for(let i=0;i<cuts.length;i+=2)land.fill(ink,y*W+Math.max(0,Math.floor(cuts[i])),y*W+Math.min(W,Math.ceil(cuts[i+1])))
  }
}
for(const shape of coast)polygon(shape,1)
polygon([[-88,48],[-83,47],[-84,46],[-89,47],[-92,46]],0)
polygon([[-86,46],[-86,42],[-87,41.7],[-87.6,45]],0)
polygon([[-82,45],[-82.7,43.2],[-81.7,44],[-80,44],[-81.2,46]],0)
polygon([[-65,46],[-60,46.5],[-61,45.3],[-64,45]],0)
for(let j=0;j<8;j++)polygon([[-68+j,18-j*.63],[-67.6+j,18.2-j*.63],[-67.8+j,17.2-j*.63]],1)
// Chamfer distance keeps a broken line of shallow water around every shore.
const d=new Float32Array(W*H).fill(160)
for(let i=W+1;i<d.length;i++){
  d[i]=(land[i-1]!==land[i]||land[i-W]!==land[i])?0:Math.min(d[i-1]+1,d[i-W]+1,d[i-W-1]+1.414,d[i-W+1]+1.414)
}
for(let i=W*H-W-2;i>=0;i--) d[i]=Math.min(d[i],d[i+1]+1,d[i+W]+1,d[i+W-1]+1.414,d[i+W+1]+1.414)

// Drag a dry brush in long, slightly overlapping bands. More broken edges near the shore.
plate('atlantic.png',W,H,3,(x,y)=>{
  const lon=x/density+west,lat=90-y/density
  const wide=n(x/177,y/130),pool=n(x/92+wide,y/76+1.2*wide)
  const line=y+26*wide+16*pool+3*n(x/65,y/15)+.58*n(x/8,y/7)
  const brush=.60*n(x/90,line/20)+.4*n(x/57,line/8)+.35*n(x/33,line/3)+.37*n(x/22,line/1.19)
  const fx=n(x/29,y/41)+.37*n(x/6,y/7)
  const bits=n(x/2.5,y/2.8)+random()-.5
  const i=Math.floor(x+6*fx+7*brush+13*wide+2*bits)+W*Math.floor(y+3*fx+4*brush+1.6*bits+8*pool)
  const shore=d[i]??100
  const sand=bell(shore/3)*(.85+.58*brush)
  const surf=bell(shore/(21+7*pool))*(.92+.3*fx)
  const ice=ramp(56,81,Math.abs(lat)+8*wide+9*brush+2*bits)
  const grit=19*brush+9*fx+8*bits+8*pool
  let r,g,b
  if(land[i]){
    const mesa=bell((lat-23+6*pool+6*brush)/11)*ramp(-20,0,lon)
    const gold=clamp(.23+.72*mesa+.25*wide+.26*pool+.25*brush+.16*fx)
    const green=bell((lat+4+5*pool)/15)
    r=68+155*gold+grit-33*green+48*sand
    g=165+38*gold+grit-27*green+33*sand
    b=155-42*gold+grit-16*green+23*sand
  }else{
    const tide=.53*wide+.32*pool+.56*brush+.23*fx
    const tint=clamp(.26+.55*tide+.65*surf)
    r=22+16*tint+grit*.58+56*sand
    g=60+110*tint+grit*.76+52*sand
    b=142+64*tint+grit+22*sand
  }
  return [mix(r,207+grit,ice),mix(g,232+grit,ice),mix(b,239+grit,ice)]
},9)

// Curl thin bands of storm cloud over the Atlantic. Each front has its own eye,
// reach and chirality, and the clouds travel a little faster than the land.
const swirls=[[-45,43,14,1.95],[-22,58,11,2.1],[-71,23,8,1.85],[-15,-24,16,-1.76],
              [-91,51,14,1.75],[-6,6,9,1.63],[-53,-43,12,-1.92],[-125,20,21,2.7]]
plate('fronts.png',W,H,4,(x,y)=>{
  let a=x/density+west,b=90-y/density
  for(const [lon,lat,size,swirl] of swirls){
    const dx=(a-lon)*.83,dy=b-lat,rr=(dx*dx+dy*dy)/(size*size)
    if(rr>4.4)continue
    const da=swirl*2.18*Math.exp(-rr*1.55),s=Math.sin(da),c=Math.cos(da)
    a=lon+(dx*c-dy*s)/.83
    b=lat+(dx*s+dy*c)
  }
  const u=a*density,v=b*density
  const wet=n(x/65,y/50), rough=n(x/24,y/32)+.66*n(x/9,y/7)
  const grit=n(x/2.2,y/2.1)+random()-.5
  const sweep=v+34*n(u/147,v/161)+48*Math.sin(a*.102+b*.089)+8*wet+4*rough+1.2*grit
  const dry=.36*n(u/65,sweep/5)+.29*n(u/19,sweep/2)+.19*n(u/20,sweep/1.1)
  const thick=n(u/88,sweep/32)+.48*n(u/45,sweep/10)+dry
  const ragged=.25*wet+.19*rough+.16*grit
  const bank=ramp(-.17,1.5,thick+ragged)
  const breaks=ramp(-.87,.62,n(x/255,y/154)+.13*wet+.17*rough+.23)
  const clear=1-.87*bell((x-1140)/217)*bell((y-572)/97)
  const coverage=clamp((bank*.84+.16*clamp(thick+1))*(.10+.97*breaks)*clear)
  return [194+60*bank+27*ragged,220+34*bank+22*dry,252,coverage*242]
},9)
