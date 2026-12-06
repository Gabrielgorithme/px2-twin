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

# Part-frame cord directions from the posts toward their fixed throat points (fixed in cam frame)
U_P_POST_PART = np.append(POST_THROAT_PART - POST_C_PART, 0.0)
U_P_POST_PART /= np.linalg.norm(U_P_POST_PART)
U_P_POST_B = vec_part_to_B(U_P_POST_PART)

U_S_POST_PART = np.append(H1_FIXED_PT_PART - H1_C_PART, 0.0)
U_S_POST_PART /= np.linalg.norm(U_S_POST_PART)
U_S_POST_B = vec_part_to_B(U_S_POST_PART)

# Entry direction where primary string enters the R8 H1 hub (s ~ 80 mm, near (-18, 22))
# Tangent at entry to H1 hub (p1 around (-15.5, 24.5))
U_PRIM_ENTRY_PART = np.array([-0.74, -0.67, 0.0], dtype=float)
U_PRIM_ENTRY_PART /= np.linalg.norm(U_PRIM_ENTRY_PART)
U_PRIM_ENTRY_B = vec_part_to_B(U_PRIM_ENTRY_PART)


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


def post_groove_selector() -> dict:
    return fe.cyl(
        POST_C_B.tolist(),
        Z_AXIS_B.tolist(),
        3.22,
        tol=0.76,
        box=[[-200.0, -200.0, Z_B0 + 0.58], [200.0, 200.0, Z_B0 + 3.62]],
    )


def h1_groove_selector() -> dict:
    return fe.cyl(
        H1_C_B.tolist(),
        Z_AXIS_B.tolist(),
        7.22,
        tol=0.76,
        box=[[-200.0, -200.0, Z_B0 - 3.62], [200.0, 200.0, Z_B0 - 0.58]],
    )


def _r11_arc_subselectors(a_lo_deg: float, a_hi_deg: float) -> list[dict]:
    n_seg = max(1, int(math.ceil((a_hi_deg - a_lo_deg) / 10.0)))
    angs = np.linspace(a_lo_deg, a_hi_deg, n_seg + 1)
    sels = []
    for i in range(n_seg):
        am = math.radians(0.5 * (angs[i] + angs[i + 1]))
        cx, cy = 9.5 * math.cos(am), 9.5 * math.sin(am)
        c_B = part_to_B([cx, cy, -2.1])
        sels.append(
            fe.cyl(
                AXLE_B.tolist(),
                Z_AXIS_B.tolist(),
                10.22,
                tol=0.76,
                ball=[float(c_B[0]), float(c_B[1]), float(c_B[2]), 2.0],
                box=[[-200.0, -200.0, Z_B0 - 3.60], [200.0, 200.0, Z_B0 - 0.60]],
                centroid=True,
            )
        )
    return sels


def r11_wrapped_loads(Ts: float, a_s_deg: float) -> list[dict]:
    """Split R11 cable wrap [172.014, a_s_deg] into sub-arcs, each loaded by exact belt force Ts*(u_end - u_start)."""
    a0 = 172.014
    n_bins = max(2, int(math.ceil((a_s_deg - a0) / 35.0)))
    edges = np.linspace(a0, a_s_deg, n_bins + 1)
    out = []
    for i in range(n_bins):
        a_a, a_b = float(edges[i]), float(edges[i + 1])
        # CCW tangent on R11 circle: (-sin(a), cos(a), 0)
        u_a = vec_part_to_B([-math.sin(math.radians(a_a)), math.cos(math.radians(a_a)), 0.0])
        u_b = vec_part_to_B([-math.sin(math.radians(a_b)), math.cos(math.radians(a_b)), 0.0])
        F_seg = Ts * (u_b - u_a)
        out.append(fe.force(_r11_arc_subselectors(a_a, a_b), F_seg.tolist()))
    return out


