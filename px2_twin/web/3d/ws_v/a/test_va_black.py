"""VIEW-BLACK (Gabriel 12-08): the Black (OLED) theme and the quiet accuracy tag, by numbers (no picture).

Static: the server passes a manifest.d entry's "accuracy" through with its field (fe_fields.registry_accuracy), and
only to that field; the Theme row offers Black; fe_stress.js is not touched by the tag code. Browser (headless
Edge/Chrome via dump_dom): ?themecheck=black (theme_check.js in Black: page, 3D viewport and every 2D sub-window at
(0, 0, 0), the dark check's offender lists empty, text contrast >= 4.5 on black) and ?acccheck=1 (acc_check.js).
Run from PowerShell, not Git Bash (docs/twin_ui/README.md).
"""

from __future__ import annotations

import json
import re
import shutil
import sys
from pathlib import Path

import pytest

HERE = Path(__file__).resolve().parent
V3D = HERE.parents[1]
REPO = V3D.parents[2]
sys.path.insert(0, str(V3D / "checks"))
from headless_dump import dump_dom  # noqa: E402

BROWSERS = [
    r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe",
    r"C:\Program Files\Microsoft\Edge\Application\msedge.exe",
    r"C:\Program Files\Google\Chrome\Application\chrome.exe",
]
BROWSER = next((b for b in BROWSERS if Path(b).exists()), None)
OWN = [HERE / "acc_check.js", HERE / "theme_check.js", HERE / "va_look.js", HERE / "a.css", HERE / "test_va_black.py",
       V3D / "fe_accuracy.js", V3D / "viewer.css", V3D / "ws" / "theme.js"]


def _run(tmp_path, base: str, query: str, pre_id: str, size: str = "1600,1000") -> dict:
    out = dump_dom(
        [BROWSER, "--headless=new", "--use-angle=swiftshader", "--enable-unsafe-swiftshader",
         "--disable-sync", "--disable-extensions", "--disable-features=msImplicitSignin",
         f"--user-data-dir={tmp_path / 'prof'}", f"--window-size={size}", "--virtual-time-budget=120000",
         "--dump-dom", f"{base}/web/3d/ws_v/a/index.html?build=p2_pick&nodense=1&shadows=0&{query}"],
        tmp_path / "prof", timeout=420,
    )
    m = re.search(rf'<pre id="{pre_id}"[^>]*>(.*?)</pre>', out, re.S)
    assert m and m.group(1).strip(), f"{pre_id} did not run (page failed to load?)"
    return json.loads(m.group(1).replace("&quot;", '"').replace("&amp;", "&").replace("&lt;", "<").replace("&gt;", ">"))


def test_static_black_choice_and_lf():
    t = (HERE / "va_look.js").read_text(encoding="utf-8")
    assert '["black", "Black",' in t and 'look.theme === "black"' in t
    th = (V3D / "ws" / "theme.js").read_text(encoding="utf-8")
    assert 'PAPER_BLACK = "#000000"' in th
    for p in OWN:
        assert b"\r\n" not in p.read_bytes(), f"CRLF in {p.name}"
    # the tag decorates fe_stress.js's HTML from outside: fe_stress.js itself knows nothing of it
    assert "accuracy" not in (V3D / "fe_stress.js").read_text(encoding="utf-8")


def test_server_passes_accuracy_through(tmp_path):
    from px2_twin.twin.fe_fields import FE_FIELDS_DIR, discover_fe_fields, registry_accuracy

    real = discover_fe_fields()
    assert real["fields"]
    # main's own tags (FE-TRIG tags its TriggerReleaseBlock field in manifest.d) are exactly what the registry says
    reg = registry_accuracy()
    for f in real["fields"]:
        assert f.get("accuracy") == reg.get((f["part"], f["load_case"])), f["id"]
    # a copy of the field metadata (no binaries needed for discovery) with one study tagged in manifest.d
    for d in ("LeftCam", "MirrorLeftCam", "LimbClamp"):
        if (FE_FIELDS_DIR / d).is_dir():
            (tmp_path / d).mkdir()
            for jp in (FE_FIELDS_DIR / d).glob("*.json"):
                shutil.copy(jp, tmp_path / d / jp.name)
    (tmp_path / "manifest.json").write_text('{"entries": []}', encoding="utf-8", newline="\n")
    (tmp_path / "manifest.d").mkdir()
    acc = {"level": "approximate", "note": "moving load, mesh check failed (test)"}
    entry = {"part": "LeftCam#1", "mirror_parts": ["MirrorLeftCam#1"], "load_case": "latched_E35_cf1", "accuracy": acc}
    # dict-form mirror part ({part, mirror_y, mirror_z}, as the real LimbClamp entry in manifest.json) must not crash
    lc = "shot_190gr_E37_axle2020_solid"  # the solid clamp of 12-29
    entry2 = {"part": "LimbClamp#1", "load_case": lc, "accuracy": acc,
              "mirror_parts": [{"part": "LimbClamp_Lower#1", "mirror_y": False, "mirror_z": 23.3}]}
    (tmp_path / "manifest.d" / "T.json").write_text(json.dumps({"entries": [entry, entry2]}), encoding="utf-8", newline="\n")
    assert registry_accuracy(tmp_path) == {("LeftCam#1", "latched_E35_cf1"): acc, ("MirrorLeftCam#1", "latched_E35_cf1"): acc,
                                           ("LimbClamp#1", lc): acc, ("LimbClamp_Lower#1", lc): acc}
    (tmp_path / "LimbClamp_Lower").mkdir()
    for jp in (FE_FIELDS_DIR / "LimbClamp_Lower").glob("*.json"):
        shutil.copy(jp, tmp_path / "LimbClamp_Lower" / jp.name)
    d = discover_fe_fields(base_dir=tmp_path)
    tagged = sorted(f["id"] for f in d["fields"] if "accuracy" in f)
    assert tagged == ["LeftCam/latched_E35_cf1", f"LimbClamp/{lc}", f"LimbClamp_Lower/{lc}",
                      "MirrorLeftCam/latched_E35_cf1"], tagged
    assert all(f["accuracy"] == acc for f in d["fields"] if "accuracy" in f)
    assert len(d["fields"]) > 2  # the others carry no key


