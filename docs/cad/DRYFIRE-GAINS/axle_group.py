"""DRYFIRE-GAINS session 2: gaps of the parts that move with the cam axle (cam, clamp caps) to those that do not, before and after the
0.10 mm shift, on the day's twin meshes. Prints one line per pair: [before, after] mm. Run from the repo root with PYTHONPATH=."""
import numpy as np, trimesh, json
from docs.fe.crosscheck import bow_geom as BG
from tools import fe
from tools.fe.twin import part_mesh
names=fe.describe().split("\n",1)[1].split(", ")
M={}
for n in names:
    try: M[n]=part_mesh(n)
    except Exception: pass
g=[n for n in M if any(k in n for k in ("Cam","LimbClamp","6X25","HK0608"))]
print(g)
v=-BG.clamp_vec_B([0,0.1,0]); T=BG.T_CLAMP
print("move",v)
near=[n for n in g if np.linalg.norm(M[n].bounds.mean(0)-T)<40]
print("near",near)
grp=[n for n in near if "Spacer" not in n and ("Cam" in n or "Ext" in n)]
oth=[n for n in M if n not in g]
for a in grp:
    A=M[a]; P=np.r_[A.vertices,A.triangles_center]
    for n in oth:
        m=M[n]
        if (m.bounds[0]>A.bounds[1]+4).any() or (m.bounds[1]<A.bounds[0]-4).any(): continue
        q=P[((P>m.bounds[0]-4)&(P<m.bounds[1]+4)).all(1)]
        if not len(q): continue
        from scipy.spatial import cKDTree
        if len(q)>6000: q=q[np.argsort(cKDTree(m.vertices).query(q)[0])[:6000]]
        r=[]
        for d in (0*v,v):
            r.append(min(trimesh.proximity.closest_point(m,q[i:i+300]+d)[1].min() for i in range(0,len(q),300)))
        print(a,"|",n,np.round(r,2),flush=True)
