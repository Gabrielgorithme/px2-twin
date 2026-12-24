"""TWIN-UI4-B: the workstation look (dark theme, the no-sim-value cue, effort colours off with the real materials).

Static: every CAD product of the p2_pick mesh export maps to a CAD appearance (looks.js REAL_RULES), limbs black;
the no-value colour is plain grey, not the scale's 0.0 (Gabriel 12-09); LF, no external URL. Browser: the page's
?lookcheck=1 self-check (Dark, every no-value part plain grey and no part hatched, the legend line, Materials: limbs black, cam and midarm
7075, handle 6061, nut tool steel, LimbClampSpacer PLA), then ?lookcheck=2 on the same browser profile: both
choices remembered (localStorage). Headless Edge/Chrome via dump_dom (browsers closed by browser_life). Run from
PowerShell, not Git Bash (docs/twin_ui/README.md).
"""

from __future__ import annotations

import json
import re
import sys
from pathlib import Path

import pytest

HERE = Path(__file__).resolve().parent
V3D = HERE.parents[1]
sys.path.insert(0, str(V3D / "checks"))
from browser_flags import gpu_flags  # noqa: E402
from headless_dump import dump_dom  # noqa: E402

BROWSERS = [
    r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe",
    r"C:\Program Files\Microsoft\Edge\Application\msedge.exe",
    r"C:\Program Files\Google\Chrome\Application\chrome.exe",
]
PAGE_BUILDS = ("p2_pick",)  # conftest: the page's answer is solved before the browser's clock starts
BROWSER = next((b for b in BROWSERS if Path(b).exists()), None)
OWN = [HERE / "va_look.js", HERE / "ui4b_shots.py", HERE / "test_va_look.py", HERE / "a.css", V3D / "looks.js", V3D / "effort.js", V3D / "colour_scale.js"]


def _rules() -> list[tuple[re.Pattern, str]]:
    t = (V3D / "looks.js").read_text(encoding="utf-8")
    block = t.split("export const REAL_RULES = [", 1)[1].split("];", 1)[0]
    return [(re.compile(rx), k) for rx, k in re.findall(r'\[/(.+?)/, "(\w+)"\]', block)]


def _real_key(rules, product: str, cls: str) -> str:
    for rx, k in rules:
        if rx.search(product):
            return k
    return {"aluminium": "al6061", "steel": "steel", "gfrp": "limb", "dyneema": "dyneema", "iglidur": "iglidur", "tpu": "tpu"}.get(cls, "unassigned")


def test_every_cad_part_has_a_cad_appearance():
    rules = _rules()
    assert len(rules) >= 10
    idx = json.loads((V3D / "meshes" / "index.json").read_text(encoding="utf-8"))
    pj = json.loads((V3D / "meshes" / idx["builds"]["p2_pick"] / "parts.json").read_text(encoding="utf-8"))
    parts = pj["parts"] if isinstance(pj, dict) else pj
    keys = {p["product"]: _real_key(rules, p["product"], p["material_class"]) for p in parts}
    assert "unassigned" not in keys.values(), [k for k, v in keys.items() if v == "unassigned"]
    t = (V3D / "looks.js").read_text(encoding="utf-8")
    for k in set(keys.values()):
        assert re.search(rf"^\s+{k}: \{{", t, re.M), f"no REAL_MATERIALS entry {k}"
    # Gabriel 12-05: limbs black; the CAD's materials (mass_properties 11-30 and the later CAD snapshots; TWIN-MESH:
    # CAD-TOUCH 12-14 made the risers, outer tip clamps and cable knobs 7075-T6, record 2026-12-14_safesource)
    assert keys["25mm Limb"] == "limb" and '#0b0c0d' in t
    for prod, k in {"LeftCam": "al7075", "MirrorLeftCam": "al7075", "PlateMidarmV2": "al7075", "PlateSliderV3": "al7075",
                    "SliderSpacer": "al7075", "LimbClamp": "al7075", "Tensioner": "al7075", "TriggerLeft": "al7075",
                    "ExtLimbClamp": "al7075", "MirrorExtLimbClamp": "al7075", "RiserLeft": "al7075", "RiserRight": "al7075",
                    "CableKnob": "al7075", "HandleLeft": "al6061", "BoltGuide": "al6061", "NutV2": "toolsteel",
                    "Sear": "al7075",  # was steel4140; Sear is all-7075-T6 (lock, Gabriel 12-17). Housekeeping, Gabriel 12-12: "You can change stuff like that if it doesn't change the safety/intent of the project"
                    "LimbClampSpacer": "pla", "MirrorLimbClampSpacer": "pla", "LimbCushion": "tpu",
                    "2x2 Oblong Slider": "iglidur", "IgliCoating": "iglidur", "3x27 Dowel": "dowel", "6X25": "dowel",
                    "TriggerPivotPin": "dowel", "M3x16": "screw", "M4 Nut": "zinc", "M3 Washer": "zinc",
                    "M3 4mm Thick Spacer": "pom", "LoadPrimaryString_ext": "dyneema", "LoadCableP_ext": "dyneema",
                    "LoadCableM_ext": "dyneema"}.items():
        assert keys.get(prod) == k, (prod, keys.get(prod), k)