@pytest.mark.skipif(BROWSER is None, reason="no Edge/Chrome for the headless self-check")
def test_black_everything(tmp_path, twin_server):
    r = _run(tmp_path, twin_server, "themecheck=black", "va-theme-check")
    b = r["black"]
    print("VIEW-BLACK black:", json.dumps({"viewport": b["viewport"], "page": b["page_bg"], "html": b["html_bg"],
          "min_text": r["paint"]["min_text"], "min_series": r["paint"]["min_series"], "dom_min": round(r["dom"]["min_contrast"], 2),
          "texts": r["dom"]["texts"], "canvases": len(r["canvases_after"]), "states": r["dom"]["states"]}))
    assert b["page_black"] and b["viewport_black"], (b["page_bg"], b["viewport"])
    assert b["canvas_not_black"] == [] and b["nonblack"] == [], json.dumps(b)
    assert r["canvas_offenders"] == [] and r["dom"]["offenders"] == [] and r["dom"]["light"] == [], r["dom"]
    assert r["unmapped"] == [] and r["effort"]["unchanged"] and r["effort"]["collide"] == [], r
    assert r["paint"]["min_text"] >= 4.5 and r["paint"]["min_series"] >= 3, r["paint"]
    assert r["dom"]["min_contrast"] >= 4.5 and r["dom"]["texts"] > 500, r["dom"]
    assert r["pass"] is True, r


@pytest.mark.skipif(BROWSER is None, reason="no Edge/Chrome for the headless self-check")
def test_accuracy_tag(tmp_path, twin_server):
    r = _run(tmp_path, twin_server, "acccheck=1", "va-acc-check")
    print("VIEW-BLACK acc:", json.dumps(r))
    assert "base" in r, f"acc_check.js stopped early: {r.get('error')} (part {r.get('part')}, {r.get('entry_kind')})"
    assert r["base"]["marks"] == 0 and r["restored"]["marks"] == 0, r  # the check's own marks (main's real tags apart)
    assert r["base"]["real_ok"] and r["tagged"]["real_ok"] and r["restored"]["real_ok"], r  # real marks carry real notes
    # TWIN-HONEST: a cam's own "judged on yield" mark, in the tree, the part panel and the legend's title
    if "Cam" in r["part"]:
        j = r["judged"]
        assert j["note"].startswith("judged on yield: ") and j["tree"] and j["panel"] and j["legend"], j
    lt = r["light"]  # DMESH-LITE-PEAK: marked on the light level, only the field's own tag in full detail
    assert "NutV2#1" in lt, lt
    assert all(x["level"] == "lite" and x["mark"] == x["light"] and x["full"] == x["own"] for x in lt.values()), lt
    assert r["tagged"]["real_marks"] == r["base"]["real_marks"] == r["restored"]["real_marks"], r
    assert r["restored"]["elements"] == r["base"]["elements"], r  # a field without "accuracy" adds no element
    t = r["tagged"]
    assert t["tree_name_mark"] and t["panel_name_mark"] and t["legend_title_mark"], t
    assert "elsewhere" not in t["where"] and t["static"] and t["inside_panels"], t  # nothing new over the canvas
    assert t["elements"] - r["base"]["elements"] == t["marks"], t  # the marks and nothing else
    assert t["titles_ok"] and t["note_hidden_until_tap"] and t["text"] == ["≈"], t
    assert r["pass"] is True, r
