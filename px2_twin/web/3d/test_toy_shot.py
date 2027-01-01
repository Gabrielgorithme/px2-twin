"""TOY-SHOT (Play mode, Gabriel 12-14): past the break the shot fires, replayed from the shot sim's own run for that bolt;
ring-down; everything comes to rest; dry fire honest.

Model against model, every reference computed here (no number pinned):
1. T-port: the page's replay.js against px2_twin.twin.toy_shot_pack.replay / bow_at on the same pack JSON, at 200 times
   across launch and ring-down, for 154, 250, 400 gr and the dry fire: 1e-9 relative on every column;
2. Play against the server's timeline (same build, bolt, EA, fetched here with the page's own loadTwinTimeline): exit
   speed, exit time and peak loads in the HUD equal the timeline's point result exactly as stored; at 10 shot times the
   sample's scalars agree within T-state; the release seam is blended inside the sim's slack interval and marked;
   the slow motion (1/400 to the end of the ring-down, as the timeline's, shown, changeable); the HUD's provenance;
   the wobble's end and its time on screen against the timeline's own shot clock, with bolts and dry (RING_JS);
3. packs: grid bolts start with no wait (no `computing`), another whole-grain value (203 gr) shows `computing` once,
   then is kept; no fetch at the break; 203 gr is its own run (its pack, replayed, against the Python replay);
4. the dry fire (warning chip, run to its settle test, display-only settle with its "not modelled" marker), the
   state after a shot (`rest, uncocked`, trigger live), cocking again without a reset; the blocked break (no model);
5. "Load bolt" follows the timeline's rule along the returning lever at 10 positions, against the rule computed here
   from the build's stow_kinematics samples and core/bolt_carriage.py; its quiet marker.
"""

from __future__ import annotations

import base64
import json
import math
import os
import re
import struct
import sys
import time
import urllib.request
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

import numpy as np
import pytest

V3D = Path(__file__).resolve().parent
REPO = V3D.parents[2]
TOY = V3D / "toy"
sys.path.insert(0, str(V3D / "checks"))
from browser_flags import gpu_flags  # noqa: E402
from browser_life import Headless  # noqa: E402
from render_checks import BROWSERS, QUIET_FLAGS  # noqa: E402
from string_clearance import string_spec  # noqa: E402

BROWSER = os.environ.get("PX2_BROWSER") or next((b for b in BROWSERS if Path(b).exists()), None)
GPU = gpu_flags("--no-proxy-server")  # PX2_WEBGL: the graphics card, SwiftShader where there is none
BUILD = "p2_sized"
PAGE = f"/web/3d/ws_v/a/index.html?build={BUILD}&nodense=1&shadows=0&play=1"
READY = "document.body && document.body.dataset.vaReady === '1' && window.PX2V && PX2V.ready && PX2V.toy && PX2V.toy.on"
T_PORT = 1e-9
T_STATE_REL = 1e-3
FLOORS = {"mm": 0.02, "deg": 0.02, "N": 0.1}
BOLTS = (154, 250, 400, None)
PACK_TIMEOUT_S = 1700


# ---------------------------------------------------------------------------------------------- static
def test_shot_files_are_pure():
    for name in ("replay.js", "shot_live.js", "shot_play.js"):
        code = "\n".join(re.sub(r"//.*", "", ln) for ln in (TOY / name).read_text(encoding="utf-8").splitlines())
        imports = re.findall(r"^\s*import\b.*?from\s+\"([^\"]+)\"", code, re.M)
        assert all(i.startswith("./") for i in imports), (name, imports)
        for word in ("document", "window", "THREE", "requestAnimationFrame", "performance", "Date", "Math.random"):
            assert not re.search(rf"\b{re.escape(word)}\b", code), f"{name} uses {word}"


def test_default_page_requests_no_shot_file():
    for f in (V3D / "viewer.js", V3D / "ws_v" / "a" / "index.html"):
        t = f.read_text(encoding="utf-8")
        # "bolt_rail" left out (Gabriel 12-20 ~21:00, "Can't it start calculating the play mode in the background before I
        # activate it"): viewer.js's idle warm-up asks for that table pack; no shot file is named
        for name in ("toy/replay.js", "shot_play", "shot_live"):
            assert name not in t, (f, name)


def test_bolt_rail_part_is_the_sims_samples():
    """part=bolt_rail: the timeline's own rule (core/bolt_carriage.py) at stow_kinematics' own samples, and between them."""
    from px2_twin.core.bolt_carriage import DATA_SHA256, clearance_mm
    from px2_twin.toy.toy_bolt_rail import bolt_rail_from
    from px2_twin.twin.build import run_build

    sk = run_build(BUILD).sims["stow_kinematics"]
    p = bolt_rail_from(sk)
    tab = p["tables"]["clearance"]
    smp = sorted(sk["samples"], key=lambda s: s["rear_pin_x_B"])
    assert tab["x"]["values"] == [s["rear_pin_x_B"] for s in smp]
    assert tab["columns"]["clearance_mm"]["values"] == [clearance_mm(s["rear_pin_x_B"], s["rear_pin_z_B"], s["tilt_deg"]) for s in smp]
    assert p["manifest"]["carriage_outline_sha256"] == DATA_SHA256
    e = tab["error"]["clearance_mm"]
    assert e["measured"] <= e["bound"] == 0.02 and e["n_check"] == len(smp) - 1, e


# ---------------------------------------------------------------------------------------------- helpers
def _b64f(s: str) -> np.ndarray:
    raw = base64.b64decode(s)
    return np.array(struct.unpack(f"<{len(raw) // 8}d", raw))


def _get(base: str, path: str, timeout: float = PACK_TIMEOUT_S) -> tuple[bytes, dict]:
    t0 = time.time()
    while True:
        with urllib.request.urlopen(f"{base}{path}", timeout=timeout) as r:
            if r.status == 202:
                if time.time() - t0 > timeout:
                    raise TimeoutError(path)
                time.sleep(2)
                continue
            assert r.status == 200, (path, r.status)
            return r.read(), dict(r.headers)


def _label(gr):
    return "dry" if gr is None else str(gr)


def _prebake(base: str, ea: float) -> dict:
    """Play's packs asked once before the page opens (a cold trigger pack bakes for minutes; a shot pack 4-50 s)."""
    secs = {}

    def one(path):
        t0 = time.time()
        _get(base, path)
        secs[path] = round(time.time() - t0, 1)

    toy = [f"/api/twin/toy_pack?build={BUILD}&part={p}" for p in ("cocking", "lever", "latch", "bolt_rail")]
    with ThreadPoolExecutor(4) as ex:
        list(ex.map(one, toy + [f"/api/twin/toy_pack?build={BUILD}&part=trigger"]))
    one(f"/api/twin/toy_pack?build={BUILD}&part=trigger_loads")
    for g in BOLTS:  # one at a time: the server bakes one setting at a time anyway
        one(f"/api/twin/toy_pack?build={BUILD}&part=shot&bolt_gr={_label(g)}&ea_kN={ea}")
    print("packs served (s):", secs)
    return secs


B64 = "const b64 = (f) => { const u = new Uint8Array(f.buffer, 0, f.length * 8); let r = ''; for (let i = 0; i < u.length; i += 0x8000) r += String.fromCharCode.apply(null, u.subarray(i, i + 0x8000)); return btoa(r); };"

