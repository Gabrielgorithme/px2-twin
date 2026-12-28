"""LIMB-PRESS: how hard the clamp presses the limb's end, on a grid fine enough for a 1 x 1 mm mean, for any wall shape.

Loads, holds, sizes and play are docs/limbclamp_one/pocket.py's (CalculiX). Here the limb is orthotropic (docs/fe/limb_root: E2 9 GPa across the fibres,
G 3.8), and the contact is solved on the two parts' own flexibilities: one factorisation each, then every shape is only another gap between the
same two bodies (its depth, 0.03 to 0.12 mm, changes their stiffness by nothing that matters). No friction unless a case says so.

Frame: the clamp's part frame, mm: x along the limb (pocket floor 3, mouth 20), y across the pocket (axle side negative), z along the limb's width.

    python -m docs.limb_press.press run        -> press.json"""
from __future__ import annotations

import json
import math
import sys
from pathlib import Path

import numpy as np
import scipy.sparse as sp

from docs.fe.crosscheck.fe_bow import TIP_DIRS
from docs.limbclamp_one import pocket as P
from docs.limbclamp_one.clamp import NOW, REPO, clamp

HERE = Path(__file__).resolve().parent
WORK = REPO / "scratch/limb_press"
H, HL, ZA, ZB = 2.55, 2.5, -12.45, 12.55          # pocket's and limb's half thickness; the pocket's end rounds' centres
X0, XM, XL = 3.0, 20.0, 33.0
ALU = (71700.0, 0.33)
LIMB = dict(nom=dict(E1=37000.0, E2=9000.0, nu12=0.30, nu23=0.40, G12=3800.0), soft=dict(E1=37000.0, E2=6500.0, nu12=0.28, nu23=0.42, G12=2800.0),
            stiff=dict(E1=37000.0, E2=12000.0, nu12=0.32, nu23=0.38, G12=4800.0), iso=dict(E1=37000.0, E2=37000.0, nu12=0.30, nu23=0.30, G12=37000 / 2.6),
            iso12=dict(E1=12000.0, E2=12000.0, nu12=0.30, nu23=0.30, G12=12000 / 2.6))


def stiffness(m):
    """6x6, order xx yy zz xy yz zx, fibre along x."""
    S = np.zeros((6, 6))
    S[0, 0], S[1, 1], S[2, 2] = 1 / m["E1"], 1 / m["E2"], 1 / m["E2"]
    S[0, 1] = S[1, 0] = S[0, 2] = S[2, 0] = -m["nu12"] / m["E1"]
    S[1, 2] = S[2, 1] = -m["nu23"] / m["E2"]
    S[3, 3] = S[5, 5] = 1 / m["G12"]
    S[4, 4] = 2 * (1 + m["nu23"]) / m["E2"]
    return np.linalg.inv(S)


# ------------------------------------------------------------------------------------------------------------ the limb: bricks


def limb_mesh(k):
    """Bricks: the 30 x 5 section with R2.5 edges in quads, drawn out along x. k scales every size."""
    import gmsh

    gmsh.initialize()
    gmsh.option.setNumber("General.Terminal", 0)
    occ = gmsh.model.occ
    r = occ.addRectangle(-12.5, -HL, 0, 25, 2 * HL)
    d = [occ.addDisk(s * 12.5, 0, 0, HL, HL) for s in (-1, 1)]
    occ.fuse([(2, r)], [(2, t) for t in d])
    occ.synchronize()
    f = gmsh.model.mesh.field.add("MathEval")      # section plane: x here is z of the part
    gmsh.model.mesh.field.setString(f, "F", f"{k}*(0.40 + 0.18*(y+2.5) + 0.12*Min(Abs(Abs(x)-12.5),2.0)/2.0)")
    gmsh.model.mesh.field.setAsBackgroundMesh(f)
    for o, v in (("MeshSizeFromPoints", 0), ("MeshSizeFromCurvature", 0), ("MeshSizeExtendFromBoundary", 0), ("Algorithm", 8), ("RecombineAll", 1)):
        gmsh.option.setNumber("Mesh." + o, v)
    gmsh.model.mesh.generate(2)
    tag, xy, _ = gmsh.model.mesh.getNodes()
    typ, _, con = gmsh.model.mesh.getElements(2)
    ix = np.zeros(int(tag.max()) + 1, int)
    ix[tag.astype(int)] = np.arange(len(tag))
    Q = [ix[c.astype(int)].reshape(-1, 4 if t == 3 else 3) for t, c in zip(typ, con)]
    Q = np.vstack([q if q.shape[1] == 4 else q[:, [0, 1, 2, 2]] for q in Q])
    xy = xy.reshape(-1, 3)[:, :2]
    gmsh.finalize()
    used = np.unique(Q)
    m = np.full(len(xy), -1)
    m[used] = np.arange(len(used))
    xy, Q = xy[used], m[Q]
    a = lambda i, j: xy[Q[:, j]] - xy[Q[:, i]]  # noqa: E731
    flip = a(0, 1)[:, 0] * a(0, 2)[:, 1] - a(0, 1)[:, 1] * a(0, 2)[:, 0] < 0
    Q[flip] = Q[flip][:, ::-1]
    xs = [X0]
    size = lambda x: k * (0.60 if x < 12.5 else 0.40 if x < 15.5 else 0.28 if x < 20.2 else 0.9)  # noqa: E731
    brk = [3.0, 12.5, 15.5, 20.0, XL]
    for p, q in zip(brk[:-1], brk[1:]):
        n = max(1, round((q - p) / size((p + q) / 2)))
        xs += list(np.linspace(p, q, n + 1)[1:])
    xs, n2 = np.array(xs), len(xy)
    X = np.column_stack([np.repeat(xs, n2), np.tile(xy[:, 1], len(xs)), np.tile(xy[:, 0], len(xs))])
    hexa = np.vstack([np.hstack([Q + i * n2, Q + (i + 1) * n2]) for i in range(len(xs) - 1)])
    return X, hexa, xs, xy[:, ::-1], Q


