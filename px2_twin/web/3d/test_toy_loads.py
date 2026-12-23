"""TOY-LOADS (Play mode, Gabriel 12-14): effort colours, effort rows and their markers evaluated live from the loads Play
holds (toy/loads.js). Model against model, every reference computed here (no number pinned):

1. the page's row evaluation (toy/loads.js: sampleLoads, rowValue, evaluate) fed each timeline sample's loads
   reproduces the server's effort block (effort_timeline.effort_block: samples[i], sample_rows[i]) at EVERY sample of
   p2_sized and p2_pick_strbal (and p2_sized's dry fire): every part's u, governing row, stress, allowable, display u and
   why; every row's u, stress, load value, display u; 1e-9 relative. Rows that never answer on a sample (cases and
   point-result rows) stay unanswered. Python spot-checks the page's row values with px2_twin.effort.row_value;
2. which rows apply comes from the contact state (loads.js stateOfSample + applies), never a phase name, and picks the
   server's rows (effort_timeline.placement on px2_twin.effort.all_rows) at every timeline sample;
3. in Play (p2_sized), at rest, lever held at half draw, lever in free flight, cocked, trigger pulled, shot running and
   after it: the part colours, the Effort legend list, the part tree tags and the part panel follow the live block,
   in mode now and peak since reset; no-model and no-value greys as the timeline's; the loads fed in each regime are
   the ones loads.js PLAY_LOADS states (none of a model that does not produce it; stand-ins marked ≈); the page's
   live rows equal px2_twin.effort.row_value on the loads the page holds;
4. the first carriage-string contact never does the plate peaks' seconds of work on the page's main thread, with their
   worker late or failing (PLAY-CONTACT-FREEZE);
5. with the trigger still, the nut-sear and sear-trigger loads are the larger of the pack's pull and return senses, at
   every trigger pack row up to the break (TOY-LOADS-MAX);
6. Play's force arrows are the timeline's at the same state, "Load bolt" slides the bolt in under the hold arm without
   entering a part (PLAY-LOAD-FORCES).
"""

from __future__ import annotations

import json
import math
import os
import re
import sys
import time
import urllib.request
from pathlib import Path

import pytest

V3D = Path(__file__).resolve().parent
REPO = V3D.parents[2]
TOY = V3D / "toy"
sys.path.insert(0, str(REPO))
sys.path.insert(0, str(V3D / "checks"))
from browser_life import Headless  # noqa: E402
from browser_flags import gpu_flags  # noqa: E402
from headless_dump import wait_build  # noqa: E402
from play_contact_probe import main_tasks, trace_start, trace_stop, worker_js  # noqa: E402
from render_checks import BROWSERS, QUIET_FLAGS  # noqa: E402

BROWSER = os.environ.get("PX2_BROWSER") or next((b for b in BROWSERS if Path(b).exists()), None)
GPU = gpu_flags("--no-proxy-server")  # PX2_WEBGL: the graphics card, SwiftShader where there is none
BUILD = "p2_sized"
PAGE = f"/web/3d/ws_v/a/index.html?build={BUILD}&nodense=1&shadows=0&play=1"
READY = "document.body && document.body.dataset.vaReady === '1' && window.PX2V && PX2V.ready && PX2V.toy && PX2V.toy.on"
REL = 1e-9
PACK_TIMEOUT_S = 1700
BOW = {"Tp_N", "Ts_N", "axle_N", "clamp_N", "limb_strain_pct"}


# ---------------------------------------------------------------------------------------------- static
def test_loads_file_is_pure():
    code = "\n".join(re.sub(r"//.*", "", ln) for ln in (TOY / "loads.js").read_text(encoding="utf-8").splitlines())
    code = re.sub(r"`[^`]*`|\"[^\"\n]*\"", '""', code)  # words inside strings (the tables' own text) are not code
    assert not re.findall(r"^\s*import\b|\bimport\(", code, re.M)
    for word in ("document", "window", "THREE", "requestAnimationFrame", "performance", "Date", "Math.random", "fetch"):
        assert not re.search(rf"\b{re.escape(word)}\b", code), f"loads.js uses {word}"


def test_default_page_requests_no_loads_file():
    """Only Play's mode.js (imported when Play is entered) imports loads.js; the default page's files do not."""
    for f in (V3D / "viewer.js", V3D / "ws_v" / "a" / "index.html", V3D / "effort.js"):
        code = "\n".join(re.sub(r"//.*", "", ln) for ln in f.read_text(encoding="utf-8").splitlines())
        assert not re.search(r"(from\s+|import\(\s*|src=)[\"'][^\"']*loads\.js", code), f
    assert re.search(r"from \"\./loads\.js\"", (TOY / "mode.js").read_text(encoding="utf-8"))


def test_name_map_is_the_servers():
    from px2_twin.twin.effort_timeline import NAME_MAP

    src = (TOY / "loads.js").read_text(encoding="utf-8")
    block = src.split("export const NAME_MAP = [", 1)[1].split("];", 1)[0]
    js = [tuple(json.loads("[" + m + "]")) for m in re.findall(r"\[([^\[\]]+)\]", block)]
    assert js == [t[:4] for t in NAME_MAP]


# ---------------------------------------------------------------------------------------------- helpers
def _get(base: str, path: str, timeout: float = PACK_TIMEOUT_S) -> bytes:
    t0 = time.time()
    while True:
        with urllib.request.urlopen(f"{base}{path}", timeout=timeout) as r:
            if r.status == 202:
                if time.time() - t0 > timeout:
                    raise TimeoutError(path)
                time.sleep(2)
                continue
            assert r.status == 200, (path, r.status)
            return r.read()


def _rel(a, b) -> float:
    if a is None or b is None:
        return 0.0 if a is None and b is None else math.inf
    if a == b:
        return 0.0
    return abs(a - b) / max(abs(a), abs(b), 1e-300)


