import json, math, pickle, numpy as np, re
from load import *
from envelope import *
from main import free_post, WIN, SW, rnd, CADMOV
from anchors import check, cable, PER
from shapely.geometry import Point, Polygon, box, LineString
from shapely.ops import unary_union, nearest_points
CC = pickle.load(open('carriers.pkl', 'rb'))
PICKS = [('maxenergy_-165_-15', (-165.0, -15.0)), ('maxfill_-115_45', (-115.0, 45.0)), ('hand_-95_75', (-95.0, 75.0)), ('hand_-95_75', (-95.0, 67.5)), ('whatif12_-95_60', (-95.0, 60.0))]
out = []
for case, p in PICKS:
    P = Point(p); disc = P.buffer(R_POST)
    free, post = free_post([case])
    way = []
    for n, d in PER.items():
        for z, g in d.items():
            if z >= 18.2 and disc.intersects(g): way.append(n.split('/')[-1]); break
    sw = SW[case]
    if disc.intersects(sw['cam']): way.append('own LeftCam sweep (z 19.08..27.48)')
    if disc.intersects(sw['tipb']): way.append('own tip clamp stack sweep (LimbClamp/ExtLimbClamp/6X25, z 18.2..23)')
    if disc.intersects(sw['tip']): way.append('own tip clamp stack sweep, all z (-15.9..62.5): a bracket cannot pass')
    if disc.intersects(sw['limb']): way.append('own limb sweep (z <=16.80 and >=30.00): post must sit between the limbs')
    if disc.intersects(sw['prim']): way.append('own primary string sweep (z 23.89..26.89): nothing above z 23.4 at the post')
    # states where the cam reaches the post disc
    sts = [S[case]['brace']] + S[case]['points']
    camhit = [s.get('pin_x', s.get('x')) for s in sts if disc.intersects(affinity.rotate(affinity.translate(CAM_BAND, s['axle'][0]-A_L[0], s['axle'][1]-A_L[1]), s['phi']-PHI_L, origin=tuple(s['axle'])))]
    inside = post.contains(P)
    q = nearest_points(post, P)[0] if not inside else P
    # nearest point also outside the own limb sweep? report both
    post_nolimb = post.difference(sw['limb'])
    q2 = nearest_points(post_nolimb, P)[0]
    # carrier of q
    carrier = [k for k, v in CC['C'].items() if False]
    r = check(case, p)
    # cable to the nearest feasible point: tangent recomputed on the pick's cam path (approximation: the path itself would shift)
    rq = check(case, (q.x, q.y), use_sim_tangent=False) if not inside else None
    out.append(dict(case=case, anchor=list(p), inside_envelope=bool(inside), distance_to_envelope_mm=round(P.distance(post), 2) if not inside else -round(post.boundary.distance(P), 2),
                    in_the_way=way, cam_reaches_post_at_pin_x=[round(min(camhit), 2), round(max(camhit), 2)] if camhit else None,
                    nearest_feasible=[round(q.x, 2), round(q.y, 2)], nearest_feasible_outside_limb_sweep=[round(q2.x, 2), round(q2.y, 2)], dist_to_that=round(P.distance(q2), 2),
                    cable=r, cable_to_nearest=rq))
    print(case, p, inside, round(P.distance(post), 2), way, camhit[:1], camhit[-1:], (round(q.x, 2), round(q.y, 2)), (round(q2.x, 2), round(q2.y, 2)), round(P.distance(q2), 2))
    if rq: print('   nearest cable:', json.dumps({k: rq[k] for k in ('static', 'other_cable', 'primary', 'limbs', 'bolt', 'other_side_moving')})[:600])
json.dump(out, open('anchors2.json', 'w'), indent=1)
