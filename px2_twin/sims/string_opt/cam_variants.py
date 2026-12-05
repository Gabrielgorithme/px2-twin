"""STR-14: cam redesign proposal, geometry in the twin (not the baseline; the frozen cam stays the baseline).

Usage (repo root):
    python -m px2_twin.sims.string_opt.cam_variants search  [--procs 4]   # coarse map of the cam family
    python -m px2_twin.sims.string_opt.cam_variants report  [--procs 4]   # today's cam + the variants, 25 / 30 mm

Writes docs/strings/cam_proposal_search.json and docs/strings/cam_proposal_metrics.json.

Everything is solved by draw_force (whole limb-cam-string system at every hook position) with the cam tracks
replaced through ``cam_polylines`` (draw_force 1.3.0). Snapshot 2026-11-29_baseline (limb, poses, posts),
preset asbuilt_2026_12_01 (limb section, lever for the hand force at the ArmSpacer, R 216.77), the CAD string
convention of STR-11 (length measured with the kink at y 3.5236). Nothing here edits a preset or a snapshot.

Cam frame = the LeftCam part x-y of the snapshot, origin on the axle (as draw_force). Every track is a pitch
curve: the cord centre runs on the outline (CAD-11: groove 3.0 wide, 1.5 deep, Fillet4 R1.49 at the bottom).

Primary (string) track of a variant = CAD-11's read of today's LeftCam primary (R33 arc, flat, R6 corner to
132.079 deg, tangent straight 23.046), scaled about the axle by ``s_p``. s_p = 1 is today's track.

Cable (secondary) track of a variant = a chain of tangent arcs designed from its lever-arm law. A convex track
is defined by its support function h(a): the lever arm of a cable that leaves the track where the outward
normal points at angle a (cam frame). An arc of radius R about c has h(a) = R + c.n(a). Today's R28 about
(-3.877, -0.429) gives h 25.0 at brace and 24.1 at full draw. A variant asks h to go linearly from h_s at
a = A_S to h_e at a = A_E. A curve with linear h has radius of curvature h + h'' = h, so each arc of the chain
takes R = h at its mid-angle, and consecutive arcs share the tangent at the breakpoint (c_{i+1} = c_i +
(R_i - R_{i+1}) n(a_i)). The result is lines and arcs only, G1 continuous.
"""

from __future__ import annotations

import argparse
import json
import math
import time
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import numpy as np

from px2_twin.core.cad_import import load_snapshot
from px2_twin.core.engine import load_preset
from px2_twin.core.schema import CadSnapshot, DesignSpec
from px2_twin.core.sections import limb_second_moment
from px2_twin.sims.draw_force.sim import SIM as DRAW_SIM
from px2_twin.sims.draw_force.sim import _build_cam_polylines

REPO = Path(__file__).resolve().parents[3]
OUT_DIR = REPO / "docs" / "strings"
PRESET = "asbuilt_2026_12_01"
LENGTH_KINK_Y = 3.5236  # STR-11: today's CAD Load string (164.81 per half), on NutV2
LATCHED_X = -183.135  # latch_contact, STR-11
STRAIN_TARGET_PCT = 0.77  # Gabriel 2026-12-01
HAND_TARGET_N = 120.0  # Gabriel 2026-12-01, at the ArmSpacer
PEAK_NOMINAL_N = 517.0
PEAK_OVERLOAD_N = 600.0
CAM_ROT_LIMIT_DEG = 120.0  # assumed, lane brief
E_RANGE = (30.0, 35.0, 40.0)
BRACE_T_MIN_N = 10.0  # chosen here (assumed): brace Tp and Ts at E 30 >= 10 N, about half today's build at E 35
STEP = 0.025  # polyline step, as the solver's cam_polyline_step_mm

