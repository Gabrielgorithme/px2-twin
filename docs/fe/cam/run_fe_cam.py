"""FE-CAM study runner: CalculiX C3D10 FE on LeftCam.step (real radii) in frame B.

Runs on Winder via tools/fe (CalculiX 2.22 PARDISO, straight-edged C3D10 to avoid gmsh ScaledJac failure
on complex STEP tangent fillets) and saves all structured results to docs/fe/cam/results.json.
"""

from __future__ import annotations

import argparse
import json
import math
import sys
import time
from pathlib import Path

import numpy as np

REPO = Path(__file__).resolve().parents[3]
if str(REPO) not in sys.path:
    sys.path.insert(0, str(REPO))

from tools import fe  # noqa: E402
from docs.fe.cam.cam_geom import (  # noqa: E402
    AXLE_B,
    B_to_part,
    H1_C_PART,
    H1_HOLE_R,
    POST_C_PART,
    check_geometry_and_mirror,
    part_to_B,
)
from docs.fe.cam.cam_loads import (  # noqa: E402
    H1_C_B,
    POST_C_B,
    Z_B0,
    build_fix_list,
    build_loads_list,
    get_load_cases,
)

OUT_DIR = Path(__file__).resolve().parent
RESULTS_PATH = OUT_DIR / "results.json"

# R0.2 root centres on the loaded sides (part frame)
POST_ROOT_PROBE_PART = [11.18, 4.66, 0.315]
H1_ROOT_PROBE_PART = [-9.10, 13.28, -0.02]
SHARP_CORNER_PART = [-3.085, 11.020, 0.000]

# 7075-T6 piecewise linear plasticity (assumed: Sy 503 MPa, UTS ~572 MPa at 8% plastic strain)
PLASTIC_7075 = {
    "name": "7075-T6-plastic",
    "E": 71700.0,
    "nu": 0.33,
    "Sy": 503.0,
    "plastic": [[503.0, 0.0], [540.0, 0.02], [572.0, 0.08]],
}


def base_fields_and_refine(
    h_root_post: float = 0.05,
    h_root_h1: float = 0.05,
    post_pt_part: list[float] | None = None,
    h1_pt_part: list[float] | None = None,
    corner_h: float | None = None,
    post_r: float = 4.0,
    h1_r: float = 8.0,
    f_post_h: float = 0.80,
    f_h1_h: float = 0.85,
) -> tuple[list[str], list[dict]]:
    """Build tight gmsh size fields keeping total nodes ~80k-95k (< 2.5 GB PARDISO RAM)."""
    p1 = part_to_B(post_pt_part or POST_ROOT_PROBE_PART).tolist()
    p2 = part_to_B(h1_pt_part or H1_ROOT_PROBE_PART).tolist()
    f_post = f"{f_post_h:.2f} + 0.5*Max(0, Sqrt((x-({POST_C_B[0]}))^2+(y-({POST_C_B[1]}))^2+(z-({Z_B0 + 1.5}))^2)-{post_r + 0.2:.2f})"
    f_h1 = f"{f_h1_h:.2f} + 0.5*Max(0, Sqrt((x-({H1_C_B[0]}))^2+(y-({H1_C_B[1]}))^2+(z-({Z_B0 - 1.5}))^2)-{h1_r + 0.2:.2f})"
    f_r1 = f"{h_root_post} + 0.8*Max(0, Sqrt((x-({p1[0]}))^2+(y-({p1[1]}))^2+(z-({p1[2]}))^2)-0.35)"
    f_r2 = f"{h_root_h1} + 0.8*Max(0, Sqrt((x-({p2[0]}))^2+(y-({p2[1]}))^2+(z-({p2[2]}))^2)-0.50)"
    fields = [f_post, f_h1, f_r1, f_r2]
    refine = [
        {"at": p1, "r": 0.25, "h": h_root_post},
        {"at": p2, "r": 0.35, "h": h_root_h1},
    ]
    if corner_h is not None:
        pc = part_to_B(SHARP_CORNER_PART).tolist()
        fields.append(f"{corner_h} + 0.7*Max(0, Sqrt((x-({pc[0]}))^2+(y-({pc[1]}))^2+(z-({pc[2]}))^2)-0.4)")
        refine.append({"at": pc, "r": 0.35, "h": corner_h})
    return fields, refine


def root_peak_in(which: str = "both", post_pt_part: list[float] | None = None, h1_pt_part: list[float] | None = None) -> list[dict] | dict:
    p1 = part_to_B(post_pt_part or POST_ROOT_PROBE_PART).tolist()
    p2 = part_to_B(h1_pt_part or H1_ROOT_PROBE_PART).tolist()
    if which == "post":
        return fe.ball(p1, 1.5)
    if which == "h1":
        return fe.ball(p2, 1.5)
    return [fe.ball(p1, 1.5), fe.ball(p2, 1.5)]


