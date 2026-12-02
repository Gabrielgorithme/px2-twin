"""STR-13: details of each pick (one full solve at its own width) and the tables of docs/strings/buildable.md.

For every pick (search_results.json and points_results.json in audit_out/str13, plus today's build):
- draw_force at the pick's width, E 35 (forces at E 30 and 40 by the exact E scaling, tested in test_sweep.py);
- hand force at the grip with carriage_statics on the as-built lever (preset asbuilt_2026_12_01: lever,
  plates_sliders, carriage sections), the draw design otherwise the frozen one;
- force at the rear stop, STR-09's way (positions.solve_positions at positions_string_x_B.rear_stop, on the hooks'
  outer face) - the merged STR-09 method;
- cable force on the post through the whole draw (magnitude, direction in B), its peak and where; the moment into
  the carrier at the root CAD-10 names (OutPlateV2 face y 12.5 for a body-plate bracket; the riser front edge
  x -235.64 for a between-limbs bracket; the M6 screw in the ear for a new Tensioner);
- the limb stack for widths over 25 mm (CAD-10 section 4: inner faces z 16.80 / 30.00 kept, centres moved out).

Usage: python -m px2_twin.sims.string_opt.buildable_report --workers 4
"""

from __future__ import annotations

import argparse
import json
import math
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import numpy as np

from px2_twin.core.cad_import import load_snapshot
from px2_twin.core.engine import load_preset
from px2_twin.sims.string_opt.buildable import (
    CAP_P1, CAP_P2, OUT, R6_END_CAD11, ROOT, T, envelope, k_section, post_numbers, regions, in_region, edge_distance,
    strain_total,
)
from px2_twin.sims.string_opt.mesh_track import primary_track
from px2_twin.sims.string_opt.metrics import run_metrics, with_overrides
from px2_twin.sims.string_opt.sweep import (
    CATCH_SEAT_X, KNOB_WITH_CABLE_R, POST0, PRESET, REF_E, cam_swept_radius, membrane_strain_pct, ref_cable_length,
)

ASBUILT = "asbuilt_2026_12_01"
BOLT_EFF = 0.65  # assumed (North Star 3)
TARGET_STORED_J = 41.0
PARTS_WIDE = "LimbClamp x4, LimbClampSpacer x4, M4x12 x8 (stack grown ~(w-25) per pair, CAD-10 section 4)"


def stack_z(width: float) -> dict:
    """Limb z centres and faces with the stack grown outward (inner faces kept at 16.80 / 30.00)."""
    env = envelope()
    lo_c, hi_c = env["z_band"]["limb_faces_z"]["centres"]
    g = max(0.0, width - 25.0) / 2.0
    zc = (lo_c - g, hi_c + g)
    return dict(z_centres=[zc[0], zc[1]], lower_limb_z=[zc[0] - width / 2, zc[0] + width / 2],
                upper_limb_z=[zc[1] - width / 2, zc[1] + width / 2], grown_per_side_mm=g)


def _design(dlp, ls_abs, post, width, E=REF_E, section_mode="scaled_25mm"):
    cad = load_snapshot()
    base = load_preset(PRESET)
    ls0 = ref_cable_length(POST0, cad)
    d = with_overrides(base, delta_Lp_mm=float(dlp), delta_Ls_mm=float(ls_abs) - ls0, secondary_post_B=tuple(post),
                       limb_width_mm=float(width), limb_thickness_mm=T, E_GPa=float(E), section_mode=section_mode)
    return d, cad


