"""TWINCODE-2: while the hooks and the nut share the string, the nut's stress picture follows the nut's share.

The timeline's return from the rear stop put 138 to 355 N on the nut (its own arrow) and said "latch unloaded: the string
is off the nut" of the nut's and plates' stress, because its rule read the string holder ("carriage") only. The rule lives
twice, on the server (px2_twin/twin/fe_fields.py) and in Play (toy/fe_live.js): both are held here, on the same cases.
"""

from __future__ import annotations

import json
import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parent))
from test_toy_2d import BROWSER, GPU, QUIET_FLAGS, Headless  # noqa: E402

from px2_twin.twin import fe_fields as F  # noqa: E402

NUT = {"part": "NutV2", "scales_linearly": False, "governing_peak": {"twin_u": 0.6},
       "scaling": {"mode": "none", "channel": "nut_string_N", "ref_load_N": 600.0, "valid_u_max": 1.0}}
PLATE = {"part": "p", "scales_linearly": True, "governing_peak": {"twin_u": 0.4},
         "scaling": {"mode": "linear", "channel": "nut_string_N", "ref_load_N": 517.0, "valid_u_max": 1.0}}
MOVING = {"loads": [{"id": "nut_pin", "force": {"scalar": "nut_string_N", "sign": "positive", "scale": 1.5}, "path": {"station0": 40, "n": 1}}]}
CASES = [("carriage", 300.0, True), ("carriage", 0.0, False), ("carriage", None, False), ("nut", 300.0, True), ("free", 300.0, False)]


def _said(e: dict) -> tuple:
    return e["status"], e["live_load_N"], round(e["u_peak_live"], 4)


def test_nut_stress_follows_its_share_server():
    for holder, n, on in CASES:
        loads = {} if n is None else {"nut_string_N": {"value": n}}
        s = {"string_holder": holder}
        for m, ref, u in ((NUT, 600.0, 0.6), (PLATE, 517.0, 0.4)):
            st, live, got = _said(F.evaluate_field_scale(m, loads, sample=s))
            assert (st != "unloaded") is on and (live, got) == ((n, round(u * n / ref, 4)) if on else (0.0, 0.0)), (holder, n, m["part"])
        assert F._moving_pins_for_sample(MOVING, s, loads) == ([(40.0, 450.0)] if on else []), (holder, n)


@pytest.mark.skipif(BROWSER is None, reason="no Edge/Chrome for the headless check")
def test_nut_stress_follows_its_share_page(twin_server):
    """Play's port of the rule gives the server's answers."""
    hb = Headless(BROWSER, 800, 600, GPU, QUIET_FLAGS, tag="px2tc2c_")
    try:
        c = hb.page()
        c.call("Page.enable")
        c.call("Runtime.enable")
        c.goto(f"{twin_server}/web/3d/toy/toy.css")
        c.wait("document.readyState === 'complete'", 60)
        got = c.js("""(async () => { const L = await import('/web/3d/toy/fe_live.js'); const [nut, plate, mv, cases] = %s;
          return cases.map(([h, n]) => { const l = n === null ? {} : { nut_string_N: { value: n } }, s = { string_holder: h };
            return [L.evaluateLinear(nut, l, s), L.evaluateLinear(plate, l, s), L.movingPins(mv, s, l)]; }); })()""" % json.dumps([NUT, PLATE, MOVING, CASES]))
    finally:
        hb.close()
    for (holder, n, _on), (a, b, pins) in zip(CASES, got):
        loads = {} if n is None else {"nut_string_N": {"value": n}}
        s = {"string_holder": holder}
        for m, e in ((NUT, a), (PLATE, b)):
            assert _said(e) == _said(F.evaluate_field_scale(m, loads, sample=s)), (holder, n, m["part"])
        assert [tuple(p) for p in pins] == F._moving_pins_for_sample(MOVING, s, loads), (holder, n)
