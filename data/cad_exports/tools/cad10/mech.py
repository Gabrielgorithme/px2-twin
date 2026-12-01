"""The cocking mechanism (lever, midarm, carriage, pin sliders, closer bushings) at full draw, at the rear stop and on its way there.
Source: CAD-02's snapshot data/cad_snapshots/2026-12-01_asbuilt.json
  full_draw_pose.transforms  31 components placed at crank angle 133.6 deg. Derived from CAD geometry, not a SolidWorks solve.
  pin_paths                  front pin: straight at z 17.0 from x -163.52 to -15.21, then an R 17 arc down to the stow point;
                             rear pin: straight at z 6.0 from x -183.52 (the rear stop).
  linkage                    lever pivot.
The Load configuration of the pack has these parts stowed.
Full draw is not the rearmost pose. On every cocking stroke the carriage goes on to the REAR STOP (HANDOFF "Cocking cycle" step 4,
step 8 and the pin table: rear pin x -183.52), 2.7253 mm behind full draw (-180.7944). Both pins are on their straight slots there,
so the carriage, its pin sliders and the closer bushings translate by that amount; the lever turns about its pivot and the midarm
follows its two pins (closure with the crank and midarm lengths of the full-draw placement). Audit CAD-10.2 finding 1.
Keep-out: every carriage-borne part is swept from full draw to the rear stop; the hardware carried by the front pin (dowel, spacer,
2x2 oblong sliders: the only mechanism parts that stand outboard of the body plates at cable height) is swept from the rear stop
along the whole straight part of its path, plus the top of the arc; the lever and midarm are kept out in both poses."""
import json, os, numpy as np
from load import *
from shapely.geometry import MultiPolygon
from shapely.ops import unary_union
from shapely import affinity
SNAP = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', '..', 'cad_snapshots', '2026-12-01_asbuilt.json')
_A = json.load(open(SNAP, encoding='utf-8'))
FD = _A['full_draw_pose']; PINS = _A['pin_paths']
NAMES = list(FD['transforms'])
FRONT_PIN = ['A. Slider-1/3x33 Dowel-1', 'A. Slider-1/M3 4mm Thick Spacer-1', 'A. Slider-1/2x2 Oblong Slider-1', 'A. Slider-1/2x2 Oblong Slider-3']
REAR_PIN = ['A. Slider-1/3x33 Dowel-2', 'A. Slider-1/M3 4mm Thick Spacer-2', 'A. Slider-1/2x2 Oblong Slider-2', 'A. Slider-1/2x2 Oblong Slider-4']
assert all(n in FD['transforms'] for n in FRONT_PIN + REAR_PIN)
_st = PINS['front']['straight']; _arc = PINS['front']['arc']
X_FD = FD['pins_B']['front_pin'][0]                                   # front pin at full draw
X_RS = _st['x_from']                                                  # front pin at the rear stop (rear end of the straight slot)
DX_REAR = PINS['rear']['x_from'] - FD['pins_B']['rear_pin'][0]        # full draw -> rear stop, about -2.7253
assert abs((X_RS - X_FD) - DX_REAR) < 1e-6 and -5 < DX_REAR < 0       # both pins reach their slot ends together
DX_STRAIGHT = _st['x_to'] - X_RS                                       # from the rear stop to the forward end of the straight part
Z_PIN = _st['z']
CARRIAGE_GROUPS = ('carriage', 'front_pin_sliders', 'rear_pin_sliders', 'closer_bushings')
assert {v['group'] for v in FD['transforms'].values()} == set(CARRIAGE_GROUPS) | {'lever', 'midarm'}
# lever and midarm at the rear stop, in the (x, z) plane
_PIV = np.array(_A['linkage']['lever_pivot_B']['value'], float)
_CR_FD = np.array(FD['pins_B']['crank_pin'], float); _RP_FD = np.array(FD['pins_B']['rear_pin'], float)
_RP_RS = _RP_FD + [DX_REAR, 0.0]
def _closure():
    R = np.linalg.norm(_CR_FD - _PIV); L = np.linalg.norm(_CR_FD - _RP_FD)      # as placed by CAD-02 (86.4 and 125.4)
    d = _RP_RS - _PIV; D = np.linalg.norm(d); a = (R * R - L * L + D * D) / (2 * D); h = np.sqrt(R * R - a * a)
    u = d / D; n = np.array([-u[1], u[0]])
    cands = [_PIV + a * u + s * h * n for s in (1, -1)]
    return min(cands, key=lambda c: np.linalg.norm(c - _CR_FD)), R, L           # the branch of the full-draw pose (crank pin below the body)
