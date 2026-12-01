"""How far the simulated full-draw pose (draw_force, CAD strings) is from the CAD Load pose, per moving footprint.
The margin M_POSE in envelope.py must cover the cam and clamp differences; for the limb both footprints are kept. Output: posemargin.json."""
import json, math, numpy as np
from load import *
from envelope import *
from shapely.geometry import Point, LineString
def pts(g, step=0.25):
    b = g.segmentize(step).boundary
    return np.array([c for l in (b.geoms if hasattr(b, 'geoms') else [b]) for c in l.coords])
def far(a, b, keep=lambda p: True):
    """largest distance from a boundary point of a to the area of b"""
    d = [(b.distance(Point(p)), p) for p in pts(a) if keep(p)]
    m = max(d, key=lambda t: t[0]); return round(float(m[0]), 2), [round(float(m[1][0]), 1), round(float(m[1][1]), 1)]
s = S['cad']['points'][-1]
cam_s = pose(CAM_BAND, s['axle'], s['phi'], ref_ang=PHI_L)
tip_s = pose(TIP, s['axle'], s['tip'], ref_ang=TIP_REF)
L = np.array(s['limb']); t = math.radians(s['tip'])
limb_s = LineString(np.vstack([L, L[-1] + 45.0 * np.array([math.cos(t), math.sin(t)])])).buffer(2.5)
tri = world('A. Riser-1/25mm Limb-1'); limb_c = section(tri, (tri[:, :, 2].min() + tri[:, :, 2].max()) / 2).buffer(0)
fwd = lambda p: p[0] > L[0][0]      # the sim limb starts at the clamp (x -286.43); the CAD strip runs on into the riser
out = dict(
    source="draw_force with the CAD strings (case 'cad', last point) against the CAD Load meshes of the pack; simulated vs CAD",
    axle_offset_mm=round(float(np.hypot(*(np.array(s['axle']) - A_L))), 2), axle_sim=[round(c, 2) for c in s['axle']], axle_cad=[round(float(c), 2) for c in A_L],
    cam_angle_offset_deg=round(s['phi'] - PHI_L, 2),
    cam_footprint=dict(sim_outside_cad=far(cam_s, CAM_BAND), cad_outside_sim=far(CAM_BAND, cam_s)),
    tip_clamp_stack=dict(sim_outside_cad=far(tip_s, TIP), cad_outside_sim=far(TIP, tip_s), note='tip angle of the stack taken equal at full draw (TIP_REF)'),
    limb=dict(sim_outside_cad=far(limb_s, limb_c), cad_outside_sim=far(limb_c, limb_s, fwd), note='forward of the clamp only; the CAD Load limb is a drawn shape, the sim limb a solved one'),
    preload='not compared: the Preload configuration has its own strings (handoff lesson 3), so the sim brace of the Load strings is another pose. The CAD Preload footprints are in the envelope as drawn.',
    M_POSE=M_POSE)
worst_cam = max(out['cam_footprint']['sim_outside_cad'][0], out['cam_footprint']['cad_outside_sim'][0], out['tip_clamp_stack']['sim_outside_cad'][0], out['tip_clamp_stack']['cad_outside_sim'][0])
worst_limb = max(out['limb']['sim_outside_cad'][0], out['limb']['cad_outside_sim'][0])
out['covered'] = dict(cam_and_clamps=dict(worst_difference=worst_cam, margin=M_POSE), limb=dict(worst_difference=worst_limb, handling='both the simulated sweep and the CAD Load/Preload limb footprints are in the limb keep-out, then grown by the margin'))
print(json.dumps(out, indent=1))
assert worst_cam <= M_POSE, 'M_POSE in envelope.py does not cover the sim-to-CAD difference of the cam and clamp footprints'
json.dump(out, open('posemargin.json', 'w'), indent=1)