def _tight_groove_loads(lc: dict, post_r: float = 4.0, h1_r: float = 8.0) -> tuple[list[dict], np.ndarray]:
    """Build loads with tighter z-bounds on bearing selectors ([0.64, 3.56] / [-3.56, -0.64]) for modified fix meshes."""
    from docs.fe.cam.cam_loads import (
        U_P_POST_B,
        U_S_POST_B,
        Z_AXIS_B,
        primary_wrapped_loads,
        r11_wrapped_loads,
    )
    from docs.fe.cam.cam_geom import vec_part_to_B

    Tp = float(lc["Tp_N"])
    Ts = float(lc["Ts_N"])
    u_p_free_B = vec_part_to_B(lc["u_p_part"])
    u_p_free_B /= np.linalg.norm(u_p_free_B)
    u_s_free_B = vec_part_to_B(lc["u_s_part"])
    u_s_free_B /= np.linalg.norm(u_s_free_B)
    target_F_B = Tp * u_p_free_B + Ts * u_s_free_B
    z_axis = Z_AXIS_B.tolist()
    post_sel = fe.cyl(POST_C_B.tolist(), z_axis, float(post_r) - 0.78, tol=0.76, box=[[-200.0, -200.0, Z_B0 + 0.64], [200.0, 200.0, Z_B0 + 3.56]])
    h1_sel = fe.cyl(H1_C_B.tolist(), z_axis, float(h1_r) - 0.78, tol=0.76, box=[[-200.0, -200.0, Z_B0 - 3.56], [200.0, 200.0, Z_B0 - 0.64]])
    loads = [
        fe.bearing(post_sel, (Tp * U_P_POST_B).tolist()),
        *primary_wrapped_loads(Tp, lc["t_p_part"], lc["u_p_part"]),
        fe.bearing(h1_sel, (Ts * U_S_POST_B).tolist()),
        *r11_wrapped_loads(Ts, lc["a_s_deg"]),
    ]
    return loads, target_F_B


def make_case(
    name: str,
    lc: dict,
    *,
    load_mode: str = "full_wrapped",
    fix_mode: str = "pin_midz",
    material: str | dict = "7075-T6",
    converge: bool = True,
    h_peak: float | None = 0.035,
    h_root_post: float = 0.05,
    h_root_h1: float = 0.05,
    post_pt_part: list[float] | None = None,
    h1_pt_part: list[float] | None = None,
    corner_h: float | None = None,
    peak_in: dict | list | None = None,
    first_inc: float = 0.25,
    geom_py: str = "docs.fe.cam.cam_geom:build_leftcam_B",
    geom_args: dict | None = None,
    tight_groove: bool = False,
    post_r: float = 4.0,
    h1_r: float = 8.0,
    f_post_h: float = 0.80,
    f_h1_h: float = 0.85,
    mesh_threads: int | None = None,
) -> tuple[dict, np.ndarray]:
    if tight_groove:
        loads, target_F = _tight_groove_loads(lc, post_r=post_r, h1_r=h1_r)
    else:
        loads, target_F = build_loads_list(lc, mode=load_mode)
    fields, refine = base_fields_and_refine(
        h_root_post=h_root_post,
        h_root_h1=h_root_h1,
        post_pt_part=post_pt_part,
        h1_pt_part=h1_pt_part,
        corner_h=corner_h,
        post_r=post_r,
        h1_r=h1_r,
        f_post_h=f_post_h,
        f_h1_h=f_h1_h,
    )
    geom = {"py": geom_py}
    if geom_args:
        geom["args"] = geom_args
    case = dict(
        name=name,
        geometry=geom,
        material=material,
        h=2.4,
        h_peak=h_peak,
        curvature=0,
        second_order_linear=1,
        high_order_optimize=0,
        refine=refine,
        fields=fields,
        fix=build_fix_list(mode=fix_mode),
        loads=loads,
        peak_in=peak_in,
        converge=converge,
        tol_pct=5.0,
        first_inc=first_inc,
    )
    if mesh_threads is not None:
        case["mesh_threads"] = int(mesh_threads)
    return case, target_F


def _get_peeq(r: fe.Result, fld: dict) -> np.ndarray | None:
    if "peeq" in fld:
        return fld["peeq"]
    if not r.get("linear", True):
        from tools.fe import ccx
        frd_path = Path(r["dir"]) / f"{r['name']}.frd"
        if frd_path.exists():
            frd = ccx.read_frd(frd_path, len(fld["nodes"]))
            arr = frd.get("PEEQ") if "PEEQ" in frd else frd.get("PE")
            if arr is not None:
                return arr[:, 0]
    return None


