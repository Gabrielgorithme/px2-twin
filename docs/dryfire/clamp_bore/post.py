"""CLAMP-BORE: read the solves of bore.py. Permanent strain (PEEQ) against depth under the bore's surface, tension apart from compression.

Values are element means (mean of the element's ten nodes), beside the single-node peak, which is extrapolated and follows the mesh.
An element counts as "in tension" where its mean stress (s1+s2+s3)/3 is positive or its s1 is larger than |s3|.

    python -m docs.dryfire.clamp_bore.post <shape>:<mesh>[:r<end round>][:el][:part] ...     -> bore.json
"""
from __future__ import annotations

import json
import sys

import numpy as np
from scipy.spatial import cKDTree

from docs.dryfire.clamp_bore import bore as B
from docs.fe.crosscheck import bow_geom as BG
from tools import fe

BANDS = ((0, 0.05), (0.05, 0.1), (0.1, 0.2), (0.2, 0.3), (0.3, 0.5), (0.5, 0.8), (0.8, 1.2), (1.2, 1.8), (1.8, 2.5))


def rd(v, n=3):
    return float(f"{float(v):.{n}g}")


def tensors(s):
    return np.asarray(s, float)[:, [0, 3, 5, 3, 1, 4, 5, 4, 2]].reshape(-1, 3, 3)


CLAMP, CAP = (lambda c: (c[:, 1] > -7.5) & (c[:, 2] > -13.5)), (lambda c: c[:, 1] < -7.5)      # where the axle bears: blind end, mouth


def zone(f, L, body, surf, where):
    """Permanent strain against distance from the surface nodes `surf`, elements of one body within 2.5 mm of them."""
    T = f["tets"][f["body"] == body]
    c = L[T].mean(1)
    d, _ = cKDTree(L[surf]).query(c)
    k = (d < 2.5) & where(c)
    T, c, d = T[k], c[k], d[k]
    X = L[T[:, :4]]
    vol = np.abs(np.linalg.det(X[:, 1:] - X[:, :1])) / 6
    pq = f["peeq"][T].mean(1)
    w = np.linalg.eigvalsh(tensors(f["stress"][T].mean(1)))
    ten = (w.sum(1) > 0) | (w[:, 2] > -w[:, 0])
    out = {"by_depth": [], "volume_over_0p1pct_mm3": rd(vol[pq > 1e-3].sum()), "volume_over_1pct_mm3": rd(vol[pq > 1e-2].sum())}
    for a, b in BANDS:
        m = (d >= a) & (d < b)
        if not m.any():
            continue
        i = np.argmax(np.where(m, pq, -1))
        t = m & ten
        out["by_depth"].append(dict(depth_mm=[a, b], n=int(m.sum()), peeq_pct=rd(100 * pq[i]), at=L[T[i]].mean(0).round(2).tolist(), s1_s3_MPa=[round(w[i, 2]), round(w[i, 0])],
                                    peeq_tension_pct=rd(100 * pq[t].max()) if t.any() else 0.0))
    for q, n in ((1e-3, "0p1"), (1e-2, "1"), (3.5e-2, "3p5")):
        out[f"deepest_over_{n}pct_mm"] = rd(d[pq > q].max(), 2) if (pq > q).any() else 0.0
        j = (pq > q) & ten
        out[f"deepest_tension_over_{n}pct_mm"] = rd(d[j].max(), 2) if j.any() else 0.0
    i = np.argmax(pq * ten)
    out["worst_in_tension"] = dict(peeq_pct=rd(100 * pq[i] * ten[i]), depth_mm=rd(d[i], 2), at=c[i].round(2).tolist(), s1_s3_MPa=[round(w[i, 2]), round(w[i, 0])])
    m = pq > 1e-3
    out["box_over_0p1pct"] = [c[m].min(0).round(2).tolist(), c[m].max(0).round(2).tolist()] if m.any() else None
    n = np.unique(T)
    out["node_peak_pct"] = rd(100 * f["peeq"][n].max())
    out["s1_max_MPa"] = round(float(w[:, 2].max()))
    return out


def move(f, L):
    """Rigid move of the clamp against the axle at this load, read on the clamp's bore: least squares over the bore's surface nodes."""
    n0 = np.unique(f["tets"][f["body"] == 0])
    rr = np.hypot(L[n0][:, 0] - B.PX, L[n0][:, 1] - B.PY)
    far = n0[(rr > 6) & (L[n0][:, 2] < 12)]
    u = f["disp"][far] @ BG.R_CLAMP.T
    r = L[far] - np.array([B.PX, B.PY, -13.0])
    A = np.zeros((3 * len(far), 6))
    for i in range(3):
        A[i::3, i] = 1
    A[0::3, 4], A[0::3, 5] = r[:, 2], -r[:, 1]
    A[1::3, 3], A[1::3, 5] = -r[:, 2], r[:, 0]
    A[2::3, 3], A[2::3, 4] = r[:, 1], -r[:, 0]
    return np.linalg.lstsq(A, u.ravel(), rcond=None)[0]


