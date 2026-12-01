"""STR-09: the draw curve at full draw, at the latched position and at the rear stop, per string holder.

Usage (from the repo root, about 4 min on Winder, one process):
    python -m px2_twin.sims.string_opt.positions [--out docs/strings]

Writes <out>/positions_metrics.json, <out>/overtravel_curve_E35.csv and <out>/nut_hold_curve_E35.csv.
Read-only on presets and snapshots.

Positions (frame B, "string x" as defined in docs/strings/baseline.md section 8.1):
- full draw: draw_force's own full draw, CAD Load pose kink arc centre x - string radius (-183.643);
- latched: latch_contact's string centre in its last pull_away frame, holder "nut" (-183.126);
- rear stop: latch_contact's string centre in its rear_stop frame (-185.440, rear pin at carriage.rear_stop_x_B);
- rear stop, hx seat: carriage.rear_stop_x_B + carriage.hx (-186.320), where carriage_statics puts the hook
  seat. The two rear-stop values differ by the seat offset TRIG-13 is to settle (open).
The latched and rear-stop x are read from a live latch_contact run, not copied.

Holders (audit STR-09.1): what holds the string decides where it bends along y, the "kink y" (centre of the
R 1.5 arc of the string centreline). Same string (lengths fixed at the CAD Load pose, kink y 5.352) on:
- cad_load_kink: y 5.352, the kink of the 2026-11-29 CAD Load string. It defines the string length and is the
  holder of draw_force's `points`. No part of the frozen build bends the string there.
- nut_asbuilt: the kink arc of today's CAD Load string, read from data/cad_snapshots/2026-12-01_asbuilt.json
  (3.5236 = NutV2 side face 3.4 + 1.5 corner, R 1.5 arc). The string on the nut: latched.
- nut_frozen_design: the same construction on the frozen design's nut, about 6.5 wide (handoff 3.4): derived.
- hook_inner / hook_mid / hook_outer: the carriage hook plates, plates_sliders.plate_y_band (8.1 to 10.0). The
  bearing edge is not read from the CAD (CAD-11): the band is a bracket, `assumed`, limits are judged on the
  outer face.
"""

from __future__ import annotations

import argparse
import csv
import json
import math
import time
from pathlib import Path

import numpy as np

from px2_twin.core.cad_import import load_snapshot
from px2_twin.core.engine import load_preset
from px2_twin.core.schema import CadSnapshot, DesignSpec
from px2_twin.sims.draw_force.schema import BraceState, DrawForceOutput, DrawPoint
from px2_twin.sims.draw_force.sim import SIM as DRAW_SIM
from px2_twin.sims.string_opt.metrics import CAM_ROTATION_LIMIT_DEG, _axle_load, with_overrides, with_solver

REPO = Path(__file__).resolve().parents[3]
ASBUILT_SNAPSHOT = REPO / "data" / "cad_snapshots" / "2026-12-01_asbuilt.json"

E_RANGE = (30.0, 35.0, 40.0)  # GPa, assumed
HOOK_NOMINAL_N = 517.0  # trigger / carriage sized for (NORTH_STAR section 4)
HOOK_OVERLOAD_N = 600.0
STRAIN_LIMIT_PCT = 1.0  # North Star default
WORK_TOL_J = 0.01  # STR-01 tolerance
NUT_FROZEN_HALF_WIDTH = 3.25  # handoff 3.4: "the nut must narrow to about 6.5 wide (|y| <= 3.25)"

HOOK_HOLDERS = ("hook_inner", "hook_mid", "hook_outer")
NUT_HOLDERS = ("nut_asbuilt", "nut_frozen_design")
POSITIONS = ("full_draw", "latched", "rear_stop", "rear_stop_hx_seat")