# The page: loads.js over every sample of the answer the viewer asks for (cycle.js loadTwinTimeline), compared in the
# page against that answer's own effort block, field by field; the per-sample rows picked, the contact states and the
# page's row values at a few samples returned for the checks done here in Python.
TIMELINE_JS = r"""(async (req, spot) => {
  const C = await import('/web/3d/cycle.js');
  const M = await import('/web/3d/toy/loads.js');
  const p = await C.loadTwinTimeline(req);
  const E = p.effort;
  const W = M.latchWindow(p.samples.filter((s) => s.phase === 'stow').at(-1));
  const rel = (a, b) => (a === null || a === undefined || b === null || b === undefined) ? ((a ?? null) === (b ?? null) ? 0 : Infinity)
    : a === b ? 0 : Math.abs(a - b) / Math.max(Math.abs(a), Math.abs(b), 1e-300);
  const worst = { u: 0, stress: 0, load_value: 0, u_display: 0 };
  const bad = [];
  const on = [], states = [], spots = {};
  const never = new Set(E.rows.filter((r) => M.rowGroup(r) === 'never').map((r) => r.id));
  let nRows = 0, nParts = 0, neverAnswered = 0;
  for (let i = 0; i < p.samples.length; i++) {
    const s = p.samples[i];
    const st = M.stateOfSample(s, W);
    const pred = M.rowsOn(st);
    const res = M.evaluate(E, M.sampleLoads(s), pred);
    on.push(E.rows.filter(pred).map((r) => r.id).sort());
    states.push({ i, phase: s.phase, segment: s.segment, ...st });
    const se = E.samples[i], sr = E.sample_rows[i];
    for (const part of E.parts) {
      const a = res.eff[part], b = se[part];
      nParts++;
      for (const k of ['u', 'stress', 'u_display']) { const r = rel(a[k], b[k]); if (r > worst[k]) worst[k] = r; if (r > 1e-9) bad.push([i, part, k, a[k], b[k]]); }
      for (const k of ['row', 'allowable', 'why', 'load', 'display_allowable']) if ((a[k] ?? null) !== (b[k] ?? null)) bad.push([i, part, k, a[k] ?? null, b[k] ?? null]);
    }
    const ka = Object.keys(res.rows).sort(), kb = Object.keys(sr).sort();
    if (JSON.stringify(ka) !== JSON.stringify(kb)) bad.push([i, 'rows', 'ids', ka.filter((x) => !kb.includes(x)), kb.filter((x) => !ka.includes(x))]);
    for (const id of kb) {
      nRows++;
      const a = res.rows[id] || {}, b = sr[id];
      for (const k of ['u', 'stress', 'load_value', 'u_display']) { const r = rel(a[k], b[k]); if (r > worst[k]) worst[k] = r; if (r > 1e-9) bad.push([i, id, k, a[k], b[k]]); }
    }
    for (const id of ka) if (never.has(id)) neverAnswered++;
    if (spot.includes(i)) spots[i] = { loads: Object.fromEntries(Object.entries(M.sampleLoads(s)).map(([k, v]) => [k, v.value])), rows: res.rows };
  }
  const nameMap = JSON.stringify(E.name_map.map((m) => [m.load, m.kind, m.id, m.field])) === JSON.stringify(M.NAME_MAP);
  return { n: p.samples.length, W, worst, bad: bad.slice(0, 40), nBad: bad.length, nRows, nParts, on, states, spots, neverAnswered,
           nNever: never.size, nameMap, build: req.build };
})(%REQ%, %SPOT%)"""


def _timeline_check(c, req: dict) -> dict:
    from px2_twin.effort import all_rows, row_value
    from px2_twin.twin.effort_timeline import answers, placement

    spot = [0, 60, 100, 135, 160, 195, 210, 225]
    got = c.js(TIMELINE_JS.replace("%REQ%", json.dumps(req)).replace("%SPOT%", json.dumps(spot)))
    rows = {r["id"]: r for r in all_rows()}
    # 2. the contact state picks the server's rows at every sample
    gate_bad = []
    for st, on in zip(got["states"], got["on"]):
        ref = sorted(rid for rid, r in rows.items() if st["phase"] in placement(r)[0] and answers(r, bool(req.get("dry_fire"))))
        if on != ref:
            gate_bad.append((st["i"], st["phase"], sorted(set(on) ^ set(ref))))
    # Python's own row_value on the page's loads at a few samples
    spot_bad = []
    for i, sp in got["spots"].items():
        for rid, v in sp["rows"].items():
            ref = row_value(rows[rid], sp["loads"])
            for k in ("u", "stress", "load_value"):
                if _rel(v.get(k), ref[k]) > REL:
                    spot_bad.append((i, rid, k, v.get(k), ref[k]))
    got["gate_bad"] = gate_bad
    got["spot_bad"] = spot_bad
    return got


# The Play states. Each returns what the page shows and holds: the live block (toy.effort()), the legend list, the tree
# tags, the 3D colours, the selected part's panel rows, in both modes.
READ_JS = r"""((sel) => {
  const t = PX2V.toy, S = PX2V.S;
  const eff = t.effort();
  const legend = {};
  document.querySelectorAll('#effort-legend .ef-list li').forEach((li) => (legend[li.dataset.part] = li.dataset.u === '' ? null : Number(li.dataset.u)));
  const tree = {};
  document.querySelectorAll('#tree li').forEach((li) => { const m = li.querySelector('.efmark'); if (m) tree[li.dataset.node] = { text: m.textContent, u: m.dataset.u === '' ? null : Number(m.dataset.u), kind: m.className.replace('efmark ', '') }; });
  const st = S.effort.state;
  const col = {};
  for (const p of S.parts) col[p.node] = '#' + p.mesh.material.color.getHexString();
  const panel = {};
  document.querySelectorAll('#effort-panel .ef-row').forEach((r) => (panel[r.dataset.row] = r.dataset.u === '' ? null : Number(r.dataset.u)));
  const marks = document.querySelectorAll('#effort-legend .ef-mk').length;
  const byNode = Object.fromEntries(Object.entries(S.effort.byNode).map(([n, m]) => [n, m.parts]));
  return { eff, legend, tree, state: JSON.parse(JSON.stringify(st)), col, panel, marks, byNode, mode: S.effort.mode, live: !!S.effort.live,
           head: document.querySelector('#effort-panel .ef-head')?.textContent || null, selected: S.selected };
})()"""

COLOUR_JS = r"""(async (pairs) => {
  const M = await import('/web/3d/effort.js');
  return pairs.map(([u]) => (u === null ? M.NO_VALUE : M.effortColour(u)));
})(%PAIRS%)"""


def _play_state_check(c, name: str, rd: dict, rows: dict, colour_of) -> list[str]:
    """What the page shows equals the live block; the live rows equal row_value on the page's own loads."""
    from px2_twin.effort import row_value

    errs = []
    eff = rd["eff"]
    blk = eff["peaks"] if rd["mode"] == "peak" else eff["now"]
    loads = {k: v["value"] for k, v in eff["loads"].items()}
    if rd["mode"] == "now":
        for rid, v in eff["rows"].items():
            ref = row_value(rows[rid], loads)
            for k in ("u", "stress", "load_value"):
                if _rel(v.get(k), ref[k]) > REL:
                    errs.append(f"{name}: row {rid} {k} {v.get(k)} != row_value {ref[k]}")
        for part, e in eff["now"].items():  # every applying row with no load is not in rows (grey, never zero)
            if e["u"] is None:
                assert e["why"] in ("load", "phase"), (name, part, e)
    for part, u in rd["legend"].items():
        e = blk.get(part) or {}
        if _rel(u, e.get("u")) > 1e-12:
            errs.append(f"{name}: legend {part} {u} != live {e.get('u')}")
    for node, parts in rd["byNode"].items():
        st = rd["state"].get(node)
        tr = rd["tree"].get(node)
        if not parts:
            if not st or st["kind"] != "no_model" or (tr and tr["text"] != "no model"):
                errs.append(f"{name}: {node} should be 'no model': {st} {tr}")
            continue
        es = [(p, blk.get(p) or {}) for p in parts]
        es = [(p, e) for p, e in es if isinstance(e.get("u"), (int, float))]
        if not es:
            if st["kind"] != "none" or (tr and tr["text"] != "no value here") or rd["col"][node] != colour_of(None):
                errs.append(f"{name}: {node} should be 'no value here' grey: {st} {tr} {rd['col'][node]}")
            continue
        p, e = max(es, key=lambda pe: pe[1]["u"])
        uc = e.get("u_display", e["u"]) if e.get("u_display") is not None else e["u"]
        want_tag = f"u {e['u']:.2f}" + (" ≈" if e.get("marked") else "")
        if st["kind"] != "value" or abs(st["u"] - e["u"]) > 1e-12 or st["tag"] != want_tag:
            errs.append(f"{name}: {node} state {st} != {p} {e['u']} {want_tag}")
        # the tag's text (its data-u is rewritten only when the text changes, as on the timeline: updateSample)
        if tr and tr["text"] != want_tag:
            errs.append(f"{name}: tree {node} {tr} != {want_tag}")
        if rd["col"][node] != colour_of(uc):
            errs.append(f"{name}: colour {node} {rd['col'][node]} != {colour_of(uc)} (u {uc})")
    return errs