# Rework 1 (audit STR-14.1)
# F1: HANDOFF 3.3, frozen stow: the carriage catches with the rear pin at -35.21 and its hooks seat the string at
# x -38.01. A brace forward of that seat is not picked up (the plate sweeps through the string). The catch is a
# body / stow-slide geometry, not a cam one, so a cam proposal must brace behind it.
CATCH_SEAT_X_B = -38.01
CATCH_MARGIN_MM = 1.0  # chosen here (assumed): the brace sits >= 1.0 mm behind the seat at E-free nominal
# F2 / SUP 14:55 (b): the hand force is the cocking value, string on the hook plates (STR-12). CAD-11 (branch,
# unaudited): the string leaves each PlateSliderV3 at |y| 10.000 (outer face, the worse); 8.1 is the inner face.
HOOK_KINK_Y = (10.0, 8.1)
# F3: LeftCam mesh (export 2026-11-30_v1), minimum radius in the cable layer's z band 20.5-23.0 (audit STR-14.1
# appendix 2; 5.000 in 19.0-20.5, the bearing shoulder). The cable groove bottom and any anchor groove keep a
# wall >= ANCHOR_WALL_MIN_MM to it (AUDIT_STANDARD E: loaded walls under 2.0 mm are investigated).
CABLE_LAYER_BORE_R = 5.983
ANCHOR_WALL_MIN_MM = 2.0
GROOVE_DEPTH = 1.5  # CAD-11: groove 3.0 x 1.5, cord centre on the outline
CORD_R = 1.5  # Ø3 cord (the groove section)
STACK_ALLOWANCE_MM = 4.5  # Gabriel 2026-12-01: widening the limb stack ~4.5 mm is allowed
STOCK_WIDTH_MM = 25.0  # today's limb width in the stack; CAD-10 section 4: a wider strip grows outward only

# CAD-11 (branch task/CAD-11, data/cad_snapshots/2026-12-01_cam_grooves_hooks.json, unaudited): LeftCam primary
CAD11_PRIMARY = dict(
    fixed=(0.439, -32.507),
    r33=dict(c=(0.4394, 0.4932), r=33.0, a0=270.0, a1=180.0),
    flat=dict(p0=(-32.5606, 0.4932), p1=(-32.5606, 7.3720)),
    r6=dict(c=(-26.5606, 7.3720), r=6.0, a0=180.0, a1=132.079),
    straight=dict(p0=(-30.5815, 11.8253), p1=(-13.4761, 27.2698), length=23.046),
)
CAD11_CABLE_R28_END_DEG = 56.528
CAD11_GROOVE = dict(width=3.0, depth=1.5, bottom_fillet=1.49)
CAD11_PRIMARY_GUIDED_MM = 108.264
CAD11_CABLE_GUIDED_MM = 70.584
CAD11_PRIMARY_R6_GROOVE_END_DEG = 132.079


# ---------------------------------------------------------------------------------------------- geometry
def _arc_pts(c, r, a0, a1, step=STEP):
    n = max(2, int(abs(math.radians(a1 - a0)) * r / step))
    a = np.radians(np.linspace(a0, a1, n))
    return np.c_[c[0] + r * np.cos(a), c[1] + r * np.sin(a)]


def _line_pts(p0, p1, step=STEP):
    n = max(2, int(math.hypot(p1[0] - p0[0], p1[1] - p0[1]) / step))
    return np.c_[np.linspace(p0[0], p1[0], n), np.linspace(p0[1], p1[1], n)]


def _prep(pts: np.ndarray):
    d = np.diff(pts, axis=0)
    lens = np.hypot(d[:, 0], d[:, 1])
    keep = lens > 1e-12
    pts = np.vstack([pts[0], pts[1:][keep]])
    d = np.diff(pts, axis=0)
    lens = np.hypot(d[:, 0], d[:, 1])
    return pts, np.r_[0.0, np.cumsum(lens)], -d / lens[:, None]


def _seg_points(seg, step=STEP):
    if seg["type"] == "arc":
        return _arc_pts(seg["c"], seg["r"], seg["a0"], seg["a1"], step)
    return _line_pts(seg["p0"], seg["p1"], step)


def _chain_to_polyline(segs, step=STEP):
    parts = [_seg_points(s, step) for s in segs]
    pts = np.vstack([parts[0]] + [p[1:] for p in parts[1:]])
    return _prep(pts)


def _arc_end(c, r, a):
    return (c[0] + r * math.cos(math.radians(a)), c[1] + r * math.sin(math.radians(a)))


