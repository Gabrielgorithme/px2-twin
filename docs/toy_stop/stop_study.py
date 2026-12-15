"""TOY-STOP: what the stow stop, the cushions and the lever see when the cocking lever is let go (study only).

Inputs: the lever pack of TOY-LEVER-REF (arrival energy at the stow stop per release, p2_sized), the CAD export
data/cad_exports/2026-12-07_p2 (sections of the lever arm and midarm, the stowed contacts; scratch scripts
docs/toy_stop/cad_*.py), material data (assumed, listed in INPUTS). Nothing here is in the sim DAG and nothing in
px2_twin changes.

Model (reduced, quick estimate; in-house Python FE as CLAUDE.md allows for estimates):
- the lever (PlateArm pair + ArmSpacer + dowels) as an Euler-Bernoulli beam along its axis, pinned at the pivot,
  section A(s), I(s), c(s) from the CAD mesh (2 mm stations), mass scaled to the CAD moment about the pivot;
- the chain (crank pin, curved midarm, rear pin, iglidur slider noses in the slot end caps, frame) as one
  compression-only spring on the crank node, tangential stiffness k_t = (c_beta)^2 k_axis, with c_beta =
  cos(alpha_midarm) (dx_R/dtheta) / r_crank from the closure at the stowed pose (the near-toggle ratio);
- the lever arm's top edge against the underside of the slider body (MidPlateV2 / OutPlateV2 / IgliCoating) at the
  two zones the CAD sweep found, compression-only springs with a gap of (over-rotation angle) x radius;
- the midarm, carriage and sliders lumped on the crank node with their referred inertia at stow;
- start: rigid rotation at the arrival speed (TOY-LEVER-REF's energy at the stow stop), all springs at zero force.
Explicit central differences, no damping (peak loads conservative, rebound an upper bound).
"""

from __future__ import annotations

import json
import math
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[1]

# ---------------------------------------------------------------------------------------------------------------
# inputs, each labelled; bands are the values varied once (sensitivity) and then combined (band)

INPUTS = {
    # geometry (from CAD; scripts in docs/toy_stop/, numbers copied from their JSON output)
    "pivot_B": {"value": [-229.89, 6.0], "label": "from CAD (lever manifest pivot_B)"},
    "crank_radius_mm": {"value": 86.4, "label": "from CAD (D6@Sketch1@PlateArm)"},
    "midarm_length_mm": {"value": 125.4, "label": "from CAD (D14@Sketch1@PlateMidarmV2)"},
    "rear_pin_z_B": {"value": 6.0, "label": "from CAD (rear slot z)"},
    "rear_pin_x_stowed_B": {"value": -19.1777, "label": "from CAD (saved Load pose, CAD-STOW)"},
    "over_rotation_to_frame_deg": {"value": 0.45, "band": [0.30, 0.60],
                                   "label": "from CAD (rigid over-rotation of the stowed lever to first contact, "
                                            "0.01 deg sweep); band: the slot play +-0.05 mm moves the stowed angle "
                                            "by +-0.16 deg (0.05 mm / dx_R/dtheta), assumed"},
    "frame_contact_s_mm": {"value": [222.0], "label": "from CAD (first contact at x_B -7.7..-6.3, z_B 0: the arm's "
                                                         "top edge near the tip on the underside of MidPlateV2 / "
                                                         "OutPlateV2 / IgliCoating, projected on the arm axis; it "
                                                         "spreads back to x_B -15 by 0.5 deg)"},
    # materials (assumed: handbook / maker data, not measured)
    "E_6061_MPa": {"value": 68900.0, "label": "assumed (handbook)"},
    "E_7075_MPa": {"value": 71700.0, "label": "assumed (handbook)"},
    "rho_6061_g_mm3": {"value": 2.70e-3, "label": "assumed (CAD material card)"},
    "Sy_6061_MPa": {"value": 276.0, "label": "assumed (6061-T6 handbook minimum)"},
    "Sy_7075_MPa": {"value": 503.0, "label": "assumed (7075-T6 handbook minimum)"},
    "Rm_dowel_MPa": {"value": 1300.0, "label": "assumed (hardened ISO 8734 m6, DESIGN_LOCK section 4)"},
    "E_W300_MPa": {"value": 3500.0, "band": [2500.0, 4500.0], "label": "assumed (preset E_slider_MPa; band)"},
    "W300_limit_MPa": {"value": 60.0, "label": "assumed (igus maximum surface pressure, slider_beam's limit)"},
    # chain series stiffness along the midarm axis (N/mm)
    "k_midarm_N_mm": {"value": None, "band_scale": [0.7, 1.3],
                      "label": "simulated (Castigliano on the CAD midarm sections: axial + eccentricity bending; "
                               "band assumed for the section approximation)"},
    "k_noses_N_mm": {"value": None, "band_scale": [1.0, 2.0],
                     "label": "simulated (Winkler columns of the W300 nose crescent, E_W300, engaged 2 x (4.0 + 2.0) "
                              "mm); x2 when the front-pin sliders (0.011 mm behind) share"},
    "k_rear_pin_N_mm": {"value": 180000.0, "band_scale": [0.5, 2.0], "label": "assumed (Ø5 dowel bending over "
                                                                              "~6 mm spans, 3EI/L^3 per side)"},
    "k_crank_pin_N_mm": {"value": 90000.0, "band_scale": [0.5, 2.0], "label": "assumed (Ø3 dowel in the plate "
                                                                              "stack)"},
    "k_pivot_N_mm": {"value": 90000.0, "band_scale": [0.5, 2.0], "label": "assumed (Ø3 pivot dowel)"},
    "k_frame_N_mm": {"value": 120000.0, "band_scale": [0.5, 2.0],
                     "label": "assumed (slider-body plates pivot -> slot cap, E A / L, A ~ 360 mm^2, L 210 mm)"},
    "k_frame_contact_N_mm": {"value": 60000.0, "band": [20000.0, 200000.0],
                             "label": "assumed (aluminium edge on plate underside, local + plate flange flex, per "
                                      "zone)"},
    "inertia_scale": {"value": 1.0, "band": [0.9, 1.1], "label": "assumed (TOY-LEVER-REF's inertia band)"},
}

