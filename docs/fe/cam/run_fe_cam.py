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

from px2_twin.core.allowables import SHEAR_7075_MPA, SY_7075_MPA  # noqa: E402
from tools import fe  # noqa: E402
from docs.fe.cam.cam_geom import (  # noqa: E402
    AXLE_B,
    B_to_part,
    H1_C_PART,
    H1_HOLE_R,
    POST_C_PART,
    R_PART_TO_B,
    T_PART_TO_B,
    Z_AXIS_B,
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
PROBE_PATH = OUT_DIR / "probe_cache.json"
CKPT_PATH = REPO / "scratch" / "fe_cam_checkpoint.json"

# Key feature locations (part frame)
SHARP_CORNER_PART = [-3.085, 11.020, 0.000]

# 7075-T6 piecewise linear plasticity, FE-CAM's curve (part of the cached solves' keys; the judging yield is
# px2_twin/core/allowables.py's 460 MPa) (assumed: Sy 503 MPa, UTS ~572 MPa at 8% plastic strain)
PLASTIC_7075 = {
    "name": "7075-T6-plastic",
    "E": 71700.0,
    "nu": 0.33,
    "Sy": 503.0,
    "plastic": [[503.0, 0.0], [540.0, 0.02], [572.0, 0.08]],
}


def _part_xy_exprs() -> tuple[str, str]:
    """Return analytic frame-B gmsh MathEval expressions for part-frame (x_part, y_part)."""
    tx, ty = float(T_PART_TO_B[0]), float(T_PART_TO_B[1])
    r00, r01 = float(R_PART_TO_B[0, 0]), float(R_PART_TO_B[0, 1])
    r10, r11 = float(R_PART_TO_B[1, 0]), float(R_PART_TO_B[1, 1])
    xp = f"((x-({tx:.8f}))*({r00:.10f})+(y-({ty:.8f}))*({r01:.10f}))"
    yp = f"((x-({tx:.8f}))*({r10:.10f})+(y-({ty:.8f}))*({r11:.10f}))"
    return xp, yp


def _toroidal_arc_field(
    c_B: np.ndarray,
    r_fil: float,
    z_fil_B: float,
    xp_lo: float,
    xp_hi: float,
    yp_hi: float,
    h_in: float,
    slope: float = 1.30,
    pad: float = 0.14,
) -> str:
    """Smooth MathEval tube refining an entire toroidal fillet arc band [xp_lo, xp_hi], y_part <= yp_hi."""
    xp, yp = _part_xy_exprs()
    dr = f"(Sqrt((x-({c_B[0]:.6f}))^2+(y-({c_B[1]:.6f}))^2)-{r_fil:.4f})"
    dz = f"(z-({z_fil_B:.6f}))"
    dx_lo = f"Max(0,({xp_lo:.4f})-{xp})"
    dx_hi = f"Max(0,{xp}-({xp_hi:.4f}))"
    dy_hi = f"Max(0,{yp}-({yp_hi:.4f}))"
    d = f"Sqrt({dr}^2+{dz}^2+{dx_lo}^2+{dx_hi}^2+{dy_hi}^2)"
    return f"{h_in:.4f}+{slope:.3f}*Max(0,{d}-{pad:.4f})"


def base_fields_and_refine(
    h_root_post: float = 0.055,
    h_root_h1: float = 0.055,
    corner_h: float | None = None,
    post_r: float = 4.0,
    h1_r: float = 8.0,
    post_root_r: float = 0.2,
    h1_root_r: float = 0.2,
    f_post_h: float = 1.05,
    f_h1_h: float = 1.10,
    step_fillet_r: float | None = None,
) -> tuple[list[str], list[dict]]:
    """Build full-arc toroidal MathEval size fields keeping Pass A ~70k-82k nodes (< 2.0 GB PARDISO RAM)."""
    f_post = f"{f_post_h:.2f}+0.5*Max(0,Sqrt((x-({POST_C_B[0]:.6f}))^2+(y-({POST_C_B[1]:.6f}))^2+(z-({Z_B0 + 1.5:.6f}))^2)-{post_r + 0.2:.2f})"
    f_h1 = f"{f_h1_h:.2f}+0.5*Max(0,Sqrt((x-({H1_C_B[0]:.6f}))^2+(y-({H1_C_B[1]:.6f}))^2+(z-({Z_B0 - 1.5:.6f}))^2)-{h1_r + 0.2:.2f})"

    # Full loaded primary post root fillet arc
    post_xp_lo, post_xp_hi, post_yp_hi = (7.5, 16.0, 6.5) if post_r > 4.2 else (9.5, 14.5, 6.2)
    f_post_arc = _toroidal_arc_field(
        POST_C_B,
        post_r + 0.293 * post_root_r,
        Z_B0 + 0.30 + 0.293 * post_root_r,
        post_xp_lo,
        post_xp_hi,
        post_yp_hi,
        h_in=h_root_post,
        slope=1.30,
        pad=max(0.14, 0.40 * post_root_r),
    )

    # Full loaded H1 boss root fillet arc (x=-10.8..-4.2 for R8; -12.0..-3.5 for R10.2; excludes z=0 R11 sharp corner)
    h1_xp_lo, h1_xp_hi, h1_yp_hi = (-12.0, -3.5, 15.0) if h1_r > 8.5 else (-10.8, -4.2, 16.0)
    f_h1_arc = _toroidal_arc_field(
        H1_C_B,
        h1_r + 0.293 * h1_root_r,
        Z_B0 - 0.293 * h1_root_r,
        h1_xp_lo,
        h1_xp_hi,
        h1_yp_hi,
        h_in=h_root_h1,
        slope=1.30,
        pad=max(0.14, 0.40 * h1_root_r) if h1_root_r <= 0.2 + 1e-9 else 0.80 * h1_root_r,
    )

    fields = [f_post, f_h1, f_post_arc, f_h1_arc]
    if step_fillet_r:
        xp, yp = _part_xy_exprs()
        rho = float(step_fillet_r)
        ax = AXLE_B
        dr = f"(Sqrt((x-({ax[0]:.6f}))^2+(y-({ax[1]:.6f}))^2)-{11.0 + 0.293 * rho:.4f})"
        dz = f"(z-({Z_B0 - 0.293 * rho:.6f}))"
        d = (f"Sqrt({dr}^2+{dz}^2+Max(0,(-10.2)-{xp})^2+Max(0,{xp}-(-2.4))^2+Max(0,(3.5)-{yp})^2)")
        # coarser than the H1 tube: at h 0.04 over the 9 mm edge the first try meshed to 752 k nodes
        fields.append(f"{max(h_root_h1, 0.07):.4f}+1.300*Max(0,{d}-{0.60 * rho:.4f})")
    # Tiny anchor ball guarantees tools/fe MeshSizeMin drops to 0.7 * min(h_root)
    p_anchor = part_to_B([H1_C_PART[0], H1_C_PART[1] - (h1_r + 0.30 * h1_root_r), -0.30 * h1_root_r]).tolist()
    refine = [{"at": p_anchor, "r": 0.08, "h": min(h_root_post, h_root_h1)}]
    if corner_h is not None:
        pc = part_to_B(SHARP_CORNER_PART).tolist()
        fields.append(f"{corner_h}+0.7*Max(0,Sqrt((x-({pc[0]:.6f}))^2+(y-({pc[1]:.6f}))^2+(z-({pc[2]:.6f}))^2)-0.4)")
        refine.append({"at": pc, "r": 0.35, "h": corner_h})
    return fields, refine


def root_peak_in(
    which: str = "both",
    *,
    post_r: float = 4.0,
    h1_r: float = 8.0,
    post_root_pad: float = 0.0,
    h1_root_pad: float = 0.0,
    step_fillet_r: float | None = None,
) -> list[dict] | dict:
    """Full-arc root band selectors for unbiased peak tracking (excludes z=0 R11 sharp corner)."""
    post_sel = fe.cyl(
        POST_C_B.tolist(),
        Z_AXIS_B.tolist(),
        post_r + 0.15 + 0.5 * post_root_pad,
        tol=0.50 + 0.5 * post_root_pad,
        box=[[-200.0, -200.0, Z_B0 + 0.28], [200.0, 200.0, Z_B0 + 0.62]],
    )
    h1_sel = fe.cyl(
        H1_C_B.tolist(),
        Z_AXIS_B.tolist(),
        h1_r + 0.15 + 0.5 * h1_root_pad,
        tol=0.50 + 0.5 * h1_root_pad,
        box=[[-200.0, -200.0, Z_B0 - 0.62], [200.0, 200.0, Z_B0 + 0.005]],
    )
    if which == "post":
        return post_sel
    if which == "h1":
        return h1_sel
    if step_fillet_r:
        step_sel = fe.cyl(
            AXLE_B.tolist(),
            Z_AXIS_B.tolist(),
            11.0 + 0.5 * float(step_fillet_r),
            tol=0.5 + 0.5 * float(step_fillet_r),
            box=[[-200.0, -200.0, Z_B0 - 0.62], [200.0, 200.0, Z_B0 + 0.005]],
        )
        return [post_sel, h1_sel, step_sel]
    return [post_sel, h1_sel]


def make_case(
    name: str,
    lc: dict,
    *,
    load_mode: str = "full_wrapped",
    fix_mode: str = "frictionless_pin",
    include_rot_inertia: bool | None = None,
    material: str | dict = "7075-T6",
    converge: bool = True,
    h_peak: float | None = 0.030,
    h_root_post: float = 0.055,
    h_root_h1: float = 0.055,
    corner_h: float | None = None,
    peak_in: dict | list | None = None,
    first_inc: float = 0.25,
    geom_py: str = "docs.fe.cam.cam_geom:build_leftcam_B",
    geom_args: dict | None = None,
    post_r: float = 4.0,
    h1_r: float = 8.0,
    post_root_r: float = 0.2,
    h1_root_r: float = 0.2,
    f_post_h: float = 1.05,
    f_h1_h: float = 1.10,
    mesh_threads: int | None = 1,
    step_fillet_r: float | None = None,
) -> tuple[dict, np.ndarray]:
    loads, target_F = build_loads_list(
        lc,
        mode=load_mode,
        include_rot_inertia=include_rot_inertia,
        post_r=post_r,
        h1_r=h1_r,
    )
    fields, refine = base_fields_and_refine(
        h_root_post=h_root_post,
        h_root_h1=h_root_h1,
        corner_h=corner_h,
        post_r=post_r,
        h1_r=h1_r,
        post_root_r=post_root_r,
        h1_root_r=h1_root_r,
        f_post_h=f_post_h,
        f_h1_h=f_h1_h,
        step_fillet_r=step_fillet_r,
    )
    geom = {"py": geom_py}
    if geom_args:
        geom["args"] = geom_args
    case = dict(
        name=name,
        geometry=geom,
        material=material,
        h=2.5,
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
        "cam_h1_boss_root": (d_h1 < h1_r + 0.65 + h1_r_pad) & (z >= -0.60) & (z <= 0.005),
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

    step_mask = (d_ax > 10.3) & (d_ax < 11.9) & (z >= -0.62) & (z <= 0.005) & (X[:, 0] > -10.2) & (X[:, 0] < -2.4) & (X[:, 1] > 3.5)
    if step_mask.any():
        idx_st = np.nonzero(step_mask)[0]
        jst = int(idx_st[np.argmax(vm[idx_st])])
        spots["z0_step_region"] = {
            "stress_MPa": round(float(vm[jst]), 2),
            "vm_MPa": round(float(vm[jst]), 2),
            "at_part_mm": [round(float(v), 3) for v in X[jst]],
            "at_B_mm": [round(float(v), 3) for v in fld["nodes"][jst]],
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


def check_equilibrium(r: fe.Result, target_F: np.ndarray, lc: dict, loads: list[dict], fix_mode: str = "frictionless_pin") -> dict:
    """Verify 3D force AND moment equilibrium directly from the solved .inp CLOADs and CalculiX reactions."""
    app = np.array(r["applied"], float)
    reac_dict = r["reactions"]
    if fix_mode == "bonded_tangential_bore":
        # FIX0 and FIX1 share the same full_bore node set, so FIX0's *NODE PRINT RF already totals the bore reaction
        reac_tot = np.array(reac_dict.get("FIX0", [0.0, 0.0, 0.0]), float)
    else:
        reac_tot = np.sum([np.array(v, float) for v in reac_dict.values()], axis=0)
    net_F = app + reac_tot
    mag = float(np.linalg.norm(target_F))

    # Parse final-pass .inp for exact applied nodal moments (accounting for *TRANSFORM, TYPE=C) and FIX1 position
    inp_path = Path(r["dir"]) / f"{r['name']}.inp"
    nodes: dict[int, np.ndarray] = {}
    fix_nsets: dict[str, list[int]] = {}
    transforms: dict[str, tuple[np.ndarray, np.ndarray]] = {}
    cload_raw: dict[int, np.ndarray] = {}
    mode = None
    cur_nset = None
    cur_tr_nset = None
    for ln in inp_path.read_text(encoding="ascii").splitlines():
        if ln.startswith("*"):
            up = ln.upper()
            if up.startswith("*NODE,"):
                mode = "N"
            elif up.startswith("*NSET, NSET="):
                cur_nset = ln.split("NSET=")[1].split(",")[0].strip()
                fix_nsets.setdefault(cur_nset, [])
                mode = "NSET"
            elif up.startswith("*TRANSFORM,") and "TYPE=C" in up:
                cur_tr_nset = ln.split("NSET=")[1].split(",")[0].strip()
                mode = "TR"
            elif up.startswith("*CLOAD"):
                mode = "C"
            else:
                mode = None
            continue
        if mode == "N":
            p = ln.split(",")
            nodes[int(p[0])] = np.array([float(p[1]), float(p[2]), float(p[3])], dtype=float)
        elif mode == "NSET" and cur_nset is not None:
            fix_nsets[cur_nset].extend(int(tok) for tok in ln.split(",") if tok.strip())
        elif mode == "TR" and cur_tr_nset is not None:
            p = [float(x) for x in ln.split(",") if x.strip()]
            a_orig = np.array(p[:3], dtype=float)
            b_pt = np.array(p[3:6], dtype=float)
            u_z = b_pt - a_orig
            u_z /= np.linalg.norm(u_z)
            transforms[cur_tr_nset] = (a_orig, u_z)
        elif mode == "C":
            p = ln.split(",")
            nid, dof, val = int(p[0]), int(p[1]), float(p[2])
            if nid not in cload_raw:
                cload_raw[nid] = np.zeros(3, dtype=float)
            cload_raw[nid][dof - 1] += val

    node_cyl: dict[int, tuple[np.ndarray, np.ndarray]] = {}
    for nset_name, tr_pair in transforms.items():
        for nid in fix_nsets.get(nset_name, ()):
            node_cyl[nid] = tr_pair

    M_total = np.zeros(3, dtype=float)
    for nid, f_loc in cload_raw.items():
        if nid in node_cyl:
            a_orig, u_z = node_cyl[nid]
            d_pt = nodes[nid] - a_orig
            r_vec = d_pt - (d_pt @ u_z) * u_z
            rn = float(np.linalg.norm(r_vec))
            if rn > 1e-12:
                e_r = r_vec / rn
                e_t = np.cross(u_z, e_r)
                fv = f_loc[0] * e_r + f_loc[1] * e_t + f_loc[2] * u_z
            else:
                fv = f_loc
        else:
            fv = f_loc
        M_total += np.cross(nodes[nid] - AXLE_B, fv)
    fix1_nids = fix_nsets.get("FIX1", [])

    applied_total_mz = float(M_total @ Z_AXIS_B)
    inertia_mz = 0.0
    for ld in loads:
        if "rot_inertia" in ld:
            inertia_mz += float(ld["rot_inertia"]["torque_Nmm"])
    applied_strings_mz = applied_total_mz - inertia_mz

    phys_mp = float(lc.get("physical_Mp_Nmm", 0.0))
    phys_ms = float(lc.get("physical_Ms_Nmm", 0.0))
    phys_mz = float(lc.get("physical_Mz_Nmm", phys_mp + phys_ms))
    ref_m_scale = max(abs(phys_mp), abs(phys_ms), 1.0)
    strings_mz_err_pct = 100.0 * abs(applied_strings_mz - phys_mz) / ref_m_scale

    rf_fix0 = np.array(reac_dict.get("FIX0", [0.0, 0.0, 0.0]), float)
    rf_fix1 = np.array(reac_dict.get("FIX1", [0.0, 0.0, 0.0]), float)
    antirot_mz = 0.0
    if fix_mode == "frictionless_pin" and fix1_nids and "FIX1" in reac_dict:
        p_fix1 = np.mean([nodes[nid] for nid in fix1_nids], axis=0)
        antirot_mz = float(np.cross(p_fix1 - AXLE_B, rf_fix1) @ Z_AXIS_B)
        moment_eq_err_pct = 100.0 * abs(applied_total_mz + antirot_mz) / ref_m_scale
    else:
        moment_eq_err_pct = None

    return {
        "fix_mode": fix_mode,
        "target_F_B_N": [round(float(v), 2) for v in target_F],
        "applied_B_N": [round(float(v), 2) for v in app],
        "reaction_FIX0_B_N": [round(float(v), 2) for v in rf_fix0],
        "reaction_total_B_N": [round(float(v), 2) for v in reac_tot],
        "applied_vs_target_err_pct": round(100.0 * float(np.linalg.norm(app - target_F)) / mag, 3),
        "equilibrium_err_pct": round(100.0 * float(np.linalg.norm(net_F)) / mag, 3),
        "physical_Mp_Nmm": round(phys_mp, 2),
        "physical_Ms_Nmm": round(phys_ms, 2),
        "physical_target_Mz_Nmm": round(phys_mz, 2),
        "applied_strings_Mz_Nmm": round(applied_strings_mz, 2),
        "applied_inertia_Mz_Nmm": round(inertia_mz, 2),
        "applied_total_Mz_Nmm": round(applied_total_mz, 2),
        "antirot_RF_N": round(float(np.linalg.norm(rf_fix1)), 2),
        "antirot_Mz_Nmm": round(antirot_mz, 2),
        "strings_Mz_vs_physical_err_pct": round(strings_mz_err_pct, 3),
        "moment_equilibrium_err_pct": round(moment_eq_err_pct, 3) if moment_eq_err_pct is not None else None,
    }


def load_effort_rows() -> dict[str, dict]:
    data = json.loads((REPO / "px2_twin" / "effort" / "rows.json").read_text(encoding="utf-8"))
    return {row["id"]: row for row in data["rows"] if row.get("active")}


def compare_against_rows(spots: dict, lc: dict, effort_rows: dict[str, dict]) -> list[dict]:
    """Compare all 10 FE spots against px2_twin/effort/rows.json."""
    mapping = [
        ("cam_post_root", "cam_post_root", "Tp_N", SY_7075_MPA),
        ("cam_post_groove", "cam_post_groove", "Tp_N", SY_7075_MPA),
        ("cam_post_lug", "cam_post_lug", "Tp_N", SY_7075_MPA),
        ("cam_h1_boss_root", "cam_h1_boss_root", "Ts_N", SY_7075_MPA),
        ("cam_h1_groove", "cam_h1_groove", "Ts_N", SY_7075_MPA),
        ("cam_h1_hole_wall", "cam_h1_hole_wall", "Ts_N", SY_7075_MPA),
        ("cam_h1_lobe", "cam_h1_lobe", "Ts_N", SY_7075_MPA),
        ("cam_bore_sleeve_bearing (|s_rr|)", "cam_bore_sleeve_bearing_rr", "axle_N", SY_7075_MPA),
        ("cam_bore_sleeve_bearing (vM)", "cam_bore_sleeve_bearing_vm", "axle_N", SY_7075_MPA),
        ("cam_bore_shear_out", "cam_bore_shear_out", "axle_N", SHEAR_7075_MPA),
        ("cam_bore_hub_groove_wall", "cam_bore_hub_groove_wall", "axle_N", SY_7075_MPA),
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


def _solve_resilient(case: dict, where: str = "winder", timeout_s: float = 1800.0) -> fe.Result:
    """Solve on Winder (retrying up to 2 times if queue stalls), falling back to local CalculiX if unreachable."""
    from tools.fe import ccx

    if where == "local":
        return fe.solve(case, where="local", timeout_s=timeout_s)
    last_err: fe.FEError | None = None
    for attempt in range(3):
        try:
            # checkpointed: a killed batch resumes from the cache, never relaunching a finished solve (Run 3 rule)
            return fe.checkpoint_solve(CKPT_PATH, case["name"], case, where="winder", timeout_s=timeout_s)
        except fe.FEError as e:
            msg = str(e).lower()
            if "stopped responding" not in msg and "timed out" not in msg and "unreachable" not in msg:
                raise
            last_err = e
            if attempt < 2:
                time.sleep(30.0)
                ccx._runner_alive(120.0)
    print(f"[FE-CAM] Winder unavailable ({last_err}); falling back to local CalculiX for {case['name']}", flush=True)
    return fe.solve(case, where="local", timeout_s=timeout_s)


def solve_and_pack(
    name: str,
    lc: dict,
    *,
    where: str = "winder",
    load_mode: str = "full_wrapped",
    fix_mode: str = "frictionless_pin",
    include_rot_inertia: bool | None = None,
    material: str | dict = "7075-T6",
    converge: bool = True,
    h_peak: float | None = 0.030,
    peak_which: str = "both",
    first_inc: float = 0.25,
    geom_py: str = "docs.fe.cam.cam_geom:build_leftcam_B",
    geom_args: dict | None = None,
    h_root_post: float = 0.055,
    h_root_h1: float = 0.055,
    f_post_h: float = 1.05,
    f_h1_h: float = 1.10,
    mesh_threads: int | None = 1,
) -> tuple[fe.Result, dict]:
    ga = geom_args or {}
    post_r = float(ga.get("post_new_r") or 4.0)
    h1_r = float(ga.get("h1_new_r") or 8.0)
    post_root_r = float(ga.get("post_root_r") or 0.2)
    h1_root_r = float(ga.get("h1_root_r") or 0.2)
    post_r_pad = float(ga.get("post_extra_r") or 0.0) + max(0.0, post_root_r - 0.2) + float(ga.get("post_cone_dr") or 0.0)
    h1_r_pad = (
        float(ga.get("h1_collar_r") or 0.0)
        + max(0.0, h1_root_r - 0.2)
        + float(ga.get("h1_cone_dr") or 0.0)
        + float(ga.get("h1_web_shift") or 0.0)
        + float(ga.get("h1_web_rho") or 0.0)
    )
    c, tf = make_case(
        name,
        lc,
        load_mode=load_mode,
        fix_mode=fix_mode,
        include_rot_inertia=include_rot_inertia,
        material=material,
        converge=converge,
        h_peak=h_peak,
        h_root_post=h_root_post,
        h_root_h1=h_root_h1,
        peak_in=root_peak_in(
            peak_which,
            post_r=post_r,
            h1_r=h1_r,
            post_root_pad=post_r_pad,
            h1_root_pad=h1_r_pad,
            step_fillet_r=ga.get("step_fillet_r"),
        ),
        first_inc=first_inc,
        geom_py=geom_py,
        geom_args=geom_args,
        post_r=post_r,
        h1_r=h1_r,
        post_root_r=post_root_r,
        h1_root_r=h1_root_r,
        f_post_h=f_post_h,
        f_h1_h=f_h1_h,
        mesh_threads=mesh_threads,
        step_fillet_r=ga.get("step_fillet_r"),
    )
    r = _solve_resilient(c, where=where, timeout_s=1800)
    eq = check_equilibrium(r, tf, lc, c["loads"], fix_mode=fix_mode)
    sp = extract_spots(r, post_r_pad=post_r_pad, h1_r_pad=h1_r_pad, post_r=post_r, h1_r=h1_r)
    fld = r.fields()
    info = {
        "fe_key": r["key"],
        "name": name,
        "load_case": lc,
        "fix_mode": fix_mode,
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
    print(f"[FE-CAM] {name}: peak {info['peak_vm_MPa']} MPa at part {info['peak_at_part_mm']} h {info['h_at_peak']} "
          f"conv {info['converged']} ({info['change_pct']} %) Mz_eq_err {eq.get('moment_equilibrium_err_pct')} %", flush=True)
    peeq = _get_peeq(r, fld)
    if peeq is not None:
        info["max_peeq"] = round(float(np.nanmax(peeq)), 6)
        info["n_yielded_nodes"] = int((peeq > 1e-5).sum())
    return r, info


def run_probe(lcs: dict, *, where: str = "winder") -> dict:
    """Run sharp-corner 3-density divergence check and 154 gr E35 boundary/support sensitivity probe."""
    lc_154 = lcs["shot_154gr_E35_p2_sized"]
    existing = json.loads(PROBE_PATH.read_text(encoding="utf-8")) if PROBE_PATH.exists() else {}
    sens = {}
    probe_specs = [
        ("full_wrapped_frictionless_dalembert", "full_wrapped", "frictionless_pin", True),
        ("full_wrapped_bonded_bore", "full_wrapped", "bonded_tangential_bore", False),
        ("post_only_clamped", "post_only", "clamped_bore", False),
    ]
    for tag, lm, fm, rot_in in probe_specs:
        prev_sens = existing.get("sensitivity_154gr", {}).get(tag)
        if tag in ("full_wrapped_bonded_bore", "post_only_clamped") and prev_sens and prev_sens.get("fe_key"):
            r = fe.load(prev_sens["fe_key"])
            c, tf = make_case(
                f"cam_154_sens_{tag}",
                lc_154,
                load_mode=lm,
                fix_mode=fm,
                include_rot_inertia=rot_in,
                converge=False,
            )
            sens[tag] = {
                "fe_key": r["key"],
                "n_nodes": r["n_nodes"],
                "mem_GB": round(float(r["mem_GB"]), 2),
                "equilibrium": check_equilibrium(r, tf, lc_154, c["loads"], fix_mode=fm),
                "spots": extract_spots(r),
            }
            continue
        c, tf = make_case(
            f"cam_154_sens_{tag}",
            lc_154,
            load_mode=lm,
            fix_mode=fm,
            include_rot_inertia=rot_in,
            converge=False,
        )
        r = _solve_resilient(c, where=where, timeout_s=1800)
        sens[tag] = {
            "fe_key": r["key"],
            "n_nodes": r["n_nodes"],
            "mem_GB": round(float(r["mem_GB"]), 2),
            "equilibrium": check_equilibrium(r, tf, lc_154, c["loads"], fix_mode=fm),
            "spots": extract_spots(r),
        }

    lc_lat = lcs["latched_E35_p2_sized"]
    sc_vals = []
    for tag, ch in [("coarse", 0.50), ("mid", 0.25), ("fine", 0.125)]:
        c, tf = make_case(f"cam_sharp_{tag}", lc_lat, corner_h=ch, converge=False)
        r = _solve_resilient(c, where=where, timeout_s=1800)
        sp = extract_spots(r)
        sc_vals.append({
            "pass": tag,
            "h_mm": ch,
            "n_nodes": r["n_nodes"],
            "vm_MPa": sp["sharp_corner_z0_step"]["vm_MPa"],
            "at_B_mm": sp["sharp_corner_z0_step"]["at_B_mm"],
            "at_part_mm": sp["sharp_corner_z0_step"]["at_part_mm"],
            "mem_GB": round(float(r["mem_GB"]), 2),
            "equilibrium": check_equilibrium(r, tf, lc_lat, c["loads"], fix_mode="frictionless_pin"),
            "fe_key": r["key"],
        })
    out = {"sensitivity_154gr": sens, "sharp_corner_divergence": sc_vals}
    PROBE_PATH.write_text(json.dumps(out, indent=1), encoding="utf-8", newline="\n")
    print(f"Wrote {PROBE_PATH}", flush=True)
    return out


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
    for ek in ("target_F_B_N", "applied_B_N", "reaction_FIX0_B_N", "reaction_total_B_N"):
        if ek in eq:
            eq[ek] = [round(float(v) * factor, 2) for v in eq[ek]]
    for mk in (
        "physical_Mp_Nmm",
        "physical_Ms_Nmm",
        "physical_target_Mz_Nmm",
        "applied_strings_Mz_Nmm",
        "applied_inertia_Mz_Nmm",
        "applied_total_Mz_Nmm",
        "antirot_RF_N",
        "antirot_Mz_Nmm",
    ):
        if mk in eq and eq[mk] is not None:
            eq[mk] = round(float(eq[mk]) * factor, 2)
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


def run_main(lcs: dict, *, where: str = "winder") -> dict:
    effort_rows = load_effort_rows()
    geom_check = check_geometry_and_mirror()
    if PROBE_PATH.exists():
        probe = json.loads(PROBE_PATH.read_text(encoding="utf-8"))
        # Re-evaluate equilibrium cleanly from cached probe fe_keys in case check_equilibrium logic improved
        for tag, fm, rot_in, lm in [
            ("full_wrapped_bonded_bore", "bonded_tangential_bore", False, "full_wrapped"),
        ]:
            if tag in probe.get("sensitivity_154gr", {}):
                r_p = fe.load(probe["sensitivity_154gr"][tag]["fe_key"])
                c_p, tf_p = make_case(f"cam_154_sens_{tag}", lcs["shot_154gr_E35_p2_sized"], load_mode=lm, fix_mode=fm, include_rot_inertia=rot_in, converge=False)
                probe["sensitivity_154gr"][tag]["equilibrium"] = check_equilibrium(r_p, tf_p, lcs["shot_154gr_E35_p2_sized"], c_p["loads"], fix_mode=fm)
        PROBE_PATH.write_text(json.dumps(probe, indent=1), encoding="utf-8", newline="\n")
    else:
        probe = run_probe(lcs, where=where)

    cases_out = {}
    # 1. Latched full draw (p2_sized E35, converged) + linear E40
    _, cases_out["latched_E35_p2_sized"] = solve_and_pack(
        "cam_latched_E35_p2_sized", lcs["latched_E35_p2_sized"], where=where, converge=True, h_peak=0.030, peak_which="both"
    )
    cases_out["latched_E40_p2_sized"] = scale_linear_case(
        cases_out["latched_E35_p2_sized"], "cam_latched_E40_p2_sized", lcs["latched_E40_p2_sized"], 40.0 / 35.0
    )
    # 2. 154 gr shot peak (p2_sized E35, converged on H1 root)
    _, cases_out["shot_154gr_E35_p2_sized"] = solve_and_pack(
        "cam_shot_154gr_E35_p2_sized", lcs["shot_154gr_E35_p2_sized"], where=where, converge=True, h_peak=0.030, peak_which="both"
    )
    # 2b. Explicit two-density convergence check on primary post root at 154 gr E35
    _, cases_out["shot_154gr_E35_post_root_conv"] = solve_and_pack(
        "cam_shot_154gr_E35_post_conv", lcs["shot_154gr_E35_p2_sized"], where=where, converge=True, h_peak=0.030, peak_which="post"
    )
    # 3. 154 gr shot peak (AS-SIZE-FE setting c E40, converged)
    _, cases_out["shot_154gr_E40_c"] = solve_and_pack(
        "cam_shot_154gr_E40_c", lcs["shot_154gr_E40_c"], where=where, converge=True, h_peak=0.030, peak_which="both"
    )
    # 4. Dry fire DRY-PAST (b) EA 300 linear elastic (converged, for direct sizing comparison)
    _, cases_out["dry_fire_EA300_b_elastic"] = solve_and_pack(
        "cam_dry_EA300_b_elastic", lcs["dry_fire_EA300_b"], where=where, converge=True, h_peak=0.030, peak_which="both"
    )
    # 5. Dry fire DRY-PAST (b) EA 300 elastic-plastic (7075-T6, permanent set)
    _, cases_out["dry_fire_EA300_b_plastic"] = solve_and_pack(
        "cam_dry_EA300_b_plastic", lcs["dry_fire_EA300_b"], where=where, material=PLASTIC_7075, converge=False, h_peak=None, peak_which="both", first_inc=0.25
    )
    # 6. Dry fire DRY-PAST (b) EA 1200 elastic + elastic-plastic (band top)
    _, cases_out["dry_fire_EA1200_b_elastic"] = solve_and_pack(
        "cam_dry_EA1200_b_elastic", lcs["dry_fire_EA1200_b"], where=where, converge=True, h_peak=0.030, peak_which="both"
    )
    try:
        _, cases_out["dry_fire_EA1200_b_plastic"] = solve_and_pack(
            "cam_dry_EA1200_b_plastic", lcs["dry_fire_EA1200_b"], where=where, material=PLASTIC_7075, converge=False, h_peak=None, peak_which="both", first_inc=0.10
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


def run_fixes(lcs: dict, *, where: str = "winder") -> dict:
    """Verify smallest-change fixes keeping all cam functions (no CAD edit) against 154 gr E40 and EA 300 dry fire."""
    res = json.loads(RESULTS_PATH.read_text(encoding="utf-8"))
    base_mass = _geom_mass_izz(None, use_fix_geom=False)
    fixes = {"baseline_mass": base_mass, "candidates": {}}

    fix_py = "docs.fe.cam.cam_fix_geom:build_leftcam_fix_B"

    # Fix A candidate 1: 154 gr E40 (c) — H1 boss root fillet R0.2 -> R0.55 mm ONLY (quick check first, then converge if passing)
    ga_a1 = {"h1_root_r": 0.55}
    _, fix_a1_chk = solve_and_pack(
        "cam_fixA_154_E40_h1r055_chk",
        lcs["shot_154gr_E40_c"],
        where=where,
        converge=False,
        h_peak=None,
        peak_which="both",
        geom_py=fix_py,
        geom_args=ga_a1,
        h_root_post=0.055,
        h_root_h1=0.055,
        mesh_threads=1,
    )
    fix_a1_chk["mass_props"] = _geom_mass_izz(ga_a1, use_fix_geom=True)
    fixes["candidates"]["fixA_154_E40_h1r055_diag"] = fix_a1_chk
    fixes["not_converged"] = {}
    res["smallest_fixes"] = fixes
    RESULTS_PATH.write_text(json.dumps(res, indent=1), encoding="utf-8", newline="\n")

    # Fix A candidate 2 (cached, Run 3 session 1): H1 boss R8.0 -> R9.0 + R0.55 root. Its peak slides to the
    # unfilleted z = 0 step (singular), so R9.4 (same corner, larger) is not solved (FE-CAM decision 8).
    ga_a2 = {"h1_new_r": 9.0, "h1_root_r": 0.55}
    _, fix_a2 = solve_and_pack(
        "cam_fixA_154_E40_h1r90_f055",
        lcs["shot_154gr_E40_c"],
        where=where,
        converge=True,
        h_peak=0.030,
        peak_which="both",
        geom_py=fix_py,
        geom_args=ga_a2,
        h_root_post=0.055,
        h_root_h1=0.055,
        mesh_threads=1,
    )
    fix_a2["mass_props"] = _geom_mass_izz(ga_a2, use_fix_geom=True)
    fixes["candidates"]["fixA_154_E40_h1r90_f055"] = fix_a2
    res["smallest_fixes"] = fixes
    RESULTS_PATH.write_text(json.dumps(res, indent=1), encoding="utf-8", newline="\n")

    # Fix A candidate 1 converged: the smallest change (H1 root R0.2 -> R0.55 only), two densities at its true peak
    _, fix_a1 = solve_and_pack(
        "cam_fixA_154_E40_h1r055",
        lcs["shot_154gr_E40_c"],
        where=where,
        converge=True,
        h_peak=0.030,
        peak_which="both",
        geom_py=fix_py,
        geom_args=ga_a1,
        h_root_post=0.055,
        h_root_h1=0.055,
        mesh_threads=1,
    )
    fix_a1["mass_props"] = fix_a1_chk["mass_props"]
    fixes["candidates"]["fixA_154_E40_h1r055"] = fix_a1
    res["smallest_fixes"] = fixes
    RESULTS_PATH.write_text(json.dumps(res, indent=1), encoding="utf-8", newline="\n")

    # Fix B: DRY-PAST (b) EA 300 dry fire — primary post R4.0->R5.2 solid + smooth tangent lug + R0.28 root; H1 boss R8.0->R10.2 + R0.55 root
    from docs.fe.cam.cam_fixb_geom import build_leftcam_fixB_clean_B

    fixb_py = "docs.fe.cam.cam_fixb_geom:build_leftcam_fixB_clean_B"
    ga_b = {"post_new_r": 5.2, "post_root_r": 0.28, "h1_new_r": 10.2, "h1_root_r": 0.55}
    _, fix_b = solve_and_pack(
        "cam_fixB_dry_EA300_r52_h102_clean",
        lcs["dry_fire_EA300_b"],
        where=where,
        converge=False,
        h_peak=None,
        peak_which="both",
        geom_py=fixb_py,
        geom_args=ga_b,
        h_root_post=0.055,
        h_root_h1=0.055,
        f_post_h=1.05,
        f_h1_h=1.10,
        mesh_threads=1,
    )
    fix_b["mass_props"] = _geom_mass_izz(ga_b, builder_fn=build_leftcam_fixB_clean_B)
    fixes["candidates"]["fixB_dry_EA300_r52_h102"] = fix_b

    res["smallest_fixes"] = fixes
    RESULTS_PATH.write_text(json.dumps(res, indent=1), encoding="utf-8", newline="\n")
    print(f"Updated {RESULTS_PATH} with smallest_fixes", flush=True)
    return res


def run_fixes2(lcs: dict, *, where: str = "winder") -> dict:
    """Run 3 session 2: R0.55 H1 root with a tube over its whole arc, then + R0.5 fillet on the z = 0 step."""
    fix_py = "docs.fe.cam.cam_fix_geom:build_leftcam_fix_B"
    plan = [
        ("fixA_154_E40_h1r055_fine", {"h1_root_r": 0.55}),
        ("fixC_154_E40_h1r055_step05", {"h1_root_r": 0.55, "step_fillet_r": 0.5}),
    ]
    for cname, ga in plan:
        _, info = solve_and_pack(
            f"cam_{cname}",
            lcs["shot_154gr_E40_c"],
            where=where,
            converge=True,
            h_peak=0.030,
            peak_which="both",
            geom_py=fix_py,
            geom_args=ga,
            h_root_post=0.055,
            h_root_h1=0.040,
            mesh_threads=1,
        )
        info["mass_props"] = _geom_mass_izz(ga, use_fix_geom=True)
        res = json.loads(RESULTS_PATH.read_text(encoding="utf-8"))
        res["smallest_fixes"]["candidates"][cname] = info
        RESULTS_PATH.write_text(json.dumps(res, indent=1), encoding="utf-8", newline="\n")
    return summarize_fixes()


SY_TI64_MIN_MPA = 828.0       # Ti-6Al-4V annealed, AMS 4928 minimum (assumed, handbook)
RHO_TI64_OVER_7075 = 4.43 / 2.81


def summarize_fixes() -> dict:
    """Write smallest_fixes.outcome_E40_c / not_converged from the committed candidates (no solving)."""
    res = json.loads(RESULTS_PATH.read_text(encoding="utf-8"))
    sf = res["smallest_fixes"]
    cands = sf["candidates"]
    nc = {}
    for name, c in cands.items():
        if c.get("converged") is not True or c["h_at_peak"] > 0.05:
            if c.get("converged") is None:
                why = "single mesh (no two-density check)"
            elif c.get("converged") is False:
                why = f"two densities differ {c['change_pct']} % (peak moved toward the unfilleted z = 0 step)"
            else:
                why = f"peak moved off the refined arc: h {c['h_at_peak']} mm at the peak (> 0.05)"
            nc[name] = {"why": why, "h1_root_MPa_indicative": c["spots"]["cam_h1_boss_root"]["stress_MPa"],
                        "peak_vm_MPa_indicative": c["peak_vm_MPa"]}
    sf["not_converged"] = nc

    def passes(c):
        return (c.get("converged") is True and c["h_at_peak"] <= 0.05 and c["peak_vm_MPa"] <= SY_7075_MPA
                and c["spots"]["cam_h1_boss_root"]["stress_MPa"] <= SY_7075_MPA
                and c["spots"]["cam_post_root"]["stress_MPa"] <= SY_7075_MPA)

    passing = [n for n, c in cands.items() if "_154_E40_" in n and passes(c)]
    sf["fixA_passing"] = passing[0] if passing else None

    base = res["cases"]["shot_154gr_E40_c"]
    base_h1 = base["spots"]["cam_h1_boss_root"]["stress_MPa"]
    a1_name = "fixA_154_E40_h1r055_fine"
    a1 = cands.get(a1_name)
    out = {"passing": sf["fixA_passing"], "baseline_h1_root_MPa": base_h1}
    if a1 is not None and a1.get("converged") is True and a1["h_at_peak"] <= 0.05:
        ratio = a1["spots"]["cam_h1_boss_root"]["stress_MPa"] / base_h1
        br = res["reference_p2_pick_bridge"]["shot_154gr_E35_p2_pick_BAL04"]
        e35 = res["cases"]["shot_154gr_E35_p2_sized"]["spots"]["cam_h1_boss_root"]["stress_MPa"]
        out["smallest_change"] = a1_name
        out["smallest_change_h1_root_MPa"] = a1["spots"]["cam_h1_boss_root"]["stress_MPa"]
        out["smallest_change_peak_vm_MPa"] = a1["peak_vm_MPa"]
        out["smallest_change_margin"] = round(SY_7075_MPA / a1["peak_vm_MPa"], 3)
        out["h1_root_ratio_r055_over_r02"] = round(ratio, 4)
        # linear cam: same geometry, Tp/Ts within 7 % of E40 (c) -> scale the H1 root by the same ratio (assumed linear)
        out["r055_at_154gr_E35_p2_sized_h1_root_MPa_scaled"] = round(e35 * ratio, 1)
        out["r055_at_154gr_E35_p2_pick_h1_root_MPa_scaled"] = round(br["h1_boss_root_MPa"] * ratio, 1)
    out["material_option_Ti64"] = {
        "label": "assumed (handbook Sy, same stresses: the cam is linear and loads are string-driven)",
        "Sy_MPa": SY_TI64_MIN_MPA,
        "margin_154gr_E40_c_baseline_geometry": round(SY_TI64_MIN_MPA / base["peak_vm_MPa"], 3),
        "margin_dry_EA300_elastic": round(SY_TI64_MIN_MPA / res["cases"]["dry_fire_EA300_b_elastic"]["peak_vm_MPa"], 3),
        "mass_g": round(sf["baseline_mass"]["mass_g"] * RHO_TI64_OVER_7075, 2),
        "Izz_axle_g_mm2": round(sf["baseline_mass"]["Izz_axle_g_mm2"] * RHO_TI64_OVER_7075, 0),
        "note": "+58 % cam mass and Izz change the shot dynamics (function 5): BAL / DRY-PAST would have to be re-run.",
    }
    sf["outcome_E40_c"] = out
    res["smallest_fixes"] = sf
    RESULTS_PATH.write_text(json.dumps(res, indent=1), encoding="utf-8", newline="\n")
    print(json.dumps({"not_converged": nc, "outcome_E40_c": out}, indent=1), flush=True)
    return res


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--stage", choices=["probe", "main", "fixes", "fixes2", "fixes_summary"], default="main")
    ap.add_argument("--where", choices=["winder", "local"], default="winder")
    args = ap.parse_args()
    lcs = get_load_cases()
    if args.stage == "probe":
        out = run_probe(lcs, where=args.where)
        print(json.dumps(out["sharp_corner_divergence"], indent=1), flush=True)
    elif args.stage == "fixes":
        run_fixes(lcs, where=args.where)
        summarize_fixes()
    elif args.stage == "fixes2":
        run_fixes2(lcs, where=args.where)
    elif args.stage == "fixes_summary":
        summarize_fixes()
    else:
        run_main(lcs, where=args.where)


if __name__ == "__main__":
    main()