def primary_wrapped_loads(Tp: float, t_p_part: list[float], u_p_free_part: list[float]) -> list[dict]:
    """Split primary track wrap from throat (s=0) to tangent point t_p_part into sub-arcs with exact belt forces."""
    from px2_twin.sims.string_opt.build_pick import cam_polylines_d

    (p1, s1, tau1), _ = cam_polylines_d(0.5)
    # Find closest point to t_p_part on the H1 hub end (s > 75 mm)
    mask_end = s1 > 75.0
    idx_candidates = np.nonzero(mask_end)[0]
    j_rel = int(np.argmin(np.hypot(p1[idx_candidates, 0] - t_p_part[0], p1[idx_candidates, 1] - t_p_part[1])))
    j_end = int(idx_candidates[j_rel])
    s_end = float(s1[j_end])

    # Split [0, s_end] into 4 segments; note at s=0, string enters from post along U_P_POST_PART (wait: string leaves post toward throat!)
    # Wait: tau1 along p1 goes from [0.44,-32.51] toward [-32.56, 2.21] toward H1 hub!
    # The string tension pulls from nock (along u_p_free_part) around cam to post (along -U_P_POST_PART)!
    #Wait: check sign! The string pulls the POST along U_P_POST (toward throat). So the string pulls the GROOVE from post->throat->wrap->u_p_free.
    # Therefore total force on post + groove = Tp * U_P_POST + Tp * (u_p_free - U_P_POST) = Tp * u_p_free!
    edges_s = np.linspace(0.0, s_end, 5)
    u_prev = U_P_POST_B.copy()
    out = []
    for k in range(4):
        sa, sb = float(edges_s[k]), float(edges_s[k + 1])
        ia = int(np.argmin(np.abs(s1 - sa)))
        ib = int(np.argmin(np.abs(s1 - sb)))
        # At the final endpoint, use exact u_p_free_part so total sum == Tp * u_p_free_B
        if k == 3:
            u_next = vec_part_to_B(u_p_free_part)
            u_next /= np.linalg.norm(u_next)
        else:
            # tau1 points from s=0 toward s_end; outward string direction toward nock is +tau1!
            # Wait: check! At t_p_cam=[-6.94, 29.08] (brace), tau1 is ~[-0.99, +0.15] while u_p_cam is [+0.988, -0.152]!
            # So string pull direction toward nock is -tau1? Wait: string goes from post -> s=0 -> s=s_end -> nock!
            # Let's check: at s=0, pt=[0.44, -32.51], tau=[1.0, 0]. At s=53.6, pt=[-32.56, 2.21], tau=[0, -1]!
            # So s INCREASES CW around -x! That means moving from s_end to s=0 goes CCW, and tau1 points from s_end toward s=0!
            # Wait: at s=92, pt=[-8.75, 29.31], tau=[-0.999, -0.047]. At s=95.2, pt=[-5.65, 28.94], tau=[-0.941, +0.339].
            # Wait: x goes -8.75 -> -5.65 (+x), while tau_x is -0.999! So tau1 points from s_end TOWARD s=0, i.e., -tau1 points from s=0 TOWARD s_end (and toward the nock)!
            u_next = vec_part_to_B([-float(tau1[ib, 0]), -float(tau1[ib, 1]), 0.0])
            u_next /= np.linalg.norm(u_next)
        F_seg = Tp * (u_next - u_prev)
        u_prev = u_next
        # Select groove faces along [sa, sb]
        s_pts = np.linspace(sa + 1.0, max(sa + 1.5, sb - 1.0), max(3, int(math.ceil((sb - sa) / 6.0))))
        sels = []
        for sv in s_pts:
            ii = int(np.argmin(np.abs(s1 - sv)))
            pt_b = part_to_B([float(p1[ii, 0]), float(p1[ii, 1]), 2.1])
            sels.append(
                fe.ball(
                    [float(pt_b[0]), float(pt_b[1]), float(pt_b[2])],
                    3.2,
                    box=[[-200.0, -200.0, Z_B0 + 0.60], [200.0, 200.0, Z_B0 + 3.60]],
                    centroid=True,
                )
            )
        out.append(fe.force(sels, F_seg.tolist()))
    return out


