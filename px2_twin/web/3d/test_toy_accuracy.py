"""TOY-ACC (Gabriel 12-14, "preserving physical and scientific accuracy"): how far Play is from the full sims, shown
behind a click, and the proof that Play agrees with the timeline.

1. the agreement walk (toy/agree_walk.js): Play walked through the whole cycle to every timeline sample it can reach
   (draw on the hooks curve, latched, trigger angles, shot times at the timeline's bolt and EA, ring-down to 20 ms);
   every scalar, pose and force the two samples share is compared here. Each difference beyond T-state (0.1 % of the
   quantity's scale over the timeline, floors 0.02 mm / 0.02 deg / 0.1 N) must be in the exception table of
   docs/handoffs/TOY-ACC.md (its segment, its quantity, at most its stated size); any other difference fails, and so
   does a table row that no difference uses any more (a stale row);
2. the markers: in each enumerated state the page's quiet markers are exactly the assumptions active in it; each opens
   its note on click; with Play off the page has none of it;
3. the read-outs: PX2V.toy.readouts() against the DOM in several states: no number on screen without an entry, every
   entry with a provenance, nothing labelled measured (Play has no measured input), "validated" nowhere;
4. the accuracy card: the chip opens it, it lists the models of the state with their bounds, Escape and a click
   outside close it; the lever's and the trigger's scheme and invariance are read from the packs (a changed pack value
   shows in the card).
No number is pinned here: every bound is computed from the page's own timeline or packs.
"""

from __future__ import annotations

import fnmatch
import json
import os
import re
import sys
from pathlib import Path

import pytest

V3D = Path(__file__).resolve().parent
REPO = V3D.parents[2]
TOY = V3D / "toy"
HANDOFF = REPO / "docs" / "handoffs" / "TOY-ACC.md"
sys.path.insert(0, str(V3D / "checks"))
sys.path.insert(0, str(V3D))
from browser_life import Headless  # noqa: E402
from render_checks import BROWSERS, QUIET_FLAGS  # noqa: E402

BROWSER = os.environ.get("PX2_BROWSER") or next((b for b in BROWSERS if Path(b).exists()), None)
GPU = ["--use-angle=swiftshader", "--enable-unsafe-swiftshader", "--no-proxy-server"]
if os.environ.get("PX2_BROWSER_NO_SANDBOX") == "1":
    GPU.append("--no-sandbox")
BUILD = "p2_sized"
PAGE_OFF = f"/web/3d/ws_v/a/index.html?build={BUILD}&nodense=1&shadows=0"
PAGE = PAGE_OFF + "&play=1"
READY_OFF = "document.body && document.body.dataset.vaReady === '1' && window.PX2V && PX2V.ready"
READY = READY_OFF + " && PX2V.toy && PX2V.toy.on"
T_STATE_REL = 1e-3
FLOORS = {"mm": 0.02, "deg": 0.02, "N": 0.1}
POSE_UNITS = ("deg", "mm", "s", "")  # quantities judged against their excursion (max - min) over the timeline
ASSUME = ("hand", "stop", "unloaded", "latch_rule", "friction_band", "release_replay", "dry_settle", "lever_chain", "bal03")
NUM = r"\d+(?:\.\d+)?(?:e[-+]?\d+)?(?:/\d+)?"


def _code(name: str) -> str:
    return "\n".join(re.sub(r"(^|\s)//.*", "", ln) for ln in (TOY / name).read_text(encoding="utf-8").splitlines())


# ---------------------------------------------------------------------------------------------- static
def test_accuracy_files_are_pure_and_test_only():
    acc = _code("accuracy.js")
    assert not re.findall(r"^\s*import\b", acc, re.M), "accuracy.js imports nothing (its inputs are passed in)"
    for word in ("window", "THREE", "requestAnimationFrame", "fetch("):
        assert word not in acc, f"accuracy.js uses {word}"
    walk = _code("agree_walk.js")
    assert not re.findall(r"^\s*import\b", walk, re.M)
    # nothing in Play or in the default page loads the walk; only mode.js (Play) loads accuracy.js
    for f in list(V3D.glob("*.js")) + list(TOY.glob("*.js")) + list((V3D / "ws_v" / "a").glob("*.html")):
        if f.name in ("agree_walk.js",):
            continue
        txt = f.read_text(encoding="utf-8")
        assert "agree_walk" not in txt, f"{f.name} loads the test walk"
        if re.search(r"[\"/]accuracy.js", txt):
            assert f.name == "mode.js", f"{f.name} loads accuracy.js"


