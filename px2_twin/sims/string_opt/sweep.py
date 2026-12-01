"""STR-02 design-space map: string lengths, cable anchor, limb section, E (Frame B: mm, N, J, deg).

Every case is a full draw_force solution (whole limb-cam-string system solved at every hook position,
brace to the nut). Nothing is back-solved from one pose.

Separation used (exact, tested in test_sweep.py):
- Positions, cam angles, curvatures, stroke, fill factor and cam rotation depend only on the geometry:
  primary length, cable length, cable anchor (post) position. They do not depend on E, width or
  thickness, because the equilibrium equations are homogeneous in (forces, moments, E*I).
- Forces and energies scale exactly with E*I (2 limbs per cam).
- Bending strain = (t/2) * curvature, so it scales with t only.
So the geometric sweep is solved once at a reference section (20 x 5 mm, scaled_25mm, E 35 GPa) and the
section/E axes are applied as exact scalings. test_sweep.py re-solves a sample at other widths,
thicknesses and E and checks the scalings to 1e-6.

Cable length convention: for an anchor moved from the CAD post B(-188.187, +27.677), the cable length
reference L_s,ref(post) is the cable length that puts the cam exactly at the CAD Load pose (axle, phi)
with that anchor. `dLs_rel_mm` is measured from that reference. For the CAD post this is the Load
string (165.02); dLs_rel = 0 then means "same full-draw cam pose as the CAD".
`dLp_mm` is the primary per-half delta from the Load string (166.50); today's build is +20.

Usage (repo root):
    python -m px2_twin.sims.string_opt.sweep --stage coarse --workers 4
    python -m px2_twin.sims.string_opt.map_report

Physical exclusions added in the rework after audit STR-02.1 (all geometry, E-free):
- cam keep-out: the cable post may not sit inside the cam's swept radius plus the post. Each solve records
  `post_axle_min_mm`, the least distance from the post centre to the cam axle over brace and every draw
  position. KEEP_OUT_MM is the cam's largest pitch radius plus the CAD CableKnob with its cable loop.
- catch: the frozen catch seats the string at CATCH_SEAT_X; a brace forward of it cannot be caught.
"""

from __future__ import annotations

import argparse
import csv
import json
import math
import os
import time
from concurrent.futures import ProcessPoolExecutor, as_completed
from pathlib import Path

import numpy as np

from px2_twin.core.cad_import import load_snapshot
from px2_twin.core.engine import load_preset
from px2_twin.sims.draw_force.sim import _build_cam_polylines, _compute_I, _secondary_wrap
from px2_twin.sims.string_opt.mesh_track import load_track, primary_track
from px2_twin.sims.string_opt.metrics import CAM_ROTATION_LIMIT_DEG, run_metrics, with_overrides

PRESET = "frozen_2026_11_29"
POST0 = (-188.187, 27.677)  # CAD CableKnob post centre, +Y side (snapshot 2026-11-29_baseline)
REF_W, REF_T, REF_E = 20.0, 5.0, 35.0  # reference section for the geometric sweep
E_RANGE = (30.0, 35.0, 40.0)  # GPa, assumed
PEAK_NOMINAL_N = 517.0  # North Star: nut/carriage sized for 517 N nominal
PEAK_OVERLOAD_N = 600.0  # and 600 N overload
STRAIN_LIMIT_PCT = 1.0  # North Star default
WIDTH_RANGE = (20.0, 30.0)  # mm, stock 25/30 ripped narrower; acceptance range
THICKNESSES = (5.0, 6.0)  # mm, stock
TARGET_STORED_J = 41.0  # R9-class aim (North Star 3, derived)
# Catch: rear pin at x -35.21 (HANDOFF 3.3, 4) and string seat in the hooks C(-2.8, 19.5) -> string at x -38.01.
CATCH_SEAT_X = -38.01
# CableKnob (CAD-02 snapshot 2026-12-01, geometry read from the CAD): lips R 7.5, the cable loop lies in a
# groove whose centre circle is R 7.5, cable radius 1.5 -> the post with its cable reaches R 9.0. z 18..22,
# inside the cam's z 19.08..27.48 (CAD export 2026-11-30_v1), so cam and post share a plane.
KNOB_WITH_CABLE_R = 9.0
STACK_WIDTH_MM = 25.0  # the CAD limb stack (holders, clamps, cam between the pair) is built for 25 mm limbs
# z stack, CAD export 2026-11-30_v1 meshes in B (geometry read from the CAD, display tessellation): the limb's
# width runs along z. Limb pair centres z 4.3 and 42.5 (snapshot), LeftCam z 19.08..27.48 between them,
# limb clamps (LimbClamp / ExtLimbClamp) reach z 18.68 from below and 27.88 from above.
LIMB_Z_CENTRES = (4.3, 42.5)
CAM_Z = (19.08, 27.48)
CLAMP_Z = (18.68, 27.88)