def test_no_value_is_grey_not_the_zero_colour():
    # Gabriel 12-09: no sim value = plain grey #6f747c (no hatch; a shade darker than the first 12-09 #8a8f98); a real 0.0 keeps the scale's first colour,
    # blue #0000FF since the effort scale is the FE rainbow (one shared table, colour_scale.js; was viridis #440154)
    t = (V3D / "effort.js").read_text(encoding="utf-8")
    assert 'export const NO_SIM_GREY = "#6f747c";' in t
    assert 'export const NO_MODEL = NO_SIM_GREY;' in t and 'export const NO_VALUE = NO_SIM_GREY;' in t
    assert 'export const EFFORT_STOPS = SCALE_STOPS;' in t and '= ["#0000FF",' in (V3D / "colour_scale.js").read_text(encoding="utf-8")
    assert 'export const NO_SIM_HATCH_ON = false;' in t
    assert "repeating-linear-gradient" in t and "uHatch" in t  # the hatch machinery is kept, switched off


def test_lf_and_no_external_urls():
    pat = re.compile(r"(?:src|href|from|import|fetch)\s*[=(]?\s*[\"'`]\s*(?:https?:)?//", re.I)
    for p in OWN:
        b = p.read_bytes()
        assert b"\r\n" not in b, f"CRLF in {p.name}"
        if p.suffix in (".js", ".css"):
            assert not pat.search(b.decode("utf-8")), f"external URL in {p.name}"


def _look(tmp_path, base: str, mode: str, size: str = "1600,1000") -> dict:
    out = dump_dom(
        [BROWSER, "--headless=new", *gpu_flags(),
         "--disable-sync", "--disable-extensions", "--disable-features=msImplicitSignin",
         f"--user-data-dir={tmp_path / 'prof'}", f"--window-size={size}", "--virtual-time-budget=90000",
         "--dump-dom", f"{base}/web/3d/ws_v/a/index.html?build=p2_pick&lookcheck={mode}&nodense=1&shadows=0"],
        tmp_path / "prof", timeout=300,
    )
    m = re.search(r'<pre id="va-look-check"[^>]*>(.*?)</pre>', out, re.S)
    assert m and m.group(1).strip(), "look self-check did not run (page failed to load?)"
    return json.loads(m.group(1).replace("&quot;", '"').replace("&amp;", "&").replace("&lt;", "<").replace("&gt;", ">"))


@pytest.mark.skipif(BROWSER is None, reason="no Edge/Chrome for the headless self-check")
def test_dark_cue_materials_and_remembered(tmp_path, twin_server):
    r = _look(tmp_path, twin_server, "1")
    assert r["dark"] and r["dark_bg"], r
    assert r["effort_on"] and r["n_novalue"] > 0 and r["n_value"] > 0, r
    assert r["novalue_grey_plain"] and r["value_not_hatched"], r
    assert r["legend_line"] == "grey = no sim value (not a 0.0)" and r["legend_swatch_grey"], r
    assert r["materials_on"] and r["unassigned"] == [] and r["limbs_black"] and r["legend_hidden"], r
    assert r["pass"] is True, r
    r2 = _look(tmp_path, twin_server, "2")  # same profile, no theme / colour parameter
    assert r2["dark"] and r2["materials"], r2
    assert r2["pass"] is True, r2
