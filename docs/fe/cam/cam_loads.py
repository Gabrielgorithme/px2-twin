"""Load cases, exact sim cord directions, and frame-B face selectors for FE-CAM."""

from __future__ import annotations

import json
import math
from pathlib import Path

import numpy as np

from tools import fe
from .cam_geom import (
    AXLE_B,
    BORE_R,
    H1_C_PART,
    H1_FIXED_PT_PART,
    POST_C_PART,
    POST_THROAT_PART,
    REPO,
    T_PART_TO_B,
    Z_AXIS_B,
    part_to_B,
    vec_part_to_B,
)

Z_B0 = float(T_PART_TO_B[2])
POST_C_B = part_to_B([POST_C_PART[0], POST_C_PART[1], 0.0])
H1_C_B = part_to_B([H1_C_PART[0], H1_C_PART[1], 0.0])

# Primary track geometric arc centers & radii on nominal CAD pitch (part frame, mm)
R10_C_PART = np.array([0.4394, -22.5068], dtype=float)
R33_C_PART = np.array([0.4394, 0.4932], dtype=float)
R6_C_PART = np.array([-26.5606, 7.3720], dtype=float)
R8_C_PART = H1_C_PART.copy()

# Nominal (d=0) post cord directions toward their fixed throat points
U_P_POST_PART = np.append(POST_THROAT_PART - POST_C_PART, 0.0)
U_P_POST_PART /= np.linalg.norm(U_P_POST_PART)
U_P_POST_B = vec_part_to_B(U_P_POST_PART)

U_S_POST_PART = np.append(H1_FIXED_PT_PART - H1_C_PART, 0.0)
U_S_POST_PART /= np.linalg.norm(U_S_POST_PART)
U_S_POST_B = vec_part_to_B(U_S_POST_PART)

# Minimal support patch centers away from bore & loaded roots (part frame)
ANTIROT_PATCH_PART = [-13.5, -24.5, 0.0]   # unloaded outer flat z=0 face (~3 mm clear of R33 groove)
AXIAL_PATCH_PART = [0.0, 8.0, -4.2]       # bottom face away from bore & shear-out


def _post_to_circle_tangent(c_post: np.ndarray, c_circ: np.ndarray, r_eff: float, side: int) -> tuple[float, np.ndarray]:
    """Compute tangent angle (deg, part frame) and unit departure vector from c_post to circle (c_circ, r_eff)."""
    d = c_post - c_circ
    L = float(np.linalg.norm(d))
    ang_c = math.atan2(d[1], d[0])
    ang_t = ang_c + side * math.acos(min(1.0, r_eff / L))
    if side < 0:
        # CW wrap: tangent along (sin a, -cos a)
        u = np.array([math.sin(ang_t), -math.cos(ang_t), 0.0], dtype=float)
    else:
        # CCW wrap: tangent along (-sin a, cos a)
        u = np.array([-math.sin(ang_t), math.cos(ang_t), 0.0], dtype=float)
    u /= np.linalg.norm(u)
    return math.degrees(ang_t) % 360.0, u


def box_part_to_B(lo_part, hi_part, **kw) -> dict:
    """Convert an axis-aligned part-frame box to a frame-B bounding box (covers rotated box corners)."""
    xs = [lo_part[0], hi_part[0]]
    ys = [lo_part[1], hi_part[1]]
    zs = [lo_part[2], hi_part[2]]
    corners = np.array([[x, y, z] for x in xs for y in ys for z in zs], dtype=float)
    cb = part_to_B(corners)
    return fe.box(cb.min(0).tolist(), cb.max(0).tolist(), **kw)


def bore_selectors() -> tuple[dict, dict]:
    """(full Ø10 bore, midplane z_part in [-1.2, 1.2] strip on Ø10 bore)."""
    full = fe.cyl(AXLE_B.tolist(), Z_AXIS_B.tolist(), BORE_R, tol=0.20, centroid=True)
    mid = fe.cyl(
        AXLE_B.tolist(),
        Z_AXIS_B.tolist(),
        BORE_R,
        tol=0.20,
        box=[[-200.0, -200.0, Z_B0 - 1.2], [200.0, 200.0, Z_B0 + 1.2]],
        centroid=True,
    )
    return full, mid


