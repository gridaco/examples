// Low cirrus and the last bank of evening cumulus. Each crest drawn in profile.
// Lift the edge of the bristle into the light on the side facing the valley.
import {plate,noise as n,random as rnd,mix,ramp,clamp,bell} from './pigment.mjs'
const W=2304, H=534
function crown(path,u) {
 let [x,y]=path[0]
 for(let i=1;i<path.length;i++) {
  const [ex,ey,weight=.5]=path[i]
  if(u<=ex){
   let s=clamp((u-x)/(ex-x))
   let lift=ey<y ? Math.sqrt(s*(2-s)) : 1-Math.sqrt(1-s*s)
   return mix(y,ey,mix(s,lift,weight))
  }
  x=ex;y=ey
 }
 return y
}
function clouds(file,events) {
 let col=new Float32Array(W*H*4)
 for(let i=0;i<events.length;i++){
  const [x0,x1,y0,dy,peaks,alpha,warm,slant=0]=events[i]
  let reach=x1-x0
  for(let x=Math.max(0,x0);x<Math.min(W,x1);x++){
   const u=(x-x0)/reach,scale=dy/76
   const low=y0+slant*u+dy*(.05*n(x/111,i)+.03*n(x/35,i*2)+.12*Math.sin(u*5+i))
   const top=crown(peaks,u)*dy
   const shape=ramp(.01,.16,u)*ramp(.99,.83,u)
   const p=i*37
   const A=dy*(.065*n(x/87,p)+.04*n(x/26,p+.3)+.03*n(x/14,p)+.02*n(x/9,p))
   for(let y=Math.max(0,Math.floor(low-top-Math.abs(A)-68));y<Math.min(H,low+60);y++){
    const v=y-low
    const lift=n(x/137+p,y/35)*.46+n(x/31,y/16)*.28+n(x/10,y/6)*.18+n(x/4,y/2)*.14
    const z=v+top+A+lift*13*Math.sqrt(scale)
    const f=lift+n(x/13,y*.8)*.42+(rnd()-.5)*.31
    const bristle=n(x/53,(v+.022*x+5*lift)/2)*.8+n(x/20,(v+.032*x)*1.2)*.37
    const tooth=.55*bristle+.25*f+.43*(rnd()-.5)
    const rim=bell(z/(6+6*scale))*clamp(.41+.55*f+.21*tooth)*ramp(.08,.58,top/dy)
    const body=ramp(-5-5*scale,7,z)*ramp(30*scale+7,-7,v+tooth*4)*clamp(.8+.46*f+.34*tooth)
    const breaking=ramp(0,.32,top/dy)*bell((v+3+5*f)/(3+1.5*scale))*clamp(.27+.6*bristle+.14*f)
    const q=clamp((body*.88+rim+breaking*.6)*shape*alpha)
    if(!q)continue
    const light=ramp(-9,2,z)*ramp(.7*dy+3,0,z)*(.61+.27*f)+.49*rim
    const dusk=warm*(.79+.21*Math.sin(u*6.27))*(breaking+.65*bell(v/(10+3*scale)))
    const cool=bristle*7+f*9+tooth*5
    const red=56+69*light+128*dusk+cool
    const green=71+66*light+71*dusk+cool
    const blue=126+61*light+30*dusk+cool
    const k=(y*W+x)*4
    const a=col[k+3]*(1-q)+q
    col[k]=mix(col[k],red,q/a);col[k+1]=mix(col[k+1],green,q/a);col[k+2]=mix(col[k+2],blue,q/a);col[k+3]=a
   }
  }
 }
 plate('art/'+file+'.png',W,H,4,(x,y)=>{
  const k=4*(y*W+x)
  return [col[k],col[k+1],col[k+2],255*col[k+3]]
 })
}
// Separate small clusters at the edges leave the middle two-fifths open.
clouds('crossing',[
 [-85,964,419,101,[[0,0],[.13,.21],[.23,.67],[.31,.53],[.42,.93],[.49,.79],[.54,.84],[.64,.32],[.73,.43],[.84,.14],[1,0]],.95,.62,-53],
 [362,1124,387,29,[[0,0],[.25,.72],[.38,.52],[.51,.81],[.68,.22],[1,0]],.63,.78,-29],
 [1754,2382,355,62,[[0,0],[.16,.1],[.26,.36],[.38,.29],[.54,.72],[.69,.61],[.89,.95],[1,0]],.79,.41,-53],
])
