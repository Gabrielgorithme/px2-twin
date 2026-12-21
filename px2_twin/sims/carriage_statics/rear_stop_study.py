"""STR-12: carriage statics and hand force to the rear stop, on the hook-held draw curve.

    python -m px2_twin.sims.carriage_statics.rear_stop_study [--quick]

Writes docs/strings/carriage_rear_stop_metrics.json and docs/strings/carriage_rear_stop_hand_E35.csv.

What it solves (all `simulated` unless labelled):
- The draw curve with the string bent on the hook plates over the WHOLE draw, brace to the rear stop
  (DRAW_SIM.solve_at_string_x(..., kink_y=hook)), at the inner (8.1) and outer (10.0) plate face, E 30/35/40
  solved directly (not scaled). Same string lengths as the engine (CAD Load pose of 2026-11-29).
- carriage_statics' own carriage/lever solve (_carriage_point) along that curve, for the frozen lever
  (R 85 / L 126.75) and the as-built lever (R 86.4 / L 125.4), mu 0.1 / 0.2 / 0.3, seat at the handoff
  C(-2.8, 19.5) and at CAD-11's notch bottom C(-2.656, 18.669) (CAD-11 branch, not merged).
- Hand force at the grip radius of each preset (frozen 228.96, as-built 216.77 = ArmSpacer centroid,
  Gabriel 2026-12-01) and at 216.77 for both levers; against 100 N (North Star), 120 N (Gabriel 2026-12-01)
  and 150 N (LimitsSpec fail limit). Position of the peak over the whole travel.
- Side load on each hook plate, Tp (1 - |u_y|), and its bending in the plate (hand formula, `assumed`).
- The engine next to it (carriage_statics on the engine draw_force): `points` to full draw at the CAD Load kink
  (the old rows, unchanged), and since the STR-12 rework `hook_points` + `overtravel_points` on the outer face,
  whose whole-travel hand peak must equal this study's hook_outer peak (it is the same solve).
- The merged, unedited slider_beam (TRIG, Winkler dowel) on engine `points`, on the engine over-travel and on the
  hook-held curve to full draw and to the rear stop, and on the shipped presets point by point (audit STR-12.2
  finding 1).
- Convergence: draw step and carriage spacing halved twice.
"""

from __future__ import annotations

import argparse
import csv
import json
import math
from pathlib import Path

import numpy as np

from px2_twin.core.allowables import SY_7075_MPA
from px2_twin.core.cad_import import load_snapshot
from px2_twin.core.engine import apply_overrides, load_preset
from px2_twin.core.schema import CadSnapshot, DesignSpec
from px2_twin.sims.carriage_statics.sim import SIM as CAR_SIM
from px2_twin.sims.carriage_statics.sim import _carriage_point, overtravel_string_xs
from px2_twin.sims.draw_force.sim import SIM as DRAW_SIM
from px2_twin.sims.slider_beam.sim import SIM as BEAM_SIM

ROOT = Path(__file__).resolve().parents[3]
OUT_DIR = ROOT / "docs" / "strings"

E_LIST = (30.0, 35.0, 40.0)
MU_LIST = (0.1, 0.2, 0.3)
HOOK_FACES = {"hook_inner": 8.1, "hook_outer": 10.0}  # plates_sliders.plate_y_band; CAD-11: leaves at 10.0 R1.5
GRIP_ARMSPACER = 216.77  # Gabriel 2026-12-01: grip at the ArmSpacer centroid (assumed point on the part)
HAND_TARGET_NS = 100.0  # North Star default
HAND_TARGET_GABRIEL = 120.0  # Gabriel 2026-12-01
HAND_FAIL = 150.0  # LimitsSpec.hand_force_limit_N

# Seats: string centre relative to the rear pin, carriage frame C (x fwd, z up), rear pin z = carriage.zR
SEATS = {
    "handoff": dict(hx=-2.8, zs=25.5, provenance="HANDOFF C(-2.8, 19.5); the engine's carriage.hx / zs"),
    "cad11_notch_bottom": dict(hx=-2.656, zs=6.0 + 18.669,
                               provenance="CAD-11 branch (not merged) hooks.channel_C axis_from_bottom "
                                          "C(-2.6559, 18.6693): seated cord centre, notch bottom"),
}