def primary_segments(s_p: float = 1.0, straight_mm: float | None = None) -> list[dict]:
    """CAD-11's primary track scaled by s_p about the axle: R33, flat, R6 to 132.079 deg, tangent straight."""
    g = CAD11_PRIMARY
    sc = lambda p: (p[0] * s_p, p[1] * s_p)  # noqa: E731
    r33, fl, r6, st = g["r33"], g["flat"], g["r6"], g["straight"]
    segs = [
        dict(type="arc", c=sc(r33["c"]), r=r33["r"] * s_p, a0=r33["a0"], a1=r33["a1"]),
        dict(type="line", p0=sc(fl["p0"]), p1=sc(fl["p1"])),
        dict(type="arc", c=sc(r6["c"]), r=r6["r"] * s_p, a0=r6["a0"], a1=r6["a1"]),
    ]
    p0 = _arc_end(segs[2]["c"], segs[2]["r"], r6["a1"])
    t = (st["p1"][0] - st["p0"][0], st["p1"][1] - st["p0"][1])
    tl = math.hypot(*t)
    L = (st["length"] * s_p) if straight_mm is None else straight_mm
    p1 = (p0[0] + t[0] / tl * L, p0[1] + t[1] / tl * L)
    segs.append(dict(type="line", p0=p0, p1=p1))
    # CAD-11: R8 hub arc about (-8.1149, 21.3320), 132.079 -> -21.794 deg, groove end at (-0.6867, 18.3618)
    segs.append(dict(type="arc", c=sc((-8.1149, 21.3320)), r=8.0 * s_p, a0=132.079, a1=-21.794))
    return segs


def cable_chain(h_s: float, h_e: float, a_s: float = -40.0, a_e: float = 15.0,
                breaks: tuple[float, ...] = (-65.0, -40.0, -15.0, 10.0, 35.0),
                lead_from: float = -150.0, tail_to: float = 100.0) -> list[dict]:
    """Tangent-arc chain whose lever arm h(a) is linear from h_s at a_s to h_e at a_e (deg, cam frame).

    Inside `breaks` each arc takes R = h(mid-angle). The first arc is continued back to `lead_from` (the lead
    on which the cable is anchored) and the last one on to `tail_to`, each on its own circle, so the track
    exists wherever the solver may look for a tangent; the groove end is set later from the solved range."""
    k = (h_e - h_s) / math.radians(a_e - a_s)  # mm per rad
    h = lambda a: h_s + k * math.radians(a - a_s)  # noqa: E731
    segs = []
    c = None
    for i in range(len(breaks) - 1):
        a0, a1 = breaks[i], breaks[i + 1]
        am = 0.5 * (a0 + a1)
        r = h(am)
        if r <= 1.0:
            raise ValueError(f"lever law gives R {r:.2f} at {am:.1f} deg")
        if c is None:
            # h(am) = R + c.n(am) and h'(am) = c.t(am) = k  ->  c = k t(am)
            tm = (-math.sin(math.radians(am)), math.cos(math.radians(am)))
            c = (k * tm[0], k * tm[1])
        else:
            r_prev = segs[-1]["r"]
            n0 = (math.cos(math.radians(a0)), math.sin(math.radians(a0)))
            c = (segs[-1]["c"][0] + (r_prev - r) * n0[0], segs[-1]["c"][1] + (r_prev - r) * n0[1])
        segs.append(dict(type="arc", c=c, r=r, a0=a0, a1=a1))
    segs[0]["a0"] = lead_from
    segs[-1]["a1"] = tail_to
    return segs


def spec_cable(spec: dict) -> list[dict]:
    """Cable chain of a variant spec. `lead_from` (deg, default -150) is where the solver's polyline starts: on a
    circle it only shifts the arc-length origin (the tangent point and the lengths are the same), so the small
    circles of rework 1 use -240 to keep the brace leaving point away from the polyline start."""
    return cable_chain(spec["h_s"], spec["h_e"], lead_from=spec.get("lead_from", -150.0))


def today_cable_segments(cad: CadSnapshot) -> list[dict]:
    s = cad.cam.secondary_arcs
    return [dict(type="arc", c=tuple(a.center), r=a.radius, a0=a.a0_deg, a1=a.a1_deg) for a in s]