def test_no_validated_claim_in_play():
    for name in ("accuracy.js", "mode.js", "agree_walk.js"):
        code = _code(name)
        strings = re.findall(r"\"[^\"\n]*\"|`[^`]*`|'[^'\n]*'", code)
        bad = [s for s in strings if re.search(r"\bvalidated\b", s, re.I)]
        assert not bad, (name, bad[:3])


def _exceptions() -> list[dict]:
    """The handoff's exception table: | E# | `segment` ... | `quantity glob` ... | size unit; size unit ... | cause |"""
    txt = HANDOFF.read_text(encoding="utf-8")
    sec = txt.split("## Exception table", 1)[1].split("\n## ", 1)[0]
    rows = []
    for ln in sec.splitlines():
        cells = [c.strip() for c in ln.strip().strip("|").split("|")]
        if len(cells) < 5 or not re.fullmatch(r"E\d+", cells[0]):
            continue
        sizes = {u: float(v) for v, u in re.findall(r"([\d.]+(?:e[-+]?\d+)?)\s*([A-Za-z/%]+)", cells[3])}
        rows.append({"id": cells[0], "segments": re.findall(r"`([^`]+)`", cells[1]), "keys": re.findall(r"`([^`]+)`", cells[2]),
                     "sizes": sizes, "cause": cells[4]})
    return rows


def test_handoff_tables():
    txt = HANDOFF.read_text(encoding="utf-8")
    for head in ("## Exception table", "## Marker table", "## Decisions"):
        assert head in txt, head
    ex = _exceptions()
    assert len(ex) >= 5 and all(r["segments"] and r["keys"] and r["sizes"] and r["cause"] for r in ex), ex
    # the draw phase's hooks curve against the timeline's nut-seat curve is a row
    assert any("draw/draw" in r["segments"] and "scalar.string_force_N" in r["keys"] and "hooks" in r["cause"] and "nut" in r["cause"] for r in ex)
    marks = txt.split("## Marker table", 1)[1].split("\n## ", 1)[0]
    for k in ASSUME:
        assert f"`{k}`" in marks, k
    assert not re.search(r"\bvalidated\b", txt.replace('"validated"', "").replace("`validated`", ""), re.I)


# ---------------------------------------------------------------------------------------------- the browser test
def _unit(key: str, units: dict) -> str:
    if key.startswith(("force.", "contact.")):
        return "N"
    if key.endswith("angle_deg"):
        return "deg"
    if ".origin_B." in key:
        return "mm"
    return units.get(key, "")


def _bound(key: str, unit: str, peaks: dict) -> float:
    mx, lo, hi = peaks[key]
    load = key.startswith(("force.", "contact.")) or (not key.startswith("pose.") and unit not in POSE_UNITS)
    scale = mx if load else hi - lo
    return max(T_STATE_REL * scale, FLOORS.get(unit, 0.0))


def judge(walk: dict, exceptions: list[dict]) -> tuple[list, dict]:
    """Every difference beyond T-state against the table: (unlisted differences, uses per table row)."""
    bad, used = [], {r["id"]: 0 for r in exceptions}
    for row in walk["rows"]:
        seg = f"{row['phase']}/{row['segment']}"
        for k, (a, b) in row["vals"].items():
            u = _unit(k, walk["units"])
            d = abs(a - b)
            if d <= _bound(k, u, walk["peaks"]):
                continue
            hit = [r for r in exceptions if seg in r["segments"] and any(fnmatch.fnmatchcase(k, g) for g in r["keys"])
                   and u in r["sizes"] and d <= r["sizes"][u]]
            if hit:
                used[hit[0]["id"]] += 1
            else:
                bad.append((row["i"], seg, k, a, b, round(d, 6), u))
    return bad, used