def holders(design: DesignSpec, cad: CadSnapshot) -> dict[str, dict]:
    """Kink y of each holder, with where the number comes from."""
    snap = json.loads(ASBUILT_SNAPSHOT.read_text(encoding="utf-8"))
    arc = snap["strings"]["anchors"]["primary"]["kink_arc"]
    nut_face = max(abs(v) for v in snap["y_extents"]["NutV2-1"]["y_levels"])
    y_nut = float(arc["c_B"][1])
    lo, hi = sorted(abs(v) for v in design.plates_sliders.plate_y_band)
    return {
        "cad_load_kink": dict(
            kink_y=float(cad.hook_pin_y_B), provenance="CAD (2026-11-29 Load string, handoff read)",
            what="kink of the CAD Load string of 2026-11-29; defines the string length; holder of draw_force points"),
        "nut_asbuilt": dict(
            kink_y=y_nut, provenance="CAD (2026-12-01_asbuilt.json strings.anchors.primary.kink_arc)",
            what=f"string on today's NutV2, side face {nut_face}: corner at face + 1.5, R 1.5 arc"),
        "nut_frozen_design": dict(
            kink_y=float(NUT_FROZEN_HALF_WIDTH + (y_nut - nut_face)), provenance="derived (handoff 3.4, about 6.5 wide)",
            what="same construction on a nut face at 3.25"),
        "hook_inner": dict(kink_y=float(lo), provenance="assumed (inner face of plates_sliders.plate_y_band)",
                           what="string bent at the inner face of the hook plates: lower end of the bracket"),
        "hook_mid": dict(kink_y=float(0.5 * (lo + hi)), provenance="assumed (middle of the band)",
                         what="middle of the hook plates"),
        "hook_outer": dict(kink_y=float(hi), provenance="assumed (outer face of plates_sliders.plate_y_band)",
                           what="string leaves a flat-backed hook plate at its outer edge: the end limits are judged on"),
    }


def latch_positions(design: DesignSpec, cad: CadSnapshot, df: DrawForceOutput | None = None) -> dict:
    """String x at the rear stop and at the latched position, from a live latch_contact run."""
    from px2_twin.sims.latch_contact.sim import SIM as LATCH_SIM
    from px2_twin.sims.stow_kinematics.sim import SIM as STOW_SIM

    if df is None:
        df, _ = DRAW_SIM.run(design, cad, {})
    sk, _ = STOW_SIM.run(design, cad, {"draw_force": df})
    lc, _ = LATCH_SIM.run(design, cad, {"draw_force": df, "stow_kinematics": sk})
    rear = [f for f in lc.frames if f.phase == "rear_stop"]
    pull = [f for f in lc.frames if f.phase == "pull_away"]
    if not rear or not pull or pull[-1].holder != "nut":
        raise RuntimeError("latch_contact: no rear_stop frame or the nut does not hold the string after pull_away")
    cg = design.carriage
    return dict(
        rear_stop_string_x_B=float(rear[0].string_B[0]),
        rear_stop_string_z_B=float(rear[0].string_B[1]),
        rear_stop_rear_pin_x_B=float(rear[0].rear_pin_B[0]),
        latched_string_x_B=float(pull[-1].string_B[0]),
        latched_string_z_B=float(pull[-1].string_B[1]),
        latched_holder=pull[-1].holder,
        latch_F_string_N=float(lc.F_string_N),
        rear_stop_hx_string_x_B=float(cg.rear_stop_x_B + cg.hx),
        carriage_hx=float(cg.hx),
        carriage_rear_stop_x_B=float(cg.rear_stop_x_B),
        latch_seat_dx=float(rear[0].string_B[0] - rear[0].rear_pin_B[0]),
    )


