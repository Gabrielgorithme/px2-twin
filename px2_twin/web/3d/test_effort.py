"""TWIN-10: effort colours, the part panel and the complete force arrows (docs/handoffs/TWIN-10.md).

- The answer the viewer asks for (``effort: true``) carries ``effort.sample_rows``: every row's value at every sample,
  equal to ``px2_twin.effort.row_value`` on that sample's loads, and the governing row of each part is among them.
- effort.js holds the one colour function, the legend's stops and the no-model / no-value greys; the page computes no
  stress (no ``k`` or ``allowable`` arithmetic in effort.js).
- The in-page self-test ``?build=..&selftest=effort`` in headless Edge/Chrome, on ``p2_pick_strbal`` (AS-SIZE's loads,
  TWIN-8 Decisions 3) and on ``p2_pick``: displayed utilisation = payload effort at three samples, a no-row part in the
  no-model state, legend = colour function, panel rows = payload rows, every force family drawn at one scale with its
  toggle, the 154 gr stop peak (cam, AS-SIZE R0.25 post root 0.75 on p2_pick_strbal) and the EA 1200 dry fire over 1.
"""

from __future__ import annotations

import json
import re
import sys
from pathlib import Path

import pytest

REPO = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(REPO))
V3D = REPO / "px2_twin" / "web" / "3d"
sys.path.insert(0, str(V3D))
sys.path.insert(0, str(Path(__file__).resolve().parent / "checks"))
from browser_flags import gpu_flags  # noqa: E402
from headless_dump import dump_dom, wait_build  # noqa: E402  (browser and server shut down with their whole process trees, TWIN-11)

from test_shot import BROWSER  # noqa: E402  (same browsers as TWIN-9)


def run_effort_selftest(tmp_path: Path, base: str, build: str) -> dict:
    """TWIN-9's harness (test_shot.run_shot_selftest) for any build: wait for the build on the running app server
    ``base`` (the folder's one server, conftest.py ``twin_server``), headless dump."""
    wait_build(base, build)
    out = dump_dom(
        [BROWSER, "--headless=new", *gpu_flags(),
         "--disable-sync", "--disable-extensions", "--disable-features=msImplicitSignin",
         f"--user-data-dir={tmp_path / 'prof'}", "--window-size=1400,900", "--virtual-time-budget=180000",
         "--dump-dom", f"{base}/web/3d/index.html?build={build}&selftest=effort&shadows=0"],  # shadows=0: as SwiftShader, which draws none by itself
        tmp_path / "prof", timeout=500,
    )
    m = re.search(r'<pre id="selftest"[^>]*>(.*?)</pre>', out, re.S)
    assert m and m.group(1).strip(), "effort self-test did not run (viewer failed to load?)"
    return json.loads(m.group(1).replace("&quot;", '"').replace("&amp;", "&").replace("&lt;", "<").replace("&gt;", ">"))


def test_effort_js_computes_no_stress():
    src = (V3D / "effort.js").read_text(encoding="utf-8")
    # no row factor, exponent or allowable used in arithmetic: utilisation and stress are payload fields
    assert not re.search(r"\.k\b|\.n\b\s*[*/+-]|\*\*|Math\.pow", src)
    assert not re.search(r"\.stress\s*/|/\s*\(?\s*\w+\.allowable|/\s*Number\(\w+\.allowable", src)  # code, not the caption
    for name in ("EFFORT_STOPS", "OVER_LIMIT", "NO_MODEL", "NO_VALUE", "LEGEND_TICKS", "effortColour", "SCALING_NOTE"):
        assert f"export const {name}" in src or f"export function {name}" in src, name
    assert '"stress / allowable"' in src or "stress / allowable" in src


def test_viewer_asks_for_effort():
    src = (V3D / "cycle.js").read_text(encoding="utf-8")
    assert "...TWIN_REQUEST, effort: true }" in src


@pytest.fixture(scope="module")
def answer154():
    from fastapi.testclient import TestClient

    from px2_twin.api.server import app
    from px2_twin.twin.service import SERVICE

    SERVICE.warm("p2_pick_strbal")
    c = TestClient(app)
    r = c.post("/api/twin/timeline", json={"build": "p2_pick_strbal", "bolt_gr": 154, "ea_kN": 300, "n": 241,
                                           "include_shapes": True, "effort": True})
    assert r.status_code == 200, r.text[:300]
    return r.json()


