"""Gate 1 hand calculations for the PX2 trigger & latch v2 concept (Frame B: mm, N, MPa, deg).

Run from DigitalTwin/:  python docs/trigger_v2/gate1_handcalc.py
Prints every number quoted in 01_concept.md and writes 01_concept_sketch.png next to this file.
Provenance of everything here: ASSUMED (rigid hand statics, Hertz line contact). No sim result is used.

Concept (see 01_concept.md):
  nut  : 7075, pivot unchanged; tail carries a hardened blade insert (flat) on its top face.
  sear : 7075, pivot MOVED to SEAR_PIV; nose carries a hardened Ø3 ground dowel (the crown) resting on the
         nut blade; tail carries a second Ø3 dowel resting on the trigger blade.
  trig : 7075, pivot unchanged; carries a hardened blade insert (flat) facing the sear tail dowel.
A dowel on a flat cannot edge-load when the parts tilt (tolerances, pin clearance): the contact stays on the
dowel's cylinder and moves only a little along the flat. That is what R1/R2/R4 need.
"""

from __future__ import annotations

import json
import math
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
OUT_PNG = HERE / "01_concept_sketch.png"

# ---------------- Gate 0 inputs ----------------
F_STR = {"nominal": 517.0, "overload": 600.0}
NUT_PIV = np.array([-185.99, 16.0])
SEAR_PIV_TODAY = np.array([-195.093, 14.313])
TRIG_PIV = np.array([-215.89, 6.0])
SAFETY_TODAY = np.array([-201.14, 8.25])
Z_STRING = 25.5
R_FINGER = 38.0
E_STAR = 1.0 / (2 * (1 - 0.30**2) / 210000.0)   # steel/steel
ALLOW_HERTZ = 3000.0                              # R9a (Gate 0)
SY_7075 = 503.0
MU = (0.05, 0.15, 0.30)

# ---------------- concept parameters ----------------
SEAR_PIV = np.array([-200.5, 13.5])   # moved 5.6 mm back / 0.8 mm down (plate hole change)
BETA_DEG = 30.0                       # sear release angle at the nut contact (> atan 0.30 = 16.7 deg)
C_NS = np.array([-196.6, 17.7])       # nut-sear contact (from the constrained search, see 01_concept.md)
PIN_D = 3.0                           # ISO 8734 Ø3 hardened ground dowels on the sear (nose and tail)
NUT_BLADE_W = 6.4                     # usable blade width on the 6.6 mm nut
SEAR_W = 10.5
TRIG_W = 10.5
R_T = 14.5                            # trigger pivot -> sear-trigger contact
HOLD_DEG = -3.5                       # R6 target (self-closing)
ENGAGE = 0.85                         # R3 target 0.8-1.0
SPRING_TRIG = 150.0                   # trigger return spring torque at rest, N.mm
SPRING_SEAR = 15.0
BLADE_T = 0.65
BACKING = 1.0


def unit(v):
    return v / np.linalg.norm(v)


def rot(v, deg):
    a = math.radians(deg)
    c, s = math.cos(a), math.sin(a)
    return np.array([v[0] * c - v[1] * s, v[0] * s + v[1] * c])


def cross(a, b):
    return float(a[0] * b[1] - a[1] * b[0])


def hertz_line(load, width, r):
    q = load / width
    return math.sqrt(q * E_STAR / (math.pi * r)), math.sqrt(4 * q * r / (math.pi * E_STAR)), q


def thales_point(S, T, r_t):
    """Point C below S-T with |C-T| = r_t and angle S-C-T = 90 deg (sear arm perpendicular to the normal)."""
    d = np.linalg.norm(S - T)
    u = unit(S - T)
    n = np.array([-u[1], u[0]])
    r_s = math.sqrt(d * d - r_t * r_t)
    a = r_t * r_t / d
    h = r_t * r_s / d
    p1, p2 = T + a * u + h * n, T + a * u - h * n
    return (p1 if p1[1] < p2[1] else p2), r_s