def extract_spots(r: fe.Result, post_r_pad: float = 0.0, h1_r_pad: float = 0.0, post_r: float = 4.0, h1_r: float = 8.0) -> dict:
    """Extract all 10 comparison spots + sharp-corner check + principal stresses from a solved Result."""
    fld = r.fields()
    X = B_to_part(fld["nodes"])
    vm = fld["vm"]
    S = fld["stress"]
    peeq = _get_peeq(r, fld)

    d_post = np.hypot(X[:, 0] - POST_C_PART[0], X[:, 1] - POST_C_PART[1])
    d_h1 = np.hypot(X[:, 0] - H1_C_PART[0], X[:, 1] - H1_C_PART[1])
    d_ax = np.hypot(X[:, 0], X[:, 1])
    z = X[:, 2]

    rel_b = fld["nodes"][:, :2] - AXLE_B[:2]
    rb = np.maximum(np.hypot(rel_b[:, 0], rel_b[:, 1]), 1e-9)
    erx, ery = rel_b[:, 0] / rb, rel_b[:, 1] / rb
    s_rr = S[:, 0] * erx**2 + S[:, 1] * ery**2 + 2.0 * S[:, 3] * erx * ery

    mats = np.zeros((len(S), 3, 3), dtype=float)
    mats[:, 0, 0], mats[:, 1, 1], mats[:, 2, 2] = S[:, 0], S[:, 1], S[:, 2]
    mats[:, 0, 1] = mats[:, 1, 0] = S[:, 3]
    mats[:, 1, 2] = mats[:, 2, 1] = S[:, 4]
    mats[:, 0, 2] = mats[:, 2, 0] = S[:, 5]
    evals = np.linalg.eigvalsh(mats)
    tau_max = 0.5 * (evals[:, 2] - evals[:, 0])

    d_sc = np.hypot(X[:, 0] - SHARP_CORNER_PART[0], X[:, 1] - SHARP_CORNER_PART[1])
    masks = {
        "cam_post_root": (d_post < post_r + 0.65 + post_r_pad) & (z >= 0.28) & (z <= 0.62),
        "cam_post_groove": (d_post < post_r + 0.02) & (z > 0.62) & (z < 3.58),
        "cam_post_lug": (z < 0.28) & (d_ax > 5.3) & (X[:, 0] > 4.0) & (X[:, 1] > -2.0),
        "cam_h1_boss_root": (d_h1 < h1_r + 0.65 + h1_r_pad) & (z >= -0.60) & (z <= -0.005),
        "cam_h1_groove": (d_h1 < h1_r + 0.02) & (z < -0.62) & (z > -3.58),
        "cam_h1_hole_wall": (d_h1 < H1_HOLE_R + 0.15) & (z >= -4.2) & (z <= 4.2),
        "cam_h1_lobe": (z >= 0.005) & (d_h1 < h1_r + 2.5 + h1_r_pad) & (d_h1 > h1_r + 0.15) & (d_sc > 0.8),
        "cam_bore_sleeve_bearing_vm": (d_ax < 5.05) & (z >= -4.2) & (z <= 4.2),
        "cam_bore_shear_out": (d_ax >= 5.0) & (d_ax <= 9.6) & (z <= -0.6) & (X[:, 1] < 0),
        "cam_bore_hub_groove_wall": (d_ax >= 5.0) & (d_ax <= 6.2) & (z >= 0.6) & (z <= 3.6),
    }

    spots = {}
    for k, m in masks.items():
        idx = np.nonzero(m)[0]
        if k == "cam_bore_shear_out":
            j = int(idx[np.argmax(tau_max[idx])])
            val = float(tau_max[j])
        else:
            j = int(idx[np.argmax(vm[idx])])
            val = float(vm[j])
        entry = {
            "stress_MPa": round(val, 2),
            "vm_MPa": round(float(vm[j]), 2),
            "tau_max_MPa": round(float(tau_max[j]), 2),
            "at_part_mm": [round(float(v), 3) for v in X[j]],
            "at_B_mm": [round(float(v), 3) for v in fld["nodes"][j]],
        }
        if peeq is not None:
            entry["peeq"] = round(float(peeq[j]), 6)
        spots[k] = entry

    idx_b = np.nonzero(masks["cam_bore_sleeve_bearing_vm"])[0]
    jb = int(idx_b[np.argmax(-s_rr[idx_b])])
    spots["cam_bore_sleeve_bearing_rr"] = {
        "stress_MPa": round(float(-s_rr[jb]), 2),
        "vm_MPa": round(float(vm[jb]), 2),
        "at_part_mm": [round(float(v), 3) for v in X[jb]],
        "at_B_mm": [round(float(v), 3) for v in fld["nodes"][jb]],
    }

    sc_mask = np.hypot(X[:, 0] - SHARP_CORNER_PART[0], X[:, 1] - SHARP_CORNER_PART[1]) < 0.8
    if sc_mask.any():
        idx_sc = np.nonzero(sc_mask)[0]
        jsc = int(idx_sc[np.argmax(vm[idx_sc])])
        spots["sharp_corner_z0_step"] = {
            "vm_MPa": round(float(vm[jsc]), 2),
            "at_part_mm": [round(float(v), 3) for v in X[jsc]],
            "at_B_mm": [round(float(v), 3) for v in fld["nodes"][jsc]],
        }
    return spots


def check_equilibrium(r: fe.Result, target_F: np.ndarray) -> dict:
    app = np.array(r["applied"], float)
    reac = np.array(r["reactions"]["FIX0"], float)
    net = app + reac
    mag = float(np.linalg.norm(target_F))
    return {
        "target_F_B_N": [round(float(v), 2) for v in target_F],
        "applied_B_N": [round(float(v), 2) for v in app],
        "reaction_FIX0_B_N": [round(float(v), 2) for v in reac],
        "applied_vs_target_err_pct": round(100.0 * float(np.linalg.norm(app - target_F)) / mag, 3),
        "equilibrium_err_pct": round(100.0 * float(np.linalg.norm(net)) / mag, 3),
    }


