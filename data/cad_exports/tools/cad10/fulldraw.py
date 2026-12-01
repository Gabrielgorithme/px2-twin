"""The cocking mechanism at full draw and at the rear stop against the cable and the candidate posts.
The envelope already keeps the mechanism out (analyse.py adds it through mech.py). This script reports the numbers.
The Load configuration has the string at the nut but the lever, midarm and carriage stowed. CAD-02's snapshot
(data/cad_snapshots/2026-12-01_asbuilt.json, key full_draw_pose) places those 31 components at full draw (crank angle 133.6 deg).
That placement is derived from CAD geometry; it is not a SolidWorks solve.
The rear stop (rear pin x -183.52, 2.73 mm behind full draw, reached on every cocking stroke) is placed from it in mech.py.
Here the pack meshes are put in the three poses (stowed, full draw, rear stop) and compared with
  - today's cable (CAD Load pose), in 3D;
  - today's knob hardware, mesh to mesh;
  - a post (R 7.5) at each candidate point, in two z bands: the knob itself (18.0..22.0) and the knob with today's screw stack under it (6.4..22.0).
Output: fulldraw.json. Run after anchors2.py, search165.py and roomy165.py."""
import json, os, re, numpy as np
from load import *
from envelope import Z_GROOVE, Z_TRACK_L, R_CAB, Z_BAND_LO
from anchors import cable, check
from passes import closest
from shapely.geometry import Point
from shapely.ops import unary_union
from mech import FD, placed as _placed, outboard_summary, rear_stop_summary
R_FLANGE = 7.5
BANDS = {'knob_z18.0_22.0': (18.0, 22.0), 'knob_and_screw_stack_z6.4_22.0': (6.4, 22.0)}
def placed(name, pose):
    return _placed(name, {'stow_Load': 'stow', 'full_draw': 'full_draw', 'rear_stop': 'rear_stop'}[pose])
def footprint(tri, zlo, zhi, step=0.25):
    """XY footprint of the part within the z band, both ends of the band included (audit CAD-10.2 finding 2: a leaning part is
    nearest at the top of the band). A level on one of the part's own end faces is taken 1e-4 inside it."""
    a, b = tri[:, :, 2].min(), tri[:, :, 2].max()
    lo, hi = max(a + 1e-4, zlo), min(b - 1e-4, zhi)
    if hi < lo: return None
    zs = sorted(set([float(z) for z in np.arange(lo, hi, step)] + [float(hi)]))
    return unary_union([section(tri, z).buffer(0) for z in zs])
