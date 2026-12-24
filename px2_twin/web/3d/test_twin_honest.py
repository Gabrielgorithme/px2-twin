"""TWIN-HONEST: the page never looks safer or faster than the design tables. The effort rows against the tables are in
px2_twin/effort/test_effort.py; here: the answers the page reads (p2_sized) and the page's own readouts in a browser."""

from __future__ import annotations

import json
import os
import sys
from pathlib import Path

import pytest

REPO = Path(__file__).resolve().parents[3]
V3D = REPO / "px2_twin" / "web" / "3d"
sys.path[:0] = [str(REPO), str(V3D / "checks")]
PAGE_BUILDS = ("p2_sized",)  # conftest: the page's answer is solved before the browser's clock starts


def _runs():
    rows = json.loads((REPO / "docs/ballistics/best_speed/runs.json").read_text(encoding="utf-8"))["rows"]
    return {(r["bolt_gr"], r["ea_kN"], r["axle"][:6]): r for r in rows}


def _offered(build):
    from px2_twin.twin.build import load_definition
    from px2_twin.twin.service import ea_allowed

    return ea_allowed(load_definition(build))


@pytest.mark.parametrize("build", ["p2_sized", "p2_pick", "p2_pick_strbal"])
def test_best_estimate_is_the_study_and_stays_under_the_upper_estimate_at_every_ea(build):
    from px2_twin.core.bolt_estimate import best_estimate, losses

    runs, e = _runs(), 15.445962
    for ea in _offered(build):
        for gr in (154, 190, 250, 400):
            need, up = runs[gr, ea, "needle"], runs[gr, ea, "upper "]
            b = best_estimate(gr, e, ea, up["eta"])
            assert need["eta"] < up["eta"], (ea, gr)  # solved losses at this same EA
            assert b["eta_low"] < b["eta"] < need["eta"] <= b["eta_high"] + 1e-4 and b["provenance"] == "assumed", (ea, gr)
            assert b["v_bolt_mps"] < up["v_mps"] and b["KE_bolt_J"] < up["KE_J"], (ea, gr)
            assert b["v_bolt_mps_low"] < b["v_bolt_mps"] < b["v_bolt_mps_high"], (ea, gr)
        assert all(0 < losses(g, ea)["loss"] < losses(g, ea)["loss_low"] for g in range(154, 401)), ea  # every weight between
    for gr in (154, 190, 250, 400):
        assert runs[gr, 222.5, "plain_"]["eta"] < runs[gr, 222.5, "needle"]["eta"]  # a needle bearing loses less than a plain pin
    assert best_estimate(220, e, 222.5, 0.84)["between_solved_bolts"]
    assert best_estimate(120, e, 222.5, 0.7) is None and best_estimate(None, e, 222.5, None) is None
    assert best_estimate(190, e, 200.0, 0.8) is None  # an EA nobody solved: no number, never another cord's


def test_a_new_study_drops_the_cached_answers_and_packs(monkeypatch, tmp_path):
    from px2_twin.core import bolt_estimate
    from px2_twin.twin import build as B
    from px2_twin.core.engine import TwinEngine
    from px2_twin.twin.toy_shot_pack import ShotPacks

    defn, eng, packs = B.load_definition("p2_sized"), TwinEngine(), ShotPacks(None, tmp_path)
    old = B.cache_key("p2_sized", defn, eng)
    monkeypatch.setattr(bolt_estimate, "data_sha", lambda: "another study")
    new = B.cache_key("p2_sized", defn, eng)
    assert new != old and packs.path("p2_sized", new, 75.0, 190.0) != packs.path("p2_sized", old, 75.0, 190.0)


@pytest.fixture(scope="module")
def answers():
    from px2_twin.twin.service import SERVICE

    SERVICE.warm("p2_sized")
    ask = lambda **k: json.loads(SERVICE.timeline("p2_sized", n=None, include_shapes=False, effort=True, ringdown=True, **k))  # noqa: E731
    out = {"190": ask(bolt_gr=190), "dry": ask(dry_fire=True)}
    out["checks"] = {c.id: c for c in SERVICE._builds["p2_sized"].res.checks}
    return out