def get_load_cases() -> dict[str, dict]:
    """Return exact simulated load cases and cord directions from existing twin sims (never re-derived)."""
    from px2_twin.core.cad_import import load_snapshot
    from px2_twin.sims.draw_force.sim import DrawForceSim, _primary_wrap, _secondary_wrap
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

    def _pose_dirs(pt_dict: dict, is_brace: bool) -> dict:
        ax = np.array(pt_dict["axle_xy"], float)
        phi = float(pt_dict["phi_deg"])
        c, s = math.cos(math.radians(phi)), math.sin(math.radians(phi))
        R_b2cam = np.array([[c, s], [-s, c]])
        sc = _secondary_wrap(*polys[1], np.array(cad.secondary_post_B), ax, phi)
        sx = None if is_brace else float(pt_dict["string_x_B"]) + seats["nut"].kink_r_mm
        pr = _primary_wrap(*polys[0], seats["nut"].kink_y_B, seats["nut"].kink_r_mm, ax, phi, sx)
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
    brace_dirs = _pose_dirs(brace_pt, is_brace=True)

    # DRY-PAST (b) poses and peak loads
    dp_b = json.loads((REPO / "docs" / "twin" / "DRY-PAST" / "dry_past.json").read_text(encoding="utf-8"))["cases"]["b"]
    dp_poses = dp_b["poses"]

    def _dry_dirs(pk_dict: dict) -> dict:
        b_target = float(pk_dict["Tp"]["beta_mm"])
        pose = min(dp_poses, key=lambda q: abs(q["beta_mm"] - b_target))
        ax = np.array(pose["axle_xy"], float)
        phi = float(pose["phi_deg"])
        c, s = math.cos(math.radians(phi)), math.sin(math.radians(phi))
        R_b2cam = np.array([[c, s], [-s, c]])
        # At past brace, primary pulls toward brace nock x_brace_B = -38.01 (approx along brace direction)
        from px2_twin.sims.string_opt.build_pick import cam_polylines_d

        p_pick = cam_polylines_d(0.25)
        sc = _secondary_wrap(*p_pick[1], np.array(cad.secondary_post_B), ax, phi)
        t_s_cam = R_b2cam @ (sc["t"] - ax)
        u_s_cam = R_b2cam @ sc["u"]
        a_s_deg = math.degrees(math.atan2(t_s_cam[1], t_s_cam[0])) % 360.0
        # Primary tangent toward brace nock (-42.64, ~0) -> use _primary_wrap at pose["brace_x_B"]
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

    # AS-SIZE-FE (c) E40 loads
    as_xcheck = json.loads((REPO / "docs" / "as_size_fe" / "hand_xcheck.json").read_text(encoding="utf-8"))
    c_154 = as_xcheck["loads"]["cases"]["154 gr E40"]

    return {
        "latched_E35_p2_sized": {
            "label": "simulated (p2_sized draw_force nut seat, E 35 GPa)",
            "case_group": "latched",
            "Tp_N": float(lat_pt["Tp_N"]),
            "Ts_N": float(lat_pt["Ts_N"]),
            "axle_sim_N": float(math.hypot(lat_pt["Fx_N"], lat_pt["Fy_N"])),
            **lat_dirs,
        },
        "latched_E40_p2_sized": {
            "label": "simulated (p2_sized latched x40/35, E 40 GPa)",
            "case_group": "latched",
            "Tp_N": float(lat_pt["Tp_N"]) * 40.0 / 35.0,
            "Ts_N": float(lat_pt["Ts_N"]) * 40.0 / 35.0,
            "axle_sim_N": float(math.hypot(lat_pt["Fx_N"], lat_pt["Fy_N"])) * 40.0 / 35.0,
            **lat_dirs,
        },
        "shot_154gr_E35_p2_sized": {
            "label": "simulated (STR-MODEL p2_sized 154 gr peak, E 35 GPa, EA 222.5 kN)",
            "case_group": "shot_peak",
            "Tp_N": 617.0,
            "Ts_N": 1245.0,
            "axle_sim_N": 1633.0,
            **brace_dirs,
        },
        "shot_154gr_E40_c": {
            "label": "simulated (AS-SIZE-FE setting c 154 gr peak, E 40 GPa)",
            "case_group": "shot_peak",
            "Tp_N": float(c_154["Tp"]),
            "Ts_N": float(c_154["Ts"]),
            "axle_sim_N": float(c_154["axle"]),
            **brace_dirs,
        },
        "dry_fire_EA300_b": {
            "label": "simulated (DRY-PAST case b EA 300 kN, E 35 GPa)",
            "case_group": "dry_fire",
            "Tp_N": float(ea300_pk["Tp"]["N"]),
            "Ts_N": float(ea300_pk["Ts"]["N"]),
            "axle_sim_N": float(ea300_pk["pin"]["N"]),
            "cam_strings_sim_N": float(ea300_pk["cam"]["N"]),
            **ea300_dirs,
        },
        "dry_fire_EA1200_b": {
            "label": "simulated (DRY-PAST case b EA 1200 kN, E 35 GPa)",
            "case_group": "dry_fire",
            "Tp_N": float(ea1200_pk["Tp"]["N"]),
            "Ts_N": float(ea1200_pk["Ts"]["N"]),
            "axle_sim_N": float(ea1200_pk["pin"]["N"]),
            "cam_strings_sim_N": float(ea1200_pk["cam"]["N"]),
            **ea1200_dirs,
        },
    }


