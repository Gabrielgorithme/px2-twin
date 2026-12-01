"""What today's cable passes on its way from the cam to the CableKnob, in the CAD Load and Preload poses.
True 3D distances from the cable axis to the pack meshes (no z grid): gap = distance to the axis - cable radius.
The cable is the straight leg from the tangent point on the cam's secondary track (z of the track) toward the knob axis,
ending where it enters the knob (flange radius 7.5 from the axis) at the groove height. The CAD draws it the same way.
Output: passes.json."""
import json, re, numpy as np
from load import *
from envelope import Z_GROOVE, Z_TRACK_L, Z_TRACK_P, R_CAB
from anchors import cable
REACH = 9.0          # parts whose surface is within this of the cable surface are listed
R_FLANGE = 7.5
def closest(P, tr):
    """closest point of a triangle set tr (n,3,3) to each point of P (m,3): distance (m,), point (m,3). Ericson, Real-Time Collision Detection 5.1.5."""
    a, b, c = tr[:, 0], tr[:, 1], tr[:, 2]; ab = b - a; ac = c - a
    D = np.full(len(P), np.inf); Q = np.zeros((len(P), 3))
    for i, p in enumerate(P):
        ap = p - a; d1 = (ab * ap).sum(1); d2 = (ac * ap).sum(1)
        bp = p - b; d3 = (ab * bp).sum(1); d4 = (ac * bp).sum(1)
        cp = p - c; d5 = (ab * cp).sum(1); d6 = (ac * cp).sum(1)
        va = d3 * d6 - d5 * d4; vb = d5 * d2 - d1 * d6; vc = d1 * d4 - d3 * d2
        den = va + vb + vc; den = np.where(np.abs(den) < 1e-30, 1e-30, den)
        q = a + ab * (vb / den)[:, None] + ac * (vc / den)[:, None]                      # face region
        def div(n, d): return n / np.where(d == 0, 1, d)
        m = (va <= 0) & (d4 - d3 >= 0) & (d5 - d6 >= 0); q[m] = (b + (c - b) * div(d4 - d3, (d4 - d3) + (d5 - d6))[:, None])[m]   # edge bc
        m = (vb <= 0) & (d2 >= 0) & (d6 <= 0); q[m] = (a + ac * div(d2, d2 - d6)[:, None])[m]                                    # edge ac
        m = (vc <= 0) & (d1 >= 0) & (d3 <= 0); q[m] = (a + ab * div(d1, d1 - d3)[:, None])[m]                                    # edge ab
        m = (d6 >= 0) & (d5 <= d6); q[m] = c[m]                                                                                 # vertex c
        m = (d3 >= 0) & (d4 <= d3); q[m] = b[m]                                                                                 # vertex b
        m = (d1 <= 0) & (d2 <= 0); q[m] = a[m]                                                                                  # vertex a
        d = np.linalg.norm(q - p, axis=1); j = int(d.argmin()); D[i] = d[j]; Q[i] = q[j]
    return D, Q
if __name__ == '__main__':
    poses = {'Load': ((-69.259, 47.317), 79.92116831202642, Z_TRACK_L), 'Preload': ((-68.255, 115.513), -132.07887386294456, Z_TRACK_P)}
    knob = np.array([-188.187, 27.677])
    out = {}
    for cfg, (ax, phi, zt) in poses.items():
        t = np.array(cable(ax, phi, knob)); d = knob - t; Lt = float(np.linalg.norm(d)); Ls = Lt - R_FLANGE
        p0 = np.array([t[0], t[1], zt]); e2 = t + d * Ls / Lt; p1 = np.array([e2[0], e2[1], Z_GROOVE])
        n = int(Ls / 0.1) + 1; P = p0 + (p1 - p0) * np.linspace(0, 1, n)[:, None]
        lo = np.minimum(p0, p1) - (REACH + R_CAB); hi = np.maximum(p0, p1) + (REACH + R_CAB)
        rows = {}
        for name in parts(cfg):
            if re.search(r'SecondaryString|CableKnob|M6x16 Countersunk', name): continue      # the cable itself, its knob and the knob screw
            tr = world(name, cfg); m = ((tr.max(1) >= lo) & (tr.min(1) <= hi)).all(1)
            if not m.any(): continue
            D, Q = closest(P, tr[m]); j = int(D.argmin())
            if D[j] - R_CAB > REACH: continue
            dz = Q[j][2] - P[j][2]; dxy = float(np.hypot(*(Q[j][:2] - P[j][:2])))
            side = 'beside' if abs(dz) < dxy else ('below' if dz < 0 else 'above')
            rows[name.split('/')[-1]] = dict(gap_mm=round(float(D[j] - R_CAB), 2), side=side, cable_axis_point=[round(float(v), 2) for v in P[j]],
                                             nearest_point_on_part=[round(float(v), 2) for v in Q[j]], distance_from_cam_tangent_mm=round(j * Ls / (n - 1), 1))
        rows = dict(sorted(rows.items(), key=lambda kv: kv[1]['gap_mm']))
        out[cfg] = dict(tangent_on_cam=[round(float(t[0]), 2), round(float(t[1]), 2)], z_at_cam=zt, enters_knob_at=[round(float(e2[0]), 2), round(float(e2[1]), 2)], z_at_knob=Z_GROOVE,
                        straight_length_mm=round(Ls, 2), cable_radius=R_CAB, method='3D point-to-triangle distance from the axis sampled every 0.1 mm, less the cable radius; the cam itself is listed (the cable leaves its groove there)',
                        parts_within_9_mm=rows)
        print(cfg, out[cfg]['tangent_on_cam'], out[cfg]['enters_knob_at'], round(Ls, 2))
        for k, v in rows.items(): print('   %-28s gap %5.2f %-6s at axis %s  part %s' % (k, v['gap_mm'], v['side'], v['cable_axis_point'], v['nearest_point_on_part']))
    json.dump(out, open('passes.json', 'w'), indent=1)