def post_groove_selector(post_r: float = 4.0) -> dict:
    return fe.cyl(
        POST_C_B.tolist(),
        Z_AXIS_B.tolist(),
        float(post_r) - 0.78,
        tol=0.76,
        box=[[-200.0, -200.0, Z_B0 + 0.62], [200.0, 200.0, Z_B0 + 3.58]],
    )


def h1_groove_selector(h1_r: float = 8.0) -> dict:
    return fe.cyl(
        H1_C_B.tolist(),
        Z_AXIS_B.tolist(),
        float(h1_r) - 0.78,
        tol=0.76,
        box=[[-200.0, -200.0, Z_B0 - 3.58], [200.0, 200.0, Z_B0 - 0.62]],
    )


def _arc_groove_loads(
    c_part: np.ndarray | tuple[float, float],
    r_cad_pitch: float,
    r_groove_mid: float,
    a_start_deg: float,
    a_end_deg: float,
    T: float,
    z_lo: float,
    z_hi: float,
    *,
    cw: bool,
    n_bins: int,
    u_start_B: np.ndarray | None = None,
    u_end_B: np.ndarray | None = None,
) -> list[dict]:
    """Split a circular groove arc [a_start_deg, a_end_deg] into sub-arcs, each loaded by exact belt force T*(u_b - u_a)."""
    edges = np.linspace(a_start_deg, a_end_deg, n_bins + 1)
    c_B = part_to_B([float(c_part[0]), float(c_part[1]), 0.0])
    z_mid = 0.5 * (z_lo + z_hi)
    out = []
    for k in range(n_bins):
        aa, ab = float(edges[k]), float(edges[k + 1])
        if k == 0 and u_start_B is not None:
            ua = u_start_B
        elif cw:
            ua = vec_part_to_B([math.sin(math.radians(aa)), -math.cos(math.radians(aa)), 0.0])
        else:
            ua = vec_part_to_B([-math.sin(math.radians(aa)), math.cos(math.radians(aa)), 0.0])
        if k == n_bins - 1 and u_end_B is not None:
            ub = u_end_B
        elif cw:
            ub = vec_part_to_B([math.sin(math.radians(ab)), -math.cos(math.radians(ab)), 0.0])
        else:
            ub = vec_part_to_B([-math.sin(math.radians(ab)), math.cos(math.radians(ab)), 0.0])
        F_seg = T * (ub - ua)

        n_sub = max(1, int(math.ceil(abs(ab - aa) / 15.0)))
        sub_angs = np.linspace(aa, ab, n_sub + 1)
        sels = []
        for j in range(n_sub):
            aj = math.radians(0.5 * (sub_angs[j] + sub_angs[j + 1]))
            px = float(c_part[0]) + r_groove_mid * math.cos(aj)
            py = float(c_part[1]) + r_groove_mid * math.sin(aj)
            pb = part_to_B([px, py, z_mid])
            rad_ball = max(1.8, 0.65 * abs(math.radians(sub_angs[j + 1] - sub_angs[j])) * r_groove_mid + 1.2)
            sels.append(
                fe.cyl(
                    c_B.tolist(),
                    Z_AXIS_B.tolist(),
                    r_cad_pitch - 0.78,
                    tol=0.78,
                    ball=[float(pb[0]), float(pb[1]), float(pb[2]), float(rad_ball)],
                    box=[[-200.0, -200.0, Z_B0 + z_lo], [200.0, 200.0, Z_B0 + z_hi]],
                    centroid=True,
                )
            )
        out.append(fe.force(sels, F_seg.tolist()))
    return out


def r11_wrapped_loads(Ts: float, a_s_deg: float, u_s_free_part: list[float], r_cable_mm: float = 11.0) -> list[dict]:
    """Split R11 cable wrap [a0, a_s_deg] into sub-arcs with exact belt forces from post tangent to u_s_free."""
    a0, u_s_post_part = _post_to_circle_tangent(H1_C_PART, np.zeros(2), r_cable_mm, side=+1)
    u_s_post_B = vec_part_to_B(u_s_post_part)
    u_s_free_B = vec_part_to_B(u_s_free_part)
    u_s_free_B /= np.linalg.norm(u_s_free_B)
    n_bins = max(2, int(math.ceil((a_s_deg - a0) / 30.0)))
    return _arc_groove_loads(
        (0.0, 0.0),
        11.0,
        9.5,
        a0,
        a_s_deg,
        Ts,
        -3.60,
        -0.60,
        cw=False,
        n_bins=n_bins,
        u_start_B=u_s_post_B,
        u_end_B=u_s_free_B,
    )


