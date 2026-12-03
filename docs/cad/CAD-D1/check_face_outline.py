"""CAD-D1 check: the NutV2 side-face outline (z = +3.3125, after Fillet4) against TRIG-NUT's drawing table, frame B.

  python docs/cad/CAD-D1/check_face_outline.py docs/cad/CAD-D1/nut_face_readback.json
Prints the two-way distance outside and inside the head zone, per table row 13-22, the largest steel beyond the table
(face outline outside the table polygon) in the head zone (extra_steel_max) and over the whole face
(extra_steel_max_face), and the largest steel removed (inside).
"""
import json, sys, os, numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import nut_d1_geometry as G, check_nut_outline as C
from scipy.spatial import cKDTree
from shapely.geometry import Polygon, Point
def toB(P):
    u,v=P[:,0],P[:,1]; return np.c_[G.PIV[0]-v*G.C_ROT-u*G.S_ROT, G.PIV[1]-v*G.S_ROT+u*G.C_ROT]
def inhead(P):
    h=C.HEAD; return (P[:,0]>=h[0])&(P[:,0]<=h[2])&(P[:,1]>=h[1])&(P[:,1]<=h[3])
rows=G.rows()
def rs(r,step=0.002): return C.samp({"t": r["type"], "p0": r["start_B"], "p1": r["end_B"], "c": r.get("centre_B"), "R": r.get("R"),"dir": -1 if r.get("sweep_deg", 1) < 0 else 1},step=step)
T=np.vstack([rs(r) for r in rows]); TP=Polygon(T)
for fn in sys.argv[1:]:
    F=json.load(open(fn))['3.3125']; segs=[]
    for L in F:
        L=np.array(L)
        for a,b in zip(L[:-1],L[1:]):
            n=max(1,int(np.linalg.norm(b-a)/0.002)); segs.append(a+(b-a)*np.linspace(0,1,n+1)[:,None])
    P=toB(np.vstack(segs)); P=P[np.linalg.norm(P-G.PIV,axis=1)>1.6]
    d1=cKDTree(T).query(P)[0]; d2=cKDTree(P).query(T)[0]; h1=inhead(P); h2=inhead(T)
    out={'outside_head':round(float(max(d1[~h1].max(),d2[~h2].max())),4),'head':round(float(max(d1[h1].max(),d2[h2].max())),4)}
    for k in (19,20,21,22):
        r=[r for r in rows if r['#']==k][0]; out['row%d'%k]=round(float(cKDTree(P).query(rs(r))[0].max()),4)
    ext=[TP.exterior.distance(Point(p)) for p in P[h1] if not TP.contains(Point(p))]
    out['extra_steel_max']=round(max(ext),4) if ext else 0
    extf=[TP.exterior.distance(Point(p)) for p in P if not TP.contains(Point(p))]
    out['extra_steel_max_face']=round(max(extf),4) if extf else 0
    print(fn, out)
    if True:
        for k in (13,14,15,16,17,18):
            r=[r for r in rows if r['#']==k][0]; out['row%d'%k]=round(float(cKDTree(P).query(rs(r))[0].max()),4)
        ins=[TP.exterior.distance(Point(p)) for p in P[h1] if TP.contains(Point(p))]
        print('   rows13-18',{k:v for k,v in out.items() if k[3:].isdigit() and int(k[3:])<19}, 'steel removed max', round(max(ins),4))
