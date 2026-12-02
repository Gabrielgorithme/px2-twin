"""STR-14 close-out (audit STR-14.4 F1): the primary end-eye post over a string-length and creep band.

Rework 3 placed the post on one solve at the sized string lengths. A hand-made Dyneema string is not built to the
exact length, and the primary creeps. Here each variant (D, E; 30 mm row; positions do not depend on E or on the limb
width at fixed lengths) is re-solved on a grid of string-length offsets, and:

1. rework 3's post (today's R6.45 eye) is measured at every grid point: the largest band it holds is stated;
2. the post is placed again, by the same search (cam_report.primary_post), on the union of every free-span state of
   the band, with the geometry tweak that buys the room: the eye's post shrinks from R6.45 to R4.0 pitch, solid
   core (no Ø6.97 hole; audit STR-14.4 O2). Every clearance minimum is unchanged (cam_report.POST_MINS);
3. the placed post is then checked at every grid point on every solved state (the placement itself runs on every
   state of the band's four corners and every PLACE_SUBSAMPLE-th state elsewhere; the proof is the full check).

The band is `assumed` (chosen here): each string built within +-2 mm of its nominal half length, and the primary
creeping up to 4 mm more before it is re-twisted to length (about 1.5 % of D's 267 mm primary half, nut to throat).
Positions and clearances are `simulated` (draw_force via cam_variants.solve). Loads are hand formulas, `assumed`.

    python -m px2_twin.sims.string_opt.post_band --procs 8      # about 4 min; writes docs/strings/cam_post_band.json
"""

from __future__ import annotations

import argparse
import json
import math
import time
from concurrent.futures import ProcessPoolExecutor

import numpy as np

from px2_twin.core.cad_import import load_snapshot
from px2_twin.core.engine import load_preset
from px2_twin.sims.string_opt import cam_report as cr
from px2_twin.sims.string_opt import cam_variants as cv

CASES = ("D", "E")
WIDTH, MODE = 30.0, "stadium"
DP_GRID = (-2.0, -1.0, 0.0, 1.0, 2.0, 4.0, 6.0)  # primary half-length offset, mm (+ = longer: build error or creep)
DS_GRID = (-2.0, -1.0, 0.0, 1.0, 2.0)  # cable half-length offset, mm
BAND = dict(primary=(-2.0, 6.0), cable=(-2.0, 2.0))  # assumed: +-2 mm build on each, + 4 mm primary creep
BUILD_TOL_MM = 2.0
CREEP_MM = 4.0
EYE_R_BAND = 4.0  # the tweak: eye pitch radius (boss outline and pillar), cord centre on it. R4.5 held the band
# with 0.014 mm on D (eye to free primary, primary +6 / cable -2), R5.0 failed it by 0.41: R4.0 buys about 0.4 mm
PLACE_SUBSAMPLE = 8
OUT = cv.OUT_DIR / "cam_post_band.json"


def _row(metrics: dict, case: str) -> dict:
    return next(r for r in metrics["rows"] if r.get("case") == case and r.get("width") == WIDTH)


def _solve_job(args):
    case, dLp, dLs, dp, ds = args
    cad = load_snapshot()
    base = load_preset(cv.PRESET)
    r = cv.solve(cr.CASES[case]["spec"], base, cad, WIDTH, MODE, dLp + dp, dLs + ds, hand=False)
    out = dict(case=case, dp=dp, ds=ds, ok=bool(r.get("ok")))
    if r.get("ok"):
        out.update(valid=list(cv.valid(r)), cable_states=r["cable_states"], primary_states=r["primary_states"],
                   cab_s=r["cab_s"], prim_s=r["prim_s"], brace_Tp=r["brace_Tp"], brace_Ts=r["brace_Ts"],
                   Tp_full_N=r["Tp_full_N"], Tp_ov_max_N=r["Tp_ov_max_N"], peak_N=r["peak_N"])
    else:
        out["error"] = r.get("error")
    return out


def _arrays(states):
    return np.array([p for p, _ in states], float), np.array([u for _, u in states], float)


def anchor(case: str, nominal: dict, row: dict) -> tuple[float, dict]:
    """Rework 2's cable anchor on today's H1 boss, from the nominal solve (as cam_report.geometry)."""
    spec = cr.CASES[case]["spec"]
    R = spec["h_s"]
    _, s_cum, _ = cv._chain_to_polyline(cv.spec_cable(spec))
    st = [(np.array(p, float), np.array(u, float)) for p, u in nominal["cable_states"]]
    return R, cr.cable_anchor_on_boss(R, spec["lead_from"], *row["cab_s"], float(s_cum[-1]), st, None)


def in_band(dp: float, ds: float, band: dict = BAND) -> bool:
    return band["primary"][0] <= dp <= band["primary"][1] and band["cable"][0] <= ds <= band["cable"][1]