def primary_wrapped_loads(Tp: float, u_p_free_part: list[float], d_prim_mm: float = 0.0) -> list[dict]:
    """Split primary track wrap (R10 dead-end -> R33 -> R6 -> R8 H1 hub) into exact circular-arc belt forces."""
    a_r10_start, u_p_post_part = _post_to_circle_tangent(POST_C_PART, R10_C_PART, 10.0 - d_prim_mm, side=-1)
    u_p_post_B = vec_part_to_B(u_p_post_part)

    up = np.array(u_p_free_part[:2], dtype=float)
    up /= np.linalg.norm(up)
    a_r8_end = math.degrees(math.atan2(up[0], -up[1]))
    if a_r8_end > 132.079:
        a_r8_end -= 360.0
    u_p_free_B = vec_part_to_B(u_p_free_part)
    u_p_free_B /= np.linalg.norm(u_p_free_B)

    return [
        *_arc_groove_loads(R10_C_PART, 10.0, 8.5, a_r10_start, 270.0, Tp, 0.60, 3.60, cw=True, n_bins=3, u_start_B=u_p_post_B),
        *_arc_groove_loads(R33_C_PART, 33.0, 31.5, 270.0, 180.0, Tp, 0.60, 3.60, cw=True, n_bins=4),
        *_arc_groove_loads(R6_C_PART, 6.0, 4.5, 180.0, 132.079, Tp, 0.60, 3.60, cw=True, n_bins=2),
        *_arc_groove_loads(
            R8_C_PART,
            8.0,
            6.5,
            132.079,
            a_r8_end,
            Tp,
            0.60,
            3.60,
            cw=True,
            n_bins=max(1, int(math.ceil(abs(132.079 - a_r8_end) / 30.0))),
            u_end_B=u_p_free_B,
        ),
    ]


def _case_moments(Tp: float, Ts: float, u_p_part: list[float], u_s_part: list[float], d_prim_mm: float, r_cable_mm: float) -> dict:
    up = np.array(u_p_part[:2], dtype=float)
    up /= np.linalg.norm(up)
    a_r8_end = math.degrees(math.atan2(up[0], -up[1]))
    if a_r8_end > 132.079:
        a_r8_end -= 360.0
    r8_eff = 8.0 - d_prim_mm
    t_p_eff = R8_C_PART + r8_eff * np.array([math.cos(math.radians(a_r8_end)), math.sin(math.radians(a_r8_end))])
    Mp = float(Tp * (t_p_eff[0] * up[1] - t_p_eff[1] * up[0]))

    us = np.array(u_s_part[:2], dtype=float)
    us /= np.linalg.norm(us)
    # CCW departure from cable circle of radius r_cable_mm gives exact lever arm +r_cable_mm
    a_s_eff = math.degrees(math.atan2(-us[0], us[1])) % 360.0
    t_s_eff = r_cable_mm * np.array([math.cos(math.radians(a_s_eff)), math.sin(math.radians(a_s_eff))])
    Ms = float(Ts * (t_s_eff[0] * us[1] - t_s_eff[1] * us[0]))
    return {
        "physical_Mp_Nmm": round(Mp, 2),
        "physical_Ms_Nmm": round(Ms, 2),
        "physical_Mz_Nmm": round(Mp + Ms, 2),
        "r_cable_mm": float(r_cable_mm),
        "d_prim_mm": float(d_prim_mm),
    }


