"""STR-03: the Prototype 2 build on STR-14's cam D, 30 x 5 mm full-width limbs, with the 25 x 5 mm fallback.

Gabriel's decision of 2026-12-02 21:14 (answer "c" to STR-03's first card): keep cam D at 30 x 5 mm and accept
about 9.9 J at the bolt (eta 0.65 assumed) under the 11 J floor; the 0.77 % strain is not relaxed.

What this module does (frame B, mm, N, J, deg; every force, energy and strain `simulated`, E `assumed`):
- sizes cam D (STR-14, `cam_variants`, R11 cable circle) at 30 and 25 mm to 0.770 % at full draw (bending + membrane,
  CAD Load string kink y 3.5236, STR-14's convention) on Gabriel's limits preset, with the hook-held hand force;
- solves the same strings on STR-10's two-support root, alone and with the CAD tip grip (the spec's second root);
- varies each string length by +-2 mm (the build band of STR-14's post study) once, on the pick;
- writes the two new presets (pick and fallback; frozen presets untouched), the metrics, the draw curve and the
  string-length table.

The DesignSpec has no cam field. A preset written here holds the limbs and string lengths of the build; the cam
is STR-14's D, passed to draw_force as `cam_polylines` (``cam_polylines_d``). Run through the engine alone, the
preset would use the snapshot's frozen cam and is NOT this build: always solve it with ``solve_build``.

    python -m px2_twin.sims.string_opt.build_pick --procs 4      # about 6 min on 4 processes
"""

from __future__ import annotations

import argparse
import json
import math
import time
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

from px2_twin.core.cad_import import load_snapshot
from px2_twin.core.engine import load_preset
from px2_twin.sims.string_opt import cam_variants as cv

REPO = Path(__file__).resolve().parents[3]
OUT_DIR = REPO / "docs" / "strings"
PRESET_DIR = REPO / "data" / "presets"
METRICS = OUT_DIR / "build_pick_metrics.json"
CURVE = OUT_DIR / "build_pick_draw_curve.json"
STR14_METRICS = OUT_DIR / "cam_proposal_metrics.json"

BASE_PRESET = "asbuilt_2026_12_01_gabriel_limits"  # 0.77 %, 120 N at the ArmSpacer, crank 140 deg
CAM_D = dict(kind="variant", s_p=1.0, h_s=11.0, h_e=11.0, lead_from=-240.0)  # STR-14 D (cam_report.CASES["D"])
BUILDS = {
    "pick": dict(preset="str03_pick_camD_30x5", width=30.0),
    "fallback": dict(preset="str03_fallback_camD_25x5", width=25.0),
}
E_RANGE = (30.0, 35.0, 40.0)
SENS = ((-2.0, 0.0), (2.0, 0.0), (0.0, -2.0), (0.0, 2.0))  # (primary, cable) mm per half, the build band

# Bolts (BAL): grains -> g with masses.GRAIN_G. eta 0.65 is DESIGN_LOCK's (assumed); the BAL-06 evidence bands
# (docs/ballistics/efficiency_evidence.md section 6) exist for 154 gr and for 230-260 gr only.
GRAIN_G = 0.06479891
BOLTS_GR = (154.0, 250.0, 400.0)
ETA_LOCK = 0.65
ETA_EVIDENCE = {154.0: (0.35, 0.54, 0.86), 250.0: (0.55, 0.70, 0.86)}
FLOOR_J = 11.0

# String terminations (STR-14 cam_proposal.md section 3, R4.0 close-out; pitch lengths, cord centre line)
PRIM_FIXED_TO_THROAT = 34.85  # D, R4.0 post: fixed point in the R10 dead end -> eye throat
PRIM_FIXED_TO_THROAT_TODAY = 19.43  # today's eye on H2 (R6.45)
EYE_THROAT_MM = 12.0  # throat to post centre, today's eye
PRIM_POST_R = 4.0
PRIM_POST_R_TODAY = 6.45
CABLE_POST_TO_FIXED = 160.87  # CableKnob centre -> fixed point on the R11 circle (D, cam_proposal_metrics geometry)
CABLE_LEAD = 19.998  # fixed point -> H1 boss centre
CABLE_BOSS_R = 8.0  # H1 boss pitch (Cut-Revolve2, unchanged)
CABLE_THROAT_MAX = 12.05  # throat from the H1 boss centre, max (cord clears the disc rim by 1.0)
LOAD_SKETCH_TODAY = 164.81  # CAD Load primary half (STR-11), the twin's Lp0 for every row
# Tensioner slot (CAD-10): 5.1 mm from B(-188.16, 27.70) (today's screw, forward end) to B(-193.00, 26.20)
SLOT = ((-188.16, 27.70), (-193.00, 26.20))