def margins_at(lay: dict, R: float, sol: dict, anc: dict) -> dict:
    """Every POST_MINS clearance of one layout against one solve's free spans; the smallest margin and its check."""
    P0c, Uc = _arrays(sol["cable_states"])
    P0p, Up = _arrays(sol["primary_states"])
    ch = cr._post_checks(lay, P0c, Uc, P0p, Up, anc["eye_segs"])
    m, k = min((ch[k] - v, k) for k, v in cr.POST_MINS.items())
    return dict(dp=sol["dp"], ds=sol["ds"], smallest_margin_mm=round(m, 3), governs=k,
                checks={k: round(float(v), 3) for k, v in ch.items()})


def largest_band(cells: list[dict]) -> dict:
    """Largest rectangle about the nominal (dp, ds) = (0, 0) of grid points that all pass, by area of the box."""
    ok = {(c["dp"], c["ds"]): c["smallest_margin_mm"] >= -1e-9 for c in cells}
    best = None
    for p0 in [v for v in DP_GRID if v <= 0]:
        for p1 in [v for v in DP_GRID if v >= 0]:
            for s0 in [v for v in DS_GRID if v <= 0]:
                for s1 in [v for v in DS_GRID if v >= 0]:
                    pts = [(p, s) for p in DP_GRID for s in DS_GRID if p0 <= p <= p1 and s0 <= s <= s1]
                    if all(ok.get(q, False) for q in pts):
                        area = (p1 - p0 + 0.5) * (s1 - s0 + 0.5)
                        if best is None or area > best[0]:
                            best = (area, dict(primary=[p0, p1], cable=[s0, s1]))
    return best[1] if best else None


def run(procs: int) -> dict:
    t0 = time.time()
    metrics = json.loads((cv.OUT_DIR / "cam_proposal_metrics.json").read_text(encoding="utf-8"))
    jobs = []
    for case in CASES:
        r = _row(metrics, case)
        jobs += [(case, r["dLp"], r["dLs"], dp, ds) for dp in DP_GRID for ds in DS_GRID]
    with ProcessPoolExecutor(max_workers=procs) as ex:
        sols = list(ex.map(_solve_job, jobs))
    res = dict(
        note="STR-14 close-out, audit STR-14.4 F1. Positions and clearances simulated (draw_force "
             "via cam_variants.solve, 30 mm row, string lengths offset from the sized dLp / dLs); the band and the "
             "loads' hand formulas assumed. Clearance minimums: cam_report.POST_MINS, unchanged.",
        band=dict(BAND, build_tolerance_mm=BUILD_TOL_MM, primary_creep_mm=CREEP_MM, label="assumed",
                  meaning="each string's half length within +-2 mm of nominal as built; the primary may creep 4 mm "
                          "more before it is re-twisted to length"),
        grid=dict(dp=list(DP_GRID), ds=list(DS_GRID)), eye_r_band=EYE_R_BAND, cases={})
    with ProcessPoolExecutor(max_workers=min(procs, len(CASES))) as ex:
        out = list(ex.map(_case_job, [(c, [s for s in sols if s["case"] == c], _row(metrics, c),
                                       metrics["geometry"][c]["primary"]["end_eye_post"]) for c in CASES]))
    for c, o in zip(CASES, out):
        res["cases"][c] = o
    res["runtime_s"] = round(time.time() - t0, 1)
    OUT.write_text(json.dumps(res, indent=1), encoding="utf-8", newline="\n")
    return res


