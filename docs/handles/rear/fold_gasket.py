"""the soft strip, in its closed shape, against every part that moves, 47 positions -> fold_gasket.json"""
import sys; sys.path.insert(0,"docs/handles/rear")
import numpy as np, manifold3d as mf, json
from sheet import scene_of
from kin import poses, where, kind
o=scene_of("keep_soft"); M=lambda m: mf.Manifold(mf.Mesh(np.asarray(m.points,np.float32),m.triangulate().faces.reshape(-1,4)[:,1:].astype(np.uint32)))
Z={k:M(v) for k,v in o.items() if not k.startswith(("HandleBone","HandleWood","HandleSpacer","HandleSeal"))}
Z={k:v for k,v in Z.items() if not v.is_empty()}
out={"label":"simulated, exact meshes, 47 positions; strip in its closed shape","left out":[k for k in o if k not in Z and not k.startswith(("HandleBone","HandleWood","HandleSpacer","HandleSeal"))]}
for n in ("strip",):
    g=M(o["HandleSeal#1"]); r={}
    for s,p in poses:
        q=g.transform(where("handle",s,p)[:3]); bb=np.array(q.bounding_box())
        for k,v in Z.items():
            kk=kind(k)
            if kk=="handle": continue
            w=v.transform(where(kk,s,p)[:3]) if kk!="bow" else v
            b=np.array(w.bounding_box())
            if np.any(b[:3]>bb[3:]) or np.any(b[3:]<bb[:3]): continue
            x=(q^w).volume()
            if x>.002 and x>r.get(k,[0])[0]: r[k]=[round(x,3),s,round(p,2)]
    out[n]=r
json.dump(out,open("docs/handles/rear/fold_gasket.json","w",newline="\n"),indent=1); print(out)
