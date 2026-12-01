import json, math, pickle, numpy as np, re
from load import *
from envelope import *
from shapely.geometry import LineString, Point, Polygon, MultiPolygon, box, mapping
from shapely.ops import unary_union, nearest_points
D = pickle.load(open('sweeps.pkl', 'rb')); SW = D['sweeps']
WIN = box(-360, -140, 20, 140)
# CAD Preload / Load footprints of the cams and clamp stacks (in addition to the sim sweep)
def cfgfoot(cfg, pat, zlo, zhi):
    gs = []
    for n in parts(cfg):
        if re.search(pat, n):
            tri = world(n, cfg); w = tri.reshape(-1, 3)
            zz = zlevels(w[:, 2].min(), w[:, 2].max(), zlo, zhi)
            gs += [section(tri, z).buffer(0) for z in zz]
    return unary_union(gs)
CADMOV = unary_union([cfgfoot(c, r'^(A\. Cam-1|MirrorA\. Cam-3)/', 18.0, 23.0) for c in ('Load', 'Preload')])
def moving_band(cases, margin=0.0):
    """cams and tip clamp stacks at post height: CAD Load and Preload footprints, plus the simulated sweeps, all grown by margin."""
    g = [CADMOV]
    for c in cases:
        for f in (lambda x: x, mirror):
            g += [f(SW[c]['cam']), f(SW[c]['tipb'])]
    g = unary_union(g)
    return g.buffer(margin) if margin else g
def occupied(cases, margin=0.0, ear_carrier=False):
    """ear_carrier=True only for a post carried by the Tensioner ear: its top flat (z 18.00) is then the seat, not an obstacle."""
    return unary_union([STAT_BAND_EAR_CARRIER if ear_carrier else STAT_BAND, moving_band(cases, margin)])
def free_post(cases, margin=0.0, ear_carrier=False):
    free = WIN.difference(occupied(cases, margin, ear_carrier))
    return free, free.buffer(-R_POST)
def both_sides(post):
    """points whose mirror image in y is free too. An anchor is a pair, one post per side, and the static parts and the mechanism are not symmetric."""
    return post.intersection(mirror(post))
def rnd(g, tol=0.25):
    g = g.simplify(tol)
    m = mapping(g)
    def r(o):
        if isinstance(o, (list, tuple)):
            if o and isinstance(o[0], (int, float)): return [round(o[0], 2), round(o[1], 2)]
            return [r(a) for a in o]
        return o
    return {'type': m['type'], 'coordinates': r(m['coordinates'])}
if __name__ == '__main__':
    free_c, post_c = free_post(['cad', 'today'])
    free_m, post_m = free_post(['cad', 'today'], M_POSE)
    pickle.dump(dict(free=free_c, post=post_c, post_margin=post_m, CADMOV=CADMOV), open('free.pkl', 'wb'))
    print('with the pose margin', M_POSE, ':', round(post_m.area))
    print('free post-centre area today/cad', round(post_c.area))
    for p in [(-165, -15), (-115, 45), (-95, 60), (-95, 67.5), (-95, 75), (-188.187, 27.677), (-188.187, -27.777)]:
        P = Point(p)
        d = post_c.exterior.distance(P) if post_c.geom_type == 'Polygon' else post_c.boundary.distance(P)
        print(p, 'inside' if post_c.contains(P) else 'outside', round(d, 2))
