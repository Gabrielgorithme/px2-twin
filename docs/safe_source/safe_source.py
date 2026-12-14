"""SAFE-SOURCE: safety bolt from stock hardware (Gabriel 12-14).

Chosen design (handoff docs/handoffs/SAFE-SOURCE.md, design 1): the bolt keeps SAFE-NEW's outer shape (Ø4, 32 long,
V-grooves 2.40 / 5.40 from the +y end, neck 11.95-23.05) and is built from
  - an M2.5 threaded rod (DIN 976-1), 31 long, and
  - four sleeves cut from Ø4 x 1 cold-drawn steel tube (EN 10305-1 E235+C), tapped M2.5 through (tap drill = the
    tube's Ø2.0 bore): S0 0-2.40, S1 2.40-5.40, S2 5.40-11.95, S3 23.05-32.0 (from the +y end).
    The 0.5 x 45 deg chamfers on the facing ends of S0/S1 and S1/S2 make SAFE-NEW's 90 deg V-grooves 0.5 deep.
  - The neck is the bare rod (Ø2.5 thread) in the 3.00 trigger slots.

This script checks what SAFE-NEW checked, on the new parts:
  1. Safe stop angle and margin to the break, now with the tube's outside-diameter tolerance (SAFE-NEW's bolt was a
     ground h6 part, so its tolerance was zero there). Geometry: SAFE-NEW's option_a (same keyhole as in the CAD).
  2. 150 N yank in Safe: a beam model of the stack (tube + rod sections, rod-only neck), supports in the plates,
     the trigger load on S2. Sleeve and rod stress, plate bearing and shear-out, TriggerLeft bearing.
  3. Detent: SAFE-NEW's wire model on the same 0.5-deep 90 deg V (chamfer junctions).
Labels: geometry = design values (CAD / SAFE-NEW outlines); break angle = simulated (hw_twin, via SAFE-NEW);
stresses, material strengths, push force = assumed (hand models); nothing measured.
"""
import json
import math
import sys
from pathlib import Path

import numpy as np
from shapely.geometry import Point

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path.insert(0, str(ROOT / "docs" / "safe_new"))
import safe_new as SN  # noqa: E402

P150 = SN.YANK * SN.ARM_GROOVE[1]       # finger moment, N mm (bolt force = / r)
CAD_BLEND_SHIFT = 0.040                 # CAD-SAFE decision 4: the CAD's R0.3 waist meets the bolt 0.040 deg later
TOL_DEG_PER_MM = None                   # filled from r

# materials (assumed): yield / tensile strength, MPa
MAT = {
    "tube E235+C (cold drawn, EN 10305-1)": {"Rm_min": 480.0, "Re": 384.0,
                                             "note": "+C has no Re in the standard; 0.8 x Rm min, assumed"},
    "tube E235+N (normalised hydraulic tube)": {"Rm_min": 340.0, "Re": 235.0, "note": "EN 10305-4 minimum"},
    "tube E355+C": {"Rm_min": 640.0, "Re": 512.0, "note": "0.8 x Rm min, assumed"},
    "rod 8.8 (DIN 976-1)": {"Rm_min": 800.0, "Re": 640.0, "note": "ISO 898-1"},
    "rod A2 (DIN 976-1, M2-M2.5)": {"Rm_min": 500.0, "Re": 210.0, "note": "Rm from the seller page; Rp0.2 of annealed A2"},
}
D_ROD_CORE = 1.933       # M2.5 minor diameter d3 (ISO 724)
D_TAP = 2.5              # sleeve bore after tapping, taken at the thread major diameter (conservative)


def safe_stop(G, d_bolt, hole=4.0):
    """Absolute trigger angle at which TriggerLeft's keyhole meets the bolt in Safe. The bolt (Ø d_bolt) sits in a
    Ø hole plate bore and is pushed by the trigger along the trigger's motion at Q (clockwise tangent), so it
    starts (hole - d)/2 further along that direction."""
    Q, PT = np.array(G["Q"]), np.array(SN.PT)
    rv = Q - PT
    t = np.array([rv[1], -rv[0]]) / np.linalg.norm(rv)          # clockwise tangent (place() rotates by -deg)
    c = Q + t * (hole - d_bolt) / 2
    return SN.first_contact(G["TL"], Point(tuple(c)).buffer(d_bolt / 2, 128), 0.0, 6.0, 0.002)


