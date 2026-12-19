"""SEAR-CAD session 13: what bench test 0b's E_c means for a material of Young's modulus E (quick in-house FE estimate).

Test 0b squeezes a printed sleeve (OD 6.5, ID 2.9 on a Ø3 dowel, L 10) between two flat bars and reads E_c from
E_c = 3 F t / (4 L sqrt(6.5) (a/2)^1.5), t 1.75 (the ring law of TRIG-STOPS / TRIG-STOPS2). The sear-stop rows are
written in that E_c, so a datasheet modulus has to be turned into it before it can say anything about the stop.

Model: a quarter of the ring cross-section (polar Q4 mesh, selective reduced integration so a near-incompressible
TPU does not lock), the dowel rigid and frictionless (unilateral radial contact on the bore), the bar rigid, flat and
frictionless (unilateral contact on the outer surface), symmetry on both axes. Linear small-strain elasticity: at the
100 N reading the approach is about 0.2 mm per side, about 11 % of the wall, so geometric and material stiffening
(neo-Hookean: secant modulus in compression about +7 % at 10 %, +20 % at 20 %) are left out and stated.
Plane strain (sleeve long against the contact, upper bound) and plane stress (lower bound) bracket the 3D sleeve.

Output: E_c / E at a/2 = 0.1, 0.2, 0.3 mm for nu 0.45 / 0.48.     python docs/sear_cad/bench0b_calib.py
Label: estimate (in-house linear FE, CLAUDE.md: quick estimates only).
"""
import json
import math
from pathlib import Path

import numpy as np
import scipy.sparse as sp
import scipy.sparse.linalg as spla

HERE = Path(__file__).resolve().parent
R_I, R_O = 1.5, 3.25          # bore on the Ø3 dowel (ID 2.9 is pushed onto Ø3), OD 6.5
T_LAW, D_LAW = 1.75, 6.5


def mesh(nr=36, nth=180):
    # theta from 0 (the side, y = 0 plane) to pi/2 (top, contact): graded finer toward the top
    s = np.linspace(0, 1, nth + 1)
    th = (math.pi / 2) * (1 - (1 - s) ** 1.6)
    r = np.linspace(R_I, R_O, nr + 1)
    R, TH = np.meshgrid(r, th, indexing="ij")
    X, Y = R * np.cos(TH), R * np.sin(TH)
    nid = np.arange((nr + 1) * (nth + 1)).reshape(nr + 1, nth + 1)
    els = np.stack([nid[:-1, :-1], nid[1:, :-1], nid[1:, 1:], nid[:-1, 1:]], -1).reshape(-1, 4)
    return np.c_[X.ravel(), Y.ravel()], els, nid


def stiffness(xy, els, E, nu, plane):
    if plane == "strain":
        lam, mu = E * nu / ((1 + nu) * (1 - 2 * nu)), E / (2 * (1 + nu))
    else:   # plane stress
        lam, mu = E * nu / (1 - nu ** 2), E / (2 * (1 + nu))
    Dv = lam * np.array([[1, 1, 0], [1, 1, 0], [0, 0, 0]])
    Dd = mu * np.diag([2, 2, 1])
    g = 1 / math.sqrt(3)
    gp2 = [(-g, -g), (g, -g), (g, g), (-g, g)]
    rows, cols, vals = [], [], []

    def B_at(xe, xi, eta):
        dN = 0.25 * np.array([[-(1 - eta), (1 - eta), (1 + eta), -(1 + eta)],
                              [-(1 - xi), -(1 + xi), (1 + xi), (1 - xi)]])
        J = dN @ xe
        dNx = np.linalg.solve(J, dN)
        B = np.zeros((3, 8))
        B[0, 0::2] = dNx[0]; B[1, 1::2] = dNx[1]; B[2, 0::2] = dNx[1]; B[2, 1::2] = dNx[0]
        return B, np.linalg.det(J)
    for e in els:
        xe = xy[e]
        K = np.zeros((8, 8))
        for xi, eta in gp2:
            B, dj = B_at(xe, xi, eta)
            K += B.T @ Dd @ B * dj
        B, dj = B_at(xe, 0.0, 0.0)
        K += B.T @ Dv @ B * dj * 4
        dofs = np.ravel([[2 * n, 2 * n + 1] for n in e])
        rows.append(np.repeat(dofs, 8)); cols.append(np.tile(dofs, 8)); vals.append(K.ravel())
    n = 2 * len(xy)
    return sp.csr_matrix((np.concatenate(vals), (np.concatenate(rows), np.concatenate(cols))), shape=(n, n))


