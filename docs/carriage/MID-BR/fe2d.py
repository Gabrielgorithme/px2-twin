"""MID-BR: plane-stress LST (6-node triangle) model of a whole body plate, with a thickness field.

The plate is flat and loaded in its own plane (pin flank forces, hole reactions), so a membrane model gives the
force flow through the frame round the front slot exactly to within plane stress. The thickness at each element is
the summed width of the layers in |y| that contain its centroid (a stepped plate and a partial-depth groove are both
just thinner elements). The out-of-plane bending a partial-depth groove adds (its web is off the mid-plane) is not
in this model: bridge_fe3d.py takes it from a 3D submodel driven by this one.
"""

from __future__ import annotations

import numpy as np
import scipy.sparse as sp
import scipy.sparse.linalg as spla
import shapely

# 3-point Gauss rule on the triangle (exact for the LST stiffness with constant thickness)
_GP = np.array([[1 / 6, 1 / 6], [2 / 3, 1 / 6], [1 / 6, 2 / 3]])
_GW = np.array([1 / 6, 1 / 6, 1 / 6])


def lst_mesh(P2, T2):
    """Corner mesh -> 6-node triangles (corners 0..2, mid-edges 01, 12, 20)."""
    nv = len(P2)
    E = np.vstack([np.sort(T2[:, [0, 1]], 1), np.sort(T2[:, [1, 2]], 1), np.sort(T2[:, [2, 0]], 1)])
    uniq, inv = np.unique(E, axis=0, return_inverse=True)
    inv = inv.reshape(3, -1).T
    nodes = np.vstack([P2, 0.5 * (P2[uniq[:, 0]] + P2[uniq[:, 1]])])
    return nodes, np.hstack([T2, inv + nv])


def _dN(xi, eta):
    L = np.array([1 - xi - eta, xi, eta])
    dL = np.array([[-1, -1], [1, 0], [0, 1]], float)
    d = np.zeros((6, 2))
    for i in range(3):
        d[i] = (4 * L[i] - 1) * dL[i]
    for k, (i, j) in enumerate(((0, 1), (1, 2), (2, 0))):
        d[3 + k] = 4 * (L[i] * dL[j] + L[j] * dL[i])
    return d


_DN = [_dN(*g) for g in _GP]


def D_ps(E, nu):
    return E / (1 - nu * nu) * np.array([[1, nu, 0], [nu, 1, 0], [0, 0, (1 - nu) / 2]])


def assemble(nodes, tris, t_el, E, nu):
    D = D_ps(E, nu)
    X = nodes[tris]                                  # (ne, 6, 2)
    ne = len(tris)
    Ke = np.zeros((ne, 12, 12))
    for dN, w in zip(_DN, _GW):
        J = np.einsum("eia,ib->eab", X, dN)          # (ne, 2, 2): dx/dxi
        detJ = J[:, 0, 0] * J[:, 1, 1] - J[:, 0, 1] * J[:, 1, 0]
        Ji = np.linalg.inv(J)
        G = np.einsum("ib,eba->eia", dN, Ji)          # dN/dx (ne, 6, 2)
        B = np.zeros((ne, 3, 12))
        B[:, 0, 0::2] = G[:, :, 0]
        B[:, 1, 1::2] = G[:, :, 1]
        B[:, 2, 0::2] = G[:, :, 1]
        B[:, 2, 1::2] = G[:, :, 0]
        Ke += np.einsum("eki,kl,elj->eij", B, D, B) * (w * detJ * t_el)[:, None, None]
    dofs = np.empty((ne, 12), int)
    dofs[:, 0::2] = 2 * tris
    dofs[:, 1::2] = 2 * tris + 1
    I = np.repeat(dofs, 12, axis=1).ravel()
    Jc = np.tile(dofs, (1, 12)).ravel()
    n = 2 * len(nodes)
    return sp.csr_matrix((Ke.ravel(), (I, Jc)), shape=(n, n))