LEVERS = {
    "frozen": dict(preset="frozen_2026_11_29"),
    "asbuilt": dict(preset="asbuilt_2026_12_01"),
}

# Hook plate (PlateSliderV3), side load model. Assumed, see doc section 9.6.
PLATE_T = 1.9  # CAD-11 hooks.plates thickness
YIELD_MPA = {
    "6061-T6": dict(typ=276.0, min=240.0, src="ASM Aerospace Specification Metals / MatWeb 6061-T6 typical 276 MPa; "
                    "ASTM B209 6061-T651 plate minimum 240 MPa"),
    "7075-T6": dict(typ=SY_7075_MPA, min=SY_7075_MPA, src="the build's one 7075-T6 yield, 460 MPa, plate-standard "
                    "minimum (px2_twin/core/allowables.py, Gabriel 12-21)"),
}
E_AL_MPA = {"6061-T6": 68900.0, "7075-T6": 71700.0}
# Free height (span from the support line to the load) bracket: CAD-11 (data/cad_snapshots/
# 2026-12-01_cam_grooves_hooks.json, merged) between_and_behind_hook_plates: SliderSpacer lower edge 2.728 above the
# notch bottom, 4.84 forward of the seat
PLATE_SPANS = {
    "body_top_channel_bottom": 1.669,
    "body_top_handoff_seat": 2.5,
    "spacer_lower_edge": 2.728,
    "spacer_corner": math.hypot(4.84, 2.728),
}


def _xs_fs(pts) -> tuple[np.ndarray, np.ndarray]:
    xs = np.array([p.string_x_B for p in pts], dtype=float)
    fs = np.array([p.hook_N for p in pts], dtype=float)
    o = np.argsort(xs)
    xs, fs = xs[o], fs[o]
    keep = np.concatenate([[True], np.diff(xs) > 1e-9])
    return xs[keep], fs[keep]


def design_for(lever: str, E: float, mu: float, seat: str, grip: float | None = None,
               carriage_samples: int | None = None, draw_step: float | None = None) -> DesignSpec:
    """Frozen build (limbs, strings, carriage) with the lever of `lever`, E, mu and the seat."""
    base = load_preset("frozen_2026_11_29")
    lv = load_preset(LEVERS[lever]["preset"]).lever
    ov = {
        "limbs_strings.E_GPa": E,
        "plates_sliders.mu": mu,
        "lever.crank_radius_mm": lv.crank_radius_mm,
        "lever.midarm_length_mm": lv.midarm_length_mm,
        "lever.pivot_B": list(lv.pivot_B),
        "lever.grip_radius_mm": lv.grip_radius_mm if grip is None else grip,
        "carriage.hx": SEATS[seat]["hx"],
        "carriage.zs": SEATS[seat]["zs"],
    }
    if carriage_samples is not None:
        ov["solver.carriage_samples"] = carriage_samples
    if draw_step is not None:
        ov["solver.draw_step_mm"] = draw_step
    return apply_overrides(base, ov)


def carriage_along(design: DesignSpec, xs: np.ndarray, fs: np.ndarray, xb: float, x_full: float) -> list:
    """carriage_statics' solve along one curve, brace -> rear stop, engine spacing, full draw and rear stop exact."""
    n = max(20, int(design.solver.carriage_samples))
    x_end = design.carriage.rear_stop_x_B + design.carriage.hx
    fwd = [float(v) for v in np.linspace(xb, x_full, n)]
    h = (xb - x_full) / (n - 1)
    sxs = fwd[:-1] + overtravel_string_xs(x_full, x_end, h)
    out = []
    for sx in sxs:
        F = float(np.interp(sx, xs, fs))
        if F < 0.5:
            continue
        out.append(_carriage_point(design, sx, F, xb))
    return out


def _pt(p) -> dict:
    return dict(string_x_B=p.string_x_B, xR_B=p.xR_B, draw_mm=p.draw_mm, F_N=p.F_N, C_N=p.C_N, N1_N=p.N1_N,
                N2_N=p.N2_N, hand_N=p.hand_N, p1_MPa=p.p1_MPa, p2_MPa=p.p2_MPa, sb1_MPa=p.sb1_MPa,
                sb2_MPa=p.sb2_MPa, lever_angle_deg=p.lever_angle_deg, jam=p.jam)


