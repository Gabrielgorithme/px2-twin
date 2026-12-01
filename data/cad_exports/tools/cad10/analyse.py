import json, math, pickle, numpy as np, re, sys
from load import *
from shapely.geometry import LineString, Point, Polygon, MultiPolygon, box
from shapely.ops import unary_union
from shapely import affinity
S = json.load(open('sims.json'))
import os
DZ = float(os.environ.get('CAD10_DZ', '0.25'))             # z step of the static sections; halve it (CAD10_DZ=0.125) for the convergence check
Z_LO = 18.01                                             # first level above the knob flange bottom / Tensioner ear top face (18.00)
Z_EAR = 17.99                                            # r4 (audit CAD-10.3): 0.01 under the flange bottom, so a part whose top face is at 18.00 (the Tensioner ear) is an obstacle
ZS = np.unique(np.round(np.concatenate([np.arange(18.0, 23.01, DZ), [Z_EAR, Z_LO]]), 3))   # cable band slices (knob flange bottom 18.0 .. plate top 23.0)
MOVING = re.compile(r'^(A\. Cam-1|MirrorA\. Cam-3)/|Limb|String')
A_L = np.array([-69.259, 47.317]); PHI_L = 79.92116831202642   # CAD Load cam pose (baseline snapshot load_pose)
def static_slices():
    out = {}
    names = [n for n in parts('Load') if not MOVING.search(n)]
    per = {}
    for n in names:
        tri = world(n, 'Load'); w = tri.reshape(-1, 3)
        if w[:, 2].max() < ZS[0] or w[:, 2].min() > ZS[-1]: continue
        for z in ZS:
            if w[:, 2].min() <= z <= w[:, 2].max():
                g = section(tri, z).buffer(0)
                if not g.is_empty: per.setdefault(n, {})[float(z)] = g
    # the cocking mechanism is stowed in Load: add it from full draw to the rear stop and along the front-pin travel (CAD-02 snapshot), as keep-outs
    import mech
    per.update(mech.slices(ZS))
    return per
if __name__ == '__main__':
    per = static_slices()
    pickle.dump(per, open('static_slices.pkl', 'wb'))
    print(len(per), 'static parts in band:', sorted(per))
