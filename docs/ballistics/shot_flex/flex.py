"""SHOT-FLEX: BAL-11's losses and the limb's flex off the static path, on p2_sized (study only, no twin change).

Setup: the shot family exactly as the twin builds it (``px2_twin.twin.service.TwinService.warm``): build definition
p2_sized, ``family_setup`` with the definition's nock kink (STR-MODEL sized cord), length kink, cam D polylines and cam
mass overrides; E_shot, latched x and dt from run_build's shot_dynamics output (the run the 11 J floor check reads).

Flex model ("tip-free modes"). BAL-03 moves limbs, tips and cams only along draw_force's static family (one
coordinate beta). BAL-11 adds the limb's own modes with the tip CLAMPED (fixed interface): the tip assembly still
follows the static path exactly. Here the interface is relaxed to what beta really holds. With beta (the string paid
out) held, the strings constrain only the axle's motion along the resultant string force on the cam (at static
equilibrium the cam's moments about its axle balance, so turning the cam with the tip does no work on the strings
to first order). So the modes are those of one side's limb pair (Euler-Bernoulli beam, root clamped, BAL-11's EI,
length and mass per length) carrying the rigid tip body (rigid limb tip + tip rest + cam, BAL-01 masses and CoMs,
cam held at its static angle relative to the tip) at its free end, with ONE constraint: axle velocity . n_F = 0,
n_F the direction of draw_force's axle load at a reference beta. Those modes include the tip body's rocking and its
sliding across the string line, which BAL-11 constrains out. They enter BAL-11's Craig-Bampton machinery unchanged
(``simulate_losses(..., modes=...)``): kinetic energy 1/2 mu beta_dot^2 + 2 beta_dot c.q_dot + 2 x 1/2 |q_dot|^2,
c = Phi^T M psi(beta), M now including the tip body and psi the static path's velocity field including the tip
node, modal damping from the loss factor (BAL-11 item 4), geometric stiffness from the clamp compression. Two-way
coupled: the energy that goes into the modes is taken from the shot by the equations themselves.

Approximations (stated in the handoff): straight beam (as BAL-11), modes computed at one reference beta (n_F and the
cam's angle relative to the tip vary over the stroke: checked by moving the reference), cam turning off its static
angle not included (cam-on-strings mode 950-1640 Hz, EFFICIENCY_GAP 3c), out-of-plane motion not included.
Everything simulated on assumed inputs (BAL-01 masses, E 35 GPa, EA, zeta, loss factor).
"""

from __future__ import annotations

import math
from dataclasses import replace
from typing import Any

import numpy as np
from scipy.linalg import eigh, null_space

from px2_twin.sims.shot_dynamics.losses import (ETA_CAP_HZ, LimbModes, beam_matrices, eta_loss, limb_modes)
from px2_twin.sims.shot_dynamics.model import family_beta, local_quadratic_d1

BUILD = "p2_sized"
GRAIN_G = 0.06479891
_CTX: dict = {}


def context() -> dict:
    """p2_sized setup, E_shot, latched x, dt, EA band: as TwinService.warm builds them (cached per process)."""
    if _CTX:
        return _CTX
    from px2_twin.core.cad_import import load_snapshot
    from px2_twin.sims.shot_dynamics.sim import family_setup
    from px2_twin.twin.build import (_v, build_design, cam_mass_overrides, cam_polylines, load_definition, nock_kink,
                                     run_build)

    import json
    import os

    defn = load_definition(BUILD)
    design = build_design(defn)
    cad = load_snapshot(_v(defn, "cad_snapshot"))
    # E_shot, latched x, dt, EA: run_build's shot_dynamics output. SHOT_FLEX_SD names a cached run_build JSON to read
    # them from (the study re-simulates BAL-03 on this family and compares the speeds to that file's rows)
    src = os.environ.get("SHOT_FLEX_SD")
    if src:
        sd = json.load(open(src, encoding="utf-8"))["sims"]["shot_dynamics"]
    else:
        res = run_build(BUILD)
        sd = res.sims["shot_dynamics"]
        sd = sd.model_dump() if hasattr(sd, "model_dump") else sd
    nky, nkr = nock_kink(defn)
    setup = family_setup(design, cad, nky, float(_v(defn, "length_kink_y")), cam_mass_overrides(defn, design, cad),
                         cam_polylines(defn, design), nock_kink_r=nkr)
    _CTX.update(defn=defn, design=design, setup=setup, sd=sd, e_shot=float(sd["E_shot_J"]),
                x_l=float(sd["latched_string_x_B"]), dt_us=float(sd["dt_us"]), ea_n=float(sd["ea_N"]),
                t_mm=float(design.limbs_strings.limb_thickness_mm), fields={})
    return _CTX


