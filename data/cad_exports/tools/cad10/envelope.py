import json, math, pickle, numpy as np, re
from load import *
from analyse import S, ZS, A_L, PHI_L, Z_LO, Z_EAR, DZ
from shapely.geometry import LineString, Point, Polygon, MultiPolygon, box
from shapely.ops import unary_union, nearest_points
from shapely import affinity
per = pickle.load(open('static_slices.pkl', 'rb'))
KNOB = re.compile(r'CableKnob|M6x16 Countersunk')   # today's posts and their screws: excluded (they move with the post)
R_POST = 7.5 + 0.5   # today's CableKnob flange radius 7.5 (CAD) + 0.5 clearance (assumed)
R_CAB = 1.5          # cable radius (CAD string mesh, 3.0 mm)
Z_TRACK_L, Z_TRACK_P, Z_GROOVE = 21.18, 21.30, 20.00   # groove: torus centre of the CableKnob mesh (knobslot.py checks it)
# Pose margin (assumed; sized on the simulated-vs-CAD pose difference, which posemargin.py computes and checks this covers).
# Grown onto every moving footprint (simulated sweeps and CAD Load/Preload poses) before a point is recommended.
# Sim full draw against CAD Load: cam footprint 2.30 mm, tip clamp stack 2.12 mm. The limb differs by 5.37 mm at mid-span;
# there both footprints (simulated sweep and CAD limbs) are in the keep-out, and the margin goes on top.
M_POSE = 3.0
def static_union(z, exclude=KNOB):
    return unary_union([d[z] for n, d in per.items() if z in d and not exclude.search(n)])
STAT = {float(z): static_union(float(z)) for z in ZS}
Z_BAND_LO = Z_EAR - 0.005
# Revision 4 (audit CAD-10.3): the band starts at z 17.99, under the flange bottom (18.00). A face at 18.00 under the flange is touching it
# (zero clearance) unless it is the post's own carrier: the Tensioner ear top flat is an obstacle for every carrier but the ear itself.
EAR = re.compile(r'A\. Handles-1/Tensioner-1$')
STAT_EAR_CARRIER = {float(z): (static_union(float(z), re.compile(KNOB.pattern + '|' + EAR.pattern)) if z < Z_LO - 0.005 else STAT[float(z)]) for z in ZS}
STAT_BAND_EAR_CARRIER = unary_union([g for z, g in STAT_EAR_CARRIER.items() if z >= Z_BAND_LO])   # for posts carried by the ear itself
# Post band z 17.99..23.0 (r3: 18.01..23.0): the whole height of the knob flange (18.00..22.00) and up to the plate top. Until revision 3 the band
# started at 18.25, which missed parts that are wider between 18.0 and 18.25 (round pin hardware, chamfered plate edges: up to 0.24 mm).
STAT_BAND = unary_union([g for z, g in STAT.items() if z >= Z_BAND_LO])
# ---- moving parts: CAD Load footprints, re-posed along the sim path
def zlevels(a, b, zlo=-1e9, zhi=1e9):
    """section levels of a part spanning a..b within zlo..zhi: step CAD10_DZ (so the convergence run halves it too), both ends included, 0.01 inside the end faces."""
    lo, hi = max(a, zlo) + 0.01, min(b, zhi) - 0.01
    if hi < lo: return []
    return sorted(set([float(z) for z in np.arange(lo, hi, DZ)] + [float(hi)]))
def proj(n, cfg='Load', zlo=-1e9, zhi=1e9):
    tri = world(n, cfg); w = tri.reshape(-1, 3)
    zs = zlevels(w[:, 2].min(), w[:, 2].max(), zlo, zhi)
    g = unary_union([section(tri, z).buffer(0) for z in zs]) if zs else Polygon()
    return g
CAM_BAND = unary_union([section(world('A. Cam-1/LeftCam-1'), z).buffer(0) for z in ZS if 19.08 < z < 27.48])  # cam at band z
CAM_ALL = proj('A. Cam-1/LeftCam-1')
TIP = unary_union([proj(n) for n in parts('Load') if n.startswith('A. Cam-1/') and 'LeftCam' not in n])  # clamp stack, all z (-15.9..62.5)
TIP_BAND = unary_union([proj(n, zlo=18.0, zhi=23.0) for n in parts('Load') if n.startswith('A. Cam-1/') and 'LeftCam' not in n])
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
def _limb_cad():
    gs = []
    for cfg, names in (('Load', ['A. Riser-1/25mm Limb-1', 'A. Riser-1/25mm Limb-2']), ('Preload', ['A. Riser-1/25mm Limb Preload-1', 'A. Riser-1/25mm Limb Preload-3'])):
        for n in names:
            tri = world(n, cfg); gs.append(section(tri, (tri[:, :, 2].min() + tri[:, :, 2].max()) / 2).buffer(0))
    g = unary_union(gs)
    assert g.centroid.y > 0
    return g
LIMB_CAD = _limb_cad()     # +Y limb pair as drawn, Load and Preload (CAD); mirror() gives the -Y side
def limb_keep(sweeps, cases, sg=1, margin=0.0):
    """XY footprint of the limb pair of one side over the stroke: simulated sweeps plus the CAD Load/Preload limbs, grown by margin."""
    g = unary_union([sweeps[c]['limb'] for c in cases] + [LIMB_CAD])
    if margin: g = g.buffer(margin)
    return g if sg > 0 else mirror(g)
if __name__ == '__main__':
    out = {}
    for case in S:
        sw = sweep(case)
        out[case] = sw
        print(case, {k: round(v.area) for k, v in sw.items()})
    pickle.dump(dict(STAT=STAT, STAT_BAND=STAT_BAND, STAT_BAND_EAR_CARRIER=STAT_BAND_EAR_CARRIER, CAM_BAND=CAM_BAND, TIP=TIP, sweeps=out), open('sweeps.pkl', 'wb'))