def z_gaps(width: float) -> dict:
    """Axial gaps (mm) between a limb of this width on the CAD centres and the cam faces / clamp faces.
    Negative = overlap. Hand calculation from CAD z values: `assumed`."""
    lo, hi = LIMB_Z_CENTRES[0] + width / 2.0, LIMB_Z_CENTRES[1] - width / 2.0
    return dict(limb_to_cam_lower_mm=CAM_Z[0] - lo, limb_to_cam_upper_mm=hi - CAM_Z[1],
                limb_to_clamp_face_lower_mm=CLAMP_Z[0] - lo, limb_to_clamp_face_upper_mm=hi - CLAMP_Z[1])
# Primary track: the twin runs the R6 corner from 180 to 61.9 deg about its centre (cam frame). In the CAD export
# mesh 2026-11-30_v1 (LeftCam, display tessellation) the R6 groove is present from 180 to 131.8 deg only; a flat
# follows (mesh_track.py). A solution on the twin's track whose brace or full-draw pose leaves the cam past that
# angle rests on an arc the part does not have: it is not valid (audit STR-02.2 F1). Such geometries are solved on
# track="mesh" instead.
PRI_R6_MESH_END_DEG = float(load_track()["r6_end_deg"])
# Body plate next to the anchor (audit STR-02.2 F3): SliderBody_OutPlateV2 outer face y 12.50, z up to 23.0,
# x -265.7 to +14.0 (CAD export 2026-11-30_v1). The CableKnob (z 18..22) with its cable reaches R 9.0, so a post
# on its own side of the body needs its centre at y >= 21.5.
PLATE_OUTER_FACE_Y = 12.50
OWN_SIDE_Y_MIN = PLATE_OUTER_FACE_Y + KNOB_WITH_CABLE_R
# Cable track: R8 corner then the R28 arc, which ends at 56.5 deg about its centre (snapshot; the mesh agrees,
# 56.5-56.6). Each solve records where the cable leaves the R28 arc (`sec_leave_*_deg`).
SEC_R28_END_DEG = 56.5


def cam_swept_radius(cad=None) -> float:
    """Largest distance from the cam axle to either pitch curve (twin cam geometry, frozen snapshot)."""
    cad = cad or load_snapshot()
    (p1, _, _), (p2, _, _) = _build_cam_polylines(cad.cam, step=0.05)
    return float(max(np.hypot(p1[:, 0], p1[:, 1]).max(), np.hypot(p2[:, 0], p2[:, 1]).max()))


def keep_out_mm(cad=None) -> float:
    """Least allowed distance from the cable post centre to the cam axle, at every draw position."""
    return cam_swept_radius(cad) + KNOB_WITH_CABLE_R

