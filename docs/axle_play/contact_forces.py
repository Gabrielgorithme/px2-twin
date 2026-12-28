"""AXLE-PRESS-CHECK: the limb's contact pressure in a CalculiX run, from forces that balance the load instead of CalculiX's printed node pressures.

CalculiX's CPRESS is a node value carried out from the contact points; on pocket.py's 1 mm elements it adds up to 30-170 % more than the force on that wall.
Here: nodal forces F = K u of the limb alone (its displacements, 10-node tets with their curved edges and 4 points, as CalculiX's own), which hold the applied loads exactly;
then the pressure >= 0, straight-line between corner nodes, whose consistent nodal forces come nearest to F along the surface's normal.
The means are then taken by LIMB-PRESS's from_ccx, unchanged.

    python -m docs.axle_play.contact_forces NAME=KEY[:CLAMP:STATE] ...      -> contact_forces.json
CLAMP (solid, onepiece, opened) and STATE (dry, shot) add LIMB-PRESS's own solver on the same case, the force per mm along the wall in both (no fit in it),
and a test of the recovery: that solver's pressure put on CalculiX's mesh as forces, found again."""
from __future__ import annotations

import json
import sys
from pathlib import Path

import numpy as np
import scipy.sparse as sp
from scipy.optimize import lsq_linear

from docs.limb_press import press as S
from px2_twin.sims.carriage_statics import fe_tet10 as T
from tools import fe

OUT = Path(__file__).resolve().parent / "contact_forces.json"


def limb(key):
    f = fe.load(key).fields()
    f = {k: f[k] for k in f}
    t = f["tets"][f["body"] == 1]
    n = np.unique(t)
    ix = np.full(len(f["nodes"]), -1)
    ix[n] = np.arange(len(n))
    return f, n, T.Mesh(f["nodes"][n].astype(float), ix[t], 0)


def nodal_forces(m, u, E, nu=0.3):
    X, D, F = m.nodes[m.tets], T._iso_D(E, nu), np.zeros((len(m.nodes), 3))
    U = u[m.tets]
    for L in T._GP4:
        dL = T._dN_dL(L)                                                   # 10 x 4, by the four barycentrics
        d = dL[:, 1:] - dL[:, :1]
        J = np.einsum("na,enb->eab", d, X)
        g = np.einsum("eba,na->enb", np.linalg.inv(J), d)                  # dN/dx
        H = np.einsum("enb,enc->ebc", g, U)                                # du_c / dx_b
        e = np.stack([H[:, 0, 0], H[:, 1, 1], H[:, 2, 2], H[:, 0, 1] + H[:, 1, 0], H[:, 1, 2] + H[:, 2, 1], H[:, 0, 2] + H[:, 2, 0]], 1) @ D
        s = e[:, [0, 3, 5, 3, 1, 4, 5, 4, 2]].reshape(-1, 3, 3) * (abs(np.linalg.det(J)) / 24)[:, None, None]
        np.add.at(F, m.tets, np.einsum("enb,ebc->enc", g, s))
    return F


