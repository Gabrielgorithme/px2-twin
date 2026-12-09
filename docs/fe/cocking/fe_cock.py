"""FE-COCK: CalculiX 3D FE driver on Winder for cocking & lever plates.

Parts solved (E 40 governing cocking loads from px2_twin.twin.build.run_build('p2_pick')):
1. SliderBody_OutPlateV2 (docs/fe/inputs/SliderBody_OutPlateV2_frameB.step, 6061-T6 Sy 276 MPa)
2. PlateSliderV3#1 & PlateSliderV3_M#1 (px2_2026-12-04 GLBs, 7075-T6 Sy 503 MPa) + CAR-W 12-05 STEP check
3. SliderSpacer#1 (px2_2026-12-04 GLB, 7075-T6 Sy 503 MPa)
4. PlateArm#1 & PlateArm_ M#1 (docs/fe/inputs/PlateArm.step / PlateArm_M.step aligned to 12-04 GLB, 6061-T6 Sy 276 MPa)
5. PlateMidarmV2#1 & PlateMidarmV2_M#1 (docs/fe/inputs/PlateMidarmV2.step / PlateMidarmV2_M.step, 7075-T6 Sy 503 MPa)

Usage:
    python docs/fe/cocking/fe_cock.py [outplate|plateslider|spacer|platearm|midarm|carw|all]
"""

from __future__ import annotations

import gc
import json
import math
import sys
from pathlib import Path

import numpy as np

REPO = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(REPO))

from px2_twin.twin.build import run_build  # noqa: E402
from tools import fe  # noqa: E402
from tools.fe.twin import part_mesh  # noqa: E402

HERE = Path(__file__).resolve().parent
META = json.loads((HERE / "geom_meta.json").read_text(encoding="utf-8"))
OUT = HERE / "fe_cock_results.json"
E_SCALE = 40.0 / 35.0
MU_SLOT = 0.2
CKPT = HERE / "ckpt.json"
# OutPlateV2 share of the slot pin normals N1/N2 (both sides together): bound 0.5 per side (MID-BR bound-share
# convention; the MidPlateV2 next to it is ignored as a load path). Decision 2 in docs/handoffs/FE-COCK.md.
SLOT_SHARE = 0.5


def _solve(case: dict):
    """One Winder solve, checkpointed (never relaunches a cached solve)."""
    return fe.checkpoint_solve(CKPT, case["name"], case, where="winder")


def _load_results() -> dict:
    if OUT.exists():
        return json.loads(OUT.read_text(encoding="utf-8"))
    return {"task": "FE-COCK", "loads": {}, "solves": {}, "mirror_checks": {}}


def _save_results(res: dict) -> None:
    """Merge into the file on disk (several part runs may be going at once)."""
    disk = _load_results()
    for k in ("solves", "mirror_checks"):
        disk.setdefault(k, {}).update(res.get(k, {}))
    disk["loads"] = res.get("loads") or disk.get("loads", {})
    OUT.write_text(json.dumps(disk, indent=1), encoding="utf-8", newline="\n")


def get_governing_loads() -> dict:
    """Pull governing cocking loads directly from p2_pick carriage_statics (E 35 -> E 40)."""
    r = run_build("p2_pick")
    cs = r.sims["carriage_statics"]
    cs = cs if isinstance(cs, dict) else cs.model_dump()
    pts = cs["hook_points"] + cs["overtravel_points"]
    rs = cs["rear_stop"]
    hp = max(pts, key=lambda p: p["hand_N"])

    # Compute exact lever pivot reaction R = -(C + H) at rear_stop and hand_peak
    P = np.array(r.design.lever.pivot_B, float)
    Cp0 = np.array([-144.1332, -4.5493], float)
    G0 = np.array([-13.3514, -4.186], float)
    Rg = float(np.hypot(G0[0] - P[0], G0[1] - P[1]))
    a_g = math.atan2(*(G0 - P)[::-1]) - math.atan2(*(Cp0 - P)[::-1])

    def _lever_vecs(pt):
        J = np.array(pt["lever_joint_B"], float)
        u = np.array(pt["u_coupler"], float)
        Cv = float(pt["C_N"]) * u
        a = math.atan2(*(J - P)[::-1]) + a_g
        rg = np.array([math.cos(a), math.sin(a)])
        h_perp = np.array([-rg[1], rg[0]])
        mC = float((J[0] - P[0]) * Cv[1] - (J[1] - P[1]) * Cv[0])
        H = -math.copysign(float(pt["hand_N"]), mC) * h_perp
        R_piv = -(Cv + H)
        return dict(
            C_vec_E35=Cv.tolist(),
            H_vec_E35=H.tolist(),
            R_piv_vec_E35=R_piv.tolist(),
            R_piv_E35=float(np.linalg.norm(R_piv)),
            rho=float(np.linalg.norm(R_piv) / pt["C_N"]),
        )

    # Seat Tp and leg uy at rear_stop (sliders kink 10.0) from draw_force overtravel
    df = r.sims["draw_force"]
    df = df if isinstance(df, dict) else df.model_dump()
    ov_last = sorted(df["overtravel_points"], key=lambda p: p["string_x_B"])[-1]
    Tp_E35 = float(ov_last["Tp_N"])
    F_rs_E35 = float(rs["F_N"])
    ux_sl = min(0.9999, F_rs_E35 / (2.0 * Tp_E35))
    uy_sl = math.sqrt(max(0.0, 1.0 - ux_sl * ux_sl))

    # STR-16 SliderSpacer active bearing load ratio (reaction_s_spacer_N / hook_N at L2)
    str16 = json.loads((REPO / "docs" / "strings" / "plate_slider_notch_round_metrics.json").read_text(encoding="utf-8"))
    l2_sp = str16["results"]["conv|r1.0|channel_bottom|L2"]
    sp_ratio = float(l2_sp["spacer"]["reaction_s_spacer_N"] / (2.0 * l2_sp["x_N"]))

    return {
        "rear_stop_E35": {**rs, **_lever_vecs(rs), "Tp_N": Tp_E35, "ux_leg": ux_sl, "uy_leg": uy_sl},
        "rear_stop_E40": {
            "F_N": rs["F_N"] * E_SCALE,
            "C_N": rs["C_N"] * E_SCALE,
            "N1_N": rs["N1_N"] * E_SCALE,
            "N2_N": rs["N2_N"] * E_SCALE,
            "hand_N": rs["hand_N"] * E_SCALE,
            "Tp_N": Tp_E35 * E_SCALE,
            "ux_leg": ux_sl,
            "uy_leg": uy_sl,
            "Fx_plate_N": 0.5 * rs["F_N"] * E_SCALE,
            "Fy_inward_plate_N": Tp_E35 * (1.0 - uy_sl) * E_SCALE,
            "spacer_bearing_N": rs["F_N"] * E_SCALE * sp_ratio,
            "R_piv_vec_N": [v * E_SCALE for v in _lever_vecs(rs)["R_piv_vec_E35"]],
            "R_piv_N": _lever_vecs(rs)["R_piv_E35"] * E_SCALE,
            "C_vec_N": [v * E_SCALE for v in _lever_vecs(rs)["C_vec_E35"]],
            "H_vec_N": [v * E_SCALE for v in _lever_vecs(rs)["H_vec_E35"]],
            "J": rs["lever_joint_B"],
            "u": rs["u_coupler"],
        },
        "hand_peak_E35": {**hp, **_lever_vecs(hp)},
        "hand_peak_E40": {
            "F_N": hp["F_N"] * E_SCALE,
            "C_N": hp["C_N"] * E_SCALE,
            "N1_N": hp["N1_N"] * E_SCALE,
            "N2_N": hp["N2_N"] * E_SCALE,
            "hand_N": hp["hand_N"] * E_SCALE,
            "R_piv_vec_N": [v * E_SCALE for v in _lever_vecs(hp)["R_piv_vec_E35"]],
            "R_piv_N": _lever_vecs(hp)["R_piv_E35"] * E_SCALE,
            "C_vec_N": [v * E_SCALE for v in _lever_vecs(hp)["C_vec_E35"]],
            "H_vec_N": [v * E_SCALE for v in _lever_vecs(hp)["H_vec_E35"]],
            "J": hp["lever_joint_B"],
            "u": hp["u_coupler"],
        },
        "Rg_mm": Rg,
        "pivot_B": P.tolist(),
        "J_stow_B": Cp0.tolist(),
        "G_stow_B": G0.tolist(),
        "spacer_load_ratio_vs_hook": sp_ratio,
    }