def dent(f, L, q):
    """How deep the axle's end stays pressed into the clamp: the bore surface's move along the push, less the clamp's rigid move (um)."""
    n = np.unique(f["tets"][f["body"] == 0])
    rr = np.hypot(L[n, 0] - B.PX, L[n, 1] - B.PY)
    k = n[(np.abs(rr - B.RB) < 0.003) & (L[n, 1] > -7.4) & (L[n, 2] < -9.0)]
    r = L[k] - np.array([B.PX, B.PY, -13.0])
    u = f["disp"][k] @ BG.R_CLAMP.T - q[:3] - np.cross(q[3:], r)
    v = np.einsum("ij,ij->i", u[:, :2], r[:, :2]) / B.RB        # outwards = into the metal
    i = np.argmax(v)
    return dict(um=rd(1e3 * v[i]), at=L[k[i]].round(2).tolist(), um_by_z={f"{a}": rd(1e3 * v[np.abs(L[k, 2] - a) < 0.3].max(), 2) for a in (-9.5, -10.5, -11.5, -12.5, -14.5)})


def post(r):
    f = r.fields()
    L = (f["nodes"] - BG.T_CLAMP) @ BG.R_CLAMP.T
    rr = np.hypot(L[:, 0] - B.PX, L[:, 1] - B.PY)
    out = {}
    own = {b: np.unique(f["tets"][f["body"] == b]) for b in (0, 1)}
    if "peeq" in f:
        n = own[0]
        out["clamp_bore"] = zone(f, L, 0, n[(rr[n] < B.RB + 0.003) & (L[n, 2] < -8.49) & (L[n, 1] > -7.51)], CLAMP)
        out["cap_bore"] = zone(f, L, 0, n[(rr[n] < B.RB + 0.003) & (L[n, 1] < -7.99)], CAP)
    n = own[0]
    v = f["vm"]
    face = n[(np.abs(L[n, 1] + 2.45) < 0.02) & (L[n, 0] > 4) & (L[n, 0] < 17.4) & (L[n, 2] < -6) & (L[n, 2] > -12.4)]
    i = face[np.argmax(v[face])]
    out["slot_face_over_bore"] = dict(vm_MPa=round(float(v[i])), at=L[i].round(2).tolist(), peeq_pct=rd(100 * f["peeq"][face].max()) if "peeq" in f else None)
    if "peeq" in f:                                             # the slot face over the bore: permanent strain in tension, by depth
        T = f["tets"][f["body"] == 0]
        c, pq = L[T].mean(1), f["peeq"][T].mean(1)
        k = (c[:, 0] > 4) & (c[:, 0] < 17.4) & (c[:, 2] > -12.4) & (c[:, 2] < -6) & (c[:, 1] > -3.6) & (c[:, 1] < -2.45)
        out["slot_face_over_bore"].update(peeq_element_pct=rd(100 * pq[k].max()), deepest_over_0p02pct_mm=rd((-2.45 - c[k & (pq > 2e-4)][:, 1]).max(), 2) if (k & (pq > 2e-4)).any() else 0.0)
    m = own[1][(L[own[1], 2] > -21) & (L[own[1], 2] < -10.5)]
    s = np.linalg.eigvalsh(tensors(f["stress"][m]))
    zz = np.argmax(s[:, 2])
    out["axle_bending_tension_MPa"] = [round(float(s[zz, 2])), L[m[zz]].round(2).tolist()]
    q = move(f, L)
    out["clamp_move_against_axle"] = dict(mm=q[:3].round(4).tolist(), mrad=(1e3 * q[3:]).round(2).tolist())
    return out


def main():
    d = json.loads(B.OUT.read_text(encoding="utf-8")) if B.OUT.exists() else {}
    for a in sys.argv[1:]:
        q = a.split(":")
        r_end = next((float(x[1:]) for x in q[2:] if x[0] == "r"), 0.5)
        c = B.case(q[0], q[1], r_end, "el" not in q, part="part" in q)
        r = fe.load(fe.case_key(c, where=B.WHERE))
        ra = r["reaction_audit"]
        d[a] = dict(key=r["key"], label="simulated", h_mm=B.MESH[q[1]], axle_end_round_mm=r_end, n_nodes=r["n_nodes"], axle_N=B.G.PIN, yield_MPa=460,
                    equilibrium_error_pct=ra["equilibrium_error_pct"], reactions_N=r["reactions"], **post(r))
        B.OUT.write_text(json.dumps(d, indent=1, default=float) + "\n", encoding="utf-8", newline="\n")
        print(a, json.dumps(d[a], default=float), flush=True)


if __name__ == "__main__":
    main()
