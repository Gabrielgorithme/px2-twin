import gmsh, json, math, sys
import numpy as np
step="docs/fe/inputs/Sear_2026-12-20.step"
gmsh.initialize(); gmsh.option.setNumber("General.Terminal",0)
vols=[d for d in gmsh.model.occ.importShapes(step) if d[0]==3]
gmsh.model.occ.synchronize()
c0=math.cos(math.radians(2.7907889)); s0=math.sin(math.radians(2.7907889)); T=(-195.432737,5.249998,9.590099)
def toB(p): x,y,z=p; return [-c0*x-s0*y+T[0], -z+T[1], s0*x-c0*y+T[2]]
out=[]
for _,v in vols:
    _,surfs=gmsh.model.getAdjacencies(3,v)
    curves=set()
    for s in surfs:
        _,cs=gmsh.model.getAdjacencies(2,s); curves.update(cs)
    for c in sorted(curves):
        bb=gmsh.model.getBoundingBox(1,c)
        if abs(bb[2]-bb[5])>2e-3: continue
        zp=(bb[2]+bb[5])/2
        if not (abs(zp-1.75)<3e-3 or abs(zp-8.75)<3e-3): continue
        lo,hi=gmsh.model.getParametrizationBounds(1,c)
        u=(lo[0]+hi[0])/2
        m=np.array(gmsh.model.getValue(1,c,[u])); t=np.array(gmsh.model.getDerivative(1,c,[u]))
        if np.linalg.norm(t)<1e-12: continue
        t=t/np.linalg.norm(t); n=np.cross([0,0,1],t); n/=np.linalg.norm(n)
        L=gmsh.model.occ.getMass(1,c) if False else None
        # length by sampling
        us=np.linspace(lo[0],hi[0],21); P=np.array(gmsh.model.getValue(1,c,list(us))).reshape(-1,3)
        L=float(np.sum(np.linalg.norm(np.diff(P,axis=0),axis=1)))
        eps=0.01
        q=[]
        for a in (1,-1):
            for b in (1,-1):
                p=m+eps*a*n+eps*b*np.array([0,0,1.0])
                q.append(gmsh.model.isInside(3,v,list(p))>0)
        k=sum(q)
        # floor width: on the side with only one layer, distance across? skip
        out.append(dict(vol=int(v),curve=int(c),mid=m.round(4).tolist(),B=[round(x,3) for x in toB(m)],L=round(L,4),inside=int(k),
                        kind="concave" if k==3 else ("convex" if k==1 else f"k{k}")))
gmsh.finalize()
json.dump(out,open("docs/cad/SEAR-EDGE/layer_edges.json","w",newline="\n"),indent=1)
for o in out:
    print(o["vol"],o["kind"],o["B"],o["L"])