def eye_loop(r: float, throat: float = EYE_THROAT_MM) -> float:
    """Pitch length of an eye from its throat round a post of pitch radius r and back: two tangent legs plus the
    wrapped arc (geometry, exact)."""
    leg = math.sqrt(throat**2 - r**2)
    wrap = 2.0 * math.pi - 2.0 * math.acos(r / throat)
    return 2.0 * leg + r * wrap


def cam_polylines_d(step: float):
    return cv.polylines(cv.primary_segments(CAM_D["s_p"]), cv.spec_cable(CAM_D), step)


LOCK_STRAIN_NOTE = (
    "TWIN-CHK (2026-12-04): one limit, one source. run2/DESIGN_LOCK.md section 2 makes 0.77 % at full draw a hard "
    "limit ('never relaxed'), so this build's draw_strain row (draw_force, full draw) warns and fails at it: "
    "limb_strain_warn_pct = limb_strain_fail_pct = 0.77 (were the CORE-20 base's 1.2 / 1.5). The lock judges strain "
    "at full draw only (STR-03, STR-08): the rear-stop row draw_strain_rear_stop (carriage_statics) WARNs above it "
    "and FAILs above the rear-stop fail limit 1.5 %, its limit before TWIN-CHK. Number from docs/strings/fatigue.md (STR-05): 1e5-cycle limit, factor 10 on life, median of nine "
    "literature materials 0.77 % (0.40-1.23), assumed (literature), free span. Bench test 2026-12-09 "
    "(docs/tests/limb_bending_2026-12-09.md, measured): first damage at 0.78 % strain on a 25 x 5 blank; Gabriel kept "
    "0.77 % (DESIGN_LOCK 2).")
# TWIN-MEAS: DESIGN_LOCK 2 (Gabriel 12-09) counts the limb modulus of the 12-09 bench tests as measured; the value stays
# the nominal 35.0 GPa (Instron 35.5, mean 34.0, recommended 35 +/- 2).
MEASURED_E_GPA = 35.0
MEASURED_E_SOURCE = "docs/tests/limb_bending_2026-12-09.md"


def apply_measured_E(data: dict) -> dict:
    """TWIN-MEAS: the Run 2 build presets label E measured (the value is not changed; it must be the measured 35.0)."""
    ls = data["limbs_strings"]
    if float(ls["E_GPa"]) != MEASURED_E_GPA:
        raise ValueError(f"E {ls['E_GPa']} GPa is not the 12-09 bench value {MEASURED_E_GPA}: not labelled measured")
    ls["E_provenance"] = "measured"
    return data


def apply_lock_strain_limit(data: dict) -> dict:
    """TWIN-CHK item 2: the Run 2 build presets carry the lock's 0.77 % as draw_strain's warn and fail limit."""
    lim = data["limits"]
    v = float(lim["limb_strain_target"]["value"])
    lim["limb_strain_warn_pct"] = v
    lim["limb_strain_fail_pct"] = v
    lim["limb_strain_target"]["note"] = LOCK_STRAIN_NOTE
    return data


def preset_dict(name: str, width: float, dlp: float) -> dict:
    d = load_preset(BASE_PRESET)
    ls = d.limbs_strings
    ls.limb_width_mm, ls.limb_thickness_mm, ls.section_mode, ls.delta_Lp_mm, ls.delta_Ls_mm = width, 5.0, "stadium", round(dlp, 4), 0.0
    data = d.model_dump(mode="json")
    data["name"] = name
    apply_lock_strain_limit(data)
    apply_measured_E(data)
    data["description"] = (
        f"STR-03 build on STR-14's cam D (cable R11 circle on the axle, today's primary track; "
        f"docs/strings/cam_proposal.md section 3). {BASE_PRESET} with, and nothing else: limbs {width:g} x 5.0 mm "
        f"full-width stadium strip (section_mode stadium), delta_Lp {dlp:.4f} mm per half on the CAD Load string "
        f"164.81 (sized to 0.770 % at full draw, kink y 3.5236), delta_Ls 0. The DesignSpec holds no cam: solve this "
        f"preset only through px2_twin.sims.string_opt.build_pick.solve_build, which passes cam D as cam_polylines. "
        f"Through the engine alone it runs on the snapshot's frozen cam, which is NOT this build (slack at brace). "
        f"Values simulated (strain sizing), measured (E 35: {MEASURED_E_SOURCE}, Instron 35.5 GPa, nominal 35 kept; "
        f"TWIN-MEAS) or assumed (limits); docs/handoffs/STR-03.md."
    )
    return data