def _check_eq(r: dict, ref_force_N: float | None = None) -> tuple[float, list[float]]:
    app = np.asarray(r["applied"], float)
    ra = r.get("reaction_audit") or {}
    if ra.get("total_reaction_N") is not None:
        # the solver's total (per-fix sums double-count nodes two fixes share, e.g. a patch touching a bore)
        reac = np.asarray(ra["total_reaction_N"], float)
    else:
        reac = np.sum(list(r["reactions"].values()) or [[0.0, 0.0, 0.0]], axis=0)
    res = app + reac
    denom = ref_force_N if ref_force_N is not None else max(float(np.linalg.norm(app)), 1e-9)
    err_pct = 100.0 * float(np.linalg.norm(res)) / denom
    return round(err_pct, 5), [round(float(v), 4) for v in res]


def _base_summary(r: dict, eq_err_pct: float, eq_res: list[float]) -> dict:
    return {
        "name": r["name"],
        "key": r["key"],
        "where": r["where"],
        "n_nodes": int(r["n_nodes"]),
        "n_elements": int(r["n_elements"]),
        "h": round(float(r["h"]), 4),
        "h_at_peak": round(float(r["h_at_peak"]), 4),
        "peak_vm_MPa": round(float(r["peak_vm"]), 2),
        "peak_at_B": [round(float(v), 3) for v in r["peak_at"]],
        "allowable_MPa": r["allowable"],
        "u": round(float(r["u"]), 4) if r["u"] is not None else None,
        "margin_SF": round(1.0 / float(r["u"]), 3) if r.get("u") else None,
        "converged": r["converged"],
        "change_pct": round(float(r["change_pct"]), 2) if r["change_pct"] is not None else None,
        "convergence": r["convergence"],
        "peaks_by_pass": r["peaks_by_pass"],
        "applied_N": [round(float(v), 3) for v in r["applied"]],
        "reactions_N": {k: [round(float(x), 3) for x in v] for k, v in r["reactions"].items()},
        "eq_err_pct": eq_err_pct,
        "eq_residual_N": eq_res,
        "max_disp_mm": round(float(r["max_disp"]), 5),
        "linear": bool(r["linear"]),
        "solve_s": round(float(r["solve_s"]), 1),
        "mem_GB": round(float(r["mem_GB"]), 3),
    }


def _spot_max(X: np.ndarray, vm: np.ndarray, mask: np.ndarray) -> dict:
    if not mask.any():
        return {"vm_MPa": None, "at_B": None, "n_nodes": 0}
    idx = np.nonzero(mask)[0]
    i = idx[int(np.argmax(vm[idx]))]
    return {
        "vm_MPa": round(float(vm[i]), 2),
        "p95_vm_MPa": round(float(np.percentile(vm[idx], 95)), 2),
        "mean_vm_MPa": round(float(vm[idx].mean()), 2),
        "at_B": [round(float(v), 3) for v in X[i]],
        "n_nodes": int(len(idx)),
    }


