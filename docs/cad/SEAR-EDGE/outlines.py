import gmsh, json, math
import numpy as np
step="docs/fe/inputs/Sear_2026-12-20.step"
gmsh.initialize(); gmsh.option.setNumber("General.Terminal",0)
vols=[d for d in gmsh.model.occ.importShapes(step) if d[0]==3]; gmsh.model.occ.synchronize()
c0=math.cos(math.radians(2.7907889)); s0=math.sin(math.radians(2.7907889)); T=(-195.432737,5.249998,9.590099)
def toB(P): x,y,z=P[:,0],P[:,1],P[:,2]; return np.c_[-c0*x-s0*y+T[0], -z+T[1], s0*x-c0*y+T[2]]
res={}
for _,v in vols:
    _,surfs=gmsh.model.getAdjacencies(3,v); curves=set()
    for s in surfs: curves.update(gmsh.model.getAdjacencies(2,s)[1])
    lay={}
    for c in curves:
        bb=gmsh.model.getBoundingBox(1,c)
        if abs(bb[2]-bb[5])>2e-3: continue
        z=round((bb[2]+bb[5])/2,2)
        lo,hi=gmsh.model.getParametrizationBounds(1,c)
        P=np.array(gmsh.model.getValue(1,c,list(np.linspace(lo[0],hi[0],400)))).reshape(-1,3)
        lay.setdefault(z,[]).append(toB(P)[:,[0,2]].tolist())
    res[int(v)]={str(k):vv for k,vv in lay.items()}
    print(v, {k:len(vv) for k,vv in lay.items()})
gmsh.finalize()
json.dump(res,open("scratch/se/outlines.json","w",newline="\n"))
