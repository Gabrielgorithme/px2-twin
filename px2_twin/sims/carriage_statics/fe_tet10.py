"""STR-16: small 3D linear-elastic FE for extruded (2.5D) plates. Quadratic tetrahedra (TET10).

Mesh: a 2D triangulation (Shewchuk's Triangle via the `triangle` package) of the plate section, with a local size
function, extruded through the thickness in `n_layers` equal layers; each prism is split into three tetrahedra with
the diagonal of every quad face chosen from the global vertex numbers (conforming); mid-edge nodes are added.
Straight-sided elements: the Jacobian is constant per element, the stiffness uses the 4-point degree-2 rule (exact).
Stress: evaluated at the 10 nodes of each element, then averaged per node ("averaged"), and kept per element
("unaveraged"). Units: mm, N, MPa.

Solver: scipy sparse direct (SuperLU) below `direct_max_dofs`, otherwise pyamg smoothed aggregation with the six
rigid-body modes, as a preconditioner for CG (rtol 1e-10).
"""

from __future__ import annotations

import math
from dataclasses import dataclass, field

import numpy as np
import scipy.sparse as sp
import scipy.sparse.linalg as spla
import triangle as tr
from shapely.geometry import Polygon

# ---------------------------------------------------------------------------------------------------- 2D meshing


def _resample_ring(pts: np.ndarray, size_fn, corner_deg: float = 15.0) -> np.ndarray:
    """Re-space a closed dense polyline at the local size, keeping its corners."""
    pts = np.asarray(pts, float)
    if np.allclose(pts[0], pts[-1]):
        pts = pts[:-1]
    n = len(pts)
    d_in = pts - np.roll(pts, 1, 0)
    d_out = np.roll(pts, -1, 0) - pts
    ang = np.degrees(np.abs(np.arctan2(d_in[:, 0] * d_out[:, 1] - d_in[:, 1] * d_out[:, 0],
                                       (d_in * d_out).sum(1))))
    corners = np.where(ang > corner_deg)[0]
    if len(corners) == 0:
        corners = np.array([0])
    out = []
    for ci in range(len(corners)):
        i0 = corners[ci]
        i1 = corners[(ci + 1) % len(corners)]
        idx = [(i0 + k) % n for k in range(((i1 - i0) % n or n) + 1)]
        seg = pts[idx]
        L = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(seg, axis=0), axis=1))])
        s = 0.0
        out.append(seg[0])
        while True:
            p = np.array([np.interp(s, L, seg[:, 0]), np.interp(s, L, seg[:, 1])])
            h = float(size_fn(p[None, :])[0])
            s_next = s + h
            if s_next >= L[-1] - 0.5 * h:
                break
            s = s_next
            out.append(np.array([np.interp(s, L, seg[:, 0]), np.interp(s, L, seg[:, 1])]))
    return np.array(out)


def mesh2d(poly: Polygon, size_fn, min_angle: float = 28.0, max_iter: int = 12):
    """Quality triangulation of `poly` with element size ~ size_fn(xy) (mm, edge length)."""
    rings = [poly.exterior] + list(poly.interiors)
    verts, segs, holes = [], [], []
    off = 0
    for k, ring in enumerate(rings):
        p = _resample_ring(np.array(ring.coords), size_fn)
        m = len(p)
        verts.append(p)
        segs.append(np.column_stack([np.arange(m) + off, (np.arange(m) + 1) % m + off]))
        off += m
        if k > 0:
            holes.append(np.array(Polygon(ring).representative_point().coords[0]))
    A = dict(vertices=np.vstack(verts), segments=np.vstack(segs))
    if holes:
        A["holes"] = np.array(holes)
    B = tr.triangulate(A, f"pq{min_angle}")
    for _ in range(max_iter):
        P, T = B["vertices"], B["triangles"]
        c = P[T].mean(1)
        h = size_fn(c)
        target = 0.433 * h**2
        e1, e2 = P[T[:, 1]] - P[T[:, 0]], P[T[:, 2]] - P[T[:, 0]]
        a = 0.5 * np.abs(e1[:, 0] * e2[:, 1] - e1[:, 1] * e2[:, 0])
        if np.all(a <= 1.15 * target):
            break
        B["triangle_max_area"] = np.minimum(target, a).astype(float)
        B = tr.triangulate(B, f"rpq{min_angle}a")
    return B["vertices"], B["triangles"]