def detail(job: dict) -> dict:
    """Full solve of one pick at its own width, E 35."""
    from px2_twin.sims.carriage_statics.sim import SIM as CS
    from px2_twin.sims.string_opt.positions import holders, solve_positions

    post = (float(job["x"]), float(job["y"]))
    d, cad = _design(job["dLp"], job["ls"], post, job["width"])
    with primary_track("mesh"):
        out, m = run_metrics(d, cad)
        ab = load_preset(ASBUILT)
        dab = d.model_copy(update={k: getattr(ab, k) for k in ("lever", "plates_sliders", "carriage")})
        cs, _ = CS.run(dab, cad, {"draw_force": out})
        csf, _ = CS.run(d, cad, {"draw_force": out})
        pos = json.loads((ROOT / "docs" / "strings" / "positions_metrics.json").read_text(encoding="utf-8"))
        x_rear = float(pos["positions_string_x_B"]["rear_stop"])
        try:
            _, res = solve_positions(d, cad, {"rear_stop": x_rear}, kink_y=holders(d, cad)["hook_outer"]["kink_y"])
            rear = res["rear_stop"]
        except Exception as e:  # reported, not hidden
            rear = dict(error=str(e)[:120])
    hand = max(cs.points, key=lambda p: p.hand_N)
    handf = max(csf.points, key=lambda p: p.hand_N)
    # cable force on the post through the draw: Ts along post -> secondary tangent
    states = [("brace", 0.0, out.brace)] + [("draw", p.draw_mm, p) for p in out.points]
    cab = []
    for name, dr, st in states:
        tvec = np.array(st.secondary_tangent_xy, float) - np.array(post)
        u = tvec / np.linalg.norm(tvec)
        cab.append(dict(draw_mm=dr, Ts_N=float(st.Ts_N), Fx=float(st.Ts_N * u[0]), Fy=float(st.Ts_N * u[1]),
                        dir_deg=float(math.degrees(math.atan2(u[1], u[0])))))
    pk = max(cab, key=lambda c: c["Ts_N"])
    r = dict(
        job=job, status="ok", peak_N=m.peak_hook_N, stored_J=m.stored_energy_J, fill=m.fill_factor, stroke_mm=m.stroke_mm,
        brace_x=m.brace_x_B, catch_margin_mm=CATCH_SEAT_X - m.brace_x_B, strain_bend_pct=m.peak_strain_pct,
        cam_rot_deg=m.cam_rotation_deg, brace_Tp_N=m.brace_Tp_N, brace_Ts_N=m.brace_Ts_N,
        axle_full_N=m.axle_full.F_N, hand_asbuilt_N=float(hand.hand_N), hand_asbuilt_at_draw_mm=float(hand.draw_mm),
        hand_frozen_lever_N=float(handf.hand_N), work_err_mJ=m.work_energy_diff_J * 1000.0,
        rear_stop=dict(string_x_B=x_rear, holder="hook_outer", **({k: rear.get(k) for k in ("hook_N", "strain_pct", "Tp_N", "Ts_N")}
                                                                    if "error" not in rear else rear)),
        cable_on_post=dict(peak_Ts_N=pk["Ts_N"], at_draw_mm=pk["draw_mm"], dir_deg_at_peak=pk["dir_deg"],
                           brace=cab[0], full=cab[-1], curve=cab[:: max(1, len(cab) // 40)] + [cab[-1]],
                           curve_full=cab),
        curve=dict(draw=[p.draw_mm for p in out.points], hook=[p.hook_N for p in out.points]),
        pri_leave_brace_deg=None,
    )
    from px2_twin.sims.string_opt.sweep import post_axle_fields
    pa = post_axle_fields(out, post)
    r.update(pri_leave_brace_deg=pa["pri_leave_brace_deg"], pri_leave_full_deg=pa["pri_leave_full_deg"],
             post_axle_min_mm=pa["post_axle_min_mm"], sec_leave_max_deg=pa["sec_leave_max_deg"],
             flat_at_brace=bool(pa["pri_leave_brace_deg"] < R6_END_CAD11),
             flange_to_cam_pitch_mm=pa["post_axle_min_mm"] - cam_swept_radius() - post_numbers()["flange_R"])
    # membrane bound (map_report convention): the full axle load as axial force on 2 limbs of area w*t
    r["strain_membrane_pct"] = 100.0 * m.axle_full.F_N / (2.0 * REF_E * 1000.0 * job["width"] * T)
    r["strain_total_pct"] = r["strain_bend_pct"] + r["strain_membrane_pct"]
    # STR-09's own bending + membrane field (max over s, E-free), where the solver gives it
    st9 = [p.strain_total_pct for p in out.points if p.strain_total_pct is not None]
    r["strain_total_str09_pct"] = max(st9) if st9 else None
    r["Lp_mm"], r["Ls_mm"] = float(out.Lp_mm), float(out.Ls_mm)
    r["min_Tp_N"] = min([out.brace.Tp_N] + [p.Tp_N for p in out.points])
    r["min_Ts_N"] = min([out.brace.Ts_N] + [p.Ts_N for p in out.points])
    # plan-view distance from the post centre to the primary string (cam tangent -> string at the nut), every pose:
    # the post screw head at groove z 21.18 stands about 23.68 against the primary at 23.89 (CAD-10 r4, 0.21 mm),
    # so a head under the primary is flagged (head radius taken as the flange R 7.5, an upper bound: assumed)
    dmin = 1e9
    for p in out.points:
        a = np.array(p.primary_tangent_xy, float)
        b = np.array((p.string_x_B, p.kink_y_B if p.kink_y_B is not None else 0.0), float)
        ab = b - a
        tpar = float(np.clip(np.dot(np.array(post) - a, ab) / max(np.dot(ab, ab), 1e-12), 0.0, 1.0))
        dmin = min(dmin, float(np.linalg.norm(np.array(post) - (a + tpar * ab))))
    r["post_to_primary_min_mm"] = dmin
    r["head_under_primary"] = bool(dmin < post_numbers()["flange_R"])
    r["geometry"] = dict(axle=[list(out.brace.axle_xy)] + [list(p.axle_xy) for p in out.points],
                         limb_brace=out.brace.limb_xy, limb_full=out.points[-1].limb_xy,
                         sec_tan_brace=list(out.brace.secondary_tangent_xy),
                         sec_tan_full=list(out.points[-1].secondary_tangent_xy),
                         pri_tan_brace=list(out.brace.primary_tangent_xy), brace_x=out.brace.x_B,
                         pri_tan_full=list(out.points[-1].primary_tangent_xy), full_x=out.points[-1].string_x_B)
    if job["width"] > 25.0 + 1e-9:
        r["stack"] = stack_z(job["width"])
    return r


def riser_front_edge() -> list[tuple[float, float]]:
    """End points of the RiserLeft front edge (+Y), read from CAD-10's riser outline: the outline vertices within
    0.05 mm of the riser's front x (carriers.Between_limbs_+Y.material.riser.x max)."""
    c = envelope()["carriers"]["Between_limbs_+Y"]
    xf = max(c["material"]["riser"]["x"])
    pts = []
    for poly in c["riser_outline"]["coordinates"]:
        for ring in poly:
            pts += [tuple(map(float, v)) for v in ring if abs(v[0] - xf) < 0.05]
    ys = sorted(p[1] for p in pts)
    return [(xf, ys[0]), (xf, ys[-1])]


def _moment_over_draw(post, root_pts, curve) -> dict:
    """Full in-plane moment Mz = rx*Fy - ry*Fx (r from the root point to the post) through the whole draw, for each
    root point; the worst root point and pose are kept. Also the bound |F|max * |r|max (any force direction)."""
    x, y = post
    best = None
    for rp in root_pts:
        rx, ry = x - rp[0], y - rp[1]
        for c in curve:
            mz = abs(rx * c["Fy"] - ry * c["Fx"])
            if best is None or mz > best[0]:
                best = (mz, rp, c)
    rmax = max(math.hypot(x - p[0], y - p[1]) for p in root_pts)
    fmax = max(c["Ts_N"] for c in curve)
    return dict(M_inplane_max_Nm=best[0] / 1000.0, at_root_point=list(best[1]), at_draw_mm=best[2]["draw_mm"],
                arm_mm=rmax, M_bound_Nm=fmax * rmax / 1000.0)


def root_moment(carrier: str, post, curve: list[dict]) -> dict:
    """Moment into the carrier root, N*m, from the cable force on the post through the whole draw (in-plane, groove
    z 21.18). Audit STR-13.1 F3: the arm is the distance from the post to the root point (not its x component), and
    the moment is the full rx*Fy - ry*Fx, at the worst root point and pose."""
    x, y = post
    if carrier in ("body", "point_body"):
        # OutPlateV2 outer face y 12.5 (CAD-10 carriers.Body_plates_+Y.material.face_y); root point opposite the post
        r = _moment_over_draw(post, [(x, 12.5)], curve)
        return dict(root="OutPlateV2 outer face y 12.5, at x of the post", **r)
    if carrier in ("between", "point_between"):
        r = _moment_over_draw(post, riser_front_edge(), curve)
        # CAD-10 (report, B(-115, 45)): "a bracket from the OutPlateV2 face", reach |y| - 12.5
        alt = _moment_over_draw(post, [(x, 12.5)], curve)
        return dict(root="RiserLeft front edge x -235.64 (y %.2f-%.2f, CAD-10 riser outline)" % tuple(
            p[1] for p in riser_front_edge()), **r,
                    alt=dict(root="OutPlateV2 outer face y 12.5, at x of the post (CAD-10's root for B(-115, 45))", **alt))
    if carrier == "ear":
        h = post_numbers()["groove_z_slot"] - (12.9 + 18.0) / 2.0
        fmax = max(c["Ts_N"] for c in curve)
        return dict(root="M6 screw at the ear mid-plane z 15.45 (CAD-10 names no root for a new ear)", arm_mm=h,
                    M_bound_Nm=fmax * h / 1000.0, M_inplane_max_Nm=None)
    return dict(root="today's slot, no new carrier")


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("--workers", type=int, required=True)
    a = ap.parse_args(argv)
    jobs = picks_to_detail()
    with ProcessPoolExecutor(max_workers=a.workers) as ex:
        res = list(ex.map(detail, jobs))
    (OUT / "details.json").write_text(json.dumps(res, indent=1))
    print(len(res), "details")


def picks_to_detail() -> list[dict]:
    """One job per (carrier, family) pick at its width; P2 picks at 25 and at 30 mm; today's build first."""
    jobs = [dict(name="today", carrier="slot", fam="today", x=POST0[0], y=POST0[1], dLp=20.0,
                 ls=ref_cable_length(POST0), width=20.0)]
    from px2_twin.sims.string_opt.buildable_global import best_per_family

    src = {}
    # knob slot and new ear: the local search of buildable.py; body plates and between the limbs: the best of the
    # seeded searches of the global pass (audit STR-13.1 F1); the CAD-10 points: buildable_points.py
    for key, v in (json.loads((OUT / "search_results.json").read_text()) if (OUT / "search_results.json").exists()
                   else {}).items():
        if key.split("|")[0] in ("slot", "ear"):
            src[key] = v
    src.update(best_per_family())
    if (OUT / "points_results.json").exists():
        src.update(json.loads((OUT / "points_results.json").read_text()))
    if True:
        for key, v in src.items():
            if v.get("E", -1) <= 0:
                continue
            car, fam = key.split("|")
            from px2_twin.sims.string_opt.sweep import width_for_peak
            from px2_twin.sims.string_opt.buildable import Store, _key, evaluate
            st = Store()
            cap = CAP_P1 if fam.startswith("P1") else CAP_P2
            row = st.cache[_key(v["x"], v["y"], v["ls"], cap)]
            # P2 at 25 mm: the global pass has its own P2_w25 search; a CAD-10 point (fixed anchor) is re-solved at 25 mm
            fams = ["P2_w25", "P2"] if (fam == "P2" and f"{car}|P2_w25" not in src) else [fam]
            for f in fams:
                ev = evaluate(row, f)
                jobs.append(dict(name=key + ("" if f == fam else "_w25"), carrier=car, fam=f, x=v["x"], y=v["y"],
                                 dLp=row["dLp_mm"], ls=v["ls"], width=round(ev["width"], 3)))
    return jobs


if __name__ == "__main__":
    main()
