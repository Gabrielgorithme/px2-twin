"""TWIN-GPU reference implementation, backend side (coordinator, 2026-12-06).

VERIFIED: both blocks were run with the project's Python from C:\\PX2work\\main and printed:
  A gram: build 26 ms once, peaks for 241 samples x 50000 verts 81 ms, max rel err 1.1e-07   (vs brute force)
  C fe surface: 87148 nodes, 50002 tets -> 39768 surface vertices, 79584 triangles, 259 ms; mid-side max offset
    0.000 mm; area 13159.9 mm2 (twin GLB: 13154.2); edge median 0.36 max 1.98 mm; open edges 0
    (study a1c13faeb28921f8 = SliderBody_MidPlateV2#1, fields.npz of the FE cache)

Rejected alternative, also run: splitting the twin mesh's long edges at their midpoints (conforming, area exact) gives
45,498 vertices at 3 mm and over 131,000 at 1.5 mm on the same plate, most of them in thin fans around the holes, with
values still interpolated. The FE surface has fewer vertices, exact node values and is fine where the stress varies.

Use: `gram` + `peak_u` in px2_twin/twin/fe_fields.py (GPU-2), `fe_surface` in tools/fe/twin.py (FE-DMESH).
"""
from __future__ import annotations

import numpy as np

# ---------------------------------------------------------------- A. exact live peak of a multi-load field
# von Mises squared is a quadratic form: vM^2(s) = s^T M s, s = [xx, yy, zz, xy, yz, zx].
# For s = sum_k w_k s_k:  vM^2 = sum_ij w_i w_j <s_i, s_j>_M.  The K x K products per vertex are computed once per
# field; every sample is then one small matrix product instead of a 6-component sum over all vertices.
_M = np.zeros((6, 6))
_M[:3, :3] = 1.5 * np.eye(3) - 0.5      # 1 on the diagonal, -0.5 off it
_M[3:, 3:] = 3.0 * np.eye(3)


def gram(B: np.ndarray, allow: float):
    """B (K, V, 6) basis stresses in MPa. Returns the packed upper triangle (V, K(K+1)/2), already divided by
    allowable^2 and with off-diagonal terms doubled, plus the index pairs. Pass only the vertices that count
    (drop not_converged and held-face vertices before calling)."""
    K = B.shape[0]
    iu, ju = np.triu_indices(K)
    BM = B @ _M                                               # (K, V, 6)
    G = np.einsum("pva,pva->pv", BM[iu], B[ju]).T / allow**2   # (V, P)
    mult = np.where(iu == ju, 1.0, 2.0)
    return (G * mult).astype(np.float32), iu, ju


def peak_u(Gp: np.ndarray, iu, ju, W: np.ndarray, chunk: int = 32):
    """W (S, K) signed weights per sample. Returns the peak u per sample (S,) and the vertex index where it sits."""
    Phi = (W[:, iu] * W[:, ju]).astype(np.float32)            # (S, P)
    pk = np.empty(len(W))
    at = np.empty(len(W), int)
    for a in range(0, len(W), chunk):                         # chunked: (chunk, V) floats at a time
        u2 = Phi[a:a + chunk] @ Gp.T
        at[a:a + chunk] = u2.argmax(1)
        pk[a:a + chunk] = np.sqrt(np.maximum(u2.max(1), 0.0))
    return pk, at


def vm(s: np.ndarray) -> np.ndarray:
    """Brute-force von Mises of (..., 6) stresses, for the tests."""
    d = s[..., :3] - np.roll(s[..., :3], -1, axis=-1)
    return np.sqrt(0.5 * (d**2).sum(-1) + 3.0 * (s[..., 3:] ** 2).sum(-1))


# ---------------------------------------------------------------- C. the FE mesh's own surface as the display mesh
# Face node order (corner, corner, corner, mid 0-1, mid 1-2, mid 2-0) for the four faces of a C3D10 tet with
# corners 0-3 and mid-sides 4-9 as stored in fields.npz. Checked on the demo study: every mid node sits exactly
# at the middle of its two corners with this table.
_FACE = np.array([[0, 1, 2, 4, 5, 6], [0, 3, 1, 7, 8, 4], [1, 3, 2, 8, 9, 5], [0, 2, 3, 6, 9, 7]])


def fe_surface(tets: np.ndarray, full: bool = True):
    """tets (T, 10) connectivity of ONE body (filter fields.npz 'body' first).
    Returns (tri (n, 3) node indices, used node ids). full=True: each boundary face as 4 flat triangles on its
    6 nodes (desktop). full=False: 1 triangle on the 3 corner nodes, a quarter of the triangles (phone)."""
    f = tets[:, _FACE].reshape(-1, 6)
    key = np.sort(f[:, :3], axis=1)
    _, inv, cnt = np.unique(key, axis=0, return_inverse=True, return_counts=True)
    b = f[cnt[inv.ravel()] == 1]                              # a face owned by a single tet is on the boundary
    a, b_, c, ab, bc, ca = b.T
    if not full:
        tri = np.stack((a, b_, c), 1)
    else:
        tri = np.concatenate([np.stack(t, 1) for t in ((a, ab, ca), (ab, b_, bc), (ca, bc, c), (ab, bc, ca))])
    return tri, np.unique(tri)


if __name__ == "__main__":
    import time

    rng = np.random.default_rng(1)
    K, V, S, allow = 3, 50_000, 241, 455.0
    B = rng.normal(0, 120, (K, V, 6))
    W = rng.uniform(-0.2, 1.6, (S, K))
    t = time.perf_counter(); Gp, iu, ju = gram(B, allow); t1 = time.perf_counter() - t
    t = time.perf_counter(); pk, at = peak_u(Gp, iu, ju, W); t2 = time.perf_counter() - t
    ref = np.array([vm(np.tensordot(w, B, 1)).max() / allow for w in W])
    print(f"A gram: build {t1*1e3:.0f} ms once, peaks for {S} samples x {V} verts {t2*1e3:.0f} ms, "
          f"max rel err {np.abs(pk / ref - 1).max():.1e}")

    z = np.load(r"C:\PX2work\fe_cache\a1c13faeb28921f8\fields.npz")
    P, tets = z["nodes"], z["tets"]
    for full in (True, False):
        t = time.perf_counter(); tri, used = fe_surface(tets, full); dt = time.perf_counter() - t
        A = 0.5 * np.linalg.norm(np.cross(P[tri[:, 1]] - P[tri[:, 0]], P[tri[:, 2]] - P[tri[:, 0]]), axis=1)
        e = np.sort(np.concatenate([tri[:, [0, 1]], tri[:, [1, 2]], tri[:, [2, 0]]]), axis=1)
        _, cnt = np.unique(e, axis=0, return_counts=True)
        print(f"C fe surface full={full}: {len(used)} vertices, {len(tri)} triangles, {dt*1e3:.0f} ms, "
              f"area {A.sum():.1f} mm2, open edges {(cnt != 2).sum()}")