def fields(ea_kn: float):
    c = context()
    if ea_kn not in c["fields"]:
        c["fields"][ea_kn] = c["setup"].fields(ea_kn * 1e3)
    return c["fields"][ea_kn]


# ------------------------------------------------------------------------------------------------ tip-free modes

def tip_body(setup: Any, beta_ref: float) -> dict:
    """Rigid tip body of one side in the tip frame (x along the limb tangent at the free-length end, origin there):
    mass, CoM, inertia about the CoM, axle position, and n_F (unit axle-load direction) at beta_ref. SI."""
    fam = setup.family
    mm = setup.mass_model
    beta = family_beta(fam)
    i = int(np.argmin(np.abs(beta - beta_ref)))
    p = fam.pts[i]
    tip = math.radians(p["tip_deg"])
    t_hat, n_hat = np.array([math.cos(tip), math.sin(tip)]), np.array([-math.sin(tip), math.cos(tip)])
    axle, end = np.asarray(p["axle_xy"], float), np.asarray(p["limb_xy"][-1], float)
    a_ax, b_ax = float((axle - end) @ t_hat) * 1e-3, float((axle - end) @ n_hat) * 1e-3
    bod = fam.bodies
    items = []  # (m, (a, b) from end, I about own CoM)
    lc = float(mm.v("limb_tip_rigid_length"))
    m_l = bod["limb_tip_rigid_kg"]
    items.append((m_l, (bod["limb_tip_rigid_com_m"][0] + a_ax, bod["limb_tip_rigid_com_m"][1] + b_ax),
                  m_l * (lc * 1e-3) ** 2 / 12.0))
    m_r = bod["tip_rest_kg"]
    k_r = float(mm.v("tip_rest_radius_of_gyration")) * 1e-3
    items.append((m_r, (bod["tip_rest_com_m"][0] + a_ax, bod["tip_rest_com_m"][1] + b_ax), m_r * k_r ** 2))
    m_c = bod["cam_kg"]
    phi_rel = math.radians(p["phi_deg"]) - tip  # cam frame angle relative to the tip frame
    cx, cy = bod["cam_com_m"]
    ca = (cx * math.cos(phi_rel) - cy * math.sin(phi_rel) + a_ax, cx * math.sin(phi_rel) + cy * math.cos(phi_rel) + b_ax)
    items.append((m_c, ca, bod["cam_I_axle_kgm2"] - m_c * (cx * cx + cy * cy)))
    m = sum(it[0] for it in items)
    com = np.array([sum(it[0] * it[1][0] for it in items), sum(it[0] * it[1][1] for it in items)]) / m
    J = sum(it[2] + it[0] * ((it[1][0] - com[0]) ** 2 + (it[1][1] - com[1]) ** 2) for it in items)
    F = np.array([float(p.get("Fx_N") or 0.0), float(p.get("Fy_N") or 0.0)])
    if not np.any(F):
        F = np.array([float(fam.pts[-1].get("Fx_N") or 0.0), float(fam.pts[-1].get("Fy_N") or 0.0)])
    nF = F / np.linalg.norm(F)
    return dict(m=m, com=com, J=J, axle=(a_ax, b_ax), nF_tip=(float(nF @ t_hat), float(nF @ n_hat)),
                beta_ref=float(beta[i]), idx=i, items=items)


def body_mass_end(tb: dict) -> np.ndarray:
    """2x2 mass matrix of the rigid body on the end node's (w, theta): T = 1/2 m[(w' + a th')^2 + (b th')^2] + 1/2 J th'^2."""
    m, (a, b), J = tb["m"], tb["com"], tb["J"]
    return np.array([[m, m * a], [m * a, m * (a * a + b * b) + J]])


