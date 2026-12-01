"""STR-09: the draw curve at full draw, at the latched position and at the rear stop.

Usage (from the repo root, about 2 min on Winder):
    python -m px2_twin.sims.string_opt.positions [--out docs/strings]

Writes <out>/positions_metrics.json and <out>/overtravel_curve_E35.csv. Read-only on presets and snapshots.

Positions (frame B, "string x" as defined in docs/strings/baseline.md section 8.1):
- full draw: draw_force's own full draw, CAD Load pose hook pin x - pin radius (-183.643 on the frozen preset);
- latched: latch_contact's string centre in its last pull_away frame, holder "nut" (-183.126);
- rear stop: latch_contact's string centre in its rear_stop frame (-185.440, rear pin at carriage.rear_stop_x_B);
- rear stop, hx seat: carriage.rear_stop_x_B + carriage.hx (-186.320), where carriage_statics and draw_force put
  the hook seat. The two rear-stop values differ by the seat offset TRIG-13 is to settle (open).
The latched and rear-stop x are read from a live latch_contact run, not copied.
"""

from __future__ import annotations

import argparse
import csv
import json
import time
from pathlib import Path

import numpy as np

from px2_twin.core.cad_import import load_snapshot
from px2_twin.core.engine import load_preset
from px2_twin.core.schema import CadSnapshot, DesignSpec
from px2_twin.sims.draw_force.schema import BraceState, DrawForceOutput, DrawPoint
from px2_twin.sims.draw_force.sim import SIM as DRAW_SIM
from px2_twin.sims.string_opt.metrics import CAM_ROTATION_LIMIT_DEG, _axle_load, with_overrides, with_solver

E_RANGE = (30.0, 35.0, 40.0)  # GPa, assumed
HOOK_NOMINAL_N = 517.0  # trigger / carriage sized for (NORTH_STAR section 4)
HOOK_OVERLOAD_N = 600.0
STRAIN_LIMIT_PCT = 1.0  # North Star default
WORK_TOL_J = 0.01  # STR-01 tolerance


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


