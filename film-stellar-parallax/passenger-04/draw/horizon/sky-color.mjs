import {noise as n, ramp, bell} from './pigment.mjs'

// A quiet blue interval between the glass and the ridgeline. Each wash is
// much larger than a tree. Leave a cool dark hollow around Vega.
export function wind(x,y) {
 const a=n(x/723,y/372), b=n(x/309,y/166)
 const v=y+23*a+16*b+14*Math.cos(x/381)
 const h=ramp(77,836,v)
 const blue=bell((x-87)/743)*bell((v-560)/286)
 const light=bell((x-1595)/852)*bell((v-750)/135)
 const plum=bell((x-1524)/1011)*bell((v-647)/122)
 const well=bell((x-1302)/406)*bell((y-427)/207)
 const cooled=bell((y-280+.18*x)/217)*bell((x-242)/1430)
 const air=2.65*a+1.66*b+.65*n(x/258,(v+.12*x)/39)
 // The same ultramarine and carmine that separate the light and dark
 // planes of the passenger. Let the last light gather against the ridge.
 const last=bell((v-704)/172)*(.55+.45*bell((x-1404)/701))
 const glaze=bell((v-394+.076*x)/228)
 return [10+39*h+37*light+18*plum-8*well+4*blue+11*last+air,
        14+57*h+14*light+5*plum-9*well+14*blue+6*cooled+air,
        56+102*h+10*plum-15*well+18*blue+11*cooled+13*glaze+air]
}

// In the diagram keep the focus on the marks and the brass ring.
export function midnight(x,y) {
 const bend=.52*x+.854*y+32*n(x/522,y/315)
 const low=bell((y-991)/183)
 const a=bell((bend-325)/258)+.48*bell((bend-1660)/197)
 const tone=1.6*n(x/549,bend/230)+.75*n(x/366,bend/97)
 const violet=bell((bend-1142)/263)*bell((y-871)/358)
 return [7+7*a+17*low+4*violet+tone,12+11*a+20*low+tone,49+31*a+48*low+12*violet+1.65*tone]
}