def summarise(cps: list, design: DesignSpec, x_full: float) -> dict:
    """Values at full-draw string x and at the rear stop, peaks and the hand-force peak position."""
    j_full = int(np.argmin([abs(p.string_x_B - x_full) for p in cps]))
    hp = max(cps, key=lambda p: p.hand_N)
    rs = cps[-1]
    return dict(
        full_draw=_pt(cps[j_full]),
        rear_stop=_pt(rs),
        hand_peak=dict(hand_N=hp.hand_N, xR_B=hp.xR_B, string_x_B=hp.string_x_B, draw_mm=hp.draw_mm, F_N=hp.F_N,
                       lever_angle_deg=hp.lever_angle_deg,
                       # the hand curve is flat near its peak: rear-pin x range where it is within 1 % of the peak
                       within_1pct_xR_B=[min(p.xR_B for p in cps if p.hand_N >= 0.99 * hp.hand_N),
                                         max(p.xR_B for p in cps if p.hand_N >= 0.99 * hp.hand_N)]),
        max_flank_MPa=max(max(p.p1_MPa, p.p2_MPa) for p in cps),
        max_pin_bend_MPa=max(max(p.sb1_MPa, p.sb2_MPa) for p in cps),
        max_N_abs_N=max(max(abs(p.N1_N), abs(p.N2_N)) for p in cps),
        max_C_N=max(p.C_N for p in cps),
        jam_any=any(p.jam for p in cps if p.F_N > 5.0),
        grip_radius_mm=design.lever.grip_radius_mm,
        n_samples=len(cps),
    )


def beam_on(cad: CadSnapshot, design: DesignSpec, cout, pts: list) -> dict | None:
    """The merged, unedited slider_beam (TRIG) fed `pts` as carriage_statics' `points`. slider_beam takes the
    point with the largest |N1|, |N2| of the list it is given; nothing else of its input changes. Audit STR-12.2
    finding 1: its rows at the rear stop, next to its rows on the engine `points` (what the scorecard shows)."""
    if not pts:
        return None
    out, chk = BEAM_SIM.run(design, cad, {"carriage_statics": cout.model_copy(update={"points": list(pts)})})
    rows = {c.id: dict(value=c.value, limit=c.limit, status=c.status) for c in chk}
    return dict(evaluated_draw_mm=out.evaluated_draw_mm, evaluated_F_N=out.evaluated_F_N,
                evaluated_C_N=out.evaluated_C_N, evaluated_N1_N=out.evaluated_N1_N,
                evaluated_N2_N=out.evaluated_N2_N, worst_flank_peak_MPa=out.worst_flank_peak_MPa,
                worst_bore_peak_MPa=out.worst_bore_peak_MPa, worst_bend_MPa=out.worst_bend_MPa,
                D1_bend_MPa=out.D1.sigma_bend_MPa, D2_bend_MPa=out.D2.sigma_bend_MPa, checks=rows)


BEAM_PRESETS = ("frozen_2026_11_29", "asbuilt_2026_12_01")


def beam_path_max(cad: CadSnapshot, design: DesignSpec, cout, pts: list) -> dict | None:
    """slider_beam evaluated at EVERY point of `pts` (one-point lists), max of each quantity over the list and where.
    slider_beam itself picks its point by the largest |N|, which is not always where flank or dowel bending peak."""
    if not pts:
        return None
    best: dict = {}
    for p in pts:
        r = beam_on(cad, design, cout, [p])
        for q in ("worst_flank_peak_MPa", "worst_bend_MPa"):
            if q not in best or r[q] > best[q]["value"]:
                best[q] = dict(value=r[q], xR_B=p.xR_B, string_x_B=p.string_x_B, draw_mm=p.draw_mm, F_N=p.F_N,
                               status=r["checks"]["beam_flank_peak" if q == "worst_flank_peak_MPa"
                                                 else "beam_dowel_bending"]["status"])
    return best


