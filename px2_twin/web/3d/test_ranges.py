"""TWIN-RANGES on the page: nothing at rest, the range and its largest contributor on click, readings over the draw curve
only when there are some. The data file and the format of the readings: tests/test_twin_ranges.py."""

from __future__ import annotations

import json
import os
import sys
from pathlib import Path

import pytest

REPO = Path(__file__).resolve().parents[3]
V3D = REPO / "px2_twin" / "web" / "3d"
sys.path[:0] = [str(REPO), str(V3D / "checks")]
SHOTS = os.environ.get("PX2_RANGES_SHOTS")  # a folder: also save the pictures for the handoff

JS = r"""window.RG = {
  note: () => document.querySelector('.rg-note')?.innerText ?? null,
  click: (sel) => { const e = document.querySelector(sel); e.dispatchEvent(new MouseEvent('click', { bubbles: true, cancelable: true })); const t = RG.note(); document.dispatchEvent(new KeyboardEvent('keydown', { key: 'Escape' })); return { text: t, after: RG.note() }; },
  base: () => PX2WS.plots['ws-p-draw'].base.toDataURL(),
  pix: () => { const b = PX2WS.plots['ws-p-draw'].base; return b.getContext('2d').getImageData(0, 0, b.width, b.height).data; },
  diff: (a, b) => { let n = 0, most = 0; for (let i = 0; i < a.length; i++) { const d = Math.abs(a[i] - b[i]); if (d) n++; if (d > most) most = d; } return { n, most, size: a.length === b.length }; },
  ask: (o) => PX2V.S.shot.request(o).then(() => true),
}; true"""


