"""CAD-D3: check the saved TriggerLeft solid against the drawn chains, and scan its internal corners.

Input: trigL_faces_after.json (planar faces of TriggerLeft read from SolidWorks after the last save, part mm),
trigger_d3_entities.json (the chains drawn, frame B). Run: python docs/cad/CAD-D3/check_readback.py
"""
import json, math, sys
from pathlib import Path
import numpy as np
from shapely.geometry import LineString, MultiLineString, Point, Polygon
from shapely.ops import unary_union
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from geom2d import Seg

E = json.load(open(HERE / 'trigger_d3_entities.json'))
F = json.load(open(HERE / 'trigL_faces_after.json'))
PHI = math.radians(E['frame']['PHI_deg']); T = np.array(E['frame']['T_B'])
c, s = math.cos(PHI), math.sin(PHI)
m2B = lambda x, y: (c * x + s * y + T[0], s * x - c * y + T[1])


def segs(k):
    out = []
    for d in E['B'][k]:
        out.append(Seg(d['t'], d['p0'], d['p1'], d.get('c'), d.get('ccw'), d['tag'], d.get('R')))
    return out


def lines(z):
    return MultiLineString([LineString([m2B(*p) for p in e]) for face in F[z] for lp in face for e in lp['edges']])


def outer_poly(z):
    polys = []
    for face in F[z]:
        E_ = [np.array([m2B(*p) for p in e]) for e in [lp for lp in face if lp['outer']][0]['edges']]
        ch = [E_.pop(0)]
        while E_:
            end = ch[-1][-1]
            _, i = min((min(np.linalg.norm(e[0] - end), np.linalg.norm(e[-1] - end)), i) for i, e in enumerate(E_))
            e = E_.pop(i)
            ch.append(e[::-1] if np.linalg.norm(e[-1] - end) < np.linalg.norm(e[0] - end) else e)
        polys.append(Polygon(np.vstack(ch)).buffer(0))
    return unary_union(polys)


def scan(poly, r):
    D = poly.buffer(r, quad_segs=128).buffer(-r, quad_segs=128).difference(poly)
    out = []
    for q in getattr(D, 'geoms', [D]):
        if q.is_empty or q.area < 2e-5:
            continue
        dep = max(Point(p).distance(poly.exterior) for p in q.exterior.coords)
        if dep > 0.003:
            out.append({'depth_mm': round(dep, 4), 'at_B': [round(v, 3) for v in q.centroid.coords[0]]})
    return out


dev = lambda sg, ml: max(ml.distance(Point(*p)) for p in sg.pts(40))
Z0, ZI, ZF = lines('0.0'), lines('-5.25'), lines('-1.75')
print('full outline chain (Sketch1): max distance to the outer face (y 5.25) / inner face (y 0), mm')
for k, sg in enumerate(segs('full')):
    print(f'  {k:2d} {dev(sg, Z0):9.2e} {dev(sg, ZI):9.2e}  {sg.tag}')
print('recess contour: max distance to the recess floor face (y 3.50) / inner face, mm')
for k, sg in enumerate(segs('recess')):
    print(f'  {k:2d} {dev(sg, ZF):9.2e} {dev(sg, ZI):9.2e}  {sg.tag}')
for name, z in (('band y 0-3.50 (inner face)', '-5.25'), ('band y 3.50-5.25 (outer face)', '0.0')):
    p = outer_poly(z)
    print(name, f'area {p.area:.3f} mm2', {f'closing R{r}': scan(p, r) for r in (0.59, 1.09)})
