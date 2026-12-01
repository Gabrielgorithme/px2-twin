"""STR-10: rigid clamp against the two-support root (and the CAD tip grip), every case of the task.

    python -m px2_twin.sims.string_opt.root_study [--out docs/strings/root_model_results.json] [--workers 4]

Every case is a full draw_force run (whole mechanism solved at every draw position) on the frozen preset
frozen_2026_11_29 and snapshot 2026-11-29_baseline; only the root / tip options and E change. Results
are simulated; E is assumed (30 / 35 / 40 GPa); the root geometry is nominal CAD geometry (CAD-09,
data/cad_snapshots/2026-12-01_asbuilt_2.json key limb_root; rear-holder blend read from export 2026-11-30_v1). Values 'per limb' are for one of
the two limbs of a cam.
"""

from __future__ import annotations

import argparse
import json
import math
import time
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import numpy as np

PRESET = "frozen_2026_11_29"
LIMB_FLAT_W = 20.0  # build limb width, mm (line load per mm of width)


def _cases() -> list[dict]:
    c: list[dict] = []
    for e in (30.0, 35.0, 40.0):
        for name, root, tip in (("rigid", None, False), ("root", {}, False), ("tip", None, True), ("root+tip", {}, True)):
            c.append(dict(id=f"{name}_E{e:.0f}", group="E", model=name, E=e, root=root, tip=tip))
        c.append(dict(id=f"root+tip_right_E{e:.0f}", group="side", model="root+tip", E=e, root={}, tip=True, clamp_y=72.8404))
        c.append(dict(id=f"rigid_right_E{e:.0f}", group="side", model="rigid", E=e, root=None, tip=False, clamp_y=72.8404))
    # cushion with a stiffness (Gabriel 2026-12-01: the squeeze is an intended preload)
    for etpu, wid in ((25.0, 5.0), (50.0, 5.0), (100.0, 5.0), (50.0, 15.0), (100.0, 15.0)):
        for e in (35.0, 40.0):
            c.append(dict(id=f"root+tip_tpu{etpu:.0f}w{wid:.0f}_E{e:.0f}", group="tpu", model="root+tip", E=e,
                          root=dict(tpu_E_MPa=etpu, tpu_width_mm=wid), tip=True))
    # M3 head as a rigid stop (the CAD as drawn), at every E (audit STR-10.1 finding 2), and with a cushion
    for e in (30.0, 35.0, 40.0):
        c.append(dict(id=f"root+tip_screwstop_E{e:.0f}", group="screw", model="root+tip", E=e, root=dict(screw_contact=True), tip=True))
    for e in (35.0, 40.0):
        c.append(dict(id=f"root+tip_screwstop_tpu50w5_E{e:.0f}", group="screw", model="root+tip", E=e,
                      root=dict(screw_contact=True, tpu_E_MPa=50.0, tpu_width_mm=5.0), tip=True))
    # geometry sensitivity (E 35; positions and strains are E-free without the cushion, forces scale with E)
    geo = [("rear_s-1", dict(rear_shift_s=-1.0)), ("rear_s+1", dict(rear_shift_s=1.0)),
           ("crown_s-1", dict(crown_shift_s=-1.0)), ("crown_s+1", dict(crown_shift_s=1.0)),
           ("squeeze0", dict(crown_shift_n=-0.35)), ("squeeze0.70", dict(crown_shift_n=0.35)),
           ("crownR85", dict(crown_R=85.0)), ("crownR105", dict(crown_R=105.0)), ("crown_flat", dict(crown_R=None)),
           ("blendR0.5", dict(blend_R=0.5)), ("blendR2.0", dict(blend_R=2.0))]
    for lab, g in geo:
        c.append(dict(id=f"root+tip_{lab}_E35", group="geometry", model="root+tip", E=35.0, root=dict(geometry=g), tip=True))
    # convergence (root+tip, E 35)
    for lab, r, sv in (("refine2", dict(refine=2), {}), ("refine4", dict(refine=4), {}), ("refine8", dict(refine=8), {}),
                       ("rk120", {}, dict(elastica_rk4_steps=120)), ("rk240", {}, dict(elastica_rk4_steps=240)),
                       ("step0.25", {}, dict(draw_step_mm=0.25)), ("penalty10", dict(penalty_per_EI=10.0), {}),
                       ("no_geometric_stiffness", dict(geometric_stiffness=False), {})):
        c.append(dict(id=f"root+tip_{lab}_E35", group="convergence", model="root+tip", E=35.0, root=r, tip=True, solver=sv))
    c.append(dict(id="root_refine4_E35", group="convergence", model="root", E=35.0, root=dict(refine=4), tip=False))
    # tip-grip asymmetry bound (right limbs: 0.09 mm one-sided gap over the 20 mm grip -> up to 0.26 deg)
    for d in (-0.26, 0.26):
        c.append(dict(id=f"root+tip_tiprot{d:+.2f}_E35", group="tip_asym", model="root+tip", E=35.0, root={}, tip=True, tip_rot=d))
    return c