def get_load_cases() -> dict[str, dict]:
    """Return exact simulated load cases and cord directions from existing twin sims (never re-derived)."""
    from px2_twin.core.cad_import import load_snapshot
    from px2_twin.sims.draw_force.sim import DrawForceSim, _primary_wrap, _secondary_wrap
    from px2_twin.sims.string_opt.build_pick import cam_polylines_d
    from px2_twin.twin import build

    defn = build.load_definition("p2_sized")
    design = build.build_design(defn)
    cad = load_snapshot()
    polys = build.cam_polylines(defn, design)
    seats = build.string_seats(defn)

    df_out, _, probes, _ = DrawForceSim()._solve(
        design,
        cad,
        probe_string_xs=[defn["latched_x_B"]["value"]],
        length_kink_y=defn["length_kink_y"]["value"],
        cam_polylines=polys,
        points_seat=seats["nut"].kink,
        hook_seat=seats["sliders"].kink,
    )

    def _pose_dirs(pt_dict: dict, is_brace: bool, use_polys=polys, kink_y=seats["nut"].kink_y_B, kink_r=seats["nut"].kink_r_mm) -> dict:
        ax = np.array(pt_dict["axle_xy"], float)
        phi = float(pt_dict["phi_deg"])
        c, s = math.cos(math.radians(phi)), math.sin(math.radians(phi))
        R_b2cam = np.array([[c, s], [-s, c]])
        sc = _secondary_wrap(*use_polys[1], np.array(cad.secondary_post_B), ax, phi)
        sx = None if is_brace else float(pt_dict["string_x_B"]) + kink_r
        pr = _primary_wrap(*use_polys[0], kink_y, kink_r, ax, phi, sx)
        u_p_cam = R_b2cam @ pr["u"]
        u_s_cam = R_b2cam @ sc["u"]
        t_p_cam = R_b2cam @ (pr["t"] - ax)
        t_s_cam = R_b2cam @ (sc["t"] - ax)
        a_s_deg = math.degrees(math.atan2(t_s_cam[1], t_s_cam[0])) % 360.0
        return {
            "phi_deg": phi,
            "t_p_part": [float(t_p_cam[0]), float(t_p_cam[1]), 2.1],
            "u_p_part": [float(u_p_cam[0]), float(u_p_cam[1]), 0.0],
            "u_s_part": [float(u_s_cam[0]), float(u_s_cam[1]), 0.0],
            "a_s_deg": float(a_s_deg),
        }

    lat_pt = probes[0].model_dump()
    lat_dirs = _pose_dirs(lat_pt, is_brace=False)
    brace_pt = df_out.brace.model_dump()
    brace_dirs_sized = _pose_dirs(brace_pt, is_brace=True)
    p_pick = cam_polylines_d(0.25)
    brace_dirs_pick = _pose_dirs(brace_pt, is_brace=True, use_polys=p_pick, kink_y=3.5236, kink_r=1.5)

    # DRY-PAST (b) poses and peak loads (p2_pick, nominal d_prim=0.0, r_cable=11.0)
    dp_b = json.loads((REPO / "docs" / "twin" / "DRY-PAST" / "dry_past.json").read_text(encoding="utf-8"))["cases"]["b"]
    dp_poses = dp_b["poses"]

    def _dry_dirs(pk_dict: dict) -> dict:
        b_target = float(pk_dict["Tp"]["beta_mm"])
        pose = min(dp_poses, key=lambda q: abs(q["beta_mm"] - b_target))
        ax = np.array(pose["axle_xy"], float)
        phi = float(pose["phi_deg"])
        c, s = math.cos(math.radians(phi)), math.sin(math.radians(phi))
        R_b2cam = np.array([[c, s], [-s, c]])
        sc = _secondary_wrap(*p_pick[1], np.array(cad.secondary_post_B), ax, phi)
        t_s_cam = R_b2cam @ (sc["t"] - ax)
        u_s_cam = R_b2cam @ sc["u"]
        a_s_deg = math.degrees(math.atan2(t_s_cam[1], t_s_cam[0])) % 360.0
        pr = _primary_wrap(*p_pick[0], 1.25, 1.5, ax, phi, None)
        u_p_cam = R_b2cam @ pr["u"]
        t_p_cam = R_b2cam @ (pr["t"] - ax)
        return {
            "phi_deg": phi,
            "beta_mm": float(pose["beta_mm"]),
            "t_p_part": [float(t_p_cam[0]), float(t_p_cam[1]), 2.1],
            "u_p_part": [float(u_p_cam[0]), float(u_p_cam[1]), 0.0],
            "u_s_part": [float(u_s_cam[0]), float(u_s_cam[1]), 0.0],
            "a_s_deg": float(a_s_deg),
        }

    ea300_pk = dp_b["runs"]["solved EA 300"]["peaks"]
    ea1200_pk = dp_b["runs"]["solved EA 1200"]["peaks"]
    ea300_dirs = _dry_dirs(ea300_pk)
    ea1200_dirs = _dry_dirs(ea1200_pk)

    # AS-SIZE-FE (c) E40 loads (nominal d_prim=0.0, r_cable=11.0)
    as_xcheck = json.loads((REPO / "docs" / "as_size_fe" / "hand_xcheck.json").read_text(encoding="utf-8"))
    c_154 = as_xcheck["loads"]["cases"]["154 gr E40"]

    raw = {
        "latched_E35_p2_sized": {
            "label": "simulated (p2_sized draw_force nut seat, E 35 GPa)",
            "case_group": "latched",
            "Tp_N": float(lat_pt["Tp_N"]),
            "Ts_N": float(lat_pt["Ts_N"]),
            "axle_sim_N": float(math.hypot(lat_pt["Fx_N"], lat_pt["Fy_N"])),
            "_d_prim": 0.164,
            "_r_cable": 10.621,
            **lat_dirs,
        },
        "latched_E40_p2_sized": {
            "label": "simulated (p2_sized latched x40/35, E 40 GPa)",
            "case_group": "latched",
            "Tp_N": float(lat_pt["Tp_N"]) * 40.0 / 35.0,
            "Ts_N": float(lat_pt["Ts_N"]) * 40.0 / 35.0,
            "axle_sim_N": float(math.hypot(lat_pt["Fx_N"], lat_pt["Fy_N"])) * 40.0 / 35.0,
            "_d_prim": 0.164,
            "_r_cable": 10.621,
            **lat_dirs,
        },
        "shot_154gr_E35_p2_sized": {
            "label": "simulated (STR-MODEL p2_sized 154 gr peak, E 35 GPa, EA 222.5 kN)",
            "case_group": "shot_peak",
            "Tp_N": 617.0,
            "Ts_N": 1245.0,
            "axle_sim_N": 1633.0,
            "_d_prim": 0.164,
            "_r_cable": 10.621,
            **brace_dirs_sized,
        },
        "shot_154gr_E40_c": {
            "label": "simulated (AS-SIZE-FE setting c 154 gr peak, E 40 GPa)",
            "case_group": "shot_peak",
            "Tp_N": float(c_154["Tp"]),
            "Ts_N": float(c_154["Ts"]),
            "axle_sim_N": float(c_154["axle"]),
            "_d_prim": 0.0,
            "_r_cable": 11.0,
            **brace_dirs_pick,
        },
        "dry_fire_EA300_b": {
            "label": "simulated (DRY-PAST case b EA 300 kN, E 35 GPa)",
            "case_group": "dry_fire",
            "Tp_N": float(ea300_pk["Tp"]["N"]),
            "Ts_N": float(ea300_pk["Ts"]["N"]),
            "axle_sim_N": float(ea300_pk["pin"]["N"]),
            "cam_strings_sim_N": float(ea300_pk["cam"]["N"]),
            "_d_prim": 0.0,
            "_r_cable": 11.0,
            **ea300_dirs,
        },
        "dry_fire_EA1200_b": {
            "label": "simulated (DRY-PAST case b EA 1200 kN, E 35 GPa)",
            "case_group": "dry_fire",
            "Tp_N": float(ea1200_pk["Tp"]["N"]),
            "Ts_N": float(ea1200_pk["Ts"]["N"]),
            "axle_sim_N": float(ea1200_pk["pin"]["N"]),
            "cam_strings_sim_N": float(ea1200_pk["cam"]["N"]),
            "_d_prim": 0.0,
            "_r_cable": 11.0,
            **ea1200_dirs,
        },
    }
    for lc in raw.values():
        dp = lc.pop("_d_prim")
        rc = lc.pop("_r_cable")
        lc.update(_case_moments(lc["Tp_N"], lc["Ts_N"], lc["u_p_part"], lc["u_s_part"], dp, rc))
    return raw


