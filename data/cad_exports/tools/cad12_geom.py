"""Geometry helpers for build_cad12.py: part reads -> frame B, outward normals from the
CAD-01 meshes, exact 2D distances between line/arc outlines. Reads committed files only."""
import json, math, os
import numpy as np

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..', '..'))
RAW = os.path.join(ROOT, 'data', 'cad_exports', '2026-12-01_CAD-12_raw')
V1 = os.path.join(ROOT, 'data', 'cad_exports', '2026-11-30_v1')
_TR = json.load(open(os.path.join(V1, 'transforms.json')))['components']


def part(tag):
    return json.load(open(os.path.join(RAW, 'part_%s.json' % tag)))


def RT(comp, pose='Load', override=None):
    if override is not None:
        return np.array(override['R_rowvec']).reshape(3, 3), np.array(override['T_mm'])
    L = _TR['A. Slider-1/' + comp][pose]
    return np.array(L['R_rowvec']).reshape(3, 3), np.array(L['T_mm'])


def P(comp, p, tr=None):
    R, T = RT(comp, override=tr); return np.asarray(p, float) @ R + T


def Vd(comp, v, tr=None):
    R, T = RT(comp, override=tr); return np.asarray(v, float) @ R


def r4(x):
    return [round(float(v), 4) for v in x]


# ---------- outward normals from the CAD-01 mesh (STL is oriented outward) ----------
_MESH = {}


def mesh(comp):
    import trimesh
    m = _TR['A. Slider-1/' + comp]['mesh']
    if m not in _MESH:
        _MESH[m] = trimesh.load(os.path.join(V1, m), force='mesh')
    return _MESH[m]


def mesh_sign(comp, face):
    """+1 if the API surface normal (n_raw) points out of the body, -1 if in; 0 if no mesh
    triangle lies on the face. Uses triangles whose 3 vertices lie on the plane and inside
    the face box (part frame, mm)."""
    m = mesh(comp)
    n = np.array(face['n_raw']); p = np.array(face['p'])
    box = np.array(face['box']).reshape(2, 3)
    V = m.vertices[m.faces]                       # (k,3,3)
    d = np.abs((V - p) @ n)                        # distances of all vertices
    on = (d < 2e-3).all(axis=1)
    lo, hi = box[0] - 2e-3, box[1] + 2e-3
    inb = ((V >= lo) & (V <= hi)).all(axis=(1, 2))
    sel = on & inb
    if not sel.any():
        return 0, 0
    dots = m.face_normals[sel] @ n
    s = np.sign(dots)
    if not (np.all(s > 0) or np.all(s < 0)):
        return 0, int(sel.sum())
    return int(s[0]), int(sel.sum())