# CAD numbers produced by the docs/toy_stop/cad_*.py scripts (from CAD)
CAD_JSON = HERE / "cad_contacts.json"


def _v(k):
    return INPUTS[k]["value"]


# ---------------------------------------------------------------------------------------------------------------
# closure at the stowed pose

def closure(xR: float, r: float, L: float, piv=None, zR: float | None = None) -> dict:
    """Crank pin J (lower solution, as LeverKinematics._joint) for the rear pin at (xR, zR); theta = |atan2|."""
    px, pz = piv or _v("pivot_B")
    zR = _v("rear_pin_z_B") if zR is None else zR
    dx, dz = xR - px, zR - pz
    d = math.hypot(dx, dz)
    a = (r * r - L * L + d * d) / (2 * d)
    h = math.sqrt(max(r * r - a * a, 0.0))
    ex, ez = dx / d, dz / d
    c1 = (px + a * ex - h * ez, pz + a * ez + h * ex)
    c2 = (px + a * ex + h * ez, pz + a * ez - h * ex)
    J = c1 if c1[1] < c2[1] else c2
    return {"J": J, "th": abs(math.atan2(J[1] - pz, J[0] - px))}


def stow_ratios() -> dict:
    r, L, xR = _v("crank_radius_mm"), _v("midarm_length_mm"), _v("rear_pin_x_stowed_B")
    e = 1e-4
    a, b = closure(xR + e, r, L), closure(xR - e, r, L)
    c = closure(xR, r, L)
    dth_dx = (a["th"] - b["th"]) / (2 * e)            # rad per mm of rear pin
    dx_dth = 1.0 / dth_dx                              # mm per rad (negative: theta falls as x rises)
    J = c["J"]
    alpha = math.atan2(_v("rear_pin_z_B") - J[1], xR - J[0])      # midarm direction
    px, pz = _v("pivot_B")
    crank = math.atan2(J[1] - pz, J[0] - px)
    return {"theta_stow_deg": math.degrees(c["th"]), "J": J, "dxR_dtheta_mm_per_rad": abs(dx_dth),
            "midarm_angle_deg": math.degrees(alpha), "crank_angle_deg": math.degrees(crank),
            "crank_midarm_angle_deg": math.degrees(alpha - crank),
            "c_beta": math.cos(alpha) * abs(dx_dth) / r}


# ---------------------------------------------------------------------------------------------------------------
# chain stiffness

def nose_stiffness(E: float, t_total: float) -> float:
    """W300 nose crescent between the Ø5 bore (centre 0) and the R3.05 nose (centre +2.5), columns along x."""
    z = np.linspace(-2.4999, 2.4999, 2001)
    Lz = 2.5 + np.sqrt(3.05 ** 2 - z ** 2) - np.sqrt(2.5 ** 2 - z ** 2)
    return E * t_total * float(np.trapezoid(1.0 / Lz, z))


def midarm_stiffness(sec: dict, E: float) -> dict:
    rows = sec["midarm"]["rows"]
    s = np.array([x["s"] for x in rows])
    A = np.array([x["A"] for x in rows])
    I = np.array([x["I"] for x in rows])
    cv = np.array([x["cv"] for x in rows])
    c = np.array([x["c"] for x in rows])
    C_ax = float(np.trapezoid(1.0 / (E * A), s))
    C_b = float(np.trapezoid(cv ** 2 / (E * I), s))
    # stress per newton of midarm compression, worst station: F/A + F e c / I
    sig = 1.0 / A + np.abs(cv) * c / I
    i = int(np.argmax(sig))
    return {"k_N_mm": 1.0 / (C_ax + C_b), "C_axial": C_ax, "C_ecc": C_b, "stress_per_N": float(sig[i]),
            "worst_s_mm": float(s[i]), "worst_e_mm": float(cv[i]), "worst_I_mm4": float(I[i])}


def chain(sec: dict, scales: dict | None = None, E_W: float | None = None) -> dict:
    sc = {k: 1.0 for k in ("k_midarm_N_mm", "k_noses_N_mm", "k_rear_pin_N_mm", "k_crank_pin_N_mm", "k_pivot_N_mm",
                           "k_frame_N_mm")}
    sc.update(scales or {})
    mid = midarm_stiffness(sec, _v("E_7075_MPa"))
    k = {"k_midarm_N_mm": mid["k_N_mm"],
         "k_noses_N_mm": nose_stiffness(E_W or _v("E_W300_MPa"), 2 * (4.0 + 2.0)),
         "k_rear_pin_N_mm": _v("k_rear_pin_N_mm"), "k_crank_pin_N_mm": _v("k_crank_pin_N_mm"),
         "k_pivot_N_mm": _v("k_pivot_N_mm"), "k_frame_N_mm": _v("k_frame_N_mm")}
    k = {n: v * sc[n] for n, v in k.items()}
    ka = 1.0 / sum(1.0 / v for v in k.values())
    return {"parts": k, "k_axis_N_mm": ka, "midarm": mid}


# ---------------------------------------------------------------------------------------------------------------
# beam model of the lever

