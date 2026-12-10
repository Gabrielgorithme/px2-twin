"""TWIN-MEAS: the measured inputs the twin shows (px2_twin/twin/measured.py, data/twin/measured_inputs.json) and the
labels behind them (DESIGN_LOCK 2, Gabriel 12-09). Labels only: no value changes."""

from __future__ import annotations

import json
from pathlib import Path

import pytest

from px2_twin.core.engine import load_preset
from px2_twin.twin.build import load_definition
from px2_twin.twin.measured import measured_inputs

REPO = Path(__file__).resolve().parents[1]


def test_p2_pick_shows_three_measured_inputs_with_sources():
    defn = load_definition("p2_pick")
    m = measured_inputs(load_preset(defn["preset"]["value"]), defn)
    assert m["count"] == 3
    assert m["names"] == ["limb E", "first damage", "string datasheet"]
    for it in m["items"]:
        assert it["provenance"] == "measured" and it["source"] and it["in_force"]
    assert m["items"][0]["source"].startswith("docs/tests/limb_bending_2026-12-09.md")
    assert (REPO / "docs" / "tests" / "limb_bending_2026-12-09.md").exists()


def test_an_assumed_E_is_not_counted():
    defn = load_definition("p2_pick")
    d = load_preset(defn["preset"]["value"])
    d.limbs_strings.E_provenance = "assumed"
    m = measured_inputs(d, defn)
    assert m["names"] == ["string datasheet"] and set(m["not_in_force"]) == {"limb_E", "first_damage"}


@pytest.mark.parametrize("name", ["str03_pick_camD_30x5", "str03_fallback_camD_25x5"])
def test_build_presets_label_E_measured_without_changing_it(name):
    d = load_preset(name)
    assert d.limbs_strings.E_GPa == 35.0 and d.limbs_strings.E_provenance == "measured"


def test_string_datasheet_values_are_measured_and_typical_ones_assumed():
    mat = json.loads((REPO / "data" / "string_spec.json").read_text(encoding="utf-8"))["materials"]
    prov = mat["string"]["provenance"]
    assert set(prov["measured"]) == {"fibre", "ft_per_lb_waxed", "g_per_m_per_strand"}
    assert "strand_EA_kN" in prov["assumed"] and "strand_break_N" in prov["assumed"]
    assert all(v["provenance"].startswith("measured") for v in mat["servings"].values())
    assert mat["string"]["ft_per_lb_waxed"] == 6700 and mat["string"]["g_per_m_per_strand"] == 0.2221
