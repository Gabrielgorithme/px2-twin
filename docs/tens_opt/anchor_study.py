"""TENS-OPT: what the cable anchor (CableKnob centre) position changes on the STR-03 pick, level A.

Level A: cam D kept (STR-14 / CAD-A), the 30 x 5 stadium limbs and the primary of the pick kept (delta_Lp 65.7628),
only the anchor moves; the cable length is re-set at every anchor so that the full-draw strain (bending + membrane,
string at the CAD Load kink y 3.5236) is 0.770 % again (STR-03's sizing rule; DESIGN_LOCK section 2).

Frame B, mm, N, J, deg. Forces, energies, strains: simulated (draw_force with cam D as cam_polylines, E 35 GPa
assumed; forces and energies scale exactly with E). Hand force: carriage_statics on the hooks (cam_variants.hand_on_hooks).

    python docs/tens_opt/anchor_study.py sens      -> docs/tens_opt/sensitivity.json
    python docs/tens_opt/anchor_study.py map       -> docs/tens_opt/map.json
    python docs/tens_opt/anchor_study.py candidates -> docs/tens_opt/candidates.json (frontier picks, hand, cable band)
    python docs/tens_opt/anchor_study.py strings    -> docs/tens_opt/strings_baseline.json (string re-cut only)
"""
from __future__ import annotations

import json
import math
import sys
import time
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
ROOT = next(p for p in HERE.parents if (p / "pyproject.toml").exists())
sys.path.insert(0, str(ROOT))

from px2_twin.core.cad_import import load_snapshot  # noqa: E402
from px2_twin.core.engine import load_preset  # noqa: E402
from px2_twin.sims.string_opt import cam_variants as cv  # noqa: E402
from px2_twin.sims.string_opt.build_pick import cam_polylines_d  # noqa: E402

PRESET = "str03_pick_camD_30x5"
TODAY = (-188.187, 27.677)  # CableKnob centre +Y, today (CAD-02 / CAD-10), forward end of the slot
TARGET = 0.770  # % full-draw strain, bending + membrane (STR-03 sizing)
WORKERS = 4
E_REF = 35.0


def _design(dls: float, anchor):
    d0 = load_preset(PRESET)
    d = cv._design(d0, 30.0, "stadium", d0.limbs_strings.delta_Lp_mm, dls)
    d.limbs_strings.secondary_post_B = (float(anchor[0]), float(anchor[1]))
    return d


def _state(st, anchor) -> dict:
    """What the anchor can change, at one solved state."""
    ax = np.array(st.axle_xy)
    clamp = np.array(st.limb_xy[0])
    F = np.array([st.Fx_N, st.Fy_N])
    r = ax - clamp
    m_root = float(r[0] * F[1] - r[1] * F[0])  # N mm, both limbs of one cam (moment of the axle force about the clamp)
    t = np.array(st.secondary_tangent_xy)
    u = (np.array(anchor) - t) / np.linalg.norm(np.array(anchor) - t)  # cable direction, cam -> knob
    return dict(Tp=float(st.Tp_N), Ts=float(st.Ts_N), Fx=float(st.Fx_N), Fy=float(st.Fy_N), axle_F=float(np.hypot(*F)),
                axial_clamp=float(st.axial_clamp_N or float("nan")), m_root_Nmm=m_root,
                strain_bend=float(st.strain_pct), strain_total=float(st.strain_total_pct or float("nan")),
                axle=[float(ax[0]), float(ax[1])], phi=float(st.phi_deg), U=float(st.U_J),
                cable_dir_cam_to_knob=[float(u[0]), float(u[1])],
                cable_angle_to_x_deg=float(math.degrees(math.atan2(abs(u[1]), abs(u[0])))),
                cable_free_span=float(np.linalg.norm(np.array(anchor) - t)),
                cable_leave=[float(t[0]), float(t[1])])