# ---------------------------------------------------------------------------------------------- 3D extrusion


@dataclass
class Mesh:
    nodes: np.ndarray  # (N, 3): x, z (in-plane), s (thickness)
    tets: np.ndarray  # (E, 10): 4 corners then edges 01 12 20 03 13 23
    n_corner: int
    info: dict = field(default_factory=dict)


_EDGES = ((0, 1), (1, 2), (2, 0), (0, 3), (1, 3), (2, 3))


def extrude(P2: np.ndarray, T2: np.ndarray, thickness: float, n_layers: int) -> Mesh:
    nv = len(P2)
    zs = np.linspace(0.0, thickness, n_layers + 1)
    V = np.vstack([np.column_stack([P2, np.full(nv, z)]) for z in zs])
    T2s = np.sort(T2, axis=1)  # v0 < v1 < v2 (global numbers): conforming split rule
    tets = []
    for k in range(n_layers):
        b = T2s + k * nv
        t = b + nv
        v0, v1, v2 = b[:, 0], b[:, 1], b[:, 2]
        w0, w1, w2 = t[:, 0], t[:, 1], t[:, 2]
        tets += [np.column_stack([v0, v1, v2, w0]), np.column_stack([v1, v2, w0, w1]),
                 np.column_stack([v2, w0, w1, w2])]
    C = np.vstack(tets)
    # orientation
    x = V[C]
    vol = np.einsum("ij,ij->i", np.cross(x[:, 1] - x[:, 0], x[:, 2] - x[:, 0]), x[:, 3] - x[:, 0])
    neg = vol < 0
    C[neg, 1], C[neg, 2] = C[neg, 2].copy(), C[neg, 1].copy()
    # mid-edge nodes
    E = np.vstack([np.sort(C[:, list(e)], axis=1) for e in _EDGES])
    uniq, inv = np.unique(E, axis=0, return_inverse=True)
    inv = inv.reshape(6, -1).T
    mids = 0.5 * (V[uniq[:, 0]] + V[uniq[:, 1]])
    nodes = np.vstack([V, mids])
    tets10 = np.hstack([C, inv + len(V)])
    return Mesh(nodes=nodes, tets=tets10, n_corner=len(V),
                info=dict(n_tri2d=int(len(T2)), n_vert2d=int(nv), n_layers=int(n_layers)))


# ------------------------------------------------------------------------------------------------- element


def _dN_dL(L):
    """dN/dL_k for TET10 at barycentric point L (4,), returns (10, 4)."""
    G = np.zeros((10, 4))
    for i in range(4):
        G[i, i] = 4 * L[i] - 1
    for m, (a, b) in enumerate(_EDGES):
        G[4 + m, a] = 4 * L[b]
        G[4 + m, b] = 4 * L[a]
    return G


def _iso_D(E: float, nu: float) -> np.ndarray:
    lam = E * nu / ((1 + nu) * (1 - 2 * nu))
    mu = E / (2 * (1 + nu))
    D = np.zeros((6, 6))
    D[:3, :3] = lam
    D[np.arange(3), np.arange(3)] += 2 * mu
    D[3:, 3:] = np.eye(3) * mu
    return D


def _grad_bary(X):
    """X (E,4,3) corner coords -> gradients of barycentrics (E,4,3) and volumes (E,)."""
    J = np.stack([X[:, 1] - X[:, 0], X[:, 2] - X[:, 0], X[:, 3] - X[:, 0]], axis=1)  # rows = edge vectors
    Jinv = np.linalg.inv(J)  # columns are grad L1..L3
    g = np.empty((len(X), 4, 3))
    g[:, 1:, :] = np.transpose(Jinv, (0, 2, 1))
    g[:, 0, :] = -g[:, 1:, :].sum(1)
    vol = np.abs(np.linalg.det(J)) / 6.0
    return g, vol


