// Seeded pigment fields. All coordinates are in the local plate's pixels.
import {writeFileSync} from 'node:fs'
import {deflateSync, crc32} from 'node:zlib'

let seed=25004
export function random() {
  seed=(Math.imul(seed, 1664525)+1013904223)>>>0
  return seed/4294967296
}
const field=Float32Array.from({length:512*512},()=>random()*2-1)
export const clamp=x=>Math.max(0,Math.min(x,1))
export const mix=(a,b,t)=>a+t*(b-a)
const smooth=x=>x*x*(3-2*x)
export const ramp=(a,b,x)=>smooth(clamp((x-a)/(b-a)))
export const bell=v=>Math.exp(-v*v)
export function noise(x,y) {
  const u=Math.floor(x),v=Math.floor(y),s=smooth(x-u),t=smooth(y-v)
  const i=u&511,j=(u+1)&511,k=(v&511)*512,l=((v+1)&511)*512
  return mix(mix(field[k+i],field[k+j],s),mix(field[l+i],field[l+j],s),t)
}

function chunk(name,data) {
  const b=Buffer.alloc(12+data.length)
  b.writeUInt32BE(data.length)
  b.write(name,4,'ascii')
  data.copy(b,8)
  b.writeUInt32BE(crc32(b.subarray(4,-4)),b.length-4)
  return b
}
export function plate(name,w,h,channels,paint,reduce=0) {
  const header=Buffer.alloc(13), bytes=Buffer.alloc((1+w*channels)*h)
  header.writeUInt32BE(w)
  header.writeUInt32BE(h,4)
  header[8]=8
  header[9]=channels===4?6:2
  for(let y=0;y<h;y++)for(let x=0;x<w;x++) {
    const i=1+(1+w*channels)*y+x*channels
    const color=paint(x,y)
    for(let j=0;j<channels;j++)bytes[i+j]=Math.round(clamp(color[j]/255)*255)
  }
  if(reduce)miniature(name.replace(".png","-far.png"),w,h,channels,bytes,reduce)
  writeFileSync(name,Buffer.concat([
    Buffer.from('89504e470d0a1a0a','hex'),chunk('IHDR',header),
    chunk('IDAT',deflateSync(bytes)),chunk('IEND',Buffer.alloc(0))
  ]))
}

// Average premultiplied color before the surface is far enough away to shimmer.
export function miniature(name,w,h,channels,bytes,factor) {
  plate(name,w/factor,h/factor,channels,(x,y)=>{
    const c=[0,0,0,0]
    for(let j=0;j<factor;j++)for(let i=0;i<factor;i++) {
      const p=1+(factor*y+j)*(1+w*channels)+(factor*x+i)*channels
      const a=channels===4?bytes[p+3]/255:1
      for(let k=0;k<3;k++)c[k]+=a*bytes[p+k]
      c[3]+=a
    }
    return [c[0]/(c[3]||1),c[1]/(c[3]||1),c[2]/(c[3]||1),255*c[3]/(factor*factor)]
  })
}
