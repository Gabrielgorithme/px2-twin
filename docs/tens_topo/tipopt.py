"""TENS-TOPO, arm tip: a coarse density optimisation of our own on tip/step's bodies and tip.py's loads, 1 mm cubes, axes along (u) and across (w) the pull. Shows what the metal does when no round end is given. Simulated, for shape only: no stress is read.

    python -m docs.tens_topo.tipopt <free|column> <cm3> [iterations]      -> scratch/tens_topo/tipopt_<kind>_<cm3>.npz
free: any shape; column: one density per column under z 19 and one above it, what a cutter from above leaves. cm3: metal beyond the stub, sleeve included. Least sum of the three load cases' work."""
from __future__ import annotations

import sys
import time

import numpy as np
import scipy.sparse as sp

from docs.tens_topo import build as B
from docs.tens_topo import tip as P

U0, U1, W0, W1, Z0, NZ = -25, 30, -27, 30, 9.0, 15
E0, NU, PEN, EMIN, RMIN = 71700.0, 0.33, 3.0, 1e-6, 2.2


def hex8():
    """Stiffness of a 1 mm cube, E = 1."""
    C = np.zeros((6, 6))
    C[:3, :3] = NU
    C[range(3), range(3)] = 1 - NU
    C[range(3, 6), range(3, 6)] = (1 - 2 * NU) / 2
    C /= (1 + NU) * (1 - 2 * NU)
    c = np.array([(0, 0, 0), (1, 0, 0), (1, 1, 0), (0, 1, 0), (0, 0, 1), (1, 0, 1), (1, 1, 1), (0, 1, 1)]) * 2.0 - 1
    K, g = np.zeros((24, 24)), 1 / np.sqrt(3)
    for q in np.array(np.meshgrid(*[[-g, g]] * 3)).reshape(3, -1).T:
        n = np.stack([c[:, i] * np.prod([1 + c[:, j] * q[j] for j in range(3) if j != i], axis=0) / 8 for i in range(3)], 1) * 2
        b = np.zeros((6, 24))
        for i in range(3):
            b[i, i::3] = n[:, i]
        for k, (i, j) in enumerate(((0, 1), (1, 2), (2, 0))):
            b[3 + k, i::3], b[3 + k, j::3] = n[:, j], n[:, i]
        K += b.T @ C @ b / 8
    return (K + K.T) / 2


def inside(name, x):
    from docs.tens_topo import check as C
    old, B.STEP = B.STEP, P.HERE / "step"
    try:
        return C.signed(C.surface(name), x) < 0
    finally:
        B.STEP = old