def _case_job(args):
    case, sols, row, post_r3 = args
    bad = [(s["dp"], s["ds"], s.get("error")) for s in sols if not s["ok"] or not s["valid"][0]]
    ok_sols = [s for s in sols if s["ok"]]
    nominal = next(s for s in ok_sols if s["dp"] == 0 and s["ds"] == 0)
    R, anc = anchor(case, nominal, row)
    th_nom = max(math.degrees(math.atan2(p[1], p[0])) for p in _arrays(nominal["cable_states"])[0])
    # 1. rework 3's post (R6.45), unchanged, at every grid point
    lay3 = cr._post_layout(R, post_r3["tail"]["leaves_R10_at_deg"], post_r3["tail"]["length"] + cr.PRIMARY_EYE["throat"],
                           th_nom)
    cells3 = [margins_at(lay3, R, s, anc) for s in ok_sols]
    # 2. place the EYE_R_BAND post on the union of the band's states
    band_sols = [s for s in ok_sols if in_band(s["dp"], s["ds"])]
    def sub(s):  # the band's corners carry the extreme spans: every state there, every PLACE_SUBSAMPLE-th elsewhere
        corner = s["dp"] in BAND["primary"] and s["ds"] in BAND["cable"]
        return 1 if corner else PLACE_SUBSAMPLE

    cs = [st for s in band_sols for st in s["cable_states"][::sub(s)]]
    ps = [st for s in band_sols for st in s["primary_states"][::sub(s)]]
    post = cr.primary_post(R, cs, ps, anc["eye_segs"], anc["a_end"], eye_r=EYE_R_BAND)
    # 3. the proof: the placed post on every state of every grid point (full states, not subsampled)
    th_all = max(math.degrees(math.atan2(p[1], p[0])) for p, _ in cs)  # as primary_post placed the lug
    lay = cr._post_layout(R, post["tail"]["leaves_R10_at_deg"], post["tail"]["length"] + cr.PRIMARY_EYE["throat"],
                          th_all, EYE_R_BAND)
    cells = [margins_at(lay, R, s, anc) for s in ok_sols]
    in_cells = [c for c in cells if in_band(c["dp"], c["ds"])]
    worst = min(in_cells, key=lambda c: c["smallest_margin_mm"])
    # the cable groove and anchor over the band (the cable's leaving range moves with the lengths)
    s_hi = max(s["cab_s"][1] for s in band_sols)
    anc_band = cr.cable_anchor_on_boss(R, cr.CASES[case]["spec"]["lead_from"], min(s["cab_s"][0] for s in band_sols),
                                       s_hi, 1e3, [(np.array(p, float), np.array(u, float))
                                                    for s in band_sols for p, u in s["cable_states"]], None)
    gb = EYE_R_BAND - cv.GROOVE_DEPTH
    post["post"]["feature"] = (f"Cut-Revolve1's boss redrawn smaller: R{EYE_R_BAND:g} outline, full-circle groove 3.0 x 1.5 "
                               f"(bottom R{gb:g}) at the primary layer (z_part 0.6..3.6), SOLID core (no Ø6.97 hole); "
                               "open on the primary face, the eye slipped on from there as today")
    post["post"]["pillar"] = (f"a solid cylinder R{EYE_R_BAND:g} under the boss through the cable layer "
                              "(z_part -4.0..+0.3), joined to the disc by the lug")
    post["eye"]["note"] = (f"today's eye throat (12.0 from the post centre) on an R{EYE_R_BAND:g} pitch instead of R6.45: "
                           "a new served eye, made with STR-03's new primary")
    post["placed_on"] = (f"union of the free spans of {len(band_sols)} solves (every grid point in the band), every "
                         f"{PLACE_SUBSAMPLE}th state, every state at the band's four corners); checked on every state below")
    # the widened row's largest primary tension (E 40, rework 3), scaled by the band's worst rear-stop Tp over nominal
    f_widened = post_r3["load"]["Tp_max_widened_E40_N"]
    band_ratio = max(s["Tp_ov_max_N"] or 0.0 for s in band_sols) / nominal["Tp_ov_max_N"]
    f_max = f_widened * max(1.0, band_ratio)
    return dict(
        R=R, solves=len(sols), failed_or_invalid=bad,
        rework3_post_R6_45=dict(centre=post_r3["post"]["centre"], cells=cells3,
                                worst=min(cells3, key=lambda c: c["smallest_margin_mm"]),
                                largest_band_held=largest_band(cells3)),
        band_post=post,
        band_post_cells=cells,
        band_post_worst_in_band=worst,
        band_post_largest_band_held=largest_band(cells),
        cable_over_band=dict(leaves_between_mm=[round(min(s["cab_s"][0] for s in band_sols), 2), round(s_hi, 2)],
                             nominal_leaves_between_mm=[round(v, 2) for v in row["cab_s"]],
                             anchor_checks_over_band=anc_band["checks"]),
        brace_T_min_over_band_N_E35=round(min(min(s["brace_Tp"], s["brace_Ts"]) for s in band_sols), 1),
        load=dict(Tp_max_widened_E40_N_rework3=f_widened, band_rear_stop_Tp_over_nominal=round(band_ratio, 4),
                  Tp_design_N=round(f_max, 1),
                  at_that_load=cr.post_load(f_max, post, groove_bottom_r=gb, hole_r=0.0)),
        rework3_post_load_with_out_of_plane=cr.post_load(f_widened, post_r3),
    )


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--procs", type=int, default=8)
    a = ap.parse_args()
    res = run(a.procs)
    for c, o in res["cases"].items():
        p = o["band_post"]
        print(c, "rework3 worst", o["rework3_post_R6_45"]["worst"]["smallest_margin_mm"],
              "held", o["rework3_post_R6_45"]["largest_band_held"])
        print(c, "band post", p["ok"], p["post"]["centre"], p["tail"]["leaves_R10_at_deg"], "worst in band",
              o["band_post_worst_in_band"]["smallest_margin_mm"], o["band_post_worst_in_band"]["governs"],
              (o["band_post_worst_in_band"]["dp"], o["band_post_worst_in_band"]["ds"]),
              "held", o["band_post_largest_band_held"], "bad", o["failed_or_invalid"])
        print(c, "load", o["load"]["Tp_design_N"], o["load"]["at_that_load"], o["rework3_post_load_with_out_of_plane"]["lug_combined_MPa"])
    print(f"{res['runtime_s']} s")


if __name__ == "__main__":
    main()
