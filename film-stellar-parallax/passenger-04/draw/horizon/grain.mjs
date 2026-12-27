// Matching colour plates let opacity vary the grain without tinting the sky.
// The pigment belongs to the drawing. No frame number enters the seed.
import {join} from 'node:path'
import {plate, noise, bell, ramp, random} from './pigment.mjs'
import {wind, midnight} from './sky-color.mjs'

const root = process.argv[2]
if (!root) throw Error('Expected the path to the project art folder')

function paint(name, width, height, color, tangent) {
  const cos = Math.cos(tangent), sin = Math.sin(tangent)
  plate(join(root, name + '-grain.png'), width, height, 3, (x, y) => {
    const [r, g, b] = color(x, y)
    const u = cos*x - sin*y
    const v = sin*x + cos*y
    // Long pulls in the direction of the light. Group the bristles so that
    // the ends of one stroke disappear into the next without a hard seam.
    const drag = noise(u/245, v/98)
    const warp = v + 8*drag + 2.7*noise(u/133, v/67) + 0.78*noise(u/38, v/18)
    const load = noise(u/149, warp/23)
    const split = noise(u/82, warp/5.3) + 0.52*noise(u/30, warp/1.8)
    const coast = noise(u/330, warp/110)
    const brush = 3.8*load + (3.8+2.4*coast)*split + 1.7*drag
    // A broken tooth in the pigment. Subtle light and dark flecks share a
    // single brightness value across RGB so the shadows have no colour fizz.
    const nap = noise(x/2.25 + 33.2, y/2.65 + .43) + .45*noise(u/6.3, warp/1.53)
    const tooth = 9.5*nap + 5.5*(random()-.5)
    const fleck = Math.sign(nap)*ramp(.68,1.2,Math.abs(nap))*6
    const dusk = .58 + .42*ramp(38,118,b)
    const space = name === 'wind'
      ? 1 - .50*bell((x-1302)/269)*bell((y-458)/158)
      : 1 - .34*bell((x-887)/671)*bell((y-465)/351)
    const ink = dusk*space*(brush + tooth + fleck)
    const dry = .9*load - .85*split
    return [r + ink*.89, g + ink, b + ink*1.13 + dry*dusk*space]
  })
}

paint('wind', 2304, 1296, wind, .121)
paint('midnight', 1920, 1080, midnight, .52)