# ------------------------------------------------------------------------------------------------
# 1. SliderBody_OutPlateV2
# ------------------------------------------------------------------------------------------------
def solve_outplate(loads: dict, res: dict, glb_only: bool = False) -> None:
    rs = loads["rear_stop_E40"]
    rp = -np.array(rs["R_piv_vec_N"]) * 0.5  # force ON body plate = -(reaction ON lever)
    f_front = [-MU_SLOT * SLOT_SHARE * rs["N1_N"], 0.0, -SLOT_SHARE * rs["N1_N"]]
    f_rear = [-MU_SLOT * SLOT_SHARE * abs(rs["N2_N"]), 0.0, SLOT_SHARE * abs(rs["N2_N"])]

    body_holes = [
        fe.cyl([-216.0, 0, 13.22], [0, 1, 0], 1.0, tol=0.06),
        fe.cyl([-207.98, 0, 11.99], [0, 1, 0], 1.0, tol=0.06),
        fe.cyl([-200.06, 0, 14.43], [0, 1, 0], 1.0, tol=0.06),
        fe.cyl([-191.01, 0, 20.21], [0, 1, 0], 1.0, tol=0.06),
        fe.cyl([10.28, 0, 18.0], [0, 1, 0], 1.6, tol=0.08),
        fe.cyl([9.52, 0, 0.98], [0, 1, 0], 1.6, tol=0.08),
    ]
    pin_holes = [
        fe.cyl([-215.887, 0, 6.0], [0, 1, 0], 1.5, tol=0.06),
        fe.cyl([-195.46, 0, 9.58], [0, 1, 0], 1.5, tol=0.06),
        fe.cyl([-185.99, 0, 16.0], [0, 1, 0], 1.5, tol=0.06),
    ]
    lever_bore = fe.cyl([-229.887, 0, 6.0], [0, 1, 0], 1.5, tol=0.06)
    front_flank = {"box": [[-165.02, 10.0, 14.5], [-162.02, 13.0, 15.3]], "normal": [0, 0, 1], "tol": 0.05, "centroid": True}
    rear_flank = {"box": [[-185.02, 10.0, 8.7], [-182.02, 13.0, 9.5]], "normal": [0, 0, -1], "tol": 0.05, "centroid": True}

    def _run(name, holes, geometry=None, glb_tol=None):
        case = dict(
            name=name,
            geometry=geometry or {"step": "docs/fe/inputs/SliderBody_OutPlateV2_frameB.step"},
            material="6061-T6",
            allowable=276.0,
            h=2.5,
            h_peak=0.25,
            refine=[
                dict(at=[-229.887, 11.5, 6.0], r=5.0, h=0.45),
                dict(at=[-163.52, 11.5, 14.9], r=4.0, h=0.6),
                dict(at=[-183.52, 11.5, 9.1], r=4.0, h=0.6),
            ],
            fix=[fe.fix(holes)],
            loads=[
                fe.bearing(lever_bore, [rp[0], 0.0, rp[1]]),
                fe.force(front_flank, f_front),
                fe.force(rear_flank, f_rear),
            ],
        )
        r = _solve(case)
        eq_pct, eq_res = _check_eq(r)
        assert eq_pct < 1.0, f"{name} eq error {eq_pct}% >= 1%"
        f = r.fields()
        X, vm = f["nodes"], f["vm"]
        piv_m = np.hypot(X[:, 0] - (-229.887), X[:, 2] - 6.0) <= 2.3
        fr_m = (np.abs(X[:, 0] - (-163.52)) <= 2.2) & (np.abs(X[:, 2] - 14.9) <= 1.2)
        rr_m = (np.abs(X[:, 0] - (-183.52)) <= 2.2) & (np.abs(X[:, 2] - 9.1) <= 1.2)
        info = _base_summary(r, eq_pct, eq_res)
        info["spots"] = {
            "lever_pivot_bore": _spot_max(X, vm, piv_m),
            "slot_flank_front": _spot_max(X, vm, fr_m),
            "slot_flank_rear": _spot_max(X, vm, rr_m),
        }
        del f, X, vm
        gc.collect()
        return info

    if glb_only:
        # Field-only twin of the reference solve on the twin part itself (faceted GLB, closed in px2_2026-12-04): its
        # nodes coincide with the GLB vertices, which the field self-check (tools/fe test_fe_field_demo_export) needs.
        def _t(sel):
            out = dict(sel)
            out["tol"] = 0.12
            return out
        res["solves"]["outplate_v2_glb_rear_stop_e40"] = _run(
            "outplate_v2_glb_rear_stop_e40", [_t(h) for h in body_holes], geometry={"part": "SliderBody_OutPlateV2#1"})
        _save_results(res)
        return
    res["solves"]["outplate_v2_rear_stop_e40"] = _run("outplate_v2_rear_stop_e40", body_holes)
    res["solves"]["outplate_v2_sens_all_pins"] = _run("outplate_v2_sens_all_pins", body_holes + pin_holes)

    # Mirror symmetry check on OutPlateV2 GLB
    from scipy.spatial import cKDTree
    ma = part_mesh("SliderBody_OutPlateV2#1", merged=False)
    mb = part_mesh("MirrorSliderBody_OutPlateV2#1", merged=False)
    va_m = np.asarray(ma.vertices, float).copy()
    va_m[:, 1] *= -1.0
    vb = np.asarray(mb.vertices, float)
    mir_err = float(max(cKDTree(vb).query(va_m)[0].max(), cKDTree(va_m).query(vb)[0].max()))
    res["mirror_checks"]["outplate_v2"] = {
        "strategy": "single_solve_mirror_y",
        "left_vol_mm3": round(float(ma.volume), 3),
        "right_vol_mm3": round(float(mb.volume), 3),
        "mirror_hausdorff_mm": round(mir_err, 5),
        "verified": mir_err < 0.01,
    }
    _save_results(res)