FIELDS = [
    "dLp_mm", "dLs_rel_mm", "post_x", "post_y", "Lp_mm", "Ls_mm", "Ls_ref_mm", "status", "error",
    "peak_N", "stored_J", "fill", "stroke_mm", "brace_x", "strain_pct", "brace_strain_pct",
    "cam_rot_deg", "brace_Tp_N", "brace_Ts_N", "full_Tp_N", "full_Ts_N", "lever_full",
    "axle_full_N", "axle_axial_N", "axle_transverse_N", "column_angle_deg", "axle_dir_deg",
    "work_err_mJ", "pw_err_N", "monotonic", "n_points", "first_draw_mm", "draw_at_peak_mm",
    "F_mid_over_peak", "hand_N", "hand_at_draw_mm", "runtime_s",
    # added in the rework (audit STR-02.1 F2): empty in rows solved before it
    "post_axle_min_mm", "post_axle_at_draw_mm", "cable_span_min_mm", "axle_bx", "axle_by", "axle_fx", "axle_fy",
    "pri_leave_brace_deg", "pri_leave_full_deg", "pri_leave_min_deg",
    # added in the second rework (audit STR-02.2): empty in rows solved before it (those are track "twin")
    "track", "Ls_abs_req_mm", "sec_leave_brace_deg", "sec_leave_full_deg", "sec_leave_max_deg", "min_Tp_N", "min_Ts_N",
]


def ref_cable_length(post: tuple[float, float], cad=None) -> float:
    """Cable length that puts the cam at the CAD Load pose with the given anchor."""
    cad = cad or load_snapshot()
    _, (p2, s2, tau2) = _build_cam_polylines(cad.cam, step=0.025)
    lp = cad.load_pose
    return float(_secondary_wrap(p2, s2, tau2, np.array(post, float), np.array(lp.axle_B, float), lp.phi_deg)["L"])


def classify(m) -> str:
    if m.slack:
        return "slack"
    if m.cam_rotation_deg > CAM_ROTATION_LIMIT_DEG:
        return "cam_rotation"
    return "ok"