_G = np.array([[i, j, l] for l in (-1, 1) for i, j in ((-1, -1), (1, -1), (1, 1), (-1, 1))], float)


def hexB(X, h, g):
    dn = np.array([[c[0] * (1 + g[1] * c[1]) * (1 + g[2] * c[2]), c[1] * (1 + g[0] * c[0]) * (1 + g[2] * c[2]), c[2] * (1 + g[0] * c[0]) * (1 + g[1] * c[1])] for c in _G]) / 8
    J = np.einsum("na,enb->eab", dn, X[h])
    det = np.linalg.det(J)
    d = np.einsum("eab,nb->ena", np.linalg.inv(J), dn)
    B = np.zeros((len(h), 6, 24))
    B[:, 0, 0::3], B[:, 1, 1::3], B[:, 2, 2::3] = d[..., 0], d[..., 1], d[..., 2]
    B[:, 3, 0::3], B[:, 3, 1::3], B[:, 4, 1::3], B[:, 4, 2::3], B[:, 5, 0::3], B[:, 5, 2::3] = d[..., 1], d[..., 0], d[..., 2], d[..., 1], d[..., 2], d[..., 0]
    return B, det


def assemble(X, conn, D, kind):
    """kind 'hex' or 'tet' (10 nodes); D one matrix or one per element."""
    from px2_twin.sims.carriage_statics import fe_tet10 as T
    nd, n, K = conn.shape[1] * 3, 3 * len(X), None
    for a in range(0, len(conn), 20000):
        c = conn[a:a + 20000]
        Dc = D if D.ndim == 2 else D[a:a + 20000]
        ke = np.zeros((len(c), nd, nd))
        if kind == "hex":
            for g in _G / math.sqrt(3):
                B, det = hexB(X, c, g)
                ke += np.matmul(np.transpose(B, (0, 2, 1)), np.matmul(Dc, B)) * np.abs(det)[:, None, None]
        else:
            gl, vol = T._grad_bary(X[c[:, :4]])
            for L in T._GP4:
                B = T._B_at(gl, L)
                ke += np.matmul(np.transpose(B, (0, 2, 1)), np.matmul(Dc, B)) * (vol / 4)[:, None, None]
        d = (3 * c[:, :, None] + np.arange(3)).reshape(len(c), nd)
        k = sp.coo_matrix((ke.ravel(), (np.repeat(d, nd, 1).ravel(), np.tile(d, (1, nd)).ravel())), shape=(n, n)).tocsr()
        K = k if K is None else K + k
    return K


class Solver:
    """K with some dofs held, factorised once (MKL PARDISO, symmetric positive definite)."""

    def __init__(self, K, held):
        from pypardiso import PyPardisoSolver
        self.free = np.setdiff1d(np.arange(K.shape[0]), held)
        self.n = K.shape[0]
        self.A = sp.triu(K[self.free][:, self.free], format="csr")
        self.A.sort_indices()
        self.ps = PyPardisoSolver(mtype=2)
        self.ps.factorize(self.A)

    def __call__(self, F, rows=None):
        """u for the columns of F (dense or sparse); with rows (sparse), rows @ u only, in batches."""
        out = []
        for a in range(0, F.shape[1], 128):
            f = F[:, a:a + 128]
            f = np.asfortranarray((f.toarray() if sp.issparse(f) else np.asarray(f))[self.free])
            u = np.zeros((self.n, f.shape[1]))
            u[self.free] = self.ps.solve(self.A, f).reshape(f.shape)
            out.append(u if rows is None else rows @ u)
        return np.hstack(out)

    def close(self):
        self.ps.free_memory(everything=True)


def rigid(X):
    r, R = X - np.array([11.0, 0, 0]), np.zeros((3 * len(X), 6))
    for k in range(3):
        R[k::3, k] = 1
    R[0::3, 4], R[0::3, 5], R[1::3, 3], R[1::3, 5], R[2::3, 3], R[2::3, 4] = r[:, 2], -r[:, 1], -r[:, 2], r[:, 0], r[:, 1], -r[:, 0]
    return R


# ------------------------------------------------------------------------------------------------------- the limb as a body


def limb_loads(X, xs, sec, Q, state):
    """pocket.py's loads as columns: [axle force of that state, 1 N mm of twist]."""
    F = P.STATES[state][1]
    V, N, L = TIP_DIRS["brace"]
    v, n = 0.5 * V / L * F, 0.5 * N / L * F
    x1, x2, zc = 22.0, 30.0, 7.0
    b = (-P.PY * n - (x1 - P.PX) * v) / (x2 - x1)
    f = np.zeros((3 * len(X), 2))
    n2 = len(sec)
    wx = np.gradient(xs)
    wx[[0, -1]] = np.diff(xs)[[0, -1]] / 2
    top = np.where((sec[:, 0] > HL - 1e-6) & (abs(sec[:, 1]) < 12.51))[0]
    wt = np.interp(sec[top, 1], np.sort(sec[top, 1]), np.gradient(np.sort(sec[top, 1])))

    def strip(xc, Fy):
        w = np.outer(wx * (abs(xs - xc) <= 1.6 + 1e-6), wt)
        # the strip's nodes needn't sit evenly round xc: a line in x puts the resultant exactly there
        m0, m1, m2 = w.sum(), (w.sum(1) * (xs - xc)).sum(), (w.sum(1) * (xs - xc) ** 2).sum()
        w = w * (1 - (m1 / m2) * (xs - xc))[:, None]
        w *= Fy / w.sum() if m0 else 0
        for i in np.where(w.any(1))[0]:
            f[3 * (i * n2 + top) + 1, 0] += w[i]
    strip(x1, -(v - b))
    strip(x2, -b)
    ar = np.zeros(n2)                                    # end face: area per section node
    p = sec[Q]
    np.add.at(ar, Q.ravel(), np.repeat(0.5 * abs((p[:, 2, 0] - p[:, 0, 0]) * (p[:, 3, 1] - p[:, 1, 1]) - (p[:, 3, 0] - p[:, 1, 0]) * (p[:, 2, 1] - p[:, 0, 1])), 4) / 4)
    end = 3 * ((len(xs) - 1) * n2 + np.arange(n2))
    f[end, 0] = -n * ar / ar.sum()
    f[end, 1] = ar * sec[:, 1] / (ar * sec[:, 1] ** 2).sum()          # turning about y, + forward on the +z half, as pocket.py's
    return f, dict(v=v, n=n, b=b)


