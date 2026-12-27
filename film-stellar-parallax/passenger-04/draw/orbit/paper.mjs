// A sheet of cold-pressed stock, in screen coordinates. Halftone on the Sun
// stays with the moving paint, but the small catchlights in the paper stay here.
import {noise, random, plate, ramp} from './pigment.mjs'
plate('stock.png',1920,1080,4,(x,y)=>{
  const u=.945*x-.327*y, v=.327*x+.945*y
  const nap=noise(u*.44,v*.66)+.5*noise(x*.82,y*.91)
  const clump=noise(x/6,y/5)
  const fibres=noise(u/11,v/.95+clump*.5)
  const speck=.55*(random()-.5)+.46*nap+.14*clump+.19*fibres
  const amount=Math.abs(speck)
  const bite=22*amount+48*ramp(.72,1.35,amount)
  return speck>0?[191,195,217,bite*.8]:[39,21,59,bite*1.22]
})