@pytest.mark.skipif(BROWSER is None, reason="no Edge/Chrome for the headless test")
def test_toy_loads(twin_server):
    from px2_twin.effort import all_rows
    from px2_twin.twin.service import SERVICE  # noqa: F401  (the server is the twin_server process)

    base = twin_server
    wait_build(base, "p2_pick_strbal")
    info = json.loads(_get(base, f"/api/twin/run_info?build={BUILD}"))
    ea = float(info["ea_kN"]["default"])
    for part in ("cocking", "lever", "latch", "bolt_rail", "trigger", "trigger_loads"):
        _get(base, f"/api/twin/toy_pack?build={BUILD}&part={part}")
    _get(base, f"/api/twin/toy_pack?build={BUILD}&part=shot&bolt_gr=250&ea_kN={ea}")
    rows = {r["id"]: r for r in all_rows()}
    report: dict = {}
    hb = Headless(BROWSER, 1600, 1000, GPU, QUIET_FLAGS, tag="px2toyld_")
    try:
        c = hb.page()
        c.call("Page.enable")
        c.call("Runtime.enable")
        c.keep_visible()
        # ---------------------------------------------------- 1 + 2. every timeline sample, two builds and a dry fire
        c.goto(f"{base}/web/3d/toy/core_test.html")
        c.wait("document.getElementById('result') !== null", 60)
        # the viewer's own request (cycle.js loadTwinTimeline + TWIN_RINGDOWN, as viewer.js asks)
        for req in ({"build": BUILD, "ringdown": True}, {"build": "p2_pick_strbal", "ringdown": True},
                    {"build": BUILD, "dry_fire": True, "ringdown": True}):
            g = _timeline_check(c, req)
            key = req["build"] + ("_dry" if req.get("dry_fire") else "")
            report[key] = {k: g[k] for k in ("n", "W", "worst", "nBad", "bad", "nRows", "nParts", "gate_bad", "spot_bad", "neverAnswered", "nNever", "nameMap")}
            report[key]["state_table"] = sorted({(s["phase"], s["holder"], s["latch"], s["inWindow"], s["nutHolds"], s["pulled"], s["shot"], s["dry"]) for s in g["states"]})

        # ---------------------------------------------------- 3 + 4. Play
        c.goto(f"{base}{PAGE}")
        c.wait(READY, 600)
        c.js("PX2V.toy.pause(true); PX2V.toy.queueDraw(true); document.body.classList.add('open-left', 'open-right')")
        assert c.js("PX2V.S.effortOn === true"), "effort colours are not on in Play"
        colours = {}

        def colour_of(u):
            if u not in colours:
                colours[u] = c.js(COLOUR_JS.replace("%PAIRS%", json.dumps([[u]])))[0]
            return colours[u]

        play: dict = {}
        errs: list[str] = []

        def read(name, sel=None, frames=(0.1,)):
            for dt in frames:
                c.js(f"PX2V.toy.frame({dt})")
            c.js("PX2V.toy.frame(0.1)")  # one more read-out tick: the block of the last state is drawn
            out = {}
            for mode in ("now", "peak"):
                c.js(f"document.querySelector('input[name=ef-mode][value={mode}]').click()")
                out[mode] = c.js(READ_JS)
                errs.extend(_play_state_check(c, f"{name}/{mode}", out[mode], rows, colour_of))
            c.js("document.querySelector('input[name=ef-mode][value=now]').click()")
            play[name] = {"regime": out["now"]["eff"]["regime"], "state": out["now"]["eff"]["state"],
                          "loads": {k: {"value": v["value"], "mark": bool(v.get("mark")), "basis": v.get("basis")} for k, v in out["now"]["eff"]["loads"].items()},
                          "n_value_parts": sum(1 for e in out["now"]["eff"]["now"].values() if e["u"] is not None),
                          "n_peak_parts": len(out["peak"]["eff"]["peaks"]), "panel": out["now"]["panel"], "head": out["now"]["head"],
                          "marks": out["now"]["marks"], "live": out["now"]["live"],
                          "governing_since_reset": out["now"]["eff"]["governing"] and {k: out["now"]["eff"]["governing"][k] for k in ("part", "u", "row")}}
            return out

        # select a midarm part (cocking rows) for the panel: its tree name click
        sel = c.js("""(() => { const S = PX2V.S; const n = Object.keys(S.effort.byNode).find((k) => (S.effort.byNode[k].parts || []).includes('midarm'));
                       const li = [...document.querySelectorAll('#tree li')].find((x) => x.dataset.node === n); li?.querySelector('.pname')?.click(); return n || null; })()""")
        c.js("PX2V.toy.reset('rest')")
        read("rest")
        c.js("PX2V.toy.reset('half_draw')")
        read("half_draw_held", frames=(1 / 60,) * 6)
        c.js("PX2V.toy.release('lever')")
        read("lever_free_flight", frames=(1 / 60,) * 4)
        play["lever_free_flight"]["lever"] = c.js("(() => { const p = PX2V.toy.state().parts.lever; return { held: p.held, x: p.x, v: p.v }; })()")
        c.js("PX2V.toy.reset('cocked')")
        read("cocked")
        c.js("PX2V.toy.grab('trigger')")
        for k in range(30):
            c.js("PX2V.toy.frame(1/60, null, 2.0)")
        read("trigger_held_2deg")
        # fire with a 250 gr bolt (its pack served above): the shot replayed
        c.js("""(async () => { const t = PX2V.toy; t.release('trigger'); t.reset('cocked'); t.frame(0); t.selectBolt(250); t.loadBolt();
                 const k = t.shot().loaded.key; const w = t.shotWait(k); if (w) await w; t.frame(1/60); t.grab('trigger');
                 for (let j = 1; j <= 40 && !t.fired(); j++) t.frame(1/60, null, 4.2 * j / 40); t.release('trigger'); return t.fired() !== null; })()""")
        read("shot_running", frames=(1 / 60,) * 8)
        play["shot_running"]["shot"] = c.js("(() => { const s = PX2V.toy.shot(); return { phase: s.run && s.run.phase, t: s.run && s.run.t }; })()")
        c.js("PX2V.toy.shotCtl.slow0 = 1 / 100")  # the ring-down runs at the shot's own factor (PLAY-RING-SETTLE): 14 s here, not 55
        for k in range(40):  # ten frames per call (one render each call)
            if c.js("(() => { for (let j = 0; j < 10; j++) { PX2V.toy.frame(0.05); const s = PX2V.toy.shot(); if (!s.run || s.run.phase !== 'run') return true; } return false; })()"):
                break
        read("after_shot_run")
        play["after_shot_run"]["shot"] = c.js("(() => { const s = PX2V.toy.shot(); return { phase: s.run && s.run.phase, t: s.run && s.run.t }; })()")
        report["play"] = play
        report["play_selected"] = sel
        report["play_errors"] = errs[:40]
        report["console"] = c.js("(window.PX2V && PX2V.consoleErrors) ? PX2V.consoleErrors.slice(0, 10) : []")
    finally:
        hb.close()
    out = REPO / "audit_out" / "toy_loads_report.json"
    out.parent.mkdir(exist_ok=True)
    out.write_text(json.dumps(report, indent=1, default=str), encoding="utf-8", newline="\n")

    # 1 + 2
    for key in (BUILD, "p2_pick_strbal", f"{BUILD}_dry"):
        r = report[key]
        assert r["nameMap"], key
        assert r["nBad"] == 0, (key, r["bad"])
        assert max(r["worst"].values()) <= REL, (key, r["worst"])
        assert r["gate_bad"] == [], (key, r["gate_bad"][:5])
        assert r["spot_bad"] == [], (key, r["spot_bad"][:5])
        assert r["neverAnswered"] == 0 and r["nNever"] > 0, key
        assert r["nRows"] > 1000 and r["nParts"] > 1000, key
    # 3. the displays follow the live block, both modes
    assert report["play_errors"] == [], report["play_errors"]
    P = report["play"]
    assert all(v["live"] for v in P.values())
    # 4. the loads fed per regime (loads.js PLAY_LOADS)
    L = {k: set(v["loads"]) for k, v in P.items()}
    mk = {k: {n for n, x in v["loads"].items() if x["mark"]} for k, v in P.items()}
    assert L["rest"] == BOW, L["rest"]
    assert L["half_draw_held"] == BOW | {"hook_N", "hand_N", "midarm_N", "slot_front_N", "slot_rear_N"}, L["half_draw_held"]
    assert mk["half_draw_held"] == {"midarm_N", "slot_front_N", "slot_rear_N"}, mk["half_draw_held"]
    fl = P["lever_free_flight"]
    assert fl["lever"]["held"] is False and fl["lever"]["v"] != 0, fl["lever"]
    assert fl["state"]["holder"] == "hooks", fl["state"]
    assert L["lever_free_flight"] == BOW | {"hook_N"}, L["lever_free_flight"]  # no hand, midarm or slot force: the model gives none
    assert mk["lever_free_flight"] == BOW | {"hook_N"}, mk["lever_free_flight"]
    assert L["cocked"] == BOW | {"nut_string_N", "N_ns_N", "N_st_N"} and mk["cocked"] == set(), (L["cocked"], mk["cocked"])
    assert P["cocked"]["state"]["latch"] == "latched" and not P["cocked"]["state"]["pulled"]
    assert P["trigger_held_2deg"]["state"]["pulled"] and {"N_ns_N", "N_st_N"} <= L["trigger_held_2deg"]
    sr = P["shot_running"]
    assert sr["shot"]["phase"] == "run" and sr["state"]["shot"] and sr["state"]["holder"] == "free", sr
    assert L["shot_running"] == BOW and mk["shot_running"] == set(), L["shot_running"]
    # the peak since reset includes the shot's run maxima once passed (the server's point result)
    assert P["after_shot_run"]["n_peak_parts"] >= P["shot_running"]["n_value_parts"]
    # the panel of the selected midarm part: rows with a value while held, none in free flight
    assert any(v is not None for v in P["half_draw_held"]["panel"].values()), P["half_draw_held"]["panel"]
    assert all(v is None for v in P["lever_free_flight"]["panel"].values()), P["lever_free_flight"]["panel"]


