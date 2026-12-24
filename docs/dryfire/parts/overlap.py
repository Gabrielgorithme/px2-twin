"""DRYFIRE-PARTS: does a Tensioner shape cut into its neighbours? Signed, unlike clear.py (which reads about 0 for an overlap).

    python -m docs.dryfire.parts.overlap old.stl new.stl ...      (surface meshes from geom.py)"""
import sys

import numpy as np
import trimesh

from tools.fe.twin import part_mesh

old = trimesh.load(sys.argv[1])
S = [(a, trimesh.load(a)) for a in sys.argv[2:]]
for n in ("SafetyBolt#1","SliderBody_OutPlateV2#1","SliderBody_MidPlate2#1","HandleLeft#1"):
    m=part_mesh(n)
    lo,hi=np.array([-223,10,4]),np.array([-180,53,24])
    v=np.vstack([m.vertices, trimesh.sample.sample_surface(m,60000,seed=1)[0]]); v=v[((v>lo)&(v<hi)).all(1)]
    for tag,w in S:
        if not len(v): print(n,tag,"no points near"); continue
        sd=trimesh.proximity.signed_distance(w,v)      # + inside the wing
        i=np.argmax(sd); so=trimesh.proximity.signed_distance(old,v[i:i+1])[0]
        ins=v[sd>0.02]
        print(n,tag,"deepest in the new part",round(float(sd[i]),2),"at",v[i].round(1),"(same point, old part",round(float(so),2),")", "zmax inside",ins[:,2].max().round(2) if len(ins) else None, "box",ins.min(0).round(1) if len(ins) else "",ins.max(0).round(1) if len(ins) else "",flush=True)
