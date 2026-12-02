"""TRIG-CHK1: the optional sear-trigger friction (LatchSpec.mu_st). None keeps every earlier result; a value acts at
the sear-trigger contact only (DESIGN_LOCK 3: oil allowed there, rejected on the nut-sear contact)."""
from __future__ import annotations

import json
import sys
from pathlib import Path
from types import SimpleNamespace

ROOT = next(p for p in Path(__file__).resolve().parents if (p / "pyproject.toml").exists())


def test_mu_st_helper_defaults_to_mu():
    from px2_twin.sims.latch_contact.sim import _mu_st
    assert _mu_st(0.3, SimpleNamespace(mu_st=None)) == 0.3
    assert _mu_st(0.3, SimpleNamespace(mu_st=0.05)) == 0.05
    assert _mu_st(0.15, None) == 0.15


def test_mu_st_none_is_the_trig03_result_and_oil_lowers_the_pull():
    sys.path.insert(0, str(ROOT / "docs" / "trigger_v3"))
    import nut_pivot_cases as C
    spec = json.loads((ROOT / "docs/trigger_v3/trigger_v3_trig03_final_spec.json").read_text())
    piv = tuple(spec["pivots_B"]["nut"])
    out = {}
    for mu_st in (None, 0.05):
        d = C.design_for("chk1", 0.15, spec=spec, nut_pivot=piv)
        d.latch.mu_st = mu_st
        r, _ = C.run_design(d, 517.0)
        out[mu_st] = r.sims["latch_contact"]
    lc = out[None] if isinstance(out[None], dict) else out[None].model_dump()
    lo = out[0.05] if isinstance(out[0.05], dict) else out[0.05].model_dump()
    assert abs(lc["peak_trigger_pull_N"] - 36.33) < 0.02          # TRIG-03 handoff 2.5, 517 N mu 0.15
    assert lo["peak_trigger_pull_N"] < lc["peak_trigger_pull_N"] - 5.0
    assert lo["captured"] and lo["released"]