def load_effort_rows() -> dict[str, dict]:
    data = json.loads((REPO / "px2_twin" / "effort" / "rows.json").read_text(encoding="utf-8"))
    return {row["id"]: row for row in data["rows"] if row.get("active")}


def compare_against_rows(spots: dict, lc: dict, effort_rows: dict[str, dict]) -> list[dict]:
    """Compare all 10 FE spots against px2_twin/effort/rows.json."""
    mapping = [
        ("cam_post_root", "cam_post_root", "Tp_N", 503.0),
        ("cam_post_groove", "cam_post_groove", "Tp_N", 503.0),
        ("cam_post_lug", "cam_post_lug", "Tp_N", 503.0),
        ("cam_h1_boss_root", "cam_h1_boss_root", "Ts_N", 503.0),
        ("cam_h1_groove", "cam_h1_groove", "Ts_N", 503.0),
        ("cam_h1_hole_wall", "cam_h1_hole_wall", "Ts_N", 503.0),
        ("cam_h1_lobe", "cam_h1_lobe", "Ts_N", 503.0),
        ("cam_bore_sleeve_bearing (|s_rr|)", "cam_bore_sleeve_bearing_rr", "axle_N", 503.0),
        ("cam_bore_sleeve_bearing (vM)", "cam_bore_sleeve_bearing_vm", "axle_N", 503.0),
        ("cam_bore_shear_out", "cam_bore_shear_out", "axle_N", 290.231),
        ("cam_bore_hub_groove_wall", "cam_bore_hub_groove_wall", "axle_N", 503.0),
    ]
    out = []
    for label, spot_key, load_key, allow in mapping:
        row_id = "cam_bore_sleeve_bearing" if spot_key.startswith("cam_bore_sleeve_bearing") else spot_key
        er = effort_rows[row_id]
        ld_val = float(lc["axle_sim_N"] if load_key == "axle_N" else lc[load_key])
        in_house = float(er["k"]) * ld_val
        fe_val = float(spots[spot_key]["stress_MPa"])
        ratio = fe_val / in_house if in_house > 0 else float("nan")
        margin_fe = allow / fe_val if fe_val > 0 else float("inf")
        margin_ih = allow / in_house if in_house > 0 else float("inf")
        out.append({
            "spot": label,
            "row_id": row_id,
            "load_channel": load_key,
            "load_N": round(ld_val, 2),
            "fe_MPa": round(fe_val, 2),
            "in_house_MPa": round(in_house, 2),
            "ratio": round(ratio, 3),
            "gap_pct": round(100.0 * (ratio - 1.0), 1),
            "over_15pct_gap": bool(abs(ratio - 1.0) > 0.15),
            "allowable_MPa": round(allow, 2),
            "margin_fe": round(margin_fe, 3),
            "margin_in_house": round(margin_ih, 3),
            "at_part_mm": spots[spot_key]["at_part_mm"],
        })
    return out


def solve_and_pack(name: str, lc: dict, *, material="7075-T6", converge: bool = True, h_peak: float | None = 0.035,
                   peak_which: str = "both", first_inc: float = 0.25, geom_py: str = "docs.fe.cam.cam_geom:build_leftcam_B",
                   geom_args: dict | None = None, post_pt_part: list[float] | None = None, h1_pt_part: list[float] | None = None,
                   tight_groove: bool = False, h_root_post: float = 0.05, h_root_h1: float = 0.05,
                   f_post_h: float = 0.80, f_h1_h: float = 0.85, mesh_threads: int | None = None) -> tuple[fe.Result, dict]:
    ga = geom_args or {}
    post_r = float(ga.get("post_new_r") or 4.0)
    h1_r = float(ga.get("h1_new_r") or 8.0)
    post_r_pad = float(ga.get("post_extra_r") or 0.0) + float(ga.get("post_root_r") or 0.0) + float(ga.get("post_cone_dr") or 0.0)
    h1_r_pad = (
        float(ga.get("h1_collar_r") or 0.0)
        + float(ga.get("h1_root_r") or 0.0)
        + float(ga.get("h1_cone_dr") or 0.0)
        + float(ga.get("h1_web_shift") or 0.0)
        + float(ga.get("h1_web_rho") or 0.0)
    )
    c, tf = make_case(
        name,
        lc,
        material=material,
        converge=converge,
        h_peak=h_peak,
        h_root_post=h_root_post,
        h_root_h1=h_root_h1,
        post_pt_part=post_pt_part,
        h1_pt_part=h1_pt_part,
        peak_in=root_peak_in(peak_which, post_pt_part=post_pt_part, h1_pt_part=h1_pt_part),
        first_inc=first_inc,
        geom_py=geom_py,
        geom_args=geom_args,
        tight_groove=tight_groove,
        post_r=post_r,
        h1_r=h1_r,
        f_post_h=f_post_h,
        f_h1_h=f_h1_h,
        mesh_threads=mesh_threads,
    )
    r = fe.solve(c, where="winder", timeout_s=1800)
    eq = check_equilibrium(r, tf)
    sp = extract_spots(r, post_r_pad=post_r_pad, h1_r_pad=h1_r_pad, post_r=post_r, h1_r=h1_r)
    fld = r.fields()
    info = {
        "fe_key": r["key"],
        "name": name,
        "load_case": lc,
        "n_nodes": r["n_nodes"],
        "n_elements": r["n_elements"],
        "h_at_peak": round(float(r["h_at_peak"]), 4),
        "peak_vm_MPa": round(float(r["peak_vm"]), 2),
        "peak_at_B_mm": [round(float(v), 3) for v in r["peak_at"]],
        "peak_at_part_mm": [round(float(v), 3) for v in B_to_part(r["peak_at"])],
        "allowable_MPa": r["allowable"],
        "u": round(float(r["u"]), 4) if r["u"] is not None else None,
        "margin": round(1.0 / float(r["u"]), 4) if r["u"] else None,
        "converged": r["converged"],
        "change_pct": round(float(r["change_pct"]), 3) if r["change_pct"] is not None else None,
        "convergence": r["convergence"],
        "peaks_by_pass": r["peaks_by_pass"],
        "max_disp_mm": round(float(r["max_disp"]), 4),
        "linear": r["linear"],
        "solve_s": round(float(r["solve_s"]), 1),
        "mem_GB": round(float(r["mem_GB"]), 2),
        "equilibrium": eq,
        "spots": sp,
        "label": "simulated",
    }
    peeq = _get_peeq(r, fld)
    if peeq is not None:
        info["max_peeq"] = round(float(np.nanmax(peeq)), 6)
        info["n_yielded_nodes"] = int((peeq > 1e-5).sum())
    return r, info


