// Short, tangential traces on top of the broader corona. Leave enough gaps
// for the animated N4 brush underneath to change the silhouette.
import {noise as n, plate, bell, ramp, random} from './pigment.mjs'
plate('aureole.png',2048,2048,4,(x,y)=>{
  const x1=x-1024,y1=y-1024
  const r=Math.hypot(x1,y1), q=r/525
  if(q<.85 || q>1.94)return [0,0,0,0]
  const dx=x1/r,dy=y1/r
  const region=n(dx*5+.3*q,dy*4.6)
  const dry=n(dx*11+q*2,dy*9+q*3)
  const knot=n(x/82,y/86)
  const grain=n(x/8,y/7)+.5*n(x/3,y/4)
  const band=r-27*region-19*dry-9*knot-3.4*n(x/24,y/21)-1.5*grain
  const turn=n(dx*4.3+band/63,dy*5.3+band/39)
  const drag=n(dx*11+band/15,dy*12+band/19+turn)
  const wash=.38*n(dx*15+band/6,dy*13+band/8)+.62*drag+.48*turn
  const hairs=n(dx*19+band/1.7,dy*18+band/2.4)+.45*n(dx*44+band/1.3,dy*37+band/1.18)
  const fleck=n(x/1.7,y/1.5)+random()-.5
  const bristle=n(dx*41+band/3,dy*48+band/4)
  const load=wash+.36*hairs+.4*fleck+.28*bristle
  const gaps=ramp(-.72,.63,n(x/51,y/46)+.65*grain+.45*bristle+.37*fleck)
  const heat=load+.6*dry+.3*region
  const weight=ramp(.89,1.13,q)*ramp(1.9,1.13,q+.12*dry+.06*load)
  const ink=heat<0?[201+24*heat,56+28*heat,28+5*heat]:[255,163+50*heat,65+58*heat]
  return [...ink,weight*(.19+.92*gaps)*(27+92*Math.abs(load)+16*bell((band-649)/68))]
},4)