def polylines(prim_segs, cab_segs, step=STEP):
    return _chain_to_polyline(prim_segs, step), _chain_to_polyline(cab_segs, step)


# ---------------------------------------------------------------------------------------------- solving
def _design(base: DesignSpec, width: float, mode: str, dLp: float, dLs: float, e_gpa: float = 35.0) -> DesignSpec:
    d = base.model_copy(deep=True)
    ls = d.limbs_strings
    ls.limb_width_mm, ls.section_mode, ls.delta_Lp_mm, ls.delta_Ls_mm, ls.E_GPa = width, mode, dLp, dLs, e_gpa
    return d


def _to_cam(pt, axle, phi):
    r = math.radians(phi)
    c, s = math.cos(r), math.sin(r)
    dx, dy = pt[0] - axle[0], pt[1] - axle[1]
    return np.array([dx * c + dy * s, -dx * s + dy * c])


def _s_on_track(poly, q):
    pts, s_cum, _ = poly
    i = int(np.argmin(np.hypot(pts[:, 0] - q[0], pts[:, 1] - q[1])))
    return float(s_cum[i]), float(math.hypot(*(pts[i] - q)))


def solve(spec: dict, base: DesignSpec, cad: CadSnapshot, width: float, mode: str, dLp: float, dLs: float,
          hand: bool = False) -> dict:
    """One full solve of a cam/string/limb combination at E 35; forces at E 30/40 scale with E. The cam polylines
    take their step from the design's solver.cam_polyline_step_mm (0.025 = STEP in the preset)."""
    step = base.solver.cam_polyline_step_mm
    if spec["kind"] == "today":
        polys = _build_cam_polylines(cad.cam, step=step)
        prim_segs, cab_segs = None, today_cable_segments(cad)
    else:
        prim_segs = primary_segments(spec["s_p"])
        cab_segs = spec_cable(spec)
        polys = polylines(prim_segs, cab_segs, step)
    d = _design(base, width, mode, dLp, dLs)
    try:
        out, pr = DRAW_SIM.solve_at_string_x(d, cad, [LATCHED_X], length_kink_y=LENGTH_KINK_Y,
                                             cam_polylines=polys)
    except Exception as exc:  # no solution: recorded, not hidden
        return dict(ok=False, error=str(exc)[:200])
    b, f = out.brace, out.points[-1]
    lat = pr[0]
    i_one = limb_second_moment(width, 5.0, mode)
    ei2 = 2 * 35000.0 * i_one
    # limb use: energy against four limbs bent uniformly to the solved full-draw bending strain (eta, STR-02)
    kmax = 2 * (f.strain_pct / 100.0) / 5.0
    u_uniform = 2 * ei2 * kmax**2 * 182.0 / 2 / 1000.0  # J, both cams
    # where the strings leave the tracks (arc length from the fixed point), whole draw and over-travel
    sp, ss = [], []
    allpts = [b] + list(out.points) + list(out.overtravel_points)
    for st in allpts:
        sp.append(_s_on_track(polys[0], _to_cam(st.primary_tangent_xy, st.axle_xy, st.phi_deg))[0])
        ss.append(_s_on_track(polys[1], _to_cam(st.secondary_tangent_xy, st.axle_xy, st.phi_deg))[0])
    ang_s = [_cab_normal_deg(polys[1], _to_cam(st.secondary_tangent_xy, st.axle_xy, st.phi_deg)) for st in allpts]
    res = dict(
        ok=True, width=width, mode=mode, dLp=dLp, dLs=dLs, Lp=out.Lp_mm, Ls=out.Ls_mm, Lp0=out.Lp0_mm, Ls0=out.Ls0_mm,
        peak_N=out.peak_hook_N, dU_J=out.stored_energy_J, stroke=f.draw_mm,
        fill=1000.0 * out.stored_energy_J / (out.peak_hook_N * f.draw_mm),
        strain_bend_full=f.strain_pct, strain_total_full=f.strain_total_pct or float("nan"),
        strain_bend_peak=out.peak_strain_pct, brace_strain=b.strain_pct,
        brace_Tp=b.Tp_N, brace_Ts=b.Ts_N, rot=out.cam_rotation_deg, W_minus_dU=out.work_energy_diff_J,
        U_brace=b.U_J, U_full=f.U_J, eta_full=f.U_J / u_uniform, eta_dU=out.stored_energy_J / u_uniform,
        latched_N=lat.hook_N if lat else None, latched_dU=(lat.U_J - b.U_J) if lat else None,
        latched_strain_total=lat.strain_total_pct if lat else None,
        n_pts=len(out.points), n_ov=len(out.overtravel_points), ov_note=out.overtravel_note,
        ov_peak_N=max([p.hook_N for p in out.overtravel_points], default=None),
        ov_strain_total=max([p.strain_total_pct for p in out.overtravel_points], default=None),
        prim_s=[min(sp), max(sp)], prim_track_len=float(polys[0][1][-1]),
        cab_s=[min(ss), max(ss)], cab_track_len=float(polys[1][1][-1]),
        cab_normal_deg=[min(ang_s), max(ang_s)],
        dp=[min(abs(p.dp_mm) for p in out.points), max(abs(p.dp_mm) for p in out.points)],
        ds=[min(abs(p.ds_mm) for p in out.points), max(abs(p.ds_mm) for p in out.points)],
        brace_axle=list(b.axle_xy), brace_phi=b.phi_deg, full_axle=list(f.axle_xy), full_phi=f.phi_deg,
        curve=[[round(p.draw_mm, 3), round(p.hook_N, 3), round(p.Tp_N, 3), round(p.Ts_N, 3), round(p.phi_deg, 3),
                round(p.strain_total_pct or 0.0, 5)] for p in out.points],
    )
    # rework 1: brace against the frozen catch, cable tension (cable, anchor and CableKnob load)
    res.update(
        brace_x=float(b.x_B), catch_margin_mm=float(CATCH_SEAT_X_B - b.x_B),
        Ts_full_N=float(f.Ts_N), Tp_full_N=float(f.Tp_N),
        Ts_ov_max_N=max([p.Ts_N for p in out.overtravel_points], default=None),
        Tp_ov_max_N=max([p.Tp_N for p in out.overtravel_points], default=None),  # rework 3: primary post load
        ov_kink_y=out.overtravel_kink_y_B,
        cable_states=[[list(_to_cam(st.secondary_tangent_xy, st.axle_xy, st.phi_deg)),
                       list(_dir_to_cam(st.u_secondary if hasattr(st, "u_secondary") else _u_sec(st, d), st.phi_deg))]
                      for st in allpts],
        # rework 3 (audit STR-14.3 F1): the primary's free span in the cam frame, to place the primary eye's post
        primary_states=[[list(_to_cam(st.primary_tangent_xy, st.axle_xy, st.phi_deg)),
                         list(_dir_to_cam(st.u_primary if hasattr(st, "u_primary") else _u_prim(st), st.phi_deg))]
                        for st in allpts],
    )
    if hand:
        from px2_twin.sims.carriage_statics.sim import SIM as CARRIAGE_SIM

        try:  # the old `points` value (string at the CAD Load kink), kept for comparison only
            cs, _ = CARRIAGE_SIM.run(d, cad, {"draw_force": out})
            pk = max(cs.points, key=lambda p: p.hand_N)
            res["hand_points_N"], res["hand_points_at_draw_mm"] = float(pk.hand_N), float(pk.draw_mm)
        except Exception as exc:
            res["hand_points_N"], res["hand_points_error"] = float("nan"), str(exc)[:200]
        for ky in HOOK_KINK_Y:
            res[f"hooks_{ky:g}"] = hand_on_hooks(d, cad, polys, ky)
        h = res[f"hooks_{HOOK_KINK_Y[0]:g}"]
        res["hand_N"] = h.get("hand_peak_N", float("nan"))  # governing: outer face, whole travel
        res["hand_at_draw_mm"] = h.get("hand_peak_draw_mm")
    return res


