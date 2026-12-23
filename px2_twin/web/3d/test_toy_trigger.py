"""TOY-TRIG (Play mode, Gabriel 12-14): grab the trigger, pull it a bit and let go: the string load pushes it back;
further, it stays; past the break it releases.

Model against model, every reference computed here from the packs the page itself loads and from the build's latch sim
(no number pinned):
1. dragged with the hand (core events, 0.25 deg/s): at 20 trigger angles the page's finger force, N_ns, N_st and the
   nut, sear and trigger poses equal latch_contact's own _finger_torque / _pull_pose at the page's angle, at the build's
   latched force, within T-grid; mouse and touch grab the trigger through an enlarged hit area (orbit suspended), also
   in the Trigger close-up;
2. the page's trigger step (trigger.js) against px2_twin.toy.trigger_model: simulate_trigger for four scripts (pull to
   1 deg and let go, to 2.5 deg, a let-go inside the friction-held band, a slow pull through the break) within T-port
   on every state after every step; the same four gestures through the page's frame loop at 60 Hz and 30 Hz, every
   substep replayed by trigger_model.step on the targets the page used (T-port), with the reference's end state
   (rest / stays where left, within T-grid of the reference's angle / break);
3. the gauge: finger now, the sim's value, the 10 N minimum, 15 N target and 45 N cap with provenances; the finger arrow scales with
   the live force; with nothing latched the trigger has its spring alone and the gauge says so; the band's marker;
4. the break: a `break` event with the full state; nut and sear play the release replay (the dry fire's shot pack, release,
   interpolated here at the page's replay time); the lever, latch and string do not respond; the strip says the shot
   is not in this build yet; reset('cocked') restores the latched state field by field; a break with the lever not
   stowed is flagged blocked.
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

BROWSER = os.environ.get("PX2_BROWSER") or next((b for b in BROWSERS if Path(b).exists()), None)
GPU = gpu_flags("--no-proxy-server")
BUILD = "p2_sized"
PAGE = f"/web/3d/ws_v/a/index.html?build={BUILD}&nodense=1&shadows=0&play=1"
READY = "document.body && document.body.dataset.vaReady === '1' && window.PX2V && PX2V.ready && PX2V.toy && PX2V.toy.on"
T_PORT = 1e-9
FLOORS = {"deg": 0.02, "mm": 0.02, "N": 0.1}
T_GRID_REL = 1e-3
PACK_BAKE_TIMEOUT_S = 1700


# ---------------------------------------------------------------------------------------------- static
def test_trigger_files_are_pure():
    for name, allowed in (("trigger.js", []), ("trigger_live.js", [])):
        code = "\n".join(re.sub(r"//.*", "", ln) for ln in (TOY / name).read_text(encoding="utf-8").splitlines())
        assert re.findall(r"^\s*import\b.*?from\s+\"([^\"]+)\"", code, re.M) == allowed, name
        for word in ("document", "window", "THREE", "requestAnimationFrame", "performance", "Date", "Math.random"):
            assert not re.search(rf"\b{re.escape(word)}\b", code), f"{name} uses {word}"


def test_default_page_requests_no_trigger_file():
    """Without ?play=1 nothing of Play is imported statically (mode.js is a dynamic import; the toy files import each
    other only)."""
    for f in (V3D / "viewer.js", V3D / "ws_v" / "a" / "index.html"):
        if f.exists():
            t = f.read_text(encoding="utf-8")
            assert "trigger.js" not in t and "trigger_gauge" not in t and "trigger_live" not in t, f


# ---------------------------------------------------------------------------------------------- helpers
def _b64f(s: str) -> np.ndarray:
    raw = base64.b64decode(s)
    return np.array(struct.unpack(f"<{len(raw) // 8}d", raw))


def _rel(a: float, b: float, scale: float) -> float:
    return abs(a - b) / max(abs(b), scale)


def _bake_packs(base: str) -> dict[str, float]:
    """Play's packs, asked once before any page opens (a cold trigger pack bakes for about 800 s; trigger_loads reads
    the trigger pack, so it is asked after it)."""
    import urllib.request
    from concurrent.futures import ThreadPoolExecutor

    def one(part: str) -> float:
        t0 = time.time()
        with urllib.request.urlopen(f"{base}/api/twin/toy_pack?build={BUILD}&part={part}", timeout=PACK_BAKE_TIMEOUT_S) as r:
            assert r.status == 200, (part, r.status)
            r.read()
        return round(time.time() - t0, 1)

    def trig() -> tuple[float, float]:
        return one("trigger"), one("trigger_loads")

    with ThreadPoolExecutor(4) as ex:
        fs = {p: ex.submit(one, p) for p in ("cocking", "lever", "latch")}
        ft = ex.submit(trig)
        secs = {p: f.result() for p, f in fs.items()}
        secs["trigger"], secs["trigger_loads"] = ft.result()
    print(f"toy packs served (s): {secs}")
    return secs


B64 = "const b64 = (f) => { const u = new Uint8Array(f.buffer, 0, f.length * 8); let r = ''; for (let i = 0; i < u.length; i += 0x8000) r += String.fromCharCode.apply(null, u.subarray(i, i + 0x8000)); return btoa(r); };"

# the four scripts of acceptance 2, as simulate_trigger's event lists (filled with the hold offsets in the test)
def _scripts(TM, T, band_deg=3.25):
    def to(deg):
        qc, qf = T.look(deg * TM.D2R, False)
        return deg + ((qc + qf) / T.K) / TM.D2R      # the finger's target that holds the trigger at deg, pulling

    p1, p25, pb = to(1.0), to(2.5), to(band_deg)
    return {
        "pull_1": ([(0.0, 0.0), (0.02, p1), (0.04, p1), (0.04, None)], 0.06),
        "pull_2p5": ([(0.0, 0.0), (0.02, p25), (0.04, p25), (0.04, None)], 0.07),
        "band_3p25": ([(0.0, 0.0), (0.03, pb), (0.05, pb), (0.05, None)], 0.08),
        "slow_break": ([(0.0, 0.0), (1.0, 4.0)], 1.0),
    }


SIM_JS = r"""(async (scen) => {
  const M = await import('/web/3d/toy/trigger.js'); const T = PX2V.toy.TT; %B64%
  const out = {};
  for (const [name, ev, tEnd] of scen) {
    const r = M.simulateTrigger(T, ev, T.h, tEnd, 0, null, 1);
    const n = r.rec.length, phi = new Float64Array(n), w = new Float64Array(n);
    for (let i = 0; i < n; i++) { phi[i] = r.rec[i][1]; w[i] = r.rec[i][2]; }
    out[name] = { phi: b64(phi), w: b64(w), events: r.events, end: { phi: r.state.phi, w: r.state.w, broken: r.state.broken } };
  }
  return { out, scheme: T.scheme, h: T.h };
})(%SCEN%)"""

# the same gesture through the page's frame loop: the pointer target per frame follows the script (held: toy time =
# wall time), then the release; every substep's target, angle and speed recorded by the model's recorder
FRAME_JS = r"""((ev, tEnd, fps, tail) => {
  const t = PX2V.toy, M = t.tcore.model('trigger'); %B64%
  t.pause(true); t.reset('cocked'); t.frame(0);
  const cap = 400000; M.rec = { cap, n: 0, tgt: new Float64Array(cap), phi: new Float64Array(cap), w: new Float64Array(cap), lat: new Float64Array(cap), fl: new Float64Array(cap) };
  const dt = 1 / fps;
  // the script's target at toy time s (deg) or null (released): the same piecewise-linear rule as simulate_trigger
  const at = (s) => { let k = 0; while (k + 1 < ev.length && ev[k + 1][0] <= s) k++;
    if (ev[k][1] === null) return null; if (k + 1 < ev.length && ev[k + 1][1] !== null) { const [t0, a0] = ev[k], [t1, a1] = ev[k + 1]; return a0 + (a1 - a0) * (s - t0) / (t1 - t0); } return ev[k][1]; };
  t.grab('trigger');
  let s = 0, released = false, relStep = null, relWall = null, wall = 0, restWall = null, frames = 0, slowSeen = [];
  while (!released && s < tEnd) { s += dt; wall += dt; const g = at(s); if (g === null) { t.release('trigger'); released = true; relStep = t.tcore.state.step; relWall = wall; break; } t.frame(dt, null, g); frames++; }
  for (let k = 0; k < tail * fps; k++) { t.frame(dt); wall += dt; frames++; slowSeen.push(t.tloop.scale); const p = t.tcore.state.parts.trigger;
    if (restWall === null && released && p.x === 0 && p.w === 0) restWall = wall; if (released && t.tloop.sleeping) break; }
  const n = M.rec.n, r = M.rec; M.rec = null;
  const p = t.tcore.state.parts.trigger;
  return { n, tgt: b64(r.tgt.subarray(0, n)), phi: b64(r.phi.subarray(0, n)), w: b64(r.w.subarray(0, n)), fl: b64(r.fl.subarray(0, n)), lat: Array.from(r.lat.subarray(0, n)).every(v => v === 1),
           end: { phi: p.phi, w: p.w, broken: p.broken, x: p.x }, ev: t.events().trigger, relStep, relWall, restWall, frames, minScale: Math.min(...slowSeen, 1),
           sleeping: t.tloop.sleeping, fired: t.fired(), replay: t.trigReplayCheck() };
})(%EV%, %TEND%, %FPS%, %TAIL%)"""

# acceptance 1: a slow pull by the hand (0.25 deg/s, ramp events), read at 20 angles
CREEP_JS = r"""((angles) => {
  const t = PX2V.toy; t.pause(true); t.reset('cocked'); t.frame(0);
  t.grab('trigger'); t.tstep(1);
  const rate = 0.25, h = t.tcore.h, out = [];
  let tg = t.trig().target / (Math.PI / 180);
  for (const a of angles) {
    let k = 0;
    while (t.tcore.state.parts.trigger.x < a && k < 2000000) { const to = tg + rate * h * 500; t.tcore.push({ kind: 'ramp', part: 'trigger', from: tg, to, n: 500 }); tg = to; t.tcore.step(500); k += 500; }
    t.tstep(0);
    const p = t.trig(), s = t.sample(), ld = t.trigLoads(p.x, 'pull');
    out.push({ x: p.x, F: p.tau / t.TT.r_m, Fqs: ld.finger_N, N_ns: ld.N_ns, N_st: ld.N_st, N_st_raw: ld.N_st_raw, spring_only: ld.spring_only,
               nut: -s.poses.nut.angle_deg, sear: -s.poses.sear.angle_deg, trig: -s.poses.trigger.angle_deg,
               finger: (s.forces.find(f => f.id === 'trigger_finger') || {}).value_N ?? null, gauge: t.tgauge(),
               extra: (PX2V.S.toyExtraForces || []).filter(f => f.key === 'trigger_finger').map(f => f.N), broken: p.broken });
  }
  t.release('trigger'); t.tstep(20000);
  return out;
})(%ANG%)"""


def _sim_at(sim, S, lt, F, mode, r, x):
    """latch_contact at trigger angle x (deg), pull sense, string force F: finger force (N), N_ns, N_st, poses."""
    g = S(float(x))
    assert g is not None, x
    sim._pull_pose(float(x), g["ref"])
    tau, info = sim._finger_torque(float(x), F, float(lt.mu), lt, string_mode=mode)
    assert tau is not None
    F_f = tau * info["tg"] / r if math.isfinite(tau) else math.inf
    return {"F": F_f, "N_ns": info["N_ns"], "N_st": max(info["N_st"], 0.0), "N_st_raw": info["N_st"],
            "nut": g["nut_deg"], "sear": g["sear_deg"], "trig": g["trigger_deg"]}


# ---------------------------------------------------------------------------------------------- the browser test
@pytest.mark.skipif(BROWSER is None, reason="no Edge/Chrome for the headless test")
def test_play_trigger(twin_server):
    from px2_twin.toy import toy_trigger as TT
    from px2_twin.toy import trigger_model as TM

    _bake_packs(twin_server)
    hb = Headless(BROWSER, 1600, 1000, GPU, QUIET_FLAGS, tag="px2toytr_")
    report: dict = {}
    try:
        c = hb.page()
        c.call("Page.enable")
        c.call("Runtime.enable")
        c.keep_visible()
        c.goto(f"{twin_server}{PAGE}")
        c.wait(READY, 600)  # the page enters Play after the build and the five packs load; 300 s was too short on a busy PC (97 % CPU, 12-17)
        get = lambda part: json.loads(c.js(f"fetch('/api/twin/toy_pack?build={BUILD}&part={part}').then(r => r.text())"))  # noqa: E731
        tpack, lpack = get("trigger"), get("trigger_loads")
        m = tpack["manifest"]
        T = TM.tables_from_pack(tpack)
        scheme = m["constants"]["scheme"]
        assert c.js("PX2V.toy.TT.scheme") == scheme and c.js("PX2V.toy.TT.h") == TM.DT

        # ---------------------------------------------------- 2a. the step: simulate_trigger, four scripts, T-port
        # TRIG-INSERT: the let-go inside the held band is at the band's middle from the pack, not a fixed 3.25 deg (the
        # CAD's roller and release block moved p2_sized's band to 3.258-3.899 deg; 3.25 fell outside it). Same check.
        brow = next(q for q in m["return_sweep"] if q["F_N"] == m["string_force_N"] and q["mu_ns"] == m["friction"]["mu_ns"]
                    and q["mu_st"] == m["friction"]["mu_st"])
        band_mid = 0.5 * (brow["self_return_below_deg"] + m["build"]["sear_break_deg"])
        assert 2.5 < brow["self_return_below_deg"] - 0.1
        scripts = _scripts(TM, T, band_mid)
        scen = [[k, [[t, a] for t, a in ev], te] for k, (ev, te) in scripts.items()]
        sim_js = c.js(SIM_JS.replace("%B64%", B64).replace("%SCEN%", json.dumps(scen)))
        assert sim_js["scheme"] == scheme
        port = {}
        for name, (ev, te) in scripts.items():
            ref = TM.simulate_trigger(T, ev, TM.DT, scheme=scheme, t_end=te)
            got = sim_js["out"][name]
            phi, w = _b64f(got["phi"]), _b64f(got["w"])
            rphi, rw = ref["phi_deg"][1:], ref["omega"][1:]
            assert len(phi) == len(rphi), (name, len(phi), len(rphi))
            sphi, sw = max(1e-12, float(np.max(np.abs(rphi)))) * 1e-12, max(1e-12, float(np.max(np.abs(rw)))) * 1e-12
            worst = max(float(np.max(np.abs(phi - rphi) / np.maximum(np.abs(rphi), sphi))),
                        float(np.max(np.abs(w - rw) / np.maximum(np.abs(rw), sw))))
            assert worst <= T_PORT, (name, worst)
            kinds_js = [e[0] for e in got["events"]]
            kinds_py = [e["event"] for e in ref["events"]]
            assert kinds_js == kinds_py, (name, kinds_js, kinds_py)
            for ej, ep in zip(got["events"], ref["events"]):
                assert _rel(ej[1], ep["t"], 1e-12) <= T_PORT
            port[name] = {"steps": len(phi), "worst_rel": worst, "events": kinds_py, "end_deg": float(rphi[-1]),
                          "end_w": float(rw[-1]), "broken": ref["state"].broken}
        # the outcomes the acceptance names
        assert port["pull_1"]["events"][:1] == ["rest"] and port["pull_1"]["end_deg"] == 0.0
        assert port["pull_2p5"]["events"][:1] == ["rest"] and port["pull_2p5"]["end_deg"] == 0.0
        assert port["band_3p25"]["events"] == [] and port["band_3p25"]["end_w"] == 0.0
        assert abs(port["band_3p25"]["end_deg"] - band_mid) < 0.05
        assert "break" in port["slow_break"]["events"]
        report["simulate_trigger"] = port

        # ---------------------------------------------------- 2b. through the frame loop, 60 Hz and 30 Hz
        frames = {}
        for fps in (60, 30):
            for name, (ev, te) in scripts.items():
                tail = 1.5 if name != "slow_break" else 0.3
                r = c.js(FRAME_JS.replace("%B64%", B64).replace("%EV%", json.dumps([[t, a] for t, a in ev]))
                         .replace("%TEND%", json.dumps(te)).replace("%FPS%", str(fps)).replace("%TAIL%", str(tail)))
                assert r["lat"], (name, fps, "the trigger ran on the latched tables throughout")
                tg, phi, w, fl = _b64f(r["tgt"]), _b64f(r["phi"]), _b64f(r["w"]), _b64f(r["fl"])
                s = TM.State()
                worst = 0.0
                ev_py = []
                for i in range(r["n"]):
                    TM.step(T, s, TM.DT, None if math.isnan(tg[i]) else float(tg[i]), scheme)
                    TM.roll_floor(T, s, None if math.isnan(fl[i]) else float(fl[i]))   # the sear roller after the break
                    worst = max(worst, _rel(phi[i], s.x, 1e-15), _rel(w[i], s.v, 1e-12))
                assert worst <= T_PORT, (name, fps, worst)
                ev_py = [e["event"] for e in s.events]
                ev_js = [e[0] for e in r["ev"]]
                assert ev_js == ev_py, (name, fps, ev_js, ev_py)
                assert r["replay"] is None, (name, fps, r["replay"])       # the event log replays bit for bit
                ref = port[name]
                if name in ("pull_1", "pull_2p5"):
                    assert r["end"]["x"] == 0.0 and r["end"]["w"] == 0.0 and r["restWall"] is not None
                    assert r["minScale"] < 1                                 # slow motion after the release
                elif name == "band_3p25":
                    assert r["end"]["w"] == 0.0 and "rest" not in ev_js
                    # stays where it was let go (no step moved it after the release: the last recorded states are
                    # all that angle), and that angle is the reference's within T-grid
                    assert r["end"]["phi"] == phi[-1]
                    assert abs(r["end"]["x"] - ref["end_deg"]) <= FLOORS["deg"], (r["end"]["x"], ref["end_deg"])
                else:
                    assert r["end"]["broken"] and r["fired"] is not None
                    bj = next(e for e in r["ev"] if e[0] == "break")
                    bp = next(e for e in TM.simulate_trigger(T, ev, TM.DT, scheme=scheme, t_end=te)["events"] if e["event"] == "break")
                    assert abs(bj[2] - bp["x"]) / TM.D2R <= FLOORS["deg"], (bj, bp)
                frames[f"{name}@{fps}"] = {"steps": r["n"], "worst_rel": worst, "events": ev_js, "end_deg": r["end"]["x"],
                                           "release_to_rest_wall_s": (r["restWall"] - r["relWall"]) if r["restWall"] and r["relWall"] else None,
                                           "frames": r["frames"]}
        report["frame_loop"] = frames
        # the default free-flight factor: the return from about 2.5 deg lasts a large fraction of a second on the wall
        assert frames["pull_2p5@60"]["release_to_rest_wall_s"] > 0.2

        # ---------------------------------------------------- 1. 20 angles against latch_contact
        brk = m["breaks"][0]["sim_break_deg"]
        angles = [0.1 + (brk - 0.15 - 0.1) * k / 19 for k in range(20)]
        creep = c.js(CREEP_JS.replace("%ANG%", json.dumps(angles)))
        inp = TT._inputs(BUILD)
        sim, state, _res, _curve = TT.latched_sim(inp)
        lt = inp["design"].latch
        F = m["string_force_N"]
        # the build's latched force, unrounded (TRIG-INSERT: latch_contact reports it rounded to 0.1 N, and a rerun at the
        # rounded value can land one break tick off; Gabriel 12-20 ~14:55 "if tests become obsolete tweak them")
        assert F == TT.latched_force(inp) and round(F, 1) == float(inp["lc"]["F_string_N"])
        mode = TT.mode_of_model(m["play_model"])
        r_mm = m["finger_radius_mm"]
        S = TT.Solver(sim, state, lt, F)
        pose_err = tpack["tables"]["pose"]["error"]
        nns_peak = max(abs(v) for tab in lpack["tables"].values() for v in tab["columns"]["pull_nns"]["values"]) * F
        b_nns = max(T_GRID_REL * nns_peak, FLOORS["N"])
        rows = []
        try:
            refs = [_sim_at(sim, S, lt, F, mode, r_mm, row["x"]) for row in creep]
        finally:
            TT._restore(sim, state)
        nst_peak = max(abs(q["N_st"]) for q in refs)
        b_nst = max(T_GRID_REL * nst_peak, FLOORS["N"])
        for row, ref in zip(creep, refs):
            assert not row["broken"]
            d = {"x": row["x"], "F_page": row["F"], "F_qs_page": row["Fqs"], "F_sim": ref["F"], "N_ns_page": row["N_ns"],
                 "N_ns_sim": ref["N_ns"], "N_st_page": row["N_st"], "N_st_sim": ref["N_st"],
                 "nut": row["nut"] - ref["nut"], "sear": row["sear"] - ref["sear"], "trig": row["trig"] - ref["trig"]}
            rows.append(d)
            assert abs(row["Fqs"] - ref["F"]) <= FLOORS["N"], d          # the gauge's sim value (table, T-grid)
            assert abs(row["F"] - ref["F"]) <= FLOORS["N"], d            # the live finger in a slow pull
            assert abs(row["N_ns"] - ref["N_ns"]) <= b_nns, d
            assert abs(row["N_st"] - ref["N_st"]) <= b_nst, d
            assert abs(d["nut"]) <= pose_err["nut_deg"]["bound"], d
            assert abs(d["sear"]) <= pose_err["sear_deg"]["bound"], d
            assert abs(d["trig"]) <= pose_err["trigger_body_deg"]["bound"], d
            # the finger arrow carries the live force (the viewer places it on the blade)
            assert row["finger"] == pytest.approx(row["F"], abs=1e-12)
            assert row["extra"] and row["extra"][0] == pytest.approx(row["F"], abs=1e-12)
            g = row["gauge"]
            assert g["visible"] and g["F"] == pytest.approx(row["F"], abs=1e-9) and g["qsPull"] == pytest.approx(row["Fqs"], abs=1e-9)
            assert "min 10 N, target 15 N, cap 45 N" in g["text"] and "requirement" in g["text"] and "simulated" in g["text"] and "assumed" in g["text"]
        report["creep"] = {"rows": rows, "bounds": {"F_N": FLOORS["N"], "N_ns_N": b_nns, "N_st_N": b_nst,
                                                   "pose_deg": {k: pose_err[k]["bound"] for k in ("nut_deg", "sear_deg", "trigger_body_deg")}},
                           "worst": {k: max(abs(rw[k]) for rw in rows) for k in ("nut", "sear", "trig")} |
                                    {"F_live": max(abs(rw["F_page"] - rw["F_sim"]) for rw in rows),
                                     "F_table": max(abs(rw["F_qs_page"] - rw["F_sim"]) for rw in rows),
                                     "N_ns": max(abs(rw["N_ns_page"] - rw["N_ns_sim"]) for rw in rows),
                                     "N_st": max(abs(rw["N_st_page"] - rw["N_st_sim"]) for rw in rows)}}

        # ---------------------------------------------------- 3. the band and its marker; nothing latched
        band = c.js("PX2V.toy.band")
        row = next(q for q in m["return_sweep"] if q["F_N"] == F and q["mu_ns"] == m["friction"]["mu_ns"] and q["mu_st"] == m["friction"]["mu_st"])
        # the page's band (the return-sense table's zero crossing, to the break) against the bake's statics on the
        # exact node geometry (TOY-TRIG-REF return_band), T-grid
        assert abs(band["lo"] - row["self_return_below_deg"]) <= FLOORS["deg"], (band, row)
        assert abs(band["hi"] - row["break_deg"]) <= FLOORS["deg"], (band, row)
        report["band"] = {"page": band, "pack_row": {k: row[k] for k in ("self_return_below_deg", "break_deg", "held_band_deg")}}
        note = c.js("""(() => { const t = PX2V.toy; t.reset('cocked'); t.grab('trigger', 1); t.tstep(2000);
            document.getElementById('toy-t-band').click(); const n = document.getElementById('toy-t-note');
            const r = { hidden: n.hidden, text: n.textContent }; document.getElementById('toy-t-band').click(); t.release('trigger'); t.tstep(20000); return r; })()""")
        assert not note["hidden"] and "assumed" in note["text"] and "stays" in note["text"]
        # Gabriel 12-20 (the sear roller clipped the trigger): uncocked, the open sear's roller holds the trigger back at its
        # roll floor (the timeline's rest pose); the hand pulls it further, it returns to the floor. TRIG-INSERT: with the
        # CAD's Ø7 roller the floor is 18.43 deg and the over-travel stop 20.51 deg, so the pull is half the room left to
        # the stop (at most the former 5 deg) instead of a fixed 5 deg that now runs into the stop (the stop margin is an
        # open item for the next run, docs/handoffs/TRIG-INSERT.md)
        spring = c.js("""(() => { const t = PX2V.toy; t.pause(true); t.reset('rest'); t.frame(0); t.grab('trigger'); t.tstep(1);
            const fl = t.rollFloor(-t.sample().poses.sear.angle_deg), d = Math.min(5, 0.5 * (%STOP% - fl));
            t.target('trigger', fl + d); t.tstep(30000);
            const p = t.trig(), r = { fl, d, x: p.x, F: p.tau / t.TT.r_m, latched: p.latched, gauge: t.tgauge(), springN: t.TT.springN, lever: t.state().parts.lever.x };
            t.release('trigger'); let k = 0; while (t.trig().x > fl + 1e-9 && k < 200) { t.tstep(100); k++; }
            r.back = t.trig().x; return r; })()""".replace("%STOP%", repr(TT.OVERTRAVEL_STOP_DEG)))
        assert spring["d"] > 0.5 and spring["x"] < TT.OVERTRAVEL_STOP_DEG
        assert spring["latched"] is False and spring["fl"] > 1.0 and spring["x"] > spring["fl"] + spring["d"] - 0.1
        assert spring["F"] == pytest.approx(spring["springN"], abs=1e-6)          # the spring alone (constant torque)
        assert spring["gauge"]["spring"] and "nothing latched" in spring["gauge"]["text"] and "spring alone" in spring["gauge"]["text"]
        assert spring["back"] == pytest.approx(spring["fl"], abs=1e-9)
        report["spring_alone"] = spring

        # ---------------------------------------------------- 1b. grab with mouse and touch (enlarged area), close-up too
        def trig_rect():
            return c.js("PX2V.toy.trigRect()")

        grabs = {}
        for view in ("default", "Trigger"):
            if view == "Trigger":
                c.js("PX2V.setCameraPreset('Trigger', 0)")
                time.sleep(1.0)
            for how in ("mouse", "touch"):
                c.js("(PX2V.toy.pause(false), PX2V.toy.reset('cocked'))")
                time.sleep(0.3)
                rc = trig_rect()
                assert rc, view
                # pressed just outside the drawn trigger (inside the enlarged area), dragged 85 px along the pull
                # direction on screen (frame B -X at the trigger, projected: the grab's own precision-drag axis)
                x, y = rc["x1"] + 12, (rc["y0"] + rc["y1"]) / 2
                ux, uy = rc["u"]
                if how == "mouse":
                    c.mouse("mouseMoved", x, y)
                    c.mouse("mousePressed", x, y, 1, "left")
                    held = c.js("({ orbit: PX2V.controls.enabled, held: PX2V.toy.trig().held || PX2V.toy.tcore.queue.some(e => e.kind === 'grab') })")
                    for k in range(1, 11):
                        c.mouse("mouseMoved", x + 8.5 * k * ux, y + 8.5 * k * uy, 1, "left")
                        time.sleep(0.04)
                    time.sleep(0.2)
                    mid = c.js("({ x: PX2V.toy.trig().x, target: PX2V.toy.trig().target, held: PX2V.toy.trig().held })")
                    c.mouse("mouseReleased", x + 85 * ux, y + 85 * uy, 0, "left")
                else:
                    c.call("Input.dispatchTouchEvent", type="touchStart", touchPoints=[{"x": x, "y": y}])
                    held = c.js("({ orbit: PX2V.controls.enabled, held: PX2V.toy.trig().held || PX2V.toy.tcore.queue.some(e => e.kind === 'grab') })")
                    for k in range(1, 11):
                        c.call("Input.dispatchTouchEvent", type="touchMove", touchPoints=[{"x": x + 8.5 * k * ux, "y": y + 8.5 * k * uy}])
                        time.sleep(0.04)
                    time.sleep(0.2)
                    mid = c.js("({ x: PX2V.toy.trig().x, target: PX2V.toy.trig().target, held: PX2V.toy.trig().held })")
                    c.call("Input.dispatchTouchEvent", type="touchEnd", touchPoints=[])
                c.wait("PX2V.toy.trig().held === false", 20)
                after = c.js("({ orbit: PX2V.controls.enabled, log: PX2V.toy.tcore.log.slice(-3).map(e => e.kind) })")
                assert held["orbit"] is False and held["held"], (view, how, held)
                assert mid["held"] and mid["x"] > 0.2, (view, how, mid)       # 85 px of drag: about 2 deg of target
                assert after["orbit"] is True and after["log"][-1] == "release", (view, how, after)
                grabs[f"{view}/{how}"] = {"press_px_outside": 12, "x_mid_deg": mid["x"], "pull_dir_px": [ux, uy]}
        c.js("PX2V.toy.pause(true)")
        report["grab"] = grabs

        # ---------------------------------------------------- 4. the break: event, replay, frozen latch, reset('cocked')
        brk_js = c.js(r"""(() => {
            const t = PX2V.toy; t.pause(true); t.reset('cocked'); t.frame(0);
            const strip = (s) => JSON.parse(JSON.stringify(s));
            const before = { latch: t.latch(), sample: strip(t.sample()), lever: t.state().parts.lever.x };
            t.grab('trigger'); const n = 40; for (let k = 1; k <= n; k++) t.frame(1 / 60, null, 4.2 * k / n);
            const f = t.fired(); const rows = [];
            for (let k = 0; k < 60; k++) { t.frame(1 / 60, null, 4.2); const s = t.sample(), q = t.fired();
              rows.push({ tr: q.tReplay_ms, nut: -s.poses.nut.angle_deg, sear: -s.poses.sear.angle_deg, trig: -s.poses.trigger.angle_deg, trigX: t.trig().x, fl: t.rollFloor(-s.poses.sear.angle_deg), src: s.poses.nut.source }); }
            // nothing the user does changes the latch or the string
            const g = t.grab('lever'); t.target('lever', 120); t.trigger(6); for (let k = 0; k < 30; k++) t.frame(1 / 60, 120, 4.2);
            const frozen = { grab: g, latch: t.latch(), lever: t.state().parts.lever.x, F: t.sample().scalars.string_force_N?.value ?? null, holder: t.sample().string_holder };
            // the trigger stays live against its spring: let go, it comes back
            t.release('trigger'); for (let k = 0; k < 240 && t.trig().x > (t.rollFloor(-t.sample().poses.sear.angle_deg) ?? 0) + 1e-9; k++) t.frame(1 / 60);
            const trigBack = t.trig().x, trigBackFl = t.rollFloor(-t.sample().poses.sear.angle_deg);
            const strip_ = t.strip(); document.getElementById('toy-shot-mark').click(); const note = document.getElementById('toy-note').textContent;
            const happened = t.events().triggerHappened;
            t.reset('cocked'); t.frame(0);
            const afterReset = { latch: t.latch(), sample: strip(t.sample()), lever: t.state().parts.lever.x, fired: t.fired(), strip: t.strip() };
            return { before, f, rows, frozen, trigBack, trigBackFl, strip: strip_, note, happened, afterReset };
          })()""")
        rec = brk_js["f"]["record"]
        for k in ("phi_deg", "w_rad_s", "finger_N", "F_string_N", "N_ns_N", "N_st_N", "nut_deg", "sear_deg", "holder", "latch",
                  "cocked", "lever_deg", "string_force_N", "ledger_J", "step", "t_s", "blocked"):
            assert k in rec, k
        assert rec["kind"] == "break" and rec["blocked"] is None and rec["cocked"] is True
        assert abs(rec["phi_deg"] - brk) <= FLOORS["deg"]
        assert [h["kind"] for h in brk_js["happened"]] == ["break"]
        R = get(f"shot&bolt_gr=dry&ea_kN={c.js('PX2V.toy.shot().sel.ea')}")["release"]  # no bolt: the dry fire's own release
        rr = np.array(R["rows"])
        lat = brk_js["f"]["latchAt"]
        worst_rep = 0.0
        for q in brk_js["rows"]:
            nut_o = float(np.interp(q["tr"], rr[:, 0], rr[:, 2]))
            sear_o = float(np.interp(q["tr"], rr[:, 0], rr[:, 3]))
            worst_rep = max(worst_rep, abs(q["nut"] - (lat["nut_deg"] + nut_o)), abs(q["sear"] - (lat["sear_deg"] - sear_o)))
            assert "release_model" in q["src"] and "SEPARATE" in q["src"]
        # the trigger stays live against its spring: once it has settled on the finger (after the first frames, where
        # the drawn angle is interpolated between two substeps) it is drawn at its own state
        for q in brk_js["rows"][20:]:
            # Gabriel 12-20: or on the roll floor of the sear drawn with it, when that is higher (the state gets the floor a
            # frame later, as an event)
            assert q["trig"] == pytest.approx(max(q["trigX"], q["fl"] if q["fl"] is not None else -1e9), abs=1e-9)
        assert worst_rep <= 1e-9, worst_rep
        assert brk_js["rows"][-1]["tr"] > brk_js["rows"][0]["tr"] > 0          # it plays, in slow motion
        assert brk_js["rows"][-1]["tr"] <= 60 / 60 * 1e3 / 400 + 1e-9
        fz = brk_js["frozen"]
        assert fz["grab"] is None and fz["latch"] == brk_js["before"]["latch"] and fz["lever"] == brk_js["before"]["lever"]
        # TOY-SHOT: past the break the shot fires (no bolt: the dry fire's run, replayed): the string is off the nut, free,
        # and has no nut-held force any more (TOY-TRIG had it stay on the nut: "shot: not in this build yet")
        assert fz["F"] is None and fz["holder"] == "free"
        # Gabriel 12-20: back onto the open sear's roller (the timeline's after-shot pose), not through it
        assert brk_js["trigBackFl"] > 1.0 and brk_js["trigBack"] == pytest.approx(brk_js["trigBackFl"], abs=1e-9)
        assert "shot: dry fire, replayed" in brk_js["strip"] and "separate model" in brk_js["note"]  # TOY-SHOT (was: not in this build yet)
        ar = brk_js["afterReset"]
        assert ar["fired"] is None and ar["latch"] == brk_js["before"]["latch"] and ar["lever"] == brk_js["before"]["lever"]
        assert ar["sample"] == brk_js["before"]["sample"], "reset('cocked') restores the latched state field by field"
        assert "shot" not in ar["strip"]
        report["break"] = {"record": rec, "replay_worst_deg": worst_rep, "replay_ms_after_1s": brk_js["rows"][-1]["tr"]}

        # a break with the lever not stowed: flagged for TOY-SHOT
        blocked = c.js(r"""(() => {
            const t = PX2V.toy, L = t.linkage; t.pause(true); t.reset('rest'); t.frame(0); t.grab('lever'); t.step(1);
            const goto = (deg, n = 40, settle = 3000) => { const st = t.state().parts.lever.x; for (let j = 1; j <= n; j++) { t.target('lever', st + (deg - st) * j / n); t.step(50); } t.step(settle); };
            for (let a = L.lo; a < L.hi + 3; a += 3) goto(a, 10, 300);
            goto(L.hi + 3); for (let a = L.hi; a > 60; a -= 3) goto(a, 10, 300);
            const lt = t.latch(); t.frame(0);
            t.grab('trigger'); for (let k = 1; k <= 40; k++) t.frame(1 / 60, null, 4.2 * k / 40);
            const f = t.fired(); t.release('trigger'); t.reset('rest'); t.frame(0);
            return { holder: lt.holder, cocked: lt.cocked, f };
          })()""")
        assert blocked["holder"] == "nut" and not blocked["cocked"], blocked
        assert blocked["f"] and blocked["f"]["record"]["blocked"] == "carriage in the string path, no model"
        report["blocked"] = blocked["f"]["record"]["blocked"]
    finally:
        hb.close()
        out = REPO / "audit_out"
        out.mkdir(exist_ok=True)
        (out / "toy_trigger_report.json").write_text(json.dumps(report, indent=1, default=str), encoding="utf-8", newline="\n")