def build_limb(k, mat):
    f = WORK / f"limb_{mat}_{int(100 * k)}.npz"
    if f.exists():
        return dict(np.load(f))
    X, hexa, xs, sec, Q = limb_mesh(k)
    n2 = len(sec)
    K = assemble(X, hexa, stiffness(LIMB[mat]), "hex")
    # outline of the section, in order, with its outward normal and the length each node stands for
    e = np.vstack([Q[:, [i, (i + 1) % 4]] for i in range(4)])
    e = e[e[:, 0] != e[:, 1]]
    u, c = np.unique(np.sort(e, 1), axis=0, return_counts=True)
    rim = u[c == 1]
    cz = np.clip(sec[:, 1], -12.5, 12.5)
    ln = np.linalg.norm(sec[rim[:, 0]] - sec[rim[:, 1]], axis=1)
    lr = np.zeros(n2)
    np.add.at(lr, rim.ravel(), np.repeat(ln / 2, 2))
    ed = np.unique(rim)
    nrm = np.column_stack([sec[ed, 0], sec[ed, 1] - cz[ed]])
    nrm /= np.linalg.norm(nrm, axis=1)[:, None]
    wx = np.gradient(xs)
    ix = np.where((xs > 3.45) & (xs < XM + 0.01))[0]
    node = (ix[:, None] * n2 + ed).ravel()
    normal = np.column_stack([np.zeros(len(node)), np.tile(nrm, (len(ix), 1))])
    area = np.outer(wx[ix], lr[ed]).ravel()
    ar = np.zeros(n2)
    p = sec[Q]
    np.add.at(ar, Q.ravel(), np.repeat(0.5 * abs((p[:, 2, 0] - p[:, 0, 0]) * (p[:, 3, 1] - p[:, 1, 1]) - (p[:, 3, 0] - p[:, 1, 0]) * (p[:, 2, 1] - p[:, 0, 1])), 4) / 4)
    inner = np.where(np.hypot(sec[:, 0], sec[:, 1] - cz) < HL - 0.4)[0]        # the end face inside its 0.4 chamfer
    node = np.r_[node, inner]
    normal = np.vstack([normal, np.tile([-1.0, 0, 0], (len(inner), 1))])
    area = np.r_[area, ar[inner]]
    nc = len(node)
    B = sp.csr_matrix((normal.ravel(), ((3 * node[:, None] + np.arange(3)).ravel(), np.repeat(np.arange(nc), 3))), shape=(3 * len(X), nc))
    near = lambda q: int(np.argmin(np.linalg.norm(X - q, axis=1)))  # noqa: E731
    a, b, c_ = near([XL, 0, -10]), near([XL, 0, 10]), near([26, 0, 0])
    held = [3 * a, 3 * a + 1, 3 * a + 2, 3 * b, 3 * b + 1, 3 * c_ + 1]          # just enough to hold it; carries nothing in balance
    s = Solver(K, held)
    loads = {q: limb_loads(X, xs, sec, Q, q)[0] for q in P.STATES}
    C = s(B, rows=B.T.tocsr())
    U = {q: s(loads[q], rows=B.T.tocsr()) for q in loads}
    s.close()
    R = rigid(X)
    out = dict(C=C.astype(np.float64), node=node, x=X[node], n=normal, area=area, R=B.T @ R, **{f"u_{q}": U[q] for q in U}, **{f"r_{q}": R.T @ loads[q] for q in loads}, size=len(X))
    WORK.mkdir(parents=True, exist_ok=True)
    np.savez(f, **out)
    return out


# ------------------------------------------------------------------------------------------------------ the clamp as a body


