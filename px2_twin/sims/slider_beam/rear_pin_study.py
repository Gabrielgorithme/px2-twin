"""TRIG-22 study: the rear carriage pin (3x33 Dowel-2) in bending, and slider_beam over every point of each path.

    python -m px2_twin.sims.slider_beam.rear_pin_study

Writes docs/carriage/rear_pin_metrics.json. One process, no pool (Winder CPU rule, lane.md).

What it computes (all `simulated`; E, mu, the plate fixity bounds and the pin material are `assumed`):
- For the two shipped presets (frozen lever R 85 / L 126.75, as-built lever R 86.4 / L 125.4), E 30/35/40 GPa
  (limb modulus, draw curve re-solved), mu 0.1/0.2/0.3 (slot friction): the rear pin's resultant bending stress
  (x and z planes) on carriage_statics `points` (CAD Load kink curve, to full draw) and on the cocking path on the
  hooks to the rear stop (`hook_points` + `overtravel_points`), at full draw, at the rear stop, and the maximum over
  every point, for the four support cases of rear_pin.SUPPORTS (stiff and loose are the bounds).
- The same numbers scaled to 517 N and 600 N string force at full draw on `points`: every beam load is linear in
  the carriage loads (C, N1, N2), and those are linear in the string force F at a fixed pose and fixed friction
  signs, so the scaling factor is exact (factor = target / F at full draw on `points`).
- slider_beam's own D1/D2 flank and dowel quantities at every point of each path (path.ExistingBeamPath), with the
  existing single-point rows beside them and every case where the path maximum changes the row's status.
- Alternatives (as-built and frozen, E 35 mu 0.2, hook path to the rear stop): Ø3.5 / Ø4 / Ø5 pin, a
  carriage-fixed support reaching |y| 3.2 (sleeve), a bushed midarm eye (load spread over |y| <= 3.2), and their
  allowable against a hardened dowel.
"""

from __future__ import annotations

import argparse
import json
from pathlib import Path

from px2_twin.core.cad_import import load_snapshot
from px2_twin.core.engine import apply_overrides, load_preset
from px2_twin.sims.carriage_statics.sim import SIM as CAR_SIM
from px2_twin.sims.draw_force.sim import SIM as DRAW_SIM
from px2_twin.sims.slider_beam.rear_pin import BOUNDS, CAD_MIDARM_BANDS, SUPPORTS, RearPinModel
from px2_twin.sims.slider_beam.sim import SIM as BEAM_SIM
from px2_twin.sims.slider_beam.trig22 import PathArrays, beam_path_max, path_lists

ROOT = Path(__file__).resolve().parents[3]
OUT = ROOT / "docs" / "carriage" / "rear_pin_metrics.json"

PRESETS = ("frozen_2026_11_29", "asbuilt_2026_12_01")
E_LIST = (30.0, 35.0, 40.0)
MU_LIST = (0.1, 0.2, 0.3)
F_TARGETS = (517.0, 600.0)  # North Star section 4: nominal and overload
ALL = tuple(SUPPORTS)

# Pin material bounds (assumed: no material on the dowel in any CAD snapshot; CAD read barred by the freeze,
# SUP 2026-12-02 03:05). Values from the standards as recalled, to be confirmed against the purchased part.
MATERIALS = {
    "stainless_1.4305_annealed": dict(Rp02_MPa=190.0, source="EN 10088-3, 1.4305 +AT, Rp0.2 >= 190 MPa (minimum)"),
    "stainless_1.4305_cold_drawn": dict(Rp02_MPa=350.0,
                                        source="EN 10088-3, 1.4305 +C bright bar, Rp0.2 about 350 MPa (typical)"),
    "hardened_dowel_ISO8734_A": dict(Rp02_MPa=1500.0,
                                     source="ISO 8734 type A (1.3505-class, 550-650 HV); bending yield taken as "
                                            "1500 MPa, a conservative fraction of Rm about 1900-2100 MPa from "
                                            "the hardness (EN ISO 18265)"),
}


def _pt(lst: str, p) -> dict:
    return dict(list=lst, xR_B=round(p.xR_B, 3), string_x_B=round(p.string_x_B, 3), draw_mm=round(p.draw_mm, 3),
                F_N=round(p.F_N, 2))