PORT_JS = r"""(async (url, ts) => {
  const M = await import('/web/3d/toy/replay.js'); %B64%
  const pack = await (await fetch(url)).json();
  const R = M.shotTables(pack);
  const cols = {}, bow = {};
  for (const c of R.cols) cols[c.name] = new Float64Array(ts.length);
  const rec = {};
  const bowKeys = [];
  for (let i = 0; i < ts.length; i++) {
    const r = M.replay(R, ts[i], rec);
    for (const c of R.cols) cols[c.name][i] = r[c.name];
    const b = M.bowAt(pack, r.beta_mm);
    for (const [k, v] of Object.entries(b)) {
      if (k === 'past_brace_held') continue;
      const flat = Array.isArray(v) ? v.flat() : [v];
      if (!bow[k]) { bow[k] = new Float64Array(ts.length * flat.length); bowKeys.push([k, flat.length]); }
      bow[k].set(flat, i * flat.length);
    }
  }
  const out = { cols: {}, bow: {}, bowKeys };
  for (const [k, v] of Object.entries(cols)) out.cols[k] = b64(v);
  for (const [k, v] of Object.entries(bow)) out.bow[k] = b64(v);
  return out;
})(%URL%, %TS%)"""


def _times(pack: dict, n_launch: int = 100, n_ring: int = 100) -> list[float]:
    """200 times: across the launch (release to BAL-03's end) and the ring-down (to the run's end), both ends and the
    sim's peak knots' neighbourhoods included by the spacing."""
    T = pack["series"]["t"]
    ev = {e["name"]: e["t_ms"] for e in pack["events"]}
    t_a = ev.get("end_bal03", T[-1] * 1e3) * 1e-3
    a = np.linspace(T[0], min(t_a, T[-1]), n_launch)
    b = np.linspace(min(t_a, T[-1]), T[-1], n_ring + 1)[1:]
    ts = np.concatenate([a, b])
    ts[1::7] += 0.37e-6  # off the stored points too
    return [float(x) for x in np.clip(ts, T[0], T[-1])]


def _rel_worst(js: np.ndarray, py: np.ndarray) -> float:
    scale = max(float(np.max(np.abs(py))), 1e-300) * 1e-12
    return float(np.max(np.abs(js - py) / np.maximum(np.abs(py), scale))) if len(py) else 0.0


def _port(c, base: str, gr, ea: float) -> dict:
    from px2_twin.twin import toy_shot_pack as TSP

    path = f"/api/twin/toy_pack?build={BUILD}&part=shot&bolt_gr={_label(gr)}&ea_kN={ea}"
    pack = json.loads(_get(base, path)[0])
    ts = _times(pack)
    got = c.js(PORT_JS.replace("%B64%", B64).replace("%URL%", json.dumps(path)).replace("%TS%", json.dumps(ts)))
    worst = {}
    py_rows = [TSP.replay(pack, t) for t in ts]
    for k in pack["series"]["columns"]:
        worst[k] = _rel_worst(_b64f(got["cols"][k]), np.array([r[k] for r in py_rows]))
    bw = {}
    for k, n in got["bowKeys"]:
        js = _b64f(got["bow"][k]).reshape(len(ts), n)
        py = []
        for r in py_rows:
            v = TSP.bow_at(pack, r["beta_mm"])[k]
            py.append(np.array(v, float).ravel())
        bw[k] = _rel_worst(js.ravel(), np.array(py).ravel())
    return {"pack": pack, "n_times": len(ts), "series_worst_rel": max(worst.values()), "bow_worst_rel": max(bw.values()),
            "per_column": worst, "per_bow": bw, "manifest_bolt_gr": pack["manifest"]["bolt_gr"], "mode": pack["manifest"]["mode"]}


TIMELINE_JS = r"""(async (gr, ea) => {
  const M = await import('/web/3d/cycle.js');
  const p = await M.loadTwinTimeline({ build: %BUILD%, bolt_gr: gr, dry_fire: false, ea_kN: ea, ringdown: M.TWIN_RINGDOWN });
  const pr = (p.point_results || []).find((x) => x.sim === 'shot_dynamics');
  const val = (k) => pr && pr.values[k] ? pr.values[k].value : null;
  const keys = ['v_bolt_mps', 't_exit_ms', 'Tp_peak_N', 'Tp_peak_t_ms', 'Ts_peak_N', 'Ts_peak_t_ms', 'axle_peak_N', 'axle_peak_t_ms', 'clamp_peak_N', 'clamp_peak_t_ms', 'E_shot_J'];
  const point = Object.fromEntries(keys.map((k) => [k, val(k)]));
  const shot = p.samples.filter((s) => ['launch', 'after_shot'].includes(s.phase) && s.scalars && s.scalars.time_s && typeof s.scalars.time_s.value === 'number');
  const sc = ['Tp_N', 'Ts_N', 'beta_mm', 'cam_phi_deg', 'limb_tip_deg', 'v_nock_mps', 'v_bolt_mps', 'bolt_x_B'];
  const rows = shot.map((s) => {
    const o = { t: s.scalars.time_s.value, segment: s.segment, notes: (s.notes || []).join(' | ') };
    for (const k of sc) o[k] = s.scalars[k] ? s.scalars[k].value : null;
    o.nock_x = s.shapes.string_primary_left ? s.shapes.string_primary_left.points_B[0][0] : null;
    o.cam_x = s.poses.cam_left.origin_B[0]; o.cam_y = s.poses.cam_left.origin_B[1];
    o.string = s.shapes.string_primary_left ? s.shapes.string_primary_left.points_B : null;
    return o;
  });
  return { point, rows, row: p.shot && p.shot.row ? { v: p.shot.row.v_bolt_mps, t_exit: p.shot.row.t_exit_ms, eff: p.shot.row.efficiency, KE: p.shot.row.KE_bolt_J } : null, bolt: p.shot && p.shot.bolt_gr, ea: p.shot && p.shot.ea_kN };
})(%GR%, %EA%)"""

# PLAY-RING-SETTLE (Gabriel 12-21: Play's wobble "until it all settles, like the timeline does"). The timeline side is
# the page's own ShotMode.clock over the payload's shot samples, stepped at 60 Hz; the Play side the controller's frames.
RING_JS = r"""(async (gr, ea) => {
  const C = await import('/web/3d/cycle.js'), SM = await import('/web/3d/shot.js');
  const p = await C.loadTwinTimeline({ build: %BUILD%, bolt_gr: gr, dry_fire: gr === null, ea_kN: ea, ringdown: C.TWIN_RINGDOWN });
  const sm = new SM.ShotMode({ build: %BUILD%, scene: null, onPayload: () => {} });
  sm.buildBolt = () => {}; sm.useTimes(p);
  const T = sm.T, tEnd = T[T.length - 1].t, dt = 1 / 60;
  const audEnd = p.shot.ringdown.audited_end_ms / 1e3;
  let u = sm.uOfTime(audEnd), nT = 0;
  for (let v; nT < 20000 && (v = sm.clock(u, dt)) !== null; nT++) u = v;
  const t = PX2V.toy; t.reset('cocked'); t.frame(0);
  if (gr !== null) { t.selectBolt(gr); t.loadBolt(); }
  const w = t.shotWait(gr === null ? 'dry@' + ea : t.shot().loaded.key); if (w) await w;
  t.frame(dt); t.grab('trigger'); for (let k = 1; k <= 40 && !t.fired(); k++) t.frame(dt, null, 4.2 * k / 40); t.release('trigger');
  // the controller alone (shot_play.js), without the scene's draw: what mode.js calls each frame
  const ctl = t.shotCtl, live = { sample: { shapes: {}, poses: {}, scalars: {}, notes: [], forces: [] }, payload: { bowSerial: 0 }, bowOn: null };
  const geo = () => { const g = ctl.write(live).g; return [g.nock_x, g.tx, g.ty, g.cam_phi]; };
  const out = { tl_end_ms: tEnd * 1e3, tl_step_ms: (tEnd - T[T.length - 2].t) * 1e3, tl_wall_s: nT * dt, stop: p.shot.ringdown.stop_reason };
  let nR = 0, prev = null, ringStep = 0, settleStep = 0, last = null, settleN = 0, first = null;
  for (let k = 0; k < 20000; k++) {
    const st = ctl.frame(dt);
    if (st === 'done') break;
    if (ctl.run.phase === 'run' && ctl.run.t < audEnd) continue;
    const g = geo(), d = prev ? Math.abs(g[0] - prev[0]) : 0;
    if (ctl.run.phase === 'run') { nR++; ringStep = Math.max(ringStep, d); }
    else { settleN++; settleStep = Math.max(settleStep, d); first ||= { t_ms: ctl.run.t * 1e3, nock: g[0] - ctl.restGeo.nock_x, cam: g[3] - ctl.restGeo.cam_phi, blend: ctl.last.blend.text }; }
    prev = g; last = g;
  }
  const R = ctl.restGeo;
  Object.assign(out, { play_end_ms: ctl.run.t * 1e3, play_wall_s: nR * dt, settle_wall_s: settleN * dt, ring_step_mm: ringStep, settle_step_mm: settleStep, at_settle: first,
    left: { nock_mm: Math.abs(last[0] - R.nock_x), tip_mm: Math.hypot(last[1] - R.tx, last[2] - R.ty), cam_deg: Math.abs(last[3] - R.cam_phi) } });
  t.reset('rest'); t.frame(0);
  return out;
})(%GR%, %EA%)"""