if __name__ == '__main__':
    names = list(FD['transforms'])
    out = dict(source='data/cad_snapshots/2026-12-01_asbuilt.json full_draw_pose (CAD-02): ' + FD['provenance'], definition=FD['definition'],
               limits='two poses (full draw, rear stop) and the front-pin travel; not a SolidWorks solve; no interference check exists at full draw or at the rear stop (CAD-02 report). The closer-bushing orientation at full draw is unresolved there.',
               rear_stop=rear_stop_summary(),
               components=len(names), groups=sorted({v['group'] for v in FD['transforms'].values()}))
    M = {p: {n: placed(n, p) for n in names} for p in ('stow_Load', 'full_draw', 'rear_stop')}
    # 1. extents
    ext = {}
    for p in M:
        allv = np.vstack([m.reshape(-1, 3) for m in M[p].values()])
        ext[p] = dict(x=[round(float(allv[:, 0].min()), 2), round(float(allv[:, 0].max()), 2)], y=[round(float(allv[:, 1].min()), 2), round(float(allv[:, 1].max()), 2)],
                      z=[round(float(allv[:, 2].min()), 2), round(float(allv[:, 2].max()), 2)],
                      parts_reaching_above_z18=sorted({n.split('/')[-1] + ' (z max %.2f)' % m[:, :, 2].max() for n, m in M[p].items() if m[:, :, 2].max() > 18.0}))
    out['mechanism_extents_B'] = ext
    out['pin_hardware_outboard_of_the_body_plates'] = outboard_summary()
    print(json.dumps(out['pin_hardware_outboard_of_the_body_plates'], indent=1))
    # 2. today's cable (Load) against the mechanism in both poses
    ax, phi = (-69.259, 47.317), 79.92116831202642
    cab = {}
    for side, sg in (('+Y', 1), ('-Y', -1)):
        knob = np.array([-188.187, 27.677]); t = np.array(cable(ax, phi, knob)); d = knob - t; Lt = float(np.linalg.norm(d)); Ls = Lt - R_FLANGE
        p0 = np.array([t[0], sg * t[1], Z_TRACK_L]); e2 = t + d * Ls / Lt; p1 = np.array([e2[0], sg * e2[1], Z_GROOVE])
        P = p0 + (p1 - p0) * np.linspace(0, 1, int(Ls / 0.25) + 1)[:, None]
        cab[side] = {}
        for p in M:
            best = None
            for n, tri in M[p].items():
                D, Q = closest(P, tri); j = int(D.argmin())
                if best is None or D[j] - R_CAB < best['gap_mm']:
                    best = dict(gap_mm=round(float(D[j] - R_CAB), 2), part=n.split('/')[-1], cable_axis_point=[round(float(v), 2) for v in P[j]], point_on_part=[round(float(v), 2) for v in Q[j]])
            cab[side][p] = best
    out['todays_cable_nearest_mechanism_part'] = dict(note='the -Y cable is the +Y one mirrored (the 0.1 mm knob offset is not in it)', **cab)
    # 2b. today's knob hardware (knob, screw, washer, nut; both sides) against the mechanism, mesh to mesh
    def mesh_gap(A, B):
        lo = np.minimum(A.reshape(-1, 3).min(0), B.reshape(-1, 3).min(0)); best = (np.inf, None)
        if (A.reshape(-1, 3).min(0) - B.reshape(-1, 3).max(0)).max() > 15 or (B.reshape(-1, 3).min(0) - A.reshape(-1, 3).max(0)).max() > 15: return None
        for X, Y in ((A, B), (B, A)):
            pts = np.unique(np.vstack([X.reshape(-1, 3), X.mean(1)]).round(4), axis=0)
            D, Q = closest(pts, Y); j = int(D.argmin())
            if D[j] < best[0]: best = (float(D[j]), [round(float(v), 2) for v in Q[j]])
        return best
    hw = {}
    for h in ('CableKnob-1', 'M6x16 Countersunk-1', 'M6 Washer-1', 'M6 Nut-1', 'CableKnob-2', 'M6x16 Countersunk-2', 'M6 Washer-2', 'M6 Nut-2'):
        H = world('A. Handles-1/' + h, 'Load'); hw[h] = {}
        for p in M:
            best = None
            for n, tri in M[p].items():
                g = mesh_gap(H, tri)
                if g and (best is None or g[0] < best['gap_mm']): best = dict(gap_mm=round(g[0], 2), part=n.split('/')[-1], near_B=g[1])
            hw[h][p] = best or 'nothing within 15 mm'
    out['todays_knob_hardware_nearest_mechanism_part'] = dict(method='3D distance between the pack meshes (vertices and facet centres of each against the facets of the other)', **hw)
    for h, v in hw.items(): print('%-22s' % h, v)
    # 3. posts
    a2 = json.load(open('anchors2.json')); s165 = json.load(open('search165.json')); ks = json.load(open('knobslot.json'))
    cands = {"today's knob": ks['+Y']['axis_B'], 'slot rear end': ks['+Y']['slot']['screw_axis_locus_B'][1], 'nearest clean to B(-165,-15)': s165['point'], 'roomy pair for B(-165,-15) (roomy165.py)': json.load(open('roomy165.json'))['point']}
    # the same pair moved further rearward: how the gap to the mechanism grows (the search point keeps only the 0.5 mm clearance)
    import pickle
    from shapely import affinity
    _post = pickle.load(open('free.pkl', 'rb'))['post_margin']; _pair = _post.intersection(affinity.scale(_post, 1, -1, origin=(0, 0)))
    _per = pickle.load(open('static_slices.pkl', 'rb'))
    REAR_STEPS = (1.0, 2.0, 3.0, 4.0)
    for dxr in REAR_STEPS:
        q_ = [s165['point'][0] - dxr, s165['point'][1]]
        fits = bool(_pair.contains(Point(q_)))        # takes a post on both sides (free.pkl: CAD and today's sweeps, pose margin included)
        rec = dict(point=q_, takes_a_post_both_sides=fits)
        if fits:
            r_ = check('maxenergy_-165_-15', tuple(q_), every=4, use_sim_tangent=False)
            rec['cable_clean_every_4th_state'] = bool(not r_['static'] and not r_['other_cable']['crosses'] and not r_['bolt']['crosses'] and not r_['other_side_moving']['crosses'] and not r_.get('no_tangent_states'))
            cands['same, %.1f mm further rearward' % dxr] = q_
        else:
            way = {}
            for sg_ in (1, -1):
                disc = Point(q_[0], sg_ * q_[1]).buffer(8.0)
                for n_, d_ in _per.items():
                    if re.search('CableKnob|M6x16 Countersunk', n_): continue
                    gg = [g_ for z_, g_ in d_.items() if z_ >= Z_BAND_LO and disc.intersects(g_)]
                    if gg: way['%s on %s' % (n_.split('/')[-1], '+Y' if sg_ > 0 else '-Y')] = round(min(g_.distance(Point(q_[0], sg_ * q_[1])) for g_ in gg) - R_FLANGE, 2)
            rec['in_the_way_flange_gap_mm'] = way
        out.setdefault('nearest_clean_pair_moved_rearward', {})['%.1f mm' % dxr] = rec
    for e in a2:
        if e['case'].startswith('maxenergy'): continue
        cands['B(%g, %g) anchor' % tuple(e['anchor'])] = e['anchor']
        if e['recommended_nearest']['moved_from_anchor_mm'] > 0:
            cands['B(%g, %g) recommended, on the %s path' % (e['anchor'][0], e['anchor'][1], e['case'])] = e['recommended_nearest']['point']
    F = {p: {b: {n: footprint(tri, *zz) for n, tri in M[p].items()} for b, zz in BANDS.items()} for p in M}
    posts = {}
    for label, q in cands.items():
        posts[label] = dict(point=[round(float(q[0]), 2), round(float(q[1]), 2)])
        for side, sg in (('+Y', 1), ('-Y', -1)):
            # the -Y knob keeps its own position (0.1 mm further out); other points are mirrored
            qq = ks['-Y']['axis_B'] if (label == "today's knob" and sg < 0) else ([ks['-Y']['slot']['screw_axis_locus_B'][1][0], ks['-Y']['slot']['screw_axis_locus_B'][1][1]] if (label == 'slot rear end' and sg < 0) else [q[0], sg * q[1]])
            r = {}
            for p in M:
                r[p] = {}
                for b in BANDS:
                    best = None
                    for n, g in F[p][b].items():
                        if g is None or g.is_empty: continue
                        dd = g.distance(Point(qq)) - R_FLANGE
                        if best is None or dd < best['flange_gap_xy_mm']: best = dict(flange_gap_xy_mm=round(float(dd), 2), part=n.split('/')[-1])
                    r[p][b] = best
            posts[label][side] = dict(point=[round(float(qq[0]), 2), round(float(qq[1]), 2)], **r)
    out['posts_against_the_mechanism'] = dict(rule='XY gap from an R 7.5 flange at the point to the nearest of the 31 mechanism parts, over the stated z band (sections every 0.25 mm, both ends of the band included). Negative: the part is under or over the flange in that band.',
                                              bands={k: list(v) for k, v in BANDS.items()}, posts=posts)
    json.dump(out, open('fulldraw.json', 'w'), indent=1)
    print(json.dumps(ext, indent=1)); print(json.dumps(cab, indent=1))
    for label, v in posts.items():
        for side in ('+Y', '-Y'):
            print('%-55s %s %s' % (label, side, v[side]['point']), ' | '.join('%s %s: %s %s' % (p[:4], b[:9], v[side][p][b]['flange_gap_xy_mm'] if v[side][p][b] else None, v[side][p][b]['part'] if v[side][p][b] else '') for p in M for b in BANDS))