def _dir_to_cam(u, phi):
    r = math.radians(phi)
    c, s = math.cos(r), math.sin(r)
    return np.array([u[0] * c + u[1] * s, -u[0] * s + u[1] * c])


def _u_sec(st, d):  # BraceState has no u_secondary: direction from the leaving point to the post centre
    p = np.array(d.limbs_strings.secondary_post_B, float) - np.array(st.secondary_tangent_xy, float)
    return p / np.linalg.norm(p)


def _u_prim(st):  # BraceState has no u_primary: direction from the leaving point to the string at the brace
    p = np.array([st.x_B, LENGTH_KINK_Y], float) - np.array(st.primary_tangent_xy, float)
    return p / np.linalg.norm(p)


def hand_on_hooks(d: DesignSpec, cad: CadSnapshot, polys, ky: float, length_kink_y: float | None = LENGTH_KINK_Y,
                  kink_r: float | None = None) -> dict:
    """Hand force at the grip over the whole cocking travel with the string on the hook plates, bent at y `ky`.

    The same string (length measured on the CAD path, LENGTH_KINK_Y) solved with the whole draw and the
    over-travel on the hooks (draw_force solve_at_string_x with kink_y), then carriage_statics: its own run over
    brace -> full draw, and its point solver (`_solve_point`) from full draw to the rear stop (rear pin
    carriage.rear_stop_x_B, seat carriage.hx) on draw_force's over-travel. This is STR-12's hook-held hand force
    (branch task/STR-12, not merged) computed with main's carriage_statics; both lists are on one holder. kink_r
    (STR-SEAT): the arc radius of the string centreline at the hooks (None = hook_pin_r_mm, as before)."""
    from px2_twin.sims.carriage_statics.sim import SIM as CARRIAGE_SIM
    from px2_twin.sims.carriage_statics.sim import _solve_point

    try:
        out, _ = DRAW_SIM.solve_at_string_x(d, cad, [], kink_y=ky, length_kink_y=length_kink_y, cam_polylines=polys,
                                            kink_r=kink_r)
        cs, _ = CARRIAGE_SIM.run(d, cad, {"draw_force": out})
    except Exception as exc:
        return dict(ok=False, error=str(exc)[:200])
    cg = d.carriage
    xb = out.brace.x_B
    x_full = min(p.string_x_B for p in out.points)
    x_end = float(cg.rear_stop_x_B + cg.hx)
    ovp = sorted(out.overtravel_points, key=lambda p: p.string_x_B)
    cands = [(p.hand_N, p.draw_mm, "draw") for p in cs.points]
    rs_hand = rs_F = None
    if ovp and float(ovp[0].string_x_B) <= x_end + 1e-9:
        oxs = np.array([p.string_x_B for p in ovp], float)
        ofs = np.array([p.hook_N for p in ovp], float)
        n = max(20, int(d.solver.carriage_samples))
        h = (xb - x_full) / (n - 1)
        sxs = [x_full - k * h for k in range(1, int((x_full - x_end) / h) + 1)] + [x_end]
        for sx in sxs:
            F = float(np.interp(sx, oxs, ofs))
            r = _solve_point(d, sx - cg.hx, F)
            cands.append((float(r["hand"]), float(xb - sx), "overtravel"))
        rs_hand, rs_F = cands[-1][0], float(np.interp(x_end, oxs, ofs))
    best = max(cands, key=lambda t: t[0])
    return dict(ok=True, kink_y=ky, hand_peak_N=best[0], hand_peak_draw_mm=best[1], hand_peak_in=best[2],
                hand_rear_stop_N=rs_hand, F_rear_stop_N=rs_F, rear_stop_string_x=x_end,
                F_full_N=float(out.points[-1].hook_N), strain_total_full=out.points[-1].strain_total_pct,
                ov_strain_total=max([p.strain_total_pct for p in ovp], default=None),
                dU_J=out.stored_energy_J, brace_x=float(xb))