_CR_RS, CRANK_R, MIDARM_L = _closure()
def _ang(v): return float(np.degrees(np.arctan2(-v[1], v[0])))                 # CAD-02's alpha: from +x, positive with the crank pin going down
ALPHA_FD = _ang(_CR_FD - _PIV); ALPHA_RS = _ang(_CR_RS - _PIV)
def _move2(tri, a0, b0, a1, b1):
    """rigid motion in the (x, z) plane that takes the points a0, b0 to a1, b1 (y unchanged)."""
    th = np.arctan2(*(b1 - a1)[::-1]) - np.arctan2(*(b0 - a0)[::-1]); c, s_ = np.cos(th), np.sin(th)
    out = tri.copy(); x = tri[..., 0] - a0[0]; z = tri[..., 2] - a0[1]
    out[..., 0] = a1[0] + c * x - s_ * z; out[..., 2] = a1[1] + s_ * x + c * z
    return out
POSES = ('full_draw', 'rear_stop', 'stow')
def placed(name, pose='full_draw'):
    tri = stl(T['components'][name]['mesh'])
    if pose == 'stow': return world(name, 'Load')
    assert pose in ('full_draw', 'rear_stop'), pose
    R = np.array(FD['transforms'][name]['R_rowvec']).reshape(3, 3); t = np.array(FD['transforms'][name]['T_mm'])
    fd = tri @ R + t
    if pose == 'full_draw': return fd
    grp = FD['transforms'][name]['group']
    if grp in CARRIAGE_GROUPS: return fd + np.array([DX_REAR, 0.0, 0.0])
    if grp == 'lever': return _move2(fd, _PIV, _CR_FD, _PIV, _CR_RS)
    return _move2(fd, _CR_FD, _RP_FD, _CR_RS, _RP_RS)                           # midarm
def travel_dx(z, half_height):
    """x travel over which front-pin hardware of the given half height still reaches level z: the straight part, plus the arc while the pin is high enough."""
    need = z - half_height                      # pin centre z needed to reach z
    if need > Z_PIN: return None
    dz = need - _arc['c'][1]
    extra = float(np.sqrt(max(_arc['r'] ** 2 - dz ** 2, 0.0))) if abs(dz) <= _arc['r'] else 0.0
    return DX_STRAIGHT + extra
def _hull_sweep(g, dx):
    parts_ = list(g.geoms) if hasattr(g, 'geoms') else [g]
    return unary_union([p.union(affinity.translate(p, dx, 0)).convex_hull for p in parts_ if not p.is_empty])
LABEL_POSES = ' at full draw and to the rear stop (CAD-02 placement)'
LABEL_TRAVEL = ' along the front-pin travel from the rear stop (CAD-02 pin path)'
def slices(zs):
    """{label: {z: polygon}} for the mechanism from full draw to the rear stop and for the front-pin hardware along its travel, at the given z levels."""
    out = {}
    for n in NAMES:
        fd = placed(n); rs = placed(n, 'rear_stop'); carr = FD['transforms'][n]['group'] in CARRIAGE_GROUPS
        a, b = min(fd[:, :, 2].min(), rs[:, :, 2].min()), max(fd[:, :, 2].max(), rs[:, :, 2].max())
        half = (fd[:, :, 2].max() - fd[:, :, 2].min()) / 2
        for z in zs:
            z = float(z)
            if not a <= z <= b: continue
            g = section(fd, z).buffer(0) if fd[:, :, 2].min() <= z <= fd[:, :, 2].max() else None
            if carr:
                if g is None or g.is_empty: continue
                out.setdefault(n + LABEL_POSES, {})[z] = _hull_sweep(g, DX_REAR)          # pure translation between the two poses
                if n in FRONT_PIN:
                    dx = travel_dx(z, half)
                    if dx: out.setdefault(n + LABEL_TRAVEL, {})[z] = _hull_sweep(affinity.translate(g, DX_REAR, 0), dx)
            else:                                                                        # lever, midarm: the two poses (they turn between them)
                g2 = section(rs, z).buffer(0) if rs[:, :, 2].min() <= z <= rs[:, :, 2].max() else None
                u = unary_union([x for x in (g, g2) if x is not None and not x.is_empty])
                if not u.is_empty: out.setdefault(n + LABEL_POSES, {})[z] = u
    return out
