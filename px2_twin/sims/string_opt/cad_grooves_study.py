"""STR-15: the draw curve on the cam grooves the part really has (CAD-11), against the twin's R6-to-61.9 track.

Usage (repo root):
    python -m px2_twin.sims.string_opt.cad_grooves_study [--workers 4] [--out docs/strings]

Writes <out>/cad_grooves_metrics.json and <out>/cad_grooves_curve_E35.csv. Read-only on presets and snapshots.

Parts (all `simulated` on CAD geometry; E `assumed` 30/35/40):
1. Today's build (STR-11: the CAD's Load string, half length measured at kink y 3.5236, + delta_Lp 20), on the
   twin's track and on the CAD grooves, E 30/35/40 solved directly (not scaled). Hooks (kink y 10.000, CAD-11) from
   brace to full draw and on to the rear stop at both CAD-11 seats; nut (3.5236, the CAD string) at the latch.
   Where the primary and the cable leave the cam at every solved state.
2. STR-02 map: every row's primary leaving angle (map_sweep.csv), counted against the CAD's 132.079 deg.
3. The STR-02 headline picks (map_summary.json `details`) and the STR-13 rows (branch task/STR-13,
   buildable_summary.json, read with git show), solved again at E 35 on the mesh track (what they were solved on)
   and on the CAD grooves, with the wrap over the whole draw.
4. The straight built straight (default) or as an R 400 / 1600 arc, and the solver steps halved twice, on one
   build that runs over the straight.
5. Hook edge: the turn angle and the force on each plate's sharp edge from the solves of part 1.
"""

from __future__ import annotations

import argparse
import csv
import json
import math
import subprocess
import time
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import numpy as np

from px2_twin.core.cad_import import load_snapshot
from px2_twin.core.engine import load_preset
from px2_twin.sims.draw_force.sim import SIM as DRAW_SIM
from px2_twin.sims.string_opt import cad_grooves as cg
from px2_twin.sims.string_opt.mesh_track import primary_track
from px2_twin.sims.string_opt.metrics import curve_metrics, with_overrides, with_solver

ROOT = Path(__file__).resolve().parents[3]
PRESET = "frozen_2026_11_29"
E_RANGE = (30.0, 35.0, 40.0)
BUILD_LENGTH_KINK_Y = 3.5236  # STR-11: CAD Load string, kink arc centre y (CAD-02 strings.anchors.primary.kink_arc)
NUT_KINK_Y = 3.5236  # the CAD string sketch's bend at the nut (STR-11 build); CAD-11's rule gives 2.900 R2.0
HOOK_KINK_Y = 10.0  # CAD-11 hooks.kink_construction.hook: y 10.000, R1.5, sharp edge
LATCHED_X = -183.135  # live latch_contact (STR-11)
REAR_STOP_LATCH_SEAT_X = -185.440  # live latch_contact rear stop (STR-11), listed beside the CAD seats
CORD_D_MM = 3.0  # CAD-11 groove_section / hook notch: Ø3 cord (the CAD's; serving and real string not in the CAD)
STR13_REF = "origin/task/STR-13"
STR13_FILE = "docs/strings/buildable_summary.json"


# ---------------------------------------------------------------------------------------------------- helpers
def _track_ctx(track: str, flat_radius: float | None = None):
    if track == "twin":
        return cg.cad_track("twin", "twin")
    if track == "cad":
        return cg.cad_track("cad", "cad", flat_radius)
    if track == "cad_primary_only":
        return cg.cad_track("cad", "twin", flat_radius)
    if track == "mesh":
        return primary_track("mesh")
    raise ValueError(track)


def _states(out, probes=()) -> list:
    return [out.brace] + list(out.points) + list(out.overtravel_points) + [p for p in probes if p is not None]


