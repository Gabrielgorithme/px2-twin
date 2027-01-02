"""Ledges and kinks nobody drew on purpose: a part is cut lengthwise and across every 1 to 2 mm and the cuts are read for jumps.

    python -m tools.seam_check <part.step> [--step 1.5] [--json out.json]        about a minute; exit code 1 when something is found

What it reads, on each cut (planes square to x, y and z):
  ledge   a short riser, 0.05 to 0.6 mm high, between two stretches that run on in nearly the same direction (within 20 degrees): one surface ends and the next starts higher or lower
  kink    on the surfaces themselves, no cut needed: two faces that meet at 4 to 25 degrees over at least 0.5 mm: meant to be one surface, but not tangent
Not reported, because they are drawn: corners and edge breaks (over 25 degrees), also where such an edge fades out into a round; round edges of holes and screw seats. `--allow x,y,z,r` leaves out a place drawn on purpose; say which in the notes.
A ledge is a place seen on at least two neighbouring cuts. Heights are read on the CAD surfaces' own triangles (0.004 mm), so 0.05 mm is far above the noise."""
from __future__ import annotations

import argparse
import json
import sys

import numpy as np

LEDGE, KINK, CORNER = 0.05, 4.0, 25.0


def triangles(path, sag=0.004, angle=0.08):
    """Triangles of a STEP, by gmsh's own OpenCASCADE reading, and its kinks."""
    import gmsh
    gmsh.initialize(interruptible=False)
    try:
        for k, v in {"General.Terminal": 0, "Mesh.MeshSizeMax": 0.6, "Mesh.MeshSizeMin": 0.04, "Mesh.MeshSizeFromCurvature": 50, "Mesh.Algorithm": 5, "General.NumThreads": 4, "Mesh.MaxNumThreads2D": 4}.items():
            gmsh.option.setNumber(k, v)
        gmsh.model.occ.importShapes(str(path))
        gmsh.model.occ.synchronize()
        gmsh.model.mesh.generate(2)
        tag, X, _ = gmsh.model.mesh.getNodes()
        at = np.zeros(int(tag.max()) + 1, int)
        at[tag.astype(int)] = np.arange(len(tag))
        return X.reshape(-1, 3), at[gmsh.model.mesh.getElementsByType(2)[1].astype(int)].reshape(-1, 3), kinks(gmsh.model)
    finally:
        gmsh.finalize()


def kinks(m):
    """Edges whose two faces differ in direction by a little: read on the surfaces at points along the edge."""
    out = []
    for _, c in m.getEntities(1):
        up, _ = m.getAdjacencies(1, c)
        a, b = (float(v[0]) for v in m.getParametrizationBounds(1, c))
        n = max(4, min(400, int(m.occ.getMass(1, c) / 0.25)))
        if len(up) != 2 or m.occ.getMass(1, c) < 0.5:
            continue
        P = np.array(m.getValue(1, c, np.linspace(a, b, n + 2)[1:-1])).reshape(-1, 3)
        N = [np.array(m.getNormal(f, m.getParametrization(2, f, P.ravel()))).reshape(-1, 3) for f in up]
        t = np.degrees(np.arccos(np.clip(abs((N[0] * N[1]).sum(1)), 0, 1)))      # the two faces may be turned inside out to each other
        k = np.flatnonzero((t > KINK) & (t < CORNER))
        c0 = P.mean(0) if n < 8 else np.linalg.lstsq(np.c_[2 * (P - P[0]), np.ones(n)], ((P - P[0]) ** 2).sum(1), rcond=None)[0][:3] + P[0]
        d = np.linalg.norm(P - c0, axis=1)
        hole = n >= 8 and np.ptp(d) < 0.03 and d.mean() < 12 and m.occ.getMass(1, c) > 3 * d.mean()
        if hole or t.max() >= CORNER:                            # a seat's round edge; an edge that is a real corner somewhere along its way
            continue
        if len(k) * m.occ.getMass(1, c) / n >= 0.5:
            w = k[t[k].argmax()]
            out.append({"what": "kink", "most": round(float(t[w]), 1), "unit": "degrees", "at": P[w].round(2).tolist(), "from": P[k].min(0).round(1).tolist(), "to": P[k].max(0).round(1).tolist(),
                        "long_mm": round(float(len(k) * m.occ.getMass(1, c) / n), 1)})
    return out


def cuts(X, T, axis, at):
    """Closed lines where the triangles cross the plane axis = at."""
    d = X[:, axis] - at
    d = np.where(abs(d) < 1e-7, 1e-7, d)
    s = d[T] > 0
    t = T[s.any(1) & ~s.all(1)]
    if not len(t):
        return []
    e = np.stack([t[:, [0, 1]], t[:, [1, 2]], t[:, [2, 0]]], 1)
    k = (d[e[..., 0]] > 0) != (d[e[..., 1]] > 0)
    e = np.sort(e[k].reshape(-1, 2, 2), 2)
    u, inv = np.unique(e.reshape(-1, 2), axis=0, return_inverse=True)
    a, b = d[u[:, 0]], d[u[:, 1]]
    P = X[u[:, 0]] + (a / (a - b))[:, None] * (X[u[:, 1]] - X[u[:, 0]])
    P = np.delete(P, axis, 1)
    nb = [[] for _ in u]
    for i, j in inv.reshape(-1, 2):
        nb[i].append(j), nb[j].append(i)
    seen, out = np.zeros(len(u), bool), []
    for i in range(len(u)):
        if seen[i]:
            continue
        line, j = [i], i
        seen[i] = True
        while (n := next((q for q in nb[j] if not seen[q]), None)) is not None:
            seen[n] = True
            line.append(n)
            j = n
        if len(line) > 8:
            out.append(P[line])
    return out


