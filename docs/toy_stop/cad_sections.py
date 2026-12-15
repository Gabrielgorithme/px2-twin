"""Section properties of the lever arm (PlateArm pair + ArmSpacer) and midarm along their axes, from the CAD meshes at
the Load (stowed) pose. Cut planes perpendicular to the axis in the x-z plane; per station: area, centroid offset,
second moment for in-plane (x-z) bending, extreme fibre."""
import json, numpy as np, trimesh
from shapely.geometry import Polygon
from shapely.ops import unary_union
D = 'data/cad_exports/2026-12-07_p2/'
t = json.load(open(D + 'transforms.json'))['components']
def placed(name):
    c = t[name]; m = trimesh.load(D + c['mesh'], force='mesh')
    R = np.array(c['Load']['R_rowvec']).reshape(3, 3); T = np.array(c['Load']['T_mm'])
    m = m.copy(); m.vertices = m.vertices @ R + T; return m
def section_props(meshes, o, ax):
    """o: origin (x,z); ax: unit axis (x,z). Section plane through o + s ax with normal ax."""
    n2 = np.array([-ax[1], ax[0]])            # in-plane perpendicular (x-z)
    polys = []
    for m in meshes:
        s = m.section(plane_origin=[o[0], 0, o[1]], plane_normal=[ax[0], 0, ax[1]])
        if s is None: continue
        for ent in s.discrete:
            P = ent
            u = P[:, 1]                         # y
            v = (P[:, 0] - o[0]) * n2[0] + (P[:, 2] - o[1]) * n2[1]
            if len(P) >= 3:
                polys.append(Polygon(np.c_[u, v]).buffer(0))
    if not polys: return None
    g = None
    for p in sorted(polys, key=lambda q: -q.area):
        g = p if g is None else (g.difference(p) if g.contains(p.representative_point()) and g.area > p.area and any(h.contains(p) for h in [g]) and False else g.symmetric_difference(p))
    A = g.area
    if A <= 0: return None
    # second moment about centroid, axis = y direction (bending in x-z): integrate v^2 via triangulation
    from shapely.ops import triangulate
    cv = g.centroid.y
    I = 0.0
    for tri in triangulate(g):
        if not g.contains(tri.representative_point()): continue
        (x1, y1), (x2, y2), (x3, y3) = list(tri.exterior.coords)[:3]
        a = abs((x2 - x1) * (y3 - y1) - (x3 - x1) * (y2 - y1)) / 2
        yy = np.array([y1, y2, y3]) - cv
        I += a / 6 * (yy @ yy + yy.sum() ** 2) / 2  # exact: a/12*(sum yi^2 + (sum yi)^2)
    b = g.bounds
    return {"A": A, "cv": cv, "I": I, "c": max(b[3] - cv, cv - b[1]), "vmin": b[1], "vmax": b[3], "ymin": b[0], "ymax": b[2]}
out = {}
piv = np.array([-229.89, 6.0])
arm = [placed('A. Arm-1/PlateArm-1'), placed('A. Arm-1/PlateArm_ M-1')]
spacer = placed('A. Arm-1/ArmSpacer-1')
V = np.vstack([m.vertices for m in arm])[:, [0, 2]]
d = V - piv; r = np.hypot(d[:, 0], d[:, 1]); tip = V[np.argmax(r)]
ax = (tip - piv) / np.linalg.norm(tip - piv)
print('arm tip', tip, 'length', r.max(), 'axis angle deg', np.degrees(np.arctan2(ax[1], ax[0])))
rows = []
for s in np.arange(-4.0, r.max() - 0.5, 2.0):
    o = piv + s * ax
    p = section_props(arm + [spacer], o, ax)
    rows.append({"s": float(s), **({k: float(v) for k, v in p.items()} if p else {"A": 0.0})})
out["arm"] = {"pivot": piv.tolist(), "axis": ax.tolist(), "tip": tip.tolist(), "rows": rows}
for r_ in rows[::5]: print('s %6.1f A %6.2f I %8.1f c %5.2f v %s y %s' % (r_['s'], r_['A'], r_.get('I', 0), r_.get('c', 0), (round(r_.get('vmin', 0), 2), round(r_.get('vmax', 0), 2)), (round(r_.get('ymin', 0), 2), round(r_.get('ymax', 0), 2))))
# midarm: axis crank pin -> rear pin
mid = [placed('A. Arm-1/PlateMidarmV2-2'), placed('A. Arm-1/PlateMidarmV2_M-1')]
cp = np.array([-144.135, -4.795]); rp = np.array([-19.178, 6.0])
ax2 = (rp - cp) / np.linalg.norm(rp - cp)
rows2 = []
for s in np.arange(1.0, np.linalg.norm(rp - cp) - 0.5, 2.0):
    p = section_props(mid, cp + s * ax2, ax2)
    rows2.append({"s": float(s), **({k: float(v) for k, v in p.items()} if p else {"A": 0.0})})
out["midarm"] = {"from": cp.tolist(), "to": rp.tolist(), "axis": ax2.tolist(), "rows": rows2}
for r_ in rows2[::4]: print('mid s %6.1f A %6.2f I %8.1f v %s y %s' % (r_['s'], r_['A'], r_.get('I', 0), (round(r_.get('vmin', 0), 2), round(r_.get('vmax', 0), 2)), (round(r_.get('ymin', 0), 2), round(r_.get('ymax', 0), 2))))
json.dump(out, open('docs/toy_stop/cad_sections.json', 'w', newline='\n'), indent=1)
