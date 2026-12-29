"""HANDLE-LOOK: small helpers on gmsh's OpenCASCADE kernel: read one STEP, find edges by place, chamfer or round them, say what changed."""
import gmsh
import numpy as np

G = gmsh.model
occ = G.occ


def begin(step=None):
    gmsh.initialize(["look", "-nopopup"])
    gmsh.option.setNumber("General.Terminal", 0)
    if step:
        b = [e for e in occ.importShapes(str(step)) if e[0] == 3]
        occ.synchronize()
        assert len(b) == 1, b
        return b[0][1]


def edges(v):
    """tag -> (middle, ends, length, box) of every edge of a solid"""
    o = {}
    for _, f in G.getBoundary([(3, v)], oriented=False):
        for _, e in G.getBoundary([(2, f)], oriented=False):
            if e not in o:
                lo, hi = G.getParametrizationBounds(1, e)
                p = np.array(G.getValue(1, e, np.linspace(lo[0], hi[0], 9))).reshape(-1, 3)
                o[e] = p[4], (p[0], p[-1]), occ.getMass(1, e), p
    return o


def turn(v, e):
    """angle between the two faces' normals at the edge's middle, and convex or not"""
    f = [q for q in G.getAdjacencies(1, e)[0]]
    if len(f) != 2:
        return 0.0, True
    lo, hi = G.getParametrizationBounds(1, e)
    p = np.array(G.getValue(1, e, [(lo[0] + hi[0]) / 2]))
    a, b = (np.array(G.getNormal(q, G.getParametrization(2, q, p))) for q in f)
    t = float(np.degrees(np.arccos(np.clip(a @ b, -1, 1))))
    if t < 3 or t > 177:
        return t, True
    return t, not G.isInside(3, v, list(p + 0.03 * (a - b) / np.linalg.norm(a - b)))      # beside the edge, along one face's normal and against the other's: metal only in a hollow corner


def near(v, *places, tol=0.3):
    """the edges that pass within tol of the places (mm, the part's axes)"""
    E, out = edges(v), []
    for q in places:
        q = np.asarray(q, float)
        d = {}
        for e, (_, _, _, p) in E.items():
            if np.linalg.norm(p - q, axis=1).min() > 12 + tol:                  # far off; also skips curves this kernel cannot project on
                continue
            try:
                c, _ = G.getClosestPoint(1, e, q)
            except Exception:                                                   # "curve is null": the nearest of its nine points
                c = p[np.linalg.norm(p - q, axis=1).argmin()]
            d[e] = float(np.linalg.norm(np.array(c[:3]) - q))
        e = min(d, key=d.get)
        assert d[e] < tol, (q, e, d[e])
        out.append(e)
    return sorted(set(out))


def chain(v, seeds, limit=6.0):
    """tangent chain through the seed edges"""
    E = edges(v)
    got, todo = set(seeds), list(seeds)
    def at(e, end):
        p = E[e][3]
        lo, hi = G.getParametrizationBounds(1, e)
        t = np.array(G.getDerivative(1, e, [lo[0] if end == 0 else hi[0]]))
        return p[0 if end == 0 else -1], t / np.linalg.norm(t)
    while todo:
        e = todo.pop()
        for i in (0, 1):
            p, t = at(e, i)
            for k in E:
                if k in got:
                    continue
                for j in (0, 1):
                    q, u = at(k, j)
                    if np.linalg.norm(p - q) < 1e-3 and abs(t @ u) > np.cos(np.radians(limit)) and turn(0 or v, k)[0] > 15:
                        got.add(k)
                        todo.append(k)
    return sorted(got)


def keep(r):
    r = [e for e in r if e[0] == 3]
    occ.synchronize()
    assert len(r) == 1, r
    return r[0][1]


def soften(v, es, size, how):
    was = occ.getMass(3, v)
    n = keep(occ.fillet([v], es, [size], True) if how == "round" else occ.chamfer([v], es, [next(iter(G.getAdjacencies(1, e)[0])) for e in es], [size], True))
    now = occ.getMass(3, n)
    print(f"{how} {size}: {len(es)} edges, {now - was:+.2f} mm3", flush=True)
    return n


def view(v, f, h=1.5):
    gmsh.option.setNumber("Mesh.MeshSizeFromCurvature", 36)
    gmsh.option.setNumber("Mesh.MeshSizeMax", h)
    gmsh.option.setNumber("Mesh.MeshSizeMin", 0.06)
    gmsh.option.setNumber("Mesh.Algorithm", 5)
    gmsh.option.setNumber("Mesh.Binary", 1)
    G.mesh.clear()
    G.mesh.generate(2)
    gmsh.write(str(f))
