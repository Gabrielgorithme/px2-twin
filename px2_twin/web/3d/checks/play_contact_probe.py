"""PLAY-CONTACT-FREEZE: the page's longest frames at the first carriage-string contact in Play, case by case.

Each case opens a fresh page in Play, lets the page's own frame clock run, pulls the lever through the contact (about
32.5 deg) and moves it on the hooks, and records every frame interval and what ran in the longest one (Chrome's CPU
profile). The moving-record worker (toy/fe_cand_worker.js) can be held back or made to fail before the page loads.
Not collected by pytest; test_toy_loads.py's first-contact test uses worker_js().

    python px2_twin/web/3d/checks/play_contact_probe.py --out audit_out/contact_before.json [--case at_once ...] [--repeat 3]

PLAY-FIRST-PULL-SMOOTH: "work_over_50" lists every frame of the pull in which the page itself worked more than 40 ms:
start, length, work by the profile's samples, what ran, and the main thread's processor time ("cpu_*", from the trace; "page_*" without the
tasks in which no page script ran: the browser's own memory clean-up and downloads).
"""

from __future__ import annotations

import argparse
import bisect
import json
import socket
import subprocess
import sys
import time
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from browser_flags import backend, gpu_flags  # noqa: E402
from browser_life import Headless  # noqa: E402
from headless_dump import kill_tree, server_env, wait_build, wait_toy_pack  # noqa: E402
from render_checks import BROWSERS, QUIET_FLAGS, REPO  # noqa: E402

BUILD = "p2_sized"
PAGE = f"/web/3d/ws_v/a/index.html?build={BUILD}&play=1"
READY = "!!(document.body && document.body.dataset.vaReady === '1' && window.PX2V && PX2V.ready && PX2V.toy && PX2V.toy.on)"

# Before the page's scripts: the candidate worker held back or broken. mode: "ok", "late" (its jobs reach it after
# window.__lateMs), "never" (it never answers), "error" (its file does not load), "no_worker" (the constructor throws),
# "answer_error" (it answers with an error), "hold" (its jobs reach it when the test calls window.__workerGo()).
WORKER_JS = r"""(() => {
  const W = window.Worker, mode = %MODE%;
  let go;
  const gone = new Promise((r) => (go = r));
  window.__workerGo = go;
  window.__workers = { made: 0, posts: 0, answers: 0, errors: 0 };
  window.Worker = class extends W {
    constructor(url, opts) {
      const mine = /fe_cand_worker/.test(String(url));
      if (mine) window.__workers.made++;
      if (mine && mode === 'no_worker') throw new Error('test: no module workers');
      super(mine && mode === 'error' ? String(url).replace('fe_cand_worker', 'fe_cand_worker_missing') : url, opts);
      this.__mine = mine;
      if (mine) {
        this.addEventListener('message', () => window.__workers.answers++);
        this.addEventListener('error', () => window.__workers.errors++);
      }
    }
    postMessage(m, t) {
      if (!this.__mine) return super.postMessage(m, t);
      window.__workers.posts++;
      if (mode === 'never') return;
      if (mode === 'answer_error') { setTimeout(() => this.dispatchEvent(new MessageEvent('message', { data: { id: m.id, error: 'test: failed' } })), 50); return; }
      if (mode === 'hold') { gone.then(() => super.postMessage(m, t)); return; }
      if (mode === 'late') { setTimeout(() => super.postMessage(m, t), %LATE%); return; }
      return super.postMessage(m, t);
    }
  };
})();"""


def worker_js(mode: str, late_ms: int = 20000) -> str:
    return WORKER_JS.replace("%MODE%", json.dumps(mode)).replace("%LATE%", str(late_ms))


# In the page: pull through the contact with the page's own clock running; every frame interval, and the state of the
# moving fields' entries (pins drawn, peak shown) with its time.
RUN_JS = r"""(async (opt) => {
  const V = PX2V, t = V.toy, out = { frames: [], ev: [], long: [], t0: performance.now() };
  performance.mark('px2pull');
  const ids = () => (V.S.feStress?.catalog?.fields || []).filter((f) => f.scaling?.mode === 'moving').map((f) => f.id);
  let po = null;
  try { po = new PerformanceObserver((l) => l.getEntries().forEach((e) => out.long.push([e.startTime, e.duration]))); po.observe({ entryTypes: ['longtask'] }); } catch (_) { /* no long tasks */ }
  const seen = new Set();
  const say = (k) => { if (!seen.has(k)) { seen.add(k); out.ev.push([k, performance.now()]); } };
  const T = opt.seconds * 1000, PULL = opt.pull_s * 1000;
  let last = performance.now();
  t.reset('rest');
  t.grab('lever');
  await new Promise((done) => {
    const step = () => {
      const now = performance.now(), el = now - out.t0;
      out.frames.push([last, now - last]);
      last = now;
      const a = el < PULL ? 60 * el / PULL : 50 + 10 * Math.cos((el - PULL) / 400);
      t.loop.pending = a; // the pointer's own path (input.js)
      const lf = V.S.feStress?.live, st = t.state();
      if (st.parts.latch.holder === 'hooks') say('contact');
      if (lf) for (const id of ids()) {
        const e = lf.scales.fields[id]?.samples?.[0];
        if (e?.pins?.length) say(`pins ${id}`);
        if (e?.pins?.length && typeof e.u_peak_live === 'number') say(`peak ${id}`);
      }
      if (el < T) requestAnimationFrame(step); else done();
    };
    requestAnimationFrame(step);
  });
  out.t1 = performance.now();
  if (po) po.disconnect();
  t.release('lever');
  out.workers = window.__workers || null;
  return out;
})(%OPT%)"""