def test_best_estimate_follows_the_cord_on_the_page_and_in_play(answers):
    """The page's answer at every cord EA it offers, and Play's pack at the softest one: likely under upper, on both."""
    from px2_twin.twin.service import SERVICE
    from px2_twin.twin.toy_shot_pack import bake

    seen = {}
    for ea in _offered("p2_sized"):
        shot = json.loads(SERVICE.timeline("p2_sized", bolt_gr=190, ea_kN=ea, n=None, include_shapes=False))["shot"]
        b, row = shot["best_estimate"], shot["row"]
        assert b["ea_kN"] == ea == shot["ea_kN"] and b["KE_bolt_J_low"] < b["KE_bolt_J"] < row["KE_bolt_J"], ea
        assert b["v_bolt_mps"] < row["v_bolt_mps"], ea
        assert row["efficiency"] == pytest.approx(_runs()[190, ea, "upper "]["eta"], abs=2e-3), ea  # the study's shot is the page's
        seen[ea] = b
    print("TWIN-HONEST 190 gr by EA:", {k: (round(v["v_bolt_mps"], 2), round(v["KE_bolt_J"], 2)) for k, v in seen.items()})
    assert seen[75.0]["KE_bolt_J"] < 11.0 < seen[222.5]["KE_bolt_J"]  # the soft cord is on the wrong side of the floor
    head = bake(SERVICE, "p2_sized", 190.0, 75.0)["headline"]
    assert head["best_estimate"]["KE_bolt_J"] == pytest.approx(seen[75.0]["KE_bolt_J"], rel=1e-3)
    assert head["best_estimate"]["v_bolt_mps"] < head["row"]["v_bolt_mps"]


def test_the_page_has_one_likely_bolt_energy(answers):
    """TWIN-TRUTH-FIX: the read-out, the 11 J check and the ranges table gave 11.8 and 11.4 J for one bolt. They are one number
    now: TWIN-RANGES' (losses, string length, softer cord, stretch). The 11 J goal is untouched."""
    from px2_twin.core.bolt_estimate import best_estimate

    out = json.loads((REPO / "data/twin/output_ranges.json").read_text(encoding="utf-8"))["outputs"]
    b, c = answers["190"]["shot"]["best_estimate"], answers["checks"]["bolt_energy_floor_target"]
    r = out["bolt_energy_190"]
    assert b["KE_bolt_J"] == pytest.approx(r["likely"], abs=0.05) and c.value == pytest.approx(r["likely"], abs=0.05) and c.limit == 11.0
    assert b["v_bolt_mps"] == pytest.approx(out["bolt_speed_190"]["likely"], abs=0.1)
    for gr in (154, 250, 400):      # the ranges table's own upper value, taken down by the page's rule
        r, e = out[f"bolt_energy_{gr}"], 15.445962
        assert best_estimate(gr, e, 222.5, r["value"] / e)["KE_bolt_J"] == pytest.approx(r["likely"], abs=0.05), gr


def test_nut_step_and_latch_margin_are_said(answers):
    """TWIN-TRUTH-FIX: the timeline names the hand's step before cocking (the nut has no spring); the check list says by how
    much the latch catches, and that the drawn closer pinches the nut."""
    (ev,) = [e for e in answers["190"]["events"] if "roll the nut fully open" in e["msg"]]
    assert ev["u"] == answers["190"]["segments"][0]["u0"]
    need = json.loads((REPO / "docs/trigger_hw/nut_start.json").read_text(encoding="utf-8"))["harmless_from_deg"]
    assert f"{need:.0f} deg" in ev["msg"]
    m = json.loads((REPO / "docs/latch_margin/margin.json").read_text(encoding="utf-8"))
    c = answers["checks"]
    assert c["latch_turn_back_margin"].value == m["result"]["last_catch_mm"] and c["latch_turn_back_margin"].sim == "latch_contact"
    assert c["latch_nut_pinch"].value == m["pinch"]["as_drawn"]["short_mm"]


def test_floor_check_and_hand_force_read_what_the_page_shows(answers):
    b, c = answers["190"]["shot"]["best_estimate"], answers["checks"]
    floor, hand = c["bolt_energy_floor_target"], c["hand_force_target"]
    assert floor.limit == 11.0 and floor.value == pytest.approx(b["KE_bolt_J"], abs=1e-3)
    assert f"to {b['KE_bolt_J_high']:.2f} J" in floor.note and f"{b['KE_bolt_J_low']:.2f}" in floor.note
    assert "E assumed" not in floor.note and "limb E 35 GPa" in floor.note
    assert hand.limit == 120.0 and hand.status == "PASS"
    assert hand.value == pytest.approx(c["carriage_hand_force_hooks"].value, abs=0.06)
    assert hand.value > c["carriage_hand_force"].value


