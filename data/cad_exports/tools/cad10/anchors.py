import json, math, os, pickle, numpy as np, re, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "..", ".."))
from load import *
from envelope import *
from main import free_post, moving_band, WIN, CADMOV, SW
from shapely.geometry import LineString, Point, Polygon, box
from shapely.ops import unary_union, nearest_points
from px2_twin.sims.draw_force.sim import _secondary_wrap, _build_cam_polylines
from px2_twin.core.cad_import import load_snapshot
cad = load_snapshot()
(p1, s1, tau1), (p2, s2, tau2) = _build_cam_polylines(cad.cam, step=0.025)
PER = {n: d for n, d in per.items() if not KNOB.search(n)}
Z_PRIM_BOT = 23.89; Z_LIMB_LO_TOP = 16.80; Z_LIMB_HI_BOT = 30.00
BOLT_STRIP = box(-185.14, -3.4, 20, 3.4)        # BoltGuide width |y|<=3.4, string at nut x -185.14 forward (CAD)
def cable(axle, phi, post):
    w = _secondary_wrap(p2, s2, tau2, np.array(post, float), np.array(axle, float), phi)
    return w['t']
def check(case, post, zpost=Z_GROOVE, every=1, use_sim_tangent=True):
    v = S[case]; sts = [v['brace']] + v['points']
    post = np.array(post, float); postm = post * [1, -1]
    hits = {}; res = dict(static={}, other_cable=None, primary=None, limbs=None, bolt=None, other_side_moving=None, own_tip_clamps=None)
    other_mov = unary_union([mirror(SW[case]['cam']), mirror(SW[case]['tipb'])])
    worst_prim = None; worst_limb = None; cross_cable = []; bolt = []; om = []; own_clamp = None
    for k, s in enumerate(sts):
        if k % every and k != len(sts) - 1: continue
        t = np.array(s['st']) if use_sim_tangent else cable(s['axle'], s['phi'], post)
        if t is None:
            res.setdefault('no_tangent_states', 0); res['no_tangent_states'] += 1; continue
        L = LineString([tuple(t), tuple(post)])
        Lm = LineString([(t[0], -t[1]), tuple(postm)])
        zt = Z_TRACK_L
        # static, per slice
        for z, g in STAT.items():
            if z < 18.2: pass
            # sub-segment whose cable cross-section reaches slice z: |zc - z| <= R_CAB
            a = (z - R_CAB - zt) / (zpost - zt); b = (z + R_CAB - zt) / (zpost - zt)
            lo, hi = max(0, min(a, b)), min(1, max(a, b))
            if lo >= hi: continue
            P0 = t + (post - t) * lo; P1 = t + (post - t) * hi
            seg = LineString([tuple(P0), tuple(P1)]).buffer(R_CAB)
            for n, d in PER.items():
                if z in d and seg.intersects(d[z]):
                    ar = seg.intersection(d[z]).area
                    if ar > 1e-3:
                        h = res['static'].setdefault(n, dict(n_states=0, max_area_mm2=0, z=[99, -99], x=[999, -999]))
                        h['n_states'] += 1; h['max_area_mm2'] = max(h['max_area_mm2'], round(ar, 2))
                        h['z'] = [min(h['z'][0], z), max(h['z'][1], z)]
                        c = seg.intersection(d[z]).centroid; h['x'] = [min(h['x'][0], round(c.x, 1)), max(h['x'][1], round(c.x, 1))]
        # other cable (mirror), same z band
        if L.buffer(R_CAB).intersects(Lm.buffer(R_CAB)):
            cross_cable.append(round(s.get('pin_x', s.get('x')), 2))
        # primary strings (own and mirror side): segment hooks->tangent
        pin = s.get('pin_x', s.get('x'))
        for sg in (1, -1):
            pr = LineString([(pin, 5.352 * sg), (s['pt'][0], s['pt'][1] * sg)])
            if L.buffer(R_CAB).intersects(pr.buffer(1.5)):
                ip = L.intersection(pr)
                if ip.is_empty: ip = nearest_points(L, pr)[0]
                f = Point(tuple(t)).distance(ip) / max(L.length, 1e-9)
                zc = zt + (zpost - zt) * f
                gap = Z_PRIM_BOT - (zc + R_CAB)
                if worst_prim is None or gap < worst_prim['z_gap_mm']:
                    worst_prim = dict(z_gap_mm=round(gap, 2), at_pin_x=round(pin, 2), side='own' if sg == 1 else 'other', xy=[round(ip.x, 1), round(ip.y, 1)])
        # own limb (between the pair?): XY crossing of the limb sweep
        Lb = np.array(s['limb'])
        tt = math.radians(s['tip'])
        limb = LineString(np.vstack([Lb, Lb[-1] + 45.0 * np.array([math.cos(tt), math.sin(tt)])])).buffer(2.5)
        ix = L.buffer(R_CAB).intersection(limb)
        if not ix.is_empty:
            # z of the cable axis over the part of its length that is above/below the limb in XY
            ff = [np.dot(np.array(c) - t, post - t) / max(np.dot(post - t, post - t), 1e-9) for g in (ix.geoms if hasattr(ix, 'geoms') else [ix]) for c in g.exterior.coords]
            zz = [zt + (zpost - zt) * min(1, max(0, f)) for f in ff]
            lo = round(min(zz) - R_CAB - Z_LIMB_LO_TOP, 2); up = round(Z_LIMB_HI_BOT - max(zz) - R_CAB, 2)
            if worst_limb is None: worst_limb = dict(z_gap_lower_mm=lo, z_gap_upper_mm=up, n_states=0)
            worst_limb['z_gap_lower_mm'] = min(worst_limb['z_gap_lower_mm'], lo); worst_limb['z_gap_upper_mm'] = min(worst_limb['z_gap_upper_mm'], up); worst_limb['n_states'] += 1
        # own tip clamp stack at cable height (LimbClamp / ExtLimbClamp / 6X25 at z 18.2..23), posed at this state
        dc = L.distance(pose(TIP_BAND, s['axle'], s['tip'], ref_ang=TIP_REF)) - R_CAB
        if own_clamp is None or dc < own_clamp['min_gap_xy_mm']: own_clamp = dict(min_gap_xy_mm=round(dc, 2), at_pin_x=round(pin, 2))
        if L.buffer(R_CAB).intersects(BOLT_STRIP): bolt.append(round(pin, 2))
        if L.buffer(R_CAB).intersects(other_mov): om.append(round(pin, 2))
    res['other_cable'] = dict(crosses=bool(cross_cable), n_states=len(cross_cable), pin_x_range=[min(cross_cable), max(cross_cable)] if cross_cable else None, z_gap_mm=-3.0 if cross_cable else None)
    res['primary'] = worst_prim
    res['limbs'] = worst_limb
    res['bolt'] = dict(crosses=bool(bolt), n_states=len(bolt))
    res['other_side_moving'] = dict(crosses=bool(om), n_states=len(om))
    res['own_tip_clamps'] = own_clamp
    res['n_states'] = len(sts)
    return res
if __name__ == '__main__':
    out = {}
    for case, post in [('cad', (-188.187, 27.677)), ('today', (-188.187, 27.677)), ('maxenergy_-165_-15', (-165, -15)), ('maxfill_-115_45', (-115, 45)), ('hand_-95_75', (-95, 75)), ('whatif12_-95_60', (-95, 60))]:
        r = check(case, post)
        out[case] = r
        print(case, json.dumps(r)[:1500])
    json.dump(out, open('anchors_check.json', 'w'), indent=1)