def _cab_normal_deg(poly, q) -> float:
    """Angle (cam frame, deg) of the outward normal of the cable track where the cable leaves it (point q).

    The track runs CCW from its fixed point; tau = -d, so the forward direction is -tau and the outward
    normal is the forward direction rotated -90 deg."""
    pts, _, tau = poly
    i = min(int(np.argmin(np.hypot(pts[:, 0] - q[0], pts[:, 1] - q[1]))), len(tau) - 1)
    d = -tau[i]
    return math.degrees(math.atan2(-d[0], d[1]))


def size_strain(spec, base, cad, width, mode, dLs, target=STRAIN_TARGET_PCT, dLp0=20.0, hand=False):
    """Primary length (delta_Lp) that puts the full-draw strain (bending + membrane) at target. Secant on dLp."""
    def g(dlp):
        r = solve(spec, base, cad, width, mode, dlp, dLs)
        return (r["strain_total_full"] - target if r.get("ok") else None), r

    x0, x1 = dLp0, dLp0 + 6.0
    f0, r0 = g(x0)
    f1, r1 = g(x1)
    tries = 0
    while (f0 is None or f1 is None) and tries < 4:
        tries += 1
        x0, x1 = x0 - 8.0, x1 - 8.0
        f0, r0 = g(x0)
        f1, r1 = g(x1)
    if f0 is None or f1 is None:
        return dict(ok=False, error="no solution near the start lengths", spec=spec, width=width, dLs=dLs)
    for _ in range(10):
        if abs(f1) < 2e-4:
            break
        if f1 == f0:
            break
        x2 = x1 - f1 * (x1 - x0) / (f1 - f0)
        x2 = max(min(x2, x1 + 25.0), x1 - 25.0)
        f2, r2 = g(x2)
        if f2 is None:
            x2 = 0.5 * (x1 + x2)
            f2, r2 = g(x2)
            if f2 is None:
                break
        x0, f0, r0, x1, f1, r1 = x1, f1, r1, x2, f2, r2
    if abs(f1) >= 2e-4:
        return dict(ok=False, error=f"strain not sized: {f1 + target:.4f} %", spec=spec, width=width, dLs=dLs)
    if hand:
        r1 = solve(spec, base, cad, width, mode, x1, dLs, hand=True)
    r1["spec"] = spec
    return r1