def wrap_summary(out, probes=(), g=None) -> dict:
    g = g or cg.load_grooves()
    pri = [cg.primary_leave(s, g) for s in _states(out, probes)]
    cab = [cg.cable_leave(s, g) for s in _states(out, probes)]
    i_min = int(np.argmax([r["s_mm"] for r in pri]))
    j_max = int(np.argmax([r["s_mm"] for r in cab]))
    draws = [0.0] + [p.draw_mm for p in list(out.points) + list(out.overtravel_points)] + [
        p.draw_mm for p in probes if p is not None]
    return dict(
        primary_brace=pri[0], primary_full_draw=pri[len(out.points)],
        primary_furthest=dict(pri[i_min], draw_mm=draws[i_min]),
        primary_min_angle_about_R6_deg=min(r["angle_about_R6_deg"] for r in pri),
        primary_passes_132_079=bool(any(r["past_R6_groove_end"] for r in pri)),
        primary_n_states_past=int(sum(r["past_R6_groove_end"] for r in pri)),
        primary_draw_range_past_mm=([min(d for d, r in zip(draws, pri) if r["past_R6_groove_end"]),
                                     max(d for d, r in zip(draws, pri) if r["past_R6_groove_end"])]
                                    if any(r["past_R6_groove_end"] for r in pri) else None),
        cable_brace=cab[0], cable_furthest=dict(cab[j_max], draw_mm=draws[j_max]),
        cable_max_angle_about_R28_deg=max(r["angle_about_R28_deg"] for r in cab),
        cable_passes_R28_end=bool(any(r["past_R28_end"] for r in cab)),
        n_states=len(pri),
    )


def _curve(out) -> tuple[np.ndarray, np.ndarray]:
    pts = sorted(list(out.points) + list(out.overtravel_points), key=lambda p: -p.string_x_B)
    xs = np.array([p.string_x_B for p in pts])
    fs = np.array([p.hook_N for p in pts])
    keep = np.r_[True, np.abs(np.diff(xs)) > 1e-9]
    return xs[keep], fs[keep]


def _pm(p, brace) -> dict | None:
    if p is None:
        return None
    return dict(string_x_B=p.string_x_B, draw_mm=p.draw_mm, hook_N=p.hook_N, Tp_N=p.Tp_N, Ts_N=p.Ts_N,
                U_J=p.U_J, U_above_brace_J=p.U_J - brace.U_J, strain_bending_pct=p.strain_pct,
                strain_with_membrane_pct=p.strain_total_pct, phi_deg=p.phi_deg,
                cam_rotation_deg=abs(p.phi_deg - brace.phi_deg), u_primary=list(p.u_primary),
                kink_y_B=p.kink_y_B, turn_at_kink_deg=math.degrees(math.acos(max(-1.0, min(1.0, -p.u_primary[1])))))


# ---------------------------------------------------------------------------------------------- 1. the build
def build_positions(base=None, cad=None) -> dict:
    cad = cad or load_snapshot()
    base = base or load_preset(PRESET)
    g = cg.load_grooves()
    df, _ = DRAW_SIM.run(base, cad, {})
    rear_pin = float(base.carriage.rear_stop_x_B)
    seats = g["hooks"]["seats_C"]
    return dict(
        full_draw=float(df.points[-1].string_x_B), latched=LATCHED_X, rear_stop_latch_seat=REAR_STOP_LATCH_SEAT_X,
        rear_stop_notch_bottom=rear_pin + float(seats["notch_bottom"][0]),
        rear_stop_no_sliding=rear_pin + float(seats["no_sliding"][0]),
        rear_stop_handoff_seat=rear_pin + float(seats["handoff"][0]),
        rear_pin_at_rear_stop_x_B=rear_pin,
        source=dict(full_draw="draw_force engine run, frozen preset, last point (STR-01/STR-11)",
                    latched="latch_contact (STR-11)", rear_stop_latch_seat="latch_contact (STR-11)",
                    seats=f"{cg.SNAPSHOT_REL} hooks.seat_points: rear pin x at the rear stop "
                          f"(carriage.rear_stop_x_B {rear_pin}) + seat C x"),
    )