# ------------------------------------------------------------------------------------------------
# 2. PlateSliderV3#1 & PlateSliderV3_M#1 + CAR-W cross-check
# ------------------------------------------------------------------------------------------------
def solve_plateslider(loads: dict, res: dict) -> None:
    rs = loads["rear_stop_E40"]
    R = np.array(META["carriage"]["R_c2b"])
    t = np.array(META["carriage"]["t_c2b"])
    fx_B = R @ np.array([rs["Fx_plate_N"], 0.0])
    pts_C = np.array([[-3.0, 18.0], [-3.0, 20.8], [0.2, 18.0], [0.2, 20.8]])
    pts_B = pts_C @ R.T + t
    lo, hi = pts_B.min(0), pts_B.max(0)

    def _run(name, node, y_sign, m3_r, m3_tol, front_dofs="xz", converge=True):
        fy_vec = [0.0, -y_sign * rs["Fy_inward_plate_N"], 0.0]
        wall_sel = {
            "box": [[lo[0] - 0.2, min(y_sign * 9.25, y_sign * 9.97), lo[1] - 0.2],
                    [hi[0] + 0.2, max(y_sign * 9.25, y_sign * 9.97), hi[1] + 0.2]],
            "centroid": True,
        }
        outer_sel = {
            "box": [[lo[0] - 0.2, min(y_sign * 9.95, y_sign * 10.05), lo[1] - 0.2],
                    [hi[0] + 0.2, max(y_sign * 9.95, y_sign * 10.05), hi[1] + 0.2]],
            "normal": [0, y_sign, 0],
            "centroid": True,
        }
        rear_bore = fe.cyl([-19.133, 0, 6.013], [0, 1, 0], 2.49, tol=0.10)
        front_bore = fe.cyl([1.296, 0, -4.139], [0, 1, 0], 1.494, tol=0.12)
        m3_hole = fe.cyl([3.37, 0, 14.87], [0, 1, 0], m3_r, tol=m3_tol)
        spacer_inner = {
            "plane": ["y", y_sign * 8.10],
            "tol": 0.05,
            "box": [[1.08, y_sign * 8.10 - 0.1, 11.24], [6.76, y_sign * 8.10 + 0.1, 18.99]],
            "centroid": True,
        }
        notch_b = (R @ np.array([-1.285, 19.389]) + t).tolist()
        fixes = [
            fe.fix(rear_bore, "xyz"),
            fe.fix(spacer_inner, "y"),
            fe.fix(m3_hole, "y"),
        ]
        if front_dofs:
            fixes.append(fe.fix(front_bore, front_dofs))
        case = dict(
            name=name,
            geometry={"part": node},
            material="7075-T6",
            allowable=503.0,
            h=0.85,
            h_peak=0.15,
            converge=converge,
            second_order_linear=True,
            refine=[
                dict(at=[notch_b[0], y_sign * 9.5, notch_b[1]], r=3.0, h=0.25),
                dict(at=[2.0, y_sign * 8.1, 16.5], r=2.5, h=0.35),
            ],
            fix=fixes,
            loads=[
                fe.force(wall_sel, [float(fx_B[0]), 0.0, float(fx_B[1])]),
                fe.force(outer_sel, fy_vec),
            ],
        )
        r = _solve(case)
        eq_pct, eq_res = _check_eq(r)
        assert eq_pct < 1.0, f"{name} eq error {eq_pct}% >= 1%"
        f = r.fields()
        X, vm = f["nodes"], f["vm"]
        X_C = (X[:, [0, 2]] - t) @ R
        notch_m = (np.hypot(X_C[:, 0] - (-1.285), X_C[:, 1] - 19.389) <= 3.2)
        sp_m = (X_C[:, 0] >= 2.0) & (X_C[:, 0] <= 9.2) & (X_C[:, 1] >= 21.0) & (X_C[:, 1] <= 27.0) & (np.abs(X[:, 1] - y_sign * 8.1) <= 0.3)
        info = _base_summary(r, eq_pct, eq_res)
        info["spots"] = {
            "notch_r15_zone": _spot_max(X, vm, notch_m),
            "spacer_edge_zone": _spot_max(X, vm, sp_m),
        }
        del f, X, vm, X_C
        gc.collect()
        return info

    res["solves"]["plateslider_v3_rear_stop_e40"] = _run("plateslider_v3_rear_stop_e40", "PlateSliderV3#1", 1.0, 1.245, 0.15, "xz", True)
    res["solves"]["plateslider_v3_m_rear_stop_e40"] = _run("plateslider_v3_m_rear_stop_e40", "PlateSliderV3_M#1", -1.0, 1.50, 0.35, "xz", True)
    res["solves"]["plateslider_v3_sens_no_front"] = _run("plateslider_v3_sens_no_front", "PlateSliderV3#1", 1.0, 1.245, 0.15, None, False)

    # Mirror / L vs R comparison
    m_l = part_mesh("PlateSliderV3#1", merged=False)
    m_r = part_mesh("PlateSliderV3_M#1", merged=False)
    l_pk = res["solves"]["plateslider_v3_rear_stop_e40"]["spots"]["notch_r15_zone"]["vm_MPa"]
    r_pk = res["solves"]["plateslider_v3_m_rear_stop_e40"]["spots"]["notch_r15_zone"]["vm_MPa"]
    res["mirror_checks"]["plateslider_v3"] = {
        "strategy": "separate_solves_left_and_right",
        "left_vol_mm3": round(float(m_l.volume), 3),
        "right_vol_mm3": round(float(m_r.volume), 3),
        "asymmetry_note": "Left tapped M3 vs Right M3 countersink (~18 mm3 difference)",
        "left_notch_vm_MPa": l_pk,
        "right_notch_vm_MPa": r_pk,
        "diff_pct": round(100.0 * (r_pk - l_pk) / l_pk, 2),
    }
    _save_results(res)


def solve_plateslider_carw(loads: dict, res: dict) -> None:
    """PlateSliderV3 / PlateSliderV3_M as drawn since CAD-CARW (bent plate, |y| 3.90-10.0, docs/fe/inputs/*_CARW.step),
    one solve per side (left tapped M2.5, right counterbored: not mirror images). Load: today's E40 rear stop per side
    on the tooth seat (Fx = F/2 forward, Fy = Tp (1 - uy) inward, CAR-W's formula). Supports: rear Ø5 bore (xyz),
    front Ø3 bore (xz), the head's inner face on the SliderSpacer footprint (y, rigid closed joint), the screw (y)."""
    rs = loads["rear_stop_E40"]
    R = np.array(META["carriage"]["R_c2b"])
    t = np.array(META["carriage"]["t_c2b"])
    fx_B = R @ np.array([rs["Fx_plate_N"], 0.0])
    Fy = float(rs["Fy_inward_plate_N"])
    pts_C = np.array([[-1.4, 18.2], [-1.4, 20.6], [0.5, 18.2], [0.5, 20.6]])
    pb = pts_C @ R.T + t
    lo, hi = pb.min(0), pb.max(0)
    m25 = R @ np.array([6.0, 24.0]) + t
    sp_c = R @ np.array([5.93, 24.02]) + t  # SliderSpacer face centroid (C x 2.38..9.48, z 21.26..26.78)
    root_b = R @ np.array([-0.5, 21.2]) + t
    corner_b = R @ np.array([11.2, 21.2]) + t
    notch_c = np.array([0.215, 19.389])

    def _run(name, step, s):
        ylo, yhi = sorted([s * 3.85, s * 5.95])
        tooth_seat = {"box": [[lo[0] - 0.2, ylo, lo[1] - 0.2], [hi[0] + 0.2, yhi, hi[1] + 0.2]], "centroid": True}
        spacer_face = {"plane": ["y", s * 3.90], "tol": 0.05, "ball": [float(sp_c[0]), s * 3.90, float(sp_c[1]), 3.0]}
        if s > 0:
            screw = fe.cyl([float(m25[0]), 0, float(m25[1])], [0, 1, 0], 1.025, tol=0.15)
        else:
            screw = {"plane": ["y", -7.40], "tol": 0.05, "ball": [float(m25[0]), -7.40, float(m25[1]), 2.45]}
        case = dict(
            name=name,
            geometry={"step": step},
            material="7075-T6",
            allowable=503.0,
            h=1.0,
            h_peak=0.15,
            refine=[
                dict(at=[float(root_b[0]), s * 5.9, float(root_b[1])], r=3.0, h=0.3),
                dict(at=[float(corner_b[0]), s * 9.0, float(corner_b[1])], r=3.0, h=0.3),
            ],
            fix=[
                fe.fix(fe.cyl([-19.133, 0, 6.013], [0, 1, 0], 2.49, tol=0.15), "xyz"),
                fe.fix(fe.cyl([1.296, 0, -4.139], [0, 1, 0], 1.494, tol=0.15), "xz"),
                fe.fix(spacer_face, "y"),
                fe.fix(screw, "y"),
            ],
            loads=[fe.force(tooth_seat, [float(fx_B[0]), -s * Fy, float(fx_B[1])])],
        )
        r = _solve(case)
        eq_pct, eq_res = _check_eq(r)
        assert eq_pct < 1.0, f"{name} eq error {eq_pct}% >= 1%"
        f = r.fields()
        X, vm = f["nodes"], f["vm"]
        X_C = (X[:, [0, 2]] - t) @ R
        ay = np.abs(X[:, 1])
        tooth_root_m = (ay >= 3.85) & (ay <= 7.0) & (X_C[:, 0] >= -3.0) & (X_C[:, 0] <= 8.5) & (X_C[:, 1] >= 19.8) & (X_C[:, 1] <= 23.0)
        lane_corner_m = (ay >= 8.0) & (X_C[:, 0] >= 8.5) & (X_C[:, 0] <= 14.5) & (X_C[:, 1] >= 16.5) & (X_C[:, 1] <= 23.0)
        notch_m = np.hypot(X_C[:, 0] - notch_c[0], X_C[:, 1] - notch_c[1]) <= 2.2
        info = _base_summary(r, eq_pct, eq_res)
        info["geometry"] = step
        info["support_note"] = ("FIX2 = the head's inner face on the SliderSpacer footprint (rigid closed joint, the main y "
                                "path); tools.fe marks it stabilizer only because its selector uses a ball: the leakage "
                                "warning is that flag, not a short to ground")
        info["warnings"] = list(r.get("warnings") or [])
        info["load_per_side_N"] = {"Fx": round(float(rs["Fx_plate_N"]), 2), "Fy_inward": round(Fy, 2)}
        info["peak_at_C"] = [round(float(v), 3) for v in ((np.array(r["peak_at"])[[0, 2]] - t) @ R)]
        info["spots"] = {
            "tooth_root": _spot_max(X, vm, tooth_root_m),
            "lane_window_corner": _spot_max(X, vm, lane_corner_m),
            "notch_r15_seat": _spot_max(X, vm, notch_m),
        }
        del f, X, vm, X_C
        gc.collect()
        return info

    res["solves"]["plateslider_carw_L_rear_stop_e40"] = _run(
        "plateslider_carw_L_rear_stop_e40", "docs/fe/inputs/PlateSliderV3_CARW.step", 1.0)
    _save_results(res)
    res["solves"]["plateslider_carw_R_rear_stop_e40"] = _run(
        "plateslider_carw_R_rear_stop_e40", "docs/fe/inputs/PlateSliderV3_M_CARW.step", -1.0)
    sl = res["solves"]["plateslider_carw_L_rear_stop_e40"]["peak_vm_MPa"]
    sr = res["solves"]["plateslider_carw_R_rear_stop_e40"]["peak_vm_MPa"]
    res["mirror_checks"]["plateslider_carw"] = {
        "strategy": "separate_solves_left_and_right (tapped M2.5 left, counterbore right: not mirror images)",
        "left_peak_MPa": sl, "right_peak_MPa": sr, "diff_pct": round(100.0 * (sr - sl) / sl, 2)}
    _save_results(res)


