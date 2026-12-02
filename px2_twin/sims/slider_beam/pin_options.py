"""TRIG-22: the three rear-pin fixes of run2/DESIGN_LOCK.md section 4 side by side (Ø4, Ø5 = A3, A6).

    python -m px2_twin.sims.slider_beam.pin_options

Writes docs/carriage/pin_options.json. For each option, both shipped levers, mu 0.1 / 0.2 / 0.3 and both support
bounds (rear_pin.BOUNDS: stiff = clamped at the plate inner faces, loose = pinned at the plate outer faces): the rear
pin's resultant bending (x and z planes), maximum over the cocking path on the hooks to the rear stop, scaled
exactly to 517 N and 600 N string force at full draw (every load is linear in F at a fixed pose and friction sign),
plus the rear-stop value with the hand pushing on to limits.hand_force_limit_N (end-cap load, assumed overshoot).

Options (pin model only; the CAD changes each one forces are in docs/handoffs/TRIG-22.md):
- A0: today, Ø3 (reference).
- D4: Ø4 pin, sliders and slots follow the pin with today's 0.55 W300 wall (slider bore 4.0, across flats 5.1).
- A3: Ø5 pin, same rule (bore 5.0, across flats 6.1, slot 6.2: CAD-16's read).
- A6: Ø3 pin, a carriage-fixed x support at |y| 3.2 (the 4.3x0 slider remade in metal and tied to PlateSliderV3)
  and a bushed midarm eye (load spread over |y| <= 3.2). Stiff/loose = clamped/pinned at |y| 3.2.

Sensitivity (one input at a time, A3, as-built, mu 0.3, loose, 600 N): limb E 30 / 40 (curve shape at fixed
600 N), slider E 2500 / 4500 MPa, pin E 190 / 210 GPa.

Simulated; E, mu, the fixity bounds, slider and pin moduli and the 500 MPa pin limit are assumed.
"""

from __future__ import annotations

import argparse
import json
from pathlib import Path

from px2_twin.core.cad_import import load_snapshot
from px2_twin.core.engine import apply_overrides, load_preset
from px2_twin.sims.carriage_statics.sim import SIM as CAR_SIM
from px2_twin.sims.draw_force.sim import SIM as DRAW_SIM
from px2_twin.sims.slider_beam.rear_pin import BOUNDS, RearPinModel
from px2_twin.sims.slider_beam.trig22 import PathArrays, path_lists, rear_pin_on_path

ROOT = Path(__file__).resolve().parents[3]
OUT = ROOT / "docs" / "carriage" / "pin_options.json"
PRESETS = ("asbuilt_2026_12_01", "frozen_2026_11_29")
MU_LIST = (0.1, 0.2, 0.3)
F_TARGETS = (517.0, 600.0)
A6_KW = dict(support_y=3.2, midarm_bands=((-3.2, 3.2),))


def option_design(d, opt: str):
    """The design an option runs on. Ø4 / Ø5: sliders follow the pin with today's 0.55 mm W300 wall."""
    dd = {"D4": 4.0, "A3": 5.0}.get(opt)
    if dd is None:
        return d
    return apply_overrides(d, {"plates_sliders.dowel_d_mm": dd, "plates_sliders.slider_bore_mm": dd,
                               "plates_sliders.slider_across_flats_mm": dd + 1.1,
                               "plates_sliders.slot_width_mm": dd + 1.2})


def option_model(d, opt: str) -> RearPinModel:
    return RearPinModel(d, supports=BOUNDS, **(A6_KW if opt == "A6" else {}))


def evaluate(d, cs, opt: str) -> dict:
    """One option on one carriage_statics output: path maximum per bound, natural and scaled to 517 / 600 N."""
    dd = option_design(d, opt)
    lists = path_lists(cs)
    pts = lists["hooks_to_rear_stop"]
    rp = rear_pin_on_path(dd, option_model(dd, opt), pts, "hooks_to_rear_stop", cs, PathArrays(pts))
    F_ref = cs.points[-1].F_N
    out = dict(F_full_draw_N=F_ref, d_pin_mm=dd.plates_sliders.dowel_d_mm,
               cap_reaction_at_hand_limit_N=rp.cap_reaction_at_hand_limit_N)
    for b in rp.bounds:
        out[b.support] = dict(
            max_MPa=b.sigma_MPa, y_mm=b.y_mm, at_list=b.at.list, at_xR_B=b.at.xR_B,
            rear_stop_MPa=b.sigma_rear_stop_MPa, full_draw_MPa=b.sigma_full_draw_MPa,
            cap_mid_at_hand_limit_MPa=(rp.sigma_cap_mid_MPa or {}).get(b.support),
            cap_out_at_hand_limit_MPa=(rp.sigma_cap_out_MPa or {}).get(b.support),
            **{f"max_at_{int(F)}N_MPa": b.sigma_MPa * F / F_ref for F in F_TARGETS})
    return out


def _cs(cad, preset: str, over: dict):
    d = apply_overrides(load_preset(preset), over)
    df, _ = DRAW_SIM.run(d, cad, {})
    cs, _ = CAR_SIM.run(d, cad, {"draw_force": df})
    return d, cs


def run() -> dict:
    cad = load_snapshot()
    res: dict = dict(provenance="simulated; E, mu, fixity bounds, slider/pin moduli and the 500 MPa limit assumed",
                     limit_MPa=load_preset("asbuilt_2026_12_01").limits.pin_bending_limit_MPa,
                     grid={}, sensitivity={})
    for p in PRESETS:
        res["grid"][p] = {}
        for mu in MU_LIST:
            d, cs = _cs(cad, p, {"limbs_strings.E_GPa": 35.0, "plates_sliders.mu": mu})
            res["grid"][p][f"mu{mu}"] = {o: evaluate(d, cs, o) for o in ("A0", "D4", "A3", "A6")}
    base = {"limbs_strings.E_GPa": 35.0, "plates_sliders.mu": 0.3}
    cases = {"nominal": {}, "limb_E30": {"limbs_strings.E_GPa": 30.0}, "limb_E40": {"limbs_strings.E_GPa": 40.0},
             "slider_E2500": {"plates_sliders.E_slider_MPa": 2500.0},
             "slider_E4500": {"plates_sliders.E_slider_MPa": 4500.0},
             "pin_E190": {"plates_sliders.dowel_E_MPa": 190000.0}}
    for k, over in cases.items():
        d, cs = _cs(cad, "asbuilt_2026_12_01", dict(base, **over))
        r = evaluate(d, cs, "A3")
        res["sensitivity"][k] = {b: r[b]["max_at_600N_MPa"] for b in BOUNDS}
    return res


def main(argv: list[str] | None = None) -> None:
    argparse.ArgumentParser(description=__doc__).parse_args(argv)
    res = run()
    OUT.write_text(json.dumps(res, indent=1, sort_keys=True), encoding="utf-8", newline="\n")
    print(f"wrote {OUT}")


if __name__ == "__main__":
    main()