# during the wobble the lever can be grabbed again (Gabriel 12-20): the grab ends the replay, rest and uncocked
REGRAB_JS = r"""((s) => { const t = PX2V.toy; t.shotAt(s); const before = t.shot().run.phase; t.grab('lever'); t.step(1);
  const r = { before, run: t.shot().run, fired: t.fired(), held: t.state().parts.lever.held }; t.release('lever'); t.reset('rest'); t.frame(0); return r; })(%T%)"""

FIRE_JS = r"""(async (gr) => {
  const t = PX2V.toy; t.pause(true); t.reset('cocked'); t.frame(0);
  if (gr !== null) { t.selectBolt(gr); t.loadBolt(); const k = t.shot().loaded.key; const w = t.shotWait(k); if (w) await w; }
  t.frame(1 / 60);
  const before = { log: t.shot().log.length, chips: t.shot().chips };
  t.grab('trigger'); for (let k = 1; k <= 40 && !t.fired(); k++) t.frame(1 / 60, null, 4.2 * k / 40);
  t.release('trigger');
  const s = t.shot();
  return { before, after: { log: s.log.length, run: s.run, chips: s.chips, fetching: s.fetching }, fired: t.fired() };
})(%GR%)"""


# ---------------------------------------------------------------------------------------------- the browser test
@pytest.mark.skipif(BROWSER is None, reason="no Edge/Chrome for the headless test")
def test_play_shot(twin_server):
    from px2_twin.core.bolt_carriage import clearance_mm
    from px2_twin.twin.build import run_build

    base = twin_server
    info = json.loads(_get(base, f"/api/twin/run_info?build={BUILD}")[0])
    ea = float(info["ea_kN"]["default"])
    report: dict = {"ea_kN": ea, "prebake_s": _prebake(base, ea)}
    hb = Headless(BROWSER, 1600, 1000, GPU, QUIET_FLAGS, tag="px2toysh_")
    try:
        c = hb.page()
        c.call("Page.enable")
        c.call("Runtime.enable")
        c.keep_visible()
        c.goto(f"{base}{PAGE}")
        c.wait(READY, 600)
        # the test clock, and its scripted frames queue the GPU draw (one render per call; see mode.js queueDraw: single
        # software-GL draws of an unchanged scene blocked up to 144 s on a busy PC); every value read is computed before it
        c.js("PX2V.toy.pause(true); PX2V.toy.queueDraw(true)")

        # ---------------------------------------------------- 1. T-port: replay.js against toy_shot_pack.replay
        port = {}
        packs = {}
        for g in BOLTS:
            r = _port(c, base, g, ea)
            packs[g] = r.pop("pack")
            port[_label(g)] = {k: v for k, v in r.items() if k not in ("per_column", "per_bow")}
            assert r["series_worst_rel"] <= T_PORT, (g, r["per_column"])
            assert r["bow_worst_rel"] <= T_PORT, (g, r["per_bow"])
            assert r["n_times"] == 200
        report["t_port"] = port

        # ---------------------------------------------------- 2. Play against the server's timeline (154 gr)
        G = 154
        tl = c.js(TIMELINE_JS.replace("%BUILD%", json.dumps(BUILD)).replace("%GR%", str(G)).replace("%EA%", json.dumps(ea)))
        assert tl["bolt"] == G and abs(tl["ea"] - ea) < 1e-9, (tl["bolt"], tl["ea"])
        fire = c.js(FIRE_JS.replace("%GR%", str(G)))
        assert fire["fired"] and fire["fired"]["record"]["blocked"] is None
        assert fire["after"]["run"]["phase"] == "run" and fire["after"]["run"]["bolt"] == G and not fire["after"]["run"]["dry"]
        assert fire["after"]["log"] == fire["before"]["log"] and not fire["after"]["fetching"], "a pack fetched at the break"
        P = packs[G]
        hud = c.js("(PX2V.toy.shotAt(0.004), PX2V.toy.shot().hud)")
        pk = {"v_bolt_mps": ("bolt_speed", "peak"), "Tp_peak_N": ("Tp", "peak"), "Ts_peak_N": ("Ts", "peak"),
              "axle_peak_N": ("axle", "peak"), "clamp_peak_N": ("tip", "peak")}
        exact = {}
        for k, (row, part) in pk.items():
            assert hud["rows"][row][part]["value"] == tl["point"][k], (k, hud["rows"][row][part]["value"], tl["point"][k])
            exact[k] = tl["point"][k]
        assert hud["rows"]["bolt_speed"]["peak"]["at"]["value"] == tl["point"]["t_exit_ms"]
        for k in ("Tp", "Ts", "axle", "tip"):
            tk = {"Tp": "Tp_peak_t_ms", "Ts": "Ts_peak_t_ms", "axle": "axle_peak_t_ms", "tip": "clamp_peak_t_ms"}[k]
            assert hud["rows"][k]["peak"]["at"]["value"] == tl["point"][tk], k
        exact["t_exit_ms"] = tl["point"]["t_exit_ms"]
        assert hud["rows"]["efficiency"]["peak"]["value"] == tl["row"]["eff"] and hud["rows"]["kinetic_energy"]["peak"]["value"] == tl["row"]["KE"]
        # every HUD number: simulated, basis "shot_dynamics, replayed"
        for key, rw in hud["rows"].items():
            for part in ("now", "peak"):
                o = rw.get(part)
                if o and not o.get("absent") and key in ("best_speed", "best_energy"):  # TWIN-HONEST: says it is assumed
                    assert o["provenance"] == "assumed" and o["basis"] == "derived" and o["range"][0] < o["value"] < o["range"][1], (key, o)
                elif o and not o.get("absent"):
                    assert o["provenance"] == "simulated" and o["basis"] == "shot_dynamics, replayed", (key, part, o)
        for key in ("bolt_speed", "time", "Tp", "Ts", "axle", "tip"):
            assert hud["rows"][key]["now"] and not hud["rows"][key]["now"].get("absent"), key
        hud_dom = c.js("""(() => { const rows = {}; document.querySelectorAll('#hud-body tr[data-hud]').forEach((tr) => { rows[tr.dataset.hud] = { text: tr.innerText, prov: tr.querySelectorAll('.prov').length }; }); return rows; })()""")
        for key in ("bolt_speed", "Tp", "Ts", "axle", "tip", "efficiency", "time"):
            assert "shot_dynamics, replayed" in hud_dom[key]["text"] and hud_dom[key]["prov"] >= 1, (key, hud_dom[key])
        eff = c.js("(document.getElementById('toy-eff-mark').click(), PX2V.toy.note())")
        assert not eff["hidden"] and "-0.010" in eff["text"] and "upper estimate" in eff["text"], eff
        c.js("document.getElementById('toy-eff-mark').click()")

        # 10 shot times: the sample's scalars against the timeline's samples, T-state (0.1 % of the quantity's peak
        # over the shot's samples; floors 0.02 mm, 0.02 deg, 0.1 N; speeds: 0.1 % of their peak)
        t_taut = next(e["t_ms"] for e in P["events"] if e["name"] == "taut") * 1e-3
        rows = [r for r in tl["rows"] if r["t"] > t_taut and "blend" not in r["notes"]]
        pick = [rows[int(round(i))] for i in np.linspace(0, len(rows) - 1, 10)]
        units = {"Tp_N": "N", "Ts_N": "N", "beta_mm": "mm", "cam_phi_deg": "deg", "limb_tip_deg": "deg", "v_nock_mps": "m/s",
                 "v_bolt_mps": "m/s", "bolt_x_B": "mm", "nock_x": "mm", "cam_x": "mm", "cam_y": "mm"}
        bound = {}
        t_exit = tl["point"]["t_exit_ms"] * 1e-3
        for k, u in units.items():
            # loads and speeds: their peak over the shot; positions and angles: their excursion over the stroke (release
            # to exit: after it the bolt flies on, metres away)
            vals = np.array([r[k] for r in tl["rows"] if r[k] is not None and (u in ("N", "m/s") or r["t"] <= t_exit)], float)
            peak = float(np.max(np.abs(vals))) if u in ("N", "m/s") else float(np.max(vals) - np.min(vals))
            bound[k] = max(T_STATE_REL * peak, FLOORS.get(u, 0.0))
        state_rows, worst = [], {k: 0.0 for k in units}
        for r in pick:
            s = c.js(f"""(() => {{ const s = PX2V.toy.shotAt({r['t']!r}); const g = (k) => s.scalars[k] ? s.scalars[k].value : null;
                return {{ Tp_N: g('Tp_N'), Ts_N: g('Ts_N'), beta_mm: g('beta_mm'), cam_phi_deg: g('cam_phi_deg'), limb_tip_deg: g('limb_tip_deg'),
                  v_nock_mps: g('v_nock_mps'), v_bolt_mps: g('v_bolt_mps'), bolt_x_B: g('bolt_x_B'), nock_x: s.shapes.string_primary_left.points_B[0][0],
                  cam_x: s.poses.cam_left.origin_B[0], cam_y: s.poses.cam_left.origin_B[1], prov: s.scalars.Tp_N.provenance, basis: s.scalars.Tp_N.basis,
                  string: s.shapes.string_primary_left.points_B,
                  blend: PX2V.toy.shot().last.blend }}; }})()""")
            assert s["prov"] == "simulated" and s["basis"] == "shot_dynamics, replayed" and s["blend"] is None
            # the drawn string, round the nut's jaws and then straight, point by point as the timeline draws it (STRING-JAW)
            assert len(s["string"]) == len(r["string"]), (r["t"], s["string"], r["string"])
            assert np.abs(np.subtract(s["string"], r["string"])).max() <= 0.05, (r["t"], s["string"], r["string"])
            d = {}
            for k in units:
                if r[k] is None:
                    continue
                d[k] = abs(s[k] - r[k])
                worst[k] = max(worst[k], d[k])
                assert d[k] <= bound[k], (r["t"], k, s[k], r[k], bound[k])
            state_rows.append({"t_ms": r["t"] * 1e3, "segment": r["segment"], **{f"d_{k}": v for k, v in d.items()}})
        report["timeline"] = {"bolt_gr": G, "exact": exact, "t_state_bound": bound, "t_state_worst": worst, "rows": state_rows}

        # the release seam: blended inside the sim's slack interval, marked
        seam = c.js(f"""(() => {{ const t = PX2V.toy; t.shotAt({t_taut / 2!r}); const a = t.shot();
            document.getElementById('toy-seam-mark').click(); const n = t.note(); document.getElementById('toy-seam-mark').click();
            t.shotAt({t_taut * 1.01!r}); const b = t.shot(); return {{ blend: a.last.blend, mark: a.chips.seamMark, note: n, seam: a.seam, after: b.last.blend,
              g: a.last.g, g0: a.last.g0 }}; }})()""")
        assert seam["blend"]["kind"] == "seam" and 0 < seam["blend"]["w"] < 1 and seam["mark"], seam["blend"]
        assert seam["after"] is None
        assert "display" in seam["note"]["text"].lower() and f"{abs(seam['seam']['nock_mm']):.3f} mm" in seam["note"]["text"]
        assert f"{abs(seam['seam']['cam_deg']):.2f}°" in seam["note"]["text"]
        assert abs(seam["g"]["nock_x"] - seam["g0"]["nock_x"]) < abs(seam["seam"]["nock_mm"])  # between the two models
        report["seam"] = seam["seam"]

        # slow motion: 1/400 to the end of the ring-down (Gabriel 12-21; before, eased to 1/20 there); shown; changeable
        slow = c.js(r"""(() => { const t = PX2V.toy; t.reset('cocked'); t.frame(0); t.selectBolt(154); t.loadBolt(); t.frame(1 / 60);
            t.grab('trigger'); for (let k = 1; k <= 40 && !t.fired(); k++) t.frame(1 / 60, null, 4.2 * k / 40); t.release('trigger');
            const rows = []; let n = 0, wall = 0;  // past 12 ms in 0.1 s frames (the page's longest): 55 s of wobble at 1/400
            while (t.shot().run && n < 5000) { const dt = rows.length && rows.at(-1).t > 0.012 ? 0.1 : 1 / 60; t.frame(dt); n++; wall += dt; const s = t.shot(); if (s.run) rows.push({ t: s.run.t, f: s.factor, chip: s.chips.stime, ph: s.run.phase }); }
            for (let k = 0; k < 3; k++) t.frame(0.2);
            const s = t.shot();
            return { first: rows.slice(0, 3), mid: rows.filter((r) => r.t > 0.03 && r.ph === 'run').slice(0, 2), n, wall, end: { restDone: s.restDone, chips: s.chips, loaded: s.loaded },
              latch: t.latch(), lever: t.state().parts.lever.x, holder: t.sample().string_holder, trig: t.trig() }; })()""")
        ev = {e["name"]: e["t_ms"] for e in P["events"]}
        assert all(abs(r["f"] - 1 / 400) < 1e-15 and "1/400×" in r["chip"] for r in slow["first"]), slow["first"]
        assert all(abs(r["f"] - 1 / 400) < 1e-15 and "1/400×" in r["chip"] for r in slow["mid"]) and slow["mid"], slow["mid"]
        t_last = P["series"]["t"][-1] * 1e3  # the baked run's last time (ringdown.py's end, the event 'end')
        assert abs(t_last - ev["end"]) < 1e-6
        assert slow["end"]["restDone"][-1]["key"].startswith("154gr") and abs(slow["end"]["restDone"][-1]["t_end_ms"] - t_last) < 1e-9
        assert slow["latch"]["latch"] == "open" and slow["holder"] == "brace" and not slow["latch"]["cocked"]
        assert slow["end"]["loaded"] is None and "rest, uncocked" in slow["end"]["chips"]["shot"]
        changed = c.js("(() => { document.getElementById('toy-chip-stime').click(); PX2V.toy.frame(1 / 60); PX2V.toy.frame(0.2); const s = PX2V.toy.shot(); document.getElementById('toy-chip-stime').click(); document.getElementById('toy-chip-stime').click(); document.getElementById('toy-chip-stime').click(); document.getElementById('toy-chip-stime').click(); PX2V.toy.frame(0.2); return { f: s.slow0, chip: s.chips.stime, back: PX2V.toy.shot().slow0 }; })()")
        assert abs(changed["f"] - 1 / 1000) < 1e-15 and "1/1000×" in changed["chip"] and abs(changed["back"] - 1 / 400) < 1e-15, changed
        report["slow"] = {"launch_factor": slow["first"][0]["f"], "ring_factor": slow["mid"][0]["f"] if slow["mid"] else None,
                          "frames": slow["n"], "wall_s": slow["wall"], "run_end_ms": ev["end"]}

        # the wobble after the shot: Play's end, time on screen and coming to rest against the timeline's
        report["ring"] = {}
        for g in (190, 250, None):
            _get(base, f"/api/twin/toy_pack?build={BUILD}&part=shot&bolt_gr={_label(g)}&ea_kN={ea}")
            q = c.js(RING_JS.replace("%BUILD%", json.dumps(BUILD)).replace("%GR%", json.dumps(g)).replace("%EA%", json.dumps(ea)))
            report["ring"][_label(g)] = q
            assert abs(q["play_end_ms"] - q["tl_end_ms"]) <= q["tl_step_ms"], (g, q)
            assert q["play_wall_s"] >= q["tl_wall_s"] - 1.5 / 60, (g, q)  # a frame's rounding of the start
            assert q["left"]["nock_mm"] < 0.1 and q["left"]["tip_mm"] < 0.1 and q["left"]["cam_deg"] < 0.1, (g, q)
            # no jump: the blend to rest never moves the string faster than the run itself did
            assert q["settle_step_mm"] <= q["ring_step_mm"], (g, q)
        c.js(FIRE_JS.replace("%GR%", "190"))
        rg = c.js(REGRAB_JS.replace("%T%", "0.09"))
        assert rg["before"] == "run" and rg["run"] is None and rg["fired"] is None and rg["held"], rg
        report["ring"]["regrab_at_90ms"] = rg

        # ---------------------------------------------------- 3. packs: grid, computing once, own run, no fetch at the break
        log = c.js("PX2V.toy.shot().log")
        grid_rows = [r for r in log if r["key"].startswith(("154gr", "250gr", "400gr"))]
        assert grid_rows and all(r["computing"] is False and r["cache"] == "hit" for r in grid_rows), grid_rows
        g203 = c.js(r"""(async () => { const t = PX2V.toy; t.reset('cocked'); t.frame(0); t.selectBolt(203); t.loadBolt(); t.frame(0);
            const during = t.shot().chips.bolt; const k = t.shot().loaded.key; const w = t.shotWait(k); if (w) await w; t.frame(1 / 60); t.frame(0.2);
            const after = t.shot().chips.bolt; t.loadBolt(); t.frame(0); t.loadBolt(); t.frame(0.2);
            const again = t.shot(); return { during, after, againChip: again.chips.bolt, log: again.log.filter((r) => r.key.startsWith('203gr')), key: k }; })()""")
        assert "computing" in g203["during"] and "computing" not in g203["after"] and "computing" not in g203["againChip"], g203
        # computing: not on the server's grid (the server bakes it on request; on a PC that baked it before, its disk cache
        # answers, still one fetch); asked once, then kept by the page
        assert len(g203["log"]) == 1 and g203["log"][0]["computing"] is True and g203["log"][0]["cache"] in ("baked", "hit"), g203["log"]
        p203 = _port(c, base, 203, ea)
        assert p203["manifest_bolt_gr"] == 203.0 and p203["mode"] == "bolt"
        assert p203["series_worst_rel"] <= T_PORT and p203["bow_worst_rel"] <= T_PORT
        pk203 = p203.pop("pack")
        assert pk203["headline"]["row"]["bolt_gr"] == 203.0
        v = {g: json.loads(_get(base, f"/api/twin/toy_pack?build={BUILD}&part=shot&bolt_gr={g}&ea_kN={ea}")[0])["headline"]["row"]["v_bolt_mps"] for g in (200, 210)}
        v203 = pk203["headline"]["row"]["v_bolt_mps"]
        assert v203 not in v.values()  # its own run, not a neighbour's
        f203 = c.js(FIRE_JS.replace("%GR%", "203"))
        assert f203["after"]["run"]["key"] == g203["key"] and f203["after"]["log"] == f203["before"]["log"]
        c.js("(PX2V.toy.reset('rest'), PX2V.toy.frame(0))")
        report["packs"] = {"grid": grid_rows, "g203": {"log": g203["log"], "chip_during": g203["during"], "v_bolt_mps": v203,
                                                       "v_200_210": v, "t_port_worst": [p203["series_worst_rel"], p203["bow_worst_rel"]]}}

        # ---------------------------------------------------- 4. dry fire, rest, cocking again; blocked
        # the dry pack's wait in its own bounded call (a hang reports the fetch log instead of stalling the CDP socket)
        dw = c.js(r"""(async () => {
            const t = PX2V.toy; t.reset('cocked'); t.frame(0); t.frame(1 / 60);
            const key = 'dry@' + t.shot().sel.ea; const w = t.shotWait(key); let timedOut = false;
            if (w) await Promise.race([w, new Promise((r) => setTimeout(() => { timedOut = true; r(); }, 240000))]);
            return { key, timedOut, has: !!w, log: t.shot().log.filter((r) => r.key === key) }; })()""")
        assert not dw["timedOut"] and dw["log"] and not dw["log"][-1]["error"], dw
        dry = c.js(r"""(() => {
            const t = PX2V.toy, L = t.linkage, out = {};
            const goto = (deg, n = 40, settle = 3000) => { const st = t.state().parts.lever.x; for (let j = 1; j <= n; j++) { t.target('lever', st + (deg - st) * j / n); t.step(50); } t.step(settle); };
            const logBefore = t.shot().log.length;
            t.grab('trigger'); for (let i = 1; i <= 40 && !t.fired(); i++) t.frame(1 / 60, null, 4.2 * i / 40); t.release('trigger');
            t.frame(0.2);
            out.start = { run: t.shot().run, chips: t.shot().chips, log: t.shot().log.length, logBefore };
            let n = 0, settle = null;
            while (t.shot().run && n < 9000) { t.frame(1 / 60);  // DRYFIRE-RING: 0.19 s of motion at 1/400 is about 75 s
               n++; const s = t.shot(); if (s.run && s.run.phase === 'settle' && !settle) settle = { t: s.run.t, blend: s.last && s.last.blend }; }
            for (let k = 0; k < 3; k++) t.frame(0.2);
            const s = t.shot();
            out.end = { restDone: s.restDone.at(-1), chips: s.chips, latch: t.latch(), lever: t.state().parts.lever.x, holder: t.sample().string_holder, trig: t.trig(), settle, postShot: s.postShot,
              nut: -t.sample().poses.nut.angle_deg, sear: -t.sample().poses.sear.angle_deg };
            document.getElementById('toy-end-mark').click(); out.endNote = t.note(); document.getElementById('toy-end-mark').click();
            t.grab('trigger'); t.target('trigger', 2); for (let i = 0; i < 30; i++) t.frame(1 / 60); out.trigHeld = t.trig().x; t.release('trigger');
            for (let i = 0; i < 90; i++) t.frame(1 / 60); out.trigBack = t.trig().x;
            // cock again, no reset: lever to the rear stop and back to the stow stop
            t.grab('lever'); t.step(1);
            for (let a = L.lo; a < L.hi + 3; a += 3) goto(a, 10, 300);
            goto(L.hi + 3); for (let a = L.hi; a > L.lo; a -= 3) goto(a, 10, 300);
            goto(L.lo - 2); t.release('lever'); t.step(2000); t.frame(1 / 60);
            out.recock = { latch: t.latch(), trig: t.trig(), rule: t.loadRule() };
            t.grab('trigger'); for (let i = 1; i <= 40 && !t.fired(); i++) t.frame(1 / 60, null, 4.2 * i / 40); t.release('trigger');
            out.recock.fired = t.fired() && t.fired().record.shot; t.reset('rest'); t.frame(0);
            return out; })()""")
        st, en = dry["start"], dry["end"]
        assert st["run"]["dry"] and st["run"]["key"].startswith("dry@") and st["log"] == st["logBefore"]
        assert st["chips"]["dry"] and st["chips"]["dryText"] == "DRY FIRE: no bolt on the string"
        dry_end = next(e["t_ms"] for e in packs[None]["events"] if e["name"] == "end")
        # DRYFIRE-RING: far past the string's first stop (6.8 ms), to the bolt's settle test
        ring_sum = packs[None]["headline"]["ring_summary"]
        assert ring_sum["stop_reason"] == "settled" and dry_end > 10 * ring_sum["audited_end_ms"], ring_sum
        # the run's end is the event `end` (ringdown.py stops between two 10 us records); the run's last stored
        # record is the last one at or before it (no extrapolation past the sim's records): within one record step
        rec_ms = 1e-2  # toy_shot_pack.REC_US
        assert 0 <= dry_end - packs[None]["series"]["t"][-1] * 1e3 < rec_ms + 1e-9
        assert abs(en["restDone"]["t_end_ms"] - packs[None]["series"]["t"][-1] * 1e3) < 1e-9 and en["restDone"]["dry"]   # to the run's end
        assert en["settle"]["blend"]["kind"] == "dry_settle" and "not modelled" in en["settle"]["blend"]["text"]
        assert en["chips"]["endMark"] and "not modelled" in dry["endNote"]["text"] and not dry["endNote"]["hidden"]
        assert en["latch"]["latch"] == "open" and en["holder"] == "brace" and not en["latch"]["cocked"] and en["lever"] == pytest.approx(c.js("PX2V.toy.P.th_stow") / math.pi * 180, abs=1e-9)
        assert "rest, uncocked" in en["chips"]["shot"]
        assert abs(en["nut"] - en["postShot"]["nut_deg"]) < 1e-9 and abs(en["sear"] - en["postShot"]["sear_deg"]) < 1e-9   # where the sim leaves them
        # Gabriel 12-20 (the sear roller clipped the trigger): after the shot the trigger rests where the open sear's roller
        # holds it (the timeline's after-shot poses: trigger 15.3 deg), live against its spring above that floor
        floor = c.js(f"PX2V.toy.rollFloor({en['postShot']['sear_deg']!r})")
        assert floor > 1.0 and dry["trigHeld"] == pytest.approx(floor, abs=1e-9) and dry["trigBack"] == pytest.approx(floor, abs=1e-9)
        rc = dry["recock"]
        assert rc["latch"]["cocked"] and rc["latch"]["holder"] == "nut" and rc["trig"]["broken"] is False and rc["rule"]["ok"]
        assert rc["fired"] and rc["fired"]["started"]
        report["dry"] = {"run_end_ms": en["restDone"]["t_end_ms"], "settle_blend": en["settle"]["blend"]["text"], "after": "rest, uncocked",
                         "recocked_and_fired": True}

        blocked = c.js(r"""(() => {
            const t = PX2V.toy; const goto = (deg, n = 20, settle = 2000) => { const st = t.state().parts.lever.x; for (let j = 1; j <= n; j++) { t.target('lever', st + (deg - st) * j / n); t.step(50); } t.step(settle); };
            t.reset('cocked'); t.frame(0); t.grab('lever'); t.step(1); goto(20); t.frame(0);
            const rule = t.loadRule(); const loaded = t.loadBolt(); t.release('lever'); t.step(10); t.frame(0);
            t.grab('trigger'); for (let i = 1; i <= 40 && !t.fired(); i++) t.frame(1 / 60, null, 4.2 * i / 40); t.release('trigger');
            for (let i = 0; i < 30; i++) t.frame(1 / 60); t.frame(0.2);
            const s = t.shot(); document.getElementById('toy-shot-mark').click(); const n = t.note(); document.getElementById('toy-shot-mark').click();
            const r = { rule, loaded, rec: t.fired().record, run: s.run, chips: s.chips, note: n, holder: t.sample().string_holder, F: t.sample().scalars.string_force_N?.value ?? null };
            t.reset('rest'); t.frame(0); return r; })()""")
        assert blocked["rule"]["ok"] is False and blocked["loaded"] is False  # BOLT-CARRIAGE: no bolt goes on with the carriage there
        assert blocked["rec"]["blocked"] == "carriage in the string path, no model" and blocked["rec"]["shot"]["started"] is False
        assert blocked["run"]["phase"] == "blocked" and "no shot: no model" in blocked["chips"]["shot"]
        assert "No model exists" in blocked["note"]["text"] and blocked["holder"] == "nut" and blocked["F"] is not None
        report["blocked"] = {"record": blocked["rec"]["blocked"], "chip": blocked["chips"]["shot"]}

        # ---------------------------------------------------- 5. "Load bolt" along the returning lever: the timeline's rule
        sk = run_build(BUILD).sims["stow_kinematics"]["samples"]
        smp = sorted(sk, key=lambda s: s["rear_pin_x_B"])
        xs = np.array([s["rear_pin_x_B"] for s in smp])
        clr = np.array([clearance_mm(s["rear_pin_x_B"], s["rear_pin_z_B"], s["tilt_deg"]) for s in smp])
        steps = c.js(r"""(() => {
            const t = PX2V.toy; const goto = (deg, n = 20, settle = 2000) => { const st = t.state().parts.lever.x; for (let j = 1; j <= n; j++) { t.target('lever', st + (deg - st) * j / n); t.step(50); } t.step(settle); };
            t.reset('cocked'); t.frame(0); t.grab('lever'); t.step(1); goto(31.5);
            const rows = [];
            for (let k = 0; k < 10; k++) { const a = 31.5 - k * (31.5 - 7.5) / 9; goto(a); t.frame(0); const r = t.loadRule(); const s = t.shot();
              let note = null; if (s.chips.load.markVisible) { document.getElementById('toy-load-mark').click(); note = t.note(); document.getElementById('toy-load-mark').click(); }
              rows.push({ target: a, theta: r.theta, xR: r.xR, latched: r.latched, page_clr: r.clr, ok: r.ok, disabled: s.chips.load.disabled, mark: s.chips.load.markVisible, note }); }
            t.release('lever'); t.reset('rest'); t.frame(0); return rows; })()""")
        rule_rows = []
        for r in steps:
            c_py = float(np.interp(r["xR"], xs, clr)) if xs[0] <= r["xR"] <= xs[-1] else None
            ok_py = bool(r["latched"] and c_py is not None and c_py >= 0)
            assert r["disabled"] == (not ok_py) and r["ok"] == ok_py, (r, c_py)
            assert r["mark"] == (not ok_py)
            if not ok_py:
                assert "bolt's place" in r["note"]["text"] or "not cocked" in r["note"]["text"], r["note"]
            rule_rows.append({"lever_deg": r["theta"], "xR": r["xR"], "clearance_mm": c_py, "page_clearance_mm": r["page_clr"], "enabled": not r["disabled"], "rule": ok_py})
        assert any(r["rule"] for r in rule_rows) and any(not r["rule"] for r in rule_rows)
        report["load_rule"] = {"rows": rule_rows}
    finally:
        hb.close()
        out = REPO / "audit_out"
        out.mkdir(exist_ok=True)
        (out / "toy_shot_report.json").write_text(json.dumps(report, indent=1, default=str), encoding="utf-8", newline="\n")