def longest_functions(prof: dict, ts0_s: float, now0_ms: float, a_ms: float, b_ms: float, top: int = 9) -> list:
    """Inclusive ms per page function inside [a, b] (performance.now ms); ts0_s / now0_ms: one instant on both clocks."""
    nodes = {n["id"]: n for n in prof["nodes"]}
    parent = {c: n["id"] for n in prof["nodes"] for c in n.get("children", [])}
    t = prof["startTime"]
    incl: dict[str, float] = {}
    for nid, d in zip(prof["samples"], prof["timeDeltas"]):
        t += d
        ms = now0_ms + (t / 1e6 - ts0_s) * 1e3
        if ms < a_ms or ms > b_ms:
            continue
        names, k = set(), nid
        while k is not None:
            cf = nodes[k]["callFrame"]
            nm = cf["functionName"] or "(anonymous)"
            names.add(f"{nm} {cf['url'].rsplit('/', 1)[-1]}:{cf['lineNumber'] + 1}" if cf["url"] else nm)
            k = parent.get(k)
        for nm in names:
            incl[nm] = incl.get(nm, 0.0) + d / 1e3
    incl.pop("(root)", None)
    return [[k, round(v, 1)] for k, v in sorted(incl.items(), key=lambda kv: -kv[1])[:top]]


def trace_start(c) -> None:
    c.call("Tracing.start", transferMode="ReportEvents", traceConfig={"includedCategories": [
        "disabled-by-default-devtools.timeline", "devtools.timeline", "blink.user_timing"], "excludedCategories": ["*"]})


def trace_stop(c) -> list[dict]:
    c.call("Tracing.end")
    ev: list[dict] = []
    while True:
        m = json.loads(c.ws.recv())
        if m.get("method") == "Tracing.dataCollected":
            ev += m["params"]["value"]
        elif m.get("method") == "Tracing.tracingComplete":
            return ev


def main_tasks(ev: list[dict]) -> list[dict]:
    """The page's main-thread tasks: start (ms after the mark "px2pull"), length, processor time, whether the task
    ran a script sent over the debugging protocol (a test's own call), whether it was an animation frame, whether any of
    the page's script ran in it (else it is the browser's own: memory clean-up, downloads), and whether memory was collected."""
    mk = next(e for e in ev if e["name"] == "px2pull" and "blink.user_timing" in e["cat"])
    mine = [e for e in ev if e["ph"] == "X" and (e["pid"], e["tid"]) == (mk["pid"], mk["tid"]) and e.get("dur")]
    evals = sorted(e["ts"] for e in mine if e["name"] == "EvaluateScript")
    rafs = sorted(e["ts"] for e in mine if e["name"] == "FireAnimationFrame")
    calls = sorted(e["ts"] for e in mine if e["name"] in ("FunctionCall", "EvaluateScript", "FireAnimationFrame", "RunMicrotasks"))
    gcs = sorted(e["ts"] for e in mine if e["name"] in ("MinorGC", "MajorGC") or e["name"].startswith("V8.GC"))
    out = []
    for e in mine:
        if e["name"] == "RunTask":
            i, g = bisect.bisect_left(calls, e["ts"]), bisect.bisect_left(gcs, e["ts"])
            k, j = bisect.bisect_left(evals, e["ts"]), bisect.bisect_left(rafs, e["ts"])
            out.append({"start_ms": round((e["ts"] - mk["ts"]) / 1e3, 1), "ms": e["dur"] / 1e3, "cpu_ms": round(e.get("tdur", 0) / 1e3, 3),
                        "evaluate": k < len(evals) and evals[k] <= e["ts"] + e["dur"],
                        "frame": j < len(rafs) and rafs[j] <= e["ts"] + e["dur"],
                        "script": i < len(calls) and calls[i] <= e["ts"] + e["dur"],
                        "gc": g < len(gcs) and gcs[g] <= e["ts"] + e["dur"]})
    return out