def solve_case(dLp: float, dLs_rel: float | None, post: tuple[float, float], width=REF_W, thick=REF_T, E=REF_E,
               section_mode="scaled_25mm", keep_curve=False, ls_abs: float | None = None, track: str = "twin") -> dict:
    """One full draw_force solution. The cable length is given either relative to the Load-pose reference of this
    anchor (dLs_rel) or as an absolute length (ls_abs, mm). The reference does not exist for every anchor: it needs
    a cable tangent at the CAD Load pose, which the lengthened-string builds never visit (audit STR-02.2 F2). With
    ls_abs no reference is needed. track: "twin" (frozen snapshot) or "mesh" (mesh_track.py)."""
    cad = load_snapshot()
    base = load_preset(PRESET)
    row = dict(dLp_mm=dLp, dLs_rel_mm=dLs_rel, post_x=post[0], post_y=post[1], track=track, Ls_abs_req_mm=ls_abs)
    t0 = time.perf_counter()
    try:
        lref = ref_cable_length(post, cad)
    except ValueError:
        lref = None
    if lref is None and ls_abs is None:
        # no reference length for this anchor (no cable tangent at the CAD Load pose). Not a property of the cam:
        # the anchor is solved with an absolute length instead.
        row.update(status="no_reference", error="no cable tangent at the CAD Load pose: give ls_abs", runtime_s=0.0)
        return row
    row["Ls_ref_mm"] = lref
    try:
        # draw_force measures delta_Ls from the cable length at the CAD post (Ls0).
        ls0 = ref_cable_length(POST0, cad)
        if ls_abs is not None:
            delta_ls = float(ls_abs) - ls0
            row["dLs_rel_mm"] = None if lref is None else float(ls_abs) - lref
        else:
            delta_ls = lref - ls0 + dLs_rel
        d = with_overrides(base, delta_Lp_mm=float(dLp), delta_Ls_mm=float(delta_ls),
                           secondary_post_B=(float(post[0]), float(post[1])), limb_width_mm=float(width),
                           limb_thickness_mm=float(thick), E_GPa=float(E), section_mode=section_mode)
        with primary_track(track):
            out, m = run_metrics(d, cad)
    except Exception as e:  # solver did not converge for this combination
        row.update(status="nosolve", error=str(e)[:80], runtime_s=time.perf_counter() - t0)
        return row
    hooks = np.array([p.hook_N for p in out.points])
    draws = np.array([p.draw_mm for p in out.points])
    hand = _hand(d, cad, out)
    f_mid = float(np.interp(0.5 * m.stroke_mm, draws, hooks))
    status = classify(m)
    # sanity: a solution that does not conserve energy or is not monotonic is flagged, not used
    if status == "ok" and (abs(m.work_energy_diff_J) > 0.01 + 0.001 * abs(m.stored_energy_J) or m.first_draw_mm > 6.0):
        status = "suspect"
    row.update(
        Lp_mm=m.Lp_mm, Ls_mm=m.Ls_mm, status=status, error="",
        peak_N=m.peak_hook_N, stored_J=m.stored_energy_J, fill=m.fill_factor, stroke_mm=m.stroke_mm,
        brace_x=m.brace_x_B, strain_pct=m.peak_strain_pct, brace_strain_pct=m.brace_strain_pct,
        cam_rot_deg=m.cam_rotation_deg, brace_Tp_N=m.brace_Tp_N, brace_Ts_N=m.brace_Ts_N,
        full_Tp_N=m.full_Tp_N, full_Ts_N=m.full_Ts_N, lever_full=m.lever_ratio_full,
        axle_full_N=m.axle_full.F_N, axle_axial_N=m.axle_full.axial_N,
        axle_transverse_N=m.axle_full.transverse_N, column_angle_deg=m.axle_full.column_angle_deg,
        axle_dir_deg=m.axle_full.direction_deg, work_err_mJ=m.work_energy_diff_J * 1000.0,
        pw_err_N=m.pointwise_dUdx_err_max_N, monotonic=m.monotonic, n_points=m.n_points,
        first_draw_mm=m.first_draw_mm, draw_at_peak_mm=m.draw_at_peak_mm, F_mid_over_peak=f_mid / m.peak_hook_N,
        hand_N=hand[0], hand_at_draw_mm=hand[1],
        min_Tp_N=min([out.brace.Tp_N] + [p.Tp_N for p in out.points]),
        min_Ts_N=min([out.brace.Ts_N] + [p.Ts_N for p in out.points]),
        runtime_s=time.perf_counter() - t0,
        **post_axle_fields(out, post),
    )
    if keep_curve:
        row["curve"] = dict(draw=draws.tolist(), hook=hooks.tolist(),
                            strain=[p.strain_pct for p in out.points], phi=[p.phi_deg for p in out.points])
    return row


