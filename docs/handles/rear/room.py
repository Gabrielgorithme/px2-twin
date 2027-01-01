"""free room in the handle's own frame (down place) at heights y: union over the fold of every part that moves past it"""
import sys; sys.path.insert(0,"docs/handles/rear")
import numpy as np, matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt, pickle
from view import load,color
from kin import *
from shapely.geometry import LineString,Polygon,MultiLineString
from shapely.ops import unary_union,polygonize
from shapely import affinity, transform
o=load(sys.argv[2] if len(sys.argv)>2 else None)
ys=[8.5,9.8,12,14.2,16,18,20,22.5]
def sec(m,y):
    s=m.slice(normal=(0,1,0),origin=(0,y+1e-4,0))
    if s.n_points<3: return None
    P=np.round(s.points[:,[0,2]],4);Ls=s.lines.reshape(-1,3)[:,1:]
    pp=list(polygonize(unary_union([LineString(P[l]) for l in Ls if (P[l[0]]!=P[l[1]]).any()])))
    g=Polygon()
    for q in sorted(pp,key=lambda q:-q.area): g=g.symmetric_difference(q) if g.contains(q.representative_point()) else g.union(q)
    return g
names=[n for n in o if n.startswith(("Handle","Riser","Slider","M6","M4x18","Mirror","M4x6","25mm","RearLimb","PlateArm","M5","M3","M2.5","TopCyl","BottomCyl"))]
def T2(g,M): return affinity.affine_transform(g,[M[0,0],M[0,2],M[2,0],M[2,2],M[0,3],M[2,3]])
R={}
fig,ax=plt.subplots(2,4,figsize=(28,15));ax=ax.ravel()
draw=lambda a,g,c,**k:[a.fill(*np.array(q.exterior.coords).T,color=c,**k) for q in getattr(g,"geoms",[g]) if q.geom_type=="Polygon" and not q.is_empty]
for a,y in zip(ax,ys):
    u={}
    for n in names:
        g=sec(o[n],y)
        if g is None or g.is_empty: continue
        k=kind(n)
        if k=="handle": u.setdefault("self",{})[n]=g; continue
        sw=[]
        for s,d in poses:
            M=np.linalg.inv(where("handle",s))@where(k,s,d); sw.append(T2(g,M))
        u[n]=(g,unary_union(sw))
    R[y]=u
    for n,v in u.items():
        if n=="self": continue
        draw(a,v[1],{"HandleB":"#d9443a","HandleL":"#9a6fd0","HandleK":"#d97aa5"}.get(n[:7],"#999") if n.startswith("Handle") else "#aaa",alpha=.25)
    for n,g in u.get("self",{}).items(): draw(a,g,color(n,True),alpha=.8)
    for n,v in u.items():
        if n!="self":
            for q in getattr(v[0],"geoms",[v[0]]): a.plot(*np.array(q.exterior.coords).T,color="k",lw=1)
    a.set_xlim(-360,-262);a.set_ylim(-45,45);a.set_aspect("equal");a.grid(alpha=.35);a.set_title(f"y {y}")
plt.tight_layout();plt.savefig(sys.argv[1],dpi=62);pickle.dump(R,open("scratch/rear/m/room.pkl","wb"))