# ---------------------------------------------------------------------------------------------- the trigger still
# TOY-LOADS-MAX: Play put at every trigger angle, still (w 0), then moving each way; the loads it feeds the rows.
STILL_JS = r"""((xs) => {
  const t = PX2V.toy, D = Math.PI / 180;
  t.reset('cocked');
  const at = (x, w) => {
    Object.assign(t.tcore.state.parts.trigger, { phi: x * D, x, w: w * D, v: w, held: true, target: x * D, ramp: null });
    t.tcore.prev = JSON.parse(JSON.stringify(t.tcore.state));
    t.tstep(0); // no step: drawn as it is
    const e = t.effort(), g = (k) => ({ value: e.loads[k]?.value ?? null, mark: e.loads[k]?.mark ?? null });
    return { regime: e.regime, ns: g('N_ns_N'), st: g('N_st_N'), u: Math.max(...Object.values(e.now).map((p) => p.u ?? 0)),
             dowel: e.rows.release_dowel_bending?.u ?? null };
  };
  const out = xs.map((x) => ({ x, still: at(x, 0), pull: at(x, 1), ret: at(x, -1) }));
  t.reset('cocked');
  t.grab('trigger');
  for (let k = 0; k < 30; k++) t.frame(1 / 60, null, 2.0);
  const p = t.trig(), e = t.effort();
  return { rows: out, hand: { x: p.x, w: p.w, held: p.held, ns: e.loads.N_ns_N, st: e.loads.N_st_N } };
})(%XS%)"""


@pytest.mark.skipif(BROWSER is None, reason="no Edge/Chrome for the headless test")
def test_trigger_still_loads_are_the_larger_sense(twin_server):
    base = twin_server
    tp, lp = (json.loads(_get(base, f"/api/twin/toy_pack?build={BUILD}&part={part}")) for part in ("trigger", "trigger_loads"))
    for part in ("cocking", "lever", "latch", "bolt_rail"):
        _get(base, f"/api/twin/toy_pack?build={BUILD}&part={part}")
    m = tp["manifest"]
    F = m["string_force_N"]
    brk = next(b["sim_break_deg"] for b in m["breaks"] if b["F_N"] == F)
    ref = []  # every pack row up to the break: angle, then (nut-sear, sear-trigger) in each sense, from the pack's own columns
    for k, sg in enumerate(m["segments"]):
        t, ld = tp["tables"][sg["table"]], lp["tables"][sg["table"]]["columns"]
        c = {n: v["values"] for n, v in t["columns"].items()}
        for i, x in enumerate(t["x"]["values"]):
            if x >= brk or (k + 1 < len(m["segments"]) and x >= sg["hi_deg"]):  # a shared end is the next segment's first row
                continue
            ref.append((x, *((ld[f"{s}_nns"]["values"][i] * F, max(c[f"{s}_nst0_N"][i] + c[f"{s}_nst1"][i] * F, 0.0)) for s in ("pull", "return"))))
    assert len(ref) > 200, len(ref)
    hb = Headless(BROWSER, 1200, 800, GPU, QUIET_FLAGS, tag="px2toyst_")
    try:
        c = hb.page()
        c.call("Page.enable")
        c.call("Runtime.enable")
        c.keep_visible()
        c.goto(f"{base}{PAGE}")
        c.wait(READY, 600)
        c.js("PX2V.toy.pause(true); PX2V.toy.queueDraw(true)")
        got = c.js(STILL_JS.replace("%XS%", json.dumps([r[0] for r in ref])))
    finally:
        hb.close()
    out = REPO / "audit_out" / "toy_trigger_still.json"
    out.parent.mkdir(exist_ok=True)
    out.write_text(json.dumps({"F_N": F, "break_deg": brk, "ref": ref, **got}, indent=1), encoding="utf-8", newline="\n")
    assert len(got["rows"]) == len(ref)
    bad, higher = [], {"ns": 0, "st": 0}
    for g, (x, pull, ret) in zip(got["rows"], ref):
        for j, k in enumerate(("ns", "st")):
            want = {"still": max(pull[j], ret[j]), "pull": pull[j], "ret": ret[j]}
            higher[k] += ret[j] > pull[j] * 1.05
            for state, w in want.items():
                v = g[state][k]
                if _rel(v["value"], w) > REL or bool(v["mark"]) != (state == "still"):
                    bad.append((x, k, state, v, w))
    assert not bad, (len(bad), bad[:6])
    assert min(higher.values()) > 50, higher  # the return sense is the larger one on many rows of each contact
    # held by the finger in Play's own loop: still, so the same bound
    h = got["hand"]
    assert h["held"] and h["w"] == 0 and abs(h["x"] - 2.0) < 0.2, h
    assert h["ns"]["mark"] and h["st"]["mark"] and "(return)" in h["ns"]["source"] and "(pull)" in h["st"]["source"], h


