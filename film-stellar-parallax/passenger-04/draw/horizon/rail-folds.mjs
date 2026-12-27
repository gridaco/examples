// The dry brush follows the curvature of each ridge in its own local coordinates.
import {noise as n, random, plate, bell, ramp} from "./pigment.mjs"

function contour(width, segs) {
  const ys=new Float64Array(width)
  let [x,y]=segs[0]
  for(const s of segs.slice(1)) {
    const [a,b,c,d,e,f]=s
    for(let j=0;j<=1600;j++) {
      const t=j/1600, u=1-t
      const px=s.length===4? x*u*u +2*a*t*u+c*t*t: x*u*u*u+3*a*u*u*t+3*c*u*t*t+e*t*t*t
      const py=s.length===4? y*u*u +2*b*t*u+d*t*t: y*u*u*u+3*b*u*u*t+3*d*u*t*t+f*t*t*t
      ys[Math.round(px)+32]=py
    }
    ;[x,y]=s.slice(-2)
  }
  return ys
}

function hills(key,depth,w,y0,segs) {
 const ys=contour(w,segs), strength=[1,.86,.64,.53][depth]
 plate('art/rail-'+key+'.png',w,1080-y0,4,(x,y)=>{
   const v=y+y0-ys[x]
   if(!ys[x]||v < -6 || v > 119)return [0,0,0,0]
   const grain=n(x/1.6,y/1.6)+random()-.5
   const rough=n(x/8,y/4), dry=.62*grain+1.4*rough
   const d=v+dry
   const slope=(ys[Math.min(x+9,w-1)]-ys[Math.max(x-9,0)])/18
   const sun=ramp(.27,-.15,slope)
   const curved=v+5*n(x/111,v/49)+2.1*n(x/61,v/19)+.58*dry
   const rake=n(x/45,curved/3.9)+.95*n(x/17,curved/1.86)+.83*n(x/12,curved/.93)
   const fold=n((x+.81*v)/99,v/43)+.68*n((x+1.16*v)/39,v/72)
   const tooth=n((x+1.61*v)/4.7,v/17)
   const chalk=(.65+sun*.68)*bell((d-3.6)/7)*(.49+.31*n(x/52,depth)+.21*rake)
   const frost=(.32+.85*sun)*bell((d-2.1)/1.47)*.61
   const arc=bell((curved-21+7*n(x/53,depth))/3)*.43
   const wash=bell((v-21)/38)
   const shadow=(fold*.65+tooth*.26+.37*rake+.24*grain+.46*sun-.51)*wash
   const val=(chalk+frost+arc+shadow*.69)*strength
   const boundary=ramp(-2.6,1.5,d)
   const rgb=[[143,135,221],[105,123,226],[79,106,193],[79,96,166]][depth]
   return val>0?[...rgb,val*101*boundary]:[6,9,44,-val*198*boundary]
 })
}
hills("lilac",0,2092,888,[[-23,974],[65,898,193,921,262,946],[403,996,502,989],[667,971,731,914,894,955],[1080,1014,1133,999],[1195,993,1294,965],[1400,951,1471,982],[1548,1010,1654,974],[1887,875,2059,933]])
hills("blue",1,2248,888,[[-32,936],[140,882,234,940,314,952],[379,970,473,987],[564,998,624,960,726,970],[860,984,994,1025],[1108,1023,1195,1005],[1328,973,1461,1015],[1589,1034,1771,988],[1951,930,2046,932,2216,970]])
hills("indigo",2,2276,912,[[-18,978],[225,929,394,998],[512,1039,780,998],[956,974,1061,1027,1278,1030],[1446,1028,1556,978,1657,1002],[1857,1041,2129,964],[2185,948,2244,947]])
hills("copse",3,1328,960,[[-30,1025],[86,978,225,999],[364,1020,511,1021],[676,1036,735,967,878,993],[938,1006,1006,1011],[1147,1019,1157,1051,1241,1059],[1272,1068,1295,1106]])