def test_sample_rows_are_the_effort_rows_on_the_sample_loads(answer154):
    from px2_twin.effort import all_rows, row_value
    from px2_twin.twin.effort_timeline import placement, sample_loads

    eff = answer154["effort"]
    rows = {r["id"]: r for r in all_rows()}
    assert len(eff["sample_rows"]) == len(answer154["samples"])
    n = 0
    for s, sr, se in zip(answer154["samples"], eff["sample_rows"], eff["samples"]):
        vals = {k: v["value"] for k, v in sample_loads(s).items()}
        for rid, v in sr.items():
            assert s["phase"] in placement(rows[rid])[0], rid
            ref = row_value(rows[rid], vals)
            assert (v["u"], v["stress"], v["load_value"]) == (ref["u"], ref["stress"], ref["load_value"])
            n += 1
        for part, e in se.items():  # the colour (governing row) is one of the rows listed for the panel
            if e["u"] is not None:
                assert sr[e["row"]]["u"] == e["u"], (part, e["row"])
    assert n > 1000


AS_SIZE_TP_154 = 679.0  # N, the string at the 154 gr stop peak AS-SIZE sized with (docs/as_size/hand_checks.json)


def tp_154() -> float:
    """The same load in BAL-04's present record (N). The post root's stress is linear in it."""
    runs = json.loads((REPO / "docs/ballistics/after_shot_pick.json").read_text(encoding="utf-8"))["runs"]
    return next(r["peaks"]["Tp"] for r in runs if r["kind"] == "bal03" and r["gr"] == 154.0 and r.get("ea") is None)


def test_as_size_post_root_at_the_154_gr_stop_peak(answer154):
    """The figure the panel shows at the 154 gr stop peak is AS-SIZE's R0.25 post root at BAL-04's present load: at AS-SIZE's
    own 679.0 N it is u 0.822 (378 MPa / 460, the build's one 7075-T6 yield since ALLOWABLE-7075; 0.751 on 503)."""
    pk = answer154["effort"]["peaks"]["cams"]
    assert pk["at"]["kind"] == "point_result"
    pt = next(p for p in answer154["effort"]["points"] if p["sim"] == "shot_dynamics")
    r = next(x for x in pt["rows"] if x["id"] == "cam_post_root_r025")
    assert abs(r["load_value"] - tp_154()) <= 0.05
    scale = AS_SIZE_TP_154 / r["load_value"]
    assert round(r["u"] * scale, 2) == 0.82 and round(r["stress"] * scale) == 378


def _check(res: dict) -> None:
    assert res.get("error") is None, res.get("error")
    assert res["effort_on"] is True
    assert res["samples_ok"] is True, res["samples"]
    assert res["no_model_ok"] is True, res["no_model"]
    assert res["legend_ok"] is True, res["legend"]
    assert res["panel_ok"] is True, res["panel"]
    assert res["forces_ok"] is True, res["forces"]
    assert res["stop154_ok"] is True, res["stop154"]
    assert res["dry1200_ok"] is True, res["dry1200"]
    assert res["ui_validated_claims"] == 0 and res["console_errors"] == []
    assert res["pass"] is True


@pytest.mark.skipif(BROWSER is None, reason="no Edge/Chrome for the headless self-test")
def test_effort_selftest_p2_pick_strbal(tmp_path, twin_server):
    res = run_effort_selftest(tmp_path, twin_server, "p2_pick_strbal")
    _check(res)
    # acceptance: at the 154 gr stop peak the cam shows AS-SIZE's post-root utilisation, 378 MPa / 460 at 679.0 N since
    # ALLOWABLE-7075 (0.75 was on 503), at BAL-04's present load, as test_as_size_post_root_at_the_154_gr_stop_peak
    assert res["stop154"]["r025_text"] == f"{378 / 460 * tp_154() / AS_SIZE_TP_154:.2f}"
    assert res["dry1200"]["peak"]["u"] > 1


@pytest.mark.skipif(BROWSER is None, reason="no Edge/Chrome for the headless self-test")
def test_effort_selftest_p2_pick(tmp_path, twin_server):
    res = run_effort_selftest(tmp_path, twin_server, "p2_pick")
    _check(res)
    assert res["dry1200"]["peak"]["u"] > 1