def lever_beam(sec: dict, I_lever_kgm2: float, ne: int = 56) -> dict:
    rows = [x for x in sec["arm"]["rows"] if x["s"] >= 0.0 and x.get("A", 0) > 0]
    s_tab = np.array([x["s"] for x in rows])
    A_tab = np.array([x["A"] for x in rows])
    I_tab = np.array([x["I"] for x in rows])
    c_tab = np.array([x["c"] for x in rows])
    Ltot = float(np.hypot(*(np.array(sec["arm"]["tip"]) - np.array(sec["arm"]["pivot"]))))
    xs = np.linspace(0.0, Ltot, ne + 1)
    rho = _v("rho_6061_g_mm3")
    Ipiv_sec = float(np.trapezoid(rho * A_tab * s_tab ** 2, s_tab)) * 1e-9      # kg m^2
    mscale = I_lever_kgm2 / Ipiv_sec
    E = _v("E_6061_MPa")
    n = 2 * (ne + 1)
    K = np.zeros((n, n))
    M = np.zeros((n, n))
    el = []
    for e in range(ne):
        a, b = xs[e], xs[e + 1]
        le = b - a
        sm = np.linspace(a, b, 9)
        Ie = float(np.mean(np.interp(sm, s_tab, I_tab)))            # mm^4 (mean over the element)
        Ae = float(np.mean(np.interp(sm, s_tab, A_tab)))
        ce = float(np.interp(0.5 * (a + b), s_tab, c_tab))
        Imin = float(np.min(np.interp(sm, s_tab, I_tab)))
        # units: N, mm, kg -> use N, mm, tonne (t = 1000 kg) so that F = m a in N with mm/s^2
        EI = E * Ie
        k = EI / le ** 3 * np.array([[12, 6 * le, -12, 6 * le], [6 * le, 4 * le * le, -6 * le, 2 * le * le],
                                     [-12, -6 * le, 12, -6 * le], [6 * le, 2 * le * le, -6 * le, 4 * le * le]])
        mlin = rho * Ae * mscale * 1e-6                               # tonne/mm  (g/mm -> t/mm)
        m = mlin * le / 420 * np.array([[156, 22 * le, 54, -13 * le], [22 * le, 4 * le * le, 13 * le, -3 * le * le],
                                         [54, 13 * le, 156, -22 * le], [-13 * le, -3 * le * le, -22 * le, 4 * le * le]])
        idx = [2 * e, 2 * e + 1, 2 * e + 2, 2 * e + 3]
        K[np.ix_(idx, idx)] += k
        M[np.ix_(idx, idx)] += m
        # section modulus for the stress check: the smallest I in the element with its fibre distance
        Za = float(np.interp(a, s_tab, I_tab) / np.interp(a, s_tab, c_tab))
        Zb = float(np.interp(b, s_tab, I_tab) / np.interp(b, s_tab, c_tab))
        el.append({"a": a, "b": b, "EI": EI, "Za": Za, "Zb": Zb, "I": Ie, "c": ce, "Imin": Imin})
    # end moments of every element from the nodal vector: M = EI w'' at both ends (Hermite)
    B = np.zeros((2 * ne, n))
    for e, d in enumerate(el):
        le = d["b"] - d["a"]
        B[2 * e, 2 * e: 2 * e + 4] = d["EI"] * np.array([-6 / le ** 2, -4 / le, 6 / le ** 2, -2 / le])
        B[2 * e + 1, 2 * e: 2 * e + 4] = d["EI"] * np.array([6 / le ** 2, 2 / le, -6 / le ** 2, 4 / le])
    zinv = np.array([[1.0 / d["Za"], 1.0 / d["Zb"]] for d in el]).ravel()
    return {"x": xs, "K": K, "M": M, "el": el, "B": B, "zinv": zinv, "mscale": mscale, "Ipiv_sections_kgm2": Ipiv_sec, "L": Ltot}


