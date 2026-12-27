import {plate,noise as n,random as rand,mix,ramp,clamp,bell} from './pigment.mjs'
import {wind,midnight} from './sky-color.mjs'
plate('art/wind.png',2304,1296,3,wind)
plate('art/midnight.png',1920,1080,3,midnight)
plate('art/brass.png',864,864,4,(x,y)=>{
 const r=Math.hypot(x-432,y-432), a=Math.atan2(y-432,x-432)
 const face=n(x/99,y/130)
 const hair=n(23*Math.cos(a)+r*.84,23*Math.sin(a)+r/2)
 const grain=n(x/2,y/1.9)+rand()-.5
 const gleam=bell((r-404)/11)*(1+face*.6)*(.5+hair*.45+.35*grain)
 const caustic=bell((r-355)/28)*(.4+face*.35)
 const side=bell((a+2.34)/.91)+.76*bell((a-.88)/.94)
 const color=r>392?[255,150,76]:[101,153,239]
 return [...color,clamp(.76*gleam*side+.17*caustic*(1-side)+.033*grain+.016*face)*ramp(416,406,r)*ramp(335,378,r)*255]
})