def stresses(nodes, tris, u, E, nu):
    """Nodal-averaged in-plane stress (sxx, szz, sxz) from the element corner and mid-node values."""
    D = D_ps(E, nu)
    X = nodes[tris]
    ne = len(tris)
    dofs = np.empty((ne, 12), int)
    dofs[:, 0::2] = 2 * tris
    dofs[:, 1::2] = 2 * tris + 1
    ue = u[dofs]
    pts = [(0, 0), (1, 0), (0, 1), (0.5, 0), (0.5, 0.5), (0, 0.5)]
    acc = np.zeros((len(nodes), 3))
    cnt = np.zeros(len(nodes))
    for k, (xi, eta) in enumerate(pts):
        dN = _dN(xi, eta)
        J = np.einsum("eia,ib->eab", X, dN)
        G = np.einsum("ib,eba->eia", dN, np.linalg.inv(J))
        B = np.zeros((ne, 3, 12))
        B[:, 0, 0::2] = G[:, :, 0]
        B[:, 1, 1::2] = G[:, :, 1]
        B[:, 2, 0::2] = G[:, :, 1]
        B[:, 2, 1::2] = G[:, :, 0]
        s = np.einsum("kl,elj,ej->ek", D, B, ue)
        np.add.at(acc, tris[:, k], s)
        np.add.at(cnt, tris[:, k], 1)
    return acc / cnt[:, None]


def vm2(s):
    return np.sqrt(s[:, 0] ** 2 + s[:, 1] ** 2 - s[:, 0] * s[:, 1] + 3 * s[:, 2] ** 2)


def p1_2(s):
    c = 0.5 * (s[:, 0] + s[:, 1])
    r = np.sqrt((0.5 * (s[:, 0] - s[:, 1])) ** 2 + s[:, 2] ** 2)
    return c + r


def edge_load(nodes, tris, seg_mask_fn, F):
    """Consistent nodal loads for a total force F (2,) spread uniformly over the boundary edges selected by
    seg_mask_fn(p_a, p_b) -> bool array (quadratic edges: 1/6, 4/6, 1/6 weights)."""
    E = np.vstack([tris[:, [0, 1, 3]], tris[:, [1, 2, 4]], tris[:, [2, 0, 5]]])
    key = np.sort(E[:, :2], 1)
    _, idx, cnt = np.unique(key, axis=0, return_index=True, return_counts=True)
    bnd = E[idx[cnt == 1]]
    sel = bnd[seg_mask_fn(nodes[bnd[:, 0]], nodes[bnd[:, 1]])]
    if len(sel) == 0:
        raise RuntimeError("no boundary edge selected for a load")
    L = np.linalg.norm(nodes[sel[:, 1]] - nodes[sel[:, 0]], axis=1)
    f = np.zeros(2 * len(nodes))
    q = np.asarray(F, float) / L.sum()
    for c, wgt in ((0, 1 / 6), (1, 1 / 6), (2, 4 / 6)):
        for a in range(2):
            np.add.at(f, 2 * sel[:, c] + a, q[a] * wgt * L)
    return f, float(L.sum())


class Solver:
    """K_ff factored once with MKL PARDISO (real SPD, upper triangle only; much less fill than SuperLU), reused for
    every right-hand side. free() releases the factor."""

    def __init__(self, K, fixed):
        import pypardiso
        n = K.shape[0]
        self.free_dofs = np.setdiff1d(np.arange(n), fixed)
        U = sp.triu(K[self.free_dofs][:, self.free_dofs], format="csr")
        U.sort_indices()
        self.U = U
        self.ps = pypardiso.PyPardisoSolver(mtype=2)
        self.ps.factorize(U)
        self.n = n

    def solve(self, f):
        u = np.zeros(self.n)
        u[self.free_dofs] = self.ps.solve(self.U, f[self.free_dofs])
        return u

    def free(self):
        self.ps.free_memory(everything=True)
        del self.U


def peak_memory_GB():
    """Peak committed (pagefile) and peak working set of this process, GB (Windows; psutil)."""
    import psutil
    m = psutil.Process().memory_info()
    return dict(peak_commit_GB=round(getattr(m, "peak_pagefile", m.rss) / 1e9, 2),
                peak_working_set_GB=round(getattr(m, "peak_wset", m.rss) / 1e9, 2))


def thickness_field(cen, layers):
    """layers: list of (shapely geometry, width). Element thickness = sum of widths of the layers containing it."""
    t = np.zeros(len(cen))
    for g, w in layers:
        t += w * shapely.contains_xy(g, cen[:, 0], cen[:, 1])
    return t
