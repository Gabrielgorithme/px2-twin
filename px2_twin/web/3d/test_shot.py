"""TWIN-9: shot mode of the 3D viewer (docs/handoffs/TWIN-9.md).

- The twin answer for p2_pick has every field the HUD (hud.js HUD_ROWS) and the shot controller (shot.js) read,
  for a bolt and for the dry fire; GET /api/twin/run_info gives the checks and the bolt design the page draws.
- The display-only unit conversions of hud.js are the ones listed in the handoff.
- The in-page self-test ``?build=p2_pick&selftest=shot`` in headless Edge/Chrome: slider to 300 gr = one API call and
  the HUD speed equals the answer's v_bolt_mps; readouts() equals the payload at three launch samples; the two
  clocks; the bolt; event marks; dry fire hides the bolt. Skipped when no browser is installed.
"""

from __future__ import annotations

import json
import re
import sys
import time
import urllib.error
import urllib.request
from pathlib import Path

import pytest

REPO = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(REPO))
V3D = REPO / "px2_twin" / "web" / "3d"
sys.path.insert(0, str(Path(__file__).resolve().parent / "checks"))
from browser_flags import gpu_flags  # noqa: E402
from headless_dump import dump_dom  # noqa: E402  (browser and server shut down with their whole process trees, TWIN-11)
HANDOFF = REPO / "docs" / "handoffs" / "TWIN-9.md"


def _hud_fields() -> list[tuple[str, str]]:
    """(from, name) of every field HUD_ROWS reads, plus the time fields of the peaks."""
    src = (V3D / "hud.js").read_text(encoding="utf-8")
    block = re.search(r"export const HUD_ROWS = \[(.*?)\n\];", src, re.S).group(1)
    out = re.findall(r'from: "(\w+)", name: "(\w+)"', block)
    out += [("point", t) for t in re.findall(r'\bt: "(\w+)"', block)]
    assert len(out) > 15
    return out


@pytest.fixture(scope="module")
def answers():
    from fastapi.testclient import TestClient

    from px2_twin.api.server import app
    from px2_twin.twin.service import SERVICE

    SERVICE.warm("p2_pick")
    c = TestClient(app)
    req = {"build": "p2_pick", "n": 241, "include_shapes": True}  # the viewer's request (cycle.js TWIN_REQUEST)
    out = {}
    for k, body in (("bolt", {"bolt_gr": 250, "ea_kN": 300}), ("dry", {"dry_fire": True, "ea_kN": 300})):
        r = c.post("/api/twin/timeline", json={**req, **body})
        assert r.status_code == 200, r.text[:300]
        out[k] = r.json()
    r = c.get("/api/twin/run_info", params={"build": "p2_pick"})
    assert r.status_code == 200, r.text[:300]
    out["info"] = r.json()
    return out


def test_viewer_request_matches_the_v1_reader():
    src = (V3D / "cycle.js").read_text(encoding="utf-8")
    assert "export const TWIN_REQUEST = { n: V1_READS.request.n, include_shapes: V1_READS.request.include_shapes }" in src


def test_answer_has_every_field_the_hud_reads(answers):
    for mode in ("bolt", "dry"):
        p = answers[mode]
        pr = next(x for x in p["point_results"] if x["sim"] == "shot_dynamics")
        for frm, name in _hud_fields():
            if mode == "dry" and name == "v_bolt_mps" and frm == "scalar":
                continue  # hud.js HUD_ROWS bolt_speed.dry: no "now" speed in a dry fire (handoff, Decisions)
            if frm == "scalar":
                vals = [s["scalars"][name] for s in p["samples"] if name in s["scalars"]]
                assert any(isinstance(v["value"], (int, float)) for v in vals), f"{mode}: no sample scalar {name}"
                for v in vals:
                    assert v["provenance"] in ("assumed", "simulated", "measured") and v["unit"] is not None
            elif frm == "force":
                assert any(f["id"] == name and isinstance(f["value_N"], (int, float)) for s in p["samples"] for f in s["forces"]), name
            elif frm == "point":
                v = pr["values"][name]
                assert isinstance(v["value"], (int, float)) and v["provenance"] == "simulated" and v["unit"], name
            elif frm == "best":  # TWIN-HONEST: the best estimate and its range, for a bolt only
                b = p["shot"].get("best_estimate")
                assert (b is None) == (mode == "dry")
                if b:
                    assert b[f"{name}_low"] < b[name] < b[f"{name}_high"] and b["provenance"] == "assumed", name
                    assert b[name] < p["shot"]["row"][name], name
            else:
                assert isinstance(p["shot"]["row"][name], (int, float)), name
        # shot.js: mode, bolt, EA, the shot's provenance word, events, the timed shot samples, bolt pose
        s = p["shot"]
        assert s["mode"] == ("dry_fire" if mode == "dry" else "bolt") and s["ea_kN"] == 300.0
        assert s["provenance"].split(":")[0] == "simulated"
        assert isinstance(s["row"]["t_first_taut_ms"], (int, float))
        msgs = [e["msg"] for e in p["events"]]
        assert any("held by nut" in m for m in msgs) and any("held by free" in m for m in msgs)
        assert any(e["phase"] == "catch" for e in p["events"])
        assert any(e["phase"] == "launch" and e["source"] == "shot_dynamics" for e in p["events"])
        timed = [x for x in p["samples"] if x["phase"] in ("launch", "after_shot") and "time_s" in x["scalars"]]
        assert len(timed) >= 10 and all(a["scalars"]["time_s"]["value"] < b["scalars"]["time_s"]["value"] for a, b in zip(timed, timed[1:]))
        launch = [x for x in p["samples"] if x["phase"] == "launch"]
        if mode == "bolt":
            assert all("bolt" in x["poses"] for x in launch)
        else:
            assert all("bolt" not in x["poses"] and any(m["item"] == "bolt" for m in x["missing"]) for x in launch)


