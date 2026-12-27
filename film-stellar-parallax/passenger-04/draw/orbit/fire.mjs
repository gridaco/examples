// Sunlight on a hot ground. Each stroke follows the local flow, splitting
// into separate bristles as pressure comes off at the end of the mark.
import {miniature} from './pigment.mjs'
import {writeFileSync} from 'node:fs'
import {deflateSync, crc32} from 'node:zlib'

const W = 1800, R = 720, C = W/2
const value = new Float32Array(W*W)
const tooth = new Float32Array(W*W)
let seed = 398
function rand() {
  seed = (Math.imul(seed,1664525)+1013904223)>>>0
  return seed/4294967296
}
const field = Float32Array.from({length:512*512},()=>2*rand()-1)
const clamp = x=>Math.min(1, Math.max(0,x))
const smooth = t=>t*t*(3-2*t)
const ramp = (a,b,x)=>smooth(clamp((x-a)/(b-a)))
const mix = (a,b,u)=>a+(b-a)*u
function noise(x,y) {
  const a=Math.floor(x), b=Math.floor(y), u=smooth(x-a), v=smooth(y-b)
  const i=a&511, j=(a+1)&511, l=(b&511)*512, k=((b+1)&511)*512
  return mix(mix(field[l+i],field[l+j],u), mix(field[k+i],field[k+j],u),v)
}

// S-shaped white-hot currents through the interior, eddies further out.
// Gradually draw the grain tight and parallel to the limb.
const pools = [
  [-286,-374,166,.83], [300,-135,238,-1.29], [-148,370,237,1.22],
  [-413,44,192,-1.15], [442,279,135,.96], [51,-428,181,1.11],
  [-133,-23,134,-.65], [57,153,143,.68]
]
function flow(x,y) {
  const r=Math.hypot(x,y)/R
  let a = -.51+.53*noise(x/304+3,y/253+10)
  let dx = Math.cos(a), dy = Math.sin(a)
  for(const [cx,cy,width,power] of pools) {
    const u=(x-cx)/width, v=(y-cy)/width
    const f=power*3.6*Math.exp(-1.5*(u*u+v*v))
    dx-=v*f
    dy+=u*f
  }
  const t=ramp(.5,.95,r)
  const s=1/Math.max(.01,Math.hypot(dx,dy))
  a = Math.atan2(mix(dy*s,x/R,t),mix(dx*s,-y/R,t))
  return a + (1.31-t)*(.43*noise(x/76,y/91)+.28*noise(x/24,y/27))
}
function dab(i,load,w) {
  value[i]+=w*(load-value[i])
  tooth[i]+=w*(1-tooth[i])
}
function brush(x,y,width,length,load,body) {
  const ink=rand()*257
  const sign=rand()>.5?1:-1
  const m=Math.ceil(width), lanes=Array.from({length:2*m+1},(_,idx)=>{
    const d=idx-m
    const drag=noise(d/5,ink)*.2+noise(d/1.7,ink)*.3
    return {d, level:load+drag+.08*rand(), gap:rand()*.49+drag*.46}
  })
  const taper=rand()*.35+.12, end=rand()*.45+.25
  let direction=flow(x,y)
  for(let i=0;i<length;i++) {
    const turn=flow(x,y)-direction
    direction+=.13*Math.atan2(Math.sin(turn),Math.cos(turn))
    const ct=Math.cos(direction), st=Math.sin(direction)
    const t=i/length
    const pressure=ramp(-.07,taper,t)*ramp(1,end,t)
    const w=width*(.73+.26*pressure+.085*noise(i/48,ink))
    const tilt=width*.085*noise(i/57,ink)
    for(const {d,level,gap} of lanes) {
      const edge = ramp(w,w*.53,Math.abs(d+tilt))
      const irregular = .4*noise(i/16+ink,d/3)+.19*noise(i/4+ink,d/2)+.32*rand()
      const cover=clamp(pressure*edge+.02-gap+irregular-.11)*body
      if(cover<=0)continue
      const ax=x+C-st*d, ay=y+C+ct*d
      if(ax<=1 || ay<=1 || ax>=W-2 || ay>=W-2)continue
      const u=Math.floor(ax), v=Math.floor(ay), l=v*W+u
      const h=ax-u, k=ay-v
      const paint=level+irregular*.21
      dab(l,paint,(1-h)*(1-k)*cover)
      dab(l+1,paint,h*(1-k)*cover)
      dab(l+W,paint,(1-h)*k*cover)
      dab(l+W+1,paint,h*k*cover)
    }
    x+=sign*ct*.89
    y+=sign*st*.89
  }
}
// Lay washes first, then rake through them with decreasing pressure.
for(const [count,size,reach,opacity,contrast] of [
  [292,68,440,.91,1.07], [609,32,226,.88,1.12],
  [1670,10,138,.71,1.03], [1870,3.2,87,.84,1.31]
]) {
  for(let j=0;j<count;j++) {
    const a=rand()*Math.PI*2, r=Math.sqrt(rand())*R*1.16
    const light=(rand()-.56)*2*contrast
    brush(r*Math.cos(a),r*Math.sin(a),size*(.33+.95*rand()),reach*(.39+.88*rand()),light,opacity)
  }
}
const ink=[[255,255,243],[255,249,196],[255,225,120],[255,184,58],
           [255,114,37],[235,65,26],[139,31,18]]
