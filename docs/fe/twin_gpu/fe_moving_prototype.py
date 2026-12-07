"""Moving-load prototype (coordinator, 2026-12-06): the study behind run2/specs/GPU-MOVE.md and FE-MOVE.md.

2D plane-stress slotted plate (240 x 40 x 5 mm, slot 180 x 6 mm, 1 mm Q4 mesh, 8,662 nodes kept), a pin load on
the upper slot wall spread over a 3 mm bell, solved every 0.5 mm along 168 mm: one factorisation, 337 right-hand
sides. Then the ways to store that family are compared (A: blend whole solutions, B: two levels, C: global modes).
It also writes the family at 1 mm stations as an .npz, the input of fe_moving_reference.py's self-test.

Run:  python fe_moving_prototype.py <out.npz>       (about a minute; numbers are quoted in GPU-MOVE.md)"""
import sys, time, json
import numpy as np, scipy.sparse as sp, scipy.sparse.linalg as spl
sys.stdout.reconfigure(encoding="utf-8")
LX, LY, T, E, NU = 240, 40, 5.0, 71700.0, 0.33
SX0, SX1, SY0, SY1 = 30, 210, 17, 23          # slot (removed elements)
PATCH = 3.0                                   # load patch length, mm (Hann bell)
nx, ny = LX, LY
nid = lambda i, j: i * (ny + 1) + j
X = np.array([[i, j] for i in range(nx + 1) for j in range(ny + 1)], float)
els = [(i, j) for i in range(nx) for j in range(ny) if not (SX0 <= i < SX1 and SY0 <= j < SY1)]
conn = np.array([[nid(i, j), nid(i + 1, j), nid(i + 1, j + 1), nid(i, j + 1)] for i, j in els])
D = E / (1 - NU**2) * np.array([[1, NU, 0], [NU, 1, 0], [0, 0, (1 - NU) / 2]])
g = 1 / np.sqrt(3); Ke = np.zeros((8, 8))
def Bmat(xi, eta):
    dN = 0.25 * np.array([[-(1 - eta), (1 - eta), (1 + eta), -(1 + eta)], [-(1 - xi), -(1 + xi), (1 + xi), (1 - xi)]]) * 2  # 1 mm square: J = 0.5 I
    B = np.zeros((3, 8)); B[0, 0::2] = dN[0]; B[1, 1::2] = dN[1]; B[2, 0::2] = dN[1]; B[2, 1::2] = dN[0]; return B
for xi in (-g, g):
    for eta in (-g, g):
        B = Bmat(xi, eta); Ke += B.T @ D @ B * 0.25 * T
dofs = np.stack([2 * conn, 2 * conn + 1], axis=2).reshape(len(conn), 8)
K = sp.coo_matrix((np.tile(Ke.ravel(), len(conn)), (np.repeat(dofs, 8, axis=1).ravel(), np.tile(dofs, (1, 8)).ravel())), shape=(2 * len(X),) * 2).tocsc()
used = np.zeros(len(X), bool); used[conn.ravel()] = True
fixed = np.zeros(len(X), bool)
for cx, cy in ((10, 6), (10, 34), (230, 6), (230, 34)): fixed |= (np.hypot(X[:, 0] - cx, X[:, 1] - cy) <= 3.0)
free = np.flatnonzero(np.repeat(used & ~fixed, 2))
lu = spl.splu(K[free][:, free])
wall = np.array([nid(i, SY1) for i in range(SX0, SX1 + 1)])              # upper slot wall nodes
P = np.arange(SX0 + 6, SX1 - 6 + 1e-9, 0.5)                              # stations every 0.5 mm
F = np.zeros((2 * len(X), len(P)))
for k, p in enumerate(P):
    w = np.where(np.abs(X[wall, 0] - p) < PATCH, 0.5 * (1 + np.cos(np.pi * (X[wall, 0] - p) / PATCH)), 0.0)
    F[2 * wall + 1, k] = w / w.sum()                                       # unit force, +y
t0 = time.perf_counter(); U = np.zeros_like(F); U[free] = lu.solve(F[free]); t_solve = time.perf_counter() - t0
B0 = Bmat(0, 0); Se = np.einsum("ij,jk,ekm->eim", D, B0, U[dofs])        # (elements, 3, stations) centroid stress
S = np.zeros((len(X), 3, len(P))); cnt = np.zeros(len(X))
for a in range(4): np.add.at(S, conn[:, a], Se); np.add.at(cnt, conn[:, a], 1)
keep = np.flatnonzero(used & ~fixed & (np.min([np.hypot(X[:, 0] - cx, X[:, 1] - cy) for cx, cy in ((10, 6), (10, 34), (230, 6), (230, 34))], axis=0) > 5))
S = S[keep] / cnt[keep, None, None]; Xk = X[keep]                         # nodal tensors, held zones dropped
vm = lambda s: np.sqrt(s[:, 0]**2 - s[:, 0] * s[:, 1] + s[:, 1]**2 + 3 * s[:, 2]**2)
VM = vm(S); S /= VM.max(); VM /= VM.max()                                 # peak of the whole family = 1 ("u = 1")
V, _, M2 = S.shape
out = {"nodes": int(V), "stations_0p5mm": int(M2), "solve_s": round(t_solve, 2), "dofs": int(len(free))}
fine = np.arange(0, M2, 2)                                                 # 1 mm stations; odd ones are held back as the truth in between
def lerp_from(idx, data, j):                                               # data given at station indices idx (uniform), value at station index j
    q = (j - idx[0]) / (idx[1] - idx[0]); a = int(np.clip(np.floor(q), 0, len(idx) - 2)); f = q - a
    return (1 - f) * data[:, :, a] + f * data[:, :, a + 1]