# ---------------------------------------------------------------------------------------------- the first contact
# PLAY-CONTACT-FREEZE (Gabriel 12-21, "In play mode first contact between carriage and string results in a freeze"): the
# live peaks of the moving plate fields need candidate vertices, seconds of work. With the worker that prepares them held
# back, and with one that never works, the pull through the contact must not do that work on the page's main thread, the
# peak says it is being prepared (no number, not the reference field's), and the candidates and peaks that arrive are the
# synchronous build's to the bit.
FE_PAGE = PAGE + "&fe=1"
CONTACT_FRAME_MS = 100.0  # the display rule (spec): the longest frame at the first contact
PULL_FRAMES = 24
CONTACT_JS = r"""window.__pc = (() => {
  const V = PX2V, t = V.toy, fe = V.S.feStress;
  const fields = () => fe.catalog.fields.filter((f) => f.scaling?.mode === 'moving');
  const loaded = () => fields().length > 0 && fields().every((f) => fe.shownData(f)?.moving?.tex);
  const read = () => fields().map((f) => {
    const e = fe.live?.scales.fields[f.id]?.samples?.[0], st = fe.state[f.part];
    return { id: f.id, pins: e?.pins?.length || 0, u: e?.u_peak_live ?? null, pending: !!e?.peak_pending, reason: e?.reason ?? null, built: !!fe.shownData(f)?.moving?._cand,
      state: st?.summary?.id === f.id ? { kind: st.kind, mode: st.feMode, uLive: st.uLive ?? null } : null,
      legend: document.querySelector(`#effort-legend li[data-fe-id="${f.id}"] .v`)?.textContent ?? null };
  });
  // the candidates and the peak of every record against a synchronous build on the same data, made here
  const compare = async () => {
    const F = await import('/web/3d/toy/fe_live.js'), M = await import('/web/3d/fe_moving_math.js');
    const refs = new Map(), out = [];
    for (const f of fields()) {
      const fd = fe.shownData(f), mv = fd.moving, e = fe.live.scales.fields[f.id].samples[0];
      if (!refs.has(mv)) { const c = { ...mv, _cand: null }; F.mvCandidates(c, fd.flags, f.scaling, M.mvLines, M.mvU); refs.set(mv, c); }
      const ref = refs.get(mv);
      const bits = (c) => c.lines.map((L) => [L.v, [...L.c], L.chunks.map((k) => [k.j0, [...k.f]])]);
      out.push({ id: f.id, n: ref._cand.n, same: mv._cand.n === ref._cand.n && mv._cand.probes === ref._cand.probes && JSON.stringify(bits(mv._cand)) === JSON.stringify(bits(ref._cand)),
        u: e.u_peak_live, uRef: e.pins?.length ? F.pyRound(F.mvPeak(ref, fd.flags, f.scaling, e.pins, M.mvLines, M.mvU), 4) : null });
    }
    return out;
  };
  return { loaded, read, compare };
})(), true"""


def _script_ms(c) -> float:
    """The CPU time the main thread of the page has used so far, in ms."""
    ms = {m["name"]: m["value"] for m in c.call("Performance.getMetrics")["metrics"]}
    return 1e3 * ms["ThreadTime"]


def _first_contact(c, base: str, worker: str) -> dict:
    """A fresh Play page with the candidate worker held back or broken, pulled through the first contact."""
    c.call("Page.enable")
    c.call("Runtime.enable")
    c.call("Performance.setTimeDomain", timeDomain="threadTicks")
    c.call("Performance.enable")
    c.keep_visible()
    c.call("Page.addScriptToEvaluateOnNewDocument", source=worker_js(worker))
    c.goto(f"{base}{FE_PAGE}")
    c.wait(READY, 600)
    c.js("PX2V.toy.pause(true); PX2V.toy.queueDraw(true); document.body.classList.add('open-left', 'open-right')")
    c.js(CONTACT_JS)
    c.js("PX2V.toy.reset('rest')")
    for _ in range(1200):  # the fields land asynchronously, a frame asks for what it shows
        c.js("PX2V.toy.frame(0.05)")
        if c.js("__pc.loaded()"):
            break
        time.sleep(0.25)
    assert c.js("__pc.loaded()"), "the moving fields did not load"
    if worker == "hold":  # however long the pull takes on a busy PC, the held worker is not given up during it
        c.js("PX2V.toy.cand && (PX2V.toy.cand.waitMs = 1e9)")
    c.js("PX2V.toy.grab('lever')")
    # Play's frame, timed twice: its length by the clock and the script's CPU time around the call. The first also counts
    # other programs' turns on a busy PC, the second also the page's other tasks (a field landing): the frame's own work is
    # below both, so the smaller one is compared
    out: dict = {"frames": [], "wall": [], "cpu": [], "contact_deg": None}
    for k in range(1, PULL_FRAMES + 1):  # 0 to 45 deg
        t0 = _script_ms(c)
        wall = c.js(f"(() => {{ const t0 = performance.now(); PX2V.toy.frame(1/20, {45.0 * k / PULL_FRAMES}); return performance.now() - t0; }})()")
        cpu = _script_ms(c) - t0
        out["wall"].append(wall)
        out["cpu"].append(cpu)
        out["frames"].append(min(wall, cpu))
        if out["contact_deg"] is None and c.js("PX2V.toy.state().parts.latch.holder") == "hooks":
            out["contact_deg"] = c.js("PX2V.toy.state().parts.lever.x")
    c.js("for (let j = 0; j < 12; j++) PX2V.toy.frame(1/60, 45)")  # past a read-out tick: the legend is written
    out["at_contact"] = c.js("__pc.read()")
    return out


