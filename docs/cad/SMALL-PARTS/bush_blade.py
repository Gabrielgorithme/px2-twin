"""Room between lever hub and a flat blade standing in the slot ACROSS the offset, for several blades. 25 Dec export, rigid: simulated."""
from sections import *
import json
BC=(-222.8967,6.5); LP=(-229.8153,5.9994)
near=Point(LP).buffer(16)
f0=unary_union([sec('PlateArm#1',y).intersection(near) for y in np.arange(12.65,17.0,.25)])
F=[A.rotate(f0,-a,origin=LP) for a in range(0,133,4)]
def b(ang,w,t): return A.rotate(box(BC[0]-w/2,BC[1]-t/2,BC[0]+w/2,BC[1]+t/2),ang,origin=BC)
out={}
for w,t in ((6,1.1),(5,1.1),(5,1.0),(4,1.0)):
    out[f'{w}x{t}']={m:round(min(-f.intersection(b(270+m,w,t)).area if f.intersects(b(270+m,w,t)) else f.distance(b(270+m,w,t)) for f in F),2) for m in (0,10,20,30,34,38,42,44,46,50)}
    print(w,t,out[f'{w}x{t}'])
json.dump(out,open('bush_blade.json','w',newline='\n'),indent=1)