def solve_carw(res: dict) -> None:
    """Solve 12-05 CAD-CARW PlateSliderV3_CARW.step at CAR-W E40 rear-stop load (Fx=204.3, Fy=142.9 N)."""
    carw_m = json.loads((REPO / "docs" / "carriage" / "CAR-W" / "car_w_metrics.json").read_text(encoding="utf-8"))
    c_e40 = carw_m["strength"]["cases"]["E40 rear stop (nominal peak)"]
    Fx_C = float(c_e40["Fx_per_side_N"])
    Fy_C = float(c_e40["Fy_inward_per_side_N"])

    R = np.array(META["carriage"]["R_c2b"])
    t = np.array(META["carriage"]["t_c2b"])
    fx_B = R @ np.array([Fx_C, 0.0])

    # Tooth seat in C: round centered at (0.215, 19.389), R1.5, y in [3.9, 5.9]
    pts_C = np.array([[-1.4, 18.2], [-1.4, 20.6], [0.5, 18.2], [0.5, 20.6]])
    pts_B = pts_C @ R.T + t
    lo, hi = pts_B.min(0), pts_B.max(0)

    tooth_seat = {
        "box": [[lo[0] - 0.2, 3.85, lo[1] - 0.2], [hi[0] + 0.2, 5.95, hi[1] + 0.2]],
        "centroid": True,
    }
    rear_bore = fe.cyl([-19.133, 0, 6.013], [0, 1, 0], 2.49, tol=0.15)
    front_bore = fe.cyl([1.296, 0, -4.139], [0, 1, 0], 1.494, tol=0.15)
    m25_c2b = R @ np.array([6.0, 24.0]) + t
    m25_hole = fe.cyl([float(m25_c2b[0]), 0, float(m25_c2b[1])], [0, 1, 0], 1.025, tol=0.15)
    head_inner = {"plane": ["y", 3.90], "tol": 0.05}

    root_b = R @ np.array([-0.5, 21.2]) + t
    corner_b = R @ np.array([11.2, 21.2]) + t
    case = dict(
        name="plateslider_carw_tooth_e40",
        geometry={"step": "docs/fe/inputs/PlateSliderV3_CARW.step"},
        material="7075-T6",
        allowable=455.0,
        h=1.2,
        h_peak=0.25,
        refine=[
            dict(at=[float(root_b[0]), 5.9, float(root_b[1])], r=3.0, h=0.3),
            dict(at=[float(corner_b[0]), 9.0, float(corner_b[1])], r=3.0, h=0.3),
        ],
        fix=[
            fe.fix(rear_bore, "xyz"),
            fe.fix(front_bore, "xz"),
            fe.fix(head_inner, "y"),
            fe.fix(m25_hole, "y"),
        ],
        loads=[fe.force(tooth_seat, [float(fx_B[0]), -Fy_C, float(fx_B[1])])],
    )
    r = _solve(case)
    eq_pct, eq_res = _check_eq(r)
    assert eq_pct < 1.0, f"CAR-W eq error {eq_pct}% >= 1%"
    f = r.fields()
    X, vm = f["nodes"], f["vm"]
    X_C = (X[:, [0, 2]] - t) @ R
    tooth_root_m = (X[:, 1] >= 3.85) & (X[:, 1] <= 7.0) & (X_C[:, 0] >= -3.0) & (X_C[:, 0] <= 8.5) & (X_C[:, 1] >= 19.8) & (X_C[:, 1] <= 23.0)
    lane_corner_m = (X[:, 1] >= 8.0) & (X_C[:, 0] >= 8.5) & (X_C[:, 0] <= 14.5) & (X_C[:, 1] >= 16.5) & (X_C[:, 1] <= 23.0)
    info = _base_summary(r, eq_pct, eq_res)
    info["spots"] = {
        "tooth_root": _spot_max(X, vm, tooth_root_m),
        "lane_window_corner": _spot_max(X, vm, lane_corner_m),
    }
    res["solves"]["plateslider_carw_tooth_e40"] = info
    del f, X, vm, X_C
    gc.collect()
    _save_results(res)


