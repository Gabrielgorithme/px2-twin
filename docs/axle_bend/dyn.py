"""AXLE-BEND: the same half joint in time. The load of a shot or a dry fire rises and falls in under a millisecond, the limb's twist takes
about 3 ms, the clamp rocking on the axle about 0.5 ms, so the static answer is not the peak.

Limb: straight beam elements along its brace curve, out-of-plane motion only (z, twist, edgewise), small displacements, softened by the load it carries (softening());
clamp group: rigid, mass and inertia from his CAD; axle in its bore: model.axle, tabulated; loads: traces.json. The axle's end meets the
bore's floor after `gap`, the clamp's inner face
meets the cam's flat face after `cam` (the cam is held by the other side: mirror plane). The clamp's own inertia in the bow's plane acts at its centre of mass.

    python -m docs.axle_bend.dyn      -> prints; study.py writes the results
"""
from __future__ import annotations

import json
import math

import numpy as np

from docs.axle_bend import model as M

RHO_L = 1.95e-9                       # t/mm3, pultruded glass/epoxy (1.9-2.0, assumed)
M_CL, I_CL, Z_CG = 23.68e-6, 5.0e-3, 26.2       # half group with its screws: t, t mm2, mm from the cam middle (CAD volumes x densities)
STOP_K = 5e4                          # N/mm, axle end on the floor (assumed; only has to be stiff)


def limb_matrices(state, G12=3800.0, E=M.E_LIMB, s_root=15.0, n=40):
    L = M.Limb(state, 1.0, 0.0, G12, s_root=s_root, n=n)
    N = 3 * (n + 1)
    K, Ms = np.zeros((N, N)), np.zeros((N, N))
    m_l, j_t, r_n = RHO_L * M.SEC["A"], RHO_L * (M.SEC["I_edge"] + M.SEC["I_flat"]), RHO_L * M.SEC["I_edge"]
    for e in range(n):
        l = L.len[e]
        t, nn = L.R0[e][:, 0], L.R0[e][:, 1]
        T = np.zeros((6, 6))
        for k in (0, 3):                                     # local (w, slope dw/ds = -turn about n, twist about t)
            T[k, k] = 1
            T[k + 1, k + 1:k + 3] = -nn[:2]
            T[k + 2, k + 1:k + 3] = t[:2]
        EI, GJ = E * M.SEC["I_edge"], G12 * M.SEC["J"]
        ke, me = np.zeros((6, 6)), np.zeros((6, 6))
        b = [0, 1, 3, 4]
        ke[np.ix_(b, b)] = EI / l**3 * np.array([[12, 6 * l, -12, 6 * l], [6 * l, 4 * l * l, -6 * l, 2 * l * l], [-12, -6 * l, 12, -6 * l], [6 * l, 2 * l * l, -6 * l, 4 * l * l]])
        me[np.ix_(b, b)] = m_l * l / 420 * np.array([[156, 22 * l, 54, -13 * l], [22 * l, 4 * l * l, 13 * l, -3 * l * l], [54, 13 * l, 156, -22 * l], [-13 * l, -3 * l * l, -22 * l, 4 * l * l]])
        me[1, 1] += r_n * l / 2
        me[4, 4] += r_n * l / 2
        ke[np.ix_([2, 5], [2, 5])] = GJ / l * np.array([[1, -1], [-1, 1]])
        me[np.ix_([2, 5], [2, 5])] = j_t * l / 6 * np.array([[2, 1], [1, 2]])
        i = slice(3 * e, 3 * e + 6)
        K[i, i] += T.T @ ke @ T
        Ms[i, i] += T.T @ me @ T
    return L, K, Ms


