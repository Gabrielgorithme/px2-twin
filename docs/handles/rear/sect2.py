import sys; sys.path.insert(0,"docs/handles/rear")
import numpy as np, matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt, json
from matplotlib.collections import LineCollection
from view import load,color
o=load(sys.argv[2] if len(sys.argv)>2 else None)
P=json.load(open("data/cad_exports/2026-12-28_CAD-RESYNC-HANDLE/places.json"))["load_B"]["places"]["HandleBowPiece-1"]
R=np.array(P[:9]).reshape(3,3).T;t=np.array(P[9:12])*1e3
print("face N",R[:,0],"up",R[:,2],"org",t)
fig,ax=plt.subplots(2,4,figsize=(28,16));ax=ax.ravel()
pl=[("face",-.3),("face",-4),("face",2),("face",8),("x",-311),("x",-304),("x",-297),("x",-290)]
for a,(k,v) in zip(ax,pl):
    n_=R[:,0] if k=="face" else np.array([1.,0,0]);og=t+R[:,0]*v if k=="face" else np.array([v,0,0]);up=R[:,2] if k=="face" else np.array([0,0,1.])
    for n,m in o.items():
        if not n.startswith(("Handle","Riser","Slider","Mirror","M6","M4","PlateArm")): continue
        s=m.slice(normal=n_,origin=og)
        if s.n_points<3: continue
        q=np.c_[s.points[:,1],(s.points-(t if k=="face" else 0))@up]
        a.add_collection(LineCollection(q[s.lines.reshape(-1,3)[:,1:]],colors=color(n,True) if n.startswith(("Handle","Slider")) else "#777",lw=1.6))
    a.set_xlim(-2,32);a.set_ylim(-26,26);a.set_aspect("equal");a.set_title(f"{k} {v}");a.grid(alpha=.35)
plt.tight_layout();plt.savefig(sys.argv[1],dpi=58)
