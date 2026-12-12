"""PERF-FE3 diagnostic (not a test): the 8c sample-step measurement of ws_v/a/fe_check.js alone (fe_mesh held off, as
the self-check does), interleaved FE off/on reps, fixed-sample variant, perf stage breakdown. ~2 min per browser run.
Usage: python -u probe.py <repo root> <server base url> <n browser runs> [reps per run]; EXP=<file.js> runs that
experiment instead (split_materials.js, census.js: these print one JSON dict). Start a server first:
python -m uvicorn px2_twin.api.server:app --port 18733 (and wait for /api/twin/run_info?build=p2_pick to answer 200)."""
import json, os, sys, time
from pathlib import Path
V3D = Path(sys.argv[1]) / "px2_twin" / "web" / "3d"
sys.path.insert(0, str(V3D / "checks"))
from browser_life import Headless
from headless_dump import kill_profile, alive
from render_checks import BROWSERS, QUIET_FLAGS
base = sys.argv[2]; nrun = int(sys.argv[3]); reps = int(sys.argv[4]) if len(sys.argv) > 4 else 3
if os.environ.get("EXP"): JS_EXP = open(os.environ["EXP"]).read()
BROWSER = next(b for b in BROWSERS if Path(b).exists())
JS = r"""
window.__res = null; window.__p = "start";
(async () => {
  const wait = (ms) => new Promise((r) => setTimeout(r, ms));
  const V = window.PX2V, S = V.S, fe = S.feStress, renderer = S.looks.renderer;
  const { perf } = await import('/web/3d/perf.js');
  const gl = renderer.getContext(); const px = new Uint8Array(4);
  const nS = S.payload.samples.length;
  const NODE = "SliderBody_MidPlateV2#1";
  const clickFe = async (on) => {
    document.querySelector(`#va-colour [data-colour="${on ? 'fe' : 'effort'}"]`)?.click();
    if (on) for (let k = 0; k < 100 && fe.state[NODE]?.kind !== "fe"; k++) await wait(25);
    await wait(50);
  };
  const measure = (n, w, brk) => {
    const arr = [], b = { set: 0, sync: 0, render: 0, read: 0 };
    for (let i = 0; i < n + w; i++) {
      const idx = window.__fix != null ? window.__fix : (i * 4) % nS;
      const t0 = performance.now();
      V.setSample(idx); const t1 = performance.now();
      S.looks.syncOutlines(S.parts); const t2 = performance.now();
      renderer.render(S.looks.scene, V.camera); const t3 = performance.now();
      gl.readPixels(0, 0, 1, 1, gl.RGBA, gl.UNSIGNED_BYTE, px); const t4 = performance.now();
      if (i >= w) { arr.push(t4 - t0); b.set += t1 - t0; b.sync += t2 - t1; b.render += t3 - t2; b.read += t4 - t3; }
    }
    for (const k in b) b[k] = +(b[k] / n).toFixed(3);
    brk.push(b); return arr;
  };
  PRE_JS
  V.overlays.holdOff('fe_mesh'); window.__p = 'clickFe'; await clickFe(true); window.__p = 'fe on'; await wait(500);
  const keepW = renderer.domElement.clientWidth || 1600, keepH = renderer.domElement.clientHeight || 1000;
  const out = [];
  renderer.setSize(320, 200, false);
  try {
    for (let rep = 0; rep < REPS; rep++) { window.__p = 'rep ' + rep;
      const off = [], on = [], bOff = [], bOn = [];
      for (let round = 0; round < 2; round++) {
        await clickFe(false); off.push(...measure(15, 3, bOff));
        await clickFe(true); on.push(...measure(15, 3, bOn));
      }
      off.sort((a, b) => a - b); on.sort((a, b) => a - b);
      const mo = off[15], mn = on[15];
      window.__fix = 40; const fOff = [], fOn = []; await clickFe(false); fOff.push(...measure(15, 3, [])); await clickFe(true); fOn.push(...measure(15, 3, [])); window.__fix = null; fOff.sort((a, b) => a - b); fOn.sort((a, b) => a - b);
      out.push({ fixOff: +fOff[7].toFixed(1), fixOn: +fOn[7].toFixed(1), off: +mo.toFixed(3), on: +mn.toFixed(3), ratio: +(mn / mo).toFixed(3), bOff, bOn, calls_info: renderer.info.render.calls, progs: renderer.info.programs.length });
    }
    // perf stage breakdown for FE on
    perf.on = true; perf.reset(); await clickFe(true); measure(30, 3, []); const rOn = perf.report();
    perf.reset(); await clickFe(false); measure(30, 3, []); const rOff = perf.report(); perf.on = false;
    out.push({ perfOn: rOn, perfOff: rOff });
  } finally { renderer.setSize(keepW, keepH, false); }
  return out;
})().then((r) => { window.__res = JSON.stringify(r); }, (e) => { window.__res = JSON.stringify({ err: String(e && e.stack || e) }); });
0
""".replace("REPS", str(reps)).replace("PRE_JS", open(os.environ["PRE"]).read() if os.environ.get("PRE") else "")
gpu = ["--use-angle=swiftshader", "--enable-unsafe-swiftshader"]
for r in range(nrun):
    hb = Headless(BROWSER, 1600, 1000, gpu, QUIET_FLAGS, tag="px2fe3_")
    try:
        c = hb.page(); c.call("Page.enable"); c.call("Runtime.enable"); c.keep_visible()
        c.goto(f"{base}/web/3d/ws_v/a/index.html?build=p2_pick&nodense=1&shadows=0")
        print(" nav", time.strftime("%H:%M:%S"), flush=True)
        c.wait("!!document.body && document.body.dataset.vaReady === '1'", 300)
        time.sleep(2); print(" ready", time.strftime("%H:%M:%S"), flush=True)
        c.js(JS_EXP if os.environ.get("EXP") else JS, await_promise=False)
        last = None; t0 = time.time()
        while True:
            raw = c.js("window.__res"); pr = c.js("window.__p")
            if pr != last: print("  p:", pr, round(time.time() - t0, 1), flush=True); last = pr
            if raw: break
            time.sleep(2)
        res = json.loads(raw)
        if isinstance(res, dict): print(json.dumps(res), flush=True); continue
    finally:
        try: hb.close()
        finally: kill_profile(hb.prof)
    *reps_, prf = res
    print(json.dumps({"fix": [(x["fixOff"], x["fixOn"]) for x in reps_], "run": r, "ratios": [x["ratio"] for x in reps_], "off": [x["off"] for x in reps_], "on": [x["on"] for x in reps_]}), flush=True)
    print(" bOff", reps_[-1]["bOff"][-1], "bOn", reps_[-1]["bOn"][-1], "calls", reps_[-1]["calls_info"], flush=True)
    if r == 0:
        def top(rep):
            st = rep["stages"]; return sorted(((k, round(v["total_ms"] / 30, 3)) for k, v in st.items()), key=lambda x: -x[1])[:14]
        print(" perfOn", top(prf["perfOn"]), flush=True); print(" perfOff", top(prf["perfOff"]), flush=True)