def rear_pin_case(model: RearPinModel, d, cs, supports=ALL) -> dict:
    mu = d.plates_sliders.mu
    lists = path_lists(cs)
    out: dict = {}
    F_ref = cs.points[-1].F_N
    out["F_full_draw_points_N"] = F_ref
    for name in ("points", "hooks_to_rear_stop"):
        if name not in lists:
            continue
        pts = lists[name]
        a = PathArrays(pts)
        r = model.path(a.C, a.ux, a.uz, a.N2, mu, supports=supports)
        fd = pts[-1][1] if name == "points" else cs.overtravel_points[0]
        rs = cs.overtravel_points[-1] if name == "hooks_to_rear_stop" else None
        rfd = model.point(fd.C_N, fd.u_coupler, fd.N2_N, mu, supports=supports)
        rrs = None if rs is None else model.point(rs.C_N, rs.u_coupler, rs.N2_N, mu, supports=supports)
        res = dict(n_points=len(pts), sigma_z_max_MPa=r["sigma_z_MPa"], full_draw=_pt("", fd),
                   rear_stop=None if rs is None else _pt("overtravel_points", rs), supports={})
        for s in supports:
            lst, p = pts[r[s]["i"]]
            res["supports"][s] = dict(
                max_MPa=r[s]["sigma_MPa"], y_mm=r[s]["y"], at=_pt(lst, p), x_plane_at_max_MPa=r[s]["sigma_x_MPa"],
                full_draw_MPa=rfd[s]["sigma_MPa"], rear_stop_MPa=None if rrs is None else rrs[s]["sigma_MPa"],
                **{f"max_at_{int(F)}N_MPa": r[s]["sigma_MPa"] * F / F_ref for F in F_TARGETS},
                **{f"full_draw_at_{int(F)}N_MPa": rfd[s]["sigma_MPa"] * F / F_ref for F in F_TARGETS})
        out[name] = res
    return out


def existing_case(d, cad, cs) -> dict:
    lists = path_lists(cs)
    o, chk = BEAM_SIM.run(d, cad, {"carriage_statics": cs})
    rows = {c.id: c for c in chk}
    lim = d.limits
    res = dict(rows={k: dict(value=c.value, status=c.status) for k, c in rows.items()}, paths={}, status_changes=[])
    for m in beam_path_max(d, cad, lists):
        f, b = m.flank.value, m.bend.value
        fs = "FAIL" if f > lim.w300_static_limit_MPa else ("WARN" if f > lim.flank_pressure_target_MPa else "PASS")
        bs = "PASS" if b <= lim.pin_bending_limit_MPa else "FAIL"
        res["paths"][m.path] = dict(flank_MPa=f, flank_status=fs, flank_at=m.flank.model_dump(),
                                    bend_MPa=b, bend_status=bs, bend_at=m.bend.model_dump())
        for row, st, v in (("beam_flank_peak", fs, f), ("beam_dowel_bending", bs, b)):
            if st != rows[row].status:
                res["status_changes"].append(dict(row=row, path=m.path, row_value=rows[row].value,
                                                  row_status=rows[row].status, path_max=round(v, 2),
                                                  path_status=st))
    return res


def alternatives(cad) -> dict:
    """E 35, mu 0.2, hook path to the rear stop. Each alternative rebuilds the pin model with a modified design."""
    alts = {
        "A0_baseline_d3.0": dict(over={}, kw={}),
        "A1_pin_d3.5": dict(over={"plates_sliders.dowel_d_mm": 3.5}, kw={}),
        "A2_pin_d4.0": dict(over={"plates_sliders.dowel_d_mm": 4.0}, kw={}),
        "A3_pin_d5.0": dict(over={"plates_sliders.dowel_d_mm": 5.0}, kw={}),
        "A4_support_at_y3.2": dict(over={}, kw=dict(support_y=3.2)),
        "A5_bushed_midarm_eye_y3.2": dict(over={}, kw=dict(midarm_bands=((-3.2, 3.2),))),
        "A6_support_y3.2_and_bushed_eye": dict(over={}, kw=dict(support_y=3.2, midarm_bands=((-3.2, 3.2),))),
    }
    res: dict = {}
    for name in PRESETS:
        d0 = apply_overrides(load_preset(name), {"limbs_strings.E_GPa": 35.0, "plates_sliders.mu": 0.2})
        df, _ = DRAW_SIM.run(d0, cad, {})
        cs, _ = CAR_SIM.run(d0, cad, {"draw_force": df})
        res[name] = {}
        for k, a in alts.items():
            d = apply_overrides(d0, a["over"]) if a["over"] else d0
            if "plates_sliders.dowel_d_mm" in a["over"]:
                # the sliders and the slot follow the pin, same 0.55 wall as today (CAD change of every slider and
                # all four slotted plates; the z foundation keeps the same stiffness per unit length)
                dd = a["over"]["plates_sliders.dowel_d_mm"]
                d = apply_overrides(d, {"plates_sliders.slider_bore_mm": dd,
                                        "plates_sliders.slider_across_flats_mm": dd + 1.1})
            m = RearPinModel(d, supports=BOUNDS, **a["kw"])
            r = rear_pin_case(m, d, cs, supports=BOUNDS)
            h = r["hooks_to_rear_stop"]["supports"]
            res[name][k] = {s: dict(max_MPa=h[s]["max_MPa"], max_at_517N_MPa=h[s]["max_at_517N_MPa"],
                                    max_at_600N_MPa=h[s]["max_at_600N_MPa"],
                                    full_draw_at_517N_MPa=h[s]["full_draw_at_517N_MPa"],
                                    rear_stop_MPa=h[s]["rear_stop_MPa"], y_mm=h[s]["y_mm"]) for s in BOUNDS}
            res[name][k]["design"] = dict(a["over"], **{kk: (list(v) if isinstance(v, tuple) else v)
                                                        for kk, v in a["kw"].items()})
    return res


