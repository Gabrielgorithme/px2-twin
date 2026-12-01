"""The cocking mechanism (lever, midarm, carriage, pin sliders, closer bushings) at full draw and on its way there.
Source: CAD-02's snapshot data/cad_snapshots/2026-12-01_asbuilt.json
  full_draw_pose.transforms  31 components placed at crank angle 133.6 deg. Derived from CAD geometry, not a SolidWorks solve.
  pin_paths                  front pin: straight at z 17.0 from x -163.52 to -15.21, then an R 17 arc down to the stow point;
                             rear pin: straight at z 6.0.
The Load configuration of the pack has these parts stowed. Only two poses exist. Between them, the hardware carried by the
front pin (dowel, spacer, 2x2 oblong sliders: the only mechanism parts that stand outboard of the body plates at cable
height) is swept along the straight part of its path, plus the top of the arc."""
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
DX_STRAIGHT = _st['x_to'] - X_FD                                       # to the forward end of the straight part
Z_PIN = _st['z']
def placed(name, pose='full_draw'):
    tri = stl(T['components'][name]['mesh'])
    if pose == 'full_draw':
        R = np.array(FD['transforms'][name]['R_rowvec']).reshape(3, 3); t = np.array(FD['transforms'][name]['T_mm'])
        return tri @ R + t
    return world(name, 'Load')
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
def slices(zs):
    """{label: {z: polygon}} for the mechanism at full draw and for the front-pin hardware along its travel, at the given z levels."""
    out = {}
    for n in NAMES:
        tri = placed(n); a, b = tri[:, :, 2].min(), tri[:, :, 2].max()
        half = (b - a) / 2
        for z in zs:
            z = float(z)
            if a <= z <= b:
                g = section(tri, z).buffer(0)
                if g.is_empty: continue
                out.setdefault(n + ' at full draw (CAD-02 placement)', {})[z] = g
                if n in FRONT_PIN:
                    dx = travel_dx(z, half)
                    if dx: out.setdefault(n + ' along the front-pin travel (CAD-02 pin path)', {})[z] = _hull_sweep(g, dx)
    return out
def outboard_summary():
    """y reach, z band and x travel of the pin hardware outboard of the body plates (|y| > 12.5)."""
    res = {}
    for label, names, x_stow in (('front_pin', FRONT_PIN, None), ('rear_pin', REAR_PIN, None)):
        fd = np.vstack([placed(n).reshape(-1, 3) for n in names]); st = np.vstack([placed(n, 'stow').reshape(-1, 3) for n in names])
        res[label] = dict(parts=[n.split('/')[-1] for n in names],
                          y_reach=[round(float(fd[:, 1].min()), 2), round(float(fd[:, 1].max()), 2)],
                          beyond_the_plate_face_mm=dict(plus_y=round(float(fd[:, 1].max()) - 12.5, 2), minus_y=round(-12.5 - float(fd[:, 1].min()), 2)),
                          z_at_full_draw=[round(float(fd[:, 2].min()), 2), round(float(fd[:, 2].max()), 2)],
                          x_at_full_draw=[round(float(fd[:, 0].min()), 2), round(float(fd[:, 0].max()), 2)],
                          x_at_stow=[round(float(st[:, 0].min()), 2), round(float(st[:, 0].max()), 2)], z_at_stow=[round(float(st[:, 2].min()), 2), round(float(st[:, 2].max()), 2)])
    res['front_pin']['path'] = 'straight at z %.1f from x %.2f (full draw %.2f) to %.2f, then R %.1f arc down to the stow point' % (Z_PIN, _st['x_from'], X_FD, _st['x_to'], _arc['r'])
    res['rear_pin']['path'] = 'straight at z %.1f' % PINS['rear']['z']
    return res
