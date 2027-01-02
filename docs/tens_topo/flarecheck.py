"""BAR-TOP-LOAD: Tensioner_flare.step against Tensioner_final.step: nothing but the two knob holes' flares may differ. Computed from the STEP files.

    python -m docs.tens_topo.flarecheck      -> flarecheck.json
A face counts as the same when its area (1e-3 mm2), its centre and its box (1e-3 mm) are those of a face of the other file. The kernel's area of a sculpted face is not that exact, so every mesh point of a face left over is measured to the surfaces of the other file's left-over faces; points off by more than 0.005 mm must lie round the knob holes.
Volume is that of the closed surface mesh: the CAD kernel's own figure is off by hundreds of mm3 on the sculpted faces (it even rises when metal is cut away)."""
import json

import gmsh
import numpy as np
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import breadth_first_order

from docs.tens_topo import build as B

MOST = 400                                                       # points measured on one face, about
HOLES = np.array([B.S, [B.S[0], 2 * B.YM - B.S[1]]])


def load(p):
    occ = gmsh.model.occ
    gmsh.clear()
    v = [e for e in occ.importShapes(str(p)) if e[0] == 3]
    if "Tensioner_" in p.name:
        occ.affineTransform(v, B.AFFINE)
    occ.synchronize()
    return v


def read(p):
    """Faces as rows (area, centre, box) with their mesh points, and the closed mesh's figures, frame B."""
    v, occ = load(p), gmsh.model.occ
    F = [f for _, f in gmsh.model.getEntities(2)]
    rows = np.array([[occ.getMass(2, f), *occ.getCenterOfMass(2, f), *occ.getBoundingBox(2, f)] for f in F])
    gmsh.model.mesh.generate(2)
    tag, X, _ = gmsh.model.mesh.getNodes()
    X, at = X.reshape(-1, 3), np.zeros(int(tag.max()) + 1, int)
    at[tag.astype(int)] = np.arange(len(tag))
    T = at[np.concatenate([gmsh.model.mesh.getElementsByType(2, f)[1] for f in F]).astype(int)].reshape(-1, 3)
    pts = [X[np.unique(at[gmsh.model.mesh.getElementsByType(2, f)[1].astype(int)])] for f in F]
    top = {}
    for n, h in zip(("left", "right"), HOLES):
        r = np.hypot(*(X[:, :2] - h).T)
        top[n] = round(float(2 * r[(abs(X[:, 2] - 19) < 1e-4) & (r < 9)].min()), 3)
    return (rows, pts), dict(solids=len(v), faces=len(F), **volume(X, T), mouth_diameter_on_the_top_face=top)


def volume(X, T):
    """Triangles turned one way by walking over shared edges, then the volume they close."""
    n = len(T)
    e = np.concatenate([T[:, [0, 1]], T[:, [1, 2]], T[:, [2, 0]]])
    who, s = np.tile(np.arange(n), 3), np.sort(e, 1)
    u, inv, c = np.unique(s, axis=0, return_inverse=True, return_counts=True)
    if (c != 2).any():
        return dict(open_edges=int((c != 2).sum()), volume_mm3=None)
    k = np.argsort(inv.ravel(), kind="stable").reshape(-1, 2)
    a, b, same = who[k[:, 0]], who[k[:, 1]], (e[k[:, 0]] == e[k[:, 1]]).all(1)      # same direction on both: one of the two is turned
    flip = {(i, j): q for i, j, q in zip(np.r_[a, b].tolist(), np.r_[b, a].tolist(), np.r_[same, same].tolist())}
    order, pre = breadth_first_order(coo_matrix((np.ones(len(a)), (a, b)), shape=(n, n)).tocsr(), 0, directed=False)
    t = np.zeros(n, bool)
    for i in order[1:].tolist():
        t[i] = t[pre[i]] ^ flip[int(pre[i]), i]
    vol = np.einsum("ij,ij->i", X[T[:, 0]], np.cross(X[T[:, 1]], X[T[:, 2]])) / 6
    return dict(open_edges=0, shells_reached=len(order) == n, volume_mm3=round(float(abs((vol * np.where(t, -1, 1)).sum())), 1))


NAMES = ("Tensioner_final.step", "Tensioner_flare.step", "flare_frame_B.step")


def one(pair):
    """Both files read, then the first one's faces that are not in the second measured to it."""
    a, b = (NAMES[i] for i in pair)
    gmsh.initialize()
    try:
        for k, v in {"General.Terminal": 0, "General.NumThreads": 2, "Mesh.MeshSizeMax": 0.8, "Mesh.MeshSizeMin": 0.1, "Mesh.MeshSizeFromCurvature": 40, "Mesh.Algorithm": 6}.items():
            gmsh.option.setNumber(k, v)
        (C, _), _ = read(B.HERE / "result" / b)
        (A, pts), row = read(B.HERE / "result" / a)
        d = abs(A[:, None] - C[None]).max(2)
        mine, his = np.flatnonzero(d.min(1) > 1e-3), np.flatnonzero(d.min(0) > 1e-3)
        load(B.HERE / "result" / b)
        F = [f for _, f in gmsh.model.getEntities(2)]
        X = np.concatenate([pts[i][::max(1, len(pts[i]) // MOST)] for i in mine])
        e = np.full(len(X), 9.0)
        for j in sorted(his, key=lambda j: C[j, 0]):             # small faces first; a point already on one is done
            m = np.flatnonzero((e > 1e-4) & (X > C[j, 4:7] - 0.5).all(1) & (X < C[j, 7:] + 0.5).all(1))
            if len(m):
                e[m] = np.minimum(e[m], np.linalg.norm(np.array(gmsh.model.getClosestPoint(2, F[j], X[m].ravel())[0]).reshape(-1, 3) - X[m], axis=1))
        r, off = np.min([np.hypot(*(X[:, :2] - h).T) for h in HOLES], axis=0), e > 0.005
    finally:
        gmsh.finalize()
    out = dict(faces_the_same=len(A) - len(mine), faces_measured=len(mine), points=len(X), largest_gap_away_from_the_holes=float(f"{e[r > 7.2].max():.1e}"), points_over_0p005=int(off.sum()))
    if off.any():
        out |= dict(their_gap=round(float(e[off].max()), 3), their_radius_from_the_hole=[round(float(q(r[off])), 2) for q in (np.min, np.max)], their_z=[round(float(q(X[off, 2])), 2) for q in (np.min, np.max)])
    return a, row, f"{a} to {b}", out


def main():
    from multiprocessing import Pool
    o = {"label": "computed from the STEP files, mm, frame B"}
    with Pool(3) as pool:
        for a, row, what, out in pool.imap(one, ((0, 1), (1, 0), (2, 1))):
            o[a], o[what] = row, out
    # what the two arcs take, by integration over z: radius of the hole at height z with an arc of R that leaves the wall h under the top
    z = np.linspace(15.5, 19, 200001)
    r = [6.51 + q - np.sqrt(q**2 - np.clip(z - (19 - h), 0, None) ** 2) for q, h in ((10, 3.5), (6, 2.5))]
    o["taken by the wider flare, mm3 a side, computed"] = round(float(np.trapezoid(np.pi * (r[0] ** 2 - r[1] ** 2), z)), 2)
    (B.HERE / "flarecheck.json").write_text(json.dumps(o, indent=1, default=float) + "\n", encoding="utf-8", newline="\n")
    print(json.dumps(o, indent=1, default=float))


if __name__ == "__main__":
    main()
