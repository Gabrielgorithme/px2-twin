import json, struct, numpy as np, os
PACK = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "2026-11-30_v1")
T = json.load(open(os.path.join(PACK, "transforms.json"), encoding="utf-8"))
_cache = {}
def stl(path):
    if path in _cache: return _cache[path]
    b = open(os.path.join(PACK, path), "rb").read()
    n = struct.unpack("<I", b[80:84])[0]
    a = np.frombuffer(b[84:84+50*n], dtype=np.dtype([("n","<f4",3),("v","<f4",(3,3)),("a","<u2")]))
    tri = a["v"].astype(float)  # part frame, units?
    _cache[path] = tri
    return tri
def world(name, cfg="Load"):
    c = T["components"][name]
    tri = stl(c["mesh"])
    R = np.array(c[cfg]["R_rowvec"]).reshape(3,3); t = np.array(c[cfg]["T_mm"])
    return tri @ R + t
def parts(cfg="Load"):
    for n,c in T["components"].items():
        if c["kind"]!="part": continue
        s=c[cfg]
        if s["suppressed"] or s.get("hidden"): continue
        yield n

from shapely.geometry import LineString, Polygon, MultiPolygon, Point
from shapely.ops import polygonize, unary_union, linemerge
def section(tri, z, axis=2, q=1e-4):
    """planar section -> list of closed loops (Nx2 arrays) and a shapely geometry (even-odd)."""
    o = [i for i in range(3) if i != axis]
    d = tri[:, :, axis] - z
    d = np.where(np.abs(d) < 1e-9, 1e-9, d)
    s = np.sign(d)
    m = ~((s > 0).all(1) | (s < 0).all(1))
    from collections import defaultdict
    adj = defaultdict(list); P = {}
    def key(p): return (round(p[0]/q), round(p[1]/q))
    for t, dd in zip(tri[m], d[m]):
        pts = []
        for i in range(3):
            j = (i + 1) % 3
            if dd[i] * dd[j] < 0:
                f = dd[i] / (dd[i] - dd[j]); pts.append(t[i][o] + f * (t[j][o] - t[i][o]))
        if len(pts) == 2:
            a, b = key(pts[0]), key(pts[1])
            if a == b: continue
            P[a] = pts[0]; P[b] = pts[1]
            adj[a].append(b); adj[b].append(a)
    used = set(); loops = []
    for st in list(adj):
        for nb in adj[st]:
            e = frozenset((st, nb))
            if e in used: continue
            loop = [st]; used.add(e); prev, cur = st, nb
            while cur != st:
                loop.append(cur)
                nxt = [n for n in adj[cur] if frozenset((cur, n)) not in used]
                if not nxt: break
                used.add(frozenset((cur, nxt[0]))); prev, cur = cur, nxt[0]
            if cur == st and len(loop) > 2:
                loops.append(np.array([P[k] for k in loop]))
    polys = [Polygon(l).buffer(0) for l in loops]
    res = Polygon()
    for p in polys:
        res = res.symmetric_difference(p)
    return res
