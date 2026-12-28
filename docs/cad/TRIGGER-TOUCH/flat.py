"""TRIGGER-TOUCH: quick flat model of one mid arm: plane stress, thickness read from the layers (x along eye to crank, part mm turned as arm_geo).
Used to size the pocket; arm_fe.py is the 3D check. solve(layers) -> displacement per kN at points, crank travel, stress."""
import gmsh
import numpy as np
import scipy.sparse as sp
import shapely
from scipy.sparse.linalg import splu
from scipy.spatial import cKDTree

G3 = np.array([[1 / 6, 1 / 6], [2 / 3, 1 / 6], [1 / 6, 2 / 3]])


def mesh(area, h):
    gmsh.initialize()
    gmsh.option.setNumber("General.Terminal", 0)
    o = gmsh.model.geo
    area = shapely.simplify(area, 0.01)
    loops = []
    for r in [area.exterior, *area.interiors]:
        p = [o.addPoint(x, y, 0, h) for x, y in r.coords[:-1]]
        loops.append(o.addCurveLoop([o.addLine(p[i], p[(i + 1) % len(p)]) for i in range(len(p))]))
    o.addPlaneSurface(loops)
    o.synchronize()
    gmsh.option.setNumber("Mesh.MeshSizeExtendFromBoundary", 0)
    gmsh.option.setNumber("Mesh.MeshSizeMax", h)
    gmsh.model.mesh.generate(2)
    gmsh.model.mesh.setOrder(2)
    t, X, _ = gmsh.model.mesh.getNodes()
    X = X.reshape(-1, 3)[:, :2]
    ix = np.zeros(int(t.max()) + 1, int)
    ix[t.astype(int)] = np.arange(len(t))
    e = ix[gmsh.model.mesh.getElementsByType(9)[1].astype(int)].reshape(-1, 6)
    gmsh.finalize()
    use = np.unique(e)
    m = np.full(len(X), -1)
    m[use] = np.arange(len(use))
    return X[use], m[e]


def shape(r, s):
    q = 1 - r - s
    N = np.array([q * (2 * q - 1), r * (2 * r - 1), s * (2 * s - 1), 4 * q * r, 4 * r * s, 4 * s * q])
    dr = np.array([1 - 4 * q, 4 * r - 1, 0, 4 * (q - r), 4 * s, -4 * s])
    ds = np.array([1 - 4 * q, 0, 4 * s - 1, -4 * r, 4 * r, 4 * (q - s)])
    return N, dr, ds


def solve(layers, eye, crank, F=1000., h=0.7, E=71700., nu=.33):
    """layers: [(outline, thickness)] with the crank and eye holes open. The eye is held on its pin, the crank pulled away from it by F."""
    X, e = mesh(shapely.make_valid(shapely.union_all([g for g, _ in layers]).buffer(1e-3)), h)
    c = shapely.points(X[e[:, :3]].mean(1))
    t = sum(w * shapely.contains(g, c) for g, w in layers) + 1e-3
    D = E / (1 - nu**2) * np.array([[1, nu, 0], [nu, 1, 0], [0, 0, (1 - nu) / 2]])
    K = np.zeros((len(e), 12, 12))
    Bs = []
    for r, s in G3:
        _, dr, ds = shape(r, s)
        P = X[e]
        J = np.stack([np.einsum("i,nij->nj", dr, P), np.einsum("i,nij->nj", ds, P)], 1)
        det = np.linalg.det(J)
        d = np.linalg.solve(J, np.broadcast_to(np.stack([dr, ds]), (len(e), 2, 6)))
        B = np.zeros((len(e), 3, 12))
        B[:, 0, ::2] = B[:, 2, 1::2] = d[:, 0]
        B[:, 1, 1::2] = B[:, 2, ::2] = d[:, 1]
        K += np.einsum("nji,jk,nkl,n->nil", B, D, B, np.abs(det) / 6 * t)
        Bs.append(B)
    dof = np.stack([2 * e, 2 * e + 1], 2).reshape(len(e), 12)
    n = 2 * len(X)
    A = sp.csc_matrix((K.ravel(), (np.repeat(dof, 12, 1).ravel(), np.tile(dof, 12).ravel())), (n, n))
    u0 = np.subtract(crank, eye) / np.hypot(*np.subtract(crank, eye))
    a, b = np.hypot(*(X - eye).T), np.hypot(*(X - crank).T)
    eb, cb = np.where(a < a.min() + .03)[0], np.where(b < b.min() + .03)[0]
    big, f = 1e9, np.zeros(n)
    rows = []
    for k, ctr in [(eb, eye), (cb, crank)]:
        d = X[k] - ctr
        d /= np.hypot(*d.T)[:, None]
        side = d @ (u0 if ctr is crank else -u0)                     # the half of the bore the pin presses on
        k, d = k[side > .3], d[side > .3]
        if ctr is eye:
            rows += [(2 * i, 2 * i + 1, q) for i, q in zip(k, d)]
        else:
            w = np.maximum(d @ u0, 0)
            w /= (w * (d @ u0)).sum()
            f[2 * k] += F * w * d[:, 0]
            f[2 * k + 1] += F * w * d[:, 1]
            nrm = np.array([-u0[1], u0[0]])
            rows += [(2 * i, 2 * i + 1, nrm * .03) for i in cb]          # the crank pin keeps the arm from turning
    ii = np.array([[i, i, j, j] for i, j, _ in rows]).ravel()
    jj = np.array([[i, j, i, j] for i, j, _ in rows]).ravel()
    vv = np.array([[q[0] * q[0], q[0] * q[1], q[0] * q[1], q[1] * q[1]] for *_, q in rows]).ravel() * big
    A = A + sp.csc_matrix((vv, (ii, jj)), (n, n))
    u = splu(A).solve(f)
    U = u.reshape(-1, 2)
    s = np.stack([np.einsum("jk,nkl,nl->nj", D, B, u[dof]) for B in Bs], 1).mean(1)
    vm = np.sqrt(s[:, 0]**2 - s[:, 0] * s[:, 1] + s[:, 1]**2 + 3 * s[:, 2]**2)
    T = cKDTree(X)
    return dict(X=X, U=U, vm=vm, c=X[e[:, :3]].mean(1), t=t, at=lambda p: U[T.query(p)[1]], crank_out=float(U[cb].mean(0) @ u0), eye_shift=(U[eb].mean(0)).tolist())
