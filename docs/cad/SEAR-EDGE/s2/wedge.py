import gmsh, sys, json, math
import numpy as np
from scipy.spatial import cKDTree
def edges(step):
    gmsh.initialize(); gmsh.option.setNumber("General.Terminal",0)
    vols=[d for d in gmsh.model.occ.importShapes(step) if d[0]==3]; gmsh.model.occ.synchronize()
    rows=[]
    for _,v in vols:
        _,surfs=gmsh.model.getAdjacencies(3,v); cs=set()
        for s in surfs: cs.update(gmsh.model.getAdjacencies(2,s)[1])
        for c in cs:
            up,_=gmsh.model.getAdjacencies(1,c); fs=[f for f in up if f in surfs]
            if len(fs)!=2: continue
            lo,hi=gmsh.model.getParametrizationBounds(1,c)
            angs=[]
            for u in np.linspace(lo[0],hi[0],7)[1:-1]:
                p=np.array(gmsh.model.getValue(1,c,[u]))
                ns=[]
                for f in fs:
                    q=gmsh.model.getParametrization(2,f,list(p)); n=np.array(gmsh.model.getNormal(f,q)); ns.append(n/np.linalg.norm(n))
                t=np.array(gmsh.model.getDerivative(1,c,[u])); 
                # interior wedge angle via inside test
                d=-(ns[0]+ns[1]); 
                if np.linalg.norm(d)<1e-9: angs.append(180.0); continue
                d/=np.linalg.norm(d)
                cosang=np.clip(np.dot(ns[0],ns[1]),-1,1); a=math.degrees(math.acos(cosang))  # angle between normals
                ins=gmsh.model.isInside(3,v,list(p+0.003*d))>0
                angs.append(180-a if ins else 180+a)   # interior angle
            rows.append((c,p.tolist(),min(angs)))
    gmsh.finalize(); return rows
A=edges(sys.argv[1]); B=edges(sys.argv[2])
ta=cKDTree([r[1] for r in A])
new=[r for r in B if ta.query(r[1])[0]>1e-3]
print("orig min interior angle", round(min(r[2] for r in A),1), "n edges",len(A))
print("new edges",len(new))
for r in sorted(new,key=lambda r:r[2])[:12]: print(round(r[2],1), [round(x,3) for x in r[1]])