def tip_free_modes(setup: Any, n_modes: int, n_el: int = 40, beta_ref: float | None = None, t_mm: float = 5.0,
                   ei_scale: float = 1.0, constrain: str = "nF", eta_cap_hz: float | None = ETA_CAP_HZ) -> LimbModes:
    """LimbModes of the limb pair + rigid tip body, root clamped, axle held along n_F only (module doc).

    constrain: "nF" (the model), "clamp" (tip node w and theta held: BAL-11's interface with the body mass, which
    then does not matter; a cross-check against limb_modes), "free" (no constraint: not beta-consistent, not used)."""
    base = limb_modes(setup, n_modes, n_el, eta_cap_hz, 1.0, t_mm)  # BAL-11's beam: L, EI, rhoA, strain, P
    fam = setup.family
    beta = family_beta(fam)
    if beta_ref is None:
        beta_ref = 0.5 * float(beta[-1])
    tb = tip_body(setup, beta_ref)
    L, EI, rhoA = base.L_m, base.EI_Nm2 * ei_scale, base.rhoA_kgm
    K, M, G = beam_matrices(n_el, L, EI, rhoA)
    free = np.arange(2, 2 * (n_el + 1))  # root clamped; end node (w, theta) free
    Kf, Mf, Gf = K[np.ix_(free, free)], M[np.ix_(free, free)].copy(), G[np.ix_(free, free)]
    Mf[-2:, -2:] += body_mass_end(tb)
    nd = len(free)
    if constrain == "nF":
        nt, nn = tb["nF_tip"]
        a_ax, b_ax = tb["axle"]
        row = np.zeros(nd)
        row[-2], row[-1] = nn, nn * a_ax - nt * b_ax  # n_F . v_axle, v_axle = (-b th', w' + a th')
        T = null_space(row[None, :])
    elif constrain == "clamp":
        T = np.eye(nd)[:, :-2]
    else:
        T = np.eye(nd)
    Kr, Mr = T.T @ Kf @ T, T.T @ Mf @ T
    w2, V = eigh(Kr, Mr)
    nm = int(n_modes)
    Phi = T @ V[:, :nm]
    Phi = Phi / np.sqrt(np.einsum("im,ij,jm->m", Phi, Mf, Phi))[None, :]
    freq = np.sqrt(np.maximum(w2[:nm], 0.0)) / (2 * math.pi)
    Gr = Phi.T @ Gf @ Phi
    x_nodes = np.linspace(0.0, L, n_el + 1)
    h = L / n_el
    full = np.zeros((2 * (n_el + 1), nm))
    full[free] = Phi
    curv = np.zeros((n_el + 1, nm))
    cnt = np.zeros(n_el + 1)
    b0 = np.array([-6 / h ** 2, -4 / h, 6 / h ** 2, -2 / h])
    b1 = np.array([6 / h ** 2, 2 / h, -6 / h ** 2, 4 / h])
    for e in range(n_el):
        d = full[2 * e:2 * e + 4]
        curv[e] += b0 @ d
        curv[e + 1] += b1 @ d
        cnt[e] += 1
        cnt[e + 1] += 1
    curv /= cnt[:, None]
    # static path velocity field per unit beta, on every node incl. the tip node; theta at the tip node = the family's
    # tip rotation rate (the rigid body turns with it), w along the station normals as BAL-11
    limb = np.array([p["limb_xy"] for p in fam.pts], float)
    n_st = limb.shape[1]
    dl = local_quadratic_d1(beta, limb, 1.0)
    dtip = local_quadratic_d1(beta, np.radians([p["tip_deg"] for p in fam.pts]), 1.0)  # rad per mm of beta
    x_st = np.linspace(0.0, L, n_st)
    c = np.zeros((len(beta), nm))
    frac = np.zeros(len(beta))
    Mfull = np.zeros((2 * (n_el + 1),) * 2)
    Mfull[np.ix_(free, free)] = Mf
    for i in range(len(beta)):
        t = np.gradient(limb[i], axis=0)
        t /= np.linalg.norm(t, axis=1)[:, None]
        nrm = np.c_[-t[:, 1], t[:, 0]]
        psi_n = (dl[i] * nrm).sum(-1)  # mm/mm = m/m
        w = np.interp(x_nodes, x_st, psi_n)
        th = np.gradient(w, x_nodes)
        th[-1] = float(dtip[i]) * 1e3  # rad per m of beta
        vec = np.zeros(2 * (n_el + 1))
        vec[0::2], vec[1::2] = w, th
        c[i] = Phi.T @ (Mf @ vec[free])
        frac[i] = float(c[i] @ c[i]) / max(float(vec @ Mfull @ vec), 1e-30)
    if base.curv_nodes.size and np.sign(base.static_strain[-1, int(np.argmax(np.abs(base.static_strain[-1])))]) < 0:
        curv = -curv
    eta = np.array([eta_loss(fq, eta_cap_hz) for fq in freq])
    out = replace(base, freq_hz=freq, Phi=Phi, curv_nodes=curv, Gr=Gr, c=c, eta=eta, mass_frac_captured=frac,
                  EI_Nm2=EI)
    out.tip = tb  # type: ignore[attr-defined]
    return out
