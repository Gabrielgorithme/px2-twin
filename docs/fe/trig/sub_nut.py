"""FE-TRIG Sub-model (a1): Ordered D2 Nut + Nose Dowel + Nut Pivot Pin with real frictional contact.

Solves 517 / 600 N x mu 0.15 / 0.30 via tools/fe (CalculiX C3D10, where="winder", <= 3 GB RAM).
"""

from __future__ import annotations

import gc
import json
import sys
from pathlib import Path

import numpy as np

REPO = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(REPO))

from tools import fe  # noqa: E402
from docs.fe.trig import geom, loads  # noqa: E402

OUT = Path(__file__).resolve().parent / "nut_results.json"


def geo_nut_sub(gmsh, s_shift: float = 0.0):
    geom.add_nut(gmsh)                                  # body 0: ordered D2 Nut (unchanged STEP)
    geom.add_nose_dowel(gmsh, 0.0, s_shift=s_shift)     # body 1: 3x10 nose dowel
    geom.add_pivot_pin(gmsh, *geom.NUT_PIVOT_B)         # body 2: TriggerPivotPin#1 (Ø3 x 24)
    gmsh.model.occ.synchronize()


def build_case(name: str, F: float, mu: float, pin_mode: str = "tie", plate_y0: float = 3.5,
               h_riser: float = 0.26, slip_x: float = -0.05, s_shift: float = 0.0) -> dict:
    px, pz = geom.NUT_PIVOT_B
    # Selectors (dowel_ends/contact shift with s_shift along -T_NS_XZ)
    dowel_ends = [
        {"box": [[-195.5, 3.5, 13.0], [-190.0, 5.1, 17.0]], "body": 1},
        {"box": [[-195.5, -5.1, 13.0], [-190.0, -3.5, 17.0]], "body": 1},
    ]
    dowel_contact = {
        "box": [[-194.2, -3.45, 13.45], [-191.4, 3.45, 14.05]],
        "normal": [0.0428, 0.0, -0.9991],
        "body": 1,
    }
    nut_catch = {
        "box": [[-193.55, -3.35, 13.50], [-190.2, 3.35, 13.90]],
        "normal": [-0.0428, 0.0, 0.9991],
        "body": 0,
    }
    nut_groove = {
        "box": [[-187.0, -2.95, 23.6], [-181.5, 2.95, 26.8]],
        "normal": [-1.0, 0.0, 0.0],
        "body": 0,
    }
    pin_supports = [
        {"box": [[px - 2.0, plate_y0, pz - 2.0], [px + 2.0, 12.1, pz + 2.0]], "body": 2},
        {"box": [[px - 2.0, -12.1, pz - 2.0], [px + 2.0, -plate_y0, pz + 2.0]], "body": 2},
    ]
    if pin_mode == "contact":
        nut_bore = {**fe.cyl([px, 0.0, pz], [0.0, 1.0, 0.0], 1.500, tol=0.05),
                    "box": [[px - 2.0, -3.4, pz - 0.4], [px + 0.4, 3.4, pz + 2.0]], "body": 0}
        pin_mid = {**fe.cyl([px, 0.0, pz], [0.0, 1.0, 0.0], 1.500, tol=0.05),
                   "box": [[px - 2.0, -3.35, pz - 0.4], [px + 0.4, 3.35, pz + 2.0]], "body": 2}
    else:
        nut_bore = {**fe.cyl([px, 0.0, pz], [0.0, 1.0, 0.0], 1.500, tol=0.05),
                    "box": [[px - 2.0, -3.32, pz - 2.0], [px + 2.0, 3.32, pz + 2.0]], "body": 0}
        pin_mid = {**fe.cyl([px, 0.0, pz], [0.0, 1.0, 0.0], 1.500, tol=0.05),
                   "box": [[px - 2.0, -3.32, pz - 2.0], [px + 2.0, 3.32, pz + 2.0]], "body": 2}
    # Light y-symmetry lock on nut head back (away from catch/riser) to suppress rigid-body y translation
    nut_y_lock = {"box": [[-182.0, -0.6, 20.0], [-178.5, 0.6, 26.0]], "body": 0, "centroid": True}

    fix = [
        fe.fix(pin_supports, "xyz"),
        fe.fix(dowel_ends, "xyz") if abs(slip_x) == 0 else fe.fix(dowel_ends, "yz"),
        *([] if abs(slip_x) == 0 else [fe.fix(dowel_ends, "x", value=slip_x)]),
        fe.fix(nut_y_lock, "y"),
    ]
    contacts = [fe.contact(dowel_contact, nut_catch, mu=mu, k=3.0 * loads.STEEL_E)]
    ties = []
    if pin_mode == "contact":
        contacts.append(fe.contact(pin_mid, nut_bore, mu=0.0, k=2.0 * loads.STEEL_E))
    else:
        ties.append(fe.tie(pin_mid, nut_bore))

    return dict(
        name=name,
        geometry={"py": "docs.fe.trig.sub_nut:geo_nut_sub", "args": {"s_shift": float(s_shift)}},
        material=[
            {"name": "D2_steel", "E": loads.STEEL_E, "nu": loads.STEEL_NU, "Sy": 1000.0},
            {"name": "ISO8734_dowel", "E": loads.STEEL_E, "nu": loads.STEEL_NU, "Sy": 1200.0},
            {"name": "ISO8734_pin", "E": loads.STEEL_E, "nu": loads.STEEL_NU, "Sy": 1200.0},
        ],
        h=1.50,
        curvature=6,
        fields=[
            # Fine band along the catch contact line (-192.07, y, 13.7) for |y| <= 3.4
            "Min(1.50, 0.42 + 0.40*Max(0, Sqrt((x+192.07)^2 + (z-13.7)^2 + Max(0, Abs(y)-3.4)^2) - 0.4))",
            # Riser fillet R1.0 + blend R1.0 band (-189.4, y, 14.5) for |y| <= 3.4
            f"Min(1.50, {h_riser} + 0.40*Max(0, Sqrt((x+189.4)^2 + (z-14.5)^2 + Max(0, Abs(y)-3.4)^2) - 0.7))",
        ],
        refine=[],
        fix=fix,
        loads=[fe.force(nut_groove, [F, 0.0, 0.0])],
        contacts=contacts,
        ties=ties,
        first_inc=0.5,
        peak_in={"box": [[-190.6, -3.4, 13.7], [-188.5, 3.4, 15.8]], "body": 0},
        clamp_skip=0.0,
        allowable=[1000.0 if F >= 550 else 763.5, 1200.0, 1200.0],
        converge=False,
        tol_pct=5.0,
    )