def clamp_mesh(shape, h):
    import gmsh

    gmsh.initialize()
    gmsh.option.setNumber("General.Terminal", 0)
    occ = gmsh.model.occ
    if shape == "old":
        v = [q for q in occ.importShapes(str(NOW)) if q[0] == 3]
        # the plastic spacer as a plain block without its screw holes (POM, 4 MPa in pocket.json): it only ties the two walls together
        occ.fragment(v, [(3, occ.addBox(0.6, -H, 15.1, 18.8, 2 * H, 6.9))])
    else:
        clamp(occ)
    occ.synchronize()
    fs = []
    for x0, x1, y0, y1, z0, z1, q in ((3, 21, -2.6, 2.6, -15.2, 15.3, h), (12, 21, -4.2, -2.4, -14, 14.5, 0.6 * h), (6, 14, -8, -4.5, -17.2, -8.8, h)):
        b = gmsh.model.mesh.field.add("Box")
        for n, w in zip(("VIn", "VOut", "XMin", "XMax", "YMin", "YMax", "ZMin", "ZMax", "Thickness"), (q, 2.2, x0, x1, y0, y1, z0, z1, 3.0)):
            gmsh.model.mesh.field.setNumber(b, n, w)
        fs.append(b)
    m = gmsh.model.mesh.field.add("Min")
    gmsh.model.mesh.field.setNumbers(m, "FieldsList", fs)
    gmsh.model.mesh.field.setAsBackgroundMesh(m)
    for o, w in (("MeshSizeFromPoints", 0), ("MeshSizeFromCurvature", 0), ("MeshSizeExtendFromBoundary", 0), ("Algorithm3D", 1 if shape == "old" else 10), ("SecondOrderLinear", 1)):
        gmsh.option.setNumber("Mesh." + o, w)
    gmsh.model.mesh.generate(3)
    gmsh.model.mesh.setOrder(2)
    tag, X, _ = gmsh.model.mesh.getNodes()
    ix = np.zeros(int(tag.max()) + 1, int)
    ix[tag.astype(int)] = np.arange(len(tag))
    T, body = [], []
    for _, t in gmsh.model.getEntities(3):
        ty, _, c = gmsh.model.mesh.getElements(3, t)
        if 11 not in list(ty):
            raise RuntimeError("a body was left without a mesh")
        c = ix[c[list(ty).index(11)].astype(int)].reshape(-1, 10)
        T.append(c)
        zc = X.reshape(-1, 3)[c[:, :4]].mean((0, 1))[2]
        body.append(np.full(len(c), int(shape == "old" and zc > 14.5)))
    gmsh.finalize()
    X, T, body = X.reshape(-1, 3), np.vstack(T)[:, [0, 1, 2, 3, 4, 5, 6, 7, 9, 8]], np.concatenate(body)    # gmsh's last two mid nodes swapped
    used = np.unique(T)
    m = np.full(len(X), -1)
    m[used] = np.arange(len(used))
    return X[used], m[T], body


def length_of(x, n):
    """Running length round the 30 x 5 outline: axle-side flat -12.5..12.5, free end's round to 20.35, far flat to 45.35, cam-side round -20.35..-12.5."""
    ang, cz = np.arctan2(n[:, 2], -n[:, 1]), np.clip(x[:, 2], -12.5, 12.5)
    far = HL * math.pi + 12.5 + (12.5 - cz)
    s = np.where(ang > 1e-9, 12.5 + HL * ang, np.where(ang < -1e-9, -12.5 + HL * ang, cz))
    return np.where(abs(ang) > math.pi - 1e-6, far, s)


def grid():
    """Where the clamp's own give is worked out: a regular grid on the pocket's surface, plus its floor. Limb points between them are interpolated."""
    lin = lambda *b: np.unique(np.concatenate([np.linspace(p, q, n + 1) for p, q, n in b]).round(6))  # noqa: E731
    gx = lin((3.4, 12.6, 8), (12.6, 15.4, 4), (15.4, 20.0, 8))
    r = HL * math.pi
    gs = lin((-12.5 - r, -12.5, 12), (-12.5, -10.5, 4), (-10.5, 10.5, 18), (10.5, 12.5, 4), (12.5, 12.5 + r, 12), (12.5 + r, 37.5 + r, 16))
    ex, es = np.repeat(gx, len(gs)), np.tile(gs, len(gx))
    a = np.where(es > 12.5, np.minimum((es - 12.5) / HL, math.pi), np.where(es < -12.5, (es + 12.5) / HL, 0.0))
    n = np.column_stack([0 * a, -np.cos(a), np.sin(a)])
    cz = np.where(es > 12.5 + r, 12.5 - (es - 12.5 - r), np.clip(es, -12.5, 12.5))
    x = np.column_stack([ex, HL * n[:, 1], cz + HL * n[:, 2]])
    fy, fz = np.array([-2.0, 0.0, 2.0]), np.linspace(-14, 14, 15)
    fx = np.column_stack([np.full(45, X0), np.repeat(fy, 15), np.tile(fz, 3)])
    return gx, gs, fy, fz, np.vstack([x, fx]), np.vstack([n, np.tile([-1.0, 0, 0], (45, 1))])


def _hat(g, v):
    v = np.clip(v, g[0], g[-1])
    i = np.clip(np.searchsorted(g, v, side="right") - 1, 0, len(g) - 2)
    t = (v - g[i]) / (g[i + 1] - g[i])
    return i, t


def on_limb(L, C):
    """The clamp's give at the limb's own contact points."""
    gx, gs, fy, fz, q, _ = grid()
    side = abs(L["n"][:, 0]) < 0.5
    s = length_of(L["x"], L["n"])
    n0, rows, cols, vals = len(gx) * len(gs), [], [], []
    for m, (g1, g2, a, b, o) in {1: (gx, gs, L["x"][:, 0], s, 0), 0: (fy, fz, L["x"][:, 1], L["x"][:, 2], n0)}.items():
        i = np.where(side == bool(m))[0]
        (i1, t1), (i2, t2) = _hat(g1, a[i]), _hat(g2, b[i])
        for d1, w1 in ((0, 1 - t1), (1, t1)):
            for d2, w2 in ((0, 1 - t2), (1, t2)):
                rows.append(i), cols.append(o + (i1 + d1) * len(g2) + i2 + d2), vals.append(w1 * w2)
    W = sp.csr_matrix((np.concatenate(vals), (np.concatenate(rows), np.concatenate(cols))), shape=(len(s), len(q)))
    c = np.where((C["off"] < 0.6)[:, None] & (C["off"] < 0.6)[None], C["C"], 0)
    bad = W @ (C["off"] >= 0.6).astype(float)
    return dict(C=W @ (W @ c).T, off=np.where((bad > 0.01) | (side & (L["x"][:, 0] > 19.5)), 99, 0.0), size=C["size"])