def build_job(args) -> dict:
    track, E, holder, xs, flat_radius = args
    cad = load_snapshot()
    d = with_overrides(load_preset(PRESET), E_GPa=float(E))
    ky = HOOK_KINK_Y if holder == "hooks" else NUT_KINK_Y
    names = list(xs)
    with _track_ctx(track, flat_radius):
        out, pr = DRAW_SIM.solve_at_string_x(d, cad, [xs[n] for n in names], kink_y=ky,
                                             length_kink_y=BUILD_LENGTH_KINK_Y)
    probes = dict(zip(names, pr))
    m = curve_metrics(out, d, cad)
    full = out.points[-1]
    x, f = _curve(out)
    return dict(
        track=track, E_GPa=E, holder=holder, kink_y_B=ky, flat_radius=flat_radius,
        Lp_mm=out.Lp_mm, Ls_mm=out.Ls_mm, Lp0_mm=out.Lp0_mm, Ls0_mm=out.Ls0_mm,
        brace=dict(x_B=out.brace.x_B, Tp_N=out.brace.Tp_N, Ts_N=out.brace.Ts_N, U_J=out.brace.U_J,
                   phi_deg=out.brace.phi_deg),
        full_draw=dict(string_x_B=full.string_x_B, hook_N=full.hook_N, dU_J=full.U_J - out.brace.U_J,
                       stroke_mm=full.draw_mm, fill=1000.0 * (full.U_J - out.brace.U_J) / (out.peak_hook_N * full.draw_mm),
                       peak_N=out.peak_hook_N, cam_rotation_deg=out.cam_rotation_deg,
                       work_minus_dU_J=out.work_energy_diff_J, strain_bending_pct=full.strain_pct,
                       strain_with_membrane_pct=full.strain_total_pct),
        metrics=dict(F_mid_over_peak=float(np.interp(0.5 * full.draw_mm, [p.draw_mm for p in out.points],
                                                     [p.hook_N for p in out.points])) / out.peak_hook_N,
                     monotonic=m.monotonic, slack=m.slack),
        positions={n: _pm(p, out.brace) for n, p in probes.items()},
        wrap=wrap_summary(out, pr),
        curve=dict(string_x_B=x.tolist(), hook_N=f.tolist()),
    )


# ---------------------------------------------------------------------------- 2./3. STR-02 and STR-13 builds
def str02_rows(path: Path = ROOT / "docs" / "strings" / "map_sweep.csv", r6_end: float = 132.079) -> dict:
    rows = list(csv.DictReader(open(path, encoding="utf-8")))

    def num(v):
        try:
            return float(v)
        except (TypeError, ValueError):
            return None

    solved = [r for r in rows if num(r.get("pri_leave_min_deg")) is not None]
    past = [r for r in solved if num(r["pri_leave_min_deg"]) < r6_end]
    ok = [r for r in solved if r["status"] == "ok"]
    valid = [r for r in solved if r.get("reject_1.0_w30") == "valid"]

    def cnt(rs):
        return dict(
            n=len(rs),
            past_at_some_state=sum(num(r["pri_leave_min_deg"]) < r6_end for r in rs),
            past_at_brace=sum(num(r["pri_leave_brace_deg"]) < r6_end for r in rs),
            past_at_full_draw=sum(num(r["pri_leave_full_deg"]) < r6_end for r in rs),
            past_only_mid_draw=sum(num(r["pri_leave_min_deg"]) < r6_end and num(r["pri_leave_brace_deg"]) >= r6_end
                                   and num(r["pri_leave_full_deg"]) >= r6_end for r in rs),
            by_track={t: sum(1 for r in rs if r["track"] == t and num(r["pri_leave_min_deg"]) < r6_end)
                      for t in ("twin", "mesh")},
            twin_track_past_only_mid_draw=sum(
                r["track"] == "twin" and num(r["pri_leave_min_deg"]) < r6_end
                and num(r["pri_leave_brace_deg"]) >= r6_end and num(r["pri_leave_full_deg"]) >= r6_end for r in rs),
            twin_track_brace_or_full_between_131_82_and_132_079=sum(
                r["track"] == "twin" and any(131.82 <= num(r[k]) < r6_end for k in ("pri_leave_brace_deg",
                                                                                     "pri_leave_full_deg"))
                for r in rs),
            cable_past_56_528=sum((num(r.get("sec_leave_max_deg")) or -1e9) > 56.528 for r in rs),
        )

    return dict(source="docs/strings/map_sweep.csv (STR-02), pri_leave_{brace,full,min}_deg about the R6 centre",
                r6_end_deg=r6_end, all_solved=cnt(solved), status_ok=cnt(ok), valid_t5_1p0_w30=cnt(valid),
                past_ok=cnt(past))


def str02_builds() -> list[dict]:
    d = json.loads((ROOT / "docs" / "strings" / "map_summary.json").read_text(encoding="utf-8"))
    seen, out = set(), []
    for name, v in d["details"].items():
        if name.startswith(("conv |", "flat |", "twin |", "main pick")):
            continue
        i = v["inputs"]
        key = (i["dLp_mm"], tuple(i["post_B"]), i["ls_abs"], i["dLs_rel_mm"], round(i["width_mm"], 3), i["thickness_mm"])
        if key in seen:
            continue
        seen.add(key)
        out.append(dict(source="STR-02", name=name, dLp_mm=i["dLp_mm"], dLs_rel_mm=i["dLs_rel_mm"],
                        post=list(i["post_B"]), ls_abs=i["ls_abs"], width=i["width_mm"], thick=i["thickness_mm"],
                        track_was=i["track"], stored_J_was=v["metrics"]["stored_energy_J"],
                        peak_N_was=v["metrics"]["peak_hook_N"]))
    return out