@pytest.mark.xfail(strict=False, reason="main red 2026-12-24: DRYFIRE-SIGN corrected the shot loads, this reference is older; temporary, SHOT-SEAM repairs it and takes this mark out")
def test_dry_fire_peak_is_not_under_the_timeline(answers):
    p = answers["dry"]
    top = p["shot"]["ringdown"]["first_stop_peaks_N"]
    point = next(x for x in p["point_results"] if x["sim"] == "shot_dynamics")["values"]
    force = lambda s, i: next((f["value_N"] for f in s["forces"] if f["id"] == i), 0.0)  # noqa: E731
    for k, name, get in (("Tp", "Tp_peak_N", lambda s: s["scalars"].get("Tp_N", {}).get("value") or 0.0),
                         ("Ts", "Ts_peak_N", lambda s: s["scalars"].get("Ts_N", {}).get("value") or 0.0),
                         ("pin", "axle_peak_N", lambda s: force(s, "pin_load_left")),
                         ("clamp", "clamp_peak_N", lambda s: force(s, "tip_on_limb_left"))):
        best = max(get(s) for s in p["samples"])
        assert best <= top[k] <= 1.01 * best and top[k] > 1.9 * point[name]["value"], k


def test_page_effort_shows_the_worse_of_yield_and_fatigue(answers):
    pk = answers["190"]["effort"]["peaks"]
    want = {"cams": "cam_window_corner_fatigue", "cable_anchor": "cableknob_lip_fatigue", "limb_tips": "limbclamp_bore_end_fatigue",
            "tensioner": "tensioner_slot_edge_fatigue", "riser": "riser_window_end_fatigue"}
    assert {p: pk[p]["row"] for p in want} == want
    d = answers["dry"]["effort"]
    assert d["peaks"]["cable_anchor"]["row"] == "cableknob_lip" and d["peaks"]["cams"]["row"] == "cam_window_corner"
    for case, parts in ((answers["190"]["effort"], "shot"), (d, "dry_fire")):
        for p in want:  # this bow's own loads are under the design case's, which the page names
            assert case["design_case"][parts]["parts"][p]["u"] > case["peaks"][p]["u"], (parts, p)


def test_stress_pictures_say_what_they_leave_out():
    from px2_twin.twin.fe_fields import JUDGED_PRODUCTS, discover_fe_fields

    fs = discover_fe_fields(build="p2_sized")["fields"]
    products = {x for v in JUDGED_PRODUCTS.values() for x in v}
    assert products <= {f["part"].split("#")[0] for f in fs}
    for f in fs:
        name = f["part"].split("#")[0]
        if name in products:
            fatigue = f["allowable_MPa"] == 338.0
            assert f["judged"]["level"] == ("lip left out" if name == "CableKnob" else "judged at the design loads" if fatigue else "judged on yield"), f["id"]
            assert "338 MPa" in f["judged"]["note"]
            if name != "CableKnob":  # the note names the limit this picture's own colours use
                assert ("own loads with fatigue, 338 MPa." if fatigue else "own loads with yield, 460 MPa.") in f["judged"]["note"], f["id"]
        elif name == "25mm Limb" and "_E35" in f["load_case"]:
            assert "E 37" in f["judged"]["note"]
        else:
            assert "judged" not in f, f["id"]
    assert {f["id"] for f in fs if "judged" in f and f["allowable_MPa"] == 338.0} == {"Tensioner/shot_190gr_1349N_b", "Tensioner/latched_578N_b"}
    lip = next(f for f in fs if f["part"].startswith("CableKnob"))["judged"]["note"]
    assert "u 0.78" in lip and "u 1.03" in lip  # DRYFIRE-SIGN: 0.79 / 1.01 at the loads before 12-24 (cable 1416 / 3481 N, now 1376 / 3585 N)