def beam_presets(cad: CadSnapshot) -> dict:
    """Audit STR-12.2 finding 1: the unedited slider_beam on the shipped presets (their own plates_sliders, lever
    and grip), E 30/35/40, mu 0.1/0.2/0.3: as the scorecard runs it (`points`), at the rear stop
    (`overtravel_points`), on the whole cocking path on the hooks (`hook_points` + `overtravel_points`), and
    point by point over `points` and over the hook path."""
    res: dict = {}
    for name in BEAM_PRESETS:
        res[name] = {}
        for E in E_LIST:
            d0 = apply_overrides(load_preset(name), {"limbs_strings.E_GPa": E})
            df, _ = DRAW_SIM.run(d0, cad, {})
            for mu in MU_LIST:
                d = apply_overrides(d0, {"plates_sliders.mu": mu})
                cout, cchk = CAR_SIM.run(d, cad, {"draw_force": df})
                hook_path = list(cout.hook_points) + list(cout.overtravel_points)
                res[name][f"E{E}|mu{mu}"] = dict(
                    points=beam_on(cad, d, cout, cout.points),
                    overtravel_points=beam_on(cad, d, cout, cout.overtravel_points),
                    hook_points_and_overtravel=beam_on(cad, d, cout, hook_path),
                    path_max_points=beam_path_max(cad, d, cout, cout.points),
                    path_max_hooks=beam_path_max(cad, d, cout, hook_path),
                    concept_rows={c.id: dict(value=c.value, status=c.status) for c in cchk
                                  if c.id.startswith(("carriage_flank", "carriage_pin"))},
                )
    return res


def side_load(p, Tp_key: str = "Tp_N") -> dict:
    """Per hook plate: along y toward the centre plane Tp (1 - |u_y|); along x hook/2 (no friction)."""
    tp = float(getattr(p, Tp_key))
    uy = abs(float(p.u_primary[1]))
    return dict(Tp_N=tp, u_primary=list(p.u_primary), side_per_plate_N=tp * (1.0 - uy),
                x_per_plate_N=float(p.hook_N) / 2.0, hook_N=float(p.hook_N), kink_y_B=p.kink_y_B,
                string_x_B=p.string_x_B)


def plate_bending(P: float, t: float = PLATE_T) -> dict:
    """Edge load P normal to the plate at its free edge; cantilever strip of span L and width b = k L
    (45 deg spread one side k=1, both sides k=2). sigma = 6 P L / (b t^2) = 6P/(k t^2), independent of L;
    tip deflection = P L^3 / (3 E b t^3 / 12) = 4 P L^2 / (k E t^3). Assumed model (hand formula)."""
    res = {"P_N": P, "t_mm": t, "sigma_MPa": {}, "deflection_mm": {}}
    for k, name in ((1.0, "one_sided_b_eq_L"), (2.0, "two_sided_b_eq_2L")):
        res["sigma_MPa"][name] = 6.0 * P / (k * t * t)
        res["deflection_mm"][name] = {
            span: {m: 4.0 * P * L * L / (k * E_AL_MPA[m] * t ** 3) for m in E_AL_MPA}
            for span, L in PLATE_SPANS.items()
        }
    return res


def plate_block(hk: dict) -> dict:
    """3. Plate side load bending at the worst case (outer face) per E and position, from the hook side loads."""
    pl: dict = {}
    for E in E_LIST:
        pl[str(E)] = {}
        for pos in ("full_draw", "rear_stop_latch_seat", "rear_stop_cad11_seat", "rear_stop_handoff_seat"):
            v = hk[str(E)]["hook_outer"][pos]
            if v is None:
                continue
            pb = plate_bending(v["side_per_plate_N"])
            pb["sigma_over_yield"] = {
                m: {mode: s / YIELD_MPA[m]["typ"] for mode, s in pb["sigma_MPa"].items()} for m in YIELD_MPA}
            pl[str(E)][pos] = pb
    alts = {}
    v = hk["40.0"]["hook_outer"]["rear_stop_handoff_seat"]
    for t in (1.9, 2.5, 3.0):
        alts[f"t{t}"] = {mode: s for mode, s in plate_bending(v["side_per_plate_N"], t)["sigma_MPa"].items()}
    return dict(model=plate_bending.__doc__, spans_mm=PLATE_SPANS, yield_MPa=YIELD_MPA, E_MPa=E_AL_MPA,
                by_E=pl, thickness_alternatives_E40_rear_stop=alts)