# PLAY-FIRST-PULL-SMOOTH: the loading work that lands during the first pull (the candidate worker's copy of a record, the
# closed-mesh check of a new display mesh, the moving textures) in steps, never one long one. Judged on the processor
# time of each task of the page's main thread (the browser's trace), not on the clock: other programs' turns do not
# count. The test drives Play's frames itself, so the loading tasks stand alone; its own calls are left out.
STEP_CPU_MS = 50.0
# the moving textures on the graphics card, read back, against the data they were made from, and that data against the files
UPLOAD_JS = r"""(async () => {
  const V = PX2V, R = V.S.looks.renderer, gl = R.getContext(), fe = V.S.feStress, out = [];
  gl.getExtension('EXT_color_buffer_float'); gl.getExtension('EXT_color_buffer_half_float');
  const seen = new Set();
  for (const f of fe.catalog.fields.filter((f) => f.scaling?.mode === 'moving')) {
    const mv = fe.shownData(f).moving;
    if (seen.has(mv)) continue;
    seen.add(mv);
    const U = f.moving_urls;
    for (const [k, urls] of [['coarse', [U.coarse, U.coarse2]], ['fine', [U.fine, U.fine2]]]) {
      const tex = mv.tex[k].tex, { data, width: w, height: h } = tex.image;
      const files = await Promise.all(urls.filter(Boolean).map(async (u) => new Uint8Array(await (await fetch(u)).arrayBuffer())));
      const m = mv.meta, used = (k === 'coarse' ? m.n_vertices * 2 * m.n_coarse : m.n_rows * 2 * m.window) * 8;
      const d8 = new Uint8Array(data.buffer, data.byteOffset, data.byteLength);
      let badFile = 0, badCard = 0, at = 0;
      for (const b of files) { for (let i = 0; i < b.length && at < used; i++, at++) if (b[i] !== d8[at]) badFile++; }
      const fb = gl.createFramebuffer(), got = new Uint16Array(4 * w * h);
      gl.bindFramebuffer(gl.FRAMEBUFFER, fb);
      gl.framebufferTexture2D(gl.FRAMEBUFFER, gl.COLOR_ATTACHMENT0, gl.TEXTURE_2D, R.properties.get(tex).__webglTexture, 0);
      gl.pixelStorei(gl.PACK_ALIGNMENT, 1);
      gl.readPixels(0, 0, w, h, gl.RGBA, gl.HALF_FLOAT, got);
      const err = gl.getError();
      for (let i = 0; i < got.length; i++) if (got[i] !== data[i]) badCard++;
      gl.deleteFramebuffer(fb);
      R.resetState();
      out.push({ id: f.id, k, w, h, compared: at, used, badFile, badCard, err, uploaded: mv.uploaded });
    }
  }
  return out;
})()"""


# the 2D windows: drawn once in a frame with a read-out tick (they were drawn twice), and in Play's running loop, with every
# frame made longer than the room the page gives itself, at most one frame late and never left behind the last frame
WINDOWS_JS = r"""(async () => {
  const V = PX2V, t = V.toy, hooks = V.S.hooks.live, fe = V.S.feStress, calls = [];
  let painted = 0; // Play frames that painted (the running loop)
  const spy = (p) => { if (p) calls.push([painted, p.samples[0].poses.lever.angle_deg]); };
  hooks.push(spy);
  const out = { tick: [] };
  for (let k = 0; k < 6; k++) { const n = calls.length, tk = t.ticks(); t.frame(0.11, 40 - k); out.tick.push([t.ticks() - tk, calls.length - n]); }
  const paint = fe.paint;
  fe.paint = function (...a) { painted++; const t0 = performance.now(); while (performance.now() - t0 < 35); return paint.apply(this, a); };
  const frame = () => new Promise((ok) => requestAnimationFrame(ok));
  calls.length = 0;
  const k0 = t.ticks();
  t.pause(false);
  for (let k = 0; k < 40; k++) { t.loop.pending = 30 + 10 * Math.sin(k / 5); await frame(); }
  Object.assign(out, { painted, drawn: calls.length, ticks: t.ticks() - k0 });
  out.gaps = calls.slice(1).map((c, k) => c[0] - calls[k][0]);
  for (let k = 0; k < 90; k++) { t.loop.pending = 30; await frame(); }
  out.last = calls[calls.length - 1][1];
  out.now = t.sample().poses.lever.angle_deg;
  t.pause(true);
  fe.paint = paint;
  hooks.splice(hooks.indexOf(spy), 1);
  return out;
})()"""


@pytest.mark.skipif(BROWSER is None, reason="no Edge/Chrome for the headless test")
def test_first_pull_loads_in_steps(twin_server):
    base = twin_server
    for part in ("cocking", "lever", "latch", "bolt_rail", "trigger", "trigger_loads"):
        _get(base, f"/api/twin/toy_pack?build={BUILD}&part={part}")
    hb = Headless(BROWSER, 1200, 800, gpu_flags("--no-proxy-server"), QUIET_FLAGS, tag="px2toyfp_")
    try:
        c = hb.page()
        c.call("Page.enable")
        c.call("Runtime.enable")
        c.keep_visible()
        trace_start(c)  # before the page: whatever lands early is judged too
        c.goto(f"{base}{FE_PAGE}")
        c.wait(READY, 600)
        c.js("performance.mark('px2pull'); PX2V.toy.pause(true); PX2V.toy.queueDraw(true)")
        c.js(CONTACT_JS)
        c.js("PX2V.toy.reset('rest'); PX2V.toy.grab('lever')")
        t0, k, done = time.time(), 0, False
        while time.time() - t0 < 240 and not done:  # pull to 45 deg and hold until every record is loaded, built and drawn
            k += 1
            c.js(f"PX2V.toy.frame(1/20, {min(45.0, 45.0 * k / PULL_FRAMES)})")
            # built, and drawn since: a record built after the last frame has its peak only in the next one (peak pending)
            done = k > PULL_FRAMES and c.js("__pc.loaded() && __pc.read().every((r) => r.built && !r.pending)")
            time.sleep(0.05)
        tasks = main_tasks(trace_stop(c))
        up = c.js(UPLOAD_JS)
        cmp_ = c.js("__pc.compare()")
        workers = c.js("PX2V.toy.feCand()")
        win = c.js(WINDOWS_JS)
    finally:
        hb.close()
    load = sorted((t for t in tasks if t["start_ms"] >= 0 and not t["evaluate"]), key=lambda t: -t["cpu_ms"])
    out = REPO / "audit_out" / "toy_first_pull.json"
    out.parent.mkdir(exist_ok=True)
    out.write_text(json.dumps({"tasks": load[:40], "upload": up, "compare": cmp_, "workers": workers, "windows": win}, indent=1), encoding="utf-8", newline="\n")
    assert done, "the moving records were not all built"
    assert workers["worker"] >= 2 and workers["slices"] == 0, workers  # the copy to the worker was made in this run
    assert len(load) > 200, len(load)
    assert load[0]["cpu_ms"] < STEP_CPU_MS, load[:6]
    assert up and all(u["err"] == 0 and u["uploaded"] and u["compared"] == u["used"] > 1e6 and u["badFile"] == 0 and u["badCard"] == 0 for u in up), up
    assert cmp_ and all(x["same"] and (x["uRef"] is None or x["u"] == x["uRef"]) for x in cmp_), cmp_
    assert any(tk == 1 for tk, _ in win["tick"]) and all(n == 1 for _, n in win["tick"]), win["tick"]
    assert 10 < win["drawn"] < win["painted"] and max(win["gaps"]) == 2 and win["ticks"] >= 5, win
    assert win["last"] == win["now"], (win["last"], win["now"])