def post_axle_fields(out, post) -> dict:
    """Post-to-cam-axle distance and free cable span, least over brace and every solved draw position."""
    a = np.array(post, float)
    states = [(0.0, out.brace.axle_xy, out.brace.secondary_tangent_xy)] + [
        (p.draw_mm, p.axle_xy, p.secondary_tangent_xy) for p in out.points]
    d = [(float(np.hypot(*(a - np.array(ax, float)))), dr) for dr, ax, _ in states]
    span = min(float(np.hypot(*(a - np.array(t, float)))) for _, _, t in states)
    dmin, at = min(d)
    cam = load_snapshot().cam
    c6 = np.array(cam.primary_arcs[1].center, float)

    def leave(st):  # where the primary leaves the cam: angle about the R6 corner centre, cam frame (180 = corner start)
        ph = math.radians(st.phi_deg)
        v = np.array(st.primary_tangent_xy, float) - np.array(st.axle_xy, float)
        q = np.array([v[0] * math.cos(ph) + v[1] * math.sin(ph), -v[0] * math.sin(ph) + v[1] * math.cos(ph)]) - c6
        return math.degrees(math.atan2(q[1], q[0])) % 360.0

    c28 = np.array(cam.secondary_arcs[1].center, float)

    def sec_leave(st):  # where the cable leaves the R28 arc: angle about its centre, cam frame (arc ends at 56.5)
        ph = math.radians(st.phi_deg)
        v = np.array(st.secondary_tangent_xy, float) - np.array(st.axle_xy, float)
        q = np.array([v[0] * math.cos(ph) + v[1] * math.sin(ph), -v[0] * math.sin(ph) + v[1] * math.cos(ph)]) - c28
        return (math.degrees(math.atan2(q[1], q[0])) + 180.0) % 360.0 - 180.0

    lv = [leave(out.brace)] + [leave(p) for p in out.points]
    sv = [sec_leave(out.brace)] + [sec_leave(p) for p in out.points]
    return dict(pri_leave_brace_deg=lv[0], pri_leave_full_deg=lv[-1], pri_leave_min_deg=min(lv),
                sec_leave_brace_deg=sv[0], sec_leave_full_deg=sv[-1], sec_leave_max_deg=max(sv),
                post_axle_min_mm=dmin, post_axle_at_draw_mm=at, cable_span_min_mm=span,
                axle_bx=float(out.brace.axle_xy[0]), axle_by=float(out.brace.axle_xy[1]),
                axle_fx=float(out.points[-1].axle_xy[0]), axle_fy=float(out.points[-1].axle_xy[1]))


def _hand(design, cad, out) -> tuple[float, float]:
    """Max lever hand force over the stroke (carriage_statics, read-only use) and where it occurs.

    carriage_statics is linear in the string force (Coulomb contacts, sign pattern independent of scale),
    so the hand force scales with E*I like every force here (tested)."""
    from px2_twin.sims.carriage_statics.sim import SIM as CARRIAGE_SIM

    try:
        cs, _ = CARRIAGE_SIM.run(design, cad, {"draw_force": out})
    except Exception:
        return float("nan"), float("nan")
    pk = max(cs.points, key=lambda p: p.hand_N)
    return float(pk.hand_N), float(pk.draw_mm)


def _job(args):
    return solve_case(*args)


def abs_root_job(args):
    """Root search on the primary length for strain(t) in [cap - 0.003, cap], at one anchor and one absolute cable
    length, on the given primary track. Starts at dLp0; every solve is returned as a row."""
    from px2_twin.sims.string_opt.map_report import derive

    post, ls_abs, dlp0, cap, t, track = args
    half = 0.0015
    slope0 = -0.0096 * t / REF_T  # % strain per mm of primary half, seen over the first sweeps

    def one(x):
        r = solve_case(round(float(np.clip(x, -10.0, 80.0)), 3), None, tuple(post), ls_abs=float(ls_abs), track=track)
        ok = r.get("status") in ("ok", "cam_rotation") and r.get("strain_pct") is not None
        return r, (derive(r, t)["eps"] if ok else None)

    rows = []
    r, y0 = one(dlp0)
    rows.append(r)
    x0 = float(r["dLp_mm"])
    if y0 is None:
        for dx in (5.0, -5.0):
            r, y0 = one(dlp0 + dx)
            rows.append(r)
            x0 = float(r["dLp_mm"])
            if y0 is not None:
                break
        if y0 is None:
            return rows
    if cap - 2 * half <= y0 <= cap:
        return rows
    target = cap - half
    x1 = x0 + (target - y0) / slope0
    for _ in range(6):
        r, y1 = one(x1)
        rows.append(r)
        x1 = float(r["dLp_mm"])
        if y1 is None or cap - 2 * half <= y1 <= cap or abs(x1 - x0) < 1e-6:
            break
        sl = (y1 - y0) / (x1 - x0)
        if not (5.0 * slope0 < sl < 0.1 * slope0):
            sl = slope0
        x0, y0 = x1, y1
        x1 = x1 + (target - y1) / sl
    return rows