def solve_build(name: str, hand: bool = True) -> dict:
    """One solve of a STR-03 preset on cam D (draw_force with cam_polylines), in cam_variants' row format."""
    d = load_preset(name)
    ls = d.limbs_strings
    return cv.solve(CAM_D, d, load_snapshot(), ls.limb_width_mm, ls.section_mode, ls.delta_Lp_mm, ls.delta_Ls_mm,
                    hand=hand)


# ------------------------------------------------------------------------------------------------ jobs
def _size(width: float) -> dict:
    t = time.time()
    r = cv.size_strain(CAM_D, load_preset(BASE_PRESET), load_snapshot(), width, "stadium", 0.0, dLp0=60.0, hand=True)
    r["valid"], r["reject"] = cv.valid(r) if r.get("ok") else (False, r.get("error"))
    r["runtime_s"] = time.time() - t
    for k in ("cable_states", "primary_states"):
        r.pop(k, None)
    return r


def _root(args) -> dict:
    """Same strings on STR-10's two-support root (RootOption), alone or with the CAD tip grip (TipGrip)."""
    from px2_twin.sims.draw_force.root import RootOption, TipGrip
    from px2_twin.sims.draw_force.sim import SIM

    width, dlp, model = args
    base = load_preset(BASE_PRESET)
    d = cv._design(base, width, "stadium", dlp, 0.0)
    t = time.time()
    out, _, pr, ex = SIM._solve(d, load_snapshot(), probe_string_xs=[cv.LATCHED_X], length_kink_y=cv.LENGTH_KINK_Y,
                                root=RootOption(), tip=TipGrip() if model == "root+tip" else None,
                                cam_polylines=cam_polylines_d(base.solver.cam_polyline_step_mm))
    f, ov = out.points[-1], out.overtravel_points
    return dict(width=width, model=model, dLp=dlp, peak_N=out.peak_hook_N, dU_J=out.stored_energy_J,
                W_minus_dU=out.work_hook_J - out.stored_energy_J, strain_bend_full=f.strain_pct,
                strain_total_full=f.strain_total_pct, peak_strain_s=ex["points"][-1]["peak_strain_s"],
                ov_strain_total=max(p.strain_total_pct for p in ov), ov_peak_N=max(p.hook_N for p in ov),
                latched_N=pr[0].hook_N if pr[0] else None, brace_x=out.brace.x_B, brace_Tp=out.brace.Tp_N,
                brace_Ts=out.brace.Ts_N, rot=out.cam_rotation_deg, stroke=f.draw_mm, runtime_s=time.time() - t)


def _sens(args) -> dict:
    width, dlp, dp, ds = args
    r = cv.solve(CAM_D, load_preset(BASE_PRESET), load_snapshot(), width, "stadium", dlp + dp, ds, hand=True)
    keep = ("dLp", "dLs", "peak_N", "dU_J", "latched_N", "latched_dU", "strain_total_full", "ov_strain_total",
            "ov_peak_N", "hand_N", "brace_Tp", "brace_Ts", "catch_margin_mm", "rot", "Ts_full_N", "Ts_ov_max_N",
            "Tp_full_N", "Tp_ov_max_N")
    return dict(d_primary=dp, d_cable=ds, **{k: r.get(k) for k in keep})


# ------------------------------------------------------------------------------------------------ tables
def at_e(r: dict) -> dict:
    """Forces and energies at E 30 / 35 / 40 (exact E scaling: positions and strains do not depend on E)."""
    out = {}
    for e in E_RANGE:
        k = e / 35.0
        h = r["hooks_10"]
        out[f"{e:g}"] = dict(
            peak_full_nut_kink_N=r["peak_N"] * k, latched_on_nut_N=r["latched_N"] * k,
            full_on_hooks_N=h["F_full_N"] * k, rear_stop_on_hooks_N=r["ov_peak_N"] * k,
            hand_hooks_outer_N=r["hand_N"] * k, hand_hooks_inner_N=r["hooks_8.1"]["hand_peak_N"] * k,
            dU_full_J=r["dU_J"] * k, dU_latched_J=r["latched_dU"] * k,
            Tp_full_N=r["Tp_full_N"] * k, Tp_rear_stop_N=r["Tp_ov_max_N"] * k,
            Ts_full_N=r["Ts_full_N"] * k, Ts_rear_stop_N=r["Ts_ov_max_N"] * k)
    return out


