"""HANDLE-KEY-STATE: a handle solve whose contact settled in a wrong state never reaches the results (the lip's u 6.3 of 2027-01-01)."""
import importlib.util
from pathlib import Path

import numpy as np
import pytest

ROOT = Path(__file__).resolve().parents[1]
_s = importlib.util.spec_from_file_location("guard", ROOT / "docs/fe/handle_key_state/guard.py")
G = importlib.util.module_from_spec(_s)
_s.loader.exec_module(G)


def solve(tip, sink, lip_x):
    """three small bodies (grip half, key, lip): the key turned by tip degrees, one lip node pressed at lip_x"""
    one = np.array([[0, 0, 0], [3, 0, 0], [0, 3, 0], [0, 0, 3.0]])
    X = np.concatenate([one + [-300, 6, -30], one + [-302, 0, -30], one + [lip_x, 0, -31]])
    T, B = np.arange(12).reshape(3, 4), np.array([G.HALF, G.KEY, G.LIP])
    U = np.zeros((12, 3))
    r = X[4:8] - X[4:8].mean(0)
    a = np.radians(tip)
    U[4:8] = np.c_[a * r[:, 2], 0 * r[:, 1], -a * r[:, 0]]
    copen = np.full(12, np.nan)
    copen[8], copen[4] = -sink, -sink / 2
    return X, T, B, U, copen, np.where(np.isfinite(copen), -copen * 2e5, np.nan)


def test_good_state_passes():
    o = G.check(*solve(1.2, 0.003, -303.97))
    assert o["wrong_state"] == [] and o["key_tips_deg"] == pytest.approx(1.2, abs=0.01)


@pytest.mark.parametrize("tip, sink, x, why", [(1.2, 0.049, -303.97, "sinks"), (-1.0, 0.003, -303.97, "wrong way"), (1.2, 0.003, -303.5, "front edge")])
def test_each_sign_of_the_wrong_state_refuses(tip, sink, x, why):
    got = G.check(*solve(tip, sink, x))["wrong_state"]
    assert len(got) == 1 and why in got[0]


def test_folded_is_judged_on_sinking_only():
    assert G.check(*solve(-1.0, 0.003, -303.5), how="folded")["wrong_state"] == []
    assert G.check(*solve(-1.0, 0.02, -303.5), how="folded")["wrong_state"]


def test_the_handles_script_asks_the_guard_before_it_writes():
    src = (ROOT / "docs/fe/handle_key_seat/seat.py").read_text(encoding="utf-8").split("def main():")[1]
    assert 0 < src.index("GUARD.check(") < src.index("f.write_text(")