def str13_builds(lp0: float) -> list[dict]:
    try:
        txt = subprocess.run(["git", "show", f"{STR13_REF}:{STR13_FILE}"], cwd=ROOT, capture_output=True, text=True,
                             check=True, encoding="utf-8").stdout
    except Exception as exc:  # branch not fetched: say so in the output
        return [dict(source="STR-13", error=repr(exc))]
    d = json.loads(txt)
    seen, out = set(), []
    for r in [d["today"]] + d["rows"]:
        key = (r["x"], r["y"], round(r["Lp_half_mm"], 6), round(r["Ls_mm"], 6), round(r["width"], 4))
        if key in seen:
            continue
        seen.add(key)
        out.append(dict(source="STR-13", name=r["name"], family=r["family"], carrier=r["carrier"],
                        dLp_mm=r["Lp_half_mm"] - lp0, dLs_rel_mm=None, post=[r["x"], r["y"]], ls_abs=r["Ls_mm"],
                        width=r["width"], thick=5.0, track_was="mesh", stored_J_was=r["stored_J"],
                        peak_N_was=r["peak_E35"], wrap_brace_was=r["wrap_brace"], wrap_full_was=r["wrap_full"]))
    return out


def map_job(args) -> dict:
    b, track, flat_radius, solver = args
    from px2_twin.sims.string_opt.sweep import POST0, _hand, ref_cable_length

    cad = load_snapshot()
    base = load_preset(PRESET)
    ls0 = ref_cable_length(POST0, cad)
    if b["ls_abs"] is not None:
        dls = float(b["ls_abs"]) - ls0
    else:
        dls = ref_cable_length(tuple(b["post"]), cad) - ls0 + float(b["dLs_rel_mm"])
    d = with_overrides(base, delta_Lp_mm=float(b["dLp_mm"]), delta_Ls_mm=dls, secondary_post_B=tuple(b["post"]),
                       limb_width_mm=float(b["width"]), limb_thickness_mm=float(b["thick"]), E_GPa=35.0,
                       section_mode="scaled_25mm")
    if solver:
        d = with_solver(d, **solver)
    res = dict(build=b, track=track, flat_radius=flat_radius, solver=solver)
    try:
        with _track_ctx(track, flat_radius):
            out, _ = DRAW_SIM.run(d, cad, {})
            m = curve_metrics(out, d, cad)
            hand = _hand(d, cad, out)
    except Exception as exc:
        res.update(error=repr(exc)[:200])
        return res
    x, f = _curve(out)
    res.update(
        stored_J=m.stored_energy_J, peak_N=m.peak_hook_N, fill=m.fill_factor, stroke_mm=m.stroke_mm,
        strain_pct=m.peak_strain_pct, cam_rotation_deg=m.cam_rotation_deg, brace_x_B=m.brace_x_B,
        brace_Tp_N=m.brace_Tp_N, brace_Ts_N=m.brace_Ts_N, work_err_mJ=1000.0 * m.work_energy_diff_J,
        monotonic=m.monotonic, slack=m.slack, hand_N=hand[0], hand_at_draw_mm=hand[1],
        min_Tp_N=min([out.brace.Tp_N] + [p.Tp_N for p in out.points]),
        F_mid_over_peak=float(np.interp(0.5 * m.stroke_mm, [p.draw_mm for p in out.points],
                                        [p.hook_N for p in out.points])) / m.peak_hook_N,
        wrap=wrap_summary(out), curve=dict(string_x_B=x.tolist(), hook_N=f.tolist()))
    return res


def curve_diff(a: dict, b: dict) -> dict:
    """b against a, on a's string x grid where both exist."""
    xa, fa = np.array(a["string_x_B"]), np.array(a["hook_N"])
    xb, fb = np.array(b["string_x_B"]), np.array(b["hook_N"])
    lo, hi = max(xa.min(), xb.min()), min(xa.max(), xb.max())
    m = (xa >= lo) & (xa <= hi)
    fbi = np.interp(xa[m], xb[::-1], fb[::-1]) if xb[0] > xb[-1] else np.interp(xa[m], xb, fb)
    dd = fbi - fa[m]
    i = int(np.argmax(np.abs(dd)))
    return dict(max_abs_dF_N=float(np.abs(dd).max()), at_string_x_B=float(xa[m][i]), dF_there_N=float(dd[i]),
                F_there_N=float(fa[m][i]), n=int(m.sum()))