def beam(P, y_load=(2.75, 5.25), supports=(6.5, 11.5, -9.7), n=4001):
    """Euler beam along y (Safe pose: bolt shifted 3.0 toward -y). Sections: S1+S2 (tube Ø4/2.5 + rod core) from
    y 2.55 to 14.5 (S2 full Ø from 2.75 after its 0.2 end chamfer), rod alone 2.55 .. -8.55 (neck), S3 + rod
    -8.55 .. -17.5. Pinned supports at the plate layers. Load spread uniformly over the engaged length in TriggerLeft.
    Returns moments at stations and the support reactions (FE with 2-node beam elements)."""
    y0, y1 = -17.5, 14.5
    ys = np.linspace(y0, y1, n)
    E = 206000.0
    I_tube = math.pi * (4.0 ** 4 - D_TAP ** 4) / 64
    I_rod = math.pi * D_ROD_CORE ** 4 / 64

    def I_at(y):
        return I_tube + I_rod if (y >= 2.55 or y <= -8.55) else I_rod

    ne = n - 1
    K = np.zeros((2 * n, 2 * n))
    F = np.zeros(2 * n)
    for e in range(ne):
        L = ys[e + 1] - ys[e]
        EI = E * I_at(0.5 * (ys[e] + ys[e + 1]))
        k = EI / L ** 3 * np.array([[12, 6 * L, -12, 6 * L], [6 * L, 4 * L * L, -6 * L, 2 * L * L],
                                    [-12, -6 * L, 12, -6 * L], [6 * L, 2 * L * L, -6 * L, 4 * L * L]])
        idx = [2 * e, 2 * e + 1, 2 * e + 2, 2 * e + 3]
        K[np.ix_(idx, idx)] += k
        ym = 0.5 * (ys[e] + ys[e + 1])
        if y_load[0] <= ym <= y_load[1]:
            q = P / (y_load[1] - y_load[0])
            F[idx] += q * np.array([L / 2, L * L / 12, L / 2, -L * L / 12])
    fixed = [2 * int(np.argmin(abs(ys - s))) for s in supports]
    free = [i for i in range(2 * n) if i not in fixed]
    u = np.zeros(2 * n)
    from scipy.sparse import csr_matrix
    from scipy.sparse.linalg import spsolve
    u[free] = spsolve(csr_matrix(K[np.ix_(free, free)]), F[free])
    R = K @ u - F
    reac = {s: float(R[i]) for s, i in zip(supports, fixed)}
    # bending moment by statics from the left end
    def M_at(y):
        m = 0.0
        for s, r in reac.items():
            if s < y:
                m += r * (y - s)
        a, b = y_load
        q = P / (b - a)
        if y > a:
            ll = min(y, b) - a
            m += q * ll * (y - (a + ll / 2))      # reactions come out of K u - F with the opposite sign to P
        return m
    stations = {"S2 at the first support": max(abs(M_at(supports[0])), abs(M_at(max(supports[0], 5.5)))),
                "S2 peak (y 2.55..14.5)": max(abs(M_at(y)) for y in np.linspace(2.55, 14.5, 400)),
                "neck rod (y -8.55..2.55)": max(abs(M_at(y)) for y in np.linspace(-8.55, 2.55, 400))}
    Z_comp_tube = (I_tube + I_rod) / 2.0
    Z_tube = I_tube / 2.0
    Z_rod = math.pi * D_ROD_CORE ** 3 / 32
    free_defl_prop = None
    return {"reactions_N": reac, "M_Nmm": stations,
            "sigma_tube_alone_MPa": stations["S2 peak (y 2.55..14.5)"] / Z_tube,
            "sigma_tube_with_rod_MPa": stations["S2 peak (y 2.55..14.5)"] / Z_comp_tube,
            "sigma_neck_rod_core_MPa": stations["neck rod (y -8.55..2.55)"] / Z_rod,
            "deflection_at_load_mm": float(u[2 * int(np.argmin(abs(ys - 4.0)))])}


def main():
    plates, plates_in, TL, TR = SN.outlines()
    G = SN.option_a(TL, TR)
    r = G["r"]
    tol_shift = math.degrees((SN.TOL["trigger_features"] + SN.TOL["plate_hole"]) / r)
    out = {"provenance": __doc__.split("Labels:")[1].strip(), "r_mm": r, "tolerance_shift_deg": tol_shift}
    # 1. Safe stop vs tube outside diameter
    stop = {}
    for d in (4.000, 3.995, 3.990, 3.985, 3.980, 3.970, 3.950, 3.920):
        blk = safe_stop(G, d)
        worst = blk + CAD_BLEND_SHIFT + tol_shift
        stop[f"{d:.3f}"] = {"stop_nominal_deg": blk, "stop_worst_deg": worst,
                            "margin_to_break_deg": SN.BREAK_ABS[0] - worst}
    out["safe_stop_vs_tube_od"] = stop
    # 2. 150 N yank and 45 N cap
    loads = {}
    for tag, F in (("yank_150N", SN.YANK), ("cap_45N", SN.CAP)):
        P = F * SN.ARM_GROOVE[1] / r
        row = {"bolt_force_N": P}
        for model, sup in (("plate_mid_layers (6.5, 11.5, -9.7)", (6.5, 11.5, -9.7)),
                           ("hole_edges (5.5, 12.5, -9.7)", (5.5, 12.5, -9.7)),
                           ("no -y prop (6.5, 11.5)", (6.5, 11.5))):
            b = beam(P, supports=sup)
            R1 = b["reactions_N"][sup[0]]
            b["bearing_MidPlateV2_2mm_MPa"] = abs(R1) / (2.0 * 4.0)
            b["plate_shear_out_MPa"] = abs(R1) / (2 * 2.5 * 2.0)
            row[model] = b
        row["bearing_TriggerLeft_MPa"] = P / ((5.25 - 2.75) * 4.0)
        loads[tag] = row
    out["loads"] = loads
    out["materials_assumed"] = MAT
    out["allowables"] = {"7075_bearing": 250.0, "6061_shear_yield": 160.0}
    # 3. detent (same V: 90 deg, 0.5 deep, from the two 0.5 x 45 chamfers)
    out["detent"] = SN.detent()
    out["detent_preload_0.3"] = SN.detent(preload=0.3)
    (HERE / "safe_source.json").write_text(json.dumps(SN.rnd(out), indent=1), encoding="utf-8", newline="\n")
    print(json.dumps(SN.rnd(out), indent=1))


if __name__ == "__main__":
    main()
