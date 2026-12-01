import json, math, pickle, numpy as np, re
from load import *
from analyse import S, ZS, A_L, PHI_L
from shapely.geometry import LineString, Point, Polygon, MultiPolygon, box
from shapely.ops import unary_union, nearest_points
from shapely import affinity
per = pickle.load(open('static_slices.pkl', 'rb'))
KNOB = re.compile(r'CableKnob|M6x16 Countersunk')   # today's posts and their screws: excluded (they move with the post)
R_POST = 7.5 + 0.5   # today's CableKnob flange radius 7.5 (CAD) + 0.5 clearance (assumed)
R_CAB = 1.5          # cable radius (CAD string mesh, 3.0 mm)
Z_TRACK_L, Z_TRACK_P, Z_GROOVE = 21.18, 21.30, 19.99
def static_union(z, exclude=KNOB):
    return unary_union([d[z] for n, d in per.items() if z in d and not exclude.search(n)])
STAT = {float(z): static_union(float(z)) for z in ZS}
STAT_BAND = unary_union([g for z, g in STAT.items() if z >= 18.2])   # post band z 18.25..23.0 (above the ear top face 18.0)
# ---- moving parts: CAD Load footprints, re-posed along the sim path
def proj(n, cfg='Load', zlo=-1e9, zhi=1e9):
    tri = world(n, cfg); w = tri.reshape(-1, 3)
    zs = [z for z in np.arange(max(w[:,2].min(), zlo)+0.01, min(w[:,2].max(), zhi), 0.5)]
    g = unary_union([section(tri, z).buffer(0) for z in zs]) if zs else Polygon()
    return g
CAM_BAND = unary_union([section(world('A. Cam-1/LeftCam-1'), z).buffer(0) for z in ZS if 19.08 < z < 27.48])  # cam at band z
CAM_ALL = proj('A. Cam-1/LeftCam-1')
TIP = unary_union([proj(n) for n in parts('Load') if n.startswith('A. Cam-1/') and 'LeftCam' not in n])  # clamp stack, all z (-15.9..62.5)
TIP_BAND = unary_union([proj(n, zlo=18.2, zhi=23.0) for n in parts('Load') if n.startswith('A. Cam-1/') and 'LeftCam' not in n])
def pose(g, axle, ang_deg, ref_axle=A_L, ref_ang=0.0):
    g2 = affinity.rotate(g, ang_deg - ref_ang, origin=tuple(ref_axle))
    return affinity.translate(g2, axle[0]-ref_axle[0], axle[1]-ref_axle[1])
def mirror(g): return affinity.scale(g, 1, -1, origin=(0, 0))
def states(case):
    v = S[case]; st = [v['brace']] + v['points']
    return st
TIP_REF = S['cad']['points'][-1]['tip']
def sweep(case, every=3):
    cams, tips, tipb, limbs, prims = [], [], [], [], []
    for k, s in enumerate(states(case)):
        if k % every and k != len(states(case)) - 1: continue
        ax = s['axle']
        cams.append(pose(CAM_BAND, ax, s['phi'], ref_ang=PHI_L))
        tips.append(pose(TIP, ax, s['tip'], ref_ang=TIP_REF)); tipb.append(pose(TIP_BAND, ax, s['tip'], ref_ang=TIP_REF))
        L = np.array(s['limb']); t = math.radians(s['tip'])
        ext = L[-1] + 45.0 * np.array([math.cos(t), math.sin(t)])
        limbs.append(LineString(np.vstack([L, ext])).buffer(2.5))
        pin = s.get('pin_x', s.get('x'))
        prims.append(LineString([(pin, 5.352), tuple(s['pt'])]).buffer(1.5))
    return dict(cam=unary_union(cams), tip=unary_union(tips), tipb=unary_union(tipb), limb=unary_union(limbs), prim=unary_union(prims))
if __name__ == '__main__':
    out = {}
    for case in S:
        sw = sweep(case)
        out[case] = sw
        print(case, {k: round(v.area) for k, v in sw.items()})
    pickle.dump(dict(STAT=STAT, STAT_BAND=STAT_BAND, CAM_BAND=CAM_BAND, TIP=TIP, sweeps=out), open('sweeps.pkl', 'wb'))