# ------------------------------------------------------------------------------------------------
# 3. SliderSpacer#1
# ------------------------------------------------------------------------------------------------
def solve_spacer(loads: dict, res: dict) -> None:
    rs = loads["rear_stop_E40"]
    F_sp = float(rs["spacer_bearing_N"])  # 793.9 N per side (STR-16 ratio at hook_N 442.78 N)
    # Active rear-lower pivot edge strip on y = ±8.10 (B x in [1.4, 3.8], z in [15.5, 18.6])
    strip_pos = {"plane": ["y", 8.10], "box": [[1.35, 8.05, 15.5], [3.85, 8.15, 18.6]], "tol": 0.05, "centroid": True}
    strip_neg = {"plane": ["y", -8.10], "box": [[1.35, -8.15, 15.5], [3.85, -8.05, 18.6]], "tol": 0.05, "centroid": True}
    m3_bore = fe.cyl([3.37, 0, 14.87], [0, 1, 0], 1.494, tol=0.08)

    case = dict(
        name="sliderspacer_rear_stop_e40",
        geometry={"part": "SliderSpacer#1"},
        material="7075-T6",
        allowable=503.0,
        h=0.75,
        h_peak=0.20,
        refine=[
            dict(at=[2.6, 8.1, 17.0], r=2.5, h=0.25),
            dict(at=[2.6, -8.1, 17.0], r=2.5, h=0.25),
        ],
        fix=[fe.fix(m3_bore, "xyz")],
        loads=[
            fe.force(strip_pos, [0.0, -F_sp, 0.0]),
            fe.force(strip_neg, [0.0, +F_sp, 0.0]),
        ],
    )
    r = _solve(case)
    eq_pct, eq_res = _check_eq(r, ref_force_N=F_sp)
    assert eq_pct < 1.0, f"SliderSpacer eq error {eq_pct}% >= 1%"
    f = r.fields()
    X, vm, S = f["nodes"], f["vm"], f["stress"]
    strip_m = ((np.abs(np.abs(X[:, 1]) - 8.10) <= 0.05) & (X[:, 0] >= 1.35) & (X[:, 0] <= 3.85) & (X[:, 2] >= 15.5) & (X[:, 2] <= 18.6))
    info = _base_summary(r, eq_pct, eq_res)
    info["applied_single_side_N"] = round(F_sp, 2)
    info["spots"] = {
        "pivot_bearing_strip": _spot_max(X, vm, strip_m),
        "pivot_bearing_mean_syy_MPa": round(float(np.abs(S[strip_m, 1]).mean()), 2) if strip_m.any() else None,
    }
    res["solves"]["sliderspacer_rear_stop_e40"] = info
    del f, X, vm, S
    gc.collect()
    _save_results(res)


def solve_spacer_carw(loads: dict, res: dict) -> None:
    """SliderSpacer as drawn since CAD-CARW (|y| <= 3.90, 177.7 mm3): a compression block clamped between the two
    plate heads by the M2.5 12.9 screw at C (6.0, 24.0). Load (CAR-W spacer_joint, closed interface): max preload
    1490 N (mu 0.10) + the joint moment of the tooth load, M = F_needed * I / (A * c) from CAR-W's no-gap preload
    (1094 N at Fx 204.3 / Fy 142.9 N), scaled by the larger of today's Fx, Fy ratios (bound)."""
    rs = loads["rear_stop_E40"]
    sj = json.loads((REPO / "docs" / "carriage" / "CAR-W" / "spacer_joint_metrics.json").read_text(encoding="utf-8"))
    ng = sj["joint"]["cases"]["E40 rear stop (nominal peak)"]["no_gap"]
    P = float(sj["joint"]["preload_N"]["max (mu 0.10)"])
    c_front = float(ng["front_x"]) - float(ng["xc"])
    M_carw = float(ng["preload_needed_N"]) * float(ng["I_mm4"]) / (float(ng["A_mm2"]) * c_front)
    k_load = max(rs["Fx_plate_N"] / 204.3, rs["Fy_inward_plate_N"] / 142.9)
    M = M_carw * k_load
    R = np.array(META["carriage"]["R_c2b"])
    t = np.array(META["carriage"]["t_c2b"])
    # face +3.90 spans C x 2.38..9.48, z 21.26..26.78 on the CAR-W STEP (0.23 mm off the CAR-W outline: pose fit)
    rear_C, front_C = np.array([3.2, 24.0]), np.array([8.7, 24.0])
    rear_B, front_B = R @ rear_C + t, R @ front_C + t
    d = float(np.linalg.norm(front_C - rear_C))
    dF = M / d
    face_top = {"plane": ["y", 3.90], "tol": 0.02}
    rear_sel = {"plane": ["y", 3.90], "tol": 0.02, "ball": [float(rear_B[0]), 3.90, float(rear_B[1]), 0.9], "centroid": True}
    front_sel = {"plane": ["y", 3.90], "tol": 0.02, "ball": [float(front_B[0]), 3.90, float(front_B[1]), 0.9], "centroid": True}
    face_bot = {"plane": ["y", -3.90], "tol": 0.02}
    p1 = [float(rear_B[0]), -3.90, float(rear_B[1])]
    p2 = [float(front_B[0]), -3.90, float(front_B[1])]
    case = dict(
        name="sliderspacer_carw_preload_e40",
        geometry={"step": "docs/fe/inputs/SliderSpacer_CARW.step"},
        material="7075-T6",
        allowable=503.0,
        h=0.6,
        h_peak=0.12,
        refine=[dict(at=[float(rear_B[0]), 3.9, float(rear_B[1])], r=1.5, h=0.3),
                dict(at=[float(front_B[0]), 3.9, float(front_B[1])], r=1.5, h=0.3)],
        fix=[fe.fix(face_bot, "y"), fe.stabilize(p1, "xz"), fe.stabilize(p2, "z")],
        loads=[
            fe.force(face_top, [0.0, -P, 0.0]),
            fe.force(rear_sel, [0.0, -dF, 0.0]),
            fe.force(front_sel, [0.0, +dF, 0.0]),
        ],
    )
    r = _solve(case)
    eq_pct, eq_res = _check_eq(r, ref_force_N=P)
    assert eq_pct < 1.0, f"SliderSpacer CAR-W eq error {eq_pct}% >= 1%"
    f = r.fields()
    X, vm, S = f["nodes"], f["vm"], f["stress"]
    face_m = np.abs(np.abs(X[:, 1]) - 3.90) <= 0.02
    mid_m = np.abs(X[:, 1]) <= 1.0
    info = _base_summary(r, eq_pct, eq_res)
    info["load_model"] = {"preload_N": P, "M_carw_Nmm": round(M_carw, 1), "k_load": round(k_load, 4),
                          "M_Nmm": round(M, 1), "couple_arm_mm": d, "couple_dF_N": round(dF, 2),
                          "hand_sigma_max_MPa": round(P / float(ng["A_mm2"]) + M * c_front / float(ng["I_mm4"]), 2)}
    info["spots"] = {
        "contact_faces": _spot_max(X, vm, face_m),
        "mid_section": _spot_max(X, vm, mid_m),
        "mid_section_max_abs_syy_MPa": round(float(np.abs(S[mid_m, 1]).max()), 2),
    }
    res["solves"]["sliderspacer_carw_preload_e40"] = info
    del f, X, vm, S
    gc.collect()
    _save_results(res)