def point_metrics(p: DrawPoint, brace: BraceState, clamp: np.ndarray) -> dict:
    ax = _axle_load(p.draw_mm, p.Fx_N, p.Fy_N, p.axle_xy, p.tip_deg, clamp)
    rot = abs(p.phi_deg - brace.phi_deg)
    return dict(
        string_x_B=p.string_x_B,
        pin_x_B=p.pin_x_B,
        draw_mm=p.draw_mm,
        hook_N=p.hook_N,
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


def curve_with_overtravel(out: DrawForceOutput) -> tuple[np.ndarray, np.ndarray, np.ndarray, np.ndarray]:
    """(string x, draw, hook, U) over points + overtravel_points, draw ascending (brace row excluded, as STR-01)."""
    pts = list(out.points) + list(out.overtravel_points)
    return (np.array([p.string_x_B for p in pts]), np.array([p.draw_mm for p in pts]),
            np.array([p.hook_N for p in pts]), np.array([p.U_J for p in pts]))


def work_to(out: DrawForceOutput, end: DrawPoint) -> dict:
    """Work on the hook from the first solved point to `end` (trapezoid on the list, `end` appended) vs dU."""
    _, d, f, _ = curve_with_overtravel(out)
    keep = d < end.draw_mm - 1e-9
    d = np.r_[d[keep], end.draw_mm]
    f = np.r_[f[keep], end.hook_N]
    w = float(np.trapezoid(f, d) / 1000.0)
    du = float(end.U_J - out.brace.U_J)
    return dict(work_hook_J=w, dU_J=du, diff_J=w - du, rel=(w - du) / du)


def solve_positions(design: DesignSpec, cad: CadSnapshot, xs: dict[str, float]) -> tuple[DrawForceOutput, dict]:
    names = list(xs)
    out, probes = DRAW_SIM.solve_at_string_x(design, cad, [xs[n] for n in names])
    clamp = np.array(cad.limb.clamp_B, dtype=float)
    res = {}
    for n, p in zip(names, probes):
        if p is None:
            res[n] = None
            continue
        m = point_metrics(p, out.brace, clamp)
        m["work_from_brace"] = work_to(out, p)
        res[n] = m
    return out, res


def interp_list(out: DrawForceOutput, x: float) -> dict:
    """Values linearly interpolated from the point list at string x (what a lookup such as the cycle contract gets)."""
    sx, d, f, u = curve_with_overtravel(out)
    o = np.argsort(sx)
    return dict(hook_N=float(np.interp(x, sx[o], f[o])), U_J=float(np.interp(x, sx[o], u[o])))


def main(argv: list[str] | None = None) -> dict:
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", type=Path, default=Path("docs/strings"))
    a = ap.parse_args(argv)

    cad = load_snapshot()
    base = load_preset("frozen_2026_11_29")
    t_all = time.perf_counter()
    res: dict = {"preset": "frozen_2026_11_29", "snapshot": "2026-11-29_baseline", "provenance": "simulated",
                 "E_provenance": "assumed", "cam_rotation_limit_provenance": "assumed",
                 "limits": {"hook_nominal_N": HOOK_NOMINAL_N, "hook_overload_N": HOOK_OVERLOAD_N,
                            "strain_pct": STRAIN_LIMIT_PCT, "cam_rotation_deg": CAM_ROTATION_LIMIT_DEG}}

    df35, _ = DRAW_SIM.run(base, cad, {})
    lp = latch_positions(base, cad, df35)
    res["latch_contact_positions"] = lp
    xs = {
        "full_draw": float(df35.points[-1].string_x_B),
        "latched": lp["latched_string_x_B"],
        "rear_stop": lp["rear_stop_string_x_B"],
        "rear_stop_hx_seat": lp["rear_stop_hx_string_x_B"],
    }
    res["positions_string_x_B"] = xs

    # 1. E sweep at the four positions
    res["E_sweep"] = {}
    for e in E_RANGE:
        out, pos = solve_positions(with_overrides(base, E_GPa=e), cad, xs)
        lat, rs, rh, fd = pos["latched"], pos["rear_stop"], pos["rear_stop_hx_seat"], pos["full_draw"]
        res["E_sweep"][f"{e:.0f}"] = dict(
            positions=pos,
            brace=dict(x_B=out.brace.x_B, U_J=out.brace.U_J, phi_deg=out.brace.phi_deg, Tp_N=out.brace.Tp_N,
                       Ts_N=out.brace.Ts_N),
            overtravel_end_string_x_B=out.overtravel_end_string_x_B,
            overtravel_note=out.overtravel_note,
            n_overtravel=len(out.overtravel_points),
            energy=dict(
                shot_dU_latched_J=lat["U_above_brace_J"],  # limb energy above brace where the shot starts
                dU_full_J=fd["U_above_brace_J"],
                hook_work_full_to_rear_stop_J=rs["U_J"] - fd["U_J"],
                hook_work_latched_to_rear_stop_J=rs["U_J"] - lat["U_J"],
                hook_work_latched_to_rear_stop_hx_J=rh["U_J"] - lat["U_J"],
                hook_work_brace_to_rear_stop_J=rs["U_above_brace_J"],
            ),
        )

    # 2. Over limits at the rear stop (both seat conventions)
    over = []
    for e in E_RANGE:
        for pos_name in ("rear_stop", "rear_stop_hx_seat", "full_draw", "latched"):
            m = res["E_sweep"][f"{e:.0f}"]["positions"][pos_name]
            for key, lim, name in (("hook_N", HOOK_NOMINAL_N, "517 N nominal"),
                                   ("hook_N", HOOK_OVERLOAD_N, "600 N overload"),
                                   ("strain_bending_pct", STRAIN_LIMIT_PCT, "1.0 % strain (bending)"),
                                   ("strain_with_membrane_pct", STRAIN_LIMIT_PCT, "1.0 % strain (bending + membrane)"),
                                   ("cam_rotation_deg", CAM_ROTATION_LIMIT_DEG, "120 deg cam rotation (assumed)")):
                over.append(dict(E_GPa=e, position=pos_name, quantity=key, limit_name=name, limit=lim,
                                 value=m[key], over=bool(m[key] > lim), excess=m[key] - lim))
    res["limit_table"] = over

    # 3. E scaling (forces exactly x E/35, positions and strains E-free)
    r35 = res["E_sweep"]["35"]["positions"]["rear_stop"]
    res["E_scaling_rear_stop"] = {
        f"{e:.0f}": dict(
            hook_ratio_err=res["E_sweep"][f"{e:.0f}"]["positions"]["rear_stop"]["hook_N"] / r35["hook_N"] - e / 35.0,
            strain_diff=res["E_sweep"][f"{e:.0f}"]["positions"]["rear_stop"]["strain_with_membrane_pct"]
            - r35["strain_with_membrane_pct"])
        for e in E_RANGE}

    # 4. Convergence: each solver step halved twice (E 35)
    variants = {
        "nominal": {},
        "draw_step_0.25": {"draw_step_mm": 0.25},
        "draw_step_0.125": {"draw_step_mm": 0.125},
        "rk4_120": {"elastica_rk4_steps": 120},
        "rk4_240": {"elastica_rk4_steps": 240},
        "cam_poly_0.0125": {"cam_polyline_step_mm": 0.0125},
        "cam_poly_0.00625": {"cam_polyline_step_mm": 0.00625},
    }
    keys = ("hook_N", "U_above_brace_J", "strain_bending_pct", "strain_with_membrane_pct", "Tp_N", "Ts_N",
            "axle_F_N", "cam_rotation_deg")
    conv = {}
    for name, sv in variants.items():
        out, pos = solve_positions(with_solver(base, **sv), cad, xs)
        row = {}
        for pn in ("full_draw", "latched", "rear_stop", "rear_stop_hx_seat"):
            row[pn] = {k: pos[pn][k] for k in keys}
            row[pn]["work_minus_dU_J"] = pos[pn]["work_from_brace"]["diff_J"]
            row[pn]["list_interp"] = interp_list(out, xs[pn])
        row["n_points"] = len(out.points)
        row["n_overtravel"] = len(out.overtravel_points)
        row["peak_hook_full_draw_N"] = out.peak_hook_N
        row["stored_energy_full_draw_J"] = out.stored_energy_J
        conv[name] = row
    res["convergence"] = conv
    print(f"positions: {time.perf_counter() - t_all:.0f} s (not written to the JSON: rerun stays bit-identical, audit STR-01.1 O8)")

    a.out.mkdir(parents=True, exist_ok=True)
    (a.out / "positions_metrics.json").write_text(json.dumps(res, indent=1), encoding="utf-8")
    with open(a.out / "overtravel_curve_E35.csv", "w", newline="", encoding="utf-8") as fh:
        w = csv.writer(fh)
        w.writerow(["draw_mm", "string_x_B", "pin_x_B", "hook_N", "Tp_N", "Ts_N", "Fx_N", "Fy_N", "phi_deg",
                    "strain_pct", "strain_total_pct", "axial_clamp_N", "U_J"])
        for p in [df35.points[-1]] + list(df35.overtravel_points):
            w.writerow([round(p.draw_mm, 3), round(p.string_x_B, 3), round(p.pin_x_B, 3), round(p.hook_N, 3),
                        round(p.Tp_N, 3), round(p.Ts_N, 3), round(p.Fx_N, 3), round(p.Fy_N, 3),
                        round(p.phi_deg, 3), round(p.strain_pct, 5), round(p.strain_total_pct, 5),
                        round(p.axial_clamp_N, 3), round(p.U_J, 5)])
    return res


if __name__ == "__main__":
    r = main()
    for e in ("30", "35", "40"):
        p = r["E_sweep"][e]["positions"]
        print(f"E{e}: " + "; ".join(f"{k} x {v['string_x_B']:.3f} hook {v['hook_N']:.1f} N dU {v['U_above_brace_J']:.3f} J "
                                    f"eps {v['strain_bending_pct']:.4f}/{v['strain_with_membrane_pct']:.4f} %"
                                    for k, v in p.items()))