def cpu_ms(ev: list[dict], frames: list) -> tuple[list[float], list[float], list[float]]:
    """Per frame: the processor time of the main thread's tasks in it (trace RunTask tdur, shared out by overlap), so
    other programs' turns on a busy PC do not count; and the part of it outside the animation-frame tasks (the loading
    work: Play's own frame is one animation-frame task); and the part in tasks without any page script. The mark "px2pull" (RUN_JS) puts both clocks together."""
    mk = next(e for e in ev if e["name"] == "px2pull" and "blink.user_timing" in e["cat"])
    t0_ms = mk["args"]["data"]["startTime"] if "data" in mk["args"] else mk["args"]["startTime"]
    out, load, browser = [0.0] * len(frames), [0.0] * len(frames), [0.0] * len(frames)
    for t in main_tasks(ev):
        a, d = t0_ms + t["start_ms"], t["ms"]
        for k, (f, n) in enumerate(frames):
            lap = min(a + d, f + n) - max(a, f)
            if lap > 0:
                out[k] += t["cpu_ms"] * lap / d
                if not t["frame"]:
                    load[k] += t["cpu_ms"] * lap / d
                if not t["script"]:
                    browser[k] += t["cpu_ms"] * lap / d
    return out, load, browser


def busy_ms(prof: dict, ts0_s: float, now0_ms: float, frames: list) -> list[float]:
    """Per frame [start, length] (performance.now ms): the ms the page's main thread worked in it (neither idle nor
    outside the page's code: on a busy PC the rest of a long frame is other programs' or the graphics process' time)."""
    off = {n["id"] for n in prof["nodes"] if n["callFrame"]["functionName"] in ("(idle)", "(program)", "(root)")}
    out, t, k = [0.0] * len(frames), prof["startTime"], 0
    for nid, d in zip(prof["samples"], prof["timeDeltas"]):
        t += d
        ms = now0_ms + (t / 1e6 - ts0_s) * 1e3
        while k < len(frames) and ms > frames[k][0] + frames[k][1]:
            k += 1
        if k == len(frames):
            break
        if ms >= frames[k][0] and nid not in off:
            out[k] += d / 1e3
    return out


NO_PROFILE = {"nodes": [], "samples": [], "timeDeltas": [], "startTime": 0}  # --no-profile