# ------------------------------------------------------------------------------------------------
# 4. PlateArm#1 & PlateArm_ M#1
# ------------------------------------------------------------------------------------------------
def solve_platearm(loads: dict, res: dict, glb_only: bool = False) -> None:
    P = np.array(loads["pivot_B"], float)
    J_stow = np.array(loads["J_stow_B"], float)
    G_stow = np.array(loads["G_stow_B"], float)
    Rg = float(loads["Rg_mm"])

    def _stow_vecs(case_loads):
        J_case = np.array(case_loads["lever_joint_B"] if "lever_joint_B" in case_loads else case_loads["J"], float)
        u_case = np.array(case_loads["u_coupler"] if "u_coupler" in case_loads else case_loads["u"], float)
        C = float(case_loads["C_N"])
        hand = float(case_loads["hand_N"])
        ang_J_case = math.atan2(J_case[1] - P[1], J_case[0] - P[0])
        ang_J_stow = math.atan2(J_stow[1] - P[1], J_stow[0] - P[0])
        d_ang = ang_J_stow - ang_J_case
        cd, sd = math.cos(d_ang), math.sin(d_ang)
        R_rot = np.array([[cd, -sd], [sd, cd]])
        u_stow = R_rot @ u_case
        Cv = 0.5 * C * u_stow
        mC = float((J_stow[0] - P[0]) * Cv[1] - (J_stow[1] - P[1]) * Cv[0])
        rg_dir = (G_stow - P) / Rg
        h_perp = np.array([-rg_dir[1], rg_dir[0]])
        H = -math.copysign(0.5 * hand, mC) * h_perp
        # Moment check about pivot P
        m_net = mC + float((G_stow[0] - P[0]) * H[1] - (G_stow[1] - P[1]) * H[0])
        assert abs(m_net) < 1.0, f"PlateArm moment imbalance {m_net}"
        return Cv, H

    def _run(name, step_path, y_sign, r_grip, case_loads, converge=True):
        Cv, H = _stow_vecs(case_loads)
        pivot_bore = fe.cyl([-229.887, 0, 6.0], [0, 1, 0], 1.525, tol=0.08)
        crank_bore = fe.cyl([-144.133, 0, -4.549], [0, 1, 0], 1.50, tol=0.08)
        grip_h1 = fe.cyl([-8.71, 0, -6.79], [0, 1, 0], r_grip, tol=0.12)
        grip_h2 = fe.cyl([-14.88, 0, -6.81], [0, 1, 0], r_grip, tol=0.12)
        grip_inner = {"plane": ["y", y_sign * 4.5], "box": [[-28.0, y_sign * 4.5 - 0.1, -12.0], [-3.0, y_sign * 4.5 + 0.1, 0.0]], "tol": 0.08}

        case = dict(
            name=name,
            geometry=step_path if isinstance(step_path, dict) else {"step": step_path},
            material="6061-T6",
            allowable=276.0,
            h=4.0,
            curvature=8,
            h_peak=0.25,
            converge=converge,
            second_order_linear=True,
            refine=[
                dict(at=[-133.5, y_sign * 10.5, -3.5], r=10.0, h=0.8),
                dict(at=[-144.133, y_sign * 11.0, -4.549], r=4.5, h=0.45),
                dict(at=[-229.887, y_sign * 14.75, 6.0], r=4.5, h=0.45),
            ],
            fix=[
                fe.fix(pivot_bore, "xyz"),
                fe.fix(grip_inner, "y"),
            ],
            loads=[
                fe.bearing(crank_bore, [float(Cv[0]), 0.0, float(Cv[1])]),
                fe.force(grip_h1, [0.5 * float(H[0]), 0.0, 0.5 * float(H[1])]),
                fe.force(grip_h2, [0.5 * float(H[0]), 0.0, 0.5 * float(H[1])]),
            ],
        )
        r = _solve(case)
        eq_pct, eq_res = _check_eq(r)
        assert eq_pct < 1.0, f"{name} eq error {eq_pct}% >= 1%"
        f = r.fields()
        X, vm = f["nodes"], f["vm"]
        arm_bend_m = (X[:, 0] >= -140.0) & (X[:, 0] <= -30.0)
        inboard_m = (X[:, 0] >= -220.0) & (X[:, 0] <= -150.0)
        crank_m = np.hypot(X[:, 0] - (-144.133), X[:, 2] - (-4.549)) <= 2.3
        piv_m = np.hypot(X[:, 0] - (-229.887), X[:, 2] - 6.0) <= 2.3
        info = _base_summary(r, eq_pct, eq_res)
        info["spots"] = {
            "arm_outboard_bending": _spot_max(X, vm, arm_bend_m),
            "arm_inboard_axial": _spot_max(X, vm, inboard_m),
            "crank_bore": _spot_max(X, vm, crank_m),
            "pivot_bore": _spot_max(X, vm, piv_m),
        }
        del f, X, vm
        gc.collect()
        return info

    hp = loads["hand_peak_E40"]
    rs = loads["rear_stop_E40"]
    if glb_only:
        # Field-only twin of platearm_hand_peak_e40 on the twin part (closed in px2_2026-12-04, same stowed pose)
        res["solves"]["platearm_glb_hand_peak_e40"] = _run(
            "platearm_glb_hand_peak_e40", {"part": "PlateArm#1"}, 1.0, 1.25, hp, True)
        _save_results(res)
        return
    res["solves"]["platearm_hand_peak_e40"] = _run("platearm_hand_peak_e40", "docs/fe/inputs/PlateArm.step", 1.0, 1.25, hp, True)
    res["solves"]["platearm_m_hand_peak_e40"] = _run("platearm_m_hand_peak_e40", "docs/fe/inputs/PlateArm_M.step", -1.0, 1.55, hp, True)
    res["solves"]["platearm_rear_stop_e40"] = _run("platearm_rear_stop_e40", "docs/fe/inputs/PlateArm.step", 1.0, 1.25, rs, True)

    m_l = part_mesh("PlateArm#1", merged=False)
    m_r = part_mesh("PlateArm_ M#1", merged=False)
    l_pk = res["solves"]["platearm_hand_peak_e40"]["spots"]["arm_outboard_bending"]["vm_MPa"]
    r_pk = res["solves"]["platearm_m_hand_peak_e40"]["spots"]["arm_outboard_bending"]["vm_MPa"]
    res["mirror_checks"]["platearm"] = {
        "strategy": "separate_solves_left_and_right",
        "left_vol_mm3": round(float(m_l.volume), 3),
        "right_vol_mm3": round(float(m_r.volume), 3),
        "asymmetry_note": "Left M2.5 tapped vs Right clearance/countersink near grip + crank boss",
        "left_arm_bending_vm_MPa": l_pk,
        "right_arm_bending_vm_MPa": r_pk,
        "diff_pct": round(100.0 * (r_pk - l_pk) / l_pk, 2),
    }
    _save_results(res)