def impact(beam: dict, case: dict, record: bool = False) -> dict:
    """One impact. case: omega0 (rad/s), k_t (N/mm, at the crank node), s_crank, m_crank (t), contacts [(s, gap_mm,
    k)], t_end (s)."""
    xs = beam["x"]
    K, M = beam["K"].copy(), beam["M"].copy()
    nn = len(xs)
    ic = int(np.argmin(np.abs(xs - case["s_crank"])))
    M[2 * ic, 2 * ic] += case["m_crank"]
    free = np.arange(1, 2 * nn)                       # w at the pivot fixed
    Kf, Mf = K[np.ix_(free, free)], M[np.ix_(free, free)]
    Minv = np.linalg.inv(Mf)
    # stable step from the highest frequency
    wmax = math.sqrt(max(np.linalg.eigvals(Minv @ Kf).real))
    kmax = case["k_t"] + sum(c[2] for c in case["contacts"])
    mmin = float(np.min(np.diag(Mf)[0::2]))
    wmax = max(wmax, math.sqrt(kmax / mmin)) * 1.2
    dt = 0.5 * 2.0 / wmax
    u = np.zeros(2 * nn)
    v = np.zeros(2 * nn)
    v[0::2] = case["omega0"] * xs            # mm/s
    v[1::2] = case["omega0"]
    vf = v[free].copy()
    uf = np.zeros_like(vf)
    cn = [int(np.argmin(np.abs(xs - c[0]))) for c in case["contacts"]]

    def force(uf_):
        uu = np.zeros(2 * nn)
        uu[free] = uf_
        f = -K @ uu
        wc = uu[2 * ic]
        Fc = case["k_t"] * wc if wc > 0 else 0.0
        f[2 * ic] -= Fc
        Fk = []
        for (s, g, k), j in zip(case["contacts"], cn):
            pen = uu[2 * j] - g
            F = k * pen if pen > 0 else 0.0
            f[2 * j] -= F
            Fk.append(F)
        return f[free], Fc, Fk, uu

    a = Minv @ force(uf)[0]
    nsteps = int(case["t_end"] / dt) + 1
    peak = {"F_chain_t": 0.0, "F_contact": [0.0] * len(cn), "M_end": np.zeros(2 * len(beam["el"])),
            "sig_end": np.zeros(2 * len(beam["el"]))}
    t_sep = None
    started = False
    hist = []
    for i in range(nsteps):
        vh = vf + 0.5 * dt * a
        uf = uf + dt * vh
        f, Fc, Fk, uu = force(uf)
        a = Minv @ f
        vf = vh + 0.5 * dt * a
        peak["F_chain_t"] = max(peak["F_chain_t"], Fc)
        peak["F_contact"] = [max(p, q) for p, q in zip(peak["F_contact"], Fk)]
        busy = Fc > 0 or any(F > 0 for F in Fk)
        if busy:
            started = True
        mom = np.abs(beam["B"] @ uu)
        np.maximum(peak["M_end"], mom, out=peak["M_end"])
        np.maximum(peak["sig_end"], mom * beam["zinv"], out=peak["sig_end"])
        if record and i % 20 == 0:
            hist.append((i * dt, Fc, *Fk))
        if started and not busy and t_sep is None:
            t_sep = (i + 1) * dt
            break
    # rebound: angular momentum about the pivot over the moment of inertia
    vv = np.zeros(2 * nn)
    vv[free] = vf
    Mfull = M
    H = float(xs @ (Mfull[0::2, :] @ vv)) + float(np.sum(Mfull[1::2, :] @ vv))
    Ipv = float(xs @ (Mfull[0::2, 0::2] @ xs) + 2 * xs @ np.sum(Mfull[0::2, 1::2], axis=1) +
                np.sum(Mfull[1::2, 1::2]))
    omega_after = H / Ipv
    j = int(np.argmax(peak["sig_end"]))
    ends = np.ravel([[d["a"], d["b"]] for d in beam["el"]])
    out = {"dt_s": dt, "t_contact_s": t_sep, "F_chain_tangential_N": float(peak["F_chain_t"]),
           "F_frame_contact_N": [float(x) for x in peak["F_contact"]],
           "M_at_peak_stress_Nmm": float(peak["M_end"][j]), "M_peak_Nmm": float(peak["M_end"].max()),
           "sigma_arm_peak_MPa": float(peak["sig_end"][j]), "sigma_arm_at_s_mm": float(ends[j]),
           "omega_after_over_before": omega_after / case["omega0"]}
    if record:
        out["history"] = hist
    return out


# ---------------------------------------------------------------------------------------------------------------
# checks against the allowables

def checks(o: dict, ratios: dict, ch: dict, share_rear: float = 1.0) -> dict:
    """Stresses of one impact against each part's allowable (static, assumed handbook values)."""
    Fm = o["F_chain_tangential_N"] / ratios["c_beta"]              # midarm compression (N)
    Fx = Fm * math.cos(math.radians(ratios["midarm_angle_deg"]))  # along the rear slot
    tau_allow = 0.6 * _v("Rm_dowel_MPa")
    rows = {
        "lever_arm_bending": (o["sigma_arm_peak_MPa"], _v("Sy_6061_MPa"), "PlateArm pair, 6061-T6, elastic peak at "
                              f"s {o['sigma_arm_at_s_mm']:.0f} mm from the pivot"),
        "midarm_compression_bending": (Fm * ch["midarm"]["stress_per_N"], _v("Sy_7075_MPa"),
                                       "PlateMidarmV2 pair, 7075-T6, F/A + F e c/I at s "
                                       f"{ch['midarm']['worst_s_mm']:.0f} mm (e {ch['midarm']['worst_e_mm']:.1f} mm)"),
        "crank_pin_shear": (Fm / (2 * math.pi * 1.5 ** 2), tau_allow, "3x27 dowel, 2 shear planes"),
        "pivot_pin_shear": (Fm / (2 * math.pi * 1.5 ** 2), tau_allow, "3x33 dowel, 2 shear planes (radial load "
                            "~ midarm force)"),
        "rear_pin_shear": (Fm / (2 * math.pi * 2.5 ** 2), tau_allow, "5x33 dowel, 2 shear planes"),
        "W300_nose_pressure": (share_rear * Fx / (5.0 * 12.0), _v("W300_limit_MPa"),
                               "4.3x0 + 2x2 RearPin_D5 noses, projected 5 mm x 12 mm engaged"),
    }
    return {k: {"stress_MPa": v[0], "allowable_MPa": v[1], "ratio": v[0] / v[1], "what": v[2]}
            for k, v in rows.items()} | {"_forces": {"midarm_N": Fm, "rear_pin_along_slot_N": Fx,
                                                     "frame_contacts_N": o["F_frame_contact_N"]}}


def worst_ratio(c: dict) -> tuple[str, float]:
    k = max((k for k in c if not k.startswith("_")), key=lambda k: c[k]["ratio"])
    return k, c[k]["ratio"]


# ---------------------------------------------------------------------------------------------------------------
# the study