def err_all(recon, js): return max(float(np.abs(vm(recon(j)) - VM[:, j]).max()) for j in js)
allj = range(M2)
out["A_plain_blend_max_err_u"] = {f"{d} mm": round(err_all(lambda j, idx=np.arange(0, M2, 2 * d): lerp_from(idx, S[:, :, idx], min(j, idx[-1])), range(0, int(np.arange(0, M2, 2 * d)[-1]) + 1)), 4) for d in (1, 2, 4, 8, 16)}
# peak dip between stations: travelling hot spot max at midpoints vs truth
out["A_hotspot_at_midpoint"] = {f"{d} mm": [round(float(vm(lerp_from(np.arange(0, M2, 2 * d), S[:, :, ::2 * d], 100 * 2 + d)).max()), 3), round(float(VM[:, 200 + d].max()), 3)] for d in (1, 2, 4, 8)}
# B: two levels. coarse stations for every node + fine residual in a window per node
def two_level(dc, eps, Wfix=None):
    cidx = np.arange(0, M2, 2 * dc); last = int(cidx[-1])
    Sc = S[:, :, cidx]
    Cf = np.stack([lerp_from(cidx, Sc, j) for j in fine if j <= last], axis=2)   # coarse blend at fine stations
    fj = fine[fine <= last]; R = S[:, :, fj] - Cf
    mag = np.abs(R).max(axis=1) > eps                                      # (V, fine stations) residual matters
    has = mag.any(axis=1); first = np.where(has, mag.argmax(axis=1), 0); lastk = np.where(has, mag.shape[1] - 1 - mag[:, ::-1].argmax(axis=1), -1)
    lo = np.maximum(first - 1, 0); hi = np.minimum(lastk + 1, mag.shape[1] - 1); W = np.where(has, hi - lo + 1, 0)
    if Wfix:                                                                # fixed window centred on the largest residual
        c = np.abs(R).max(axis=1).argmax(axis=1); lo = np.clip(c - Wfix // 2, 0, mag.shape[1] - Wfix); hi = lo + Wfix - 1
    Rw = np.zeros_like(R); cols = np.arange(R.shape[2])[None, :]; m = (cols >= lo[:, None]) & (cols <= hi[:, None]) & has[:, None]
    Rw = R * m[:, None, :]
    def recon(j):
        jj = min(j, last); q = jj / 2.0; a = int(min(np.floor(q), len(fj) - 2)); f = q - a
        return lerp_from(cidx, Sc, jj) + (1 - f) * Rw[:, :, a] + f * Rw[:, :, a + 1]
    e = err_all(recon, range(0, last + 1))
    pairs = len(cidx) + (W.mean() if not Wfix else has.mean() * Wfix)
    return {"coarse_stations": int(len(cidx)), "nodes_with_window_pct": round(100 * has.mean(), 1), "window_p50_p90_max": [int(np.percentile(W[has], 50)), int(np.percentile(W[has], 90)), int(W.max())] if has.any() else None,
            "tensor_pairs_per_node": round(float(pairs), 1), "max_err_u": round(e, 4)}
out["B_two_level"] = {f"coarse {dc} mm, eps {eps}": two_level(dc, eps) for dc in (8, 16, 32) for eps in (0.002, 0.005)}
out["B_fixed_window"] = {f"coarse {dc} mm, W {W}": two_level(dc, 0.002, W) for dc, W in ((8, 16), (8, 24), (16, 32), (16, 48))}
# C: POD (global modes) alone
A2 = S[:, :, fine].reshape(V * 3, -1); Uu, sv, Vt = np.linalg.svd(A2, full_matrices=False)
def pod_err(k):
    rec = (Uu[:, :k] * sv[:k]) @ Vt[:k]; rec = rec.reshape(V, 3, -1)
    return max(float(np.abs(vm(rec[:, :, a]) - VM[:, 2 * a]).max()) for a in range(rec.shape[2]))
out["C_global_modes_only_max_err_u"] = {str(k): round(pod_err(k), 4) for k in (4, 8, 16, 32, 64)}
out["far_field_share"] = {"u_at_the_bridge_region_max": round(float(VM[(np.abs(Xk[:, 0] - 120) > 100)].max()), 3), "u_within_3mm_of_slot_wall_max": round(float(VM[np.abs(Xk[:, 1] - SY1) < 3].max()), 3)}
np.savez_compressed(sys.argv[1], S=S[:, :, fine].astype(np.float32), X=Xk.astype(np.float32), P=P[fine].astype(np.float32))
print(json.dumps(out, indent=1))