def run_case(c, base: str, case: dict, profile: bool = True) -> dict:
    c.call("Page.enable")
    c.call("Runtime.enable")
    c.call("Performance.enable")
    c.keep_visible()
    sid = c.call("Page.addScriptToEvaluateOnNewDocument",
                 source=worker_js(case.get("worker", "ok"), case.get("late_ms", 20000)))["identifier"]
    try:
        c.goto(f"{base}{PAGE}{'' if case.get('fe') is False else '&fe=1'}")
        c.wait(READY, 600)
        if case.get("wait_s"):
            time.sleep(case["wait_s"])
        if case.get("throttle"):
            c.call("Emulation.setCPUThrottlingRate", rate=case["throttle"])
        out = {"fe_on": c.js("!!PX2V.S.feStressOn")}
        for pull in case.get("pulls", ["first"]):
            if profile:
                c.call("Profiler.enable")
                c.call("Profiler.setSamplingInterval", interval=1000)
                c.call("Profiler.start")
            trace_start(c)
            now0 = c.js("performance.now()")
            ts0 = next(m["value"] for m in c.call("Performance.getMetrics")["metrics"] if m["name"] == "Timestamp")
            r = c.js(RUN_JS.replace("%OPT%", json.dumps({"seconds": case.get("seconds", 12), "pull_s": case.get("pull_s", 1.2)})))
            cpu, load, brow = cpu_ms(trace_stop(c), r["frames"])
            prof = c.call("Profiler.stop")["profile"] if profile else NO_PROFILE
            fr = sorted(r["frames"], key=lambda f: -f[1])
            d = [f[1] for f in r["frames"]]
            tc = next((t for k, t in r["ev"] if k == "contact"), None)
            near = [f for f in r["frames"] if tc is not None and tc - 300 <= f[0] + f[1] and f[0] <= tc + 1000]
            busy = busy_ms(prof, ts0, now0, r["frames"])
            cw = [b for f, b in zip(r["frames"], busy) if tc is not None and tc - 300 <= f[0] + f[1] and f[0] <= tc + 1000]
            out[pull] = {"busy_longest_ms": round(max(busy), 1), "busy_longest_at_contact_ms": round(max(cw, default=0), 1),
                         "cand": c.js("PX2V.toy.feCand ? PX2V.toy.feCand() : null"), "longest_ms": round(fr[0][1], 1), "median_ms": round(sorted(d)[len(d) // 2], 1), "n_frames": len(d),
                         "longest_at_contact_ms": round(max((f[1] for f in near), default=0), 1),
                         "work_over_50": [[round(f[0] - r["t0"]), round(f[1], 1), round(b, 1), longest_functions(prof, ts0, now0, f[0], f[0] + f[1], 22), round(p, 1)]
                                          for f, b, p in sorted(zip(r["frames"], busy, cpu), key=lambda x: -x[2])[:12] if max(b, p) > 40],
                         "cpu_longest_ms": round(max(cpu), 1), "cpu_median_ms": round(sorted(cpu)[len(cpu) // 2], 1), "cpu_over_50": sum(p > 50 for p in cpu),
                         "cpu_top": [[round(f[0] - r["t0"]), round(f[1], 1), round(p, 1), round(q, 1), round(b, 1)] for f, p, q, b in sorted(zip(r["frames"], cpu, load, brow), key=lambda x: -x[1])[:12]],
                         "page_longest_ms": round(max(p - b for p, b in zip(cpu, brow)), 1), "page_over_50": sum(p - b > 50 for p, b in zip(cpu, brow)),
                         "load_longest_ms": round(max(load), 1), "load_over_10": sum(p > 10 for p in load),
                         "own_longest_ms": round(max(p - q for p, q in zip(cpu, load)), 1), "own_over_50": sum(p - q > 50 for p, q in zip(cpu, load)),
                         "over_100": [[round(a - r["t0"]), round(b, 1), longest_functions(prof, ts0, now0, a, a + b)] for a, b in fr[:5] if b > 100],
                         "events_ms": [[k, round(t - r["t0"])] for k, t in r["ev"]], "workers": r["workers"],
                         "longest_did": longest_functions(prof, ts0, now0, fr[0][0], fr[0][0] + fr[0][1])}
            time.sleep(2.0)
        return out
    finally:
        c.call("Page.removeScriptToEvaluateOnNewDocument", identifier=sid)
        if case.get("throttle"):
            c.call("Emulation.setCPUThrottlingRate", rate=1)


CASES = {
    "at_once": {},
    "after_30s": {"wait_s": 30, "pulls": ["first", "second"]},
    "worker_late_20s": {"worker": "late", "seconds": 40},
    "worker_never": {"worker": "never", "wait_s": 5, "seconds": 60},
    "worker_file_missing": {"worker": "error", "wait_s": 5, "seconds": 25},
    "worker_answers_error": {"worker": "answer_error", "wait_s": 5, "seconds": 25},
    "no_module_workers": {"worker": "no_worker", "wait_s": 5, "seconds": 25},
    "fe_off": {"fe": False, "wait_s": 5},
    "after_30s_cpu_x4": {"wait_s": 30, "throttle": 4},
}


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", required=True)
    ap.add_argument("--case", nargs="*", default=None)
    ap.add_argument("--repeat", type=int, default=1, help="fresh pages per case")
    ap.add_argument("--no-profile", action="store_true", help="only the trace: the profiler's own work is in the page's processor time")
    a = ap.parse_args()
    exe = next(b for b in BROWSERS if Path(b).exists())
    with socket.socket() as s:
        s.bind(("127.0.0.1", 0))
        port = s.getsockname()[1]
    base = f"http://127.0.0.1:{port}"
    srv = subprocess.Popen([sys.executable, "-m", "uvicorn", "px2_twin.api.server:app", "--host", "127.0.0.1", "--port", str(port)],
                           cwd=str(REPO), env=server_env(REPO), stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    out = Path(a.out)
    out.parent.mkdir(parents=True, exist_ok=True)
    res: dict = {"backend": backend()}
    try:
        wait_build(base, BUILD, srv=srv)
        for part in ("cocking", "lever", "latch", "bolt_rail", "trigger", "trigger_loads"):
            wait_toy_pack(base, BUILD, part, srv=srv)
        print("server warm", flush=True)
        for name in [f"{n}#{k + 1}" if a.repeat > 1 else n for n in a.case or CASES for k in range(a.repeat)]:
            hb = Headless(exe, 1600, 1000, gpu_flags("--no-proxy-server"), QUIET_FLAGS, tag="px2contact_")  # a fresh browser: cold caches
            try:
                t0 = time.time()
                res[name] = run_case(hb.page(), base, CASES[name.split("#")[0]], not a.no_profile)
            except Exception as exc:  # noqa: BLE001  (one case's failure does not lose the table)
                res[name] = {"error": repr(exc)[:600]}
            finally:
                hb.close()
            print(name, round(time.time() - t0), json.dumps(res[name])[:1500], flush=True)
            out.write_text(json.dumps(res, indent=1), encoding="utf-8", newline="\n")
    finally:
        kill_tree(srv)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