def build_loads_list(
    lc: dict,
    mode: str = "full_wrapped",
    *,
    include_rot_inertia: bool | None = None,
    post_r: float = 4.0,
    h1_r: float = 8.0,
) -> tuple[list[dict], np.ndarray]:
    """Build tools/fe loads list in frame B and return (loads_list, target_total_F_B)."""
    Tp = float(lc["Tp_N"])
    Ts = float(lc["Ts_N"])
    d_prim = float(lc.get("d_prim_mm", 0.0))
    r_cable = float(lc.get("r_cable_mm", 11.0))

    u_p_free_B = vec_part_to_B(lc["u_p_part"])
    u_p_free_B /= np.linalg.norm(u_p_free_B)
    u_s_free_B = vec_part_to_B(lc["u_s_part"])
    u_s_free_B /= np.linalg.norm(u_s_free_B)
    target_F_B = Tp * u_p_free_B + Ts * u_s_free_B

    if mode == "post_only":
        loads = [
            fe.bearing(post_groove_selector(post_r), (Tp * U_P_POST_B).tolist()),
            fe.bearing(h1_groove_selector(h1_r), (Ts * U_S_POST_B).tolist()),
        ]
        return loads, Tp * U_P_POST_B + Ts * U_S_POST_B

    _, u_p_post_part = _post_to_circle_tangent(POST_C_PART, R10_C_PART, 10.0 - d_prim, side=-1)
    _, u_s_post_part = _post_to_circle_tangent(H1_C_PART, np.zeros(2), r_cable, side=+1)
    u_p_post_B = vec_part_to_B(u_p_post_part)
    u_s_post_B = vec_part_to_B(u_s_post_part)

    loads = [
        fe.bearing(post_groove_selector(post_r), (Tp * u_p_post_B).tolist()),
        *primary_wrapped_loads(Tp, lc["u_p_part"], d_prim_mm=d_prim),
        fe.bearing(h1_groove_selector(h1_r), (Ts * u_s_post_B).tolist()),
        *r11_wrapped_loads(Ts, lc["a_s_deg"], lc["u_s_part"], r_cable_mm=r_cable),
    ]
    if include_rot_inertia is None:
        include_rot_inertia = lc.get("case_group") in ("shot_peak", "dry_fire")
    if include_rot_inertia:
        phys_mz = float(lc.get("physical_Mz_Nmm", 0.0))
        if abs(phys_mz) > 1e-6:
            loads.append(fe.rot_inertia(AXLE_B.tolist(), Z_AXIS_B.tolist(), -phys_mz))
    return loads, target_F_B