# ---------------------------------------------------------------------------------------------- PLAY-SHOT-START
# Gabriel 12-21: "Sometimes in the twin in play mode, shooting only affects the trigger mechanism and not string". Every
# state in which a break left the string still: from each, the string goes with the trigger parts, or the page says why
# not, nothing was fired and the lever answers.
PSS_JS = r"""// PLAY-SHOT-START: a user's hands on the page (test clock), and a server that can be made to fail
window.PSS = (() => {
  const t = PX2V.toy, real = window.fetch, S = { mode: null, calls: 0 };
  window.fetch = (u, o) => {
    if (!S.mode || !/part=shot/.test(String(u))) return real(u, o);
    S.calls++;
    if (S.mode === 'down') return Promise.reject(new TypeError('Failed to fetch'));
    if (S.mode === '500') return Promise.resolve(new Response('{}', { status: 500 }));
    if (S.mode === '202') return Promise.resolve(new Response('{"status":"warming"}', { status: 202 }));
    return new Promise(() => {}); // hang
  };
  const nap = (ms) => new Promise((r) => setTimeout(r, ms));
  const run = (s, dt = 1 / 60) => { for (let k = 0; k < Math.round(s / dt); k++) t.frame(dt); };
  const pull = (after = 0.05) => { t.grab('trigger'); for (let k = 1; k <= 40; k++) t.frame(1 / 60, null, 4.2 * k / 40); t.release('trigger'); run(after); };
  const lever = (deg) => { const st = t.state().parts.lever.x; for (let j = 1; j <= 40; j++) { t.target('lever', st + (deg - st) * j / 40); t.step(100); } t.step(2000); t.frame(0); };
  const see = () => { const s = t.sample(), f = t.fired(), c = t.shot(), L = t.shotCtl.latchedGeo; t.flushChips(); return { phase: c.run && c.run.phase, t_ms: c.run ? c.run.t * 1e3 : null,
    refused: f && f.refused, why: f && f.record.shot.why || null, say: t.say ? t.say() : null, chip: c.chips.shotHidden ? null : c.chips.shot, holder: s.string_holder, F: s.scalars.string_force_N?.value ?? null,
    string_moved_mm: Math.abs(s.shapes.string_primary_left.points_B[0][0] - L.nock_x), replay_ms: f ? f.tReplay_ms : null, nut: -s.poses.nut.angle_deg, sear: -s.poses.sear.angle_deg, trig: t.trig().x, broken: t.trig().broken,
    lever: t.state().parts.lever.x, lever_free: t.leverNodes ? t.leverNodes() > 0 : null, cocked: t.latch().cocked }; };
  const settle = async (ok, s = 20) => { for (let k = 0; k < s * 10 && !ok(); k++) { await nap(100); t.frame(0.1); } };
  // cocked, a bolt (or none) on the rail; wait: until its pack is here
  const cock = async (gr, wait = true) => { t.reset('cocked'); t.frame(0); if (gr) { t.selectBolt(gr); t.loadBolt(); } t.frame(1 / 60); if (wait) { const w = t.shotWait(gr ? t.shot().loaded.key : 'dry@' + t.shot().sel.ea); if (w) await w; } t.frame(1 / 60); };
  const forget = (gr) => { const k = (gr ? gr + 'gr' : 'dry') + '@' + t.shot().sel.ea; t.shotCtl.packs.delete(k); t.shotCtl.failed?.delete(k); };
  return { t, S, nap, run, pull, lever, see, settle, cock, forget };
})()"""

