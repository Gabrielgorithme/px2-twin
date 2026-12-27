"""Cross-sections at a given y of the whole bow at the drawn pose, frame B. world.pkl: {part#n: (vertices, faces)} of every part of the CAD export of 2026-12-25
(data/cad_exports/2026-12-25_CAD-RESYNC-LAST_raw), triangulated; kept on this PC only."""
import pickle,numpy as np,trimesh
from shapely.geometry import Polygon,Point,box,LineString
from shapely import affinity as A
from shapely.ops import unary_union
W=pickle.load(open('C:/PX2work/scratch/mill_all/small/work/world.pkl','rb')); M={k:trimesh.Trimesh(*v,process=True) for k,v in W.items()}
def msec(m,y):
    s=m.section(plane_origin=[0,y,0],plane_normal=[0,1,0])
    if s is None: return Polygon()
    P=sorted([Polygon(d[:,[0,2]]).buffer(0) for d in s.discrete if len(d)>3],key=lambda p:-p.area); R=Polygon()
    for p in P: R=R.symmetric_difference(p)
    return R
_c={}
def sec(n,y):
    if (n,y) not in _c: _c[n,y]=msec(M[n],y)
    return _c[n,y]