def run_probe(lcs: dict) -> dict:
    lc_154 = lcs["shot_154gr_E35_p2_sized"]
    sens = {}
    for mode in ("full_wrapped", "post_only"):
        fix_m = "pin_midz" if mode == "full_wrapped" else "clamped_bore"
        c, tf = make_case(f"cam_154_sens_{mode}", lc_154, load_mode=mode, fix_mode=fix_m, converge=False)
        r = fe.solve(c, where="winder", timeout_s=1800)
        sens[mode] = {
            "fe_key": r["key"],
            "mem_GB": round(float(r["mem_GB"]), 2),
            "equilibrium": check_equilibrium(r, tf),
            "spots": extract_spots(r),
        }

    lc_lat = lcs["latched_E35_p2_sized"]
    sc_vals = []
    for tag, ch in [("coarse", 0.50), ("mid", 0.25), ("fine", 0.125)]:
        c, tf = make_case(f"cam_sharp_{tag}", lc_lat, corner_h=ch, converge=False)
        r = fe.solve(c, where="winder", timeout_s=1800)
        sp = extract_spots(r)
        sc_vals.append({
            "pass": tag,
            "h_mm": ch,
            "n_nodes": r["n_nodes"],
            "vm_MPa": sp["sharp_corner_z0_step"]["vm_MPa"],
            "at_B_mm": sp["sharp_corner_z0_step"]["at_B_mm"],
            "at_part_mm": sp["sharp_corner_z0_step"]["at_part_mm"],
            "mem_GB": round(float(r["mem_GB"]), 2),
            "fe_key": r["key"],
        })
    return {"sensitivity_154gr": sens, "sharp_corner_divergence": sc_vals}


def run_probe_cached(lcs: dict) -> dict:
    """Load the already-completed (< 2 GB) sensitivity and sharp-corner 3-density probe solves from fe_cache."""
    sens_keys = {
        "full_wrapped": ("73d5138910a9a30e", lcs["shot_154gr_E35_p2_sized"], "full_wrapped"),
        "post_only": ("64ec7fd4d069a349", lcs["shot_154gr_E35_p2_sized"], "post_only"),
    }
    sens = {}
    for mode, (k, lc, lm) in sens_keys.items():
        r = fe.load(k)
        _, tf = build_loads_list(lc, mode=lm)
        sens[mode] = {
            "fe_key": r["key"],
            "n_nodes": r["n_nodes"],
            "mem_GB": round(float(r["mem_GB"]), 2),
            "equilibrium": check_equilibrium(r, tf),
            "spots": extract_spots(r),
        }
    sharp_keys = [
        ("coarse", 0.50, "e6f417bee239da7f"),
        ("mid", 0.25, "d5753f3a3b6a253e"),
        ("fine", 0.125, "1bf75a9955f0aac3"),
    ]
    _, tf_lat = build_loads_list(lcs["latched_E35_p2_sized"], mode="full_wrapped")
    sc_vals = []
    for tag, ch, k in sharp_keys:
        r = fe.load(k)
        sp = extract_spots(r)
        sc_vals.append({
            "pass": tag,
            "h_mm": ch,
            "n_nodes": r["n_nodes"],
            "vm_MPa": sp["sharp_corner_z0_step"]["vm_MPa"],
            "at_B_mm": sp["sharp_corner_z0_step"]["at_B_mm"],
            "at_part_mm": sp["sharp_corner_z0_step"]["at_part_mm"],
            "mem_GB": round(float(r["mem_GB"]), 2),
            "equilibrium": check_equilibrium(r, tf_lat),
            "fe_key": r["key"],
        })
    return {"sensitivity_154gr": sens, "sharp_corner_divergence": sc_vals}