def convergence(cad) -> dict:
    """As-built, E 35, mu 0.2: draw step, carriage samples and beam dy halved twice, all together."""
    base = load_preset("asbuilt_2026_12_01")
    sv = base.solver
    res = []
    for k in (1, 2, 4):
        d = apply_overrides(base, {"solver.draw_step_mm": sv.draw_step_mm / k,
                                   "solver.carriage_samples": sv.carriage_samples * k,
                                   "solver.beam_dy_mm": sv.beam_dy_mm / k})
        df, _ = DRAW_SIM.run(d, cad, {})
        cs, _ = CAR_SIM.run(d, cad, {"draw_force": df})
        r = rear_pin_case(RearPinModel(d, supports=BOUNDS), d, cs, supports=BOUNDS)
        e = {m.path: m for m in beam_path_max(d, cad, path_lists(cs))}
        h = r["hooks_to_rear_stop"]["supports"]
        res.append(dict(refine=k, draw_step_mm=d.solver.draw_step_mm, carriage_samples=d.solver.carriage_samples,
                        beam_dy_mm=d.solver.beam_dy_mm, n_hook_path=r["hooks_to_rear_stop"]["n_points"],
                        rear_pin_stiff_MPa=h["stiff"]["max_MPa"], rear_pin_loose_MPa=h["loose"]["max_MPa"],
                        flank_hooks_MPa=e["hooks_to_rear_stop"].flank.value,
                        dowel_hooks_MPa=e["hooks_to_rear_stop"].bend.value,
                        flank_points_MPa=e["points"].flank.value, dowel_points_MPa=e["points"].bend.value))
    return dict(steps=res, max_rel_change_1_to_4={
        q: abs(res[2][q] - res[0][q]) / abs(res[2][q]) for q in res[0]
        if q.endswith("_MPa")})


def run() -> dict:
    cad = load_snapshot()
    res: dict = dict(
        provenance=("simulated (Euler-Bernoulli pin, carriage_statics loads); E, mu, plate fixity bounds, pin "
                    "material assumed; nothing validated"),
        midarm_bands_y=[list(b) for b in CAD_MIDARM_BANDS],
        supports={k: dict(at=v[0], clamped=v[1]) for k, v in SUPPORTS.items()},
        materials=MATERIALS, grid={}, existing={})
    for name in PRESETS:
        res["grid"][name] = {}
        res["existing"][name] = {}
        for E in E_LIST:
            d0 = apply_overrides(load_preset(name), {"limbs_strings.E_GPa": E})
            df, _ = DRAW_SIM.run(d0, cad, {})
            for mu in MU_LIST:
                d = apply_overrides(d0, {"plates_sliders.mu": mu})
                cs, _ = CAR_SIM.run(d, cad, {"draw_force": df})
                key = f"E{E}|mu{mu}"
                res["grid"][name][key] = rear_pin_case(RearPinModel(d), d, cs)
                res["existing"][name][key] = existing_case(d, cad, cs)
    res["alternatives"] = alternatives(cad)
    res["convergence"] = convergence(cad)
    return res


def main(argv: list[str] | None = None) -> None:
    argparse.ArgumentParser(description=__doc__).parse_args(argv)
    res = run()
    OUT.parent.mkdir(parents=True, exist_ok=True)
    OUT.write_text(json.dumps(res, indent=1, sort_keys=True), encoding="utf-8", newline="\n")
    print(f"wrote {OUT}")


if __name__ == "__main__":
    main()