# ---------- edges to B (x, z) ----------
def edge_B(comp, e, tr=None):
    p0 = P(comp, e['p0'], tr); p1 = P(comp, e['p1'], tr)
    d = {'type': e['type'], 'p0': r4(p0[[0, 2]]), 'p1': r4(p1[[0, 2]])}
    if e['type'] == 'circle':
        c = P(comp, e['c'], tr)
        tess = [P(comp, q, tr) for q in e.get('tess', [])]
        pm = tess[len(tess) // 2] if tess else None
        a0 = math.atan2(p0[2] - c[2], p0[0] - c[0]); a1 = math.atan2(p1[2] - c[2], p1[0] - c[0])
        if e.get('len') and np.linalg.norm(p1 - p0) > 1e-6 and abs(e['len'] / e['r'] - math.pi) > 1e-3:
            # direction from the edge length read in SolidWorks (span = length / r)
            sp = e['len'] / e['r']
            ccw = abs(((a1 - a0) % (2 * math.pi)) - sp) <= abs(((a0 - a1) % (2 * math.pi)) - sp)
        elif pm is not None and len(tess) >= 3:
            am = math.atan2(pm[2] - c[2], pm[0] - c[0])
            ccw = ((am - a0) % (2 * math.pi)) < ((a1 - a0) % (2 * math.pi) or 2 * math.pi)
        else:
            ccw = True
        span = ((a1 - a0) % (2 * math.pi)) if ccw else ((a0 - a1) % (2 * math.pi))
        if span < 1e-9:
            span = 2 * math.pi
        d.update({'type': 'arc', 'c': r4(c[[0, 2]]), 'r': round(e['r'], 4), 'ccw': bool(ccw),
                  'span_deg': round(math.degrees(span), 4)})
        if pm is not None:
            d['pm'] = r4(pm[[0, 2]])
    elif e['type'] != 'line':
        d['type'] = 'polyline'
        d['from_curve'] = e['type']
        d['pts'] = [r4(P(comp, q, tr)[[0, 2]]) for q in e.get('tess', [])]
        if e['type'] == 'ellipse':
            d['ellipse'] = {'c': r4(P(comp, e['c'], tr)), 'R': round(e['R'], 4), 'r': round(e['r'], 4)}
    return d


def face_y(comp, face, tr=None):
    """y level in B of a planar face normal to B y."""
    return float(P(comp, face['p'], tr)[1])


def is_y_face(comp, face, tr=None):
    if face['type'] != 'plane':
        return False
    n = Vd(comp, face['n_raw'], tr)
    return abs(abs(n[1]) - 1) < 1e-9


def loops_B(comp, face, tr=None):
    return [{'outer': l['outer'], 'segments': [edge_B(comp, e, tr) for e in l['edges']]} for l in face['loops']]


def loop_gaps(loop):
    segs = loop['segments']; g = []
    for i, s in enumerate(segs):
        nx = segs[(i + 1) % len(segs)]
        g.append(float(np.hypot(*(np.array(s['p1']) - np.array(nx['p0'])))))
    return g


# ---------- sampling and exact distances ----------
def seg_points(s, step=0.002):
    if s['type'] == 'line':
        a, b = np.array(s['p0']), np.array(s['p1'])
        n = max(2, int(np.hypot(*(b - a)) / step) + 1)
        return np.linspace(a, b, n)
    if s['type'] == 'arc':
        c = np.array(s['c']); r = s['r']
        a0 = math.atan2(s['p0'][1] - c[1], s['p0'][0] - c[0])
        sp = math.radians(s['span_deg']) * (1 if s['ccw'] else -1)
        n = max(3, int(abs(sp) * r / step) + 1)
        t = a0 + np.linspace(0, sp, n)
        return np.c_[c[0] + r * np.cos(t), c[1] + r * np.sin(t)]
    return np.array([s['p0']] + s.get('pts', []) + [s['p1']])


def loop_points(loop, step=0.002):
    return np.vstack([seg_points(s, step)[:-1] for s in loop['segments']])


def _pt_seg(p, s):
    """closest point on segment s to p, exact for line and arc."""
    p = np.asarray(p, float)
    if s['type'] == 'line':
        a, b = np.array(s['p0']), np.array(s['p1']); ab = b - a
        L2 = np.dot(ab, ab)
        if L2 == 0:
            return a
        t = np.clip(np.dot(p - a, ab) / L2, 0, 1); return a + t * ab
    if s['type'] == 'arc':
        c = np.array(s['c']); r = s['r']
        v = p - c; ang = math.atan2(v[1], v[0])
        a0 = math.atan2(s['p0'][1] - c[1], s['p0'][0] - c[0]); sp = math.radians(s['span_deg'])
        rel = ((ang - a0) % (2 * math.pi)) if s['ccw'] else ((a0 - ang) % (2 * math.pi))
        if rel <= sp + 1e-12:
            return c + r * v / np.linalg.norm(v)
        e0, e1 = np.array(s['p0']), np.array(s['p1'])
        return e0 if np.linalg.norm(p - e0) < np.linalg.norm(p - e1) else e1
    pts = seg_points(s); best = None
    for i in range(len(pts) - 1):
        q = _pt_seg(p, {'type': 'line', 'p0': pts[i], 'p1': pts[i + 1]})
        if best is None or np.linalg.norm(q - p) < np.linalg.norm(best - p):
            best = q
    return best


def seg_seg_min(s1, s2):
    """least distance between two segments: dense seed, then alternating exact projection."""
    A = seg_points(s1, 0.01); B = seg_points(s2, 0.01)
    D = np.linalg.norm(A[:, None, :] - B[None, :, :], axis=2)
    i, j = np.unravel_index(np.argmin(D), D.shape)
    p, q = A[i], B[j]
    for _ in range(200):
        q2 = _pt_seg(p, s2); p2 = _pt_seg(q2, s1)
        if np.linalg.norm(p2 - p) < 1e-12 and np.linalg.norm(q2 - q) < 1e-12:
            break
        p, q = p2, q2
    return float(np.linalg.norm(p - q)), p, q


def loops_min(l1, l2, window=None):
    best = (1e9, None, None, None, None)
    for a, s1 in enumerate(l1['segments']):
        for b, s2 in enumerate(l2['segments']):
            d, p, q = seg_seg_min(s1, s2)
            if d < best[0]:
                best = (d, p, q, a, b)
    return best


def poly(loop, step=0.002):
    from shapely.geometry import Polygon
    return Polygon(loop_points(loop, step)).buffer(0)