def extract_spots(r: dict, F: float) -> dict:
    f = r.fields()
    X, S, vm, body = f["nodes"], f["stress"], f["vm"], f["body"]
    nb = np.zeros(len(X), int)
    nb[f["tets"].ravel()] = np.repeat(body, 10)
    s1 = loads.principal_stresses(S)[:, 0]
    s3 = loads.principal_stresses(S)[:, 2]

    def peak_in_box(lo, hi, b_idx=0, metric=s1):
        m = (nb == b_idx) & ((X >= np.array(lo)).all(1) & (X <= np.array(hi)).all(1))
        if not m.any():
            return None
        i = int(np.argmax(np.where(m, metric, -1e18)))
        return {"s1_MPa": round(float(s1[i]), 1), "vm_MPa": round(float(vm[i]), 1),
                "s3_MPa": round(float(s3[i]), 1), "at_B": [round(float(v), 3) for v in X[i]]}

    # Note: Nut riser R1.0 is around (-190.2.. -189.1, y, 13.7..15.0)
    riser = peak_in_box([-190.5, -3.4, 13.7], [-189.0, 3.4, 15.1], 0, s1)
    blend = peak_in_box([-189.6, -3.4, 15.1], [-188.8, 3.4, 15.9], 0, s1)
    # Catch face outside 0.35 mm of contact centre x = -192.07
    m_cf = (nb == 0) & (X[:, 0] >= -193.45) & (X[:, 0] <= -190.2) & (X[:, 2] >= 13.45) & (X[:, 2] <= 13.85) & (np.abs(X[:, 0] - (-192.07)) > 0.35)
    if m_cf.any():
        ic = int(np.argmax(np.where(m_cf, s1, -1e18)))
        catch_face = {"s1_MPa": round(float(s1[ic]), 1), "vm_MPa": round(float(vm[ic]), 1),
                      "at_B": [round(float(v), 3) for v in X[ic]]}
    else:
        catch_face = None
    tip_s1 = peak_in_box([-193.6, -3.4, 12.4], [-192.5, 3.4, 13.4], 0, s1)
    tip_vm = peak_in_box([-193.6, -3.4, 12.4], [-192.5, 3.4, 13.4], 0, vm)
    bore_lig = peak_in_box([-189.4, -3.4, 15.8], [-187.4, 3.4, 17.5], 0, s1)
    # Pin bending (body 2) away from the y = +-3.32 *EQUATION tie edge artefact and plate clamps:
    # midspan (|y| <= 3.0) and shoulder (|y| in [3.4, 3.85])
    pin_bend = peak_in_box([-188.0, -3.0, 14.0], [-184.0, 3.0, 18.0], 2, vm)
    pin_shoulder = peak_in_box([-188.0, -3.85, 14.0], [-184.0, 3.85, 18.0], 2, vm)
    m_sh = (nb == 2) & (np.abs(X[:, 1]) >= 3.4) & (np.abs(X[:, 1]) <= 3.85)
    if m_sh.any():
        ish = int(np.argmax(np.where(m_sh, vm, -1e18)))
        pin_shoulder = {"s1_MPa": round(float(s1[ish]), 1), "vm_MPa": round(float(vm[ish]), 1),
                        "s3_MPa": round(float(s3[ish]), 1), "at_B": [round(float(v), 3) for v in X[ish]]}

    # Dowel normal reaction from dowel_ends (FIX1 only; if slip_x != 0, FIX1=yz and FIX2=x on the same nodes)
    reac_pin = np.array(r["reactions"].get("FIX0", [0.0, 0.0, 0.0]), float)
    reac_d1 = np.array(r["reactions"].get("FIX1", [0.0, 0.0, 0.0]), float)
    reac_d2 = np.array(r["reactions"].get("FIX2", [0.0, 0.0, 0.0]), float)
    if "FIX3" in r["reactions"]:
        # FIX1 = yz, FIX2 = x on same nodes (avoid double-counting yz or x); FIX3 = nut_y_lock
        reac_dowel = np.array([reac_d2[0], reac_d1[1], reac_d1[2]], float)
        reac_total = reac_pin + reac_dowel + np.array(r["reactions"]["FIX3"], float)
    else:
        # FIX1 = xyz on dowel_ends, FIX2 = nut_y_lock
        reac_dowel = reac_d1
        reac_total = reac_pin + reac_dowel + reac_d2
    N_ns_fe = abs(float(reac_dowel[0] * loads.N_NS_XZ[0] + reac_dowel[2] * loads.N_NS_XZ[1]))
    T_ns_fe = float(reac_dowel[0] * loads.T_NS_XZ[0] + reac_dowel[2] * loads.T_NS_XZ[1])
    app = np.asarray(r["applied"], float)
    net = app + reac_total
    eq_err_pct = 100.0 * float(np.linalg.norm(net)) / max(float(np.linalg.norm(app)), float(np.linalg.norm(reac_total)), 1.0)

    return {
        "key": r["key"],
        "F_N": F,
        "n_nodes": r["n_nodes"],
        "n_elements": r["n_elements"],
        "mem_GB": round(r["mem_GB"], 3),
        "solve_s": round(r["solve_s"], 1),
        "max_disp_mm": round(r["max_disp"], 4),
        "equilibrium": {
            "applied_N": [round(float(x), 2) for x in app],
            "reaction_N": [round(float(x), 2) for x in reac_total],
            "net_residual_N": [round(float(x), 3) for x in net],
            "rel_error_pct": round(eq_err_pct, 4),
        },
        "N_ns_fe_N": round(N_ns_fe, 1),
        "T_ns_fe_N": round(T_ns_fe, 1),
        "R_pin_fe_N": round(float(np.linalg.norm(reac_pin)), 1),
        "peak_cpress_MPa": round(float(r["peak_cpress"]), 1) if r.get("peak_cpress") else None,
        "max_penetration_mm": round(float(r["max_penetration"]), 5) if r.get("max_penetration") is not None else None,
        "convergence": r["convergence"],
        "converged": r["converged"],
        "change_pct": r["change_pct"],
        "peaks_by_pass": r.get("peaks_by_pass"),
        "spots": {
            "riser_R1_0": riser,
            "blend_R1_0": blend,
            "catch_face_excl": catch_face,
            "tip_R0_15_s1": tip_s1,
            "tip_R0_15_vm": tip_vm,
            "bore_ligament": bore_lig,
            "nut_pin_vm": pin_bend,
            "nut_pin_shoulder_vm": pin_shoulder,
        },
    }