STATES_JS = r"""(async () => { const { t, S, run, pull, lever, see, settle, cock, forget } = PSS, o = {}; t.pause(true); t.queueDraw(true);
  const running = () => t.shot().run?.phase === 'run', refused = () => !!t.fired()?.refused;
  const letGo = (deg) => { t.grab('lever'); t.step(1); lever(deg); t.release('lever'); run(0.5); };
  const grab = () => { const g = t.grab('lever'); t.step(1); const held = t.state().parts.lever.held; t.release('lever'); t.step(1); return g !== null && held; };
  await cock(250); o.latched = see();
  pull(1); o.stowed = see();
  await cock(250); letGo(8.5); pull(1); o.near_stop = see();                         // let go a little above the stop
  await cock(400); letGo(7.3); pull(2); o.over_above = see();                        // a bolt whose string swings over the carriage's hump
  letGo(5); pull(1); o.over_then = see();                                           // pushed home, shot again, no Reset
  t.reset('cocked'); forget(400); await cock(400, false); letGo(8.5); pull(0); o.over_wait = see();   // its run not here yet:
  await settle(refused); run(1); o.over_late = see(); letGo(5); pull(1); o.over_late_then = see();  // judged when it comes
  await cock(250); letGo(12); pull(0); o.above_break = see(); run(2); o.above = see();   // the carriage in the way
  o.above_grab = grab(); letGo(5); pull(1); o.above_then = see();                    // pushed home, shot again, no Reset
  t.reset('cocked'); forget(250); S.mode = 'down'; await cock(250, false); S.calls = 0; pull(1); o.down_wait = see();
  await settle(refused); run(1); o.down = see(); o.down_grab = grab();
  S.mode = null; pull(0.05); await settle(running); run(1); o.down_then = see();       // the server is back
  t.reset('cocked'); forget(250); S.mode = '500'; await cock(250, false); pull(0.1); S.mode = null; await settle(running); run(1); o.one_error = see();
  t.reset('cocked'); forget(250); S.mode = 'hang'; await cock(250, false); pull(0.1); run(70, 0.1); o.late = see(); o.late_grab = grab();
  t.reset('cocked'); t.shotCtl.fetching.clear(); await cock(250, false); pull(0.1); o.wait = see(); o.wait_grab = grab(); o.wait_after = see();
  t.shotCtl.fetching.clear(); S.mode = null; run(1); pull(0.05); await settle(running); run(1); o.wait_then = see();
  await cock(250); const C = t.shotCtl.C; t.reset('cocked'); forget(250); t.shotCtl.C = null; await cock(250); pull(0.05); await settle(running, 5); run(1); o.no_constants = see();
  t.shotCtl.C = C; t.reset('cocked'); forget(250);
  await cock(250); t.setEa(t.shot().sel.ea); pull(0); for (let k = 0; k < 4; k++) t.frame(1); o.slow_frames = see(); o.slow_grab = grab(); // one frame a second
  await cock(250); pull(0); for (let k = 0; k < 600 && !t.grab('lever'); k++) t.frame(1 / 30); t.step(1);   // the wobble cut short
  const L = t.linkage; for (let a = 10; a < L.hi + 3; a += 10) lever(a); lever(L.hi + 3); for (let a = L.hi; a > L.lo; a -= 10) lever(a); lever(5); t.release('lever'); run(0.5);
  pull(0.05); await settle(running); run(1); o.second = see();
  await cock(null); letGo(8.5); pull(0.05); run(1); o.dry_above = see();   // no bolt: the string's rebound would meet the carriage
  letGo(5); pull(1); o.dry_home = see();
  t.reset('rest'); t.frame(0); return o; })()"""