def compute():
    R: dict = {"inputs": {"sear_pivot_B": SEAR_PIV.tolist(), "sear_pivot_move_mm": (SEAR_PIV - SEAR_PIV_TODAY).tolist(),
                          "beta_deg": BETA_DEG, "r_t_mm": R_T, "hold_deg": HOLD_DEG, "engagement_mm": ENGAGE,
                          "trigger_spring_Nmm": SPRING_TRIG}}
    # ---- nut -> sear ----
    r_s1 = C_NS - SEAR_PIV
    r_n1 = C_NS - NUT_PIV
    d_ns = unit(rot(unit(r_s1), BETA_DEG))           # force ON the sear (opening torque = CCW)
    arm_nut = cross(r_n1, -d_ns)
    arm_sear = cross(r_s1, d_ns)
    pin_nose = C_NS + d_ns * PIN_D / 2
    R["ns"] = {"contact_B": C_NS.tolist(), "normal_on_sear_deg": math.degrees(math.atan2(d_ns[1], d_ns[0])),
               "nose_pin_centre_B": pin_nose.tolist(), "r_sear_mm": float(np.linalg.norm(r_s1)),
               "arm_nut_mm": arm_nut, "arm_sear_mm": arm_sear,
               "nut_tail_reach_behind_pivot_mm": float(NUT_PIV[0] - (C_NS[0] - 1.6)),
               "pin_to_sear_bore_mm": float(np.linalg.norm(pin_nose - SEAR_PIV)),
               "release_margin_vs_mu0.3_deg": BETA_DEG - math.degrees(math.atan(0.30))}

    # ---- sear -> trigger ----
    C_ST, r_s2 = thales_point(SEAR_PIV, TRIG_PIV, R_T)
    r_t2 = C_ST - TRIG_PIV
    # force on the trigger from the sear: along r_t, tilted by the hold angle so that it pushes the trigger
    # CCW (closing, against the CW pull)
    d_on_trig = unit(rot(unit(r_t2), HOLD_DEG))
    if cross(r_t2, d_on_trig) < 0:
        d_on_trig = unit(rot(unit(r_t2), -HOLD_DEG))
    arm_s2 = abs(cross(C_ST - SEAR_PIV, d_on_trig))
    pin_tail = C_ST - d_on_trig * PIN_D / 2
    R["st"] = {"contact_B": C_ST.tolist(), "tail_pin_centre_B": pin_tail.tolist(), "r_sear_mm": r_s2, "r_trig_mm": R_T,
               "sear_arm_mm": arm_s2,
               "normal_offset_from_trig_pivot_mm": R_T * math.tan(math.radians(abs(HOLD_DEG))),
               "creep_deg": math.degrees(ENGAGE / R_T),
               "creep_deg_e0.8_e1.0": [math.degrees(0.8 / R_T), math.degrees(1.0 / R_T)],
               "creep_change_per_0.05mm_deg": math.degrees(0.05 / R_T),
               "trigger_front_x_B": float(C_ST[0] + (BLADE_T + BACKING) * d_on_trig[0]),
               "today_trigger_front_x_B": -201.968}

    k = math.tan(math.radians(abs(HOLD_DEG)))
    for case, F in F_STR.items():
        tau_str = (Z_STRING - NUT_PIV[1]) * F
        n_ns = tau_str / arm_nut
        tau_s = n_ns * arm_sear - SPRING_SEAR
        n_st = tau_s / arm_s2
        pull = {str(m): (n_st * R_T * (m + k) + SPRING_TRIG) / R_FINGER for m in MU}
        p_ns, b_ns, q_ns = hertz_line(n_ns, NUT_BLADE_W - 0.2, PIN_D / 2)
        p_st, b_st, q_st = hertz_line(n_st, min(SEAR_W, TRIG_W) - 2 * 0.3, PIN_D / 2)
        spread = lambda b: 2 * b + 2 * BLADE_T
        root = lambda Fn, a, b, h: 6 * Fn * a / (b * h * h)
        piv_sear = float(np.linalg.norm(n_ns * d_ns + n_st * (-d_on_trig)))
        piv_nut = float(np.linalg.norm(np.array([F, 0.0]) - n_ns * d_ns))
        R[case] = {
            "tau_string_Nmm": tau_str, "N_ns": n_ns, "tau_sear_Nmm": tau_s, "N_st": n_st,
            "pull_N": {m: round(v, 1) for m, v in pull.items()},
            "hertz_ns_MPa": p_ns, "hertz_ns_SF": ALLOW_HERTZ / p_ns, "hertz_ns_halfwidth_mm": b_ns,
            "hertz_st_MPa": p_st, "hertz_st_SF": ALLOW_HERTZ / p_st,
            "bearing_7075_under_nut_blade_MPa": q_ns / spread(b_ns),
            "bearing_7075_under_trig_blade_MPa": q_st / spread(b_st),
            "pin_seat_bearing_7075_nose_MPa": n_ns / (PIN_D * SEAR_W),
            "nut_blade_friction_mu0.3_N": 0.3 * n_ns,
            "nut_blade_end_wall_bearing_MPa": 0.3 * n_ns / (BLADE_T * (NUT_BLADE_W - 0.2)),
            "bond_shear_if_end_unsupported_MPa": 0.3 * n_ns / (3.2 * (NUT_BLADE_W - 0.2)),
            "sear_nose_root_MPa": root(n_ns, 2.5, SEAR_W, 5.0),
            "sear_tail_root_MPa": root(n_st, 0.7 * r_s2, SEAR_W, 5.0),
            "trig_arm_root_MPa": root(n_st, 0.7 * R_T, TRIG_W, 5.0),
            "nut_tail_root_MPa": root(n_ns, 4.0, 6.6, 5.0),
            "sear_pivot_load_N": piv_sear, "sear_bore_bearing_MPa": piv_sear / (3.0 * SEAR_W),
            "sear_pin_bending_span11_MPa": 32 * (piv_sear * 11.0 / 8) / (math.pi * 27.0),
            "nut_pivot_load_N": piv_nut, "nut_bore_bearing_MPa": piv_nut / (3.0 * 6.6),
            "nut_pin_bending_span7_MPa": 32 * (piv_nut * 7.0 / 8) / (math.pi * 27.0),
        }
        R[case]["root_SF_min"] = SY_7075 / max(R[case][k_] for k_ in ("sear_nose_root_MPa", "sear_tail_root_MPa", "trig_arm_root_MPa", "nut_tail_root_MPa"))
    f_sp = 150.0 * R_FINGER / 10.0   # safety pin at ~10 mm from the trigger pivot, 150 N yank on the trigger
    R["safety"] = {"assumed_r_mm": 10.0, "pin_load_N": f_sp, "double_shear_MPa": f_sp / (2 * math.pi * 1.5**2),
                   "bending_span11_MPa": 32 * (f_sp * 11.0 / 8) / (math.pi * 27.0)}
    # nut tail sweep (open angle +46 deg, CW): does the tail rise above the plates?
    tail = np.array([C_NS[0] - 1.6, C_NS[1]]) - NUT_PIV
    a = math.radians(-46.0)
    tail_open = NUT_PIV + np.array([tail[0] * math.cos(a) - tail[1] * math.sin(a), tail[0] * math.sin(a) + tail[1] * math.cos(a)])
    R["nut_tail_at_open_46deg_B"] = tail_open.tolist()
    return R, d_ns, d_on_trig, C_ST, pin_nose, pin_tail