# ------------------------------------------------------------------------------------------------ 5. hook edge
def hook_edge(p: dict) -> dict:
    """Force of the cord on one plate's outer edge (|y| 10.000, sharp 90 deg, CAD-11), from a hook-held state.

    Resultant 2 Tp sin(turn / 2) (= the side load Tp (1 - |u_y|) and the x load hook/2 together). Spread over a
    contact the width of the cord (Ø3, assumed: no flattening) it is a line load along the edge. Bearing pressure
    on a radius: Tp / (rho d), rho = the cord centreline radius (edge radius + 1.5)."""
    tp, turn = p["Tp_N"], p["turn_at_kink_deg"]
    res = 2.0 * tp * math.sin(math.radians(turn) / 2.0)
    return dict(Tp_N=tp, turn_deg=turn, resultant_per_plate_N=res,
                side_per_plate_N=tp * (1.0 - abs(p["u_primary"][1])), x_per_plate_N=p["hook_N"] / 2.0,
                line_load_N_per_mm_over_cord_width=res / CORD_D_MM,
                bearing_pressure_MPa={f"edge_R{r:g}": tp / ((r + CORD_D_MM / 2.0) * CORD_D_MM)
                                      for r in (0.0, 0.5, 1.0, 1.5, 3.0, 4.5)})