def squeeze(xy, nid, K, delta, E):
    """Unilateral contacts by active set with penalty. Returns force per unit length on the quarter's bar."""
    n = 2 * len(xy)
    kp = 1e4 * E
    inner = nid[0, :]
    outer = nid[-1, :]
    y_bar = R_O - delta
    fix = np.zeros(n, bool)
    fix[2 * nid[:, -1]] = True        # x = 0 plane (theta = pi/2): ux = 0
    fix[2 * nid[:, 0] + 1] = True     # y = 0 plane: uy = 0
    free = ~fix
    act_o = xy[outer, 1] > y_bar
    act_i = np.zeros(len(inner), bool)
    for _ in range(60):
        P = sp.lil_matrix((n, n)); f = np.zeros(n)
        for k, j in enumerate(outer):
            if act_o[k]:
                P[2 * j + 1, 2 * j + 1] += kp
                f[2 * j + 1] += kp * (y_bar - xy[j, 1])
        for k, j in enumerate(inner):
            if act_i[k]:
                nx, ny = xy[j] / np.linalg.norm(xy[j])
                d = [2 * j, 2 * j + 1]
                P[d[0], d[0]] += kp * nx * nx; P[d[0], d[1]] += kp * nx * ny
                P[d[1], d[0]] += kp * nx * ny; P[d[1], d[1]] += kp * ny * ny
        A = (K + P.tocsr())[free][:, free]
        u = np.zeros(n)
        u[free] = spla.spsolve(A.tocsc(), f[free])
        vy = u[2 * outer + 1]
        pen_o = xy[outer, 1] + vy - y_bar            # > 0: penetrates the bar
        fo = np.where(act_o, -kp * pen_o, 0.0)        # reaction on the ring (downward, negative = compressive)
        ur = np.array([u[2 * j] * xy[j, 0] + u[2 * j + 1] * xy[j, 1] for j in inner]) / R_I
        fi = np.where(act_i, -kp * ur, 0.0)           # outward push of the dowel (positive = compressive)
        new_o = (act_o & (fo < 0)) | (~act_o & (pen_o > 1e-9))
        new_i = (act_i & (fi > 0)) | (~act_i & (ur < -1e-9))
        if (new_o == act_o).all() and (new_i == act_i).all():
            break
        act_o, act_i = new_o, new_i
    F_quarter = -fo.sum()
    half_width = float(xy[outer[act_o], 0].max()) if act_o.any() else 0.0
    return F_quarter, half_width


def main():
    xy, els, nid = mesh()
    xy2, els2, nid2 = mesh(24, 120)
    out = {"_label": "estimate: in-house linear FE (plane strain upper / plane stress lower bound) of bench test 0b; "
                     "E_c by the test's own formula; nonlinear stiffening left out", "cases": []}
    for plane in ("strain", "stress"):
        for nu in (0.45, 0.48):
            K = stiffness(xy, els, 1.0, nu, plane)
            K2 = stiffness(xy2, els2, 1.0, nu, plane)
            for dlt in (0.1, 0.2, 0.3):
                Fq, hw = squeeze(xy, nid, K, dlt, 1.0)
                Fq2, _ = squeeze(xy2, nid2, K2, dlt, 1.0)
                FL = 2 * Fq            # whole bar, per mm of sleeve
                Ec = 3 * FL * T_LAW / (4 * math.sqrt(D_LAW) * dlt ** 1.5)
                Ec2 = 3 * 2 * Fq2 * T_LAW / (4 * math.sqrt(D_LAW) * dlt ** 1.5)
                row = {"plane": plane, "nu": nu, "a_half_mm": dlt, "Ec_over_E": round(Ec, 3),
                       "Ec_over_E_coarse": round(Ec2, 3), "contact_half_width_mm": round(hw, 3)}
                out["cases"].append(row)
                print(row, flush=True)
    (HERE / "bench0b_calib.json").write_text(json.dumps(out, indent=1) + "\n", encoding="utf-8", newline="\n")


if __name__ == "__main__":
    main()