def valid(r: dict) -> tuple[bool, str]:
    if not r.get("ok"):
        return False, r.get("error", "no solution")
    k30 = 30.0 / 35.0
    if r["brace_Tp"] * k30 < BRACE_T_MIN_N or r["brace_Ts"] * k30 < BRACE_T_MIN_N:
        return False, f"brace tension low (Tp {r['brace_Tp'] * k30:.1f} / Ts {r['brace_Ts'] * k30:.1f} N at E 30)"
    if r["rot"] > CAM_ROT_LIMIT_DEG:
        return False, f"cam rotation {r['rot']:.1f} deg"
    if r["W_minus_dU"] > 0.01 + 0.001 * r["dU_J"]:
        return False, "work != dU"
    # track margins: the string must leave >= 3 mm inside each end of each designed track
    if r["prim_s"][0] < 3.0 or r["prim_s"][1] > r["prim_track_len"] - 3.0:
        return False, f"primary leaves near a track end ({r['prim_s'][0]:.1f}..{r['prim_s'][1]:.1f} of {r['prim_track_len']:.1f})"
    if r["cab_s"][0] < 3.0 or r["cab_s"][1] > r["cab_track_len"] - 3.0:
        return False, f"cable leaves near a track end ({r['cab_s'][0]:.1f}..{r['cab_s'][1]:.1f} of {r['cab_track_len']:.1f})"
    # rework 1 (audit STR-14.1 F1): the frozen carriage must catch the brace (positions are E-free)
    if "brace_x" not in r:
        return False, "brace x not solved: catch not checked"
    if r["brace_x"] > CATCH_SEAT_X_B - CATCH_MARGIN_MM:
        return False, (f"brace x {r['brace_x']:.2f} is not {CATCH_MARGIN_MM} mm behind the catch seat "
                       f"{CATCH_SEAT_X_B} (margin {r['catch_margin_mm']:.2f} mm)")
    return True, ""


