"""PARTS-RING: a small vibration solver for one part: 10-node tetrahedra, linear, stiffness and mass from the part's own mesh, its lowest natural frequencies, and the stress at a spot over time
when a force history pulls on it. Used by parts.py.

The stress at a spot is the static answer to the load at every instant plus what each natural shape adds because it lags or overshoots (mode acceleration method):
    stress(t) = s_static p(t) + sum over shapes n of s_n (g_n / w_n^2) [d_n(t) - p(t)],      d_n = mass on a spring of frequency n under p (hist.py `sdof`).
Units mm, N, MPa, t, s. `check` compares it with beam formulas. Simulated."""
from __future__ import annotations

import math

import numpy as np
import scipy.sparse as sp
from scipy.sparse.linalg import LinearOperator, eigsh

EDGE = ((0, 1), (1, 2), (0, 2), (0, 3), (1, 3), (2, 3))      # mid nodes 4 to 9, CalculiX's order
_a, _b = 0.5854101966249685, 0.1381966011250105
BARY = np.array([[_a, _b, _b, _b], [_b, _a, _b, _b], [_b, _b, _a, _b], [_b, _b, _b, _a]])


def dshape(L: np.ndarray) -> np.ndarray:
    """dN/dL at one point: 10 x 4."""
    g = np.zeros((10, 4))
    for i in range(4):
        g[i, i] = 4 * L[i] - 1
    for n, (i, j) in enumerate(EDGE):
        g[4 + n, i], g[4 + n, j] = 4 * L[j], 4 * L[i]
    return g


def shape(L: np.ndarray) -> np.ndarray:
    L = np.atleast_2d(L)
    return np.c_[L * (2 * L - 1), np.stack([4 * L[:, i] * L[:, j] for i, j in EDGE], 1)]


def _mass_ref() -> np.ndarray:
    m = np.full((10, 10), 0.0)
    for i in range(4):
        for j in range(4):
            m[i, j] = 6.0 if i == j else 1.0
        for n, e in enumerate(EDGE):
            m[i, 4 + n] = m[4 + n, i] = -4.0 if i in e else -6.0
    for n, e in enumerate(EDGE):
        for k, f in enumerate(EDGE):
            m[4 + n, 4 + k] = 32.0 if n == k else (16.0 if set(e) & set(f) else 8.0)
    return m / 420.0


def elastic(E: float, nu: float) -> np.ndarray:
    l, g = E * nu / (1 + nu) / (1 - 2 * nu), E / 2 / (1 + nu)
    D = np.zeros((6, 6))
    D[:3, :3] = l
    D[range(3), range(3)] += 2 * g
    D[range(3, 6), range(3, 6)] = g
    return D


def grads(X: np.ndarray, T: np.ndarray, L: np.ndarray) -> tuple[np.ndarray, np.ndarray]:
    """dN/dx (e, 10, 3) and the volume factor at one point of every element."""
    d = dshape(L)
    d = d[:, :3] - d[:, 3:]      # L4 = 1 - L1 - L2 - L3
    J = np.einsum("ni,enk->eik", d, X[T])
    v = np.linalg.det(J)
    assert (v > 0).all() or (v < 0).all(), f"{min((v > 0).sum(), (v < 0).sum())} of {len(v)} elements are inside out"
    return np.einsum("eki,ni->enk", np.linalg.inv(J), d), np.abs(v) / 6


def bmat(G: np.ndarray) -> np.ndarray:
    """strain = B u; order xx yy zz xy yz zx (shear as gamma)."""
    B = np.zeros((len(G), 6, 30))
    x, y, z = G[..., 0], G[..., 1], G[..., 2]
    B[:, 0, 0::3], B[:, 1, 1::3], B[:, 2, 2::3] = x, y, z
    B[:, 3, 0::3], B[:, 3, 1::3] = y, x
    B[:, 4, 1::3], B[:, 4, 2::3] = z, y
    B[:, 5, 0::3], B[:, 5, 2::3] = z, x
    return B