def test_run_info_gives_the_checks_and_the_bolt_design(answers):
    from px2_twin.twin.build import run_build

    info = answers["info"]
    res = run_build("p2_pick")
    assert info["checks"] == [c.model_dump(mode="json") for c in res.checks] and len(info["checks"]) > 0
    assert {c["status"] for c in info["checks"]} <= {"PASS", "WARN", "FAIL"}
    b = info["bolt"]
    assert [r["id"] for r in b["rows"]] == ["B154", "B250", "B400"]
    assert [r["target_gr"] for r in b["rows"]] == [154.0, 250.0, 400.0]
    for r in b["rows"]:
        assert r["length_mm"] > 150 and r["material"]
    assert b["shaft"]["od_mm"] > 0 and b["point"]["length_mm"] > 0
    for k in ("length_mm", "thickness_mm", "height_mm", "plan_end_radius_mm"):
        assert b["tang"][k] > 0
    assert b["design_file"] == "px2_twin/sims/bolt/bolts_v1.json"
    assert info["preset_name"] == "build:p2_pick" and info["design_limb_width_mm"] == res.design.limbs_strings.limb_width_mm


def test_display_conversions_are_the_listed_ones():
    """hud.js DISPLAY and the slow-motion clock's s -> ms are the only conversions; each is in the handoff."""
    src = (V3D / "hud.js").read_text(encoding="utf-8")
    block = re.search(r"export const DISPLAY = \{(.*?)\n\};", src, re.S).group(1)
    conv = re.findall(r"(\w+): \{ from: \"([^\"]+)\", to: \"([^\"]+)\", factor: (\d+) \}", block)
    assert {c[0] for c in conv} == {"s_to_ms", "fraction_to_pct"}
    text = HANDOFF.read_text(encoding="utf-8")
    for name, *_ in conv:
        assert name in text, f"{name} not listed in the handoff"
    assert "renderClock" in text and "1e3" in (V3D / "shot.js").read_text(encoding="utf-8")


# ------------------------------------------------------------------ in-browser self-test
BROWSERS = [
    r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe",
    r"C:\Program Files\Microsoft\Edge\Application\msedge.exe",
    r"C:\Program Files\Google\Chrome\Application\chrome.exe",
]
BROWSER = next((b for b in BROWSERS if Path(b).exists()), None)


def _wait_twin_ready(base: str, timeout: float = 600.0) -> None:
    """The server warms p2_pick in the background; the page is opened once the twin answers 200."""
    t0 = time.time()
    while True:
        try:
            with urllib.request.urlopen(f"{base}/api/twin/run_info?build=p2_pick", timeout=30) as r:
                if r.status == 200:
                    return
        except (urllib.error.URLError, ConnectionError, TimeoutError):
            pass
        if time.time() - t0 > timeout:
            raise TimeoutError("p2_pick did not warm")
        time.sleep(2.0)


def run_shot_selftest(tmp_path: Path, base: str, query: str = "build=p2_pick&selftest=shot") -> dict:
    """``base``: a running app server (the folder's one server, conftest.py ``twin_server``)."""
    _wait_twin_ready(base)
    out = dump_dom(
        [BROWSER, "--headless=new", *gpu_flags(),
         "--disable-sync", "--disable-extensions", "--disable-features=msImplicitSignin",
         f"--user-data-dir={tmp_path / 'prof'}", "--window-size=1400,900", "--virtual-time-budget=120000",
         "--dump-dom", f"{base}/web/3d/index.html?{query}&shadows=0"],  # shadows=0: as SwiftShader, which draws none by itself
        tmp_path / "prof", timeout=400,
    )
    m = re.search(r'<pre id="selftest"[^>]*>(.*?)</pre>', out, re.S)
    assert m and m.group(1).strip(), "shot self-test did not run (viewer failed to load?)"
    return json.loads(m.group(1).replace("&quot;", '"').replace("&amp;", "&").replace("&lt;", "<").replace("&gt;", ">"))


@pytest.mark.skipif(BROWSER is None, reason="no Edge/Chrome for the headless self-test")
def test_shot_selftest_in_headless_browser(tmp_path, twin_server):
    res = run_shot_selftest(tmp_path, twin_server)
    assert res.get("error") is None, res.get("error")
    # slider to 300 gr: one API call on release, none while moving; HUD speed = the answer's v_bolt_mps
    sl = res["slider"]
    assert sl["posts_on_input"] == 0 and sl["posts"] == 1 and sl["api_calls"] == 1 and sl["computing_shown"] is True
    assert sl["hud_exit_speed"] == sl["api_v_bolt_mps"] and sl["answer_bolt_gr"] == 300
    # readouts() equals the payload at three launch samples (every scalar, force and HUD field)
    assert len(res["readouts"]) == 3 and all(not r["bad"] for r in res["readouts"]), res["readouts"]
    assert res["bolt_ok"] is True, res["bolt"]
    assert res["play_ok"] is True, res["play"]
    assert res["events_ok"] is True, res["events"]
    assert res["ea_ok"] is True and res["checks_ok"] is True, (res["ea"], res["checks"])
    assert res["dry_ok"] is True, res["dry"]
    assert res["ui_validated_claims"] == 0 and res["console_errors"] == []
    assert res["pass"] is True, res