def setup(lever_in: dict, sec: dict, inertia_scale: float = 1.0, scales: dict | None = None,
          E_W: float | None = None, ne: int = 40) -> dict:
    R = stow_ratios()
    ch = chain(sec, scales, E_W)
    r = _v("crank_radius_mm")
    I_lever = lever_in["I_lever_kgm2"] * inertia_scale
    I_stow = lever_in["I_stow_kgm2"] * inertia_scale
    beam = lever_beam(sec, I_lever, ne)
    kt = R["c_beta"] ** 2 * ch["k_axis_N_mm"]
    return {"R": R, "ch": ch, "beam": beam, "k_t": kt, "k_theta_Nm_rad": kt * r * r * 1e-3, "I_stow": I_stow,
            "m_crank_t": (I_stow - I_lever) / (r * 1e-3) ** 2 * 1e-3, "r": r}


def run_case(S: dict, E_J: float, over_deg: float | None = None, k_contact: float | None = None,
             contacts: list | None = None, record: bool = False, share_rear: float = 1.0) -> dict:
    over = math.radians(_v("over_rotation_to_frame_deg") if over_deg is None else over_deg)
    kc = _v("k_frame_contact_N_mm") if k_contact is None else k_contact
    if contacts is None:
        contacts = [(s, s * over, kc) for s in _v("frame_contact_s_mm")]
    w0 = math.sqrt(2.0 * E_J / S["I_stow"])
    case = {"omega0": w0, "k_t": S["k_t"], "s_crank": S["r"], "m_crank": S["m_crank_t"], "contacts": contacts,
            "t_end": 0.03}
    o = impact(S["beam"], case, record)
    c = checks(o, S["R"], S["ch"], share_rear)
    k, w = worst_ratio(c)
    return {"E_J": E_J, "omega0": w0, "impact": o, "checks": c, "worst": k, "worst_ratio": w}


def energy_limit(S: dict, iters: int = 12, **kw) -> dict:
    """Largest arrival energy whose every elastic stress stays within its allowable (geometric bisection on E,
    bracket 0.01-13 J; 12 halvings resolve it to 0.3 %)."""
    lo, hi = 1e-2, 13.0
    if run_case(S, hi, **kw)["worst_ratio"] <= 1.0:
        return {"E_limit_J": hi, "bounded": False}
    if run_case(S, lo, **kw)["worst_ratio"] > 1.0:
        return {"E_limit_J": lo, "bounded": True, "below_bracket": True}
    for _ in range(iters):
        mid = math.sqrt(lo * hi)
        if run_case(S, mid, **kw)["worst_ratio"] <= 1.0:
            lo = mid
        else:
            hi = mid
    r = run_case(S, lo, **kw)
    return {"E_limit_J": lo, "bounded": True, "governing": r["worst"], "chain_energy_before_frame_J": None}


def sensitivity(lever_in: dict, sec: dict, E_J: float) -> list[dict]:
    """Each input once over its band at arrival energy E_J (rule 2)."""
    base = setup(lever_in, sec)
    rows = []

    def summ(name, val, r):
        c = r["checks"]
        rows.append({"input": name, "value": val, "worst": r["worst"], "worst_ratio": r["worst_ratio"],
                     "arm_ratio": c["lever_arm_bending"]["ratio"], "midarm_N": c["_forces"]["midarm_N"],
                     "frame_contacts_N": c["_forces"]["frame_contacts_N"],
                     "rebound": r["impact"]["omega_after_over_before"]})

    summ("nominal", None, run_case(base, E_J))
    for v in INPUTS["over_rotation_to_frame_deg"]["band"]:
        summ("over_rotation_to_frame_deg", v, run_case(base, E_J, over_deg=v))
    for v in INPUTS["k_frame_contact_N_mm"]["band"]:
        summ("k_frame_contact_N_mm", v, run_case(base, E_J, k_contact=v))
    for v in INPUTS["E_W300_MPa"]["band"]:
        summ("E_W300_MPa", v, run_case(setup(lever_in, sec, E_W=v), E_J))
    for k in ("k_midarm_N_mm", "k_noses_N_mm", "k_rear_pin_N_mm", "k_crank_pin_N_mm", "k_pivot_N_mm", "k_frame_N_mm"):
        for f in INPUTS[k]["band_scale"]:
            if f == 1.0:
                continue
            summ(k + " x", f, run_case(setup(lever_in, sec, scales={k: f}), E_J,
                                       share_rear=0.5 if k == "k_noses_N_mm" else 1.0))
    for v in INPUTS["inertia_scale"]["band"]:
        summ("inertia_scale", v, run_case(setup(lever_in, sec, inertia_scale=v), E_J))
    summ("beam elements 60 (convergence)", 60, run_case(setup(lever_in, sec, ne=60), E_J))
    summ("no frame contact (if the lever had room)", None, run_case(base, E_J, contacts=[]))
    return rows


# ---------------------------------------------------------------------------------------------------------------
# inputs from the lever pack (TOY-LEVER-REF) and the latch pack's established hand-over work (TOY-LATCH-TAB)

HANDOVER_WORK_J = 1.714          # simulated (STR-HAND statics, slot friction not deducted), docs/established/TOY-LATCH-TAB.md
HANDOVER_FROM_DEG, HANDOVER_TO_DEG = 139.689, 123.253   # rear stop -> teeth leave the cord (TOY-LATCH-TAB event table)