def scale_linear_case(base_info: dict, new_name: str, new_lc: dict, factor: float) -> dict:
    """Scale a converged linear elastic solve result by a uniform load factor (e.g. E40/E35 = 40/35)."""
    out = json.loads(json.dumps(base_info))
    out["name"] = new_name
    out["load_case"] = new_lc
    out["derived_linear_from"] = base_info["name"]
    out["scale_factor"] = round(float(factor), 6)
    out["peak_vm_MPa"] = round(float(base_info["peak_vm_MPa"]) * factor, 2)
    out["u"] = round(float(base_info["u"]) * factor, 4) if base_info["u"] is not None else None
    out["margin"] = round(1.0 / out["u"], 4) if out["u"] else None
    out["max_disp_mm"] = round(float(base_info["max_disp_mm"]) * factor, 4)
    for pbp in out.get("peaks_by_pass") or []:
        pbp["vm"] = round(float(pbp["vm"]) * factor, 3)
    for sk, sv in out["spots"].items():
        for fld_k in ("stress_MPa", "vm_MPa", "tau_max_MPa"):
            if fld_k in sv:
                sv[fld_k] = round(float(sv[fld_k]) * factor, 2)
    eq = out["equilibrium"]
    for ek in ("target_F_B_N", "applied_B_N", "reaction_FIX0_B_N"):
        eq[ek] = [round(float(v) * factor, 2) for v in eq[ek]]
    return out


def compute_p2_pick_bridge(cases_out: dict, lcs: dict) -> dict:
    """Bridge p2_sized FE results to BAL-04 p2_pick loads (latched E35 Tp 179.8/Ts 501.5, 154 gr E35 Tp 679/Ts 1311)."""
    lat = cases_out["latched_E35_p2_sized"]
    lat_lc = lcs["latched_E35_p2_sized"]
    s154 = cases_out["shot_154gr_E35_p2_sized"]
    s154_lc = lcs["shot_154gr_E35_p2_sized"]
    s154_post = cases_out["shot_154gr_E35_post_root_conv"]
    return {
        "note": "Linear scaling of converged FE sensitivities to BAL-04 / STR-03 p2_pick loads (assumed).",
        "latched_E35_p2_pick_BAL04": {
            "Tp_N": 179.8,
            "Ts_N": 501.5,
            "axle_N": 680.0,
            "post_root_MPa": round(lat["spots"]["cam_post_root"]["stress_MPa"] * 179.8 / lat_lc["Tp_N"], 2),
            "h1_boss_root_MPa": round(lat["spots"]["cam_h1_boss_root"]["stress_MPa"] * 501.5 / lat_lc["Ts_N"], 2),
        },
        "latched_E40_STR03_full_draw_and_rear_stop": {
            "Ts_full_draw_N": 501.0,
            "Ts_rear_stop_N": 640.0,
            "h1_boss_root_full_draw_MPa": round(lat["spots"]["cam_h1_boss_root"]["stress_MPa"] * 501.0 / lat_lc["Ts_N"], 2),
            "h1_boss_root_rear_stop_MPa": round(lat["spots"]["cam_h1_boss_root"]["stress_MPa"] * 640.0 / lat_lc["Ts_N"], 2),
        },
        "shot_154gr_E35_p2_pick_BAL04": {
            "Tp_N": 679.0,
            "Ts_N": 1311.0,
            "axle_N": 1702.0,
            "post_root_MPa": round(s154_post["spots"]["cam_post_root"]["stress_MPa"] * 679.0 / s154_lc["Tp_N"], 2),
            "h1_boss_root_MPa": round(s154["spots"]["cam_h1_boss_root"]["stress_MPa"] * 1311.0 / s154_lc["Ts_N"], 2),
        },
    }


def _geom_mass_izz(geom_args: dict | None = None, use_fix_geom: bool = False, builder_fn=None) -> dict:
    """Measure exact OCC volume, 7075-T6 mass (2.81 g/cm3), and approximate I_zz about Ø10 axle."""
    import gmsh
    from docs.fe.cam.cam_geom import build_leftcam_B
    from docs.fe.cam.cam_fix_geom import build_leftcam_fix_B

    rho_g_mm3 = 2.81e-3
    gmsh.initialize()
    gmsh.option.setNumber("General.Terminal", 0)
    try:
        builder = builder_fn or (build_leftcam_fix_B if use_fix_geom else build_leftcam_B)
        builder(gmsh, **(geom_args or {}))
        vols = gmsh.model.getEntities(3)
        vol = float(sum(gmsh.model.occ.getMass(3, v[1]) for v in vols))
        # OCC getMatrix returns 3x3 inertia matrix about COM in mass=volume units; parallel-axis to axle
        com_b = np.array(gmsh.model.occ.getCenterOfMass(3, vols[0][1]), float)
        I_com = np.array(gmsh.model.occ.getMatrixOfInertia(3, vols[0][1]), float).reshape(3, 3)
        d_xy = float(np.hypot(com_b[0] - AXLE_B[0], com_b[1] - AXLE_B[1]))
        izz_vol = float(I_com[2, 2]) + vol * d_xy**2
        izz_g_mm2 = izz_vol * rho_g_mm3
    finally:
        gmsh.finalize()
    return {
        "volume_mm3": round(vol, 3),
        "mass_g": round(vol * rho_g_mm3, 4),
        "Izz_axle_g_mm2": round(izz_g_mm2, 2),
    }