def run(quick: bool = False) -> dict:
    cad: CadSnapshot = load_snapshot()
    res: dict = dict(
        task="STR-12",
        provenance=("simulated (draw_force + carriage_statics solves); E assumed 30-40 GPa; mu assumed; grip "
                    "radius assumed; hook kink y: 10.0 CAD-11 branch (not merged), 8.1 inner face as the lower "
                    "bound; seat: handoff and CAD-11 branch; plate bending: assumed hand formula"),
        E_GPa=list(E_LIST), mu=list(MU_LIST), hook_faces=HOOK_FACES, seats=SEATS,
        levers={k: load_preset(v["preset"]).lever.model_dump() for k, v in LEVERS.items()},
        hand_limits=dict(north_star_target=HAND_TARGET_NS, gabriel_2026_12_01=HAND_TARGET_GABRIEL,
                         limits_fail=HAND_FAIL),
    )
    # 1. Draw curves per E: engine (points + overtravel outer) and hook-held whole draw (inner, outer)
    curves: dict = {}
    for E in E_LIST:
        d = design_for("frozen", E, 0.2, "handoff")
        x_full = None
        df, _ = DRAW_SIM.run(d, cad, {})
        x_full = float(min(p.string_x_B for p in df.points))
        curves[E] = {"engine": df}
        probes = [x_full, -185.440, d.carriage.rear_stop_x_B + SEATS["cad11_notch_bottom"]["hx"],
                  d.carriage.rear_stop_x_B + SEATS["handoff"]["hx"]]
        for face, ky in HOOK_FACES.items():
            out, pr = DRAW_SIM.solve_at_string_x(d, cad, probes, kink_y=ky)
            curves[E][face] = (out, dict(zip(["full_draw", "rear_stop_latch_seat", "rear_stop_cad11_seat",
                                               "rear_stop_handoff_seat"], pr)))
        curves[E]["x_full"] = x_full
    x_full = curves[35.0]["x_full"]
    res["full_draw_string_x_B"] = x_full
    res["rear_stop_x_B"] = load_preset("frozen_2026_11_29").carriage.rear_stop_x_B

    # Hook force and side load per plate at the probes
    hk: dict = {}
    for E in E_LIST:
        hk[str(E)] = {}
        for face in HOOK_FACES:
            _, pr = curves[E][face]
            hk[str(E)][face] = {k: (None if p is None else dict(side_load(p), U_J=p.U_J,
                                                                    strain_pct=p.strain_pct,
                                                                    strain_total_pct=p.strain_total_pct))
                                for k, p in pr.items()}
        eng = curves[E]["engine"]
        hk[str(E)]["engine_points_full_draw"] = side_load(sorted(eng.points, key=lambda p: p.draw_mm)[-1])
    res["hook_force_and_side_load"] = hk

    # 2. Carriage along each curve
    cs: dict = {}
    rows_csv = []
    for E in E_LIST:
        eng = curves[E]["engine"]
        xb = eng.brace.x_B
        cs[str(E)] = {}
        for lever in LEVERS:
            for seat in SEATS:
                for mu in MU_LIST:
                    if quick and (mu != 0.2 or seat != "handoff"):
                        continue
                    d = design_for(lever, E, mu, seat)
                    key = f"{lever}|{seat}|mu{mu}"
                    entry = {}
                    # engine path as merged: carriage_statics on the engine draw_force (seat x moves the rear
                    # stop string x, so run draw_force-independent: interpolate the engine lists)
                    cout, cchk = CAR_SIM.run(d, cad, {"draw_force": eng})
                    entry["engine"] = dict(
                        worst_hand_old_range_N=cout.worst_hand_N,
                        rear_stop=None if cout.rear_stop is None else _pt(cout.rear_stop),
                        hand_peak_whole_travel_N=cout.hand_peak_whole_travel_N, hand_peak_xR_B=cout.hand_peak_xR_B,
                        hand_peak_list=cout.hand_peak_list, hand_peak_kink_y_B=cout.hand_peak_kink_y_B,
                        worst_hand_hook_N=cout.worst_hand_hook_N, overtravel_note=cout.overtravel_note,
                        checks={c.id: dict(value=c.value, limit=c.limit, status=c.status) for c in cchk},
                    )
                    if seat == "handoff":
                        # slider_beam as the scorecard runs it (engine `points`, CAD Load kink) and on the engine
                        # over-travel (hooks, outer face, full draw -> rear stop)
                        entry["engine"]["slider_beam"] = dict(
                            points=beam_on(cad, d, cout, cout.points),
                            overtravel_points=beam_on(cad, d, cout, cout.overtravel_points),
                            hook_points_and_overtravel=beam_on(cad, d, cout, list(cout.hook_points)
                                                               + list(cout.overtravel_points)),
                        )
                    for face in HOOK_FACES:
                        out, _ = curves[E][face]
                        xs, fs = _xs_fs(list(out.points) + list(out.overtravel_points))
                        cps = carriage_along(d, xs, fs, xb, x_full)
                        entry[face] = summarise(cps, d, x_full)
                        if seat == "handoff":
                            entry[face]["slider_beam"] = dict(
                                hooks_to_full_draw=beam_on(cad, d, cout, [p for p in cps
                                                                          if p.string_x_B >= x_full - 1e-9]),
                                hooks_whole_travel=beam_on(cad, d, cout, cps),
                            )
                        if E == 35.0 and mu == 0.2 and seat == "handoff" and face == "hook_outer":
                            for p in cps:
                                rows_csv.append(dict(lever=lever, **{k: round(v, 6) if isinstance(v, float) else v
                                                                     for k, v in _pt(p).items()}))
                        # the same lever at the ArmSpacer grip
                        if lever == "frozen":
                            entry[face]["hand_at_armspacer_grip"] = dict(
                                rear_stop_N=entry[face]["rear_stop"]["hand_N"] * d.lever.grip_radius_mm
                                / GRIP_ARMSPACER,
                                peak_N=entry[face]["hand_peak"]["hand_N"] * d.lever.grip_radius_mm / GRIP_ARMSPACER)
                    cs[str(E)][key] = entry
    res["carriage"] = cs

    res["slider_beam_presets"] = beam_presets(cad)

    res["plate"] = plate_block(hk)

    # 4. Convergence (frozen lever, handoff seat, mu 0.2, E 35): draw step and carriage spacing halved twice
    if not quick:
        conv = {}
        for ds, ns in ((0.5, 300), (0.25, 600), (0.125, 1200)):
            d = design_for("frozen", 35.0, 0.2, "handoff", carriage_samples=ns, draw_step=ds)
            eng, _ = DRAW_SIM.run(d, cad, {})
            cout, _ = CAR_SIM.run(d, cad, {"draw_force": eng})
            out, _ = DRAW_SIM.solve_at_string_x(d, cad, [], kink_y=HOOK_FACES["hook_outer"])
            xs, fs = _xs_fs(list(out.points) + list(out.overtravel_points))
            xf = float(min(p.string_x_B for p in eng.points))
            hh = summarise(carriage_along(d, xs, fs, eng.brace.x_B, xf), d, xf)
            conv[f"draw_step_{ds}|samples_{ns}"] = dict(
                engine_rear_stop=_pt(cout.rear_stop), engine_hand_peak_N=cout.hand_peak_whole_travel_N,
                engine_hand_peak_xR_B=cout.hand_peak_xR_B, engine_worst_hand_old_range_N=cout.worst_hand_N,
                hook_outer_rear_stop=hh["rear_stop"], hook_outer_hand_peak=hh["hand_peak"])
        res["convergence"] = conv

    OUT_DIR.mkdir(parents=True, exist_ok=True)
    (OUT_DIR / "carriage_rear_stop_metrics.json").write_text(json.dumps(res, indent=1, sort_keys=True),
                                                             encoding="utf-8", newline="\n")
    with open(OUT_DIR / "carriage_rear_stop_hand_E35.csv", "w", newline="\n", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=list(rows_csv[0].keys()), lineterminator="\n")
        w.writeheader()
        w.writerows(rows_csv)
    return res


def main(argv: list[str] | None = None) -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--quick", action="store_true")
    ap.add_argument("--plate-only", action="store_true",
                    help="recompute only the plate block of the existing JSON from its stored hook side loads")
    a = ap.parse_args(argv)
    if a.plate_only:
        p = OUT_DIR / "carriage_rear_stop_metrics.json"
        res = json.loads(p.read_text(encoding="utf-8"))
        res["plate"] = json.loads(json.dumps(plate_block(res["hook_force_and_side_load"])))
        p.write_text(json.dumps(res, indent=1, sort_keys=True), encoding="utf-8", newline="\n")
        return
    run(quick=a.quick)


if __name__ == "__main__":
    main()