def _until_built(c, timeout: float) -> list:
    t0 = time.time()
    while time.time() - t0 < timeout:
        c.js("PX2V.toy.frame(1/60, 45)")
        if c.js("__pc.read().every((r) => r.built)"):
            break
        time.sleep(0.5)
    c.js("for (let j = 0; j < 12; j++) PX2V.toy.frame(1/60, 45)")
    return c.js("__pc.read()")


@pytest.mark.skipif(BROWSER is None, reason="no Edge/Chrome for the headless test")
@pytest.mark.parametrize("worker", ["hold", "error"])
def test_first_contact_does_not_freeze(twin_server, worker):
    base = twin_server
    for part in ("cocking", "lever", "latch", "bolt_rail", "trigger", "trigger_loads"):
        _get(base, f"/api/twin/toy_pack?build={BUILD}&part={part}")
    hb = Headless(BROWSER, 1200, 800, gpu_flags("--no-proxy-server"), QUIET_FLAGS, tag="px2toycf_")
    try:
        c = hb.page()
        r = _first_contact(c, base, worker)
        if worker == "hold":
            c.js("window.__workerGo()")
        r["after"] = _until_built(c, 240)
        r["compare"] = c.js("__pc.compare()")
        r["by"] = c.js("PX2V.toy.feCand ? PX2V.toy.feCand() : null")
        r["workers"] = c.js("window.__workers")
    finally:
        hb.close()
    out = REPO / "audit_out" / f"toy_contact_{worker}.json"
    out.parent.mkdir(exist_ok=True)
    out.write_text(json.dumps(r, indent=1), encoding="utf-8", newline="\n")
    assert r["contact_deg"] is not None and 25 < r["contact_deg"] < 45, r["contact_deg"]
    assert max(r["frames"]) < CONTACT_FRAME_MS, sorted(r["frames"])[-5:]
    live = [x for x in r["at_contact"] if x["pins"]]
    assert len({x["id"] for x in live}) >= 2, r["at_contact"]
    if worker == "hold":  # nothing prepared yet: said so, with no number (with "error" the slices may have finished one)
        assert all(not x["built"] for x in r["at_contact"]), r["at_contact"]
    for x in live:
        if not x["built"]:
            assert x["pending"] and x["u"] is None and "being prepared" in x["reason"], x
            assert x["state"] is None or (x["state"]["uLive"] is None and x["state"]["mode"] == 3 and x["legend"] == "being prepared"), x
    # it appears when ready (the lever still held where it was), the same as the synchronous build
    for x in r["after"]:
        assert x["built"] and not x["pending"] and (not x["pins"] or isinstance(x["u"], float)), x
        assert x["state"] is None or x["legend"] == f"{x['state']['uLive']:.2f}", x
    assert r["compare"] and all(x["same"] and x["n"] > 100 and (x["uRef"] is None or x["u"] == x["uRef"]) for x in r["compare"]), r["compare"]
    if worker == "hold":
        assert r["by"]["worker"] >= 2 and r["by"]["slices"] == 0, r["by"]
    else:
        assert r["workers"]["made"] == 2 and r["by"]["worker"] == 0 and r["by"]["slices"] >= 2, (r["workers"], r["by"])


# ------------------------------------------------------------------------------------------- 6. PLAY-LOAD-FORCES
ARROWS_JS = r"""(async () => { const t = PX2V.toy, S = PX2V.S, L = t.linkage, tl = S.payload.samples, V = S.parts[0].mesh.position.constructor, rows = [];
  t.pause(true); t.queueDraw(true);
  const all = () => { const g = PX2V.overlays.groups.forces; return !g.visible ? [] : [...g.children.filter((c) => c.userData.forceKey), ...(g.getObjectByName('force-extra')?.children || [])]; };
  const drawn = () => Object.fromEntries(all().map((c) => [c.userData.forceKey || c.userData.extraKey, { N: c.userData.N, at: c.position.toArray(), dir: new V(0, 1, 0).applyQuaternion(c.quaternion).toArray() }]));
  const rec = (state, i) => { const q = t.sample(), v = (k) => q.scalars[k]?.value ?? null; rows.push({ state, i, play: drawn(), holder: q.string_holder, own: { F: v('string_force_N'), Tp: v('Tp_N'), Ts: v('Ts_N') },
    tube_mm: Math.hypot(...[0, 1, 2].map((c) => PX2V.anim.tubes.string_primary_left.points[0][c] - q.shapes.string_primary_left.points_B[0][c])),
    tl: Object.fromEntries([...tl[i].forces.filter((f) => f.point_B).map((f) => [f.id, { N: f.value_N, at: f.point_B, dir: f.direction_B }]), ...tl[i].contacts.filter((c) => c.active && c.evaluated && c.normal_B && c.normal_force_N > 0).map((c) => [c.id, { N: c.normal_force_N, at: c.point_B, dir: c.normal_B }])]) }); };
  const lever = (i) => { const x = tl[i].poses.carriage.origin_B[0]; let a = L.lo, b = L.hi; for (let k = 0; k < 60; k++) { const m = (a + b) / 2; if (L.place(m).carriage.origin_B[0] > x) a = m; else b = m; }
    const q0 = t.state().parts.lever.x; for (let j = 1; j <= 60; j++) { t.target('lever', q0 + (a - q0) * j / 60); t.step(60); }
    let q = a; for (let m = 0; m < 10; m++) { t.step(2500); q += a - t.state().parts.lever.x; t.target('lever', q); } t.step(3000); t.frame(0); };
  const pick = (f, n) => { const k = tl.map((s, i) => i).filter((i) => f(tl[i])); return Array.from({ length: n }, (_, j) => k[Math.round(j * (k.length - 1) / Math.max(1, n - 1))]); };
  t.reset('rest'); t.frame(0); rec('brace', 0);
  t.grab('lever'); for (const i of pick((s) => s.phase === 'draw' && s.forces.some((f) => f.id === 'string_on_hooks' && f.value_N > 20), 4)) { lever(i); rec('hooks', i); }
  t.release('lever'); t.reset('cocked'); t.frame(0); rec('cocked', tl.findLastIndex((s) => s.phase === 'stow'));
  // the switch and a family: Play's arrows follow the timeline's own
  const n0 = all().length; PX2V.overlays.setEnabled('forces', false); t.frame(0); const off = all().length; PX2V.overlays.setEnabled('forces', true); t.frame(0); const on = all().length;
  // ------------------------------------------------ the bolt slides in
  if (S.payload.shot.ea_kN) t.setEa(S.payload.shot.ea_kN); t.selectBolt(S.payload.shot.bolt_gr);
  document.getElementById('toy-load').click();
  const M = () => { const m = PX2V.anim.movers.bolt_hold.nodes[0].mesh; m.updateWorldMatrix(true, false); const e = m.matrixWorld.elements; return [0, 1, 2, 3].flatMap((i) => [0, 1, 2, 3].map((j) => e[4 * j + i])); };
  const slide = [{ x: S.shot.drawnBoltX(), arm: M() }]; for (let k = 1; k <= 40; k++) { t.frame(1 / 60); slide.push({ x: S.shot.drawnBoltX(), arm: M(), on: !!t.slide() }); }
  const mk = document.getElementById('toy-slide-mark'), shown = getComputedStyle(mk).display !== 'none'; mk.click(); const note = t.note(); mk.click();
  t.loadBolt(); const gone = mk.hidden; t.loadBolt(); t.frame(0); const direct = S.shot.drawnBoltX();
  const w = t.shotWait(t.shot().loaded.key); if (w) await w; t.frame(1 / 60);
  // ------------------------------------------------ the trigger, held at a timeline sample's angle, then the shot
  t.grab('trigger');
  for (const i of pick((s) => s.phase === 'trigger_pull', 4).slice(1, 3)) { const a = -tl[i].poses.trigger.angle_deg; let q = a; for (let m = 0; m < 12; m++) { for (let k = 0; k < 60; k++) t.frame(1 / 60, null, q); q += a - t.trig().x; } rec('trigger', i); }
  for (let k = 1; k <= 60 && !t.fired(); k++) t.frame(1 / 60, null, 2 + 3 * k / 40);
  t.release('trigger'); const fired = !!t.fired();
  tl.forEach((s, i) => { const ts = s.scalars?.time_s?.value; if (['launch', 'after_shot'].includes(s.phase) && ts > 0 && ts <= 0.02) { t.shotAt(ts); rec('shot', i); } });
  t.reset('rest'); t.frame(0);
  return { rows, n0, off, on, slide, shown, note, gone, direct, fired, mesh: S.partmap.mesh.id }; })()"""
