# CAD-GAB3 session 3: handle crank-relief geometry. Run from the repo root; needs the scratch pose pack scratch/p2_gab3 (CAD-Z pack + session-2 midarm meshes).
import sys, math, numpy as np
from shapely.geometry import Polygon
from shapely.ops import unary_union
from shapely import affinity
side = sys.argv[1]; YB = float(sys.argv[3]) if len(sys.argv) > 3 else 14.0; YA = 17.2
exec(open('docs/cad/CAD-GAB3/relief/env2d.py').read().split("bb = P0.bounding_box()")[0].replace("side = sys.argv[1] if len(sys.argv) > 1 else 'L'", ""))
sys.path.insert(0, "docs/cad/CAD-GAB3/relief"); from cutpoly import ZA, ZB
A = Polygon(ZA); B = Polygon(ZB); print('valid', A.is_valid, B.is_valid, round(A.area,2), round(B.area,2))
def rot(g, adeg): return affinity.rotate(g, adeg - math.degrees(A0), origin=(O[0], O[1]))
sg = 1 if side == 'L' else -1; vol = 0; left_tot = 0
for ya in np.arange(10.05, 17.2, 0.2):
    y = sg*ya
    Hs = sec(H, y); Ps = sec(P0, y)
    if Hs is None: print("y", round(y,2), "no handle"); continue
    CUT = unary_union([A, B]) if ya <= YB else A
    if ya > YA: CUT = Polygon()
    rem = Hs.intersection(CUT).area; vol += rem*0.2
    if Ps is not None:
        S = unary_union([rot(Ps, a) for a in np.arange(-133.0, -140.0-1e-9, -0.1)] + [rot(Ps, -140.0)])
        left = Hs.difference(CUT).intersection(S.buffer(0.3)).area
        left0 = Hs.difference(CUT).intersection(S).area
        need = Hs.intersection(S.buffer(0.3)).area
    else: left = left0 = need = 0
    left_tot += left0*0.2
    print('y', round(y,2), 'removed', round(rem,3), 'need(0.3)', round(need,3), 'left in 0.3 band', round(left,4), 'left overlap', round(left0,4))
print('removed volume ~', round(vol,2), 'mm3; residual overlap ~', round(left_tot,4), 'mm3')