def lever_inputs(build: str = "p2_sized") -> dict:
    import sys
    sys.path.insert(0, str(REPO))
    from px2_twin.sims.toy_dynamics import lever_model as L
    from px2_twin.twin import toy_pack as TP

    pack = TP.get_pack(build, "lever")
    m = pack["manifest"]
    c = m["constants"]
    stow = pack["tables"]["stow"]
    I_stow = float(stow["columns"]["I_kgm2"]["values"][0])
    rows = m["release_band"]["rows"]
    rel = {}
    for r in rows:
        rel.setdefault(round(r["release_deg"], 2), []).append(r)
    releases = []
    for deg, rs in sorted(rel.items()):
        nom = [r for r in rs if abs(r["mu"] - c["mu"]) < 1e-9 and abs(r["inertia_scale"] - 1.0) < 1e-9][0]
        Es = [r["ke_stow_J"] for r in rs]
        releases.append({"release_deg": deg, "E_stow_J": nom["ke_stow_J"], "E_stow_band_J": [min(Es), max(Es)],
                         "E_catch_J": nom["ke_lever_catch_J"], "t_stow_ms": nom["t_stow_ms"],
                         "t_stow_band_ms": [min(r["t_stow_ms"] for r in rs), max(r["t_stow_ms"] for r in rs)],
                         "grip_speed_catch_mps": nom["grip_speed_mps"],
                         "grip_speed_stow_mps": math.sqrt(2 * nom["ke_stow_J"] / I_stow) * c["grip_radius_m"],
                         "grip_speed_stow_band_mps": [math.sqrt(2 * r["ke_stow_J"] / (I_stow * r["inertia_scale"])) *
                                                      c["grip_radius_m"] for r in (min(rs, key=lambda r: r["ke_stow_J"] /
                                                                                       r["inertia_scale"]),
                                                                                   max(rs, key=lambda r: r["ke_stow_J"] /
                                                                                       r["inertia_scale"]))]})
    # hand-over kick: the string's work on the carriage less the slot friction while the hooks still carry it
    kick = {}
    for mu in L.MU_BAND:
        P = L.Tables(pack, mu=mu)
        T = P.t["hooks"]
        a, b = math.radians(HANDOVER_TO_DEG), math.radians(HANDOVER_FROM_DEG)
        xs = np.linspace(a, b, 2001)
        qc = np.array([L.lookup(P, x)[2] for x in xs])
        qf = np.array([L.lookup(P, x)[3] for x in xs])
        f = float(np.trapezoid(qf, xs) / abs(np.trapezoid(qc, xs)))   # Qc < 0 (returning), Qf >= 0
        kick[f"{mu:g}"] = {"friction_fraction": f, "E_stow_J": HANDOVER_WORK_J * (1.0 - f)}
    # gravity over the coast (not in the toy): lever + midarm + carriage CoM height change, bounded by orientation
    return {"I_lever_kgm2": m["inertias"]["lever_I_pivot_kgm2"], "I_stow_kgm2": I_stow,
            "grip_radius_m": c["grip_radius_m"], "mu_nominal": c["mu"], "releases": releases, "kick": kick,
            "build_hash": m.get("build_hash"), "lever_model_version": m["lever_model_version"]}


def main(out_path: Path = HERE / "stop_study.json", ne_head: int = 90, ne_fast: int = 45) -> dict:
    import time
    t0 = time.perf_counter()
    sec = json.loads((HERE / "cad_sections.json").read_text(encoding="utf-8"))
    lev = lever_inputs()
    print("lever inputs", round(time.perf_counter() - t0, 1), flush=True)
    S_head = setup(lev, sec, ne=ne_head)
    S_fast = setup(lev, sec, ne=ne_fast)
    over = math.radians(_v("over_rotation_to_frame_deg"))
    out = {"inputs": INPUTS, "lever": lev, "ratios": S_head["R"], "chain": S_head["ch"],
           "k_t_N_mm": S_head["k_t"], "k_theta_Nm_rad": S_head["k_theta_Nm_rad"],
           "chain_energy_before_frame_J": 0.5 * S_head["k_theta_Nm_rad"] * over ** 2,
           "beam": {"elements": ne_head, "mass_scale_to_CAD": S_head["beam"]["mscale"],
                    "I_pivot_sections_kgm2": S_head["beam"]["Ipiv_sections_kgm2"], "length_mm": S_head["beam"]["L"]}}

    def slim(r):
        o = r["impact"]
        return {"E_J": r["E_J"], "omega0_rad_s": r["omega0"], "worst": r["worst"], "worst_ratio": r["worst_ratio"],
                "checks": {k: v for k, v in r["checks"].items()}, "contact_time_ms": (o["t_contact_s"] or 0) * 1e3,
                "sigma_arm_MPa": o["sigma_arm_peak_MPa"], "sigma_arm_at_s_mm": o["sigma_arm_at_s_mm"],
                "rebound_ratio": o["omega_after_over_before"]}

    # releases: nominal and band energies
    out["releases"] = []
    for rel in lev["releases"]:
        row = dict(rel)
        row["impact"] = {k: slim(run_case(S_head, E)) for k, E in
                         (("nominal", rel["E_stow_J"]), ("low", rel["E_stow_band_J"][0]),
                          ("high", rel["E_stow_band_J"][1]))}
        out["releases"].append(row)
        print("release", rel["release_deg"], round(time.perf_counter() - t0, 1), flush=True)
    out["kick"] = {mu: dict(v, impact=slim(run_case(S_head, v["E_stow_J"]))) for mu, v in lev["kick"].items()}
    out["kick_no_friction"] = slim(run_case(S_head, HANDOVER_WORK_J))
    print("kick", round(time.perf_counter() - t0, 1), flush=True)
    # sensitivity (fast mesh; ratios to its own nominal)
    out["sensitivity"] = {f"{E:g}": sensitivity_fast(lev, sec, E, ne_fast) for E in
                          (lev["releases"][3]["E_stow_J"], HANDOVER_WORK_J)}
    print("sensitivity", round(time.perf_counter() - t0, 1), flush=True)
    # energy limit: bisection on the fast mesh, then corrected to the headline mesh at that energy
    lim = {}
    for name, kw in (("nominal", {}), ("over 0.30 deg", {"over_deg": 0.30}), ("over 0.60 deg", {"over_deg": 0.60}),
                     ("contact 20 kN/mm", {"k_contact": 20000.0}), ("contact 200 kN/mm", {"k_contact": 200000.0})):
        e = energy_limit(S_fast, **kw)
        if e["bounded"]:
            rf = run_case(S_fast, e["E_limit_J"], **kw)
            rh = run_case(S_head, e["E_limit_J"], **kw)
            corr = (rf["worst_ratio"] / rh["worst_ratio"]) ** 2
            e["E_limit_head_mesh_J"] = e["E_limit_J"] * corr
            e["check_at_corrected"] = run_case(S_head, e["E_limit_head_mesh_J"], **kw)["worst_ratio"]
        lim[name] = e
    out["energy_limit"] = lim
    print("limits", round(time.perf_counter() - t0, 1), flush=True)
    # what a fix must do: a stronger arm (7075-T6) and a soft pad at the tip touching at stow
    out["fixes"] = fixes(lev, sec, S_fast, S_head)
    out["run_s"] = round(time.perf_counter() - t0, 1)
    out_path.write_text(json.dumps(out, indent=1, default=float), encoding="utf-8", newline="\n")
    print("done", out["run_s"], flush=True)
    return out