def run_root_jobs(jobs: list[tuple], out_csv: Path, workers: int) -> None:
    """jobs: (post, ls_abs, dLp0, cap, t, track). Appends every solve to out_csv."""
    out_csv.parent.mkdir(parents=True, exist_ok=True)
    new = not out_csv.exists()
    t0 = time.perf_counter()
    with open(out_csv, "a", newline="", encoding="utf-8") as fh, ProcessPoolExecutor(max_workers=workers) as ex:
        w = csv.DictWriter(fh, fieldnames=FIELDS, extrasaction="ignore")
        if new:
            w.writeheader()
        for k, f in enumerate(as_completed([ex.submit(abs_root_job, j) for j in jobs]), 1):
            for r in f.result():
                w.writerow(r)
            fh.flush()
            if k % 20 == 0:
                print(f"{k}/{len(jobs)}  {time.perf_counter() - t0:.0f}s", flush=True)


def run_grid(cases: list[tuple], out_csv: Path, workers: int) -> list[dict]:
    """cases: (dLp, dLs_rel, (post_x, post_y)). Resumable: rows already in out_csv are skipped."""
    done = {}
    if out_csv.exists():
        for r in read_rows(out_csv):
            done[(r["dLp_mm"], r["dLs_rel_mm"], r["post_x"], r["post_y"])] = r
    todo = [c for c in cases if (float(c[0]), float(c[1]), float(c[2][0]), float(c[2][1])) not in done]
    out_csv.parent.mkdir(parents=True, exist_ok=True)
    new = not out_csv.exists()
    t0 = time.perf_counter()
    with open(out_csv, "a", newline="", encoding="utf-8") as fh, ProcessPoolExecutor(max_workers=workers) as ex:
        w = csv.DictWriter(fh, fieldnames=FIELDS, extrasaction="ignore")
        if new:
            w.writeheader()
        futs = [ex.submit(_job, c) for c in todo]
        for k, f in enumerate(as_completed(futs), 1):
            w.writerow(f.result())
            fh.flush()
            if k % 50 == 0:
                print(f"{k}/{len(todo)}  {time.perf_counter() - t0:.0f}s", flush=True)
    return read_rows(out_csv)


def _num(v):
    if v in ("", None):
        return None
    if v in ("True", "False"):
        return v == "True"
    try:
        return float(v)
    except ValueError:
        return v


def read_rows(path: Path) -> list[dict]:
    with open(path, newline="", encoding="utf-8") as fh:
        return [{k: _num(v) for k, v in r.items()} for r in csv.DictReader(fh)]


# ----------------------------------------------------------------------------- section / E post-processing

def I_single(width: float, thick: float, mode: str = "scaled_25mm") -> float:
    return _compute_I(width, thick, mode)


def width_for_peak(peak_ref_N: float, thick: float, peak_target=PEAK_NOMINAL_N, E=REF_E,
                   mode: str = "scaled_25mm") -> float:
    """Width (mm) that gives peak_target at E with thickness thick, from the reference-section peak.

    scaled_25mm and rectangular are linear in width; stadium is affine (flat part). Solved exactly.
    """
    i_need = I_single(REF_W, REF_T, "scaled_25mm") * (peak_target / peak_ref_N) * (REF_E / E)
    if mode in ("scaled_25mm", "rectangular"):
        return REF_W * i_need / I_single(REF_W, thick, mode) if mode == "scaled_25mm" else 12.0 * i_need / thick**3
    lo, hi = 1.0, 60.0
    for _ in range(80):
        mid = 0.5 * (lo + hi)
        lo, hi = (mid, hi) if I_single(mid, thick, mode) < i_need else (lo, mid)
    return 0.5 * (lo + hi)


