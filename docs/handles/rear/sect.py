import sys; sys.path.insert(0,"docs/handles/rear")
import numpy as np, trimesh, matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
from view import load,COL,color
o=load(sys.argv[3] if len(sys.argv)>3 else None)
ys=[float(v) for v in sys.argv[2].split(",")]
fig,ax=plt.subplots(2,-(-len(ys)//2),figsize=(20,18)); ax=ax.ravel()
for a,y in zip(ax,ys):
    for n,m in o.items():
        if not n.startswith(("Handle","Riser","Slider","Mirror","M6","M4x6","PlateArm")): continue
        s=m.triangulate().slice(normal=(0,1,0),origin=(0,y+1e-4,0))
        if s.n_points==0: continue
        L=s.lines.reshape(-1,3)[:,1:]; P=s.points[:,[0,2]]
        from matplotlib.collections import LineCollection
        a.add_collection(LineCollection(P[L],colors=color(n,True) if n.startswith(("Handle","Slider")) else "#777",lw=1.4))
    a.set_xlim(-360,-262); a.set_ylim(-45,45); a.set_aspect("equal"); a.set_title(f"y {y}"); a.grid(alpha=.35); a.set_xticks(range(-360,-260,10))
plt.tight_layout(); plt.savefig(sys.argv[1],dpi=70)