def rear_stop_summary():
    """the rear-stop pose as placed here, with the checks on it."""
    reach = {}
    for grp in ('lever', 'midarm'):
        for p in ('full_draw', 'rear_stop'):
            v = np.vstack([placed(n, p).reshape(-1, 3) for n in NAMES if FD['transforms'][n]['group'] == grp])
            reach.setdefault(grp, {})[p] = dict(z_max=round(float(v[:, 2].max()), 2), y=[round(float(v[:, 1].min()), 2), round(float(v[:, 1].max()), 2)])
    return dict(definition='rear pin at the rear end of its slot, x %.4f (pin_paths.rear.x_from; HANDOFF: rear stop -183.52), %.4f mm behind full draw (%.4f)' % (PINS['rear']['x_from'], -DX_REAR, FD['pins_B']['rear_pin'][0]),
                method="derived from CAD geometry on top of CAD-02's full-draw placement, NOT a SolidWorks solve: carriage, pin sliders and closer bushings translated by %.4f mm in x (both pins on their straight slots); lever turned about its pivot and midarm placed on its two pins by closure with the crank and midarm lengths of that placement" % DX_REAR,
                pins_B=dict(crank_pin=[round(float(c), 4) for c in _CR_RS], rear_pin=[round(float(c), 4) for c in _RP_RS], front_pin=[round(X_RS, 4), Z_PIN]),
                crank_angle_deg=dict(full_draw=round(ALPHA_FD, 2), rear_stop=round(ALPHA_RS, 2), handoff='lever opens to about 140 (HANDOFF pin table); CAD-02 full draw 133.6'),
                closure_lengths_mm=dict(crank_R=round(float(CRANK_R), 4), midarm_L=round(float(MIDARM_L), 4), cad02_linkage=[_A['linkage']['crank_R_mm']['value'], _A['linkage']['midarm_L_mm']['value']]),
                lever_and_midarm_reach=reach,
                provenance='derived from CAD geometry (no SolidWorks solve)')
def outboard_summary():
    """y reach, z band and x travel of the pin hardware outboard of the body plates (|y| > 12.5)."""
    res = {}
    for label, names in (('front_pin', FRONT_PIN), ('rear_pin', REAR_PIN)):
        fd = np.vstack([placed(n).reshape(-1, 3) for n in names]); st = np.vstack([placed(n, 'stow').reshape(-1, 3) for n in names])
        rs = np.vstack([placed(n, 'rear_stop').reshape(-1, 3) for n in names])
        res[label] = dict(parts=[n.split('/')[-1] for n in names],
                          y_reach=[round(float(fd[:, 1].min()), 2), round(float(fd[:, 1].max()), 2)],
                          beyond_the_plate_face_mm=dict(plus_y=round(float(fd[:, 1].max()) - 12.5, 2), minus_y=round(-12.5 - float(fd[:, 1].min()), 2)),
                          z_at_full_draw=[round(float(fd[:, 2].min()), 2), round(float(fd[:, 2].max()), 2)],
                          x_at_full_draw=[round(float(fd[:, 0].min()), 2), round(float(fd[:, 0].max()), 2)],
                          x_at_rear_stop=[round(float(rs[:, 0].min()), 2), round(float(rs[:, 0].max()), 2)],
                          x_at_stow=[round(float(st[:, 0].min()), 2), round(float(st[:, 0].max()), 2)], z_at_stow=[round(float(st[:, 2].min()), 2), round(float(st[:, 2].max()), 2)])
    res['front_pin']['path'] = 'straight at z %.1f from x %.2f (rear stop; full draw %.2f) to %.2f, then R %.1f arc down to the stow point' % (Z_PIN, _st['x_from'], X_FD, _st['x_to'], _arc['r'])
    res['rear_pin']['path'] = 'straight at z %.1f from x %.2f (rear stop; full draw %.2f)' % (PINS['rear']['z'], PINS['rear']['x_from'], FD['pins_B']['rear_pin'][0])
    return res
if __name__ == '__main__':
    print(json.dumps(rear_stop_summary(), indent=1)); print(json.dumps(outboard_summary(), indent=1))