# ------------------------------------------------------------------------------------------------
# 5. PlateMidarmV2#1 & PlateMidarmV2_M#1
# ------------------------------------------------------------------------------------------------
def solve_midarm(loads: dict, res: dict) -> None:
    rs = loads["rear_stop_E40"]
    C_half = 0.5 * float(rs["C_N"])  # 322.10 N per plate (TENSION along pin line)
    J = np.array([-144.1332, -4.5493], float)
    R_pt = np.array([-19.1777, 6.0], float)
    u = (R_pt - J) / np.linalg.norm(R_pt - J)

    def _run(name, step_path, y_sign, reversed_bc=False, converge=True):
        rear_bore = fe.cyl([-19.178, 0, 6.0], [0, 1, 0], 2.55, tol=0.08)
        crank_bore = fe.cyl([-144.133, 0, -4.549], [0, 1, 0], 1.55, tol=0.08)
        y0_face = fe.plane("y", 0.0, tol=0.02)

        if not reversed_bc:
            fixes = [fe.fix(crank_bore, "xz"), fe.fix(y0_face, "y")]
            load = fe.bearing(rear_bore, [C_half * float(u[0]), 0.0, C_half * float(u[1])])
        else:
            fixes = [fe.fix(rear_bore, "xz"), fe.fix(y0_face, "y")]
            load = fe.bearing(crank_bore, [-C_half * float(u[0]), 0.0, -C_half * float(u[1])])

        # Worst curved shank station: 110.85 mm from crank pin along u
        shank_pt = J + 110.85 * u
        case = dict(
            name=name,
            geometry={"step": step_path},
            material="7075-T6",
            allowable=503.0,
            h=2.5,
            h_peak=0.25,
            converge=converge,
            second_order_linear=True,
            refine=[
                dict(at=[-19.178, y_sign * 1.25, 6.0], r=6.5, h=0.35),
                dict(at=[-144.133, y_sign * 3.2, -4.549], r=5.5, h=0.35),
                dict(at=[float(shank_pt[0]), y_sign * 3.2, float(shank_pt[1])], r=10.0, h=0.55),
            ],
            fix=fixes,
            loads=[load],
        )
        r = _solve(case)
        eq_pct, eq_res = _check_eq(r)
        assert eq_pct < 1.0, f"{name} eq error {eq_pct}% >= 1%"
        f = r.fields()
        X, vm = f["nodes"], f["vm"]
        d_rear = np.hypot(X[:, 0] - (-19.178), X[:, 2] - 6.0)
        d_crank = np.hypot(X[:, 0] - (-144.133), X[:, 2] - (-4.549))
        shank_m = (d_rear > 5.0) & (d_crank > 4.0)
        rear_eye_m = d_rear <= 5.0
        crank_eye_m = d_crank <= 4.0
        info = _base_summary(r, eq_pct, eq_res)
        info["spots"] = {
            "midarm_shank": _spot_max(X, vm, shank_m),
            "rear_eye": _spot_max(X, vm, rear_eye_m),
            "crank_eye": _spot_max(X, vm, crank_eye_m),
        }
        del f, X, vm
        gc.collect()
        return info

    res["solves"]["midarm_v2_rear_stop_e40"] = _run("midarm_v2_rear_stop_e40", "docs/fe/inputs/PlateMidarmV2.step", 1.0, False, True)
    res["solves"]["midarm_v2_m_rear_stop_e40"] = _run("midarm_v2_m_rear_stop_e40", "docs/fe/inputs/PlateMidarmV2_M.step", -1.0, False, True)
    res["solves"]["midarm_v2_sens_crank_loaded"] = _run("midarm_v2_sens_crank_loaded", "docs/fe/inputs/PlateMidarmV2.step", 1.0, True, False)

    m_l = part_mesh("PlateMidarmV2#1", merged=False)
    m_r = part_mesh("PlateMidarmV2_M#1", merged=False)
    l_sh = res["solves"]["midarm_v2_rear_stop_e40"]["spots"]["midarm_shank"]["vm_MPa"]
    r_sh = res["solves"]["midarm_v2_m_rear_stop_e40"]["spots"]["midarm_shank"]["vm_MPa"]
    res["mirror_checks"]["plate_midarm_v2"] = {
        "strategy": "separate_solves_left_and_right",
        "left_step_vol_mm3": META["step_1205"]["midarm_L"]["vol_mm3"],
        "right_step_vol_mm3": META["step_1205"]["midarm_R"]["vol_mm3"],
        "left_glb_vol_mm3": round(float(m_l.volume), 3),
        "right_glb_vol_mm3": round(float(m_r.volume), 3),
        "asymmetry_note": "194 mm3 step asymmetry in PlateMidarmV2 vs PlateMidarmV2_M",
        "left_shank_vm_MPa": l_sh,
        "right_shank_vm_MPa": r_sh,
        "diff_pct": round(100.0 * (r_sh - l_sh) / l_sh, 2),
    }
    _save_results(res)


def main():
    which = sys.argv[1] if len(sys.argv) > 1 else "all"
    loads = get_governing_loads()
    res = _load_results()
    res["loads"] = loads
    _save_results(res)

    runners = {
        "outplate": lambda: solve_outplate(loads, res),
        "outplate_glb": lambda: solve_outplate(loads, res, glb_only=True),
        "plateslider": lambda: solve_plateslider(loads, res),
        "carw": lambda: solve_carw(res),
        "plateslider_carw": lambda: solve_plateslider_carw(loads, res),
        "spacer": lambda: solve_spacer(loads, res),
        "spacer_carw": lambda: solve_spacer_carw(loads, res),
        "platearm": lambda: solve_platearm(loads, res),
        "platearm_glb": lambda: solve_platearm(loads, res, glb_only=True),
        "midarm": lambda: solve_midarm(loads, res),
    }
    order = ["outplate", "plateslider", "spacer", "platearm", "midarm", "carw"] if which == "all" else [which]
    for k in order:
        print(f"=== Running {k} ===", flush=True)
        runners[k]()
    print("=== Done ===", flush=True)


if __name__ == "__main__":
    main()