def build_clamp(shape, h):
    f = WORK / f"clampg_{shape}_{int(100 * h)}.npz"
    if f.exists():
        return dict(np.load(f))
    L = dict(zip("xn", grid()[4:]))
    from px2_twin.sims.carriage_statics import fe_tet10 as T
    from scipy.spatial import cKDTree
    X, tet, body = clamp_mesh(shape, h)
    D = np.stack([T._iso_D(*ALU), T._iso_D(2800.0, 0.35)])[body]
    K = assemble(X, tet, D, "tet")
    bf = T.boundary_faces(T.Mesh(X, tet, 0))
    c = X[bf[:, :3]].mean(1)
    bore = bf[(abs(np.hypot(c[:, 0] - P.PX, c[:, 1] - P.PY) - P.RB) < 0.06) & (c[:, 0] > 6.5) & (c[:, 0] < 13.5) & (c[:, 1] > -7.7) & (c[:, 1] < -4.5) & (c[:, 2] > -17.1) & (c[:, 2] < -8.9)]
    held = np.unique(bore)
    assert len(held) > 100
    # where the limb's contact points meet the pocket's surface: the nearest point, weights by its six-node face
    fn = np.cross(X[bf[:, 1]] - X[bf[:, 0]], X[bf[:, 2]] - X[bf[:, 0]])
    fn /= np.linalg.norm(fn, axis=1)[:, None]
    q, nq = L["x"].copy(), L["n"]
    side = np.abs(nq[:, 0]) < 0.5
    q[side] += 0.05 * nq[side]
    q[:, 2] += 0.05
    tree = cKDTree(c)
    _, near = tree.query(q, k=40)
    rows, cols, vals, off = [], [], [], np.zeros(len(q))
    for i in range(len(q)):
        best = None
        for t in near[i]:
            a, b, d = X[bf[t, :3]]
            e1, e2, w = b - a, d - a, q[i] - a
            if abs(fn[t] @ nq[i]) < 0.6:
                continue
            g = np.array([[e1 @ e1, e1 @ e2], [e1 @ e2, e2 @ e2]])
            l1, l2 = np.linalg.solve(g, [w @ e1, w @ e2])
            l = np.clip([1 - l1 - l2, l1, l2], 0, 1)
            l /= l.sum()
            r = np.linalg.norm(l @ X[bf[t, :3]] - q[i])
            if best is None or r < best[0]:
                best = (r, t, l)
        if best is None:
            off[i] = 99
            continue
        off[i], t, l = best
        w = T._N6(l[1], l[2])
        for j, nd in enumerate(bf[t]):
            rows += [3 * nd, 3 * nd + 1, 3 * nd + 2]
            cols += [i] * 3
            vals += list(w[j] * nq[i])
    B = sp.csr_matrix((vals, (rows, cols)), shape=(3 * len(X), len(q)))
    s = Solver(K, (3 * held[:, None] + np.arange(3)).ravel())
    C = s(B, rows=B.T.tocsr())
    s.close()
    out = dict(C=C, off=off, size=len(X))
    np.savez(f, **out)
    return out


# ------------------------------------------------------------------------------------------------------------- gap and contact


def gap(L, old=False, play=0.10, crown=None, relief=None, steps=None, lead=None, mouth=1.5, wrap=True, zplay=None):
    """Free distance from each contact point of the centred limb to the pocket, along the limb's outward normal.
    crown (x0, depth where the mouth's round begins): the wall falls away on a round from x0, all round the pocket's outline (wrap), only by its two
    end rounds moving apart along the limb's width (wrap 'ends'), or on the axle-side wall only. relief (z0, depth): it also falls away from z0 to the end round.
    steps: the crown cut in flats of that length along x, as an end mill leaves it. lead (x0, R): LIMBCLAMP-ONE's failed R20 opening, all round."""
    x, n, xe = L["x"], L["n"], 20.0 - mouth
    side = abs(n[:, 0]) < 0.5
    g = np.zeros(len(x))
    g[side] = play / 2
    if zplay is not None:                           # play along the limb's width, when it isn't the same as across
        g[side] += (zplay - play) / 2 * abs(n[side, 2])
    if old:                                         # open slot: only the two flats, then the plastic spacer's face
        e = side & (x[:, 2] > 12.5 + 1e-6)
        ny, nz = abs(n[e, 1]), n[e, 2]
        g[e] = np.minimum((H - abs(x[e, 1])) / np.maximum(ny, 1e-3), np.where(nz > 0.8, (15.10 - 0.05 - x[e, 2]) / np.maximum(nz, 0.1), 9))
    xx = x[:, 0]
    if lead:
        g[side] += np.where(xx > lead[0], lead[1] - np.sqrt(np.maximum(lead[1] ** 2 - (xx - lead[0]) ** 2, 0)), 0)[side]
    else:
        g[side] += np.where(xx > xe, mouth - np.sqrt(np.maximum(mouth**2 - np.minimum(xx - xe, mouth) ** 2, 0)), 0)[side]
    low = side & (n[:, 1] < -1e-6)
    if crown:
        x0, d = crown
        R = ((xe - x0) ** 2 + d**2) / (2 * d)
        s = xx if not steps else np.where(xx > x0, x0 + np.floor((xx - x0) / steps + 1e-6) * steps, xx)     # each flat at the depth of its inner end: metal left on
        c = np.maximum(s - x0, 0) ** 2 / (2 * R)
        if wrap == "ends":
            m = g[side] - play / 2                  # the mouth's own round stays where it is: whichever is deeper
            g[side] = play / 2 + np.maximum(m, (c * abs(n[:, 2]))[side])
        elif wrap:
            g[side] += c[side]
        else:
            g[low] += (c * abs(n[:, 1]))[low]
    if relief:
        z0, d = relief
        for zz, end in ((x[:, 2], ZB), (-x[:, 2], -ZA)):
            g[low] += (d * np.clip((zz - z0) / (end - z0), 0, 1) ** 2 * abs(n[:, 1]))[low]
    return g


