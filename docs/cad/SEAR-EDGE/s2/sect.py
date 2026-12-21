import gmsh, math, sys, json
import numpy as np
step=sys.argv[1]; out=sys.argv[2]
c0=math.cos(math.radians(2.7907889)); s0=math.sin(math.radians(2.7907889)); T=(-195.432737,5.249998,9.590099)
def toB(P): x,y,z=P[:,0],P[:,1],P[:,2]; return np.c_[-c0*x-s0*y+T[0], -z+T[1], s0*x-c0*y+T[2]]
gmsh.initialize(); gmsh.option.setNumber("General.Terminal",0)
vols=[d for d in gmsh.model.occ.importShapes(step) if d[0]==3]
gmsh.model.occ.synchronize()
bb=gmsh.model.getBoundingBox(-1,-1); print("bbox",bb)
res={}
for yB in [float(a) for a in sys.argv[3].split(",")]:
    z=T[1]-yB
    sq=gmsh.model.occ.addRectangle(bb[0]-1,bb[1]-1,z,bb[3]-bb[0]+2,bb[4]-bb[1]+2)
    r,_=gmsh.model.occ.intersect([(2,sq)],[(3,v) for _,v in vols],removeObject=True,removeTool=False)
    gmsh.model.occ.synchronize()
    segs=[]
    for dim,s in r:
        for c in gmsh.model.getBoundary([(dim,s)],oriented=False):
            lo,hi=gmsh.model.getParametrizationBounds(1,abs(c[1]))
            P=np.array(gmsh.model.getValue(1,abs(c[1]),list(np.linspace(lo[0],hi[0],60)))).reshape(-1,3)
            segs.append(toB(P)[:,[0,2]].round(4).tolist())
    res[str(yB)]=segs
    gmsh.model.occ.remove(r,recursive=True); gmsh.model.occ.synchronize()
    print(yB,len(segs))
json.dump(res,open(out,"w"))
