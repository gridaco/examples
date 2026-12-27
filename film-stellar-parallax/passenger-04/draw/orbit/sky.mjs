// The far plane. A field of indigo washes, scumbled into a band of starlight.
// Regenerate deterministically with Node 25, no external images required.
import {writeFileSync} from 'node:fs'
import {deflateSync, crc32} from 'node:zlib'

const W=2944, H=2112
const rgb=new Float32Array(W*H*3)
let seed=971
function random() {
  seed=(Math.imul(seed,1664525)+1013904223)>>>0
  return seed/4294967296
}
const noiseTable=Float32Array.from({length:1024*1024},()=>2*random()-1)
const clamp=x=>Math.min(1,Math.max(0,x))
const smooth=t=>t*t*(3-2*t)
const ramp=(a,b,x)=>smooth(clamp((x-a)/(b-a)))
const mix=(a,b,u)=>a+(b-a)*u
const bell=x=>Math.exp(-x*x)
function noise(x,y){
  const a=Math.floor(x), b=Math.floor(y), u=smooth(x-a), v=smooth(y-b)
  const i=a&1023, j=(a+1)&1023, l=(b&1023)*1024, k=((b+1)&1023)*1024
  return mix(mix(noiseTable[l+i],noiseTable[l+j],u),mix(noiseTable[k+i],noiseTable[k+j],u),v)
}
function clouds(u,v){
  // Offset and turn the finer marks to break up the lattice.
  return noise(u,v)*.55+noise(1.94*u+.87*v,1.94*v-.87*u)*.33+
    noise(2.93*u-3.1*v,2.93*v+3.1*u)*.22+noise(9.3*u,9.3*v)*.165+
    noise(13*u-13*v,13*v+13*u)*.1+noise(31*u+23*v,31*v-23*u)*.067
}
// Keep the distant stars and the dust on the same axis.
function river(x){return -234-.65*x+.0001*x*x+32*Math.sin(.006*x+1)}

function wash(x,y,k){
  const u=.82*x-.58*y, v=y-river(x)
  const bruise=clouds(u/431+7,v/347)
  const curl=clouds(u/218,v/159+43)
  const a=u+65*bruise+37*curl, b=v+98*curl+47*bruise
  const veil=clouds(a/182+11,b/98), eddy=clouds(a/98,b/81-5)
  const dust=clouds((a+30*eddy)/60,(b+16*veil)/46)
  const speck=clouds((a+37*veil)/24,(b+16*eddy)/20)
  const dragged=noise(u/126,(v+14*curl)/14)
  const density=veil+.53*eddy+.31*dust+.16*speck+.09*dragged
  const bay=b+27*veil+11*eddy+7*dust+3*speck
  // Scattered clouds of colour on either side of the central rift.
  const salmon=bell((a-86)/320)+.96*bell((a+895)/242)
  const cyan=bell((a+414)/355)+.7*bell((a-521)/161)+.63*bell((a+1184)/219)
  const dark=clamp(.72*bell((bay-18-heave(a))/38)+.40*bell((bay-62-38*veil)/23)
    +.49*bell((bay+61+36*eddy)/20)+.4*dust-.24*speck)
  const M=1-.92*dark
  const haze=bell(b/366)*clamp(.6+.39*bruise+.41*curl+.22*density)
  const lavender=bell((bay+133+51*bruise)/173)*clamp(.42+.43*density+.24*curl)
  const luminous=bell((b+23)/150)*clamp(.63+.36*bruise+.62*density)
  const thin=bell((bay+36+24*veil)/58)*clamp(.75+.47*eddy+.35*dust+.33*speck)
  const bloom=bell((bay+7)/104)*(.35+.76*salmon+.62*cyan)*ramp(-.12,.88,density+.21*speck)
  const knots=bell((a+117)/139)+.86*bell((a-283)/100)+.79*bell((a+625)/82)
  const pearl=bell((bay+27)/86)*knots*clamp(.5+.9*density+.27*speck)
  const cold=bell((bay-76-30*curl)/94)*clamp(.45+.48*density-.34*veil)*(.44+.61*cyan)
  const rose=salmon*bell((bay+94)/130)*clamp(.35+.64*density+.24*bruise)
  const under=bell((v-815-80*curl)/202)*bell((x-472)/792)*clamp(.51+.4*veil+.5*curl+.19*density)
  const water=M*(.13*thin+.27*bloom+.56*pearl+.2*luminous)
  const tint=clamp(.53+.5*bruise+.27*density+.08*dragged)
  // Rose blush blooms to warm cream where starlight concentrates.
  const honey=salmon*ramp(.09,.66,water+.27*M*rose+.12*dust)
  const shade=1-.46*dark*bell(b/160)
  const f=shade*(.58+.62*tint)
  rgb[k]=3+5*f+shade*(4*haze+15*under+41*lavender)
    +water*(130+114*salmon)+M*(110*rose+13*cold+13*luminous)+34*honey
  rgb[k+1]=6+10*f+shade*(11*haze+29*under+16*lavender)
    +water*(151+83*cyan)+M*(34*rose+83*cold+39*luminous)+36*honey
  rgb[k+2]=17+27*f+shade*(26*haze+54*under+63*lavender)
    +water*(141+37*cyan)+M*(14*rose+88*cold+67*luminous)-16*honey
}
function heave(a){return 29*Math.sin(a/103)+21*noise(a/112,2.3)}

