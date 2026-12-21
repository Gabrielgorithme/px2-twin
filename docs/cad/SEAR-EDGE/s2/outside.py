import json, sys
from shapely.geometry import LineString
from shapely.ops import polygonize, unary_union
def poly(segs):
    res=None
    for p in sorted(polygonize(unary_union([LineString(s) for s in segs])),key=lambda p:-p.area):
        res=p if res is None else res.symmetric_difference(p)
    return res.buffer(0)
A=json.load(open("scratch/se/sect2.json")); B=json.load(open(sys.argv[1]))
U={"+":poly(A["1.75"]).union(poly(A["4.4"])),"-":poly(A["-1.75"]).union(poly(A["-4.4"]))}
for k,segs in B.items():
    P=poly(segs); s="-" if k.startswith("-") else "+"
    out=P.difference(U[s].buffer(0.002))
    pieces=[g for g in getattr(out,"geoms",[out]) if g.area>1e-4]
    print(k, round(out.area,4), [ (round(g.centroid.x,2),round(g.centroid.y,2),round(g.area,4)) for g in pieces][:6])
