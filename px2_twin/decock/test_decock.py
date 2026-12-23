"""PLAY-DECOCK: the letting-down tables (part=decock) against independent checks."""

from __future__ import annotations

import math

import numpy as np
import pytest

from px2_twin.decock import decock as D
from px2_twin.twin import toy_pack as TP


@pytest.fixture(scope="module")
def tr():
    t = D.trace("p2_sized")
    ks = D.sweep(t)
    D._trigger_rates(t, ks)
    return t, ks


def test_pack_is_servable_and_starts_and_ends_as_the_latch_does(tr):
    p = D.build(tr[0], "p2_sized")
    assert TP.refusals(p) == []
    m, c = p["manifest"], {k: np.array(v["values"]) for k, v in p["tables"]["decock"]["columns"].items()}
    assert c["nut_deg"][-1] > 25 and c["sear_deg"][-1] < -25  # opened to the end
    assert (np.diff(c["nut_deg"]) >= -1e-9).all() and (c["F_nut_N"] >= 0).all()
    assert c["F_nut_N"].max() < m["F_string_N"]  # nut and hooks share the string: the nut never needs all of it
    assert c["W_nut_J"][-1] == pytest.approx(m["work_on_nut_J"]) and m["work_on_nut_J"] < 0.01 * m["stored_J"]


def test_without_friction_the_string_only_winds_the_sear_spring(tr):
    """Virtual work: at mu 0 the string's work on the nut (contact levers, string arm, latch_contact's travel) equals the
    energy put into the sear spring (its torque curve over the sear's own angle), two routes that share no lever."""
    t, ks = tr
    x, f = D.curves(t, ks, 0.0, 0.0)
    w = np.trapezoid(f, x)
    s = np.radians([-k["sear"] for k in ks])
    e = np.trapezoid([D.sear_torque(t, k["sear"]) for k in ks], s)
    assert w == pytest.approx(e, rel=0.05), (w, e)


def test_hang_limit(tr):
    t, ks = tr
    h = D.hang_limit(t, ks, None)
    peak = lambda mu: max(D.nut_force(t, k, mu, mu) for k in ks)  # noqa: E731
    assert peak(h["mu"] - 0.001) <= t["F_string_N"] < peak(h["mu"] + 0.001)
    assert [peak(m) for m in (0.05, 0.10, 0.15, 0.20)] == sorted(peak(m) for m in (0.05, 0.10, 0.15, 0.20))
    # the lock without any spring (docs/sear_cad/release_lock): push angle = atan(mu) + the pivot's share; the springs only
    # lower the limit, by little
    k = min(ks, key=lambda q: q["push_deg"])
    R = math.hypot(*k["rs"])
    free = next(m for m in np.arange(0.0, 1.0, 1e-4) if math.degrees(math.atan(m) + math.asin(m * D.R_PIVOT_MM * math.hypot(1, m) / R / math.hypot(1, m))) >= k["push_deg"])
    assert 0.8 * free < h["mu"] < free, (h["mu"], free)