// A dry brush picks up nearby paint, drags it in loose diagonals and lifts.
// The same tips continue into the blue so the empty spaces still feel painted.
function brush(n,size,load){
  for(let s=0;s<n;s++){
    const x=W*random(), y=H*random()
    const k=3*(Math.floor(x)+W*Math.floor(y))
    const length=size*(.63+.89*random()), width=length*(.048+.21*random())
    const theta=-.56+.15*(x/W-.5)+.19*noise(x/173,y/103)+.35*(random()-.5)
    const c=Math.cos(theta), d=Math.sin(theta), bend=(random()-.5)*.43*width
    const press=random(), tone=1+(random()-.5)*.84, warm=random()-.5
    const r=rgb[k]*tone+warm*5,g=rgb[k+1]*tone-warm*3,b=rgb[k+2]*tone-warm*7
    const height=width*(.65+random()*.66), tuft=1024*random()
    for(let j=Math.max(0,Math.floor(y-(Math.abs(d)*length+height)/2));
        j<Math.min(H,y+(Math.abs(d)*length+height)/2);j++){
      const half=Math.abs(height/(2*d))
      const mid=x+(j-y)*c/d
      for(let i=Math.max(0,Math.floor(mid-half));i<Math.min(W,mid+half);i++){
        const t=((i-x)*c+(j-y)*d)*2/length
        if(Math.abs(t)>1)continue
        const l=((j-y)*c-(i-x)*d)+bend*(1-t*t)
        const v=2*l/height
        const form=1-t*t-v*v
        if(form<=0)continue
        const bristle=noise(tuft+t*1.27,l/.99)+.47*noise(tuft+t*2.3,l/3.21)
        const amount=load*ramp(-.18,.60,form+.19*bristle)*
          clamp(.38+.25*press+.57*bristle+.28*(random()-.5))
        const dest=3*(i+j*W)
        rgb[dest]=mix(rgb[dest],r,amount)
        rgb[dest+1]=mix(rgb[dest+1],g,amount)
        rgb[dest+2]=mix(rgb[dest+2],b,amount)
      }
    }
  }
}

function varnish(x,y,k){
  const u=.83*x-.56*y, v=.56*x+.83*y+7*noise(x/116,y/165)
  const rag=noise(x*.37,y*.53)+.6*noise(.74*x,.73*y)+1.1*(random()-.5)
  const bristle=noise(u/46,v/1.17)+.53*noise(u/14,v/2.6)
  const pigment=rgb[k+1]/100
  const fleck=random()<.001+.016*pigment?random()*68:0
  const grain=(3.8+8*pigment)*rag+(2.2+7*pigment)*bristle+fleck
  rgb[k]+=grain
  rgb[k+1]+=grain
  rgb[k+2]+=grain
}
function each(fn){
  for(let j=0,k=0;j<H;j++)for(let i=0;i<W;i++,k+=3)fn(i-W/2,j-H/2,k)
}
function chunk(name,data) {
  const b=Buffer.alloc(12+data.length)
  b.writeUInt32BE(data.length); b.write(name,4,'ascii')
  data.copy(b,8); b.writeUInt32BE(crc32(b.subarray(4,-4)),b.length-4)
  return b
}
function save(){
  const bytes=Buffer.alloc((3*W+1)*H), h=Buffer.alloc(13)
  for(let j=0;j<H;j++)for(let i=0;i<3*W;i++)
    bytes[1+j*(3*W+1)+i]=Math.round(255*clamp(rgb[j*3*W+i]/255))
  h.writeUInt32BE(W);h.writeUInt32BE(H,4);h[8]=8;h[9]=2
  writeFileSync('river.png',Buffer.concat([Buffer.from('89504e470d0a1a0a','hex'),
    chunk('IHDR',h),chunk('IDAT',deflateSync(bytes)),chunk('IEND',Buffer.alloc(0))]))
}
each(wash)
brush(1960,217,.28)
brush(11800,71,.46)
brush(28700,25,.57)
each(varnish)
save()