MARKERS_JS = r"""(async () => {
  const M = await import('/web/3d/toy/agree_walk.js');
  const t = PX2V.toy, S = PX2V.S;
  t.pause(true);
  const out = [];
  const tick = () => { t.frame(0.11); t.frame(0.11); };
  const rec = (name, extra = {}) => {
    tick();
    const mk = t.markers();
    const notes = {};
    for (const m of mk) {            // each marker opens its note on click (and a second click closes it)
      const el = m.id ? document.getElementById(m.id) : [...document.querySelectorAll(`[data-assume="${m.assume}"]`)].find((e) => !e.closest('[hidden]'));
      el.click();
      const n = [...document.querySelectorAll('.toy-note')].filter((e) => !e.hidden && e.id !== 'toy-acc' && e.textContent.trim().length > 20);
      notes[m.assume] = n.length ? n[0].textContent.slice(0, 160) : null;
      el.click();
    }
    out.push({ name, markers: mk.map((m) => m.assume).sort(), rule: t.assumptions(), notes,
               effMark: !!document.getElementById('toy-eff-mark'), ...extra });
  };
  t.reset('rest'); t.frame(0); rec('rest');
  t.reset('half_draw'); t.frame(0); rec('half draw, held');
  t.release('lever'); for (let k = 0; k < 400 && !t.loop.sleeping; k++) t.frame(1 / 60); rec('let go: on the stow stop');
  t.reset('rest'); t.frame(0);
  const cl = S.payload.samples.find((s) => s.segment === 'close' && s.scalars.latch_t_mm && s.scalars.latch_t_mm.value < 3.5 && s.scalars.latch_t_mm.value > 2.5);
  M.leverTo(t, -cl.poses.lever.angle_deg, 1); rec('latch closing, held');
  t.release('lever');
  t.reset('cocked'); t.frame(0); rec('cocked');
  const R = t.readouts();
  const lo = R.find((r) => r.key === 'band_lo_deg').value, hi = R.find((r) => r.key === 'band_hi_deg').value;
  M.trigTo(t, (lo + hi) / 2); rec('trigger held in the band', { x: t.trig().x, fired: !!t.fired() });
  t.release('trigger'); for (let k = 0; k < 30; k++) t.frame(1 / 60); rec('trigger let go in the band', { x: t.trig().x });
  t.reset('half_draw'); t.frame(0);
  PX2V.setFeStress(true);
  const feReady = () => !!(S.feStressOn && S.feStress && S.feStress.hasFields && S.feStress.hasFields());
  for (let k = 0; k < 600 && !feReady(); k++) await new Promise((r) => setTimeout(r, 200));
  rec('FE on, half draw held', { feOn: feReady() });
  PX2V.setFeStress(false);
  t.release('lever');
  // a dry fire run to its end, at the fastest shot time factor
  t.reset('cocked'); t.frame(0);
  if (t.shot().loaded) t.loadBolt();
  for (let k = 0; k < 8; k++) { const f = Number(document.getElementById('toy-chip-stime').dataset.factor); document.getElementById('toy-chip-stime').click(); if (Number(document.getElementById('toy-chip-stime').dataset.factor) < f) { document.getElementById('toy-chip-stime').click(); break; } }
  t.grab('trigger'); for (let k = 1; k <= 40 && !t.fired(); k++) t.frame(1 / 60, null, (4.2 * k) / 40); t.release('trigger');
  for (let k = 0; k < 5; k++) t.frame(1 / 60);
  rec('dry fire running', { fired: !!t.fired(), phase: t.shot().run?.phase });
  for (let k = 0; k < 6000 && !t.shot().endMark; k++) t.frame(1 / 30);
  rec('dry fire over', { end: t.shot().endMark });
  t.reset('rest'); t.frame(0);
  return out;
})()"""

