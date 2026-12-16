"""TOY-STOP, from CAD (data/cad_exports/2026-12-07_p2, Load = stowed pose): which surfaces touch first at the stow stop.

1. Carriage at its stop: x-z sections of every carriage slider / pin / plate against the slot-bearing plates at five y
   levels per part: gap (or section overlap) to each plate. 2. Lever over-rotation with the carriage held: the lever
   group (PlateArm pair, ArmSpacer, dowels, screws) turned about the pivot past the stow angle (tip up) in 0.01 deg
   steps; the first angle with new section overlap against every fixed body, sections every 0.25 mm in y.
Run from the repository root. Writes docs/toy_stop/cad_contacts.json. Section polygons: even-odd of the cut loops."""
import json
import numpy as np
import trimesh
from shapely.geometry import Polygon
from shapely.ops import unary_union
from shapely import affinity

D = 'data/cad_exports/2026-12-07_p2/'
t = json.load(open(D + 'transforms.json'))['components']
groups = json.load(open(D + 'groups.json'))['groups']


def placed(name):
    c = t[name]
    m = trimesh.load(D + c['mesh'], force='mesh')
    R = np.array(c['Load']['R_rowvec']).reshape(3, 3)
    T = np.array(c['Load']['T_mm'])
    m = m.copy()
    m.vertices = m.vertices @ R + T
    return m


def sec(m, y):
    s = m.section(plane_origin=[0, y, 0], plane_normal=[0, 1, 0])
    if s is None:
        return None
    g = None
    loops = [Polygon(e[:, [0, 2]]).buffer(0) for e in s.discrete if len(e) >= 3]
    for p in sorted(loops, key=lambda q: -q.area):
        g = p if g is None else g.symmetric_difference(p)
    return g


out = {"source": D, "pose": "Load (stowed)", "provenance": "from CAD (display meshes)"}
fixed = [n for n in t if t[n].get('mesh') and n.startswith('A. Slider-1/') and
         any(s in n for s in ('MidPlateV2', 'OutPlateV2', 'FrontSpacer', 'IgliCoating'))]
F = {n: placed(n) for n in fixed}
movers = [n for n in t if t[n].get('mesh') and n.startswith('A. Slider-1/') and
          ('Oblong' in n or n.endswith('5x33 Dowel-2') or n.endswith('3x33 Dowel-1'))]
rows = []
for n in movers:
    m = placed(n)
    b = m.bounds
    best = {}
    for y in np.linspace(b[0][1] + 0.05, b[1][1] - 0.05, 5):
        sm = sec(m, y)
        if sm is None or sm.is_empty:
            continue
        for f, P in F.items():
            if P.bounds[0][1] > y or P.bounds[1][1] < y:
                continue
            sp = sec(P, y)
            if sp is None or sp.is_empty:
                continue
            d, ov = sm.distance(sp), sm.intersection(sp)
            key = (d - ov.area)
            if f not in best or key < best[f][0]:
                best[f] = (key, {"part": n, "against": f, "y": float(y), "gap_mm": float(d), "overlap_mm2": float(ov.area),
                                 "at_xz": list(ov.centroid.coords[0]) if ov.area > 0 else None})
    rows += [v[1] for v in best.values() if v[1]["gap_mm"] < 1.0]
out["carriage_at_stop"] = sorted(rows, key=lambda r: r["gap_mm"] - r["overlap_mm2"])

lever = set(groups['lever']['members'])
mid = set(groups['midarm']['members'])
L = {n: placed(n) for n in lever}
lb = np.vstack([m.bounds for m in L.values()])
lo, hi = lb.min(0), lb.max(0)
others = {}
for n, c in t.items():
    if not c.get('mesh') or n in lever or n in mid or c['Load'].get('suppressed') or c['Load'].get('hidden'):
        continue
    m = placed(n)
    b = m.bounds
    if (b[0] > hi + 3).any() or (b[1] < lo - 3).any():
        continue
    others[n] = m
piv = (-229.89, 6.0)
ANG = np.r_[np.arange(0.01, 0.801, 0.01), np.arange(0.85, 3.001, 0.05)]
first = {}
for y in np.arange(lo[1] + 0.13, hi[1], 0.25):
    ls = [sec(m, y) for m in L.values()]
    ls = [g for g in ls if g is not None and not g.is_empty]
    if not ls:
        continue
    lg = unary_union(ls)
    for n, m in others.items():
        if m.bounds[0][1] > y or m.bounds[1][1] < y:
            continue
        og = sec(m, y)
        if og is None or og.is_empty or lg.distance(og) > 30:
            continue
        base = lg.intersection(og).area
        for a in ANG:
            r = affinity.rotate(lg, a, origin=piv)
            if r.intersection(og).area - base > 0.005:
                # the new overlap only (the pivot dowel's fit in its bore overlaps at 0 deg and is not a contact)
                c = r.intersection(og).difference(lg.intersection(og).buffer(0.3))
                if n not in first or a < first[n]["deg"]:
                    first[n] = {"deg": float(a), "y": float(y), "at_xz": list(c.centroid.coords[0]) if not c.is_empty else None,
                                "new_overlap_bounds_xz": list(c.bounds) if not c.is_empty else None,
                                "overlap_at_0_mm2": float(base)}
                break
out["lever_over_rotation_first_contact"] = dict(sorted(first.items(), key=lambda kv: kv[1]["deg"]))
json.dump(out, open('docs/toy_stop/cad_contacts.json', 'w', newline='\n'), indent=1)
for r in out["carriage_at_stop"][:8]:
    print(r["part"][12:], r["against"][12:], round(r["gap_mm"], 4), round(r["overlap_mm2"], 4))
for k, v in list(out["lever_over_rotation_first_contact"].items())[:8]:
    print(k, v)