def scale_row(r: dict, width: float, thick: float, E: float, mode: str = "scaled_25mm") -> dict:
    k = (E / REF_E) * I_single(width, thick, mode) / I_single(REF_W, REF_T, "scaled_25mm")
    return dict(peak_N=r["peak_N"] * k, stored_J=r["stored_J"] * k, strain_pct=r["strain_pct"] * thick / REF_T,
                full_Tp_N=r["full_Tp_N"] * k, full_Ts_N=r["full_Ts_N"] * k, brace_Tp_N=r["brace_Tp_N"] * k,
                axle_full_N=r["axle_full_N"] * k, hand_N=r.get("hand_N", float("nan")) * k)


def membrane_strain_pct(r: dict, width: float, thick: float) -> float:
    """Upper bound of the axial (membrane) strain: full axle load on 2 limbs of area w*t, E-free."""
    # axle force at the reference section scales with E*I; membrane strain = F/(2 E A)
    i_ref = I_single(REF_W, REF_T, "scaled_25mm")
    f_per_ei = r["axle_full_N"] / (2.0 * REF_E * 1000.0 * i_ref)
    return 100.0 * f_per_ei * I_single(width, thick) / (width * thick)


def at_nominal_peak(r: dict, thick: float, mode="scaled_25mm") -> dict:
    """Size the width so the peak is PEAK_NOMINAL_N at E 35; return width and what follows."""
    w = width_for_peak(r["peak_N"], thick, mode=mode)
    return dict(width=w, stored_J=PEAK_NOMINAL_N * r["fill"] * r["stroke_mm"] / 1000.0,
                strain_pct=r["strain_pct"] * thick / REF_T, peak_E40=PEAK_NOMINAL_N * 40.0 / 35.0,
                stored_E30=PEAK_NOMINAL_N * r["fill"] * r["stroke_mm"] / 1000.0 * 30 / 35,
                stored_E40=PEAK_NOMINAL_N * r["fill"] * r["stroke_mm"] / 1000.0 * 40 / 35)


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("--stage", required=True)
    ap.add_argument("--workers", type=int, default=max(1, min(4, (os.cpu_count() or 2) - 2)),
                    help="worker processes (default at most 4: the PCs run several lanes)")
    ap.add_argument("--out", type=Path, default=Path("audit_out/str02"))
    a = ap.parse_args(argv)
    from px2_twin.sims.string_opt import sweep_stages

    sweep_stages.run_stage(a.stage, a.out, a.workers)


if __name__ == "__main__":
    main()


def _seg_poly_clearance(a: np.ndarray, b: np.ndarray, poly: np.ndarray) -> float:
    """Min distance between segment a-b and a polyline; negative (-1) if they cross."""
    def cross(o, p, q):
        return (p[0] - o[0]) * (q[1] - o[1]) - (p[1] - o[1]) * (q[0] - o[0])

    def seg_pt(p, q, x):
        d = q - p
        t = float(np.clip(np.dot(x - p, d) / max(np.dot(d, d), 1e-12), 0.0, 1.0))
        return float(np.linalg.norm(p + t * d - x))

    best = float("inf")
    for i in range(len(poly) - 1):
        c, d = poly[i], poly[i + 1]
        if cross(a, b, c) * cross(a, b, d) < 0 and cross(c, d, a) * cross(c, d, b) < 0:
            return -1.0
        best = min(best, seg_pt(a, b, c), seg_pt(a, b, d), seg_pt(c, d, a), seg_pt(c, d, b))
    return best


def cable_limb_clearance(out, post) -> dict:
    """Centreline clearance in the XY plane between the cable span (anchor -> cable tangent on the cam) and the
    limb centreline, over every solved position and the brace. Limb section half-thickness is not subtracted,
    and z is ignored: the limbs sit at z 42.5 and 4.3 and the cable between them, so a crossing in XY means
    the cable passes between or beside the limb pair, which needs a CAD check."""
    a = np.array(post, float)
    states = [(0.0, out.brace.secondary_tangent_xy, out.brace.limb_xy)] + [
        (p.draw_mm, p.secondary_tangent_xy, p.limb_xy) for p in out.points]
    worst = (float("inf"), None)
    for draw, tan, limb in states:
        c = _seg_poly_clearance(a, np.array(tan, float), np.array(limb, float))
        if c < worst[0]:
            worst = (c, draw)
    return dict(min_clearance_mm=worst[0], at_draw_mm=worst[1])


