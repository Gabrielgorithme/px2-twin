"""Revision 4 (audit CAD-10.3): with the Tensioner ear top flat an obstacle, the pocket at the nearest clean pair B(-174.5, +-21.0) is
under 1 mm long and every gap there is under 1.3 mm. This finds the nearest pair to B(-165, -15) where the flange keeps 3.5 mm
(0.5 clearance + 3.0, the same gap as the recommended B(-95, ..) points) to every static part, the mechanism (full draw to the rear stop,
front-pin travel) and the cam / clamp footprints grown by the pose margin, and checks its cable over every state.
Reads free.pkl (post_margin) in the current folder. Output: roomy165.json. Grid 0.5 mm, +Y side (the -Y post is the mirror)."""
import json, numpy as np
from shapely.geometry import Point
from shapely import affinity
import pickle
from anchors import check
from envelope import limb_keep, R_POST
from main import SW
GAP = 3.5; STEP = 0.5; case = 'maxenergy_-165_-15'; P = Point(-165, -15)
post = pickle.load(open('free.pkl', 'rb'))['post_margin']
pair = post.intersection(affinity.scale(post, 1, -1, origin=(0, 0)))
edge = pair.boundary
cands = []
for x in np.arange(-200, -120 + 1e-9, STEP):
    for y in np.arange(12.5, 60 + 1e-9, STEP):
        q = Point(x, y)
        if pair.contains(q):
            g = edge.distance(q) + (R_POST - 7.5)         # flange gap: R 8.0 keep-out edge -> R 7.5 flange
            if g >= GAP: cands.append((P.distance(q), float(x), float(y), g))
cands.sort()
def clean(r): return not r['static'] and not r['other_cable']['crosses'] and not r['bolt']['crosses'] and not r['other_side_moving']['crosses'] and not r.get('no_tangent_states')
for d, x, y, g in cands:
    r = check(case, (x, y), every=8, use_sim_tangent=False)
    if not clean(r): continue
    r1 = check(case, (x, y), every=1, use_sim_tangent=False)
    if not clean(r1): continue
    lk = limb_keep(SW, ('cad', 'today', case), 1)
    from load import world, section
    from envelope import Z_BAND_LO, KNOB
    from main import moving_band
    from shapely.ops import unary_union
    per = pickle.load(open('static_slices.pkl', 'rb'))
    near = {}
    for sg in (1, -1):
        Q = Point(x, sg * y)
        st = sorted((unary_union([g_ for z_, g_ in d_.items() if z_ >= Z_BAND_LO]).distance(Q) - 7.5, n_.split('/')[-1]) for n_, d_ in per.items() if not KNOB.search(n_))[:2]
        near['+Y' if sg > 0 else '-Y'] = dict(static_and_mechanism=[dict(part=n_, gap=round(g_, 2)) for g_, n_ in st],
                                              cams_and_clamps_with_pose_margin=round(moving_band(['cad', 'today', case], 3.0).distance(Q) - 7.5, 2),
                                              tensioner_ear_below_flange_z12p95_17p5=round(unary_union([section(world('A. Handles-1/Tensioner-1'), z_).buffer(0) for z_ in np.arange(12.95, 17.501, 0.25)]).distance(Q) - 7.5, 2))
    out = dict(rule='nearest pair to B(-165,-15), +Y post and its mirror, with the R 7.5 flange >= %.1f mm from everything in the envelope (pose margin on cams and clamps), cable clean in every state; grid %.1f mm' % (GAP, STEP),
               point=[x, y], dist_from_anchor=round(d, 2), flange_gap_to_envelope_mm=round(g, 2),
               post_centre_to_limb_footprint_mm=round(lk.distance(Point(x, y)), 2), reach_from_outplate_face_mm=round(y - 12.5, 2), nearest=near,
               cable=r1, cable_clean=True)
    print(json.dumps(out)[:700])
    json.dump(out, open('roomy165.json', 'w'), indent=1)
    break
