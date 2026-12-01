"""Tests for the latch layer view (VIS-07): data built from the CAD-02 per-face outlines and the v3 spec."""

from __future__ import annotations

import json
import os
import subprocess
import sys
from pathlib import Path

import pytest
from shapely.geometry import Polygon
from shapely.ops import unary_union

from px2_twin.web import latch_layers as ll

DATA = json.loads(ll.OUT.read_text(encoding="utf-8"))
CAD = DATA["views"]["cad"]
SPEC = DATA["views"]["spec"]
SNAP = json.loads(ll.ASBUILT.read_text(encoding="utf-8"))
SPECFILE = json.loads(ll.SPEC.read_text(encoding="utf-8"))


def _layer(view, lid):
    return next(l for l in view["layers"] if l["id"] == lid)


def _poly(layer):
    return unary_union([Polygon(r["outer"], r["holes"]).buffer(0) for r in layer["rings"]])


def test_committed_json_is_a_fresh_build():
    assert ll.OUT.read_text(encoding="utf-8") == ll.dumps(ll.build()), "rerun: python -m px2_twin.web.latch_layers"


@pytest.mark.parametrize("part,sign", [("TriggerLeft-1", 1), ("TriggerRight-1", -1)])
def test_trigger_halves_are_drawn_from_two_faces_sup_check_case(part, sign):
    """SUP 2026-12-01 02:00 check case: upper lobe at y +-5.25 (lowest z -17.67), the whole part with the finger
    blade at y 0 (tip z -42.94). A view drawn from one face per part fails this."""
    plates = [l for l in CAD["layers"] if l["part"] == part and l["kind"] == "plate"]
    assert len({l["outline_face_y"] for l in plates}) == 2
    lobe = next(l for l in plates if {abs(l["y_from"]), abs(l["y_to"])} == {3.75, 5.25})
    full = next(l for l in plates if {abs(l["y_from"]), abs(l["y_to"])} == {0.0, 3.75})
    assert lobe["outline_face_y"] == sign * 5.25 and full["outline_face_y"] == 0.0
    assert abs(lobe["extent"]["z"][0] - (-17.67)) < 0.01
    assert abs(full["extent"]["z"][0] - (-42.94)) < 0.01
    assert lobe["thickness"] == 1.5 and full["thickness"] == 3.75


def test_every_y_face_of_every_latch_part_is_exported_with_its_exact_area():
    for name, part in SNAP["latch_polygons"]["parts"].items():
        mine = sorted(f["y"] for f in CAD["faces"] if f["part"] == name)
        assert mine == sorted(f["y"] + 0.0 for f in part["layers"]), name
    for f in CAD["faces"]:
        # tessellated outline (3 deg arcs, CAD polylines for splines) against the exact CAD face area
        assert abs(f["area_mm2_drawn"] - f["area_mm2_exact"]) < max(0.05, 0.002 * f["area_mm2_exact"]), f["id"]


def test_band_outlines_and_y_ranges_come_from_the_snapshot_stack():
    for name, part in SNAP["latch_polygons"]["parts"].items():
        bands = part["stack"]["bands"]
        mine = [l for l in CAD["layers"] if l["part"] == name and l["id"].split("#")[1].startswith("band")]
        assert len(mine) == len(bands)
        for l, b in zip(mine, bands):
            assert (l["y_from"], l["y_to"]) == tuple(sorted((b["y_from"], b["y_to"])))
            face = next(f for f in part["layers"] if f["y"] == l["outline_face_y"])
            assert abs(l["area_mm2"] - face["face_area_mm2_net_of_holes_all_faces_at_this_y"]) < max(0.05, 0.002 * l["area_mm2"])


def test_counterbores_become_voids_matching_the_screw_heads():
    """TriggerRight's faces at y -2.25 and -0.75 are counterbore floors; the screw heads fill those voids."""
    v1 = _layer(CAD, "TriggerRight-1#pocket@y-2.25")
    v2 = _layer(CAD, "TriggerRight-1#pocket@y-0.75")
    assert (v1["y_from"], v1["y_to"]) == (-5.25, -2.25)
    assert (v2["y_from"], v2["y_to"]) == (-3.75, -0.75)
    heads = {l["part"]: l for l in CAD["layers"] if l["kind"] == "pin" and l["part"] in ("M3x6-1", "M3x4-1") and l["y_from"] in (-5.25, -3.75)}
    assert heads["M3x6-1"]["y_from"] == v1["y_from"] and heads["M3x4-1"]["y_from"] == v2["y_from"]


def test_cad_contacts_which_layers_and_widths():
    s = {"-".join(c["groups"]): c for c in CAD["contact_summary"]}
    ns = s["nut-sear"]
    assert ns["carried_by"] == [["NutV2-1#band0", "Sear-1#band0"]] and ns["y_intervals"] == [[-3.4, 3.4]] and ns["y_width_mm"] == 6.8
    # the snapshot quotes a least gap of 0.0949 mm; the outlines actually interfere by 0.014 mm at a sear vertex
    assert ns["penetration_mm"] == pytest.approx(0.014, abs=0.001)
    st = s["sear-trigger"]
    assert st["y_width_mm"] == 10.5 and st["least_gap_mm"] == pytest.approx(0.042, abs=0.001)
    assert {b for _, b in st["carried_by"]} == {"TriggerLeft-1#band0", "TriggerLeft-1#band1", "TriggerRight-1#band0", "TriggerRight-1#band1"}