def primary_track(p: DrawPoint, cad: CadSnapshot) -> dict:
    """Where on the cam's primary track the string leaves it (cam frame).

    The track is the R 33 arc, the flat, then the R 6 corner. On the corner the angle about its centre is given:
    180 deg is where the corner meets the flat. Once the tangent point is on the flat or the R 33 arc the lever
    arm follows another law and the slope of the curve changes (audit STR-09.1 O3).
    """
    rad = math.radians(p.phi_deg)
    c, s = math.cos(rad), math.sin(rad)
    dx = p.primary_tangent_xy[0] - p.axle_xy[0]
    dy = p.primary_tangent_xy[1] - p.axle_xy[1]
    loc = (dx * c + dy * s, -dx * s + dy * c)
    a2 = cad.cam.primary_arcs[1]
    a1 = cad.cam.primary_arcs[0]
    r2 = math.hypot(loc[0] - a2.center[0], loc[1] - a2.center[1])
    r1 = math.hypot(loc[0] - a1.center[0], loc[1] - a1.center[1])
    ang2 = math.degrees(math.atan2(loc[1] - a2.center[1], loc[0] - a2.center[0])) % 360.0
    fl = cad.cam.primary_flat
    y_lo, y_hi = sorted((fl.p0[1], fl.p1[1]))
    if abs(r2 - a2.radius) < 0.02 and min(a2.a0_deg, a2.a1_deg) - 1e-6 <= ang2 <= max(a2.a0_deg, a2.a1_deg) + 0.05:
        seg, to_flat = "R6 corner", max(a2.a0_deg, a2.a1_deg) - ang2
    elif abs(loc[0] - fl.p0[0]) < 0.02 and y_lo - 0.02 <= loc[1] <= y_hi + 0.02:
        seg, to_flat = "flat", 0.0
    elif abs(r1 - a1.radius) < 0.02:
        seg, to_flat = "R33 arc", 0.0
    else:
        seg, to_flat = "unknown", float("nan")
    return dict(segment=seg, corner_angle_deg=ang2 if seg == "R6 corner" else None,
                deg_before_flat=to_flat if seg == "R6 corner" else None, local_xy=[loc[0], loc[1]])


def point_metrics(p: DrawPoint, brace: BraceState, clamp: np.ndarray, cad: CadSnapshot | None = None) -> dict:
    ax = _axle_load(p.draw_mm, p.Fx_N, p.Fy_N, p.axle_xy, p.tip_deg, clamp)
    rot = abs(p.phi_deg - brace.phi_deg)
    m = dict(
        string_x_B=p.string_x_B,
        pin_x_B=p.pin_x_B,
        kink_y_B=p.kink_y_B,
        draw_mm=p.draw_mm,
        hook_N=p.hook_N,  # x force of the string on its holder (hooks or nut), both halves
        U_J=p.U_J,
        U_above_brace_J=p.U_J - brace.U_J,
        strain_bending_pct=p.strain_pct,
        strain_with_membrane_pct=p.strain_total_pct,
        axial_clamp_N=p.axial_clamp_N,
        sigma_bending_MPa=p.sigma_MPa,
        Tp_N=p.Tp_N,
        Ts_N=p.Ts_N,
        axle_F_N=ax.F_N,
        axle_direction_deg=ax.direction_deg,
        axle_axial_N=ax.axial_N,
        axle_transverse_N=ax.transverse_N,
        axle_column_angle_deg=ax.column_angle_deg,
        phi_deg=p.phi_deg,
        cam_rotation_deg=rot,
        cam_rotation_margin_deg=CAM_ROTATION_LIMIT_DEG - rot,
    )
    if cad is not None:
        m["primary_track"] = primary_track(p, cad)
    return m


def curve_with_overtravel(out: DrawForceOutput) -> tuple[np.ndarray, np.ndarray, np.ndarray, np.ndarray]:
    """(string x, draw, hook, U) over points + overtravel_points when both are on one holder (brace row excluded)."""
    pts = list(out.points)
    if out.overtravel_kink_y_B == out.kink_y_B:
        pts += list(out.overtravel_points)
    return (np.array([p.string_x_B for p in pts]), np.array([p.draw_mm for p in pts]),
            np.array([p.hook_N for p in pts]), np.array([p.U_J for p in pts]))