def detail_case(dLp: float, dLs_rel: float, post: tuple[float, float], width: float, thick: float, E: float = REF_E,
                section_mode: str = "scaled_25mm", draw_step_mm: float | None = None,
                steps_div: float | None = None, ls_abs: float | None = None, track: str = "twin",
                flat_radius: float | None = None) -> dict:
    """One candidate in full: metrics, curve, and the lever hand force from carriage_statics (read-only use).

    steps_div divides all three draw_force solver steps together (draw step, cam polyline step, and RK4 step
    through the step count): 2 and 4 are the convergence runs, 0.5 the coarser one."""
    from px2_twin.sims.carriage_statics.sim import SIM as CARRIAGE_SIM
    from px2_twin.sims.string_opt.metrics import with_solver

    cad = load_snapshot()
    base = load_preset(PRESET)
    ls0 = ref_cable_length(POST0, cad)
    if ls_abs is not None:
        lref, delta_ls = None, float(ls_abs) - ls0
    else:
        lref = ref_cable_length(post, cad)
        delta_ls = lref - ls0 + dLs_rel
    d = with_overrides(base, delta_Lp_mm=float(dLp), delta_Ls_mm=float(delta_ls),
                       secondary_post_B=(float(post[0]), float(post[1])), limb_width_mm=float(width),
                       limb_thickness_mm=float(thick), E_GPa=float(E), section_mode=section_mode)
    if draw_step_mm is not None:
        d = with_solver(d, draw_step_mm=float(draw_step_mm))
    if steps_div is not None:
        sv = d.solver
        d = with_solver(d, draw_step_mm=sv.draw_step_mm / steps_div,
                        elastica_rk4_steps=int(round(sv.elastica_rk4_steps * steps_div)),
                        cam_polyline_step_mm=sv.cam_polyline_step_mm / steps_div)
    with primary_track(track, flat_radius):
        out, m = run_metrics(d, cad)
    cs, _ = CARRIAGE_SIM.run(d, cad, {"draw_force": out})
    hand_pk = max(cs.points, key=lambda p: p.hand_N)
    return dict(
        inputs=dict(dLp_mm=dLp, dLs_rel_mm=dLs_rel, post_B=list(post), width_mm=width, thickness_mm=thick, E_GPa=E,
                    section_mode=section_mode, draw_step_mm=d.solver.draw_step_mm,
                    elastica_rk4_steps=d.solver.elastica_rk4_steps,
                    cam_polyline_step_mm=d.solver.cam_polyline_step_mm, Ls_ref_mm=lref, ls_abs=ls_abs, track=track,
                    flat_radius=flat_radius),
        metrics=m.model_dump(),
        status=classify(m),
        hand_max_N=float(hand_pk.hand_N), hand_max_at_draw_mm=float(hand_pk.draw_mm),
        curve=dict(draw=[p.draw_mm for p in out.points], hook=[p.hook_N for p in out.points],
                   strain=[p.strain_pct for p in out.points], phi=[p.phi_deg for p in out.points],
                   Ts=[p.Ts_N for p in out.points], Tp=[p.Tp_N for p in out.points]),
        brace_limb_xy=out.brace.limb_xy, full_limb_xy=out.points[-1].limb_xy,
        cable_limb=cable_limb_clearance(out, post),
        post_axle=post_axle_fields(out, post),
        axle_brace=list(out.brace.axle_xy), axle_full=list(out.points[-1].axle_xy),
    )