def bolt_table(du_full: float, du_latched: float) -> list[dict]:
    rows = []
    for gr in BOLTS_GR:
        band = ETA_EVIDENCE.get(gr)
        rows.append(dict(
            bolt_gr=gr, bolt_g=round(gr * GRAIN_G, 2), eta_lock=ETA_LOCK,
            at_bolt_full_J=ETA_LOCK * du_full, at_bolt_latched_J=ETA_LOCK * du_latched,
            margin_to_floor_J=ETA_LOCK * du_full - FLOOR_J,
            evidence_eta_low_mid_high=band,
            evidence_at_bolt_J=None if band is None else [b * du_full for b in band],
            note=None if band else "no BAL-06 evidence band at this mass (the bands stop at 260 gr); eta rises with "
                                   "bolt mass in every source, so 250 gr's band is a lower bound here (assumed)"))
    return rows


def string_table(lp: float) -> dict:
    prim_half_throat = lp + PRIM_FIXED_TO_THROAT
    loop = eye_loop(PRIM_POST_R)
    today_half_throat = LOAD_SKETCH_TODAY + PRIM_FIXED_TO_THROAT_TODAY
    today_loop = eye_loop(PRIM_POST_R_TODAY)
    cab_throat = CABLE_POST_TO_FIXED + CABLE_LEAD - EYE_THROAT_MM
    cab_loop = eye_loop(CABLE_BOSS_R)
    ux, uy = SLOT[1][0] - SLOT[0][0], SLOT[1][1] - SLOT[0][1]
    slot_len = math.hypot(ux, uy)
    return dict(
        primary=dict(
            twin_path_half_Lp=lp, delta_over_cad_load_half=lp - LOAD_SKETCH_TODAY,
            fixed_point_to_throat=PRIM_FIXED_TO_THROAT, half_to_throat=prim_half_throat,
            eye_loop_R4=loop, finished_centreline_throat_to_throat=2 * prim_half_throat,
            finished_centreline_with_both_eyes=2 * prim_half_throat + 2 * loop,
            today_same_convention=2 * today_half_throat + 2 * today_loop, today_cad_body_mm=461.0,
        ),
        cable=dict(
            post_centre_to_fixed_point=CABLE_POST_TO_FIXED, lead_fixed_point_to_H1=CABLE_LEAD,
            post_centre_to_H1_centre=CABLE_POST_TO_FIXED + CABLE_LEAD,
            post_centre_to_throat=cab_throat, throat_from_H1_max=CABLE_THROAT_MAX, eye_loop_R8=cab_loop,
            post_end="unchanged from today's cable (CableKnob, R 7.5); its loop is the maker's, as today",
        ),
        tensioner_slot=dict(length_mm=slot_len, unit=(ux / slot_len, uy / slot_len)),
    )