def sketch(d_ns, d_on_trig, C_ST, pin_nose, pin_tail, R):
    import sys
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    from matplotlib.patches import Circle, Polygon as MP

    sys.path.insert(0, str(HERE.parents[1]))
    from px2_twin.core.cad_import import load_snapshot

    lc = load_snapshot().latch
    fig, ax = plt.subplots(figsize=(11, 8))
    for piv, poly, col, nm in ((NUT_PIV, lc.nut_poly_rel, "#9c6", "nut (today)"), (SEAR_PIV_TODAY, lc.sear_poly_rel, "#e96", "sear (today)"),
                               (TRIG_PIV, lc.trigger_poly_rel, "#8ab", "trigger (today)")):
        ax.add_patch(MP(np.asarray(poly) + piv, closed=True, fc=col, ec="0.5", lw=0.5, alpha=0.22, label=nm))
    for p, nm, c in ((NUT_PIV, "nut pivot", "k"), (SEAR_PIV, "NEW sear pivot", "b"), (TRIG_PIV, "trigger pivot", "k")):
        ax.add_patch(Circle(p, 1.5, fc="w", ec=c, lw=1.2)); ax.add_patch(Circle(p, 3.0, fill=False, ec=c, ls=":", lw=0.8))
        ax.annotate(nm, p + [0.8, 3.2], fontsize=8, color=c)
    ax.add_patch(Circle(SEAR_PIV_TODAY, 1.5, fill=False, ec="0.5", ls="--")); ax.annotate("old sear pivot", SEAR_PIV_TODAY + [0.6, -2.6], fontsize=7, color="0.4")
    ax.add_patch(Circle(SAFETY_TODAY, 1.5, fill=False, ec="r", ls="--")); ax.annotate("old safety hole (moves)", SAFETY_TODAY + [0.8, -0.5], fontsize=7, color="r")
    C = np.array(R["ns"]["contact_B"])
    t1 = np.array([-d_ns[1], d_ns[0]])
    ax.add_patch(MP([C + t1 * 1.6, C - t1 * 1.6, C - t1 * 1.6 - d_ns * BLADE_T, C + t1 * 1.6 - d_ns * BLADE_T], closed=True, fc="#444"))
    ax.annotate("nut blade (flat)", C - d_ns * 2.2 + [0.2, -0.6], fontsize=8)
    ax.add_patch(Circle(pin_nose, PIN_D / 2, fc="0.25", ec="k")); ax.annotate("sear nose: Ø3 dowel", pin_nose + [-4, 2.0], fontsize=8)
    t2 = np.array([-d_on_trig[1], d_on_trig[0]])
    ax.add_patch(MP([C_ST + t2 * 1.6, C_ST - t2 * 1.6, C_ST - t2 * 1.6 + d_on_trig * BLADE_T, C_ST + t2 * 1.6 + d_on_trig * BLADE_T], closed=True, fc="#444"))
    ax.annotate("trigger blade (flat)", C_ST + [1.2, -0.4], fontsize=8)
    ax.add_patch(Circle(pin_tail, PIN_D / 2, fc="0.25", ec="k")); ax.annotate("sear tail: Ø3 dowel", pin_tail + [-11, -2.2], fontsize=8)
    for a, b, c in ((SEAR_PIV, C, "b"), (SEAR_PIV, C_ST, "b"), (TRIG_PIV, C_ST, "k"), (NUT_PIV, C, "g")):
        ax.plot(*zip(a, b), c + "--", lw=0.8)
    nom = R["nominal"]
    ax.arrow(*C, *(d_ns * 3), width=0.07, color="r"); ax.annotate(f"N_ns {nom['N_ns']:.0f} N", C + d_ns * 3 + [0.3, 0.2], color="r", fontsize=8)
    ax.arrow(*C_ST, *(-d_on_trig * 3), width=0.07, color="r"); ax.annotate(f"N_st {nom['N_st']:.0f} N", C_ST - d_on_trig * 3 + [-5.5, 0.6], color="r", fontsize=8)
    ax.arrow(-207, 27.0, 4, 0, width=0.1, color="m"); ax.annotate("string 517 N at z 25.5", (-215, 27.8), color="m", fontsize=8)
    ax.axvline(-189.5, c="m", lw=0.7, ls="-.", label="MidPlate step x −189.5")
    ax.axhline(23.0, c="0.3", lw=0.7, ls=":", label="plate top z 23")
    ax.set_xlim(-232, -176); ax.set_ylim(-8, 32); ax.set_aspect("equal"); ax.grid(alpha=0.3)
    ax.set_xlabel("x_B (mm, + forward)"); ax.set_ylabel("z_B (mm)")
    ax.set_title("PX2 trigger & latch v2 — Gate 1 concept, latched (hand model, not a sim)\nfilled = new contact elements; shaded = today's parts for reference")
    ax.legend(loc="lower right", fontsize=7)
    fig.tight_layout(); fig.savefig(OUT_PNG, dpi=130)


def main():
    R, d_ns, d_on_trig, C_ST, pin_nose, pin_tail = compute()
    print(json.dumps(R, indent=1, default=lambda o: round(float(o), 4)))
    sketch(d_ns, d_on_trig, C_ST, pin_nose, pin_tail, R)


if __name__ == "__main__":
    main()