# the drawn CAD meshes, every mesh edge sampled at 0.2 mm, each loaded run at its own limit (mode.js clearDeg). The bolt: the
# carriage under the drawn bolt's own outline (its lowest point at each y, swept forward), at the highest limit. The string:
# from its surface to the carriage, wherever it passes (x up to its farthest forward point) in the whole height band the
# drawn string moves in (a lower bound). That band is the same for every run (z 25.0 to 25.5); what differs is how far
# forward the string swings. Dry (x +114) and at 400 gr (x -6) it passes over the carriage's hump; at 250 gr (x -20) only
# over its low rear edge. The bolt over the hump was 100 gr (x +33) until the limb tips got 15 g lighter on 12-29: its string now
# stops at x -27, and of the ten bolts tried from 100 to 400 gr only 400 passes CLEAR_FRONT_X (CAM-FACTOR-TEST). edge_mm: a string that reaches just as far as CLEAR_FRONT_X, with the lever at CLEAR_DEG
CLEAR_JS = r"""(async () => { const { t, cock } = PSS, A = PX2V.anim, M = await import('/web/3d/toy/mode.js'), ctl = t.shotCtl;
  await cock(null); await cock(400); await cock(250);
  const V = A.rigid.carriage.nodes[0].mesh.position.constructor, live = { sample: { shapes: {}, poses: {}, scalars: {}, notes: [], forces: [] }, payload: { bowSerial: 0 }, bowOn: null };
  const swept = {};
  for (const [key, P] of ctl.packs) { const s = swept[key] = { x: -1e9, z0: 1e9, z1: -1e9 }; ctl.run = { key, phase: 'run', t: 0, w: 0 };
    for (let i = 0; i < 4000; i++) { ctl.run.t = P.tEnd_s * i / 4000; s.x = Math.max(s.x, ctl.write(live).g.nock_x); for (const p of live.sample.shapes.string_primary_left.points_B) { s.z0 = Math.min(s.z0, p[2]); s.z1 = Math.max(s.z1, p[2]); } } } ctl.end();
  const edges = (m, f) => { m.updateWorldMatrix(true, false); const P = m.geometry.attributes.position, ix = m.geometry.index, W = [], n = ix ? ix.count : P.count;
    for (let i = 0; i < P.count; i++) W.push(new V().fromBufferAttribute(P, i).applyMatrix4(m.matrixWorld));
    for (let i = 0; i < n; i += 3) for (let k = 0; k < 3; k++) { const a = W[ix ? ix.getX(i + k) : i + k], b = W[ix ? ix.getX(i + (k + 1) % 3) : i + (k + 1) % 3], c = Math.max(1, Math.ceil(a.distanceTo(b) / 0.2));
      for (let j = 0; j < c; j++) f(a.x + (b.x - a.x) * j / c, a.y + (b.y - a.y) * j / c, a.z + (b.z - a.z) * j / c); } };
  const low = new Map(); PX2V.S.shot.bolt.group.traverse((o) => { if (o.isMesh) edges(o, (x, y, z) => { const k = Math.round(y / 0.25); if (!(low.get(k) <= z)) low.set(k, z); }); });
  const carriage = (f) => { for (const n of A.rigid.carriage.nodes) edges(n.mesh, f); };
  // beside the string's path the gap in height, in front of it the distance to its farthest forward point
  const under = (s) => { let g = 1e9; carriage((x, y, z) => { const h = Math.max(s.z0 - z, z - s.z1) - %R%, ahead = x - s.x - %R%; g = Math.min(g, ahead <= 0 ? h : Math.hypot(ahead, Math.max(0, h))); }); return g; };
  const runs = {}; for (const [key, s] of Object.entries(swept)) { const P = ctl.packs.get(key), deg = M.clearDeg(P); t.pose(deg); runs[key.split('@')[0]] = { deg, front_x: s.x, page_front_x: P.xFront, string_mm: under(s) }; }
  t.pose(M.CLEAR_DEG); let bolt = 1e9; carriage((x, y, z) => { const m = low.get(Math.round(y / 0.25)); if (m !== undefined) bolt = Math.min(bolt, m - z); });
  const edge = under({ ...Object.values(swept)[0], x: M.CLEAR_FRONT_X });
  t.reset('rest'); t.frame(0); return { stop: t.linkage.lo, deg: M.CLEAR_DEG, over_deg: M.CLEAR_OVER_DEG, dry_deg: M.CLEAR_DRY_DEG, bolt_mm: bolt, edge_mm: edge, runs }; })()"""