def _B_at(gL, L):
    """B matrices (E,6,30) at barycentric point L, gL (E,4,3)."""
    dNdx = np.einsum("nk,ekj->enj", _dN_dL(L), gL)  # (E,10,3)
    Ee = len(gL)
    B = np.zeros((Ee, 6, 30))
    B[:, 0, 0::3] = dNdx[:, :, 0]
    B[:, 1, 1::3] = dNdx[:, :, 1]
    B[:, 2, 2::3] = dNdx[:, :, 2]
    B[:, 3, 0::3] = dNdx[:, :, 1]
    B[:, 3, 1::3] = dNdx[:, :, 0]
    B[:, 4, 1::3] = dNdx[:, :, 2]
    B[:, 4, 2::3] = dNdx[:, :, 1]
    B[:, 5, 0::3] = dNdx[:, :, 2]
    B[:, 5, 2::3] = dNdx[:, :, 0]
    return B


_a, _b = 0.5854101966249685, 0.1381966011250105
_GP4 = np.array([[_a, _b, _b, _b], [_b, _a, _b, _b], [_b, _b, _a, _b], [_b, _b, _b, _a]])
_NODE_L = np.vstack([np.eye(4)] + [0.5 * (np.eye(4)[a] + np.eye(4)[b]) for a, b in _EDGES])


def assemble_K(mesh: Mesh, E: float, nu: float, chunk: int = 20000) -> sp.csr_matrix:
    D = _iso_D(E, nu)
    ndof = 3 * len(mesh.nodes)
    K = None  # summed chunk by chunk: the full COO triplets of a 500k-dof mesh would take about 4 GB
    for c0 in range(0, len(mesh.tets), chunk):
        T = mesh.tets[c0:c0 + chunk]
        gL, vol = _grad_bary(mesh.nodes[T[:, :4]])
        Ke = np.zeros((len(T), 30, 30))
        for L in _GP4:
            B = _B_at(gL, L)
            Ke += np.matmul(np.transpose(B, (0, 2, 1)), np.matmul(D, B)) * (vol / 4.0)[:, None, None]
        dofs = (3 * T[:, :, None] + np.arange(3)[None, None, :]).reshape(len(T), 30)
        Kc = sp.coo_matrix((Ke.ravel(), (np.repeat(dofs, 30, axis=1).ravel().astype(np.int32),
                                          np.tile(dofs, (1, 30)).ravel().astype(np.int32))),
                           shape=(ndof, ndof)).tocsr()
        K = Kc if K is None else K + Kc
    K.sum_duplicates()
    return K


def nodal_stress(mesh: Mesh, u: np.ndarray, E: float, nu: float):
    """Stress at the element nodes. Returns (avg (N,6) nodal-averaged, elem (E,10,6) unaveraged)."""
    D = _iso_D(E, nu)
    T = mesh.tets
    gL, _ = _grad_bary(mesh.nodes[T[:, :4]])
    ue = u.reshape(-1, 3)[T].reshape(len(T), 30)
    sig_e = np.zeros((len(T), 10, 6))
    for n, L in enumerate(_NODE_L):
        B = _B_at(gL, L)
        sig_e[:, n, :] = np.matmul(np.matmul(D, B), ue[:, :, None])[:, :, 0]
    acc = np.zeros((len(mesh.nodes), 6))
    cnt = np.zeros(len(mesh.nodes))
    np.add.at(acc, T.ravel(), sig_e.reshape(-1, 6))
    np.add.at(cnt, T.ravel(), 1.0)
    return acc / np.maximum(cnt, 1)[:, None], sig_e


def von_mises(s: np.ndarray) -> np.ndarray:
    sx, sy, sz, txy, tyz, tzx = (s[..., i] for i in range(6))
    return np.sqrt(0.5 * ((sx - sy) ** 2 + (sy - sz) ** 2 + (sz - sx) ** 2) + 3 * (txy**2 + tyz**2 + tzx**2))