def sensitivity_fast(lev, sec, E, ne):
    global INPUTS
    rows = []
    base = setup(lev, sec, ne=ne)
    nom = run_case(base, E)

    def add(name, val, r):
        rows.append({"input": name, "value": val, "worst": r["worst"], "worst_ratio": r["worst_ratio"],
                     "change_pct": 100 * (r["worst_ratio"] / nom["worst_ratio"] - 1),
                     "midarm_N": r["checks"]["_forces"]["midarm_N"],
                     "midarm_change_pct": 100 * (r["checks"]["_forces"]["midarm_N"] /
                                                 nom["checks"]["_forces"]["midarm_N"] - 1),
                     "frame_contacts_N": r["checks"]["_forces"]["frame_contacts_N"]})

    add("nominal", None, nom)
    for v in INPUTS["over_rotation_to_frame_deg"]["band"]:
        add("over_rotation_to_frame_deg", v, run_case(base, E, over_deg=v))
    for v in INPUTS["k_frame_contact_N_mm"]["band"]:
        add("k_frame_contact_N_mm", v, run_case(base, E, k_contact=v))
    for v in INPUTS["E_W300_MPa"]["band"]:
        add("E_W300_MPa", v, run_case(setup(lev, sec, E_W=v, ne=ne), E))
    for k in ("k_midarm_N_mm", "k_noses_N_mm", "k_rear_pin_N_mm", "k_crank_pin_N_mm", "k_pivot_N_mm", "k_frame_N_mm"):
        for f in INPUTS[k]["band_scale"]:
            if f != 1.0:
                add(k + " x", f, run_case(setup(lev, sec, scales={k: f}, ne=ne), E,
                                          share_rear=0.5 if k == "k_noses_N_mm" else 1.0))
    for v in INPUTS["inertia_scale"]["band"]:
        add("inertia_scale (at the same energy)", v, run_case(setup(lev, sec, inertia_scale=v, ne=ne), E))
    add("no frame contact (if the lever had room to over-rotate)", None, run_case(base, E, contacts=[]))
    return rows


def fixes(lev, sec, S_fast, S_head) -> dict:
    out = {}
    # 1. the arm in 7075-T6 (same shape): the arm's allowable rises 276 -> 503 MPa, stiffness unchanged
    saved = INPUTS["Sy_6061_MPa"]["value"]
    INPUTS["Sy_6061_MPa"]["value"] = 503.0
    try:
        e = energy_limit(S_fast)
        rh = run_case(S_head, e["E_limit_J"])
        rf = run_case(S_fast, e["E_limit_J"])
        e["E_limit_head_mesh_J"] = e["E_limit_J"] * (rf["worst_ratio"] / rh["worst_ratio"]) ** 2
        out["arm_in_7075"] = e
    finally:
        INPUTS["Sy_6061_MPa"]["value"] = saved
    # 2. a soft pad on the arm's top edge near the tip, touching at stow, with the frame contacts kept behind it
    pads = []
    over = math.radians(_v("over_rotation_to_frame_deg"))
    for kp in (100.0, 300.0, 1000.0, 3000.0):
        for extra_mm in (0.0, 3.0, 8.0):
            cont = [(s, s * over + extra_mm * s / 222.0, _v("k_frame_contact_N_mm")) for s in _v("frame_contact_s_mm")]
            cont.append((216.8, 0.0, kp))
            e = energy_limit(S_fast, contacts=cont)
            pads.append({"k_pad_N_mm": kp, "extra_clearance_at_tip_mm": extra_mm, "E_limit_J": e["E_limit_J"],
                         "bounded": e["bounded"], "governing": e.get("governing")})
    out["tip_pad"] = pads
    return out


# ---------------------------------------------------------------------------------------------------------------
# the same study on 4 worker processes (what produced stop_study.json)

_W: dict = {}


def _init(lev):
    sec = json.loads((HERE / "cad_sections.json").read_text(encoding="utf-8"))
    _W.update(lev=lev, sec=sec, S={})


def _S(ne):
    if ne not in _W["S"]:
        _W["S"][ne] = setup(_W["lev"], _W["sec"], ne=ne)
    return _W["S"][ne]


def _slim(r):
    o = r["impact"]
    return {"E_J": r["E_J"], "omega0_rad_s": r["omega0"], "worst": r["worst"], "worst_ratio": r["worst_ratio"],
            "checks": r["checks"], "contact_time_ms": (o["t_contact_s"] or 0) * 1e3,
            "sigma_arm_MPa": o["sigma_arm_peak_MPa"], "sigma_arm_at_s_mm": o["sigma_arm_at_s_mm"],
            "rebound_ratio": o["omega_after_over_before"]}