def contact(L, C, g, state, twist=None, mu=0.0, scale=1.0, push=1.0):
    """Pressures >= 0 with no overlap, limb in balance. Friction only as a bound: with mu, the floor and the axle-side wall
    rub sideways (z) in opposite senses and take that couple off the twist, which otherwise ends on the pocket's end rounds and one half of the floor."""
    My = {"shot": 10361.0, "dry": 22370.0}[state] if twist is None else twist
    w = np.array([scale * push, My * scale])
    u0, r = L[f"u_{state}"] @ w, L[f"r_{state}"] @ w
    out = _solve(L, C, g, u0, r)
    if mu:
        fl, low = L["n"][:, 0] < -0.5, (abs(L["n"][:, 0]) < 0.5) & (L["n"][:, 1] < -0.5)
        base = r
        for _ in range(3):
            p = out[0]
            Nf = p[fl].sum()
            xw = (p * L["x"][:, 0])[low].sum() / p[low].sum()
            r = base + np.array([0, 0, 0, 0, -math.copysign(min(mu * min(Nf, p[low].sum()) * (xw - 3.0), abs(My * scale)), My), 0])
            out = _solve(L, C, g, u0, r)
    return out


def _solve(L, C, g, u0, r):
    A, R, n = L["C"] + C["C"], L["R"], len(g)
    ok = C["off"] < 0.6
    p, q, act, tot = np.zeros(n), np.zeros(6), np.zeros(n, bool), 0
    unit = np.diag([1, 1, 1, 100.0, 100.0, 100.0])      # springs that hold the limb in the middle at first, then let go to nothing
    for k in 1e5 / 8.0 ** np.arange(8):               # the last, 0.05 N per mm, carries nothing
        seen = {}
        for it in range(200):
            a = np.where(act)[0]
            M = np.block([[A[np.ix_(a, a)], -R[a]], [-R[a].T, -k * unit]])
            s = np.linalg.solve(M, np.r_[u0[a] - g[a], -r])
            p[:] = 0
            p[a], q = s[:len(a)], s[len(a):]
            over = u0 - A @ p + R @ q - g
            new = ok & np.where(act, p > 0, over > 1e-9)
            if (new == act).all():
                break
            h = hash(new.tobytes())
            if h in seen or it > 60:                     # going round in circles: change only the worst third
                d = np.where(new != act)[0]
                bad = np.where(act[d], -p[d] / max(p.max(), 1e-9), over[d] / max(over.max(), 1e-12))
                d = d[np.argsort(bad)[: len(d) * 2 // 3]] if len(d) > 1 else d[:0]
                new[d] = act[d]
            seen[h] = it
            act = new
        else:
            raise RuntimeError(f"no settling at k {k}")
        tot += it + 1
    return p, q, tot


def windows(L, p, size):
    """Highest mean over a size x size window anywhere on the limb's sides, laid out flat; with its place and part of the outline."""
    from scipy.interpolate import RegularGridInterpolator
    from scipy.ndimage import uniform_filter
    side = abs(L["n"][:, 0]) < 0.5
    x, n, pr = L["x"][side], L["n"][side], (p / L["area"])[side]
    s = length_of(x, n)
    xs, su = np.unique(x[:, 0].round(6)), np.unique(s.round(5))
    G = np.zeros((len(xs), len(su)))
    G[np.searchsorted(xs, x[:, 0].round(6)), np.searchsorted(su, s.round(5))] = pr
    d = 0.05
    gx, gs = np.arange(xs[0], xs[-1], d), np.arange(su[0], su[-1], d)
    Z = RegularGridInterpolator((xs, su), G)(np.stack(np.meshgrid(gx, gs, indexing="ij"), -1))
    W = uniform_filter(Z, round(size / d), mode="constant")
    return W, gx, gs


SPOTS = {"mouth": lambda s: abs(s) <= 10, "free end": lambda s: (s > 10) & (s < 17), "cam side": lambda s: (s < -10), "far wall": lambda s: s >= 17}


def report(L, p, q, C=None):
    o = {}
    side = abs(L["n"][:, 0]) < 0.5
    for size in (1.0, 0.5, 2.0):
        W, gx, gs = windows(L, p, size)
        i, j = np.unravel_index(np.argmax(W), W.shape)
        o[f"mean_{size:g}mm"] = dict(MPa=round(float(W.max()), 1), x=round(float(gx[i]), 1), s=round(float(gs[j]), 1), **{k: round(float(W[:, f(gs)].max()), 1) for k, f in SPOTS.items()})
    pk = (p / L["area"]) * side
    o["node_peak_MPa"] = round(float(pk.max()), 1)
    o["node_at"] = L["x"][int(pk.argmax())].round(2).tolist()
    low = side & (L["n"][:, 1] < -0.5)
    o["axle_wall_N"] = round(float(p[low].sum()), 0)
    o["axle_wall_centre_x"] = round(float((p * L["x"][:, 0])[low].sum() / p[low].sum()), 2)
    o["end_rounds_push_z_N"] = round(float((p * L["n"][:, 2])[side].sum()), 0)
    if C is not None:                               # the clamp's own movement, from how its pocket moved, taken off
        qc = np.linalg.lstsq(L["R"], C["C"] @ p, rcond=None)[0]
        o["limb_turn_in_clamp_deg"] = np.degrees(q[3:] - qc[3:]).round(3).tolist()
    return o


def from_ccx(key):
    """The same means read from a CalculiX run of pocket.py, on the limb's sides laid out flat."""
    from scipy.interpolate import LinearNDInterpolator
    from scipy.ndimage import uniform_filter

    from px2_twin.sims.carriage_statics import fe_tet10 as T
    from tools import fe
    f = fe.load(key).fields()
    X, tet, body = f["nodes"], f["tets"], f["body"]
    i = np.unique(T.boundary_faces(T.Mesh(X, tet[body == 1], 0)))
    x, pr = X[i], np.nan_to_num(f["cpress"])[i]
    lim = x[:, 0] < 21                                   # the limb leans in its play: found again from its own middle line
    x, pr = x[lim], pr[lim]
    A = np.column_stack([np.ones(len(x)), x[:, 0]])
    flat = abs(x[:, 2]) < 11
    up = flat & (x[:, 1] > np.median(x[flat, 1]))
    lo = flat & ~up & (x[:, 0] > 4)
    up &= x[:, 0] > 4
    c1, c2 = (np.linalg.lstsq(A[m], x[m, 1], rcond=None)[0] for m in (up, lo))
    y = x[:, 1] - A @ (c1 + c2) / 2
    z = x[:, 2] - (x[:, 2].max() + x[:, 2].min()) / 2
    cz = np.clip(z, -12.5, 12.5)
    n = np.column_stack([0 * y, np.where(abs(z) < 12.5, np.sign(y) * HL, y), z - cz])
    nn = np.linalg.norm(n, axis=1)
    ok = (nn > HL - 0.12) & (x[:, 0] > 3.6)
    n, s = n[ok] / nn[ok, None], None
    s = length_of(np.column_stack([x[ok, 0], y[ok], z[ok]]), n)
    d = 0.05
    gx, gs = np.arange(3.7, 20.5, d), np.arange(-20.0, 45.0, d)
    Z = np.nan_to_num(LinearNDInterpolator(np.column_stack([x[ok, 0], s]), pr[ok])(np.stack(np.meshgrid(gx, gs, indexing="ij"), -1)))
    o = {}
    for size in (1.0, 0.5, 2.0):
        W = uniform_filter(Z, round(size / d), mode="constant")
        a, b = np.unravel_index(np.argmax(W), W.shape)
        o[f"mean_{size:g}mm"] = dict(MPa=round(float(W.max()), 1), x=round(float(gx[a]), 1), s=round(float(gs[b]), 1), **{k: round(float(W[:, fn(gs)].max()), 1) for k, fn in SPOTS.items()})
    o["node_peak_MPa"] = round(float(pr[ok].max()), 1)
    low = abs(gs) <= 12.5
    o["axle_wall_N"] = round(float(Z[:, low].sum() * d * d))
    return o


def shear(k, mat, L, runs):
    """Shear on the planes along the fibres (it splits the limb lengthwise), 1 mm mean and peak brick, inside the clamp and just outside. runs: name -> (state, p, twist)."""
    X, hexa, xs, sec, Q = limb_mesh(k)
    D = stiffness(LIMB[mat])
    near = lambda q: int(np.argmin(np.linalg.norm(X - q, axis=1)))  # noqa: E731
    a, b, c_ = near([XL, 0, -10]), near([XL, 0, 10]), near([26, 0, 0])
    s = Solver(assemble(X, hexa, D, "hex"), [3 * a, 3 * a + 1, 3 * a + 2, 3 * b, 3 * b + 1, 3 * c_ + 1])
    F = []
    for st, p, tw in runs.values():
        f = limb_loads(X, xs, sec, Q, st)[0] @ np.array([1.0, tw])
        for j in range(3):
            np.add.at(f, 3 * L["node"] + j, -p * L["n"][:, j])
        F.append(f)
    U = s(np.column_stack(F))
    s.close()
    B, det = hexB(X, hexa, np.zeros(3))
    c, V = X[hexa].mean(1), 8 * abs(det)
    m = (c[:, 0] > 5) & (c[:, 0] < 21)                    # clear of the floor's rim and of the load strips
    from scipy.spatial import cKDTree
    tree, idx = cKDTree(c[m]), np.where(m)[0]
    near_ = tree.query_ball_point(c[m], 0.62)             # a ball of 1 mm3
    out = {}
    for i, n in enumerate(runs):
        e = np.einsum("eij,ej->ei", B, U[:, i].reshape(-1, 3)[hexa].reshape(len(hexa), 24)) @ D
        t = e[:, [3, 5]]
        pk = np.hypot(*t[m].T)
        w = V[m]
        mean = np.array([np.hypot(*((t[idx[q]] * w[q, None]).sum(0) / w[q].sum())) for q in near_])
        j = int(np.argmax(mean))
        out[n] = dict(mean_1mm3_MPa=round(float(mean.max()), 1), at=c[idx[j]].round(1).tolist(), peak_brick_MPa=round(float(pk.max()), 1))
    return out


OUT = HERE / "press.json"
# pocket.py's CalculiX runs that this model is held against: same limb (one stiffness in every direction), friction 0.15
CCX = {"new:dry:0.7": ("one-piece", "iso", {}), "new:dry": ("one-piece", "iso", {}), "old:dry": ("today", "iso", {}), "lead:dry": ("one-piece", "iso", dict(lead=(15.0, 20.0))),
       "new:dry:E12": ("one-piece", "iso12", {})}
# today: slot and plastic spacer; one-piece: LIMBCLAMP-ONE's pocket; crowned: that pocket opening all round towards the mouth; opened: only its two ends
SHAPES = {"today": ("old", {}), "one-piece": ("new", {}), "crowned": ("new", dict(crown=(11.0, 0.10), mouth=1.4)), "opened": ("new", dict(crown=(11.0, 0.10), wrap="ends"))}
BASE = dict(k=1.0, mat="nom", h=1.4)


def cases():
    out = []
    for n in SHAPES:
        for st in ("dry", "shot"):
            for mu in (0.0, 0.15):
                out += [(f"{n}|{st}|mu {mu}", n, st, dict(mu=mu), {}, BASE), (f"{n}|{st}|mu {mu}|fine", n, st, dict(mu=mu), {}, dict(BASE, k=0.75))]
            out.append((f"{n}|{st}|mu 0.15|isotropic 37 GPa, as pocket.py", n, st, dict(mu=0.15), {}, dict(BASE, mat="iso")))
            for m in ("soft", "stiff"):
                out.append((f"{n}|{st}|mu 0.0|limb {m}", n, st, {}, {}, dict(BASE, mat=m)))
            for w, kw in (("half the twist", dict(twist={"shot": 5180.0, "dry": 11185.0}[st])), ("mu 0.3", dict(mu=0.3))):
                out.append((f"{n}|{st}|{w}", n, st, kw, {}, BASE))
            for pl in (0.05, 0.15):
                out.append((f"{n}|{st}|mu 0.0|play {pl}", n, st, {}, dict(play=pl), BASE))
    # the one-piece clamp is lighter and its first peak in the shot lower (docs/limbclamp_one/shot.json, 154 gr: axle 1766 -> 1460 N)
    for n in ("one-piece", "opened"):
        for mu in (0.0, 0.15):
            out.append((f"{n}|shot|mu {mu}|at its own load, x 0.827|fine", n, "shot", dict(mu=mu, scale=1460 / 1766), {}, dict(BASE, k=0.75)))
    for st in ("dry", "shot"):
        out.append((f"one-piece|{st}|mu 0.0|clamp fine", "one-piece", st, {}, {}, dict(BASE, h=1.0)))
        for n in ("crowned", "opened"):
            for d in (0.03, 0.05, 0.07, 0.12, 0.15):
                for mu in (0.0, 0.15):
                    out.append((f"{n}|{st}|mu {mu}|depth {d}", n, st, dict(mu=mu), dict(crown=(11.0, d)), BASE))
            out.append((f"{n}|{st}|mu 0.0|cut in 0.5 mm steps", n, st, {}, dict(steps=0.5), BASE))
        out.append((f"crowned|{st}|mu 0.0|axle-side wall only", "crowned", st, {}, dict(wrap=False), BASE))
        out.append((f"crowned|{st}|mu 0.0|and falling away before z 12.55 by 0.03", "crowned", st, {}, dict(relief=(9.5, 0.03)), BASE))
    return out


def main():
    d = json.loads(OUT.read_text(encoding="utf-8")) if OUT.exists() else {"label": "simulated", "cases": {}}
    L = C = key = ck = None
    todo = sorted((c for c in cases() if c[0] not in d["cases"]), key=lambda c: (c[5]["k"] != 1.0, c[5]["mat"] != "nom", c[5]["mat"], c[5]["h"] != 1.4, SHAPES[c[1]][0]))
    for name, n, st, kw, gkw, b in todo:
        if key != (b["k"], b["mat"]):
            L = C = ck = None
            key, L = (b["k"], b["mat"]), build_limb(b["k"], b["mat"])
        body, g = SHAPES[n]
        if ck != (body, b["h"]):
            C = None
            ck, C = (body, b["h"]), on_limb(L, build_clamp(body, b["h"]))
        p, q, _ = contact(L, C, gap(L, old=body == "old", **{**g, **gkw}), st, **kw)
        d["cases"][name] = report(L, p, q, C)
        OUT.write_text(json.dumps(d, indent=1) + "\n", encoding="utf-8", newline="\n")
        print(name, d["cases"][name]["mean_1mm"], flush=True)
    if "against_calculix" not in d:
        ref = json.loads((REPO / "docs/limbclamp_one/pocket.json").read_text(encoding="utf-8"))
        o = {"note": "CalculiX's pressures come from its nodes and add up to more than the load on a coarse mesh; scaled = brought back to this model's force on the axle-side wall"}
        for a, (n, mat, gk) in CCX.items():
            L = build_limb(1.0, mat)
            C = on_limb(L, build_clamp(SHAPES[n][0], 1.4))
            p, q, _ = contact(L, C, gap(L, old=n == "today", **gk), "dry", mu=0.15)
            m, r = from_ccx(ref[a]["key"]), report(L, p, q, C)
            f = r["axle_wall_N"] / m["axle_wall_N"]
            o[a] = dict(this_model={k: r["mean_1mm"][k] for k in SPOTS}, calculix={k: m["mean_1mm"][k] for k in SPOTS}, scaled={k: round(m["mean_1mm"][k] * f, 1) for k in SPOTS},
                        axle_wall_N=[r["axle_wall_N"], m["axle_wall_N"]], turn_deg=[r["limb_turn_in_clamp_deg"], ref[a]["spots"]["limb against clamp"]["turn_xyz_deg"]])
            print(a, o[a], flush=True)
        d["against_calculix"] = o
        OUT.write_text(json.dumps(d, indent=1) + "\n", encoding="utf-8", newline="\n")
    if "shear_along_fibres" not in d:
        L, runs = build_limb(1.0, "nom"), {}
        for n, (body, g) in SHAPES.items():
            C = on_limb(L, build_clamp(body, 1.4))
            for st, tw in (("dry", 22370.0), ("shot", 10361.0)):
                runs[f"{n}|{st}"] = (st, contact(L, C, gap(L, old=body == "old", **g), st)[0], tw)
        d["shear_along_fibres"] = shear(1.0, "nom", L, runs)
        OUT.write_text(json.dumps(d, indent=1) + "\n", encoding="utf-8", newline="\n")
        print(d["shear_along_fibres"], flush=True)


if __name__ == "__main__":
    main()