def principal(s: np.ndarray) -> np.ndarray:
    M = np.empty(s.shape[:-1] + (3, 3))
    M[..., 0, 0], M[..., 1, 1], M[..., 2, 2] = s[..., 0], s[..., 1], s[..., 2]
    M[..., 0, 1] = M[..., 1, 0] = s[..., 3]
    M[..., 1, 2] = M[..., 2, 1] = s[..., 4]
    M[..., 0, 2] = M[..., 2, 0] = s[..., 5]
    return np.linalg.eigvalsh(M)


# ------------------------------------------------------------------------------------------- boundary faces

_FACES = ((0, 1, 2, 4, 5, 6), (0, 1, 3, 4, 8, 7), (1, 2, 3, 5, 9, 8), (0, 2, 3, 6, 9, 7))


def boundary_faces(mesh: Mesh) -> np.ndarray:
    """(F, 6) node indices of 6-node boundary triangles (corners first, then mids 01 12 20)."""
    F = np.vstack([mesh.tets[:, list(f)] for f in _FACES])
    key = np.sort(F[:, :3], axis=1)
    _, idx, cnt = np.unique(key, axis=0, return_index=True, return_counts=True)
    return F[idx[cnt == 1]]


# 6-point degree-4 rule on the triangle
_TQ_W = np.array([0.223381589678011] * 3 + [0.109951743655322] * 3)
_TQ_P = np.array([[0.108103018168070, 0.445948490915965], [0.445948490915965, 0.108103018168070],
                  [0.445948490915965, 0.445948490915965], [0.816847572980459, 0.091576213509771],
                  [0.091576213509771, 0.816847572980459], [0.091576213509771, 0.091576213509771]])


def _N6(xi, eta):
    l1, l2 = xi, eta
    l0 = 1 - xi - eta
    return np.array([l0 * (2 * l0 - 1), l1 * (2 * l1 - 1), l2 * (2 * l2 - 1), 4 * l0 * l1, 4 * l1 * l2, 4 * l2 * l0])


def face_load(mesh: Mesh, faces: np.ndarray, weight_fn, F_vec) -> np.ndarray:
    """Consistent nodal loads (ndof,) for a traction of fixed direction whose magnitude is ∝ weight_fn(x),
    integrated over `faces` and scaled so that the resultant equals F_vec exactly."""
    ndof = 3 * len(mesh.nodes)
    X = mesh.nodes[faces]
    area2 = np.linalg.norm(np.cross(X[:, 1] - X[:, 0], X[:, 2] - X[:, 0]), axis=1)  # 2 * area (straight faces)
    fn = np.zeros(len(mesh.nodes))
    for w, (xi, eta) in zip(_TQ_W, _TQ_P):
        N = _N6(xi, eta)
        xg = np.einsum("n,fnk->fk", N, X)
        wt = weight_fn(xg) * w * 0.5 * area2
        np.add.at(fn, faces, wt[:, None] * N[None, :])
    tot = fn.sum()
    if tot <= 0:
        raise ValueError("empty load patch")
    f = np.zeros(ndof)
    for k in range(3):
        f[k::3] = fn / tot * F_vec[k]
    return f


# --------------------------------------------------------------------------------------------------- solve


def rigid_body_modes(nodes: np.ndarray) -> np.ndarray:
    n = len(nodes)
    B = np.zeros((3 * n, 6))
    c = nodes - nodes.mean(0)
    for k in range(3):
        B[k::3, k] = 1.0
    x, y, z = c[:, 0], c[:, 1], c[:, 2]
    B[0::3, 3], B[1::3, 3] = -y, x
    B[1::3, 4], B[2::3, 4] = -z, y
    B[0::3, 5], B[2::3, 5] = z, -x
    return B