def _limit(kw, ne_fast, ne_head):
    e = energy_limit(_S(ne_fast), **kw)
    if e["bounded"] and not e.get("below_bracket"):
        rf, rh = run_case(_S(ne_fast), e["E_limit_J"], **kw), run_case(_S(ne_head), e["E_limit_J"], **kw)
        e["governing"] = rh["worst"]
        e["E_limit_head_mesh_J"] = e["E_limit_J"] * (rf["worst_ratio"] / rh["worst_ratio"]) ** 2
        e["check_at_corrected"] = run_case(_S(ne_head), e["E_limit_head_mesh_J"], **kw)["worst_ratio"]
    return e


def _task(t):
    kind = t[0]
    if kind == "impact":
        return t, _slim(run_case(_S(t[3]), t[2]))
    if kind == "sens":
        return t, sensitivity_fast(_W["lev"], _W["sec"], t[1], t[2])
    if kind == "limit":
        return t, _limit(t[2], t[3], t[4])
    if kind == "fix7075":
        INPUTS["Sy_6061_MPa"]["value"] = 503.0
        return t, _limit({}, t[1], t[2])
    if kind == "pad":
        kp, extra = t[1], t[2]
        over = math.radians(_v("over_rotation_to_frame_deg"))
        cont = [(s, s * over + extra * s / 222.0, _v("k_frame_contact_N_mm")) for s in _v("frame_contact_s_mm")]
        cont.append((216.8, 0.0, kp))
        e = energy_limit(_S(t[3]), contacts=cont)
        return t, {"k_pad_N_mm": kp, "extra_clearance_at_tip_mm": extra, **e}
    raise ValueError(kind)


def main_parallel(out_path: Path = HERE / "stop_study.json", ne_head: int = 90, ne_fast: int = 45,
                  workers: int = 4) -> dict:
    import time
    from concurrent.futures import ProcessPoolExecutor
    t0 = time.perf_counter()
    lev = lever_inputs()
    _init(lev)
    S_head = _S(ne_head)
    over = math.radians(_v("over_rotation_to_frame_deg"))
    tasks = []
    for i, rel in enumerate(lev["releases"]):
        for which, E in (("nominal", rel["E_stow_J"]), ("low", rel["E_stow_band_J"][0]),
                         ("high", rel["E_stow_band_J"][1])):
            tasks.append(("impact", ("release", i, which), E, ne_head))
    for mu, v in lev["kick"].items():
        tasks.append(("impact", ("kick", mu), v["E_stow_J"], ne_head))
    tasks.append(("impact", ("kick_no_friction",), HANDOVER_WORK_J, ne_head))
    for E in (lev["releases"][3]["E_stow_J"], HANDOVER_WORK_J):
        tasks.append(("sens", E, ne_fast))
    for name, kw in (("nominal", {}), ("over 0.30 deg", {"over_deg": 0.30}), ("over 0.60 deg", {"over_deg": 0.60}),
                     ("contact 20 kN/mm", {"k_contact": 20000.0}), ("contact 200 kN/mm", {"k_contact": 200000.0})):
        tasks.append(("limit", name, kw, ne_fast, ne_head))
    tasks.append(("fix7075", ne_fast, ne_head))
    for kp in (100.0, 1000.0):
        for extra in (0.0, 3.0, 8.0):
            tasks.append(("pad", kp, extra, ne_fast))
    res = {}
    with ProcessPoolExecutor(workers, initializer=_init, initargs=(lev,)) as ex:
        for t, r in ex.map(_task, tasks):
            res[repr(t)] = (t, r)
            print(t[0], t[1], round(time.perf_counter() - t0, 1), flush=True)
    out = {"inputs": INPUTS, "lever": lev, "ratios": S_head["R"], "chain": S_head["ch"],
           "k_t_N_mm": S_head["k_t"], "k_theta_Nm_rad": S_head["k_theta_Nm_rad"],
           "chain_energy_before_frame_J": 0.5 * S_head["k_theta_Nm_rad"] * over ** 2,
           "beam": {"elements": ne_head, "fast_elements": ne_fast, "mass_scale_to_CAD": S_head["beam"]["mscale"],
                    "I_pivot_sections_kgm2": S_head["beam"]["Ipiv_sections_kgm2"], "length_mm": S_head["beam"]["L"]},
           "releases": [dict(r, impact={}) for r in lev["releases"]], "kick": {}, "sensitivity": {},
           "energy_limit": {}, "fixes": {"tip_pad": []}}
    for t, r in res.values():
        if t[0] == "impact":
            key = t[1]
            if key[0] == "release":
                out["releases"][key[1]]["impact"][key[2]] = r
            elif key[0] == "kick":
                out["kick"][key[1]] = dict(lev["kick"][key[1]], impact=r)
            else:
                out["kick_no_friction"] = r
        elif t[0] == "sens":
            out["sensitivity"][f"{t[1]:g}"] = r
        elif t[0] == "limit":
            out["energy_limit"][t[1]] = r
        elif t[0] == "fix7075":
            out["fixes"]["arm_in_7075"] = r
        else:
            out["fixes"]["tip_pad"].append(r)
    out["run_s"] = round(time.perf_counter() - t0, 1)
    out_path.write_text(json.dumps(out, indent=1, default=float), encoding="utf-8", newline="\n")
    print("done", out["run_s"], flush=True)
    return out


if __name__ == "__main__":
    main_parallel()