def main(kind, cm3, n_it=40):
    from pypardiso import PyPardisoSolver
    nu, nw = U1 - U0, W1 - W0
    iu, iw, iz = [q.ravel() for q in np.meshgrid(range(nu), range(nw), range(NZ), indexing="ij")]
    u, w, z = iu + U0 + 0.5, iw + W0 + 0.5, iz + Z0 + 0.5
    x = np.c_[P.S + u[:, None] * P.U + w[:, None] * P.W, np.minimum(z, 23.6)]
    r = np.hypot(u, w)
    hole = (r < 6.5) & (z > 13.4) & (z < 19) | (r < 3.2) & (z < 19) | (r < 15.7 - z) & (z < 13)
    keep = (r < 8.5) & (z < 19) & ~hole | inside("keep_stub", x)
    no = hole | (~keep & (inside("nogo_cable", x) | inside("nogo_back", x) | (x[:, 1] > P.BOX["YB"])))
    free = ~keep & ~no
    nid = lambda a, b, c: (a * (nw + 1) + b) * (NZ + 1) + c  # noqa: E731
    en = np.stack([nid(iu + a, iw + b, iz + c) for a, b, c in ((0, 0, 0), (1, 0, 0), (1, 1, 0), (0, 1, 0), (0, 0, 1), (1, 0, 1), (1, 1, 1), (0, 1, 1))], 1)
    N = (nu + 1) * (nw + 1) * (NZ + 1)
    nu_, nw_, nz_ = [q.ravel() for q in np.meshgrid(np.arange(nu + 1) + U0, np.arange(nw + 1) + W0, np.arange(NZ + 1) + Z0, indexing="ij")]
    dof = (3 * en[:, :, None] + np.arange(3)).reshape(len(en), 24)

    on = np.zeros(N, bool)
    on[en[keep & (r < 8.5)]] = True
    rn = np.hypot(nu_, nw_)
    wall, foot, seat = on & (rn < 7.3) & (nu_ > 0) & (nz_ >= 14) & (nz_ <= 18), on & (nz_ == 19) & (nu_ > 0) & (rn > 7), on & (nz_ <= 12) & (rn < 7.5)
    F = np.zeros((3 * N, 3))
    for k, (pull, up) in enumerate(P.CASES.values()):
        n = pull * (P.Z_CABLE - nz_[wall].mean()) / nu_[foot].mean()
        for m, a, f in ((wall, 0, pull), (foot, 2, -n), (seat, 2, n + up)):
            F[3 * np.flatnonzero(m) + a, k] += f / m.sum()
    live = np.ones(3 * N, bool)
    live[(3 * np.unique(en[keep & (iu == 0)])[:, None] + np.arange(3)).ravel()] = False
    idx = np.cumsum(live) - 1
    ke = hex8()
    a, b = np.triu_indices(24)
    I, J = idx[dof[:, a]], idx[dof[:, b]]
    ok = live[dof[:, a]] & live[dof[:, b]]
    lo, hi = np.minimum(I, J)[ok], np.maximum(I, J)[ok]
    off = [(i, j, k) for i in range(-3, 4) for j in range(-3, 4) for k in range(-3, 4) if i * i + j * j + k * k < RMIN**2]
    hat = np.zeros((nu, nw, NZ))

    def smooth(v):
        v, s, t = v.reshape(hat.shape), np.zeros_like(hat), np.zeros_like(hat)
        for i, j, k in off:
            h = RMIN - np.sqrt(i * i + j * j + k * k)
            S_ = tuple(slice(max(0, -q), n_ - max(0, q)) for q, n_ in zip((i, j, k), hat.shape))
            D_ = tuple(slice(max(0, q), n_ - max(0, -q)) for q, n_ in zip((i, j, k), hat.shape))
            s[S_] += h * v[D_]
            t[S_] += h
        return s, t

    _, wt = smooth(np.ones(len(u)))
    filt = lambda v: (smooth(v)[0] / wt).ravel()  # noqa: E731
    back = lambda v: smooth(v.reshape(hat.shape) / wt)[0].ravel()  # noqa: E731
    group = (iu * nw + iw) * 2 + (z > 19)

    def tie(v):                                                  # mean over the free part of each column
        s = np.bincount(group[free], v[free], 2 * nu * nw) / np.maximum(1, np.bincount(group[free], minlength=2 * nu * nw))
        return np.where(free, s[group], v)
    goal = cm3 * 1000 - keep[u > -21].sum()
    d = np.where(free, goal / free.sum(), keep.astype(float))
    sol, t0 = PyPardisoSolver(mtype=2), time.time()
    for it in range(n_it):
        rho = np.where(free, filt(d), keep.astype(float))
        pen = min(PEN, 1.5 + it * 0.1)
        E = EMIN + rho**pen * (1 - EMIN)
        V = (E0 * E[:, None] * ke[a, b][None])[ok]
        K = sp.coo_matrix((V, (lo, hi)), shape=(live.sum(),) * 2).tocsr()
        X = np.zeros((3 * N, 3))
        X[live] = sol.solve(K, np.asfortranarray(F[live]))
        sol.free_memory(everything=True)
        q = X[dof]
        e = np.einsum("eik,ij,ejk->e", q, ke, q) * E0
        c = float((E * e).sum())
        g = back(np.where(free, pen * np.maximum(rho, 1e-9) ** (pen - 1) * e, 0.0))
        vg = back(free.astype(float))
        if kind == "column":
            g, vg = tie(g), tie(vg)
        l0, l1 = 1e-12, 1e12
        while l1 / l0 > 1 + 1e-6:
            m = np.sqrt(l0 * l1)
            new = np.where(free, np.clip(d * np.sqrt(g / np.maximum(vg, 1e-9) / m), np.maximum(0.001, d - 0.15), np.minimum(1, d + 0.15)), d)
            if kind == "column":
                new = tie(new)
            l0, l1 = (m, l1) if np.where(free, filt(new), 0).sum() > goal else (l0, m)
        ch, d = float(abs(new - d).max()), new
        if it % 5 == 4 or it == n_it - 1:
            print(kind, cm3, it + 1, "work", round(c, 1), "change", round(ch, 3), "grey %", round(100 * float((4 * rho[free] * (1 - rho[free])).sum() / max(goal, 1)), 0), round(time.time() - t0), "s", flush=True)
    np.savez(B.G.REPO / f"scratch/tens_topo/tipopt_{kind}_{cm3:g}.npz", rho=rho.reshape(hat.shape), keep=keep.reshape(hat.shape), work=c)


if __name__ == "__main__":
    main(sys.argv[1], float(sys.argv[2]), *map(int, sys.argv[3:]))