def read(P, h=0.05, arm=0.6):
    """Finds along one closed line: [kind, size, place]."""
    P = np.vstack([P, P[:1]])
    d = np.hypot(*np.diff(P, axis=0).T)
    P, d = P[np.r_[True, d > 1e-6]], d[d > 1e-6]
    L = np.r_[0, np.cumsum(d)]
    n = int(L[-1] / h)
    if n < 60:
        return []
    s = np.arange(n) * L[-1] / n
    Q = np.stack([np.interp(s, L, P[:, i]) for i in (0, 1)], 1)
    g = np.roll(Q, -1, 0) - Q
    a = np.degrees(np.unwrap(np.arctan2(g[:, 1], g[:, 0])))       # direction of each little step
    a2 = np.concatenate([a, a + round((a[-1] - a[0]) / 360) * 360, a + 2 * round((a[-1] - a[0]) / 360) * 360])
    m, out = int(arm / h), []
    Q3 = np.concatenate([Q, Q, Q])
    i = np.arange(n) + n
    mean = np.cumsum(np.r_[0, a2])
    way = lambda p, q: (mean[q] - mean[p]) / (q - p)              # noqa: E731      mean direction of steps p..q
    bend = lambda p, q: abs(a2[q - 1] - a2[p])                    # noqa: E731
    # ledge: riser up to 0.9 mm long between two stretches of nearly one direction
    for r in (2, 4, 7, 11, 16):
        p, q = i - r // 2 - 1, i + r - r // 2 + 1
        u0, u1 = way(p - m, p), way(q, q + m)
        t = np.radians(u0)
        step = Q3[q] - Q3[p]
        half = np.radians((u1 - u0) / 2)                          # what a smooth turn between the two would give anyway
        off = -np.sin(t + half) * step[:, 0] + np.cos(t + half) * step[:, 1]
        most = np.abs(np.stack([a2[p + k] - (u0 + u1) / 2 for k in range(1, r + 2)])).max(0)
        for j in np.flatnonzero((abs(u1 - u0) < 20) & (abs(off) > LEDGE) & (abs(off) < 0.6) & (most > 20) & (bend(p - m, p) < 12) & (bend(q, q + m) < 12)):
            out.append(("ledge", abs(off[j]), Q[j]))
    return out


def check(X, T, kinks=(), step=1.5):
    lo, hi = X.min(0), X.max(0)
    F = []
    for axis in range(3):
        d = step if axis < 2 or hi[axis] - lo[axis] > 30 else step / 2
        for at in np.arange(lo[axis] + 0.37, hi[axis], d):
            for P in cuts(X, T, axis, at):
                for kind, size, q in read(P):
                    F.append((kind, size, np.insert(q, axis, at), axis, at))
    return places(F, step) + sorted(kinks, key=lambda r: -r["long_mm"])


def places(F, step):
    """Finds close together are one place; kept when two cuts show it."""
    from scipy.sparse.csgraph import connected_components
    from scipy.spatial import cKDTree
    out = []
    for kind in ("ledge",):
        f = [x for x in F if x[0] == kind]
        if not f:
            continue
        P = np.array([x[2] for x in f])
        _, lab = connected_components(cKDTree(P).sparse_distance_matrix(cKDTree(P), 1.4 * step + 0.2) > 0, directed=False) if len(P) > 1 else (1, np.zeros(1, int))
        for k in np.unique(lab):
            j = np.flatnonzero(lab == k)
            n = len({(f[i][3], round(f[i][4], 3)) for i in j})
            if n < 2:
                continue
            w = max(j, key=lambda i: f[i][1])
            out.append({"what": kind, "most": round(float(f[w][1]), 2), "unit": "mm", "at": f[w][2].round(2).tolist(),
                        "from": P[j].min(0).round(1).tolist(), "to": P[j].max(0).round(1).tolist(), "cuts": n})
    return sorted(out, key=lambda r: -r["cuts"])


def main():
    a = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    a.add_argument("part")
    a.add_argument("--step", type=float, default=1.5)
    a.add_argument("--json")
    a.add_argument("--allow", action="append", default=[], help="x,y,z,r: a place drawn on purpose")
    o = a.parse_args()
    found = check(*triangles(o.part), step=o.step)
    ok = [list(map(float, v.split(","))) for v in o.allow]
    found = [f for f in found if not any(np.linalg.norm(np.array(f["at"]) - q[:3]) < q[3] for q in ok)]
    for f in found:
        print(f"{f['what']:5s} {f['most']:6.2f} {f['unit']:7s} at {f['at']}  {'seen on %d cuts' % f['cuts'] if 'cuts' in f else 'over %.1f mm' % f['long_mm']}, {f['from']} to {f['to']}")
    print(len(found), "found")
    if o.json:
        open(o.json, "w", encoding="utf-8", newline="\n").write(json.dumps({"part": str(o.part).replace("\\", "/"), "found": found}, indent=1) + "\n")
    return bool(found)


if __name__ == "__main__":
    sys.exit(main())
