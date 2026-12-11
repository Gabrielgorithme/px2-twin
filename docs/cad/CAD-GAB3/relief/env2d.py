# CAD-GAB3 session 3: handle crank-relief geometry. Run from the repo root; needs the scratch pose pack scratch/p2_gab3 (CAD-Z pack + session-2 midarm meshes).
import sys, math, json, numpy as np
exec(open('docs/cad/CAD-GAB3/relief/sweep.py').read().split("print('O'")[0])
from shapely.geometry import Polygon, MultiPolygon
from shapely.ops import unary_union
from shapely import affinity
side = sys.argv[1] if len(sys.argv) > 1 else 'L'
HN = 'A. Handles-1/HandleLeft-1' if side == 'L' else 'A. Handles-1/HandleRight-1'
PN = 'A. Arm-1/PlateArm-1' if side == 'L' else 'A. Arm-1/PlateArm_ M-1'
amax = float(sys.argv[2]) if len(sys.argv) > 2 else -140.3
H = load(HN); P0 = load(PN)
R2 = [[1,0,0,0],[0,0,1,0],[0,-1,0,0]]
def sec(Mm, y):
    polys = Mm.transform(R2).slice(-y).to_polygons()
    # polygons with orientation: build via even-odd
    g = None
    for p in polys:
        p = np.asarray(p)
        if len(p) < 3: continue
        pg = Polygon(p).buffer(0)
        g = pg if g is None else g.symmetric_difference(pg)
    return g
bb = P0.bounding_box(); ylo, yhi = bb[1], bb[4]
print('plate y', ylo, yhi)
hb = H.bounding_box(); ys = [float(y) for y in sys.argv[3].split(',')] if len(sys.argv) > 3 else np.linspace(max(ylo,hb[1])+0.02, min(yhi,hb[4])-0.02, 9)
BOX = Polygon([(O[0]-60,O[1]-60),(O[0]+60,O[1]-60),(O[0]+60,O[1]+60),(O[0]-60,O[1]+60)])
def rot(g, adeg):  # rotate stowed plate to absolute crank angle adeg
    return affinity.rotate(g, adeg - math.degrees(A0), origin=(O[0], O[1]))
for y in ys:
    Ps = sec(P0, y); Hs = sec(H, y)
    if Ps is None or Hs is None: print('y', y, 'none'); continue
    Ps = Ps.intersection(BOX); a_lo=-133.0
    S = unary_union([rot(Ps, a) for a in np.arange(a_lo, amax-1e-9, -0.1)] + [rot(Ps, amax)])
    I = Hs.intersection(S)
    print('y', round(y,2), 'handle area inside sweep', round(I.area,3))
    Ib = Hs.intersection(S.buffer(0.3))
    geoms = [I] if I.geom_type == 'Polygon' else list(I.geoms)
    for g in geoms:
        if g.area < 1e-3: continue
        c = np.array(g.exterior.coords)
        r = np.hypot(c[:,0]-O[0], c[:,1]-O[1]); th = np.degrees(np.arctan2(c[:,1]-O[1], c[:,0]-O[0]))
        print(' piece area', round(g.area,3), 'B x', c[:,0].min().round(2), c[:,0].max().round(2), 'z', c[:,1].min().round(2), c[:,1].max().round(2), 'r', r.min().round(2), r.max().round(2))
json.dump(dict(O=O.tolist(), S=[list(map(list, np.array(p.exterior.coords).round(4))) for p in ([S] if S.geom_type=='Polygon' else S.geoms)],
               Hs=[list(map(list, np.array(p.exterior.coords).round(4))) for p in ([Hs] if Hs.geom_type=='Polygon' else Hs.geoms)],
               Pmax=[list(map(list, np.array(p.exterior.coords).round(4))) for p in ([rot(Ps,amax)] if rot(Ps,amax).geom_type=='Polygon' else rot(Ps,amax).geoms)],
               Pmin=[list(map(list, np.array(p.exterior.coords).round(4))) for p in ([rot(Ps,-133.0)] if rot(Ps,-133.0).geom_type=='Polygon' else rot(Ps,-133.0).geoms)]),
          open(f'scratch/gab3s3/env_{side}.json','w'))