const bytes=Buffer.alloc((4*W+1)*W)
for(let j=0;j<W;j++) for(let i=0;i<W;i++) {
  const x=i-C, y=j-C, r=Math.hypot(x,y)/R
  if(r>1.245)continue
  const idx=j*W+i
  const a=noise(x/163+8,y/184)
  const b=noise(x/71+2.31*a,y/63+.75*a)
  const c=noise(x/20+.88*b,y/19+.41*a)
  const d=noise(x/7+.48*c,y/7+.78*b)
  const paper=noise(x/1.9,y/1.9)+rand()-.5
  const rr=r+.008*c+.008*d+.004*paper+.019*value[idx]+.012*b
  const m=(.93*x-.363*y)/6.4, n=(.363*x+.93*y)/6.4
  const screen=ramp(.44,.24,Math.hypot(m-Math.round(m),n-Math.round(n)))-.36
  const ridge=tooth[idx-W-1]-tooth[idx+W+1]
  const deposit=.48*a+.32*b+.24*c+.12*d+1.61*value[idx]+.21*paper+.38*screen+.45*ridge
  const wash=.36+1.82*r+1.45*r*r*r+1.79*ramp(.91,1.18,r)
  const lip=ramp(.047,0,Math.abs(rr-.972))
  const shade=clamp((wash+deposit*(.87+.41*r)-.96*lip)/6)*5.999
  const p=Math.floor(shade), q=shade-p
  const alpha=ramp(1.213,1.013,rr+.048*value[idx])*(.86+.11*paper+.09*screen)
  const offset=1+j*(4*W+1)+i*4
  for(let h=0;h<3;h++)bytes[offset+h]=Math.round(mix(ink[p][h],ink[p+1][h],q))
  bytes[offset+3]=Math.round(255*clamp(alpha))
}

function chunk(name,data) {
  const b=Buffer.alloc(12+data.length)
  b.writeUInt32BE(data.length)
  b.write(name,4,'ascii')
  data.copy(b,8)
  b.writeUInt32BE(crc32(b.subarray(4,-4)),b.length-4)
  return b
}
const h=Buffer.alloc(13)
h.writeUInt32BE(W)
h.writeUInt32BE(W,4)
h[8]=8
h[9]=6
writeFileSync('fire.png',Buffer.concat([
  Buffer.from('89504e470d0a1a0a','hex'),chunk('IHDR',h),
  chunk('IDAT',deflateSync(bytes)),chunk('IEND',Buffer.alloc(0))
]))

miniature('fire-far.png', W, W, 4, bytes, 4)
