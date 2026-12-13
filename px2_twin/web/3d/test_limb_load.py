"""TWIN-GAB5: the limb colours follow the sample's own limb strain (limb_load.js). The keys in limb_load.js are the
solved states' bending strain at the clamp, read from the solvers' own result files: a stale key fails here."""
from __future__ import annotations

import json
import re
from pathlib import Path

import pytest

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[2]


def _keys(name: str) -> dict[str, float]:
    js = (HERE / "limb_load.js").read_text(encoding="utf-8")
    body = re.search(rf"export const {name} = \{{(.*?)\}};", js, re.S).group(1)
    return {k: float(v) for k, v in re.findall(r"(\w+): ([0-9.eE+-]+)", body)}


def test_fe_limb_keys_are_the_beam_results():
    st = json.loads((REPO / "docs/fe/limb/fe_limb_results.json").read_text(encoding="utf-8"))["states"]
    src = {"brace_E35": "brace", "latched_E35": "latched", "latched_E40": "latched_E40", "shot_peak_154gr_E35": "shot_peak_154gr"}
    k = _keys("FE_LIMB_KEY_PCT")
    assert set(k) == set(src)
    for case, state in src.items():
        assert st[state]["peak_s_mm"] == 0.0  # the key is the clamp value, like the twin's scalar
        assert k[case] == pytest.approx(st[state]["peak_bending_pct"], rel=1e-12), case


def test_limb_root_keys_are_the_clamp_bending_strain():
    st = json.loads((REPO / "docs/fe/limb_root/loads.json").read_text(encoding="utf-8"))["states"]
    k = _keys("LIMB_ROOT_KEY_PCT")
    assert set(k) == set(st)
    for name, rec in st.items():
        c = rec["clamp"]
        assert k[name] == pytest.approx((abs(c["top_pct"]) + abs(c["bot_pct"])) / 2, rel=1e-12), name


def test_brace_and_full_keys_agree_between_models():
    # the two solvers' brace keys are the same state (0.2 %); full draw differs by the build (p2_pick vs p2_sized)
    a, b = _keys("FE_LIMB_KEY_PCT"), _keys("LIMB_ROOT_KEY_PCT")
    assert a["brace_E35"] == pytest.approx(b["brace"], rel=1e-3)
    assert a["latched_E35"] == pytest.approx(b["full"], rel=0.03)