def solve(anchor, dls: float, hand: bool = False) -> dict:
    d = _design(dls, anchor)
    cad = load_snapshot()
    polys = cam_polylines_d(d.solver.cam_polyline_step_mm)
    try:
        out, pr = cv.DRAW_SIM.solve_at_string_x(d, cad, [cv.LATCHED_X], length_kink_y=cv.LENGTH_KINK_Y,
                                                 cam_polylines=polys)
    except Exception as exc:  # recorded, not hidden
        return dict(ok=False, error=str(exc)[:200], anchor=list(anchor), dLs=dls)
    b, f = out.brace, out.points[-1]
    ov = max(out.overtravel_points, key=lambda p: p.Ts_N) if out.overtravel_points else None
    lat = pr[0]
    res = dict(
        ok=True, anchor=list(anchor), dLs=dls, Ls=out.Ls_mm, Lp=out.Lp_mm,
        dU_J=out.stored_energy_J, latched_dU_J=(lat.U_J - b.U_J) if lat else None, peak_N=out.peak_hook_N,
        latched_N=lat.hook_N if lat else None, stroke=f.draw_mm, fill=1000 * out.stored_energy_J / (out.peak_hook_N * f.draw_mm),
        W_minus_dU=out.work_energy_diff_J, rot=out.cam_rotation_deg, brace_x=float(b.x_B),
        catch_margin_mm=float(cv.CATCH_SEAT_X_B - b.x_B), brace_Tp=float(b.Tp_N), brace_Ts=float(b.Ts_N),
        U_brace=float(b.U_J), U_full=float(f.U_J),
        brace=_state(b, anchor), full=_state(f, anchor), rear_stop=_state(ov, anchor) if ov else None,
        ov_peak_N=max([p.hook_N for p in out.overtravel_points], default=None),
        ov_strain_total=max([p.strain_total_pct for p in out.overtravel_points], default=None),
        curve=[[round(p.draw_mm, 3), round(p.hook_N, 3), round(p.Ts_N, 3)] for p in out.points],
    )
    # where the cable leaves the R11 track (arc length from its fixed point) and the cam keep-out (STR-02: post centre
    # to cam axle >= 42.565 at every solved state)
    allpts = [b] + list(out.points) + list(out.overtravel_points)
    ss = [cv._s_on_track(polys[1], cv._to_cam(st.secondary_tangent_xy, st.axle_xy, st.phi_deg))[0] for st in allpts]
    res["cab_s"] = [min(ss), max(ss)]
    res["cab_track_len"] = float(polys[1][1][-1])
    res["post_to_axle_min"] = float(min(np.hypot(st.axle_xy[0] - anchor[0], st.axle_xy[1] - anchor[1]) for st in allpts))
    # closest approach of the cable's free span to the limb centre line (XY), every state: the cable runs between the
    # limbs in z (cable z 19.7-22.7, limbs' inner faces z 16.8 / 30.0) so this is information, not a clash
    if hand:
        h = cv.hand_on_hooks(d, cad, polys, 10.0)
        res["hand_N"] = h.get("hand_peak_N")
        res["hooks_full_N"] = h.get("F_full_N")
        res["hooks_rear_stop_N"] = h.get("F_rear_stop_N")
        res["hooks_ov_strain"] = h.get("ov_strain_total")
    return res


def size(anchor, dls0: float = 0.0, hand: bool = False) -> dict:
    """Cable length (delta_Ls) that puts the full-draw strain back at TARGET, primary kept. Secant on dLs."""
    def g(x):
        r = solve(anchor, x)
        return (r["full"]["strain_total"] - TARGET if r.get("ok") else None), r

    x0, x1 = dls0, dls0 + 1.0
    f0, r0 = g(x0)
    f1, r1 = g(x1)
    tries = 0
    while (f0 is None or f1 is None) and tries < 4:
        tries += 1
        x0, x1 = x0 + 3.0, x1 + 3.0
        f0, r0 = g(x0)
        f1, r1 = g(x1)
    if f0 is None or f1 is None:
        return dict(ok=False, error="no solution near the start lengths", anchor=list(anchor))
    for _ in range(12):
        if abs(f1) < 2e-5 or f1 == f0:
            break
        x2 = x1 - f1 * (x1 - x0) / (f1 - f0)
        x2 = max(min(x2, x1 + 6.0), x1 - 6.0)
        f2, r2 = g(x2)
        if f2 is None:
            x2 = 0.5 * (x1 + x2)
            f2, r2 = g(x2)
            if f2 is None:
                break
        x0, f0, r0, x1, f1, r1 = x1, f1, r1, x2, f2, r2
    if abs(f1) >= 2e-4:
        return dict(ok=False, error=f"strain not sized: {f1 + TARGET:.4f} %", anchor=list(anchor))
    if hand:
        r1 = solve(anchor, x1, hand=True)
    r1["sized"] = True
    return r1


def _job(args):
    anchor, dls0, hand = args
    t = time.time()
    r = size(tuple(anchor), dls0, hand)
    r["runtime_s"] = time.time() - t
    return r


def run_jobs(jobs, workers=WORKERS):
    with ProcessPoolExecutor(max_workers=min(workers, 4)) as ex:
        return list(ex.map(_job, jobs))


def _dls_guess(anchor) -> float:
    """Cable length change to keep the free span about equal at full draw (first guess only)."""
    leave = np.array([-70.5, 94.54])
    return float(np.linalg.norm(np.array(anchor) - leave) - np.linalg.norm(np.array(TODAY) - leave))


SENS_STEP = 5.0


def sens():
    pts = [TODAY] + [(TODAY[0] + dx, TODAY[1] + dy) for dx, dy in
                     ((SENS_STEP, 0), (-SENS_STEP, 0), (0, SENS_STEP), (0, -SENS_STEP))]
    rows = run_jobs([(p, _dls_guess(p), True) for p in pts])
    out = dict(note="Level A sensitivity: anchor moved one axis at a time by 5 mm, cable re-set to 0.770 % at full "
                    "draw, primary kept. Simulated (draw_force, cam D, E 35 assumed).", step_mm=SENS_STEP, rows=rows)
    (HERE / "sensitivity.json").write_text(json.dumps(out, indent=1) + "\n", encoding="utf-8", newline="\n")
    return out