def run_main(lcs: dict) -> dict:
    effort_rows = load_effort_rows()
    geom_check = check_geometry_and_mirror()
    probe = run_probe_cached(lcs)

    cases_out = {}
    # 1. Latched full draw (p2_sized E35, converged) + linear E40
    _, cases_out["latched_E35_p2_sized"] = solve_and_pack(
        "cam_latched_E35_p2_sized", lcs["latched_E35_p2_sized"], converge=True, h_peak=0.035, peak_which="both"
    )
    cases_out["latched_E40_p2_sized"] = scale_linear_case(
        cases_out["latched_E35_p2_sized"], "cam_latched_E40_p2_sized", lcs["latched_E40_p2_sized"], 40.0 / 35.0
    )
    # 2. 154 gr shot peak (p2_sized E35, converged on H1 root)
    _, cases_out["shot_154gr_E35_p2_sized"] = solve_and_pack(
        "cam_shot_154gr_E35_p2_sized", lcs["shot_154gr_E35_p2_sized"], converge=True, h_peak=0.035, peak_which="both"
    )
    # 2b. Explicit two-density convergence check on primary post root at 154 gr E35
    _, cases_out["shot_154gr_E35_post_root_conv"] = solve_and_pack(
        "cam_shot_154gr_E35_post_conv", lcs["shot_154gr_E35_p2_sized"], converge=True, h_peak=0.035, peak_which="post"
    )
    # 3. 154 gr shot peak (AS-SIZE-FE setting c E40, converged)
    _, cases_out["shot_154gr_E40_c"] = solve_and_pack(
        "cam_shot_154gr_E40_c", lcs["shot_154gr_E40_c"], converge=True, h_peak=0.035, peak_which="both"
    )
    # 4. Dry fire DRY-PAST (b) EA 300 linear elastic (converged, for direct sizing comparison)
    _, cases_out["dry_fire_EA300_b_elastic"] = solve_and_pack(
        "cam_dry_EA300_b_elastic", lcs["dry_fire_EA300_b"], converge=True, h_peak=0.035, peak_which="both"
    )
    # 5. Dry fire DRY-PAST (b) EA 300 elastic-plastic (7075-T6, permanent set)
    _, cases_out["dry_fire_EA300_b_plastic"] = solve_and_pack(
        "cam_dry_EA300_b_plastic", lcs["dry_fire_EA300_b"], material=PLASTIC_7075, converge=False, h_peak=None, peak_which="both", first_inc=0.25
    )
    # 6. Dry fire DRY-PAST (b) EA 1200 elastic + elastic-plastic (band top)
    _, cases_out["dry_fire_EA1200_b_elastic"] = solve_and_pack(
        "cam_dry_EA1200_b_elastic", lcs["dry_fire_EA1200_b"], converge=True, h_peak=0.035, peak_which="both"
    )
    try:
        _, cases_out["dry_fire_EA1200_b_plastic"] = solve_and_pack(
            "cam_dry_EA1200_b_plastic", lcs["dry_fire_EA1200_b"], material=PLASTIC_7075, converge=False, h_peak=None, peak_which="both", first_inc=0.10
        )
    except fe.FEError as e:
        cases_out["dry_fire_EA1200_b_plastic"] = {"status": "diverged_plastic_collapse", "error": str(e)}

    comparisons = {
        "latched_E35_p2_sized": compare_against_rows(cases_out["latched_E35_p2_sized"]["spots"], lcs["latched_E35_p2_sized"], effort_rows),
        "latched_E40_p2_sized": compare_against_rows(cases_out["latched_E40_p2_sized"]["spots"], lcs["latched_E40_p2_sized"], effort_rows),
        "shot_154gr_E35_p2_sized": compare_against_rows(cases_out["shot_154gr_E35_p2_sized"]["spots"], lcs["shot_154gr_E35_p2_sized"], effort_rows),
        "shot_154gr_E40_c": compare_against_rows(cases_out["shot_154gr_E40_c"]["spots"], lcs["shot_154gr_E40_c"], effort_rows),
        "dry_fire_EA300_b_elastic": compare_against_rows(cases_out["dry_fire_EA300_b_elastic"]["spots"], lcs["dry_fire_EA300_b"], effort_rows),
        "dry_fire_EA1200_b_elastic": compare_against_rows(cases_out["dry_fire_EA1200_b_elastic"]["spots"], lcs["dry_fire_EA1200_b"], effort_rows),
    }

    res = {
        "task": "FE-CAM",
        "geometry_and_mirror": geom_check,
        "load_cases": lcs,
        "probe": probe,
        "cases": cases_out,
        "comparisons_vs_rows": comparisons,
        "reference_p2_pick_bridge": compute_p2_pick_bridge(cases_out, lcs),
    }
    RESULTS_PATH.write_text(json.dumps(res, indent=1), encoding="utf-8", newline="\n")
    print(f"Wrote {RESULTS_PATH}", flush=True)
    return res