def build_fix_list(mode: str = "frictionless_pin") -> list[dict]:
    """Support conditions on the Ø10 bore.

    - frictionless_pin (default): true frictionless radial pin (cyl x on bore, NO bore tangential lock)
      plus minimal disjoint anti-rotation (cyl y on outer R33 flat z=0) and axial lock (cyl z on bottom face).
    - bonded_tangential_bore: diagnostic comparison only (fix cyl x, y on full bore + mid-bore z).
    - clamped_bore: rigid clamp (post_only sensitivity check).
    """
    full_bore, mid_bore = bore_selectors()
    if mode == "clamped_bore":
        return [fe.fix(full_bore, "xyz")]
    if mode == "bonded_tangential_bore":
        return [
            fe.fix(full_bore, "x", cyl=[AXLE_B.tolist(), Z_AXIS_B.tolist()]),
            fe.fix(full_bore, "y", cyl=[AXLE_B.tolist(), Z_AXIS_B.tolist()]),
            fe.fix(mid_bore, "z", cyl=[AXLE_B.tolist(), Z_AXIS_B.tolist()]),
        ]
    anti_rot = fe.ball(part_to_B(ANTIROT_PATCH_PART).tolist(), 1.6, normal=(vec_part_to_B([0.0, 0.0, -1.0])).tolist(), centroid=True)
    axial_pt = fe.ball(part_to_B(AXIAL_PATCH_PART).tolist(), 1.6, normal=(vec_part_to_B([0.0, 0.0, -1.0])).tolist(), centroid=True)
    return [
        fe.fix(full_bore, "x", cyl=[AXLE_B.tolist(), Z_AXIS_B.tolist()]),
        fe.fix(anti_rot, "y", cyl=[AXLE_B.tolist(), Z_AXIS_B.tolist()]),
        fe.fix(axial_pt, "z", cyl=[AXLE_B.tolist(), Z_AXIS_B.tolist()]),
    ]
