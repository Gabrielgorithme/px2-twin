"""Each STR-02 anchor against the envelope: inside or outside, what is in the way, and the nearest points a post can take.
Two nearest points are given per anchor:
  edge        the nearest point of the free set itself. It lies ON the edge: the flange is 0.5 mm (the assumed clearance)
              from the nearest sweep. Not a recommendation.
  recommended the nearest point of the free set after every moving footprint (cam, clamp stack, limbs) is grown by M_POSE,
              which covers the sim-to-CAD pose difference. Whether its cable is clean is given beside it (cable_clean).
Every test is made for the pair of posts (the point and its mirror in y): the static parts and the cocking mechanism are not symmetric.
B(-95, 67.5) is not an STR-02 pick: it is run on the cam paths of both neighbouring picks and labelled so.
Output: anchors2.json."""
import json, math, pickle, numpy as np, re
from load import *
from envelope import *
from main import free_post, both_sides, occupied, WIN, SW, rnd, CADMOV
from anchors import check, cable, PER
from shapely.geometry import Point, Polygon, box, LineString
from shapely.ops import unary_union, nearest_points
NOPICK = 'NOT an STR-02 pick (no solve exists at this anchor): checked on the cam path of the B(-95, %s) pick'
PICKS = [('maxenergy_-165_-15', (-165.0, -15.0), 'STR-02 pick'), ('maxfill_-115_45', (-115.0, 45.0), 'STR-02 pick'),
         ('whatif12_-95_60', (-95.0, 60.0), 'STR-02 pick'),
         ('whatif12_-95_60', (-95.0, 67.5), NOPICK % '60'),
         ('hand_-95_75', (-95.0, 67.5), NOPICK % '75'),
         ('hand_-95_75', (-95.0, 75.0), 'STR-02 pick')]
def near(region, P):
    q = nearest_points(region, P)[0]
    if not region.contains(q):                       # a boundary point: step 0.01 inside so that later tests are stable
        c = region.buffer(-0.01)
        if not c.is_empty: q = nearest_points(c, P)[0]
    return q
def clean(r):
    return not r['static'] and not r['other_cable']['crosses'] and not r['bolt']['crosses'] and not r['other_side_moving']['crosses'] and not r.get('no_tangent_states')
def describe(case, q, P):
    occ0 = occupied([case]); sw = SW[case]
    occ0 = occ0.union(mirror(occ0))                              # the mirror post has to be clear as well
    d_l = limb_keep(SW, [case]).distance(q)
    return dict(point=[round(q.x, 2), round(q.y, 2)], moved_from_anchor_mm=round(P.distance(q), 2),
                post_centre_to_nearest_occupied_mm=round(occ0.distance(q), 2), flange_gap_mm=round(occ0.distance(q) - 7.5, 2),
                flange_gap_to_own_cam_sweep_mm=round(sw['cam'].distance(q) - 7.5, 2), flange_gap_to_own_clamp_sweep_mm=round(sw['tipb'].distance(q) - 7.5, 2),
                post_centre_to_limb_footprint_mm=round(d_l, 2),
                flange_over_the_limbs_in_xy=bool(d_l < 7.5), post_must_sit_between_the_limbs=bool(d_l < R_POST))
if __name__ == '__main__':
    out = []
    for case, p, label in PICKS:
        P = Point(p); disc = P.buffer(R_POST)
        free, post = free_post([case]); free_m, post_m = free_post([case], M_POSE)
        post, post_m = both_sides(post), both_sides(post_m)      # the pair of posts, +Y and -Y
        lkm = limb_keep(SW, [case], 1, M_POSE).buffer(R_POST)
        way = []
        for n, d in PER.items():
            for z, g in d.items():
                if z >= Z_BAND_LO and (disc.intersects(g) or mirror(disc).intersects(g)): way.append(n.split('/')[-1]); break
        sw = SW[case]
        if disc.intersects(sw['cam']): way.append('own LeftCam sweep (z 19.08..27.48)')
        if disc.intersects(sw['tipb']): way.append('own tip clamp stack sweep (LimbClamp/ExtLimbClamp/6X25, z 18.0..23)')
        if disc.intersects(sw['tip']): way.append('own tip clamp stack sweep, all z (-15.9..62.5): a bracket cannot pass')
        if disc.intersects(limb_keep(SW, [case])): way.append('own limb pair footprint (limbs at z <=16.80 and >=30.00): post must sit between the limbs')
        if disc.intersects(sw['prim']): way.append('own primary string sweep (z 23.89..26.89): nothing above z 23.4 at the post')
        sts = [S[case]['brace']] + S[case]['points']
        camhit = [s.get('pin_x', s.get('x')) for s in sts if disc.intersects(pose(CAM_BAND, s['axle'], s['phi'], ref_ang=PHI_L))]
        inside = post.contains(P); inside_m = post_m.contains(P)
        q_edge = P if inside else near(post, P)
        q_rec = P if inside_m else near(post_m, P)
        out_l = post_m.difference(lkm)
        q_out = P if out_l.contains(P) else near(out_l, P)
        r = check(case, p)
        rec = describe(case, q_rec, P); rec['cable'] = None if inside_m else check(case, (q_rec.x, q_rec.y), use_sim_tangent=False)
        rout = describe(case, q_out, P); rout['cable'] = None if q_out.equals(P) else check(case, (q_out.x, q_out.y), use_sim_tangent=False)
        for v, rr in ((rec, rec['cable'] or r), (rout, rout['cable'] or r)): v['cable_clean'] = bool(clean(rr))
        e = dict(case=case, anchor=list(p), label=label, is_str02_pick=label == 'STR-02 pick',
                 inside_envelope=bool(inside), distance_to_envelope_mm=round(P.distance(post), 2) if not inside else -round(post.boundary.distance(P), 2),
                 inside_envelope_with_pose_margin=bool(inside_m),
                 distance_to_envelope_with_pose_margin_mm=round(P.distance(post_m), 2) if not inside_m else -round(post_m.boundary.distance(P), 2),
                 in_the_way=way, cam_reaches_post_at_pin_x=[round(min(camhit), 2), round(max(camhit), 2)] if camhit else None,
                 at_the_anchor=describe(case, P, P),
                 nearest_edge_no_margin=describe(case, q_edge, P),
                 recommended_nearest=rec, recommended_nearest_flange_clear_of_limbs=rout,
                 pose_margin_mm=M_POSE,
                 cable=r, cable_clean=bool(clean(r)))
        out.append(e)
        print(case, p, label[:14], '| inside', inside, e['distance_to_envelope_mm'], '| with margin', inside_m, e['distance_to_envelope_with_pose_margin_mm'], '| way', way, camhit[:1], camhit[-1:])
        for k in ('at_the_anchor', 'nearest_edge_no_margin', 'recommended_nearest', 'recommended_nearest_flange_clear_of_limbs'):
            v = e[k]
            print('    %-42s' % k, v['point'], 'moved', v['moved_from_anchor_mm'], 'flange gap', v['flange_gap_mm'], 'cable clean', v.get('cable_clean'), 'limb', v['post_centre_to_limb_footprint_mm'],
                  'between limbs' if v['post_must_sit_between_the_limbs'] else 'clear of limbs',
                  '| cable:', json.dumps({kk: vv for kk, vv in v['cable'].items() if kk != 'n_states'})[:420] if v.get('cable') else '-')
    json.dump(out, open('anchors2.json', 'w'), indent=1)