def run(procs: int = 4) -> dict:
    t0 = time.time()
    with ProcessPoolExecutor(max_workers=min(procs, 4)) as ex:
        sized = dict(zip(BUILDS, ex.map(_size, [b["width"] for b in BUILDS.values()])))
        jobs_root = [(BUILDS[k]["width"], sized[k]["dLp"], m) for k in BUILDS for m in ("root", "root+tip")]
        jobs_sens = [(BUILDS["pick"]["width"], sized["pick"]["dLp"], dp, ds) for dp, ds in SENS]
        f_root = ex.map(_root, jobs_root)
        f_sens = ex.map(_sens, jobs_sens)
        roots, sens = list(f_root), list(f_sens)
    s14 = json.loads(STR14_METRICS.read_text(encoding="utf-8"))
    s14rows = {(r["case"], r["width"]): r for r in s14["rows"]}
    builds = {}
    for k, b in BUILDS.items():
        r = sized[k]
        ref = s14rows[("D", b["width"])]
        builds[k] = dict(
            preset=b["preset"], width=b["width"], row={kk: v for kk, v in r.items() if kk != "curve"},
            at_E=at_e(r), bolts=bolt_table(r["dU_J"], r["latched_dU"]), strings=string_table(r["Lp"]),
            roots=[x for x in roots if x["width"] == b["width"]],
            reproduces_str14=dict(dLp=r["dLp"] - ref["dLp"], dU_J=r["dU_J"] - ref["dU_J"],
                                  peak_N=r["peak_N"] - ref["peak_N"], hand_N=r["hand_N"] - ref["hand_N"]),
        )
    comparison = {f"{c}_{w:g}": dict(at_E=at_e(s14rows[(c, w)]), valid=s14rows[(c, w)]["valid"],
                                       reject=s14rows[(c, w)]["reject"], brace_Tp=s14rows[(c, w)]["brace_Tp"],
                                       dU_J=s14rows[(c, w)]["dU_J"], strain_rear_stop=s14rows[(c, w)]["ov_strain_total"])
                  for c, w in (("today", 30.0), ("today", 25.0), ("E", 30.0))}
    metrics = dict(
        note="STR-03 build pick on STR-14's cam D. Forces, energies, strains simulated (draw_force 1.4.0 with "
             "cam_polylines; hand force carriage_statics on the hooks, y 10.0 outer / 8.1 inner); E assumed 35 "
             "(30-40, exact scaling); eta 0.65 assumed (DESIGN_LOCK). Comparison rows are STR-14's "
             "(cam_proposal_metrics.json), not re-solved.",
        base_preset=BASE_PRESET, cam=CAM_D, builds=builds, sensitivity_pick=sens, comparison=comparison,
        runtime_s=time.time() - t0,
    )
    METRICS.write_text(json.dumps(metrics, indent=1, default=str) + "\n", encoding="utf-8", newline="\n")
    curve = dict(
        note="Draw curve of the STR-03 builds on cam D, E 35 solved; E 30 / 40 by exact scaling (simulated). "
             "Columns: draw mm from brace, hook force N at E 30 / 35 / 40, primary Tp N, cable Ts N, cam angle "
             "phi deg, limb strain bending + membrane % (string at the CAD Load kink y 3.5236). rear_stop: the "
             "string on the hooks (y 10.0) at x -186.32.",
        columns=["draw_mm", "hook_N_E30", "hook_N_E35", "hook_N_E40", "Tp_N_E35", "Ts_N_E35", "phi_deg",
                 "strain_total_pct"],
        builds={k: dict(preset=BUILDS[k]["preset"],
                        points=[[c[0], round(c[1] * 30 / 35, 3), c[1], round(c[1] * 40 / 35, 3), c[2], c[3], c[4], c[5]]
                                for c in sized[k]["curve"]],
                        rear_stop=dict(string_x_B=-186.32, hook_N_E35=sized[k]["ov_peak_N"],
                                       strain_total_pct=sized[k]["ov_strain_total"]))
                for k in BUILDS},
    )
    CURVE.write_text(json.dumps(curve, indent=1) + "\n", encoding="utf-8", newline="\n")
    for k, b in BUILDS.items():
        p = PRESET_DIR / f"{b['preset']}.json"
        p.write_text(json.dumps(preset_dict(b["preset"], b["width"], sized[k]["dLp"]), indent=2, ensure_ascii=False)
                     + "\n", encoding="utf-8", newline="\n")
    return metrics


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--procs", type=int, default=4)
    a = ap.parse_args()
    m = run(a.procs)
    for k, b in m["builds"].items():
        r = b["row"]
        print(k, b["preset"], f"dLp {r['dLp']:.4f} dU {r['dU_J']:.3f} peak {r['peak_N']:.1f} hand {r['hand_N']:.1f} "
              f"rear {r['ov_peak_N']:.1f} strain {r['strain_total_full']:.4f}/{r['ov_strain_total']:.4f} "
              f"valid {r['valid']} {r['reject']}; vs STR-14 {b['reproduces_str14']}")
        for x in b["roots"]:
            print("   ", x["model"], f"strain {x['strain_total_full']:.4f} at s {x['peak_strain_s']:.2f}, "
                  f"peak {x['peak_N']:.1f}, dU {x['dU_J']:.3f}, W-dU {x['W_minus_dU'] * 1000:.2f} mJ")
    print(f"{m['runtime_s']:.0f} s")


if __name__ == "__main__":
    main()