def softening(L, ang_deg):
    """Per N of axle pull on one limb: the change of the limb's out-of-plane stiffness from the load it carries in the bow's plane
    (second derivative of the rod's potential energy in the pieces' turns about x and y; model.Limb's rod with its moment at that load)."""
    a = math.radians(ang_deg)
    fh = np.array([math.cos(a), math.sin(a), 0.0])
    m = L.n + 1
    x0 = L.p0
    ax = x0[-1] + L.R0[-1] @ L.arm
    M0 = np.einsum("nji,nj->ni", L.R0, np.cross(ax - x0, fh))                  # moment per N in each piece's own axes
    R0p = np.concatenate([L.R0[:1], L.R0[:-1]])
    k0 = M.logm(np.swapaxes(R0p, 1, 2) @ L.R0)

    def en(v):                                                                  # first-order part of the bending energy and the load's work
        q = np.zeros((m, 3))
        q[:, :2] = v.reshape(m, 2)
        R = M.expm(q) @ L.R0
        Rp = np.concatenate([L.R0[:1], R[:-1]])
        dk = M.logm(np.swapaxes(Rp, 1, 2) @ R) - k0
        x = x0[0] + (R[:-1, :, 0] * L.len[:, None]).sum(0)
        return float((M0 * dk).sum() - fh @ (x + R[-1] @ L.arm))

    n2, h = 2 * m, 1e-3
    H = np.zeros((n2, n2))
    e = np.eye(n2) * h
    for i in range(n2):
        for j in range(i, n2):
            if (j // 2 - i // 2) > 1:                                          # only neighbours couple
                continue
            H[i, j] = H[j, i] = (en(e[i] + e[j]) - en(e[i] - e[j]) - en(e[j] - e[i]) + en(-e[i] - e[j])) / (4 * h * h)
    idx = np.array([3 * k + c for k in range(m) for c in (1, 2)])
    Kg = np.zeros((3 * m, 3 * m))
    Kg[np.ix_(idx, idx)] = H
    return Kg


def run(state, trace, t0, t1, G12=3800.0, E=M.E_LIMB, s_root=15.0, damp=0.02, scale=1.0, slow=1.0, dt=1e-6, stop=True, limb=True, soft=True, tie=0.0, gap=M.GAP_END, cam=M.CAM_GAP, play=None, group=(M_CL, I_CL, Z_CG), **ax):
    """play: the limb's end can turn and shift in the clamp's pocket (docs/axle_play/joint.py Pocket); None holds the two as one, as AXLE-BEND did.
    With play the clamp has its own three motions, after the limb's. group: mass, inertia and balance point of the half clamp group.
    slow > 1 stretches the load in time (a check). tie: turning stiffness, N mm/rad per clamp, of a part joining the two clamps."""
    L, K, Ms = limb_matrices(state, G12, E, s_root)
    if not limb:
        K = K * 1e-6
    M_CL, I_CL, Z_CG = group  # noqa: N806
    N = NL = K.shape[0]                                       # NL: the limb's own
    K[0, 0] += 1e7 if limb else 1.0                          # root held (its own diagonal terms are far softer)
    K[1, 1] += 1e10 if limb else 1.0
    K[2, 2] += 1e10 if limb else 1.0
    t, nn = L.R0[-1][:, 0], L.R0[-1][:, 1]
    cg = 10.0 * t + 1.3 * nn                                  # clamp's centre of mass from s 212 in the bow's plane
    zc = Z_CG - M.Z_LIMB
    m_grip = RHO_L * M.SEC["A"] * 20.0
    J = np.array([[M_CL, M_CL * cg[1], -M_CL * cg[0]], [0, 0, 0], [0, 0, 0]])
    J[1:, 0] = J[0, 1:]
    J[1:, 1:] = I_CL * np.eye(2) + M_CL * (np.array([[cg[1] ** 2, -cg[0] * cg[1]], [-cg[0] * cg[1], cg[0] ** 2]]) + zc**2 * np.eye(2))
    Ms[-3:, -3:] += np.diag([m_grip] + [RHO_L * M.SEC["I_edge"] * 20.0] * 2)        # the limb's end inside the clamp
    if play is not None:
        N = NL + 3
        K, Ms = (np.pad(q, (0, 3)) for q in (K, Ms))
        play.start(t, nn)
    Ms[-3:, -3:] += J
    tt = np.array(trace["t_ms"]) * 1e-3
    Fx, Fy, Fc = (np.array(trace[k]) * scale for k in ("Fx", "Fy", "clamp"))
    # the axle's side: lean about b against the couple on the clamp, for a range of forces
    top = 0.55 * np.hypot(Fx, Fy).max()
    Fg = np.linspace(top / 40, top, 16)
    cg_ = np.linspace(-16, 20, 55) * top
    key = (round(top, 1), json.dumps(ax, sort_keys=True))
    if key not in _TAB:
        _TAB[key] = np.array([[M.axle(F, -c, **ax)["lean"] for c in cg_] for F in Fg])
    tab = _TAB[key]
    C = (tab[:, 0] - tab[:, -1]) / (cg_[-1] - cg_[0])
    d = ax.get("d", M.D_AX)
    arm = M.OFF_T * t + M.OFF_N * nn
    zrow = np.array([1.0, arm[1], -arm[0]])
    i0 = int(np.argmax(np.hypot(Fx, Fy)))
    Kg = softening(L, math.degrees(math.atan2(Fy[i0], Fx[i0]))) if soft and limb else None
    a1 = 2 * damp / 1.2e4                                     # the same share on the limb, at the clamp's rocking frequency
    # Newmark, average acceleration; the axle and the stop enter as forces of the last step (dt is far below their period)
    A = Ms + 0.5 * dt * a1 * K + 0.25 * dt * dt * K
    Ai = np.linalg.inv(A)
    u, v, acc = np.zeros(N), np.zeros(N), np.zeros(N)
    out, us = [], []
    cr = np.array([i_ * t + j_ * -nn for i_, j_ in M.FACE])                  # corners of the inner face, from the axle
    crow = np.array([zrow + np.array([0.0, c_[1], -c_[0]]) for c_ in cr])     # their z travel (first order, as zrow)
    n_ramp = int(1.0e-3 / dt) if slow == 1.0 else int(8e-3 / dt)
    if gap < 0:                                              # an axle longer than its room spreads the clamps: put in slowly, before the load
        n_ramp = max(n_ramp, int(6e-3 / dt))
    nt = int((t1 - t0) * 1e-3 * slow / dt)
    Fd = lambda x: np.array([np.interp(x, tt, Fx), np.interp(x, tt, Fy)])  # noqa: E731
    fd = np.zeros(N)
    for i in range(-n_ramp, nt):
        x = t0 * 1e-3 + max(i, 0) * dt / slow
        F = Fd(x) / 2 * min(1.0, (i + n_ramp) / (0.7 * n_ramp))
        F2 = max(float(np.hypot(*F)), 1e-6)
        fh = np.array([F[0], F[1], 0]) / F2
        b = np.array([-fh[1], fh[0], 0])
        lost = max(0.0, F2 - np.interp(x, tt, Fc) / 2) if i >= 0 else 0.0        # what the clamp's own inertia takes
        p = np.array([u[-2], u[-1], 0.0]) + 0.5 * dt * np.array([v[-2], v[-1], 0.0])
        pb, pf = p @ b, p @ fh
        j = min(max(np.searchsorted(Fg, F2) - 1, 0), len(Fg) - 2)
        w = min(max((F2 - Fg[j]) / (Fg[j + 1] - Fg[j]), 0.0), 1.0)
        row = (1 - w) * tab[j] + w * tab[j + 1]
        mb = float(np.interp(pb, row[::-1], cg_[::-1])) if row[0] > row[-1] else float(np.interp(pb, row, cg_))
        cc = abs((1 - w) * C[j] + w * C[j + 1])
        mf = -pf / cc
        z = float(zrow @ u[-3:])
        fz = STOP_K * max(0.0, -gap * (min(1.0, (i + n_ramp) / (0.7 * n_ramp)) if gap < 0 else 1.0) - z) if stop else 0.0
        mom = -(M.Z_LIMB - M.ZC) * F2 * b - zc * lost * b + mb * b + mf * fh
        mom -= tie * pb * b
        cv = 2 * damp * math.sqrt((I_CL + M_CL * zc**2) / cc)       # damping of the clamp's rocking on the axle
        mom -= cv * np.array([v[-2], v[-1], 0.0])
        fc = STOP_K * np.clip(-cam - crow @ u[-3:], 0.0, None) if cam is not None else np.zeros(4)
        fd[-3:] = fz * zrow + fc @ crow
        fd[-2:] += mom[:2]
        if Kg is not None:
            fd = np.r_[np.zeros(N - 3), fd[-3:]]
            fd[:NL] -= (F2 - lost) * (Kg @ (u + 0.5 * dt * v)[:NL])
        if play is not None:
            fd[NL - 3:NL] = fd[NL - 3:NL] * (Kg is not None)
            on = play.forces(u + 0.5 * dt * v, v, 2 * (F2 - lost))              # on the limb's end; the clamp gets the opposite
            fd[NL - 3:NL] += on
            fd[-3:] -= on
        up = u + dt * v + 0.25 * dt * dt * acc
        vp = v + 0.5 * dt * acc
        acc = Ai @ (fd - K @ up - a1 * (K @ vp))
        u = up + 0.25 * dt * dt * acc
        v = vp + 0.5 * dt * acc
        if i >= 0:
            Mm = np.array([F2 * (M.ZC - ax.get("needle", M.L_NEEDLE) / 4) + mb, mf])
            out.append((x * 1e3, 2 * F2, float(np.hypot(*Mm)), pb, pf, fz, float(u[-3]), z + min(float(np.cross(pb * b + pf * fh, c_)[2]) for c_ in cr), float(fc.sum()), z))
            us.append(u.copy())
    o = np.array(out)
    k = int(np.argmax(o[:, 2]))
    W = math.pi * d**3 / 32
    U = np.array(us)[:, :NL]
    ed = np.array([abs((np.diff(U[k_].reshape(-1, 3)[:, 1:], axis=0) * L.R0[:-1, :2, 1]).sum(1) / L.len) for k_ in range(0, len(U), 5)])      # edgewise curvature
    sm = np.linspace(s_root, 212.0, L.n + 1)[:-1] + 0.5 * L.ds[0]
    root = ed[:, sm <= max(24.0, s_root + 4.0)].max()
    return dict(M_peak_Nmm=round(float(o[k, 2])), sigma_peak_MPa=round(float(o[k, 2]) / W, 1), t_peak_ms=round(float(o[k, 0]), 3), F_then_N=round(float(o[k, 1])),
                lean_peak_mrad=round(1e3 * float(np.hypot(o[:, 3], o[:, 4]).max()), 1), end_push_N=round(float(o[:, 5].max())), cam_push_N=round(float(o[:, 8].max())), slide_mm=round(float(o[:, 9].min()), 2), F_peak_N=round(float(o[:, 1].max())),
                face_to_cam_mm=round(float(o[:, 7].min()), 2), edge_strain_pct_max=round(float(ed.max()) * M.B / 2 * 100, 4), edge_strain_pct_root=round(float(root) * M.B / 2 * 100, 4),
                z_range_mm=[round(float(o[:, 6].min()), 2), round(float(o[:, 6].max()), 2)]), o


_TAB: dict = {}