DRAWN = re.compile(r"^(string|cable)_tension_(left|right)$|^string_on_(hooks|nut)$|^(nut_sear|sear_trigger)$")
ARROW_REL = 0.01  # the task's acceptance
MIN_N = 5.0  # below it an arrow is under 0.1 mm long (0.02 mm/N): not drawn


@pytest.mark.skipif(BROWSER is None, reason="no Edge/Chrome for the headless test")
def test_play_arrows_and_the_bolt_sliding_in(twin_server):
    """Each arrow drawn in Play against the timeline's at the same state: 1 % in N, 0.1 mm at its point, 0.5 deg in direction.
    While the hooks hold the string the two sites draw two different simulated curves (TOY_DECISIONS D4, TOY-ACC E1): there
    each arrow is Play's own force to 1e-9 and the gap to the timeline is printed, not judged."""
    import numpy as np
    from shapely import affinity

    import small_movers as sm

    base = twin_server
    info = json.loads(_get(base, f"/api/twin/run_info?build={BUILD}"))
    for part in ("cocking", "lever", "latch", "bolt_rail", "trigger", "trigger_loads"):
        _get(base, f"/api/twin/toy_pack?build={BUILD}&part={part}")
    _get(base, f"/api/twin/toy_pack?build={BUILD}&part=shot&bolt_gr=250&ea_kN={float(info['ea_kN']['default'])}")
    hb = Headless(BROWSER, 1200, 800, GPU, QUIET_FLAGS, tag="px2toyar_")
    try:
        c = hb.page()
        c.call("Page.enable")
        c.call("Runtime.enable")
        c.keep_visible()
        c.goto(f"{base}{PAGE}")
        c.wait(READY, 600)
        d = c.js(ARROWS_JS)
    finally:
        hb.close()
    worst, bad = {}, []
    for r in d["rows"]:
        play, tl = ({k: v for k, v in r[w].items() if DRAWN.match(k)} for w in ("play", "tl"))
        where = f"{r['state']} #{r['i']}"
        assert r["tube_mm"] < 1e-3, f"{where}: the drawn string is not at the sample's ({r['tube_mm']} mm)"
        if {k for k, v in tl.items() if v["N"] >= MIN_N} - set(play) or set(play) - set(tl):
            bad.append(f"{where}: Play draws {sorted(play)}, the timeline {sorted(tl)}")
        for k in set(play) & set(tl):
            if tl[k]["N"] < MIN_N:
                continue
            e = abs(play[k]["N"] / tl[k]["N"] - 1)
            worst[(r["state"], k)] = max(worst.get((r["state"], k), 0.0), e)
            if r["state"] == "hooks":
                own = r["own"]["F" if k == "string_on_hooks" else "Tp" if k.startswith("string") else "Ts"]
                if _rel(play[k]["N"], own) > REL:
                    bad.append(f"{where} {k}: {play[k]['N']} N drawn, Play's own force is {own} N")
                continue
            u = np.array(tl[k]["dir"], float)
            ang = math.degrees(math.acos(min(1.0, float(np.dot(u / np.linalg.norm(u), play[k]["dir"])))))
            off = float(np.linalg.norm(np.subtract(play[k]["at"], tl[k]["at"])))
            if e > ARROW_REL or off > 0.1 or ang > 0.5:
                bad.append(f"{where} {k}: {play[k]['N']:.2f} N against {tl[k]['N']:.2f}, {off:.3f} mm, {ang:.2f} deg")
    print("PLAY-LOAD-FORCES worst gap to the timeline (%):", {f"{a} {b}": round(100 * v, 2) for (a, b), v in sorted(worst.items())})
    assert not bad, bad[:10]
    assert d["fired"] and {r["state"] for r in d["rows"]} == {"brace", "hooks", "cocked", "trigger", "shot"}
    assert d["n0"] >= 7 and d["off"] == 0 and d["on"] == d["n0"], "the arrow switch"

    # the slide: from ahead of the arm back to the nocked place, never forward, about half a second
    x = [q["x"] for q in d["slide"]]
    n = sum(q.get("on", False) for q in d["slide"])
    assert all(b <= a + 1e-9 for a, b in zip(x, x[1:])) and x[0] - x[-1] > 50 and x[-1] == pytest.approx(d["direct"], abs=1e-6), x
    assert 0.4 <= n / 60 <= 0.6, f"{n / 60:.2f} s"
    assert d["shown"] and "Display rule" in d["note"]["text"] and d["gone"], "the slide's marker"
    G = sm.Geo(d["mesh"])
    worst_mm = {}
    for q in d["slide"]:
        bolt = sm.bolt_outline(q["x"])
        arm = affinity.affine_transform(G.section(sm.ARM, 0.0), sm._xz(q["arm"]))
        for name, g in [(sm.ARM, arm), ("BoltGuide#1", G.section("BoltGuide#1", 0.0))]:
            worst_mm[name] = max(worst_mm.get(name, 0.0), sm.depth(bolt, g))
    print("overlap over the slide (mm):", worst_mm)
    assert max(worst_mm.values()) <= 0.02, worst_mm