def solve_fixed(K: sp.csr_matrix, f: np.ndarray, fixed: np.ndarray, nodes: np.ndarray,
                direct_max_dofs: int = 120000, rtol: float = 1e-10) -> tuple[np.ndarray, dict]:
    """Solve K u = f with u[fixed] = 0. Returns u and solver info."""
    ndof = K.shape[0]
    free = np.ones(ndof, bool)
    free[fixed] = False
    idx = np.where(free)[0]
    Kff = K[idx][:, idx].tocsr()
    ff = f[idx]
    u = np.zeros(ndof)
    info = dict(n_free=int(len(idx)))
    if len(idx) <= direct_max_dofs:
        u[idx] = spla.spsolve(Kff.tocsc(), ff, permc_spec="MMD_AT_PLUS_A")
        info["solver"] = "superlu"
    else:
        import pyamg

        Bm = rigid_body_modes(nodes)[idx]
        ml = pyamg.smoothed_aggregation_solver(Kff, B=Bm, symmetry="hermitian", strength="symmetric",
                                               max_coarse=2000)
        res = []
        x, it = spla.cg(Kff, ff, rtol=rtol, M=ml.aspreconditioner(cycle="V"), maxiter=2000,
                        callback=lambda xk: res.append(1))
        info.update(solver="pyamg-cg", iters=len(res), cg_info=int(it))
        if it != 0:
            raise RuntimeError(f"CG did not converge (info {it})")
        u[idx] = x
    r = K @ u - f
    info["rel_residual_free"] = float(np.linalg.norm(r[idx]) / max(np.linalg.norm(ff), 1e-30))
    return u, info


def _pyamg_ok() -> bool:
    """pyamg's compiled core can be refused by Windows Application Control (MSI, 2026-12-02); then the large solves
    use MKL PARDISO (Intel-signed DLLs) through pypardiso. Both are exact to the CG tolerance or better."""
    try:
        import pyamg  # noqa: F401

        return True
    except ImportError:
        return False


def _pardiso_spd(A: sp.csr_matrix, b: np.ndarray) -> np.ndarray:
    import pypardiso

    solver = pypardiso.PyPardisoSolver(mtype=2)  # real symmetric positive definite: upper triangle only
    U = sp.triu(A, format="csr")
    U.sort_indices()
    x = solver.solve(U, b)
    solver.free_memory(everything=True)
    return x


def solve_identity(K: sp.csr_matrix, f: np.ndarray, fixed: np.ndarray, nodes: np.ndarray, M=None,
                   direct_max_dofs: int = 60000, rtol: float = 1e-10):
    """Solve K u = f with u[fixed] = 0, keeping the full size (fixed rows and columns replaced by identity), so that
    a preconditioner built once can be reused when the fixed set changes a little (contact iterations).
    Returns (u, info, M)."""
    ndof = K.shape[0]
    keep = np.ones(ndof)
    keep[fixed] = 0.0
    Dk = sp.diags(keep)
    A = (Dk @ K @ Dk + sp.diags(1.0 - keep)).tocsr()
    b = f * keep
    info = {}
    if ndof <= direct_max_dofs:
        u = spla.spsolve(A.tocsc(), b, permc_spec="MMD_AT_PLUS_A")
        info["solver"] = "superlu"
    elif M == "pardiso" or not _pyamg_ok():
        u = _pardiso_spd(A, b)
        info["solver"] = "mkl-pardiso (SPD)"
        M = "pardiso"
    else:
        import pyamg

        if M is None:
            ml = pyamg.smoothed_aggregation_solver(A, B=rigid_body_modes(nodes), symmetry="hermitian",
                                                   strength="symmetric", max_coarse=2000)
            M = ml.aspreconditioner(cycle="V")
        cnt = []
        u, it = spla.cg(A, b, rtol=rtol, M=M, maxiter=3000, callback=lambda xk: cnt.append(1))
        if it != 0:
            raise RuntimeError(f"CG did not converge (info {it})")
        info.update(solver="pyamg-cg", iters=len(cnt))
    r = K @ u - f
    r[fixed] = 0.0
    info["rel_residual_free"] = float(np.linalg.norm(r) / max(np.linalg.norm(b), 1e-30))
    return u, info, M


def element_volume(mesh: Mesh) -> float:
    _, vol = _grad_bary(mesh.nodes[mesh.tets[:, :4]])
    return float(vol.sum())


__all__ = ["Mesh", "mesh2d", "extrude", "assemble_K", "nodal_stress", "von_mises", "principal", "boundary_faces",
           "face_load", "solve_fixed", "solve_identity", "element_volume", "rigid_body_modes"]

_ = math  # keep import for callers
