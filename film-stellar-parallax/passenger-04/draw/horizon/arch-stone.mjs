// Tinted pigment for moving landscape layers, in the same grain family as the orbit.
import {noise as n, random, ramp, bell, clamp, plate} from './pigment.mjs'

function bristles(x,y) {
  const dab=n(x/129,y/77)
  const drag=n(x/35,y/29), burr=n(x/7,y/6)
  const nap=n(x/1.8,y/1.7)+random()-.5
  const stripe=y+16*dab+7*drag+.71*burr+.28*nap
  const tuft=.47*n(x/86,stripe/12)+.46*n(x/53,stripe/5)+.37*n(x/37,stripe/1.7)+.17*n(x/8,stripe/.9)
  return [dab,drag,burr,nap,tuft]
}
plate('arch-pigment.png',1972,436,4,(x,y)=>{
  const u=.955*x-.287*y, v=.287*x+.955*y
  const [a,b,c,d,h]=bristles(u,v)
  const groove=n(x/39,y/19)
  const ink=.18*a+.24*b+.25*c+.39*d+.84*h+.14*groove
  return ink>0 ? [136+17*groove,172,231,83*ink] : [4,11,43,-142*ink]
})

// Five bays per sweep. The underlying paths still define the outline.
plate('arch-shale.png',2200,448,4,(x,y)=>{
  const [a,b,c,d,h]=bristles(x+.21*y,y-1.4*a0(x,y))
  const dx=((x+220)%440)-220
  const moisture=ramp(110,355,y)*.3+.18
  const rough=c*1.4+d*1.7+h
  const v=(y+rough*1.44+2.8*a)/26
  const u=(x+rough*1.71+35*(Math.floor(v)%2))/62
  const seam=ramp(.12,.02,Math.abs(v-Math.round(v)))+.49*ramp(.06,.02,Math.abs(u-Math.round(u)))
  const rock=n(Math.floor(u)+10,Math.floor(v))
  const wet=n(x/17,y/120)+n(x/9,y/37)*.5
  const salt=.14*a+.22*b+.21*c+.2*d+.48*h+.31*rock+.12*wet-.56*seam
  const shade=bell((y-61+rough*3)/34)
  const side=bell((dx-49+rough*3)/21)*ramp(20,240,y)
  const glint=bell((y-12+rough*2)/14)
  const base=bell((y-368+rough*2.3)/6)*ramp(108,61,Math.abs(dx))
  const cover=.75+.28*n(x/300,y/30)
  const pigment=salt+side*.57+glint*.58+base*.7-shade*.38
  const under=33+12*moisture
  return pigment>0?[110+glint*47+rock*10,129+glint*32,181+rock*12,123*cover*pigment]:[2,4,under*.41,-198*pigment]
})
function a0(x,y){return n(x/22,y/11)}