def test_ranges_on_click_and_readings(twin_server):
    from browser_flags import gpu_flags
    from browser_life import Headless
    from render_checks import BROWSERS, QUIET_FLAGS
    from px2_twin.api.ranges import measured_points

    browser = os.environ.get("PX2_BROWSER") or next((b for b in BROWSERS if Path(b).exists()), None)
    if browser is None:
        pytest.skip("no Edge/Chrome")
    data = json.loads((REPO / "data/twin/output_ranges.json").read_text(encoding="utf-8"))
    example = measured_points(path=REPO / "tests/data/measured_points_example.json")
    o = data["outputs"]
    hb = Headless(browser, 1600, 1000, gpu_flags("--no-proxy-server"), QUIET_FLAGS, tag="px2ranges_")
    try:
        c = hb.page()
        c.call("Page.enable")
        c.call("Runtime.enable")
        c.keep_visible()
        c.goto(f"{twin_server}/web/3d/ws_v/a/index.html?build=p2_sized&nodense=1&shadows=0")
        c.wait("document.body && document.body.dataset.vaReady === '1' && window.PX2V && PX2V.ready && document.body.dataset.wsReady === '1'", 900)
        c.js(JS)
        c.js("RG.ask({ bolt_gr: 190, dry_fire: false })")
        c.js("import('/web/3d/ranges.js').then((m) => m.loadRanges('p2_sized').then(() => { window.RM = m; return true; }))")
        rest = c.js("({ note: RG.note(), css: !!document.getElementById('rg-css'), pts: PX2WS.plots['ws-p-draw'].points.length, file: RM.rangesData().measured.points.length })")
        i = c.js("PX2V.S.payload.samples.findIndex((s) => s.phase === 'draw' && s.scalars.draw_mm?.value > 100)")
        c.js(f"PX2V.S && PX2V.setU(PX2V.S.payload.samples[{i}].u)")
        clean = c.js("RG.base()")
        got = {k: c.js(f"RG.click('#ws-readouts .ro[data-k=\"{k}\"]')") for k in ("F", "hand", "strain", "E", "v", "Tp")}
        got["energy"] = c.js("RG.click('#ws-bolt-energy')")
        got["head"] = c.js("RG.click('#ws-headline .hl:nth-child(2)')")
        same = c.js("RG.base()") == clean
        hud = c.js("RG.click('#hud-body tr[data-hud=\"best_speed\"] td')")
        stored = c.js("RG.click('#hud-body tr[data-hud=\"stored_energy\"] td')")
        ends = c.js("({ rest: PX2V.S.payload.samples.find((s) => s.segment === 'rest').scalars.limb_energy_J.value, shot: PX2V.S.payload.shot.E_shot_J })")
        if SHOTS:
            _shots(c, Path(SHOTS))
        # Reading pixels moves the canvas from the GPU to software drawing, which smooths edges differently: read first,
        # then redraw, so both pictures come from the same renderer. A plain second redraw shows the comparison's own noise.
        c.js("RG.first = RG.pix(); for (let i = 0; i < 4; i++) RG.pix(); PX2WS.fillPhys(); RG.clean = RG.pix(); PX2WS.fillPhys(); true")
        noise = c.js("({ renderer: RG.diff(RG.first, RG.clean), redraw: RG.diff(RG.clean, RG.pix()) })")
        # the readings: over the curve, their difference in the note
        c.js(f"Object.assign(RM.rangesData().measured, {json.dumps(example)}); PX2WS.fillPhys(); true")
        drawn = c.js("RG.diff(RG.clean, RG.pix())")
        over = c.js("""(() => { const p = PX2WS.plots['ws-p-draw'], g = p.base.getContext('2d');
          return { px: p.points.map((q) => [...g.getImageData(Math.round(p.X(q.x) * p.dpr), Math.round(p.Y(q.y) * p.dpr), 1, 1).data].slice(0, 3)), hollow: p.points.map((q) => q.hollow),
                   at: RM.curveAt(PX2V.S.payload, 100), at120: RM.curveAt(PX2V.S.payload, 120), full: RM.curveAt(PX2V.S.payload, 140.5) }; })()""")
        read = {k: c.js(f"RG.click('#ws-readouts .ro[data-k=\"{k}\"]')")["text"] for k in ("F", "hand", "v")}
        if SHOTS:
            c.js("document.querySelector('#ws-readouts .ro[data-k=\"F\"]').click(); true")
            _save(c, Path(SHOTS) / "readings_example.png")
            c.js("document.body.click(); true")
        c.js("Object.assign(RM.rangesData().measured, { points: [], problems: [] }); PX2WS.fillPhys(); true")
        back = c.js("RG.diff(RG.clean, RG.pix())")
        # where no range belongs to what is shown, the note says why and gives no number
        c.js("RG.ask({ bolt_gr: 220, dry_fire: false })")
        odd = c.js("RG.click('#ws-headline .hl:nth-child(2)')")["text"]
        c.js("RG.ask({ dry_fire: true })")
        dry = c.js("RG.click('#ws-headline .hl:nth-child(2)')")["text"]
        cord = c.js("RM.rangeFor('bolt_speed', RM.rangesData().ranges, { mode: 'bolt', bolt_gr: 190, ea_kN: 75 }).why")
        old = c.js("RM.rangeFor('latch_force', RM.rangesData().ranges, { E_shot_J: 14 }).why")
        errors = c.js("(PX2V.consoleErrors || []).slice(0, 5)")
    finally:
        hb.close()
    print("TWIN-RANGES page:", json.dumps({"rest": rest, "got": got, "read": read, "over": over, "noise": noise, "drawn": drawn, "back": back}, ensure_ascii=False))
    assert not errors, errors
    assert rest == {"note": None, "css": False, "pts": rest["file"], "file": rest["file"]}
    if rest["file"] == 0:
        assert same and drawn["n"] > 0 and back == {"n": 0, "most": 0, "size": True}, (same, noise, drawn, back)  # clicking moves nothing on the plot, and no reading leaves no trace
    want = {"F": "latch_force", "hand": "hand_force", "strain": "limb_strain", "E": "stored_energy", "v": "bolt_speed_190", "head": "bolt_speed_190", "energy": "bolt_energy_190"}
    digits = {"N": 0, "J": 1, "%": 3, "m/s": 1}
    for k, name in want.items():
        t, r = got[k]["text"], o[name]
        d = digits[r["unit"]]
        assert r["title"] in t and f"likely {r['low']:.{d}f} to {r['high']:.{d}f} {r['unit']}" in t and r["largest_name"] in t, (k, t)
        assert "assumed" in t and "simulated" in t and "not a worst case" in t and got[k]["after"] is None, k
    # TWIN-LABELS-2: the row counts all the energy in the limbs, the range is the shot's share above rest; the note gives both
    assert f"{ends['rest']:.2f} J of it already there at rest" in got["E"]["text"], got["E"]
    assert f"in the limbs and the string: {ends['shot']:.2f} J" in got["E"]["text"] and "all the energy in the limbs" in stored["text"]
    assert all("already there at rest" not in (got[k]["text"] or "") for k in got if k != "E")
    assert got["Tp"]["text"] is None  # not a main output: a click does nothing
    assert o["bolt_speed_190"]["title"] in hud["text"]
    assert over["hollow"] == [False, False, True] and max(over["px"][1]) < 80 and min(over["px"][2]) > 200, over
    assert f"170 N at 100 mm, {100 * (170 / over['at'] - 1):+.1f}".replace("-", "−") in read["F"] and "measured" in read["F"], read["F"]
    # past 103 mm the pull goes on in the timeline's latch phase: the 120 mm reading gets its difference too (STRETCH-ON)
    assert over["at"] < over["at120"] < over["full"], over
    assert f"200 N at 120 mm, letting down, {100 * (200 / over['at120'] - 1):+.1f}".replace("-", "−") in read["F"], read["F"]
    assert read["F"].count("% from the page's pull curve, string on the hooks") == 3, read["F"]
    assert "92 N" in read["hand"] and "43.2 m/s" in read["v"]
    assert "154, 190, 250 and 400 gr" in odd and "no bolt" in dry and "222.5 kN" in cord and "changed" in old


def _save(c, p: Path) -> None:
    import base64

    p.parent.mkdir(parents=True, exist_ok=True)
    c.js("new Promise((r) => requestAnimationFrame(() => requestAnimationFrame(() => r(true))))")
    p.write_bytes(base64.b64decode(c.call("Page.captureScreenshot", format="png")["data"]))


def _shots(c, d: Path) -> None:
    _save(c, d / "before.png")
    c.js("document.querySelector('#ws-readouts .ro[data-k=\"F\"]').click(); true")
    _save(c, d / "after_force.png")
    c.js("document.querySelector('#ws-readouts .ro[data-k=\"v\"]').click(); true")
    _save(c, d / "after_speed.png")
    c.js("document.body.click(); true")