def work_to(out: DrawForceOutput, end: DrawPoint) -> dict:
    """Work on the holder from the first solved point to `end` (trapezoid on the list, `end` appended) vs dU.

    `out` must be a run on one holder (solve_at_string_x with kink_y, or kink_y None up to full draw).
    """
    _, d, f, _ = curve_with_overtravel(out)
    keep = d < end.draw_mm - 1e-9
    d = np.r_[d[keep], end.draw_mm]
    f = np.r_[f[keep], end.hook_N]
    w = float(np.trapezoid(f, d) / 1000.0)
    du = float(end.U_J - out.brace.U_J)
    return dict(work_hook_J=w, dU_J=du, diff_J=w - du, rel=(w - du) / du)


def solve_positions(design: DesignSpec, cad: CadSnapshot, xs: dict[str, float],
                    kink_y: float | None = None) -> tuple[DrawForceOutput, dict]:
    """Whole-system solution at each named string x with the string bent at kink_y (None = CAD Load kink)."""
    names = list(xs)
    out, probes = DRAW_SIM.solve_at_string_x(design, cad, [xs[n] for n in names], kink_y=kink_y)
    clamp = np.array(cad.limb.clamp_B, dtype=float)
    res = {}
    for n, p in zip(names, probes):
        if p is None:
            res[n] = None
            continue
        m = point_metrics(p, out.brace, clamp, cad)
        m["work_from_brace"] = work_to(out, p)
        res[n] = m
    return out, res


def interp_list(out: DrawForceOutput, x: float) -> dict:
    """Values linearly interpolated from the point list at string x (what a lookup such as the cycle contract gets)."""
    sx, d, f, u = curve_with_overtravel(out)
    o = np.argsort(sx)
    return dict(hook_N=float(np.interp(x, sx[o], f[o])), U_J=float(np.interp(x, sx[o], u[o])))


def _limit_rows(e: float, holder: str, pos_name: str, m: dict) -> list[dict]:
    rows = []
    for key, lim, name in (("hook_N", HOOK_NOMINAL_N, "517 N nominal"),
                           ("hook_N", HOOK_OVERLOAD_N, "600 N overload"),
                           ("strain_bending_pct", STRAIN_LIMIT_PCT, "1.0 % strain (bending)"),
                           ("strain_with_membrane_pct", STRAIN_LIMIT_PCT, "1.0 % strain (bending + membrane)"),
                           ("cam_rotation_deg", CAM_ROTATION_LIMIT_DEG, "120 deg cam rotation (assumed)")):
        rows.append(dict(E_GPa=e, holder=holder, position=pos_name, quantity=key, limit_name=name, limit=lim,
                         value=m[key], over=bool(m[key] > lim), excess=m[key] - lim))
    return rows