# ---------------------------------------------------------------------------------------------- jobs
def _job(args):
    spec, width, mode, dLs, hand = args
    cad = load_snapshot()
    base = load_preset(PRESET)
    t = time.time()
    r = size_strain(spec, base, cad, width, mode, dLs, hand=hand)
    r["runtime_s"] = time.time() - t
    r["valid"], r["reject"] = valid(r) if r.get("ok") else (False, r.get("error"))
    r.pop("curve", None) if not hand else None
    return r


SEARCH2 = dict(s_p=(1.0, 1.15, 1.3), h_s=(17.0, 21.0, 25.0), h_e=(9.0, 13.0, 17.0), dLs=(-8.0, 0.0))


def search2(procs: int) -> list[dict]:
    """Second pass (all of pass 1 is slack at brace at 0.77 %): smaller cable levers, larger primary."""
    jobs = [(dict(kind="variant", s_p=a, h_s=b, h_e=c), 30.0, "stadium", d, False)
            for a in SEARCH2["s_p"] for b in SEARCH2["h_s"] for c in SEARCH2["h_e"] for d in SEARCH2["dLs"] if c <= b]
    with ProcessPoolExecutor(max_workers=procs) as ex:
        return list(ex.map(_job, jobs))


SEARCH3 = dict(s_p=(1.3, 1.45, 1.6), h=(13.0, 15.0, 17.0))


def search3(procs: int) -> list[dict]:
    """Third pass: the valid points of pass 2 sit on its edge (h 17, s_p 1.3); constant lever, beyond it."""
    jobs = [(dict(kind="variant", s_p=a, h_s=h, h_e=h), 30.0, "stadium", 0.0, False)
            for a in SEARCH3["s_p"] for h in SEARCH3["h"]]
    with ProcessPoolExecutor(max_workers=procs) as ex:
        return list(ex.map(_job, jobs))


def search(procs: int) -> list[dict]:
    jobs = []
    for s_p in (0.85, 1.0, 1.15):
        for h_s in (25.0, 29.0, 33.0, 37.0):
            for h_e in (9.0, 13.0, 17.0, 21.0):
                for dLs in (-8.0, 0.0, 8.0):
                    jobs.append((dict(kind="variant", s_p=s_p, h_s=h_s, h_e=h_e), 30.0, "stadium", dLs, False))
    for dLs in (-8.0, 0.0, 8.0):
        jobs.append((dict(kind="today"), 30.0, "stadium", dLs, False))
    with ProcessPoolExecutor(max_workers=procs) as ex:
        return list(ex.map(_job, jobs))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("mode", choices=("search", "search2", "search3", "report", "convergence"))
    ap.add_argument("--procs", type=int, default=4)
    a = ap.parse_args()
    t = time.time()
    if a.mode == "search":
        rows = search(a.procs)
        (OUT_DIR / "cam_proposal_search.json").write_text(json.dumps(dict(
            note="STR-14 coarse map, 30 x 5 stadium limbs, full-draw strain (bending + membrane) sized to 0.77 % by "
                 "delta_Lp, E 35 (forces scale with E). simulated; E assumed.", rows=rows), indent=1), encoding="utf-8", newline="\n")
        print(f"{len(rows)} rows, {time.time() - t:.0f} s")
    elif a.mode == "search2":
        rows = search2(a.procs)
        (OUT_DIR / "cam_proposal_search2.json").write_text(json.dumps(dict(
            note="STR-14 second pass, as cam_proposal_search.json, smaller cable levers and larger primary.",
            rows=rows), indent=1), encoding="utf-8", newline="\n")
        print(f"{len(rows)} rows, {time.time() - t:.0f} s")
    elif a.mode == "search3":
        rows = search3(a.procs)
        (OUT_DIR / "cam_proposal_search3.json").write_text(json.dumps(dict(
            note="STR-14 third pass, constant cable lever h, primary scale s_p beyond pass 2.", rows=rows), indent=1),
            encoding="utf-8", newline="\n")
        print(f"{len(rows)} rows, {time.time() - t:.0f} s")
    elif a.mode == "convergence":
        from px2_twin.sims.string_opt import cam_report

        cam_report.convergence(a.procs)
    else:
        from px2_twin.sims.string_opt import cam_report

        cam_report.run(a.procs)


if __name__ == "__main__":
    main()
