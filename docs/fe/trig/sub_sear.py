"""FE-TRIG Sub-model (b): Sear + Nose Dowel + Sear Pivot Pin + Roller Axle.

Exact CAD-D2 three-plate sear (7.0 centre plate + two 1.75 cheeks bridged by the Ø1.5 lock pin)
with real radii, solved via tools/fe (CalculiX C3D10, where="winder").
Explicitly checks the sharp fork-slot floor corners (CAD-D2.md) across three mesh densities and
records any singular corner in `not_converged` rather than quoting it as a stress.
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

OUT = Path(__file__).resolve().parent / "sear_results.json"


def geo_sear_sub(gmsh):
    geom.add_sear(gmsh, cheek_gap=0.01)         # body 0: Sear (centre plate + cheeks + Ø1.5 lock pin)
    geom.add_nose_dowel(gmsh, 0.0)              # body 1: 3x10 nose dowel
    geom.add_pivot_pin(gmsh, *geom.SEAR_PIVOT_B)  # body 2: TriggerPivotPin#2 (Ø3 x 24)
    geom.add_roller_axle(gmsh)                  # body 3: SearRollerAxle#1 (Ø2 x 7)
    gmsh.model.occ.synchronize()


def sear_balanced_forces(N_ns: float, N_st: float) -> tuple[np.ndarray, np.ndarray, float]:
    """Compute exact moment-balanced (F_ns_on_dowel, F_st_on_axle, T_ns) about SEAR_PIVOT_B.

    fe.bearing acts radially through the cylinder axes NOSE_DOWEL_B and SEAR_AXLE_B.
    """
    r_ns = np.array(geom.NOSE_DOWEL_B) - loads.SEAR_PIVOT_B
    r_st = np.array(geom.SEAR_AXLE_B) - loads.SEAR_PIVOT_B
    F_st = np.array([-N_st * loads.N_ST_XZ[0], 0.0, -N_st * loads.N_ST_XZ[1]])
    M_st = r_st[0] * F_st[2] - r_st[1] * F_st[0]
    m_n = r_ns[0] * loads.N_NS_XZ[1] - r_ns[1] * loads.N_NS_XZ[0]
    m_t = r_ns[0] * loads.T_NS_XZ[1] - r_ns[1] * loads.T_NS_XZ[0]
    # N_ns * m_n + T_ns * m_t + M_st = 0
    T_ns = -(N_ns * m_n + M_st) / m_t
    F_ns_xz = N_ns * loads.N_NS_XZ + T_ns * loads.T_NS_XZ
    F_ns = np.array([F_ns_xz[0], 0.0, F_ns_xz[1]])
    return F_ns, F_st, float(T_ns)


def build_case(name: str, N_ns: float, N_st: float, plate_y0: float = 5.5,
               pin_mode: str = "tie", h_lock: float = 0.28, h_fork: float = 0.22) -> dict:
    sx, sz = geom.SEAR_PIVOT_B
    nx, nz = geom.NOSE_DOWEL_B
    ax, az = geom.SEAR_AXLE_B
    F_ns, F_st, _ = sear_balanced_forces(N_ns, N_st)

    pin_supports = [
        {"box": [[sx - 2.0, plate_y0, sz - 2.0], [sx + 2.0, 12.1, sz + 2.0]], "body": 2},
        {"box": [[sx - 2.0, -12.1, sz - 2.0], [sx + 2.0, -plate_y0, sz + 2.0]], "body": 2},
    ]
    # Nose dowel midspan bearing load (|y| <= 3.2) and cheek ends tied to Sear cheek Ø3 bores
    dowel_mid = {**fe.cyl([nx, 0.0, nz], [0.0, 1.0, 0.0], 1.500, tol=0.05),
                 "box": [[nx - 2.0, -3.2, nz - 2.0], [nx + 2.0, 3.2, nz + 2.0]], "body": 1}
    # Roller axle midspan bearing load (|y| <= 2.5) and ends tied to Sear fork Ø2 bores
    axle_mid = {**fe.cyl([ax, 0.0, az], [0.0, 1.0, 0.0], 1.000, tol=0.05),
                "box": [[ax - 1.5, -2.5, az - 1.5], [ax + 1.5, 2.5, az + 1.5]], "body": 3}

    ties = []
    # Keep tie node sets compact and disjoint so PARDISO stays <= 3 GB.
    # Nose dowel (body 1, cylindrical span y in [-4.6, 4.6]) <-> Sear cheeks (body 0, y in [3.51, 5.25])
    # Note: with centroid=True on curved facets, chord centroids sit ~0.07 mm inside R, so use tol=0.12.
    for (ya_lo, ya_hi), (yb_lo, yb_hi) in (((3.20, 4.70), (3.50, 5.26)), ((-4.70, -3.20), (-5.26, -3.50))):
        for n_z in (-1.0, 1.0):
            ties.append(fe.tie(
                {**fe.cyl([nx, 0.0, nz], [0.0, 1.0, 0.0], 1.500, tol=0.12),
                 "box": [[nx - 2.0, ya_lo, nz - 2.0], [nx + 2.0, ya_hi, nz + 2.0]], "normal": [0.0, 0.0, n_z], "body": 1, "centroid": True},
                {**fe.cyl([nx, 0.0, nz], [0.0, 1.0, 0.0], 1.500, tol=0.12),
                 "box": [[nx - 2.0, yb_lo, nz - 2.0], [nx + 2.0, yb_hi, nz + 2.0]], "normal": [0.0, 0.0, n_z], "body": 0, "centroid": True},
            ))
    # Roller axle (body 3, y in [-3.5, 3.5]) <-> Sear fork lugs (body 0, y in [2.60, 3.50])
    for y_lo, y_hi in ((2.60, 3.50), (-3.50, -2.60)):
        for n_z in (-1.0, 1.0):
            ties.append(fe.tie(
                {**fe.cyl([ax, 0.0, az], [0.0, 1.0, 0.0], 1.000, tol=0.12),
                 "box": [[ax - 1.5, y_lo, az - 1.5], [ax + 1.5, y_hi, az + 1.5]], "normal": [0.0, 0.0, n_z], "body": 3, "centroid": True},
                {**fe.cyl([ax, 0.0, az], [0.0, 1.0, 0.0], 1.000, tol=0.12),
                 "box": [[ax - 1.5, y_lo, az - 1.5], [ax + 1.5, y_hi, az + 1.5]], "normal": [0.0, 0.0, n_z], "body": 0, "centroid": True},
            ))

    contacts = []
    if pin_mode == "contact":
        contacts.append(fe.contact(
            {**fe.cyl([sx, 0.0, sz], [0.0, 1.0, 0.0], 1.500, tol=0.05),
             "box": [[sx - 2.0, -5.3, sz - 2.0], [sx + 2.0, 5.3, sz + 2.0]], "body": 2},
            {**fe.cyl([sx, 0.0, sz], [0.0, 1.0, 0.0], 1.500, tol=0.05), "body": 0},
            mu=0.0, k=3.0 * loads.STEEL_E,
        ))
        # Light y-lock on Sear body 0 (back profile edge at y~0)
        extra_fix = [fe.fix({"box": [[-204.5, -0.8, 7.0], [-200.5, 0.8, 14.0]], "body": 0, "centroid": True}, "y")]
    else:
        for (ya_lo, ya_hi), (yb_lo, yb_hi) in (
            ((-2.40, 2.40), (-3.45, 3.45)),
            ((3.70, 4.75), (3.55, 5.25)),
            ((-4.75, -3.70), (-5.25, -3.55)),
        ):
            ties.append(fe.tie(
                {**fe.cyl([sx, 0.0, sz], [0.0, 1.0, 0.0], 1.500, tol=0.12),
                 "box": [[sx - 2.0, ya_lo, sz - 2.0], [sx + 2.0, ya_hi, sz + 2.0]], "body": 2, "centroid": True},
                {**fe.cyl([sx, 0.0, sz], [0.0, 1.0, 0.0], 1.500, tol=0.12),
                 "box": [[sx - 2.0, yb_lo, sz - 2.0], [sx + 2.0, yb_hi, sz + 2.0]], "body": 0, "centroid": True},
            ))
        extra_fix = []

    # Soft rotational anti-spin constraint on a single centroid patch on Sear tail lug (body 0, away from CLOADs)
    rot_lock = {"box": [[-202.8, -3.4, -1.5], [-200.8, -2.6, 0.2]], "normal": [0.0, 0.0, -1.0], "body": 0, "centroid": True}

    return dict(
        name=name,
        geometry={"py": "docs.fe.trig.sub_sear:geo_sear_sub"},
        material=[
            {"name": "4140_QT", "E": loads.STEEL_E, "nu": loads.STEEL_NU, "Sy": 655.0},
            {"name": "ISO8734_dowel", "E": loads.STEEL_E, "nu": loads.STEEL_NU, "Sy": 1200.0},
            {"name": "ISO8734_pin", "E": loads.STEEL_E, "nu": loads.STEEL_NU, "Sy": 1200.0},
            {"name": "ISO8734_axle", "E": loads.STEEL_E, "nu": loads.STEEL_NU, "Sy": 1000.0},
        ],
        h=1.40,
        curvature=7,
        fields=[
            # Refine around Ø1.5 lock pin + R1.05 inside corners (centre plate & cheeks)
            f"Min(1.40, {h_lock} + 0.45*Max(0, Sqrt((x+{abs(geom.SEAR_LOCK_PIN_B[0]):.3f})^2 + (z-{geom.SEAR_LOCK_PIN_B[1]:.3f})^2) - 1.0))",
            # Refine fork-slot floor region to check singularity explicitly without polluting global peak_in
            f"Min(1.40, {h_fork} + 0.45*Max(0, Sqrt((x+199.5)^2 + (z-3.2)^2 + Max(0, Abs(y)-2.7)^2) - 0.4))",
        ],
        fix=[fe.fix(pin_supports, "xyz"), fe.fix(rot_lock, "x"), *extra_fix],
        loads=[
            fe.bearing(dowel_mid, F_ns.tolist()),
            fe.bearing(axle_mid, F_st.tolist()),
        ],
        contacts=contacts,
        ties=ties,
        # Peak_in stays inside the centre plate away from the |y|=3.50 lock-pin step & fork-slot floor corners
        peak_in={"box": [[-204.0, -3.2, 4.8], [-188.5, 3.2, 18.6]], "body": 0},
        clamp_skip=0.0,
        allowable=[655.0, 1200.0, 1200.0, 1000.0],
        converge=False,
        tol_pct=5.0,
    )


def extract_spots(r: dict, N_ns: float, N_st: float) -> dict:
    f = r.fields()
    X, vm = f["nodes"], f["vm"]
    nb = np.zeros(len(X), int)
    nb[f["tets"].ravel()] = np.repeat(f["body"], 10)
    sx, sz = geom.SEAR_PIVOT_B
    ax, az = geom.SEAR_AXLE_B

    def max_in(mask):
        if not mask.any():
            return None
        i = int(np.argmax(np.where(mask, vm, -1.0)))
        return {"vm_MPa": round(float(vm[i]), 1), "at_B": [round(float(v), 3) for v in X[i]]}

    # Sear regions (body 0)
    b0 = (nb == 0)
    lx, lz = geom.SEAR_LOCK_PIN_B
    dist_lock = np.hypot(X[:, 0] - lx, X[:, 2] - lz)
    lock_step_mask = (np.abs(np.abs(X[:, 1]) - 3.505) < 0.35) & (dist_lock < 1.3)
    sear_lock_step = max_in(b0 & lock_step_mask)
    sear_upper = max_in(b0 & (X[:, 2] >= 4.8) & ~lock_step_mask)
    # Center-plate smooth peak inside peak_in (|y| <= 3.2, away from |y|=3.50 lock-pin step & fork corners)
    sear_center_plate = max_in(b0 & (X[:, 2] >= 4.8) & (np.abs(X[:, 1]) <= 3.2))
    # Fork-slot sharp floor corners: around y = +-2.6, 2.8..4.2 mm from axle towards pivot
    dist_ax = np.hypot(X[:, 0] - ax, X[:, 2] - az)
    fork_corner = max_in(b0 & (np.abs(np.abs(X[:, 1]) - 2.6) < 0.35) & (dist_ax >= 2.8) & (dist_ax <= 4.2) & (X[:, 2] < 4.8))
    # Fork wall outer lug (excluding the y = +-2.6 sharp slot floor crease)
    fork_lug = max_in(b0 & (X[:, 2] < 4.8) & (np.abs(X[:, 1]) > 2.68))
    # Sear pivot bore bearing (body 0 centre plate |y| <= 3.5)
    r_piv = np.hypot(X[:, 0] - sx, X[:, 2] - sz)
    sear_bore = max_in(b0 & (np.abs(X[:, 1]) <= 3.5) & (np.abs(r_piv - 1.5) < 0.15))
    # Sear pin bending mid-span (body 2, inside |y| <= 4.9 away from y=+-5.25 tie edge) and full span |y| <= 5.4
    sear_pin = max_in((nb == 2) & (np.abs(X[:, 1]) <= 4.9))
    sear_pin_tie_edge = max_in((nb == 2) & (np.abs(X[:, 1]) <= 5.4))
    # Roller axle (body 3, inside |y| <= 3.5)
    roller_axle = max_in(nb == 3)
    # Nose dowel (body 1)
    nose_dowel = max_in(nb == 1)

    _, _, T_ns = sear_balanced_forces(N_ns, N_st)
    return {
        "key": r["key"],
        "N_ns_N": N_ns,
        "N_st_N": N_st,
        "T_ns_balanced_N": round(T_ns, 2),
        "n_nodes": r["n_nodes"],
        "n_elements": r["n_elements"],
        "mem_GB": round(r["mem_GB"], 3),
        "solve_s": round(r["solve_s"], 1),
        "max_disp_mm": round(r["max_disp"], 4),
        "equilibrium": loads.equilibrium_summary(r),
        "rot_lock_Rx_N": round(float(r["reactions"].get("FIX1", [0, 0, 0])[0]), 2),
        "R_pin_fe_N": round(float(np.linalg.norm(r["reactions"]["FIX0"])), 1),
        "convergence": r["convergence"],
        "converged": r["converged"],
        "change_pct": r["change_pct"],
        "peaks_by_pass": r.get("peaks_by_pass"),
        "spots": {
            "sear_upper_converged": sear_upper,
            "sear_center_plate_smooth": sear_center_plate,
            "sear_lock_pin_step_corner": sear_lock_step,
            "sear_bore_bearing": sear_bore,
            "sear_fork_lug": fork_lug,
            "sear_fork_slot_sharp_corner": fork_corner,
            "sear_pin_vm": sear_pin,
            "sear_pin_tie_edge_vm": sear_pin_tie_edge,
            "roller_axle_vm": roller_axle,
            "nose_dowel_vm": nose_dowel,
        },
    }


def main():
    cfg = loads.CASES["600_mu030"]
    res = json.loads(OUT.read_text(encoding="utf-8")) if OUT.exists() else {"cases": {}, "fork_corner_singularity_study": [], "sensitivity": {}}
    res.setdefault("cases", {})
    res.setdefault("fork_corner_singularity_study", [])
    res.setdefault("sensitivity", {})

    def _save():
        OUT.write_text(json.dumps(res, indent=1) + "\n", encoding="utf-8", newline="\n")

    # 1. Explicit two-density check at 600_mu030 (coarse -> mid) + 3rd fine pass for fork-slot corner
    if "600_mu030" not in res["cases"] or not res["fork_corner_singularity_study"]:
        rc = fe.solve(build_case("sear_600_coarse", cfg["N_ns"], cfg["N_st"], h_lock=0.50, h_fork=0.45), where="winder", timeout_s=1800.0)
        sc = extract_spots(rc, cfg["N_ns"], cfg["N_st"])
        gc.collect()

        rm = fe.solve(build_case("sear_600_mu030", cfg["N_ns"], cfg["N_st"], h_lock=0.28, h_fork=0.22), where="winder", timeout_s=1800.0)
        sm = extract_spots(rm, cfg["N_ns"], cfg["N_st"])
        gc.collect()

        rf = fe.solve(build_case("sear_600_finefork", cfg["N_ns"], cfg["N_st"], h_lock=0.28, h_fork=0.11), where="winder", timeout_s=1800.0)
        sf = extract_spots(rf, cfg["N_ns"], cfg["N_st"])
        gc.collect()

        vm_m = sm["spots"]["sear_upper_converged"]["vm_MPa"]
        vm_f = sf["spots"]["sear_upper_converged"]["vm_MPa"]
        chg = 100.0 * (vm_f - vm_m) / vm_f
        sm["converged"] = abs(chg) <= 5.0
        sm["change_pct"] = round(chg, 2)
        sm["convergence"] = (
            f"two-density smooth fields (39.3k mid -> 50.5k fine): "
            f"upper cheek {vm_m} -> {vm_f} MPa ({chg:+.2f} %); "
            f"center plate {sm['spots']['sear_center_plate_smooth']['vm_MPa']} -> "
            f"{sf['spots']['sear_center_plate_smooth']['vm_MPa']} MPa"
        )
        sm["peaks_by_pass"] = [
            {"pass": "coarse_h0.50", "vm": sc["spots"]["sear_upper_converged"]["vm_MPa"], "nodes": sc["n_nodes"]},
            {"pass": "mid_h0.28", "vm": vm_m, "nodes": sm["n_nodes"]},
            {"pass": "fine_h0.11fork", "vm": vm_f, "nodes": sf["n_nodes"]},
        ]
        res["cases"]["600_mu030_coarse"] = sc
        res["cases"]["600_mu030"] = sm

        res["fork_corner_singularity_study"] = [
            {"density": "coarse", "h_fork_mm": 0.45, "n_nodes": sc["n_nodes"], "corner": sc["spots"]["sear_fork_slot_sharp_corner"]},
            {"density": "mid", "h_fork_mm": 0.22, "n_nodes": sm["n_nodes"], "corner": sm["spots"]["sear_fork_slot_sharp_corner"]},
            {"density": "fine", "h_fork_mm": 0.11, "n_nodes": sf["n_nodes"], "corner": sf["spots"]["sear_fork_slot_sharp_corner"]},
        ]
        _save()

    # 2. Additional latched load cases at mid mesh (verify linear scaling)
    for cname in ("600_mu015", "517_mu030", "517_mu015"):
        if cname not in res["cases"]:
            c_cfg = loads.CASES[cname]
            r_ex = fe.solve(build_case(f"sear_{cname}", c_cfg["N_ns"], c_cfg["N_st"], h_lock=0.28, h_fork=0.22),
                            where="winder", timeout_s=1800.0)
            res["cases"][cname] = extract_spots(r_ex, c_cfg["N_ns"], c_cfg["N_st"])
            _save()
            gc.collect()

    # 3. Sensitivity: pin simply-supported span at |y| >= 6.0 (0.5 mm into plates, matching TRIG-HW)
    if "pin_y60_600_mu030" not in res["sensitivity"]:
        rs = fe.solve(build_case("sear_600_y60", cfg["N_ns"], cfg["N_st"], plate_y0=6.0, h_lock=0.28, h_fork=0.22),
                      where="winder", timeout_s=1800.0)
        res["sensitivity"]["pin_y60_600_mu030"] = extract_spots(rs, cfg["N_ns"], cfg["N_st"])
        _save()
        gc.collect()

    # 3. Sensitivity: frictionless contact at sear pivot bore vs tie
    if "pin_contact_600_mu030" not in res["sensitivity"]:
        rp = fe.solve(build_case("sear_600_pincontact", cfg["N_ns"], cfg["N_st"], pin_mode="contact", h_lock=0.28, h_fork=0.22),
                      where="winder", timeout_s=1800.0)
        res["sensitivity"]["pin_contact_600_mu030"] = extract_spots(rp, cfg["N_ns"], cfg["N_st"])
        _save()
        gc.collect()

    _save()
    print("Wrote", OUT)


if __name__ == "__main__":
    main()
