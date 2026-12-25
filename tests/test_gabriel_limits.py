"""CORE-20: Gabriel's limits of 2026-12-01 in the preset asbuilt_2026_12_01_gabriel_limits."""

from __future__ import annotations

import json
import math
import sys
from pathlib import Path

import pytest

from px2_twin.core.cad_import import load_snapshot
from px2_twin.core.engine import TwinEngine, load_preset

ROOT = Path(__file__).resolve().parents[1]
NAME, BASE = "asbuilt_2026_12_01_gabriel_limits", "asbuilt_2026_12_01"
SRC = "ops/requests/done/gabriel-answers-2026-12-01.md"


@pytest.fixture(scope="module")
def runs():
    eng, cad = TwinEngine(), load_snapshot()
    return {n: eng.run(load_preset(n), cad=cad, targets=["carriage_statics"]) for n in (NAME, BASE)}


def _row(res, cid):
    (r,) = [c for c in res.checks if c.id == cid]
    return r


def test_values_sources_provenance():
    lim = load_preset(NAME).limits
    assert lim.limb_strain_target.value == 0.77 and lim.limb_strain_target.unit == "%"
    assert lim.hand_force_target.value == 120.0 and lim.hand_force_target.unit == "N"
    assert lim.lever_rear_stop_cap.value == 140.0
    assert load_preset(NAME).lever.max_cad_angle_deg == 140.0
    for t in (lim.limb_strain_target, lim.hand_force_target, lim.lever_rear_stop_cap):
        assert t.provenance == "assumed" and SRC in t.source


def test_only_the_named_values_differ_from_the_base():
    a, b = load_preset(BASE).model_dump(), load_preset(NAME).model_dump()

    def flat(d, p=""):
        o = {}
        for k, v in d.items():
            o.update(flat(v, f"{p}{k}.")) if isinstance(v, dict) else o.__setitem__(p + k, v)
        return o

    fa, fb = flat(a), flat(b)
    changed = {k for k in fa if fa[k] != fb[k]}
    allowed = {"name", "description", "lever.max_cad_angle_deg"} | {
        f"limits.{t}.{f}" for t in ("limb_strain_target", "hand_force_target", "lever_rear_stop_cap")
        for f in ("value", "source", "note", "provenance")}
    assert changed <= allowed, changed - allowed
    # Fail limits and the grip point are the base's.
    assert b["limits"]["hand_force_limit_N"] == 150.0
    assert (b["limits"]["limb_strain_warn_pct"], b["limits"]["limb_strain_fail_pct"]) == (1.2, 1.5)
    assert b["lever"]["grip_radius_mm"] == 216.77 and b["lever"]["usable_angle_deg"] == a["lever"]["usable_angle_deg"]


def test_preset_file_is_what_the_generator_writes():
    sys.path.insert(0, str(ROOT / "docs" / "core"))
    from make_gabriel_limits_preset import build

    on_disk = json.loads((ROOT / "data" / "presets" / f"{NAME}.json").read_text(encoding="utf-8"))
    assert on_disk == build()


def test_rows_under_gabriels_limits(runs):
    r, b = runs[NAME], runs[BASE]
    hf = _row(r, "hand_force_target")
    # TWIN-HONEST: judged with the string on the hooks (was 114.04 N on the nut seat, PASS): this 12-01 preset is over
    # its target by that rule; today's build is under it (px2_twin/web/3d/test_twin_honest.py)
    assert hf.limit == 120.0 and math.isclose(hf.value, 127.07, abs_tol=0.01) and hf.status == "WARN"
    assert _row(b, "hand_force_target").status == "WARN"
    st = _row(r, "limb_strain_target")
    assert st.limit == 0.77 and st.status == "WARN"
    ra = _row(r, "lever_rear_stop_angle")
    assert ra.limit == 140.0 and math.isclose(ra.value, 139.69, abs_tol=0.01) and ra.status == "PASS"
    # TWIN-REVIEW-FIX: the clash is closed in the CAD (CAD-GAB3, 12-11); the 11-29 measurement stays named as history
    assert "No WARN band" in ra.note and "CAD-GAB3" in ra.note and "39 mm3" in ra.note and "OPEN INTERFERENCE" not in ra.note
    assert "135 deg max in CAD" not in ra.note  # the old wording would describe a band that is not there
    # Fail rows: same limits, same status as the base.
    for cid in ("carriage_hand_force", "draw_strain"):
        assert (_row(r, cid).limit, _row(r, cid).status) == (_row(b, cid).limit, _row(b, cid).status)


def test_frozen_presets_keep_the_defaults():
    for name in ("frozen_2026_11_29", "frozen_cad_nut_z16", "cad_baseline"):
        d = load_preset(name)
        assert d.lever.max_cad_angle_deg == 135.0
        assert d.limits.hand_force_target.value == 100.0 and d.limits.limb_strain_target.value == 1.0