def main():
    res = json.loads(OUT.read_text(encoding="utf-8")) if OUT.exists() else {"nut_step_sha256": geom.nut_step_sha256(), "cases": {}, "sensitivity": {}}
    res["nut_step_sha256"] = geom.nut_step_sha256()

    # 1. Explicit two-density check at 600_mu030 latched (h_riser = 0.50 -> 0.26)
    r_c = fe.solve(build_case("nut_600_mu030_c", 600.0, 0.30, h_riser=0.50), where="winder", timeout_s=1800.0)
    sc = extract_spots(r_c, 600.0)
    gc.collect()

    r_f = fe.solve(build_case("nut_600_mu030", 600.0, 0.30, h_riser=0.26), where="winder", timeout_s=1800.0)
    sf = extract_spots(r_f, 600.0)
    gc.collect()

    s1_c = sc["spots"]["riser_R1_0"]["s1_MPa"]
    s1_f = sf["spots"]["riser_R1_0"]["s1_MPa"]
    vm_c = sc["spots"]["riser_R1_0"]["vm_MPa"]
    vm_f = sf["spots"]["riser_R1_0"]["vm_MPa"]
    chg_s1 = 100.0 * (s1_f - s1_c) / s1_f
    chg_vm = 100.0 * (vm_f - vm_c) / vm_f
    # Also report N_ns-normalized change (since coarse vs fine contact mesh shifts N_ns slightly)
    n_c, n_f = sc["N_ns_fe_N"], sf["N_ns_fe_N"]
    chg_vm_norm = 100.0 * ((vm_f / n_f) - (vm_c / n_c)) / (vm_f / n_f)
    sf["converged"] = abs(chg_s1) <= 5.0
    sf["change_pct"] = round(chg_s1, 2)
    sf["change_vm_pct"] = round(chg_vm, 2)
    sf["change_vm_norm_pct"] = round(chg_vm_norm, 2)
    sf["convergence"] = (
        f"two-density smooth fields (h_riser 0.50 -> 0.26 mm): "
        f"s1 {s1_c} -> {s1_f} MPa ({chg_s1:+.1f} %), "
        f"vm {vm_c} -> {vm_f} MPa ({chg_vm:+.1f} % raw, {chg_vm_norm:+.1f} % per N_ns)"
    )
    sf["peaks_by_pass"] = [
        {"pass": "coarse_h0.50", "s1": s1_c, "vm": vm_c, "N_ns_N": n_c, "nodes": sc["n_nodes"]},
        {"pass": "fine_h0.26", "s1": s1_f, "vm": vm_f, "N_ns_N": n_f, "nodes": sf["n_nodes"]},
    ]
    res["cases"]["600_mu030_coarse"] = sc
    res["cases"]["600_mu030"] = sf
    OUT.write_text(json.dumps(res, indent=1) + "\n", encoding="utf-8", newline="\n")

    # 2. Remaining load/mu latched cases at fine mesh (nonlinear contact -> re-run per case, never scaled)
    for cname in ("600_mu015", "517_mu030", "517_mu015"):
        cfg = loads.CASES[cname]
        r = fe.solve(build_case(f"nut_{cname}", cfg["F"], cfg["mu"], h_riser=0.26), where="winder", timeout_s=1800.0)
        res["cases"][cname] = extract_spots(r, cfg["F"])
        OUT.write_text(json.dumps(res, indent=1) + "\n", encoding="utf-8", newline="\n")
        gc.collect()

    # 3. Pull-away near-break pose (s_shift = 0.90 mm, leaving ~0.45 mm of the 1.345 mm engagement) + two-density check
    r_pc = fe.solve(build_case("nut_600_mu030_pullaway_c", 600.0, 0.30, h_riser=0.50, s_shift=0.90), where="winder", timeout_s=1800.0)
    spc = extract_spots(r_pc, 600.0)
    gc.collect()
    r_pf = fe.solve(build_case("nut_600_mu030_pullaway", 600.0, 0.30, h_riser=0.26, s_shift=0.90), where="winder", timeout_s=1800.0)
    spf = extract_spots(r_pf, 600.0)
    gc.collect()
    ps1_c, ps1_f = spc["spots"]["riser_R1_0"]["s1_MPa"], spf["spots"]["riser_R1_0"]["s1_MPa"]
    pvm_c, pvm_f = spc["spots"]["riser_R1_0"]["vm_MPa"], spf["spots"]["riser_R1_0"]["vm_MPa"]
    pchg_s1 = 100.0 * (ps1_f - ps1_c) / ps1_f
    pchg_vm = 100.0 * (pvm_f - pvm_c) / pvm_f
    pn_c, pn_f = spc["N_ns_fe_N"], spf["N_ns_fe_N"]
    pchg_vm_norm = 100.0 * ((pvm_f / pn_f) - (pvm_c / pn_c)) / (pvm_f / pn_f)
    spf["converged"] = abs(pchg_s1) <= 5.0
    spf["change_pct"] = round(pchg_s1, 2)
    spf["change_vm_pct"] = round(pchg_vm, 2)
    spf["change_vm_norm_pct"] = round(pchg_vm_norm, 2)
    spf["convergence"] = (
        f"two-density smooth fields (h_riser 0.50 -> 0.26 mm): "
        f"s1 {ps1_c} -> {ps1_f} MPa ({pchg_s1:+.1f} %), "
        f"vm {pvm_c} -> {pvm_f} MPa ({pchg_vm:+.1f} % raw, {pchg_vm_norm:+.1f} % per N_ns)"
    )
    spf["peaks_by_pass"] = [
        {"pass": "coarse_h0.50", "s1": ps1_c, "vm": pvm_c, "N_ns_N": pn_c, "nodes": spc["n_nodes"]},
        {"pass": "fine_h0.26", "s1": ps1_f, "vm": pvm_f, "N_ns_N": pn_f, "nodes": spf["n_nodes"]},
    ]
    res["cases"]["600_mu030_pullaway_coarse"] = spc
    res["cases"]["600_mu030_pullaway"] = spf

    # 4. Sensitivities: pin simply-supported span at |y| >= 4.0 (0.5 mm into plates, matching TRIG-HW)
    rs = fe.solve(build_case("nut_600_mu030_pin_y40", 600.0, 0.30, plate_y0=4.0, h_riser=0.26), where="winder", timeout_s=1800.0)
    res["sensitivity"]["pin_y40_600_mu030"] = extract_spots(rs, 600.0)
    gc.collect()

    # 5. Sensitivity: pin-bore contact vs tie (cached e311fc1757d20611)
    rc_pin = fe.load("e311fc1757d20611")
    res["sensitivity"]["pin_contact_600_mu030"] = extract_spots(rc_pin, 600.0)
    gc.collect()

    # 6. Sensitivity: zero dowel slip (cached probe 26ac47cd6d1f7d6a)
    rz = fe.load("26ac47cd6d1f7d6a")
    res["sensitivity"]["zeroslip_600_mu030"] = extract_spots(rz, 600.0)
    gc.collect()

    OUT.write_text(json.dumps(res, indent=1) + "\n", encoding="utf-8", newline="\n")
    print("Wrote", OUT)


if __name__ == "__main__":
    main()