def surface(m):
    """side faces of the limb inside the clamp, node normals (outward), and the matrix from corner pressures to normal nodal forces"""
    b = T.boundary_faces(m)
    c = m.nodes[b[:, :3]]
    fn = np.cross(c[:, 1] - c[:, 0], c[:, 2] - c[:, 0])
    ar = np.linalg.norm(fn, axis=1) / 2
    fn /= 2 * ar[:, None]
    mid = c.mean(1)
    fn *= np.sign(((mid - np.array([0, m.nodes[:, 1].mean(), 0.05])) * fn * [0, 1, 1]).sum(1) + 1e-12)[:, None]
    s = (abs(fn[:, 0]) < 0.5) & (mid[:, 0] < 21) & (mid[:, 0] > 3.45)
    b, ar, fn = b[s], ar[s], fn[s]
    cor = np.unique(b[:, :3])
    ic = np.full(len(m.nodes), -1)
    ic[cor] = np.arange(len(cor))
    # force per unit pressure at each corner node, as a vector on every node: integral of N6 x (corner hat) x outward normal, on the curved face
    sgn, h, r, q, v = np.sign((np.cross(m.nodes[b[:, 1]] - m.nodes[b[:, 0]], m.nodes[b[:, 2]] - m.nodes[b[:, 0]]) * fn).sum(1)), 1e-6, [], [], []
    for w, (xi, eta) in zip(T._TQ_W, T._TQ_P):
        N, L = T._N6(xi, eta), (1 - xi - eta, xi, eta)
        d1, d2 = (T._N6(xi + h, eta) - T._N6(xi - h, eta)) / (2 * h), (T._N6(xi, eta + h) - T._N6(xi, eta - h)) / (2 * h)
        n = np.cross(np.einsum("n,fnk->fk", d1, m.nodes[b]), np.einsum("n,fnk->fk", d2, m.nodes[b])) * (sgn * w / 2)[:, None]
        for i in range(6):
            for j in range(3):
                for k in range(3):
                    r.append(3 * b[:, i] + k), q.append(ic[b[:, j]]), v.append(N[i] * L[j] * n[:, k])
    A = sp.csr_matrix((np.concatenate(v), (np.concatenate(r), np.concatenate(q))), shape=(3 * len(m.nodes), len(cor)))
    nn = np.asarray(A.sum(1)).reshape(-1, 3)
    for j in range(6):                                                     # a corner node's share is near 0: its normal from its faces instead
        np.add.at(nn, b[:, j], 10 * fn * ar[:, None])
    nn /= np.maximum(np.linalg.norm(nn, axis=1), 1e-12)[:, None]
    A = sp.csr_matrix((nn.ravel(), (np.repeat(np.arange(len(nn)), 3), np.arange(nn.size))), shape=(len(nn), nn.size)) @ A
    return b, nn, cor, A


def recovered(key, E=37000.0):
    f, n, m = limb(key)
    F = nodal_forces(m, f["disp"][n].astype(float), E)
    b, nn, cor, A = surface(m)
    side = np.unique(b)
    inner = np.setdiff1d(np.arange(len(n)), np.unique(T.boundary_faces(m)))
    rhs = -(F * nn).sum(1)
    p = lsq_linear(A[side], rhs[side], bounds=(0, np.inf), max_iter=400).x
    low = side[(nn[side, 1] < -0.5)]
    chk = dict(sum_of_all_nodal_forces_N=F.sum(0).round(2).tolist(), biggest_inside_the_limb_N=round(float(abs(F[inner]).max()), 3), axle_wall_force_y_N=round(float(F[low, 1].sum()), 0),
               axle_wall_pressures_add_up_to_N=round(float((A @ p)[low] @ -nn[low, 1]), 0), misfit_pct=round(100 * float(np.linalg.norm((A @ p - rhs)[side]) / np.linalg.norm(rhs[side])), 1))
    return {**f, "cpress": spread(len(f["nodes"]), n, len(m.nodes), b, cor, p)}, chk


def means(key, E=37000.0):
    """from_ccx with the pressures recovered from forces in place of CPRESS"""
    f, chk = recovered(key, E)
    return dict(check=chk, printed_cpress=S.from_ccx(key), from_forces=read_with(f, key))


def read_with(f, key):
    real = fe.load
    fe.load = lambda k: type("R", (), {"fields": staticmethod(lambda: f)})
    try:
        return S.from_ccx(key)
    finally:
        fe.load = real


BANDS = np.array([-12.5, -10, -8, -6, -4, -2, 0, 2, 4, 6, 8, 10, 12.5])


def bands(x, F):
    q, m = np.histogram(x[:, 2], BANDS, weights=F)[0], np.histogram(x[:, 2], BANDS, weights=F * x[:, 0])[0]
    return dict(total_N=round(float(F.sum())), centre_x=round(float((x[:, 0] * F).sum() / F.sum()), 2), N_per_mm=(q / np.diff(BANDS)).round(0).tolist(), centre_x_per_band=[round(a / b, 1) if b > 5 else None for a, b in zip(m, q)])