class Part:
    """mats: per body (E, nu, rho in t/mm3). ties: [(body a, body b, gap)]: a's surface nodes within gap of b are held to b. fixed: dof numbers held still. riders: [(xyz, t, near)]."""

    def __init__(self, X, T, body, mats, fixed=(), ties=(), riders=(), select=None):
        self.X, self.T, self.body, self.mats = X, T, body, mats
        n, ref = len(X), _mass_ref()
        self.n = n
        dof = (T[:, :, None] * 3 + np.arange(3)).reshape(len(T), 30)
        K = M = sp.csr_matrix((3 * n, 3 * n))
        self.grams = []
        for b in sorted(set(body.tolist())):
            E, nu, rho = mats[b]
            D, e = elastic(E, nu), np.flatnonzero(body == b)
            self.grams.append(0.0)
            for q in np.array_split(e, max(1, len(e) // 4000)):
                ke = np.zeros((len(q), 30, 30))
                vol = np.zeros(len(q))
                for L in BARY:
                    G, v = grads(X, T[q], L)
                    B = bmat(G)
                    ke += np.einsum("e,eia,ij,ejb->eab", v / 4, B, D, B, optimize=True)
                    vol += v / 4
                me = np.einsum("e,ab,ij->eaibj", rho * vol, ref, np.eye(3)).reshape(len(q), 30, 30)
                i, j = np.repeat(dof[q], 30, axis=1).ravel(), np.tile(dof[q], (1, 30)).ravel()
                K = K + sp.coo_matrix((ke.ravel(), (i, j)), (3 * n, 3 * n)).tocsr()
                M = M + sp.coo_matrix((me.ravel(), (i, j)), (3 * n, 3 * n)).tocsr()
                self.grams[-1] += float(vol.sum() * rho * 1e6)
        self.tied = []
        for a, b, gap, *box in ties:
            C = self.tie(a, b, gap, box[0] if box else None)
            self.tied.append(C.shape[0] // 3)
            K = K + 1e6 * (C.T @ C)
        for at, m, near in riders:
            i = np.argsort(np.linalg.norm(X - np.asarray(at, float), axis=1))[:near]
            for k in range(3):
                r = sp.coo_matrix((np.full(near, 1 / near), (np.zeros(near, int), 3 * i + k)), (1, 3 * n)).tocsr()
                M = M + m * (r.T @ r)
        used = np.zeros(3 * n, bool)
        used[(np.unique(T)[:, None] * 3 + np.arange(3)).ravel()] = True
        used[np.asarray(fixed, int)] = False
        self.free = np.flatnonzero(used)
        self.K, self.M = K[self.free][:, self.free].tocsr(), M[self.free][:, self.free].tocsr()
        self.n = n
        self._f = None

    def tie(self, a, b, gap, box):
        """Rows u(node of a) - u(place on b) for a's nodes that lie within `gap` of an element of b."""
        from scipy.spatial import cKDTree
        X, Tb = self.X, self.T[self.body == b]
        na = np.unique(self.T[self.body == a])
        if box is not None:
            na = na[((X[na] >= box[0]) & (X[na] <= box[1])).all(1)]
        cen = X[Tb[:, :4]].mean(1)
        rows, cols, vals, r = [], [], [], 0
        _, near = cKDTree(cen).query(X[na], k=24)
        for p, c in zip(na, near):
            t = Tb[c]
            A = np.concatenate([X[t[:, :4]].transpose(0, 2, 1), np.ones((len(t), 1, 4))], 1)
            L = np.linalg.solve(A, np.tile(np.r_[X[p], 1.0], (len(t), 1))[:, :, None])[:, :, 0]
            k = int(np.argmax(L.min(1)))
            Lc = np.clip(L[k], 0, None)
            Lc /= Lc.sum()
            if np.linalg.norm(Lc @ X[t[k][:4]] - X[p]) > gap:
                continue
            for d in range(3):
                rows += [r] * 11
                cols += [3 * p + d, *(3 * t[k] + d)]
                vals += [1.0, *(-shape(Lc)[0])]
                r += 1
        return sp.csr_matrix((vals, (rows, cols)), (r, 3 * self.n))

    def solve(self, f: np.ndarray) -> np.ndarray:
        """Static move under nodal forces f (3n)."""
        import pypardiso
        if self._f is None:
            self._f = pypardiso.PyPardisoSolver()
            self._f.set_iparm(1, 1)
            self._K = self.K.copy()
            self._K.sort_indices()
            self._f.factorize(self._K)
        u = np.zeros(3 * self.n)
        u[self.free] = self._f.solve(self._K, f[self.free])
        return u

    def modes(self, k: int = 30, shift: float = 0.0) -> tuple[np.ndarray, np.ndarray]:
        """Lowest k natural frequencies (Hz) and shapes (3n x k), mass one. shift > 0 for a part that floats."""
        self.solve(np.zeros(3 * self.n)) if not shift else None
        nf = len(self.free)
        if shift:
            import pypardiso
            s, A = pypardiso.PyPardisoSolver(), (self.K + shift * self.M).tocsr()
            A.sort_indices()
            s.factorize(A)
            op = LinearOperator((nf, nf), matvec=lambda x: s.solve(A, x))
        else:
            op = LinearOperator((nf, nf), matvec=lambda x: self._f.solve(self._K, x))
        w2, v = eigsh(self.K, k=k, M=self.M, sigma=-shift, OPinv=op, which="LM")
        i = np.argsort(w2)
        phi = np.zeros((3 * self.n, k))
        phi[self.free] = v[:, i]
        return np.sqrt(np.clip(w2[i], 0, None)) / 2 / math.pi, phi

    def stress(self, u: np.ndarray, at, r: float, body: int = 0) -> tuple[np.ndarray, np.ndarray]:
        """Stress tensors (nodes, 6, ...) at the nodes of `body` within r of `at`, averaged over the elements that meet there. u: 3n or 3n x k."""
        E = np.flatnonzero(self.body == body)
        near = np.linalg.norm(self.X - np.asarray(at, float), axis=1) < r
        E = E[near[self.T[E]].any(1)]
        D = elastic(*self.mats[body][:2])
        U = u.reshape(self.n, 3, -1)
        acc, cnt = np.zeros((self.n, 6, U.shape[2])), np.zeros(self.n)
        corner = np.vstack([np.eye(4), [[0.5 * (k in e) for k in range(4)] for e in EDGE]])
        # from the four inner points out to the nodes, as CalculiX does
        ex = np.linalg.inv(BARY)
        at4 = []
        for L in BARY:
            G, _ = grads(self.X, self.T[E], L)
            ue = U[self.T[E]].reshape(len(E), 30, -1)
            at4.append(np.einsum("ij,eja,eak->eik", D, bmat(G), ue, optimize=True))
        S4 = np.stack(at4, 1)      # e, 4, 6, k
        SN = np.einsum("np,epik->enik", corner @ ex, S4)
        for n in range(10):
            np.add.at(acc, self.T[E][:, n], SN[:, n])
            np.add.at(cnt, self.T[E][:, n], 1)
        i = np.flatnonzero(near & (cnt > 0))
        return i, acc[i] / cnt[i][:, None, None]


def mises(s: np.ndarray) -> np.ndarray:
    """s (..., 6): xx yy zz xy yz zx."""
    a, b, c, d, e, f = np.moveaxis(s, -1, 0)
    return np.sqrt(0.5 * ((a - b)**2 + (b - c)**2 + (c - a)**2) + 3 * (d * d + e * e + f * f))


def respond(freq, gen, ss, sn, p, zeta, dt=1e-6, drop=1.5e5):
    """Stress over time at every node of a spot: ss (nodes, 6) static per N, sn (nodes, 6, k) of each shape, gen (k) the load on each shape per N; p the load. -> (static highest, ringing highest, its time index, node)."""
    from hist import sdof
    w2 = (2 * math.pi * freq)**2
    keep = [k for k in range(len(freq)) if abs(gen[k]) > 0 and freq[k] < drop]
    lag = np.array([sdof(p, freq[k], zeta, dt) - p for k in keep])      # k, t
    amp = sn[:, :, keep] * (gen[keep] / w2[keep])[None, None, :]
    # only instants that can be the highest: every 4th sample, then all round the best
    def vm(idx):
        return mises(ss[:, None, :] * p[idx][None, :, None] + np.einsum("nsk,kt->nts", amp, lag[:, idx]))
    best = (0.0, 0, 0)
    for idx in np.array_split(np.arange(0, len(p), 4), max(1, len(p) // 4 // 3000)):
        v = vm(idx)
        a, b = np.unravel_index(v.argmax(), v.shape)
        if v[a, b] > best[0]:
            best = (float(v[a, b]), int(idx[b]), int(a))
    idx = np.arange(max(best[1] - 6, 0), min(best[1] + 7, len(p)))
    return float((mises(ss) * p.max()).max()), float(vm(idx).max()), best[1], best[2]


def worst(X, T):
    """Per element: smallest volume factor at its ten nodes and four inner points, over that of the same element with straight sides. Under 0 it is inside out somewhere."""
    c = X[T[:, :4]]
    flat = np.linalg.det(c[:, :3] - c[:, 3:])
    out = np.full(len(T), np.inf)
    for L in np.vstack([np.eye(4), [[0.5 * (k in e) for k in range(4)] for e in EDGE], BARY]):
        d = dshape(L)
        out = np.minimum(out, np.linalg.det(np.einsum("ni,enk->eik", d[:, :3] - d[:, 3:], X[T])) / flat)
    return out


def straighten(X, T, least=0.1):
    """Curved sides can turn an element inside out where the mesh is coarse against the round. Those get straight sides, and their neighbours if that spoils them. -> X, elements touched."""
    X, done = X.copy(), np.zeros(len(T), bool)
    for _ in range(20):
        bad = worst(X, T) < least
        if not bad.any():
            return X, int(done.sum())
        done |= bad
        for n, (i, j) in enumerate(EDGE):
            X[T[bad, 4 + n]] = (X[T[bad, i]] + X[T[bad, j]]) / 2
    raise ValueError(f"{int(bad.sum())} elements stay inside out")


def box_mesh(a, b, c, h):
    import gmsh
    gmsh.initialize()
    gmsh.option.setNumber("General.Terminal", 0)
    try:
        gmsh.model.occ.addBox(0, 0, 0, a, b, c)
        gmsh.model.occ.synchronize()
        return grab(gmsh, h)
    finally:
        gmsh.finalize()


def grab(gmsh, h, refine=()):
    """Mesh every volume of the open gmsh model: nodes, 10-node elements in CalculiX's order, body numbers. refine: [(xyz, r, h)]."""
    gmsh.option.setNumber("Mesh.MeshSizeMax", h)
    gmsh.option.setNumber("Mesh.MeshSizeMin", min([h / 4, *[q[2] for q in refine]]))
    gmsh.option.setNumber("Mesh.MeshSizeFromPoints", 0)
    if refine:
        ids = []
        for at, r, s in refine:
            f = gmsh.model.mesh.field.add("Ball")
            for k, v in zip(("XCenter", "YCenter", "ZCenter", "Radius", "VIn", "VOut", "Thickness"), (*at, r, s, h, 2 * r)):
                gmsh.model.mesh.field.setNumber(f, k, v)
            ids.append(f)
        m = gmsh.model.mesh.field.add("Min")
        gmsh.model.mesh.field.setNumbers(m, "FieldsList", ids)
        gmsh.model.mesh.field.setAsBackgroundMesh(m)
    gmsh.model.mesh.generate(3)
    gmsh.model.mesh.setOrder(2)
    tag, xyz, _ = gmsh.model.mesh.getNodes()
    ix = np.zeros(int(tag.max()) + 1, int)
    ix[tag.astype(int)] = np.arange(len(tag))
    T, B = [], []
    for n, (_, v) in enumerate(gmsh.model.getEntities(3)):
        ty, _, nd = gmsh.model.mesh.getElements(3, v)
        assert list(ty) == [11], ty
        t = ix[np.asarray(nd[0], int)].reshape(-1, 10)
        T.append(t[:, [0, 1, 2, 3, 4, 5, 6, 7, 9, 8]])      # gmsh: ... 7 = 0-3, 8 = 2-3, 9 = 1-3
        B.append(np.full(len(t), n))
    X = xyz.reshape(-1, 3)
    T = np.vstack(T)
    mid = np.array([np.linalg.norm(X[T[:, 4 + n]] - (X[T[:, i]] + X[T[:, j]]) / 2, axis=1).mean() for n, (i, j) in enumerate(EDGE)])
    assert (mid < 0.1 * h).all(), mid
    X, n = straighten(X, T)
    if n:
        print(f"{n} of {len(T)} elements given straight sides", flush=True)
    return X, T, np.concatenate(B)


def check() -> dict:
    """A 60 x 6 x 4 mm aluminium bar held at one end: tip move and first two frequencies against the beam formulas; root stress under a slow load."""
    X, T, B = box_mesh(60, 6, 4, 2.0)
    E, nu, rho = 71700.0, 0.33, 2.81e-9
    fixed = (np.flatnonzero(X[:, 0] < 1e-6)[:, None] * 3 + np.arange(3)).ravel()
    p = Part(X, T, B, [(E, nu, rho)], fixed)
    end = np.flatnonzero(X[:, 0] > 60 - 1e-6)
    f = np.zeros(3 * len(X))
    f[3 * end + 2] = 100.0 / len(end)
    u = p.solve(f)
    fr, _ = p.modes(6)
    I, A = 6 * 4**3 / 12, 24.0
    b = 1.8751**2 / 2 / math.pi * math.sqrt(E * I / rho / A) / 60**2
    i, s = p.stress(u, (20, 3, 4), 0.8)
    want = 100 * 40 / (6 * 16 / 6)
    out = dict(tip_mm=[round(float(u[3 * end + 2].mean()), 3), round(100 * 60**3 / 3 / E / I, 3)], first_Hz=[round(float(fr[0])), round(b)], sideways_Hz=[round(float(fr[1])), round(b * 1.5)],
               stress_20mm_MPa=[round(float(s[:, 0, 0].max()), 1), round(want, 1)], grams=[round(p.grams[0], 3), round(60 * 24 * rho * 1e6, 3)])
    # one middle node pulled through its element: must be seen, and put right
    bad = X.copy()
    bad[T[7, 4]] += 1.5 * (X[T[7, 3]] - X[T[7, 4]])
    fixed_X, n = straighten(bad, T)
    assert worst(X, T).min() > 0.99 and worst(bad, T).min() < 0 < worst(fixed_X, T).min() and n >= 1
    out["inside_out_seen_and_straightened"] = n
    return out


if __name__ == "__main__":
    print(check())