# every number Play shows, region by region, against PX2V.toy.readouts() (the notes and the card are explanations,
# not read-outs: excluded; marker glyphs and buttons carry no numbers)
READ_JS = r"""(() => {
  const t = PX2V.toy, R = t.readouts(), $ = (id) => document.getElementById(id);
  const NUM = new RegExp('%NUM%', 'g');
  const shown = (e) => e && e.isConnected && !e.closest('[hidden]') && e.getClientRects().length > 0;
  const skip = (n) => n.parentElement.closest('#toy-note, #toy-acc, #toy-g-note, #toy-t-note, .toy-note, [data-assume], button:not(.badge), select, .toy-g-bar, label');
  const textsOf = (root) => {
    const out = [];
    if (!shown(root)) return out;
    const w = document.createTreeWalker(root, NodeFilter.SHOW_TEXT);
    for (let n; (n = w.nextNode());) if (n.textContent.trim() && shown(n.parentElement) && !skip(n)) out.push(n.textContent);
    return out;
  };
  const strip = $('toy-chip-lever').parentElement;
  const regions = {
    strip: textsOf(strip).join(' '),
    gauge: textsOf($('toy-gauge')).join(' '),
    tgauge: textsOf($('toy-tgauge')).join(' '),
    hud: textsOf($('hud')).join(' '),
    effort: [...document.querySelectorAll('#effort-legend li[data-part] .v')].filter(shown).map((e) => e.textContent).join(' '),
    fe: [...document.querySelectorAll('#effort-legend li[data-fe-id] .v')].filter(shown).map((e) => e.textContent).join(' '),
  };
  const missing = [];
  for (const [reg, txt] of Object.entries(regions)) {
    const have = new Set(R.filter((r) => r.region === reg).flatMap((r) => String(r.text ?? '').match(NUM) || []));
    for (const tok of txt.match(NUM) || []) if (!have.has(tok)) missing.push([reg, tok, txt.slice(0, 200)]);
  }
  const vals = R.filter((r) => typeof r.value === 'number' && typeof r.text === 'string' && /^-?\d+(\.\d+)?$/.test(r.text))
    .filter((r) => { const dp = (r.text.split('.')[1] || '').length; return Math.abs(Number(r.text) - r.value) > 0.5 * 10 ** -dp + 1e-12; })
    .map((r) => [r.region, r.key, r.value, r.text]);
  return { n: R.length, missing, vals, noProv: R.filter((r) => !r.provenance).map((r) => r.key), measured: R.filter((r) => r.provenance === 'measured').map((r) => r.key),
           provs: [...new Set(R.map((r) => r.provenance))], noSource: R.filter((r) => !r.source || !r.basis).map((r) => r.key),
           validated: /\bvalidated\b/i.test(document.body.innerText) || /\bvalidated\b/i.test(JSON.stringify(R)), regions };
})()"""

READ_STATES_JS = r"""(async () => {
  const M = await import('/web/3d/toy/agree_walk.js');
  const t = PX2V.toy;
  t.pause(true);
  const tick = () => { t.frame(0.11); t.frame(0.11); };
  const go = { rest: () => { t.reset('rest'); t.frame(0); },
               half_draw: () => { t.reset('half_draw'); t.frame(0); },
               cocked: () => { t.reset('cocked'); t.frame(0); },
               trigger: () => { t.reset('cocked'); t.frame(0); M.trigTo(t, 1.5); } };
  go[%STATE%]();
  tick();
  document.getElementById('toy-chip-acc').click();
  tick();
  return true;
})()"""

CARD_JS = r"""(() => {
  const t = PX2V.toy, chip = document.getElementById('toy-chip-acc'), card = document.getElementById('toy-acc');
  const out = {};
  t.reset('half_draw'); t.frame(0); t.frame(0.11);
  out.closed0 = card.hidden;
  chip.click(); t.frame(0.11);
  out.open = !card.hidden;
  const A = t.accuracy();
  out.models = A.models.map((m) => ({ id: m.key, kind: m.kind, scheme: m.scheme ?? null }));
  out.cardModels = [...card.querySelectorAll('[data-model][data-kind]')].map((e) => ({ id: e.dataset.model, kind: e.dataset.kind, scheme: e.querySelector('[data-scheme]')?.dataset.scheme ?? null, valid: e.querySelector('[data-valid]')?.dataset.valid ?? null }));
  out.ledger = !!card.querySelector('[data-model="ledger"]') && !!card.querySelector('[data-model="perf"]');
  out.text = card.innerText;
  out.lever = { scheme: t.packs.lever.manifest.constants.scheme, inv: t.packs.lever.manifest.invariance,
                step_us: t.packs.lever.manifest.constants.h_s * 1e6 };
  // a changed pack value shows in the card
  const c0 = t.packs.lever.manifest.constants.scheme;
  t.packs.lever.manifest.constants.scheme = 'probe-scheme-x';
  const inv0 = t.packs.lever.manifest.invariance.largest_held_force_change_N;
  t.packs.lever.manifest.invariance.largest_held_force_change_N = 123.456;
  chip.click(); chip.click(); t.frame(0.11);
  out.followLever = { scheme: card.querySelector('[data-model="lever_model"] [data-scheme]')?.dataset.scheme, text: card.querySelector('[data-model="lever_model"]')?.innerText };
  t.packs.lever.manifest.constants.scheme = c0;
  t.packs.lever.manifest.invariance.largest_held_force_change_N = inv0;
  // Escape closes it
  window.dispatchEvent(new KeyboardEvent('keydown', { key: 'Escape', bubbles: true }));
  out.escClosed = card.hidden;
  chip.click(); t.frame(0.11);
  document.body.dispatchEvent(new PointerEvent('pointerdown', { bubbles: true }));
  out.outsideClosed = card.hidden;
  // the trigger's entries on the cocked bow, the trigger pulled
  t.reset('cocked'); t.frame(0);
  t.grab('trigger'); for (let k = 0; k < 20; k++) t.frame(1 / 60, null, 1.0);
  chip.click(); t.frame(0.11);
  const tc = t.packs.trigger.manifest.constants.scheme;
  out.trigger = { scheme: tc, step_us: t.packs.trigger.manifest.constants.dt_s * 1e6, rt: t.packs.trigger.manifest.return_times_ms,
                  card: card.querySelector('[data-model="trigger_model"] [data-scheme]')?.dataset.scheme, text: card.querySelector('[data-model="trigger_model"]')?.innerText };
  t.packs.trigger.manifest.constants.scheme = 'probe-scheme-y';
  chip.click(); chip.click(); t.frame(0.11);
  out.followTrig = card.querySelector('[data-model="trigger_model"] [data-scheme]')?.dataset.scheme;
  t.packs.trigger.manifest.constants.scheme = tc;
  t.release('trigger');
  chip.click();
  out.models2 = t.accuracy().models.map((m) => m.id);
  t.reset('rest'); t.frame(0);
  return out;
})()"""