def grid(xs, ys):
    pts = [(x, y) for x in xs for y in ys]
    return run_jobs([(p, _dls_guess(p), True) for p in pts])


# candidates on the hand-force frontier (tradeoff.py, cubic interpolation of the map), re-solved directly
CANDIDATES = {"today": TODAY, "H110": (-189.0, 33.5), "H115": (-190.5, 38.5), "H120": (-197.0, 40.0)}


def _cand_job(args):
    name, anchor = args
    r = size(anchor, _dls_guess(anchor), hand=True)
    band = {}
    for dd in (-1.0, 1.0):  # cable 1 mm short / long, primary kept: what the Tensioner has to correct
        b = solve(anchor, r["dLs"] + dd, hand=True)
        band[f"{dd:+g}"] = {k: b.get(k) for k in ("dU_J", "peak_N", "hand_N", "hooks_rear_stop_N", "brace_Tp")} | dict(
            strain_full=b["full"]["strain_total"], strain_rs=b["ov_strain_total"])
    r["cable_band"] = band
    r["name"] = name
    r.pop("curve", None)
    return r


def candidates():
    with ProcessPoolExecutor(max_workers=4) as ex:
        rows = list(ex.map(_cand_job, list(CANDIDATES.items())))
    (HERE / "candidates.json").write_text(json.dumps(dict(rows=rows), indent=1) + "\n", encoding="utf-8", newline="\n")
    return rows


def main(argv=None):
    a = (argv or sys.argv[1:]) or ["sens"]
    t0 = time.time()
    if a[0] == "sens":
        o = sens()
        for r in o["rows"]:
            print(r["anchor"], r.get("ok"), {k: r.get(k) for k in ("dLs", "dU_J", "peak_N", "hand_N", "rot", "brace_Tp")})
    elif a[0] == "map":
        xs = [float(v) for v in a[1].split(",")]
        ys = [float(v) for v in a[2].split(",")]
        rows = grid(xs, ys)
        name = a[3] if len(a) > 3 else "map"
        (HERE / f"{name}.json").write_text(json.dumps(dict(rows=rows), indent=1) + "\n", encoding="utf-8", newline="\n")
        for r in rows:
            print(r["anchor"], r.get("ok"), r.get("error"), {k: (round(r[k], 3) if isinstance(r.get(k), float) else r.get(k))
                                                for k in ("dLs", "dU_J", "peak_N", "hand_N", "rot", "brace_Tp", "catch_margin_mm")})
    elif a[0] == "candidates":
        for r in candidates():
            print(r["name"], r["anchor"], {k: r.get(k) for k in ("dLs", "Ls", "dU_J", "peak_N", "hand_N", "hooks_rear_stop_N", "rot", "brace_Tp", "catch_margin_mm")})
            print("    band", r["cable_band"])
    elif a[0] == "strings":
        for r in strings_baseline()["rows"]:
            print({k: (round(v, 3) if isinstance(v, float) else v) for k, v in r.items()})
    print(f"{time.time() - t0:.0f} s")



# ------------------------------------------------------------------------------------------------ string-pair baseline
def _strings_job(dls: float) -> dict:
    """At today's anchor: cable changed by dls, primary re-sized to TARGET (secant on dLp). The fair baseline: what a
    string re-cut alone gives, with no part changed."""
    d0 = load_preset(PRESET)
    from px2_twin.sims.string_opt.build_pick import CAM_D
    r = cv.size_strain(CAM_D, load_preset("asbuilt_2026_12_01_gabriel_limits"), load_snapshot(), 30.0, "stadium", dls,
                       dLp0=d0.limbs_strings.delta_Lp_mm - 3.0 * dls, hand=True)
    keep = ("ok", "error", "dLp", "dLs", "Lp", "Ls", "dU_J", "latched_dU", "peak_N", "latched_N", "hand_N", "ov_peak_N",
            "rot", "brace_Tp", "brace_Ts", "catch_margin_mm", "Ts_full_N", "Ts_ov_max_N", "Tp_full_N", "Tp_ov_max_N",
            "strain_total_full", "ov_strain_total", "fill", "stroke", "U_brace", "U_full")
    out = {k: r.get(k) for k in keep}
    h = r.get("hooks_10") or {}
    out["hooks_rear_stop_N"] = h.get("F_rear_stop_N")
    return out


def strings_baseline(dls_list=(-4.0, -2.0, 2.0, 4.0)):
    with ProcessPoolExecutor(max_workers=4) as ex:
        rows = list(ex.map(_strings_job, dls_list))
    o = dict(note="Today's anchor, cable delta_Ls changed, primary re-sized to 0.770 % at full draw (simulated, E 35).",
             rows=rows)
    (HERE / "strings_baseline.json").write_text(json.dumps(o, indent=1) + "\n", encoding="utf-8", newline="\n")
    return o


if __name__ == "__main__":
    main()