def test_cad_pivot_screws_bear_partly_on_their_thread():
    """M3x35 pivot screws: r 1.35 below y -2.5, r 1.45 above; the parts' bores are r 1.5."""
    b = [c for c in CAD["contacts"] if c["kind"] == "pivot bearing" and c["a"] == "NutV2-1#band0"]
    widths = sorted((c["y_intervals"][0][0], c["y_intervals"][0][1], c["radial_clearance_mm"]) for c in b)
    assert widths == [(-3.4, -2.5, pytest.approx(0.15, abs=0.001)), (-2.5, 3.4, pytest.approx(0.05, abs=0.001))]


def test_spec_plates_reproduce_the_spec_profiles():
    """The per-plate polygons, united, give back the released spec outlines (nothing redrawn by hand)."""
    piv = SPECFILE["pivots_B"]
    groups = {"nut": ["nut#body", "nut#insert", "pin#nut"],
              "sear": ["sear#centre", "sear#cheek+", "sear#nose", "sear#tail", "pin#sear"],
              "trigger": ["trigLeft#y0", "trig#insert", "pin#trigger"]}
    for k, ids in groups.items():
        mine = unary_union([_poly(_layer(SPEC, i)) for i in ids]).buffer(0)
        ref = Polygon([(x + piv[k][0], z + piv[k][1]) for x, z in SPECFILE["profiles_rel_B"][k]])
        # the pivot pin fills the bore: the union is the solid outline; the sear lock-pin hole is filled by its pin
        if k == "sear":
            mine = unary_union([mine, _poly(_layer(SPEC, "sear#lock"))])
        # the spec file stores outlines simplified to 0.003 mm (trigger_v3.SIMPLIFY_MM): mean deviation below that
        from px2_twin.sims.latch_contact.trigger_v3 import SIMPLIFY_MM
        dev = mine.symmetric_difference(ref).area / ref.length
        assert dev < SIMPLIFY_MM, (k, dev)


def test_spec_y_ranges_follow_the_handoff_text():
    assert (_layer(SPEC, "nut#body")["y_from"], _layer(SPEC, "nut#body")["y_to"]) == (-3.3, 3.3)
    assert (_layer(SPEC, "sear#centre")["y_from"], _layer(SPEC, "sear#centre")["y_to"]) == (-3.45, 3.45)
    assert (_layer(SPEC, "sear#cheek+")["y_from"], _layer(SPEC, "sear#cheek+")["y_to"]) == (3.55, 5.3)
    assert (_layer(SPEC, "sear#cheek-")["y_from"], _layer(SPEC, "sear#cheek-")["y_to"]) == (-5.3, -3.55)
    assert _layer(SPEC, "sear#nose")["thickness"] == 10.0 and _layer(SPEC, "sear#tail")["thickness"] == 6.0
    assert _layer(SPEC, "sear#lock")["thickness"] == 10.6
    # the spec text says the centre plate is 7.0 thick and y +-3.45 (6.9): flagged, not silently resolved
    assert _layer(SPEC, "sear#centre")["note"]


def test_spec_contacts_are_carried_by_the_hardened_parts():
    s = {"-".join(c["groups"]): c for c in SPEC["contact_summary"]}
    assert s["nut-sear"]["carried_by"] == [["nut#insert", "sear#nose"]] and s["nut-sear"]["y_width_mm"] == 6.6
    assert s["sear-trigger"]["carried_by"] == [["sear#tail", "trig#insert"]] and s["sear-trigger"]["y_width_mm"] == 6.0
    # and at the spec's own contact points
    for key, pt in (("nut-sear", SPECFILE["handoff"]["nut"]["catch_insert"]["face_contact_point_B"]),
                    ("sear-trigger", SPECFILE["handoff"]["trigger"]["blade_insert"]["face_contact_point_B"])):
        q = s[key]["point_B"]
        assert ((q[0] - pt[0]) ** 2 + (q[1] - pt[1]) ** 2) ** 0.5 < 0.05, (key, q, pt)


def test_contact_width_subtracts_voids_synthetic():
    sq = lambda x0, x1: [{"outer": [[x0, 0], [x1, 0], [x1, 1], [x0, 1]], "holes": []}]
    base = {"extent": {}, "area_mm2": 1.0}
    view = {"layers": [
        {**base, "id": "A", "part": "A", "group": "a", "kind": "plate", "y_from": -3.0, "y_to": 3.0, "rings": sq(0, 1)},
        {**base, "id": "B", "part": "B", "group": "b", "kind": "plate", "y_from": -1.0, "y_to": 5.0, "rings": sq(1.1, 2)},
        {**base, "id": "Av", "part": "A", "group": "a", "kind": "void", "y_from": 0.0, "y_to": 1.0, "rings": sq(0.5, 1.2)},
    ]}
    c = ll.find_contacts(view)
    assert len(c) == 1 and c[0]["gap_mm"] == pytest.approx(0.1) and c[0]["y_intervals"] == [[-1.0, 0.0], [1.0, 3.0]]
    assert c[0]["y_width_mm"] == 3.0


