import json, sys
import numpy as np
from shapely.geometry import LineString, Polygon
from shapely.ops import polygonize, unary_union
import matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
S=json.load(open(sys.argv[1])); W=float(sys.argv[2]); png=sys.argv[3]
def poly(segs):
    ls=[LineString(s) for s in segs]
    u=unary_union(ls); ps=list(polygonize(u))
    # even-odd: symmetric difference of all faces
    res=None
    for p in sorted(ps,key=lambda p:-p.area):
        res=p if res is None else res.symmetric_difference(p)
    return res.buffer(0)
out=[]
fig,axs=plt.subplots(1,2,figsize=(18,9))
for ax,(hc,hk,name) in zip(axs,(("1.75","4.4","+y"),("-1.75","-4.4","-y"))):
    Pc=poly(S[hc]); Pk=poly(S[hk])
    print(name,"centre area",round(Pc.area,3),"cheek area",round(Pk.area,3))
    for lab,D,col in (("cheek proud",Pk.difference(Pc),"C0"),("centre proud",Pc.difference(Pk),"C1")):
        op=D.buffer(-W/2,join_style=2).buffer(W/2,join_style=2)
        sl=D.difference(op.buffer(1e-4))
        geoms=getattr(sl,"geoms",[sl])
        for g in geoms:
            if g.area<1e-4: continue
            # width estimate: 2*area/perimeter-ish -> use max inscribed via buffer search
            w=0
            for t in np.arange(0.005,W,0.005):
                if g.buffer(-t/2).is_empty: w=t; break
            c=g.representative_point()
            out.append(dict(half=name,kind=lab,at_B=[round(c.x,3),round(c.y,3)],area=round(g.area,4),width_max=round(w,3),
                            bounds=[round(v,3) for v in g.bounds]))
            xs,ys=g.exterior.xy if g.geom_type=="Polygon" else (None,None)
            if xs is not None: ax.fill(xs,ys,color="r",alpha=.8)
            ax.annotate(f"{w:.2f}",(c.x,c.y),fontsize=8,color="r")
        for g in getattr(D,"geoms",[D]):
            if g.geom_type=="Polygon": ax.fill(*g.exterior.xy,color=col,alpha=.25)
    for P,c in ((Pc,"C1"),(Pk,"C0")):
        for g in getattr(P,"geoms",[P]):
            ax.plot(*g.exterior.xy,c,lw=.8)
            for i in g.interiors: ax.plot(*i.xy,c,lw=.8)
    ax.set_aspect("equal"); ax.set_title(name); ax.grid(alpha=.3)
plt.tight_layout(); plt.savefig(png,dpi=80)
for o in out: print(o)
json.dump(out,open(png.replace(".png",".json"),"w",newline="\n"),indent=1)
