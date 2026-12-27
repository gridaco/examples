// The sky's cool shadow sits over the water. A narrow break in the ridge
// carries the last peach-coloured light down to the arches of the railway.
import {plate,noise as n,random as rnd,mix,ramp,clamp,bell} from './pigment.mjs'
function contour(knots,x) {
 for(let i=1;i<knots.length;i++){
  let [a,ya]=knots[i-1],[b,yb]=knots[i]
  if(x<b){
   let k=clamp((x-a)/(b-a))
   return mix(ya,yb,k*.57+.43*k*k*(3-2*k))
  }
 }
 return knots.at(-1)[1]
}
// Follow the light along the actual contours of the drawing, under the cypresses.
function ridges(file,levels,cols,depth,strength,accent) {
 let W=2080
 let horizon=Float32Array.from({length:W},(_,x)=>contour(levels,x-80))
 plate('art/'+file+'.png',W,depth,4,(x,y)=>{
  const d=1080-depth+y-horizon[x],z=1080-depth+y
  const w=x/220, left=1-ramp(505,830,x)
  const r=n(w,z/89),s=n(x/75+.55*r,z/38),t=n(x/22,z/10)
  const warp=d*.6+z*.4-11*r-5*s+4*Math.sin(x/94)
  const body=n(x/148,warp/26)+.55*n(x/54,warp/9)+.36*n(x/59,warp/4)
  const bristle=n(x/109,warp/2)+.6*n(x/35,warp*1.3)
  const tooth=n(x/2,y/1.7)+rnd()-.5
  const incline=n(x/57,(z+(1-2*left)*x*.76)/6+3.2*s)
  const flake=ramp(.27,.91,s*.43+t*.28+.34*incline+.26*bristle+tooth*.31)
  const shine=bell((d-4+2*s)/11)*(.55+.38*incline+.43*t+.21*bristle)*accent
  const moon=bell((x-1327)/292)*bell(d/136)*(.72+.62*body+.4*r)
  const lit=bell((x-759)/407)*bell(d/80)*(.69+.47*body+.26*bristle)
  const p=clamp(.2+.47*bell(d/90)+.19*body+.16*r+.07*s+.26*moon+.15*lit)
  const k=strength*(1.16*tooth+1.7*bristle+1.2*t+3.1*body+6*flake)
  return [mix(cols[0][0],cols[1][0],p)+7*lit*strength+18*shine+k,
          mix(cols[0][1],cols[1][1],p)+3*lit*strength+22*shine+k,
          mix(cols[0][2],cols[1][2],p)+1.17*k+29*shine,249]
 })
}
ridges('mountain-pass',[[-80,703],[37,686],[308,760],[469,764],[727,799],[966,796],[1177,718],[1205,728],[1312,674],[1386,700],[1528,696],[1748,590],[2010,512]],[[23,33,89],[81,86,173]],570,1.7,1.3)
ridges('evening-fold',[[-80,620],[60,683],[259,761],[431,782],[712,820],[864,810],[1187,764],[1370,765],[1564,735],[1764,683],[1996,662]],[[14,24,74],[47,60,135]],482,1.27,1.04)
ridges('lake-shore',[[-80,713],[133,743],[279,738],[390,765],[544,815],[652,820],[830,855],[966,813],[1171,803],[1524,725],[1984,662]],[[8,14,50],[34,43,105]],473,1.11,.89)
ridges('cutout',[[-80,707],[57,739],[118,777],[191,881],[238,912],[334,943],[476,987],[701,1052],[775,1083],[868,1019],[960,953],[1062,914],[1116,871],[1172,814],[1256,790],[1357,757],[1440,721],[1537,684],[1667,652],[1794,597],[1918,582],[2002,570]],[[5,6,23],[13,17,52]],560,.86,.54)
plate('art/still-water.png',1920,264,3,(x,y)=>{
 let v=y+1*n(x/153,y/33)+.7*n(x/71,y/14)+.005*x
 let m=n(x/200,v/23)
 let u=x+15*m+8*n(x/61,v/18)
 let r=n(u/92,v/5),s=n(u/40,v/2),p=n(u/23,v/1.45)
 let ink=.46*r+.45*s+.41*p+.21*(rnd()-.5)
 let wake=bell((x-665+31*r)/148)*bell((y-34)/67)
 let veil=bell((x-603+42*r)/378)*bell((y-19)/130)
 let beam=ramp(.18,.88,ink+.15*m)*28*veil
 let cold=bell((x-408)/129)*(.7+.43*ink)
 let w=ink*19+3*m+2.4*(rnd()-.5)+beam
 let t=ramp(254,-12,y)
 return [12+t*(37+36*veil+39*wake)+w+4*cold,21+t*(49+29*veil+19*wake)+w+12*cold,57+t*(72+14*veil+8*wake)+w*.94+18*cold]
})