def _summ_point(p, ex) -> dict:
    d = dict(draw_mm=p.draw_mm, string_x_B=p.string_x_B, hook_N=p.hook_N, Tp_N=p.Tp_N, Ts_N=p.Ts_N,
             strain_bending_pct=p.strain_pct, strain_total_pct=p.strain_total_pct, phi_deg=p.phi_deg, U_J=p.U_J,
             axial_N_per_limb=(p.axial_clamp_N or 0.0) / 2.0)
    if ex is not None:
        d.update({k: v for k, v in ex.items()})
        d["crown_line_load_N_per_mm"] = ex["crown_R_N_per_limb"] / LIMB_FLAT_W
    else:
        d.update(peak_strain_s=0.0, peak_strain_where="clamp (s = 0)")
    return d


def run_case(case: dict) -> dict:
    try:
        return _run_case(case)
    except Exception as exc:  # recorded, not hidden: the report lists failed cases
        return dict(case=case, error=f"{type(exc).__name__}: {exc}")


def _run_case(case: dict) -> dict:
    from px2_twin.core.cad_import import load_snapshot
    from px2_twin.core.engine import load_preset
    from px2_twin.sims.draw_force.root import RootGeometry, RootOption, TipGrip
    from px2_twin.sims.draw_force.sim import SIM
    from px2_twin.sims.string_opt.metrics import with_overrides, with_solver

    t0 = time.time()
    design = with_overrides(load_preset(PRESET), E_GPa=case["E"])
    if case.get("solver"):
        design = with_solver(design, **case["solver"])
    cad = load_snapshot()
    if "clamp_y" in case:
        cad = cad.model_copy(update={"limb": cad.limb.model_copy(update={"clamp_B": (cad.limb.clamp_B[0], case["clamp_y"])})})
    root = None
    if case["root"] is not None:
        kw = dict(case["root"])
        g = kw.pop("geometry", {})
        root = RootOption(geometry=RootGeometry(**g), **kw)
    tip = None
    if case["tip"]:
        off = (10.0, 7.76)
        if case.get("tip_rot"):
            a = math.radians(case["tip_rot"])
            off = (off[0] * math.cos(a) - off[1] * math.sin(a), off[0] * math.sin(a) + off[1] * math.cos(a))
        tip = TipGrip(axle_offset_local=off)
    out, checks, _, ex = SIM.run_with(design, cad, root=root, tip=tip)
    pts = out.points
    hooks = np.array([p.hook_N for p in pts])
    exp = ex["points"] if ex else [None] * len(pts)
    exo = ex["overtravel"] if ex else [None] * len(out.overtravel_points)
    i_pk = int(hooks.argmax())
    draws = np.array([p.draw_mm for p in pts])
    w_int = float(np.trapezoid(hooks, draws) / 1000.0)
    du_int = float(pts[-1].U_J - pts[0].U_J)
    # validity (audit STR-10.1 findings 1 and 3): the sweep must start at the brace (draw 0) and close
    # W = dU within STR-01's 10 mJ; a sweep that starts late or does not close is reported, not used
    # draw_force's own end-of-sweep test (sim.py): the primary string leaves the cam, or the brace is reached;
    # a sweep that stopped on a solver failure ends before that
    starts_at_brace = bool(pts[0].u_primary[0] > -0.02 or pts[0].string_x_B >= out.brace.x_B)
    closes = bool(abs(out.work_hook_J - out.stored_energy_J) <= 0.010)
    valid = starts_at_brace and closes
    res = dict(
        case=case,
        peak_hook_N=out.peak_hook_N,
        draw_at_peak_mm=pts[i_pk].draw_mm,
        stored_energy_J=out.stored_energy_J,
        work_hook_J=out.work_hook_J,
        work_minus_dU_J=out.work_hook_J - out.stored_energy_J,
        stroke_mm=out.stroke_mm,
        fill_factor=out.stored_energy_J * 1000.0 / (out.peak_hook_N * out.stroke_mm),
        peak_strain_bending_pct=out.peak_strain_pct,
        peak_strain_total_pct=max(p.strain_total_pct for p in pts),
        cam_rotation_deg=out.cam_rotation_deg,
        brace=dict(Tp_N=out.brace.Tp_N, Ts_N=out.brace.Ts_N, x_B=out.brace.x_B, strain_pct=out.brace.strain_pct,
                   **({k: v for k, v in ex["brace"].items()} if ex else {})),
        full=_summ_point(pts[-1], exp[-1]),
        rear_stop=_summ_point(out.overtravel_points[-1], exo[-1]) if out.overtravel_points else None,
        overtravel_note=out.overtravel_note,
        checks={c.id: c.status for c in checks},
        n_points=len(pts),
        draw_first_mm=float(draws[0]),
        draw_last_mm=float(draws[-1]),
        max_draw_gap_mm=float(np.diff(draws).max()) if len(draws) > 1 else None,
        min_draw_step_mm=float(np.diff(draws).min()) if len(draws) > 1 else None,
        work_interval_J=w_int,
        dU_interval_J=du_int,
        interval_closure_mJ=(w_int - du_int) * 1000.0,
        starts_at_brace=starts_at_brace,
        closes_W_dU_10mJ=closes,
        valid=valid,
        runtime_s=time.time() - t0,
    )
    if ex:
        res["track"] = [dict(draw_mm=p.draw_mm, hook_N=p.hook_N, root_rotation_deg=e["root_rotation_deg"],
                             crown_s=e["crown_s"], crown_s_range=e["crown_s_range"], crown_on_blend=e["crown_on_blend"],
                             rear_s=e["rear_s"], crown_R_N_per_limb=e["crown_R_N_per_limb"],
                             rear_R_N_per_limb=e["rear_R_N_per_limb"], lift_off_screw_zone_mm=e["lift_off_screw_zone_mm"],
                             strain_pct=p.strain_pct, peak_strain_s=e["peak_strain_s"])
                        for p, e in zip(list(pts) + list(out.overtravel_points), list(exp) + list(exo))]
        res["n_root_elements"] = ex["n_root_elements"]
    return res


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", default="docs/strings/root_model_results.json")
    ap.add_argument("--workers", type=int, default=4)
    ap.add_argument("--only", default=None, help="comma-separated case-id prefixes")
    a = ap.parse_args(argv)
    cases = _cases()
    if a.only:
        pre = a.only.split(",")
        cases = [c for c in cases if any(c["id"].startswith(p) for p in pre)]
    with ProcessPoolExecutor(max_workers=max(1, min(4, a.workers))) as ex:
        res = list(ex.map(run_case, cases))
    doc = dict(
        task="STR-10", preset=PRESET, snapshot="2026-11-29_baseline", provenance="simulated",
        E_provenance="assumed", geometry_provenance="nominal CAD geometry: CAD-09 2026-12-01_asbuilt_2.json key limb_root, "
        "rear-holder blend read from export 2026-11-30_v1",
        results={r["case"]["id"]: r for r in res},
    )
    Path(a.out).parent.mkdir(parents=True, exist_ok=True)
    Path(a.out).write_text(json.dumps(doc, indent=1, default=float), encoding="utf-8")
    for r in res:
        if "error" in r:
            print(f"{r['case']['id']:38s} FAILED {r['error']}")
            continue
        print(f"{r['case']['id']:38s} peak {r['peak_hook_N']:7.1f} U {r['stored_energy_J']:6.2f} fill {r['fill_factor']:.4f} "
              f"eps {r['peak_strain_bending_pct']:.3f} W-dU {r['work_minus_dU_J']*1000:+7.2f} mJ  "
              f"draw {r['draw_first_mm']:.1f}..{r['draw_last_mm']:.2f} ({r['n_points']} pts) "
              f"{'valid' if r['valid'] else 'INVALID'}  t {r['runtime_s']:.0f}s")
    print("wrote", a.out)


if __name__ == "__main__":
    main()