def beside(key, clamp, state, E=37000.0):
    """LIMB-PRESS's solver on the same case; force along the axle-side wall in both; its pressure put on CalculiX's mesh and found again"""
    from scipy.interpolate import LinearNDInterpolator

    from docs.axle_play import crosscheck_one as X
    L, keep = S.build_limb(1.0, "iso" if E == 37000.0 else "iso12"), S.clamp
    S.clamp = X.solid if clamp == "solid" else keep
    try:
        C = S.on_limb(L, S.build_clamp("solid" if clamp == "solid" else "new", 1.4))
    finally:
        S.clamp = keep
    p, q, _ = S.contact(L, C, S.gap(L, **(S.SHAPES["opened"][1] if clamp != "onepiece" else {})), state, mu=0.15)
    o, x, ny = S.report(L, p, q, C), L["x"], L["n"][:, 1]
    low = (abs(L["n"][:, 0]) < 0.5) & (abs(x[:, 2]) <= 12.5) & (ny < -0.5)
    f, n, m = limb(key)
    F = nodal_forces(m, f["disp"][n].astype(float), E)
    b, nn, cor, A = surface(m)
    side = np.unique(b)
    j = side[(nn[side, 1] < -0.5) & (abs(m.nodes[side, 2]) <= 12.6)]
    out = dict(own_solver=o, wall_bands_z=BANDS.tolist(), wall_own=bands(x[low], p[low] * -ny[low]), wall_calculix=bands(m.nodes[j], F[j, 1]))
    sd = abs(L["n"][:, 0]) < 0.5
    I = LinearNDInterpolator(np.column_stack([x[sd, 0], S.length_of(x[sd], L["n"][sd])]), (p / L["area"])[sd])
    fn, N, c = np.zeros(len(m.nodes)), 12, m.nodes[b[:, :3]]
    ar = np.linalg.norm(np.cross(c[:, 1] - c[:, 0], c[:, 2] - c[:, 0]), axis=1) / 2 / N**2
    flat = nn[b[:, 3:]].mean(1)[:, 1] < -0.9
    for i in range(N):
        for k in range(N - i):
            for t in ((1 / 3, 2 / 3) if i + k < N - 1 else (1 / 3,)):
                Nn = T._N6((i + t) / N, (k + t) / N)
                P = np.einsum("n,fnk->fk", Nn, m.nodes[b])
                v = np.nan_to_num(I(np.column_stack([P[:, 0], P[:, 2]]))) * (flat & (abs(P[:, 2]) < 12.5)) * ar
                for a in range(6):
                    np.add.at(fn, b[:, a], v * Nn[a])
    r = read_with({**f, "cpress": spread(len(f["nodes"]), n, len(m.nodes), b, cor, lsq_linear(A[side], fn[side], bounds=(0, np.inf)).x)}, key)
    out["recovery_test_flat_wall_only"] = {k: dict(put_on=o[k]["mouth"], found=r[k]["mouth"]) for k in ("mean_1mm", "mean_2mm")}
    return out


def spread(n_all, n, n_limb, b, cor, p):
    """corner pressures to every node of the model, mid nodes the mean of their two corners"""
    full, pr = np.zeros(n_limb), np.zeros(n_all)
    full[cor] = p
    for a, c, d in ((0, 1, 3), (1, 2, 4), (2, 0, 5)):
        full[b[:, d]] = (full[b[:, a]] + full[b[:, c]]) / 2
    pr[n] = full
    return pr


if __name__ == "__main__":
    d = json.loads(OUT.read_text(encoding="utf-8")) if OUT.exists() else {"label": "simulated"}
    for a in sys.argv[1:]:
        name, q = a.split("=")
        key, *q = q.split(":")
        E = 12000.0 if "E12" in name else 37000.0
        d[name] = dict(key=key, **means(key, E), **(beside(key, *q, E) if q else {}))
        if q:
            print(name, "own", d[name]["own_solver"]["mean_1mm"], "2 mm", d[name]["own_solver"]["mean_2mm"]["MPa"], d[name]["from_forces"]["mean_2mm"]["MPa"], d[name]["recovery_test_flat_wall_only"], d[name]["wall_own"], d[name]["wall_calculix"], sep="\n  ")
        print(name, json.dumps(d[name]["check"]), "\n  printed", d[name]["printed_cpress"]["mean_1mm"], d[name]["printed_cpress"]["axle_wall_N"], "\n  forces ", d[name]["from_forces"]["mean_1mm"], d[name]["from_forces"]["axle_wall_N"], flush=True)
    OUT.write_text(json.dumps(d, indent=1, default=float) + "\n", encoding="utf-8", newline="\n")