@pytest.mark.skipif(BROWSER is None, reason="no Edge/Chrome for the headless test")
def test_every_break_shoots_or_says_why(twin_server):
    base = twin_server
    ea = float(json.loads(_get(base, f"/api/twin/run_info?build={BUILD}")[0])["ea_kN"]["default"])
    for g in (400, 250, None):
        _get(base, f"/api/twin/toy_pack?build={BUILD}&part=shot&bolt_gr={_label(g)}&ea_kN={ea}")
    hb = Headless(BROWSER, 1600, 1000, GPU, QUIET_FLAGS, tag="px2toyss_")
    try:
        c = hb.page()
        c.call("Page.enable")
        c.call("Runtime.enable")
        c.keep_visible()
        c.goto(f"{base}{PAGE}")
        c.wait(READY, 600)
        c.js(PSS_JS + "; 0")
        s = c.js(STATES_JS)
        r_string = string_spec()["runs"]["string_primary"]["d_mm"] / 2
        clear = c.js(CLEAR_JS.replace("%R%", repr(r_string))) if "CLEAR_DEG" in (TOY / "mode.js").read_text(encoding="utf-8") else None
    finally:
        hb.close()
    out = REPO / "audit_out"
    out.mkdir(exist_ok=True)
    (out / "toy_shot_start_report.json").write_text(json.dumps({"states": s, "clear": clear}, indent=1), encoding="utf-8", newline="\n")
    held, latch0 = s["latched"]["string_moved_mm"], s["latched"]  # (the drawn string's seat against the latched sample)
    bad = {}

    def check(name, ok):
        if not ok:
            bad[name] = s.get(name)

    def shoots(q):  # the string has left, the nut and sear are open, on one clock
        return q["phase"] == "run" and q["holder"] == "free" and q["string_moved_mm"] > held + 5 and q["replay_ms"] > 1 and q["nut"] > latch0["nut"] + 10

    def nothing_fired(q, words):  # the string on the nut with its force, the nut not opened, the lever free, the reason said
        return (q["holder"] == "nut" and q["F"] == latch0["F"] and abs(q["string_moved_mm"] - held) < 1e-9 and abs(q["nut"] - latch0["nut"]) < 1
                and not q["replay_ms"] and q["lever_free"] is True and words in (q["say"] or ""))

    for k in ("stowed", "near_stop", "over_then", "over_late_then", "above_then", "down_then", "one_error", "wait_then", "no_constants", "second", "dry_home"):
        check(k, shoots(s[k]))
    for k in ("over_above", "over_late"):
        check(k, nothing_fired(s[k], "Push the lever fully home, then shoot"))
    check("over_wait", nothing_fired(s["over_wait"], "Loading this shot"))
    check("above", nothing_fired(s["above"], "Push the lever fully home, then shoot"))
    check("dry_above", nothing_fired(s["dry_above"], "Push the lever fully home, then shoot"))
    check("above_break", nothing_fired(s["above_break"], "not fully home"))
    check("down_wait", nothing_fired(s["down_wait"], "Loading this shot"))
    check("wait", nothing_fired(s["wait"], "Loading this shot"))
    check("down", nothing_fired(s["down"], "could not be loaded") and "Pull the trigger to try again" in (s["down"]["say"] or ""))
    check("late", nothing_fired(s["late"], "still computing"))
    for k in ("above", "down", "late"):  # the trigger is back at rest and can break again
        check(f"{k} trigger", s[k]["trig"] == 0 and s[k]["broken"] is False)
    for k in ("above_grab", "down_grab", "late_grab", "wait_grab", "slow_grab"):
        check(k, s[k] is True)
    check("wait_after", s["wait_after"].get("refused") is None and s["wait_after"]["holder"] == "nut" and s["wait_after"]["say"] is None)
    # one frame a second: the shot keeps its 1/400 (10 ms in 4 s), so the bolt has left and the lever is free
    check("slow_frames", s["slow_frames"]["t_ms"] == pytest.approx(10.0, abs=0.3))
    assert not bad, json.dumps(bad, indent=1)
    assert clear and clear["bolt_mm"] >= 1.0 and clear["edge_mm"] >= 1.0, clear
    q = clear["runs"]
    assert (q["250gr"]["deg"], q["400gr"]["deg"], q["dry"]["deg"]) == (clear["deg"], clear["over_deg"], clear["dry_deg"]), clear
    for r in q.values():
        assert clear["stop"] < r["deg"] and r["string_mm"] >= 1.0 and abs(r["front_x"] - r["page_front_x"]) < 0.1, clear
    assert q["dry"]["front_x"] > 0, clear
    # the levers let go above the stop stand where they were put: under 250 gr's limit, over 400 gr's
    assert clear["over_deg"] < s["over_above"]["lever"] < s["near_stop"]["lever"] <= clear["deg"], clear
