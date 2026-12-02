"""TRIG-22: the rear-pin options (pin_options) agree with the engine and with Run 1's study, and their table is current."""

from __future__ import annotations

import json
from pathlib import Path

import pytest

from px2_twin.core.cad_import import load_snapshot
from px2_twin.core.engine import apply_overrides, load_preset
from px2_twin.sims.carriage_statics.sim import SIM as CAR_SIM
from px2_twin.sims.draw_force.sim import SIM as DRAW_SIM
from px2_twin.sims.slider_beam import pin_options as PO
from px2_twin.sims.slider_beam.sim import SIM as BEAM_SIM

ROOT = Path(__file__).resolve().parents[3]


@pytest.fixture(scope="module")
def asbuilt_mu03():
    cad = load_snapshot()
    d = apply_overrides(load_preset("asbuilt_2026_12_01"), {"limbs_strings.E_GPa": 35.0, "plates_sliders.mu": 0.3})
    df, _ = DRAW_SIM.run(d, cad, {})
    cs, _ = CAR_SIM.run(d, cad, {"draw_force": df})
    return cad, d, cs


def test_options_match_the_committed_table_and_the_rows(asbuilt_mu03):
    """pin_options.json is what the code gives; option A0 equals the scorecard rows; Ø5 is the Ø3 run on a resized
    design (mutations caught: Ø5 not applied, A6 kwargs dropped, scaling to 600 N wrong)."""
    cad, d, cs = asbuilt_mu03
    ref = json.loads((ROOT / "docs/carriage/pin_options.json").read_text())["grid"]["asbuilt_2026_12_01"]["mu0.3"]
    _, chk = BEAM_SIM.run(d, cad, {"carriage_statics": cs})
    rows = {c.id: c.value for c in chk}
    for opt in ("A0", "A3", "A6"):
        r = PO.evaluate(d, cs, opt)
        for b in ("stiff", "loose"):
            assert r[b]["max_MPa"] == pytest.approx(ref[opt][b]["max_MPa"], rel=1e-9)
            assert r[b]["max_at_600N_MPa"] == pytest.approx(r[b]["max_MPa"] * 600.0 / cs.points[-1].F_N, rel=1e-12)
            if opt == "A0":
                assert r[b]["max_MPa"] == pytest.approx(rows[f"rear_pin_bending_{b}"], abs=0.05)
    assert ref["A3"]["d_pin_mm"] == 5.0 and ref["A6"]["d_pin_mm"] == 3.0
    assert ref["A3"]["loose"]["max_at_600N_MPa"] < 400.0  # simulated; Ø5 holds 600 N at the loose bound, mu 0.3
    assert ref["A6"]["loose"]["max_at_600N_MPa"] > 499.0  # A6 is at the limit here


def test_d5_is_the_bending_ratio_of_d3_in_the_x_plane():
    """Independent check: at a statically determinate support (loose = pinned) the x moment does not depend on the
    pin, so sigma_x scales as (3/5)^3 between the Ø3 and Ø5 models at the same loads."""
    d = load_preset("asbuilt_2026_12_01")
    C, u = 889.3387, (0.8951624, 0.4457402)
    s3 = PO.option_model(d, "A0").point(C, u, 0.0, 0.0)["loose"]["sigma_x_MPa"]
    d5 = PO.option_design(d, "A3")
    s5 = PO.option_model(d5, "A3").point(C, u, 0.0, 0.0)["loose"]["sigma_x_MPa"]
    assert s5 == pytest.approx(s3 * (3.0 / 5.0) ** 3, rel=1e-5)