def main(argv: list[str] | None = None) -> dict:
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", type=Path, default=Path("docs/strings"))
    a = ap.parse_args(argv)

    cad = load_snapshot()
    base = load_preset("frozen_2026_11_29")
    t_all = time.perf_counter()
    hd = holders(base, cad)
    res: dict = {"preset": "frozen_2026_11_29", "snapshot": "2026-11-29_baseline", "provenance": "simulated",
                 "E_provenance": "assumed", "cam_rotation_limit_provenance": "assumed",
                 "hook_kink_y_provenance": "assumed (plate band; bearing edge not read from the CAD, CAD-11)",
                 "limits": {"hook_nominal_N": HOOK_NOMINAL_N, "hook_overload_N": HOOK_OVERLOAD_N,
                            "strain_pct": STRAIN_LIMIT_PCT, "cam_rotation_deg": CAM_ROTATION_LIMIT_DEG},
                 "holders": hd}

    df35, _ = DRAW_SIM.run(base, cad, {})
    res["string"] = dict(
        Lp_mm=df35.Lp_mm, Ls_mm=df35.Ls_mm, length_kink_y_B=df35.string_length_kink_y_B,
        note="Lp is the twin's half length from y = 0 at the CAD Load pose with the kink at y 5.352, plus "
             "delta_Lp (+20): the handoff's 166.50 + 20 per half. Every holder below uses this same string. "
             "The CAD string of today is 164.81 per half (STR-11); not used here.")
    lp = latch_positions(base, cad, df35)
    res["latch_contact_positions"] = lp
    xs = {
        "full_draw": float(df35.points[-1].string_x_B),
        "latched": lp["latched_string_x_B"],
        "rear_stop": lp["rear_stop_string_x_B"],
        "rear_stop_hx_seat": lp["rear_stop_hx_string_x_B"],
    }
    res["positions_string_x_B"] = dict(xs)
    # Audit STR-09.1 O1: the latched x with the nut pivot at the CAD bore (z 16.0, preset frozen_cad_nut_z16, TRIG-14)
    try:
        lp16 = latch_positions(load_preset("frozen_cad_nut_z16"), cad)
        xs["latched_nut_pivot_z16"] = lp16["latched_string_x_B"]
        res["latch_contact_positions_nut_pivot_z16"] = lp16
    except Exception as exc:  # the preset or its latch run is not this task's; report, do not hide
        res["latch_contact_positions_nut_pivot_z16"] = {"error": repr(exc)}
    res["probe_string_x_B"] = dict(xs)

    # 1. E sweep: every holder at every position
    res["E_sweep"] = {}
    outs35: dict[str, DrawForceOutput] = {}
    for e in E_RANGE:
        ek = f"{e:.0f}"
        res["E_sweep"][ek] = {"holders": {}}
        for h, info in hd.items():
            out, pos = solve_positions(with_overrides(base, E_GPa=e), cad, xs,
                                       kink_y=None if h == "cad_load_kink" else info["kink_y"])
            if e == 35.0:
                outs35[h] = out
            res["E_sweep"][ek]["holders"][h] = dict(
                kink_y_B=info["kink_y"], positions=pos,
                brace=dict(x_B=out.brace.x_B, U_J=out.brace.U_J, phi_deg=out.brace.phi_deg, Tp_N=out.brace.Tp_N,
                           Ts_N=out.brace.Ts_N),
                n_points=len(out.points), n_overtravel=len(out.overtravel_points),
                overtravel_note=out.overtravel_note,
                peak_hook_to_full_draw_N=out.peak_hook_N, work_energy_diff_to_full_draw_J=out.work_energy_diff_J)
        H = res["E_sweep"][ek]["holders"]
        nut = H["nut_asbuilt"]["positions"]
        en = dict(
            # The shot: string on the nut at the latched position
            shot_dU_latched_nut_asbuilt_J=nut["latched"]["U_above_brace_J"],
            shot_dU_latched_nut_frozen_design_J=H["nut_frozen_design"]["positions"]["latched"]["U_above_brace_J"],
            nut_force_latched_N=nut["latched"]["hook_N"],  # = dU/dx there (N = mJ/mm)
            first_submission_dU_latched_cad_load_kink_J=H["cad_load_kink"]["positions"]["latched"]["U_above_brace_J"],
            dU_full_draw_cad_load_kink_J=H["cad_load_kink"]["positions"]["full_draw"]["U_above_brace_J"],
        )
        if "latched_nut_pivot_z16" in xs:
            en["shot_dU_latched_nut_asbuilt_pivot_z16_J"] = nut["latched_nut_pivot_z16"]["U_above_brace_J"]
        for h in HOOK_HOLDERS:
            hk = H[h]["positions"]
            for rs in ("rear_stop", "rear_stop_hx_seat"):
                # work of the hooks on the string from brace to the rear stop = limb energy gain on the hooks
                en[f"hand_work_brace_to_{rs}_{h}_J"] = hk[rs]["U_above_brace_J"]
                # what the limbs give back while the carriage runs forward and the string moves onto the nut
                en[f"returned_{rs}_{h}_to_latched_nut_J"] = hk[rs]["U_J"] - nut["latched"]["U_J"]
        res["E_sweep"][ek]["energy"] = en

    # 2. Limits. Rear stop and full-draw x on the hooks (bracket), latched on the nut.
    over = []
    for e in E_RANGE:
        H = res["E_sweep"][f"{e:.0f}"]["holders"]
        for h in HOOK_HOLDERS:
            for pos_name in ("rear_stop", "rear_stop_hx_seat", "full_draw"):
                over += _limit_rows(e, h, pos_name, H[h]["positions"][pos_name])
        for h in NUT_HOLDERS:
            over += _limit_rows(e, h, "latched", H[h]["positions"]["latched"])
    res["limit_table"] = over
    # E at which each force limit is reached (forces scale with E exactly)
    H35 = res["E_sweep"]["35"]["holders"]
    res["E_at_limit_GPa"] = {
        h: {pos: {f"{lim:.0f}_N": lim / H35[h]["positions"][pos]["hook_N"] * 35.0
                  for lim in (HOOK_NOMINAL_N, HOOK_OVERLOAD_N)}
            for pos in ("full_draw", "rear_stop", "rear_stop_hx_seat")}
        for h in HOOK_HOLDERS}
    # sensitivity of the rear-stop hook force to the kink y (per mm of y), E 35
    y_lo, y_hi = hd["hook_inner"]["kink_y"], hd["hook_outer"]["kink_y"]
    res["hook_force_per_mm_kink_y_E35"] = {
        pos: (H35["hook_outer"]["positions"][pos]["hook_N"] - H35["hook_inner"]["positions"][pos]["hook_N"]) / (y_hi - y_lo)
        for pos in ("full_draw", "rear_stop", "rear_stop_hx_seat")}

    # 3. E scaling (forces exactly x E/35, positions and strains E-free), hooks at the outer face
    r35 = H35["hook_outer"]["positions"]["rear_stop"]
    res["E_scaling_rear_stop_hook_outer"] = {}
    for e in E_RANGE:
        r = res["E_sweep"][f"{e:.0f}"]["holders"]["hook_outer"]["positions"]["rear_stop"]
        res["E_scaling_rear_stop_hook_outer"][f"{e:.0f}"] = dict(
            hook_ratio_err=r["hook_N"] / r35["hook_N"] - e / 35.0,
            strain_diff=r["strain_with_membrane_pct"] - r35["strain_with_membrane_pct"])

    # 4. Where the string leaves the cam along the hook-held over-travel (audit O3), engine list (outer face)
    res["overtravel_primary_track_hook_outer"] = [
        dict(string_x_B=p.string_x_B, hook_N=p.hook_N, **primary_track(p, cad)) for p in df35.overtravel_points]

    # 5. Convergence: each solver step halved twice, then all three together (E 35), hooks outer and nut
    variants = {
        "nominal": {},
        "draw_step_0.25": {"draw_step_mm": 0.25},
        "draw_step_0.125": {"draw_step_mm": 0.125},
        "rk4_120": {"elastica_rk4_steps": 120},
        "rk4_240": {"elastica_rk4_steps": 240},
        "cam_poly_0.0125": {"cam_polyline_step_mm": 0.0125},
        "cam_poly_0.00625": {"cam_polyline_step_mm": 0.00625},
        "all_coarse_x2": {"draw_step_mm": 1.0, "elastica_rk4_steps": 30, "cam_polyline_step_mm": 0.05},
        "all_half": {"draw_step_mm": 0.25, "elastica_rk4_steps": 120, "cam_polyline_step_mm": 0.0125},
        "all_quarter": {"draw_step_mm": 0.125, "elastica_rk4_steps": 240, "cam_polyline_step_mm": 0.00625},
    }
    keys = ("hook_N", "U_above_brace_J", "strain_bending_pct", "strain_with_membrane_pct", "Tp_N", "Ts_N",
            "axle_F_N", "cam_rotation_deg")
    conv = {}
    for name, sv in variants.items():
        row = {}
        for h in ("hook_outer", "nut_asbuilt"):
            out, pos = solve_positions(with_solver(base, **sv), cad, xs, kink_y=hd[h]["kink_y"])
            row[h] = {}
            for pn in POSITIONS:
                row[h][pn] = {k: pos[pn][k] for k in keys}
                row[h][pn]["work_minus_dU_J"] = pos[pn]["work_from_brace"]["diff_J"]
                row[h][pn]["list_interp"] = interp_list(out, xs[pn])
            row[h]["n_points"] = len(out.points)
            row[h]["n_overtravel"] = len(out.overtravel_points)
        conv[name] = row
    res["convergence"] = conv

    # 6. The nut-held curve around the latched position, for BAL (latched x is an input: TRIG-13, TRIG-14)
    nut_xs = {f"{x:.3f}": x for x in np.round(np.arange(-181.0, -186.01, -0.25), 3)}
    out_n, pos_n = solve_positions(base, cad, nut_xs, kink_y=hd["nut_asbuilt"]["kink_y"])
    res["nut_hold_curve_E35"] = [
        dict(string_x_B=m["string_x_B"], nut_force_N=m["hook_N"], U_above_brace_J=m["U_above_brace_J"],
             strain_bending_pct=m["strain_bending_pct"], strain_with_membrane_pct=m["strain_with_membrane_pct"])
        for m in pos_n.values() if m is not None]
    print(f"positions: {time.perf_counter() - t_all:.0f} s (not written to the JSON: rerun stays bit-identical, audit STR-01.1 O8)")

    a.out.mkdir(parents=True, exist_ok=True)
    (a.out / "positions_metrics.json").write_text(json.dumps(res, indent=1), encoding="utf-8")
    cols = ["kink_y_B", "draw_mm", "string_x_B", "pin_x_B", "hook_N", "Tp_N", "Ts_N", "Fx_N", "Fy_N", "phi_deg",
            "strain_pct", "strain_total_pct", "axial_clamp_N", "U_J"]
    with open(a.out / "overtravel_curve_E35.csv", "w", newline="", encoding="utf-8") as fh:
        w = csv.writer(fh)
        w.writerow(["holder"] + cols)

        def row(holder: str, p: DrawPoint) -> None:
            w.writerow([holder, round(p.kink_y_B, 4), round(p.draw_mm, 3), round(p.string_x_B, 3), round(p.pin_x_B, 3),
                        round(p.hook_N, 3), round(p.Tp_N, 3), round(p.Ts_N, 3), round(p.Fx_N, 3), round(p.Fy_N, 3),
                        round(p.phi_deg, 3), round(p.strain_pct, 5), round(p.strain_total_pct, 5),
                        round(p.axial_clamp_N, 3), round(p.U_J, 5)])

        row("cad_load_kink (points[-1])", df35.points[-1])
        for p in df35.overtravel_points:  # the engine's list: hooks, outer face
            row("hook_outer (overtravel_points)", p)
        for p in [outs35["hook_inner"].points[-1]] + list(outs35["hook_inner"].overtravel_points):
            row("hook_inner", p)
    with open(a.out / "nut_hold_curve_E35.csv", "w", newline="", encoding="utf-8") as fh:
        w = csv.writer(fh)
        w.writerow(["string_x_B", "nut_force_N", "U_above_brace_J", "strain_pct", "strain_total_pct", "kink_y_B"])
        for r in res["nut_hold_curve_E35"]:
            w.writerow([round(r["string_x_B"], 3), round(r["nut_force_N"], 3), round(r["U_above_brace_J"], 5),
                        round(r["strain_bending_pct"], 5), round(r["strain_with_membrane_pct"], 5),
                        round(hd["nut_asbuilt"]["kink_y"], 4)])
    return res


if __name__ == "__main__":
    r = main()
    for e in ("30", "35", "40"):
        for h, v in r["E_sweep"][e]["holders"].items():
            print(f"E{e} {h} (y {v['kink_y_B']:.4f}): " + "; ".join(
                f"{k} hook {m['hook_N']:.1f} N dU {m['U_above_brace_J']:.3f} J "
                f"eps {m['strain_bending_pct']:.4f}/{m['strain_with_membrane_pct']:.4f} %"
                for k, m in v["positions"].items() if m is not None))