def test_panel_is_wired_into_the_2d_app():
    web = Path(ll.__file__).parent
    app = (web / "app.js").read_text(encoding="utf-8")
    assert 'from "/web/panels/latch_layers.js"' in app and "initLatchLayers()" in app
    js = (web / "panels" / "latch_layers.js").read_text(encoding="utf-8")
    assert "/web/data/latch_layers.json" in js


BROWSER = any(Path(p).exists() for p in (r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe",
                                          r"C:\Program Files\Microsoft\Edge\Application\msedge.exe",
                                          r"C:\Program Files\Google\Chrome\Application\chrome.exe"))


@pytest.mark.skipif(not BROWSER, reason="no Edge/Chrome on this PC")
def test_layer_view_in_headless_browser(tmp_path):
    """Real clicks in the running app (Layers toggle, solo, hide, faces, source select, back to Motion), each step
    tested on the canvas pixels and the labels as drawn."""
    script = Path(ll.__file__).parent / "checks" / "latch_layers_checks.py"
    r = subprocess.run([sys.executable, str(script), "--out", str(tmp_path), "--quick"], cwd=str(ll.REPO),
                       capture_output=True, text=True, timeout=900, env={**os.environ})
    out = tmp_path / "vis07_layer_checks.json"
    # the return code and the script's own output first: an import error or a crash must show as itself
    assert r.returncode == 0 and out.exists(), f"exit {r.returncode}: " + r.stdout[-3000:] + r.stderr[-3000:]
    res = json.loads(out.read_text(encoding="utf-8"))
    assert res["all_pass"], r.stdout[-3000:]
    assert len(res["steps"]) == 11


def _expect():
    """px2_twin/web/checks/latch_layers_expect.py: what the view must state, from the JSON only (audit VIS-07.3)."""
    import importlib.util
    p = Path(ll.__file__).parent / "checks" / "latch_layers_expect.py"
    spec = importlib.util.spec_from_file_location("latch_layers_expect", p)
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m


def test_expected_carrier_line_names_only_the_visible_pair():
    """Audit VIS-07.3 finding 2 at the data level: with only Sear-1 and TriggerLeft-1 y 0..3.75 shown, the view must
    name those two layers and no other, give 3.75 of 10.50 mm, and put the marker at that pair's point."""
    E = _expect()
    (c,) = E.contacts(CAD, ["Sear-1#band0", "TriggerLeft-1#band0"])
    assert c["side_line2"] == "Sear-1 y −5.25..+5.25  ×  TriggerLeft-1 y +0.00..+3.75"
    assert c["side_line1"] == "sear–trigger: y +0.00..+3.75 (3.75 of 10.50 mm; other carriers hidden), gap 0.042"
    assert c["stack_label"] == "sear–trigger 3.75 of 10.50 mm" and c["iv"] == [[0.0, 3.75]]
    pair = next(p for p in CAD["contacts"] if p["a"] == "Sear-1#band0" and p["b"] == "TriggerLeft-1#band0")
    assert c["point_B"] == pair["point_a_B"]


def test_expected_statements_with_every_layer_and_with_the_sear_hidden():
    E = _expect()
    ids = [l["id"] for l in CAD["layers"]]
    got = {c["name"]: c for c in E.contacts(CAD, ids)}
    assert sorted(got) == ["nut-sear", "sear-trigger"]
    assert got["sear-trigger"]["side_line2"] == ("Sear-1 y −5.25..+5.25  ×  TriggerLeft-1 y +0.00..+5.25 + "
                                                 "TriggerRight-1 y −5.25..+0.00")
    assert got["nut-sear"]["side_line1"] == "nut–sear: y −3.40..+3.40 (6.80 mm), gap 0.000"
    no_sear = [i for i in ids if i != "Sear-1#band0"]
    assert E.contacts(CAD, no_sear) == []
    assert (-195.0898, 14.3135) in E.bearing_centres(CAD, ids) and (-195.0898, 14.3135) not in E.bearing_centres(CAD, no_sear)
    assert len(E.ruler_values(CAD, ids)) == 19 and len(E.ruler_values(SPEC, [l["id"] for l in SPEC["layers"]])) == 21
    assert all(E.thickness(l) == f"{l['thickness']:.2f}" for v in (CAD, SPEC) for l in v["layers"])


def test_expected_number_format_follows_javascript_tofixed():
    E = _expect()
    assert E.to_fixed(0.125, 2) == "0.13"      # exact binary tie: JavaScript takes the larger, Python's format the even
    assert E.to_fixed(1.005, 2) == "1.00"      # 1.00499999... in binary
    assert E.to_fixed(2.5, 0) == "3" and E.to_fixed(-0.001, 2) == "-0.00"
    assert E.signed(-0.0) == "+0.00" and E.signed(-3.4) == "−3.40" and E.signed(5.25) == "+5.25"