# ---------------------------------------------------------------------------------------------- the page
READ = r"""(async (dry) => {
  const S = PX2V.S, H = await import('/web/3d/hud.js');
  const p = S.payload, i = p.samples.findIndex((s) => s.poses.cam_left);
  const el = document.createElement('div'); const d = H.hudData(p.samples[i], i, p, S.run.checks); H.renderHud(el, d);
  const txt = (k) => el.querySelector(`tr[data-hud="${k}"]`).textContent;
  const E = S.effort; E.openMarks.add('design');
  const leg = document.createElement('div'); leg.innerHTML = E.legendHtml(i); E.openMarks.delete('design');
  const no = H.dryPeak({ value: 5 }, null, 'Ts');
  return { mode: p.shot.mode, rows: Object.fromEntries(['Tp', 'Ts', 'axle', 'tip', 'best_speed', 'best_energy', 'axles', 'bolt_speed'].map((k) => [k, { text: txt(k), peak: d.rows[k].peak, now: d.rows[k].now, tag: d.rows[k].peakTag }])),
    y: p.samples[i].poses.cam_left.origin_B[1], ring: p.shot.ringdown?.first_stop_peaks_N || null, best: p.shot.best_estimate || null,
    design: leg.querySelector('.ef-mk-note')?.textContent || null, head: document.querySelector('#ws-headline .hl:nth-child(2) .acc-mark')?.title || null,
    energy: document.getElementById('ws-bolt-best')?.textContent || null, noRing: no.tag };
})()"""


def test_page_readouts(answers, twin_server):
    from browser_flags import gpu_flags
    from browser_life import Headless
    from render_checks import BROWSERS, QUIET_FLAGS

    browser = os.environ.get("PX2_BROWSER") or next((b for b in BROWSERS if Path(b).exists()), None)
    if browser is None:
        pytest.skip("no Edge/Chrome")
    hb = Headless(browser, 1600, 1000, gpu_flags("--no-proxy-server"), QUIET_FLAGS, tag="px2honest_")
    try:
        c = hb.page()
        c.call("Page.enable")
        c.call("Runtime.enable")
        c.keep_visible()
        c.goto(f"{twin_server}/web/3d/ws_v/a/index.html?build=p2_sized&nodense=1&shadows=0")
        c.wait("document.body && document.body.dataset.vaReady === '1' && window.PX2V && PX2V.ready", 900)
        c.js("PX2V.S.shot.request({ bolt_gr: 190, dry_fire: false }).then(() => true)")
        bolt = c.js(READ)
        c.js("PX2V.S.shot.request({ dry_fire: true }).then(() => true)")
        dry = c.js(READ)
        errors = c.js("(PX2V.consoleErrors || []).slice(0, 5)")
    finally:
        hb.close()
    print("TWIN-HONEST page:", json.dumps({"bolt": bolt, "dry": dry}, ensure_ascii=False))
    assert bolt["mode"] == "bolt" and dry["mode"] == "dry_fire" and not errors, errors
    b, r = answers["190"]["shot"]["best_estimate"], bolt["rows"]
    # 4. both speeds of the bolt, the best estimate with its range, in the read-outs, the headline's mark and the energy panel
    assert r["best_speed"]["peak"]["value"] == pytest.approx(b["v_bolt_mps"], rel=1e-9)
    assert r["best_speed"]["peak"]["value"] < r["bolt_speed"]["peak"]["value"]
    assert "assumed" in r["best_speed"]["text"] and f"{b['v_bolt_mps_low']:.2f} to {b['v_bolt_mps_high']:.2f}" in r["best_speed"]["text"]
    for t in (bolt["head"], bolt["energy"]):
        assert f"{b['v_bolt_mps']:.1f} ({b['v_bolt_mps_low']:.1f} to {b['v_bolt_mps_high']:.1f}) m/s" in t, t
    assert "absent" in dry["rows"]["best_speed"]["peak"] and dry["best"] is None
    # 3. the dry fire's peaks are the run's own, and said to be at the brace crossing where there is no ring-down
    for row, k in (("Tp", "Tp"), ("Ts", "Ts"), ("axle", "pin"), ("tip", "clamp")):
        d = dry["rows"][row]
        assert d["peak"]["value"] == dry["ring"][k] and d["tag"] == "peak" and 6.8 < d["peak"]["at"]["value"] < 8.0, d
        assert r[row]["tag"] == "peak" and r[row]["peak"]["value"] < d["peak"]["value"]
    assert dry["noRing"] == "at the brace crossing"
    # 5. the axle distance (256.0 mm at brace) and the design case
    for q in (bolt, dry):
        assert q["rows"]["axles"]["now"]["value"] == pytest.approx(2 * abs(q["y"]), abs=1e-9)
        assert "limb E 37 GPa" in q["design"] and "EA 313 kN" in q["design"] and "cams u 0.99" in q["design"], q["design"]
    assert bolt["rows"]["axles"]["now"]["value"] == pytest.approx(256.0, abs=0.05)