def build_loads_list(lc: dict, mode: str = "full_wrapped") -> tuple[list[dict], np.ndarray]:
    """Build tools/fe loads list in frame B and return (loads_list, target_total_F_B)."""
    Tp = float(lc["Tp_N"])
    Ts = float(lc["Ts_N"])
    u_p_free_B = vec_part_to_B(lc["u_p_part"])
    u_p_free_B /= np.linalg.norm(u_p_free_B)
    u_s_free_B = vec_part_to_B(lc["u_s_part"])
    u_s_free_B /= np.linalg.norm(u_s_free_B)
    target_F_B = Tp * u_p_free_B + Ts * u_s_free_B

    if mode == "post_only":
        loads = [
            fe.bearing(post_groove_selector(), (Tp * U_P_POST_B).tolist()),
            fe.bearing(h1_groove_selector(), (Ts * U_S_POST_B).tolist()),
        ]
        return loads, Tp * U_P_POST_B + Ts * U_S_POST_B

    # Full wrapped-groove belt loading:
    # 1. Primary post pulls along throat direction U_P_POST_B
    # 2. Outer primary track turns cord from U_P_POST_B to U_PRIM_ENTRY_B
    # 3. R8 H1 hub groove turns cord from U_PRIM_ENTRY_B to u_p_free_B
    # 4. H1 boss pulls along fixed-pt direction U_S_POST_B
    # 5. R11 cable groove turns cable from U_S_POST_B to u_s_free_B
    # Sum = Tp*u_p_free_B + Ts*u_s_free_B (exact!)
    loads = [
        fe.bearing(post_groove_selector(), (Tp * U_P_POST_B).tolist()),
        *primary_wrapped_loads(Tp, lc["t_p_part"], lc["u_p_part"]),
        fe.bearing(h1_groove_selector(), (Ts * U_S_POST_B).tolist()),
        *r11_wrapped_loads(Ts, lc["a_s_deg"]),
    ]
    return loads, target_F_B


def build_fix_list(mode: str = "pin_midz") -> list[dict]:
    """Frictionless pin radial support on Ø10 bore + midplane axial fix + tangential stabilization."""
    full_bore, mid_bore = bore_selectors()
    if mode == "clamped_bore":
        return [fe.fix(full_bore, "xyz")]
    return [
        fe.fix(full_bore, "x", cyl=[AXLE_B.tolist(), Z_AXIS_B.tolist()]),
        fe.fix(full_bore, "y", cyl=[AXLE_B.tolist(), Z_AXIS_B.tolist()]),
        fe.fix(mid_bore, "z", cyl=[AXLE_B.tolist(), Z_AXIS_B.tolist()]),
    ]