def run_ea1200_converged(lcs: dict) -> dict:
    """Run only the two-density convergence check on dry_fire_EA1200_b_elastic and update results.json."""
    effort_rows = load_effort_rows()
    res = json.loads(RESULTS_PATH.read_text(encoding="utf-8"))
    _, info = solve_and_pack(
        "cam_dry_EA1200_b_elastic",
        lcs["dry_fire_EA1200_b"],
        converge=True,
        h_peak=0.035,
        peak_which="both",
        h1_pt_part=[-8.45, 13.22, -0.02],
    )
    res["cases"]["dry_fire_EA1200_b_elastic"] = info
    res["comparisons_vs_rows"]["dry_fire_EA1200_b_elastic"] = compare_against_rows(
        info["spots"], lcs["dry_fire_EA1200_b"], effort_rows
    )
    RESULTS_PATH.write_text(json.dumps(res, indent=1), encoding="utf-8", newline="\n")
    print(f"Updated {RESULTS_PATH} with converged dry_fire_EA1200_b_elastic", flush=True)
    return res


def run_fixes(lcs: dict) -> dict:
    """Verify smallest-change fixes keeping all cam functions (no CAD edit) against 154 gr E40 and EA 300 dry fire."""
    res = json.loads(RESULTS_PATH.read_text(encoding="utf-8"))
    base_mass = _geom_mass_izz(None, use_fix_geom=False)
    fixes = {"baseline_mass": base_mass, "candidates": {}}

    fix_py = "docs.fe.cam.cam_fix_geom:build_leftcam_fix_B"

    # Fix A: 154 gr E40 (c) — H1 boss root fillet R0.2 -> R0.55 mm (no track/hole/post change)
    ga_a1 = {"h1_root_r": 0.55}
    _, fix_a1 = solve_and_pack(
        "cam_fixA_154_E40_h1r055",
        lcs["shot_154gr_E40_c"],
        converge=True,
        h_peak=0.05,
        peak_which="h1",
        h1_pt_part=[-8.30, 13.10, -0.10],
        geom_py=fix_py,
        geom_args=ga_a1,
        tight_groove=True,
        h_root_post=0.08,
        h_root_h1=0.08,
        f_post_h=0.90,
        f_h1_h=0.90,
        mesh_threads=1,
    )
    fix_a1["mass_props"] = _geom_mass_izz(ga_a1, use_fix_geom=True)
    fixes["candidates"]["fixA_154_E40_h1r055"] = fix_a1

    # Fix B: DRY-PAST (b) EA 300 dry fire — primary post R4.0->R5.2 solid + smooth tangent lug + R0.28 root; H1 boss R8.0->R10.2 + R0.55 root (keeps Ø6.97 & Ø10 bores)
    from docs.fe.cam.cam_fixb_geom import build_leftcam_fixB_clean_B

    fixb_py = "docs.fe.cam.cam_fixb_geom:build_leftcam_fixB_clean_B"
    ga_b = {"post_new_r": 5.2, "post_root_r": 0.28, "h1_new_r": 10.2, "h1_root_r": 0.55}
    _, fix_b = solve_and_pack(
        "cam_fixB_dry_EA300_r52_h102_clean",
        lcs["dry_fire_EA300_b"],
        converge=True,
        h_peak=0.05,
        peak_which="both",
        post_pt_part=[11.20, 3.50, 0.35],
        h1_pt_part=[-8.35, 10.95, -0.10],
        geom_py=fixb_py,
        geom_args=ga_b,
        tight_groove=True,
        h_root_post=0.08,
        h_root_h1=0.08,
        f_post_h=1.00,
        f_h1_h=1.05,
        mesh_threads=1,
    )
    fix_b["mass_props"] = _geom_mass_izz(ga_b, builder_fn=build_leftcam_fixB_clean_B)
    fixes["candidates"]["fixB_dry_EA300_r52_h102"] = fix_b

    res["smallest_fixes"] = fixes
    RESULTS_PATH.write_text(json.dumps(res, indent=1), encoding="utf-8", newline="\n")
    print(f"Updated {RESULTS_PATH} with smallest_fixes", flush=True)
    return res


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--stage", choices=["probe", "main", "ea1200", "fixes"], default="main")
    args = ap.parse_args()
    lcs = get_load_cases()
    if args.stage == "probe":
        out = run_probe(lcs)
        print(json.dumps(out["sharp_corner_divergence"], indent=1), flush=True)
    elif args.stage == "ea1200":
        run_ea1200_converged(lcs)
    elif args.stage == "fixes":
        run_fixes(lcs)
    else:
        run_main(lcs)


if __name__ == "__main__":
    main()