def _prebake(base: str) -> None:
    from test_toy_shot import _get

    info = json.loads(_get(base, f"/api/twin/run_info?build={BUILD}")[0])
    ea = float(info["ea_kN"]["default"])
    for p in ("cocking", "lever", "latch", "bolt_rail", "trigger", "trigger_loads"):
        _get(base, f"/api/twin/toy_pack?build={BUILD}&part={p}")
    for g in ("250", "dry"):
        _get(base, f"/api/twin/toy_pack?build={BUILD}&part=shot&bolt_gr={g}&ea_kN={ea}")


@pytest.mark.skipif(BROWSER is None, reason="no Edge/Chrome for the headless test")
def test_play_accuracy(twin_server):
    _prebake(twin_server)
    ex = _exceptions()
    hb = Headless(BROWSER, 1600, 1000, GPU, QUIET_FLAGS, tag="px2toyacc_")
    try:
        # ------------------------------------------------ Play off: none of it
        c0 = hb.page()
        c0.call("Page.enable")
        c0.call("Runtime.enable")
        c0.keep_visible()
        c0.goto(f"{twin_server}{PAGE_OFF}")
        c0.wait(READY_OFF, 300)
        off = c0.js("""({ assume: document.querySelectorAll('[data-assume]').length, acc: !!document.getElementById('toy-acc'),
                         chip: !!document.getElementById('toy-chip-acc'), toy: !!(PX2V.toy && PX2V.toy.readouts),
                         res: performance.getEntriesByType('resource').map((r) => r.name).filter((n) => /agree_walk/.test(n)) })""")
        # Play's modules under /toy/ may be loaded here: the idle page prefetches them (viewer.js warmPlaySoon, Gabriel
        # 12-20 ~21:00: "Can't it start calculating the play mode in the background before I activate it"); nothing of
        # Play may show, and the agreement walk is still not fetched
        assert off == {"assume": 0, "acc": False, "chip": False, "toy": False, "res": []}, off

        c = hb.page()
        c.call("Page.enable")
        c.call("Runtime.enable")
        c.keep_visible()
        c.goto(f"{twin_server}{PAGE}")
        c.wait(READY, 600)

        # ------------------------------------------------ 4. the card
        card = c.js(CARD_JS)
        assert card["closed0"] and card["open"] and card["ledger"], card
        assert card["escClosed"] and card["outsideClosed"], card
        ids = [m["id"] for m in card["models"]]
        assert [m["id"] for m in card["cardModels"]] == ids, (card["cardModels"], ids)
        assert {"bow_hooks", "lever_model"} <= set(ids), ids
        assert all(m["kind"] in ("table", "reduced model", "replay", "assumption") for m in card["models"]), card["models"]
        lm = next(m for m in card["cardModels"] if m["id"] == "lever_model")
        assert lm["scheme"] == card["lever"]["scheme"] and lm["valid"] in ("inside", "outside"), lm
        txt = card["text"]
        for word in ("T-grid", "T-port", "T-step", "reduced", "energy", "residual", "per frame", "step"):
            assert word in txt, word
        assert f"{card['lever']['step_us']:.0f} µs" in txt, txt[:400]
        assert "statics" in txt and "speed" in txt, "the invariance in words: held values from the statics, inertias change only the speed"
        assert card["followLever"]["scheme"] == "probe-scheme-x" and "probe-scheme-x" in card["followLever"]["text"], card["followLever"]
        assert "123" in card["followLever"]["text"], card["followLever"]["text"]
        assert card["trigger"]["card"] == card["trigger"]["scheme"], card["trigger"]
        assert f"{card['trigger']['step_us']:.0f} µs" in card["trigger"]["text"], card["trigger"]["text"]
        assert card["followTrig"] == "probe-scheme-y", card["followTrig"]

        # ------------------------------------------------ 3. read-outs against the DOM, in several states
        for st in ("rest", "half_draw", "cocked", "trigger"):
            c.js(READ_STATES_JS.replace("%STATE%", json.dumps(st)))
            r = c.js(READ_JS.replace("%NUM%", NUM.replace("\\", "\\\\")))
            assert r["n"] > 5, (st, r)
            assert not r["missing"], (st, r["missing"][:8])
            assert not r["vals"], (st, r["vals"][:8])
            assert not r["noProv"] and not r["noSource"], (st, r["noProv"], r["noSource"])
            assert not r["measured"], (st, r["measured"])
            assert set(r["provs"]) <= {"simulated", "assumed", "device timing"}, (st, r["provs"])
            assert not r["validated"], st
        c.js("(() => { const c = document.getElementById('toy-acc'); if (!c.hidden) document.getElementById('toy-chip-acc').click(); return 1; })()")

        # ------------------------------------------------ 2. the markers, state by state
        ms = c.js(MARKERS_JS)
        want = {
            "rest": {"unloaded"},
            "half draw, held": {"hand"},
            "let go: on the stow stop": {"stop", "unloaded"},
            "latch closing, held": {"hand", "latch_rule"},
            "cocked": {"unloaded"},
            "trigger held in the band": {"hand", "unloaded"},
            "trigger let go in the band": {"friction_band", "unloaded"},
            "FE on, half draw held": {"hand", "lever_chain"},
            "dry fire running": {"release_replay"},
            "dry fire over": {"dry_settle", "unloaded"},
        }
        seen = set()
        for m in ms:
            exp = set(want[m["name"]]) | ({"bal03"} if m["effMark"] else set())
            assert set(m["markers"]) == exp, (m["name"], m["markers"], exp, {k: v for k, v in m.items() if k != "notes"})
            assert m["markers"] == sorted(m["rule"]), (m["name"], m["markers"], m["rule"])
            assert all(m["notes"].values()), (m["name"], m["notes"])
            seen |= set(m["markers"])
        assert [m["name"] for m in ms] == list(want), [m["name"] for m in ms]
        assert not ms[5]["fired"] and ms[7]["feOn"] and ms[9]["end"], ms
        assert set(ASSUME) - seen <= {"bal03"}, set(ASSUME) - seen

        # ------------------------------------------------ 1. the agreement walk
        walk = c.js("(async () => (await import('/web/3d/toy/agree_walk.js')).walk({ shotEnd_s: 0.02 }))()")
        segs = {f"{r['phase']}/{r['segment']}" for r in walk["rows"]}
        for s in ("return/rest", "catch/unstow", "draw/draw", "latch/close", "latch/pull_away", "stow/tilt", "trigger_pull/trigger_pull", "launch/launch", "after_shot/ring_down"):
            assert s in segs, (s, sorted(segs))
        assert not [s for s in walk["skipped"] if s["why"].startswith("broke")], walk["skipped"]
        shot_rows = [r for r in walk["rows"] if r["phase"] in ("launch", "after_shot")]
        assert shot_rows and all(r["reach"]["bolt"] == walk["bolt_gr"] for r in shot_rows), walk["bolt_gr"]
        lever_rows = [r for r in walk["rows"] if r["reach"].get("how") in ("pulled", "held back")]
        far = [(r["i"], r["reach"]["x"], r["reach"]["th"]) for r in lever_rows if abs(r["reach"]["x"] - r["reach"]["th"]) > 1e-3]
        assert not far, far
        bad, used = judge(walk, ex)
        print("agreement walk:", len(walk["rows"]), "samples compared,", sum(len(r["vals"]) for r in walk["rows"]), "values;", "exceptions used:", used)
        assert not bad, f"{len(bad)} differences beyond T-state not in the handoff's exception table: {bad[:12]}"
        assert all(used.values()), f"stale exception rows: {[k for k, v in used.items() if not v]}"
    finally:
        hb.close()