# ------------------------------------------------------------------------------------------------------- main
def main(argv=None) -> dict:
    ap = argparse.ArgumentParser()
    ap.add_argument("--workers", type=int, default=4)
    ap.add_argument("--out", type=Path, default=ROOT / "docs" / "strings")
    ap.add_argument("--skip-maps", action="store_true")
    a = ap.parse_args(argv)
    t0 = time.perf_counter()
    g = cg.load_grooves()
    cad = load_snapshot()
    base = load_preset(PRESET)
    xs = build_positions(base, cad)
    hook_xs = {k: xs[k] for k in ("full_draw", "rear_stop_latch_seat", "rear_stop_notch_bottom",
                                  "rear_stop_no_sliding", "rear_stop_handoff_seat")}
    nut_xs = {"latched": xs["latched"], "full_draw": xs["full_draw"]}
    res: dict = dict(
        task="STR-15", preset=PRESET, snapshot_tracks=cg.SNAPSHOT_REL, provenance="simulated (draw_force) on CAD "
        "geometry; E assumed 30-40 GPa; hook seat choice assumed (both run); cord Ø3 is the CAD's",
        grooves=g, positions_string_x_B=xs,
        build=dict(length_kink_y_B=BUILD_LENGTH_KINK_Y, delta_Lp_mm=base.limbs_strings.delta_Lp_mm,
                   nut_kink_y_B=NUT_KINK_Y, hook_kink_y_B=HOOK_KINK_Y, note="STR-11 build: CAD Load string + 20"),
    )
    jobs = [(tr, E, h, hook_xs if h == "hooks" else nut_xs, None)
            for tr in ("twin", "cad") for E in E_RANGE for h in ("hooks", "nut")]
    with ProcessPoolExecutor(max_workers=a.workers) as ex:
        runs = list(ex.map(build_job, jobs))
    print(f"build: {time.perf_counter() - t0:.0f} s", flush=True)
    B: dict = {}
    for r in runs:
        B.setdefault(r["track"], {}).setdefault(f"{r['E_GPa']:.0f}", {})[r["holder"]] = r
    res["build_runs"] = {tr: {E: {h: {k: v for k, v in r.items() if k != "curve"} for h, r in hs.items()}
                              for E, hs in es.items()} for tr, es in B.items()}
    cmp = {}
    for E in ("30", "35", "40"):
        cmp[E] = {}
        for h in ("hooks", "nut"):
            tw, cd = B["twin"][E][h], B["cad"][E][h]
            row = dict(curve=curve_diff(tw["curve"], cd["curve"]),
                       full_draw={k: cd["full_draw"][k] - tw["full_draw"][k] for k in tw["full_draw"]},
                       brace={k: cd["brace"][k] - tw["brace"][k] for k in tw["brace"]},
                       Lp_mm=cd["Lp_mm"] - tw["Lp_mm"], Ls_mm=cd["Ls_mm"] - tw["Ls_mm"],
                       positions={n: (None if tw["positions"][n] is None or cd["positions"][n] is None else
                                      {k: cd["positions"][n][k] - tw["positions"][n][k]
                                       for k in ("hook_N", "U_above_brace_J", "Tp_N", "Ts_N", "strain_bending_pct")})
                                  for n in tw["positions"]})
            cmp[E][h] = row
    res["build_cad_minus_twin"] = cmp
    res["hook_edge"] = {E: {n: hook_edge(B["cad"][E]["hooks"]["positions"][n])
                            for n in hook_xs if B["cad"][E]["hooks"]["positions"][n] is not None}
                        for E in ("30", "35", "40")}
    # curve csv, E 35, hooks: both tracks
    a.out.mkdir(parents=True, exist_ok=True)
    with open(a.out / "cad_grooves_curve_E35.csv", "w", newline="\n", encoding="utf-8") as fh:
        w = csv.writer(fh, lineterminator="\n")
        w.writerow(["holder", "track", "string_x_B", "hook_N"])
        for h in ("hooks", "nut"):
            for tr in ("twin", "cad"):
                c = B[tr]["35"][h]["curve"]
                for x, f in zip(c["string_x_B"], c["hook_N"]):
                    w.writerow([h, tr, f"{x:.4f}", f"{f:.4f}"])

    if not a.skip_maps:
        res["str02_map_rows"] = str02_rows()
        df, _ = DRAW_SIM.run(base, cad, {})
        lp0 = df.Lp0_mm
        builds = str02_builds() + str13_builds(lp0)
        for i, b in enumerate(builds):
            b["id"] = i
        res["str13_lp0_handoff_mm"] = lp0
        mjobs = [(b, tr, None, None) for b in builds if "error" not in b for tr in ("mesh", "cad")]
        # 4. straight as an arc, and solver steps halved twice, on the STR-02 main pick (runs over the straight)
        main_b = next(b for b in builds if b["name"].startswith("max energy, own side, <= 30"))
        for fr in (400.0, 1600.0):
            mjobs.append((main_b, "cad", fr, None))
        for k in (2.0, 4.0):
            sv = base.solver
            mjobs.append((main_b, "cad", None, dict(draw_step_mm=sv.draw_step_mm / k,
                                                     elastica_rk4_steps=int(round(sv.elastica_rk4_steps * k)),
                                                     cam_polyline_step_mm=sv.cam_polyline_step_mm / k)))
        mjobs.append((main_b, "cad_primary_only", None, None))
        with ProcessPoolExecutor(max_workers=a.workers) as ex:
            mres = list(ex.map(map_job, mjobs))
        print(f"maps: {time.perf_counter() - t0:.0f} s", flush=True)
        table = []
        for b in builds:
            if "error" in b:
                table.append(dict(build=b))
                continue
            rm = next(r for r in mres if r["build"]["id"] == b["id"] and r["track"] == "mesh" and not r["flat_radius"]
                      and not r["solver"])
            rc = next(r for r in mres if r["build"]["id"] == b["id"] and r["track"] == "cad" and not r["flat_radius"]
                      and not r["solver"])
            row = dict(build=b, mesh={k: v for k, v in rm.items() if k not in ("curve", "build")},
                       cad={k: v for k, v in rc.items() if k not in ("curve", "build")})
            if "error" not in rm and "error" not in rc:
                row["cad_minus_mesh"] = dict(
                    {k: rc[k] - rm[k] for k in ("stored_J", "peak_N", "fill", "stroke_mm", "strain_pct",
                                                "cam_rotation_deg", "brace_Tp_N", "brace_Ts_N", "hand_N",
                                                "F_mid_over_peak")},
                    curve=curve_diff(rm["curve"], rc["curve"]))
            table.append(row)
        res["builds_mesh_vs_cad_E35"] = table
        sens = [dict({k: v for k, v in r.items() if k not in ("curve", "build")}, name=r["build"]["name"])
                for r in mres if r["build"]["id"] == main_b["id"]]
        res["sensitivity_main_pick"] = sens

    (a.out / "cad_grooves_metrics.json").write_text(json.dumps(res, indent=1, default=float), encoding="utf-8",
                                                     newline="\n")
    print(f"done {time.perf_counter() - t0:.0f} s")
    return res


if __name__ == "__main__":
    main()
