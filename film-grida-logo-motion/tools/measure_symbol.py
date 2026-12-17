"""Measure the published 240-unit mark. Run: python3 tools/measure_symbol.py
Algebraic least-squares circle fit x²+y² = 2cx*x + 2cy*y + k.
Residuals below are geometric, i.e. abs(distance from fitted center - radius).
"""
from pathlib import Path
import math, re, xml.etree.ElementTree as ET
source = Path(__file__).resolve().parents[1] / 'assets/grida/grida-symbol-240-dark.svg'
paths = [e.get('d') for e in ET.parse(source).getroot()]
curves = []
for d in paths:
    for cmd, raw in re.findall(r'([MLCVZ])([^MLCVZ]*)', d):
        v = tuple(map(float,raw.split()))
        if cmd in ('M','L'): pen = v
        elif cmd == 'V': pen = (pen[0],v[0])
        elif cmd == 'C':
            curves.append((pen,v[:2],v[2:4],v[4:])); pen = v[4:]
def sample(curve):
    for i in range(1001):
        t = i/1000; s=1-t
        yield tuple(sum(p[k]*w for p,w in zip(curve,(s**3,3*s*s*t,3*s*t*t,t**3))) for k in (0,1))
def fit(curves):
    pts = [p for c in curves for p in sample(c)]
    rows = [(2*x,2*y,1,x*x+y*y) for x,y in pts]
    a = [[sum(r[i]*r[j] for r in rows) for j in range(4)] for i in range(3)]
    for i in range(3):
        k=max(range(i,3),key=lambda k:abs(a[k][i]));a[i],a[k]=a[k],a[i];a[i]=[z/a[i][i] for z in a[i]]
        for j in range(3):
            if j!=i:a[j]=[u-a[j][i]*w for u,w in zip(a[j],a[i])]
    x,y,k=[row[-1] for row in a];r=math.sqrt(k+x*x+y*y)
    return x,y,r,max(abs(math.hypot(u-x,v-y)-r) for u,v in pts)
models=[fit([curves[2],curves[0]]),fit([curves[1]]),fit([curves[3]])]
if __name__=='__main__':
    for name,m in zip(('crown (two cubics)','inside return','right shoulder'),models):print(name, tuple(round(v,5) for v in m))
    for run,rise in ((71.8748,70.433),(71.875,70.434)):print('cut angle',math.degrees(math.atan2(rise,run)))
