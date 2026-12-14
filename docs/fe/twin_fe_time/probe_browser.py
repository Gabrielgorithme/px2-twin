"""TWIN-FE-TIME: read the running twin's FE colour state per sample (mode, uFeScale, weights, uLive, status)."""
import json, os, socket, subprocess, sys, time
from pathlib import Path
REPO = Path(".").resolve()
V3D = REPO / "px2_twin/web/3d"
sys.path.insert(0, str(REPO)); sys.path.insert(0, str(V3D / "checks"))
from browser_life import Headless
from headless_dump import alive, kill_profile, kill_tree, wait_build
from render_checks import BROWSERS, QUIET_FLAGS
BROWSER = next(b for b in BROWSERS if Path(b).exists())
with socket.socket() as s:
    s.bind(("127.0.0.1", 0)); port = s.getsockname()[1]
base = f"http://127.0.0.1:{port}"
srv = subprocess.Popen([sys.executable, "-m", "uvicorn", "px2_twin.api.server:app", "--host", "127.0.0.1", "--port", str(port)],
                       cwd=str(REPO), stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
hb = None
try:
    wait_build(base, "p2_sized", 900, srv)
    hb = Headless(BROWSER, 1400, 900, ["--use-angle=swiftshader", "--enable-unsafe-swiftshader"], QUIET_FLAGS, tag="px2ft_")
    c = hb.page(); c.call("Page.enable"); c.call("Runtime.enable"); c.keep_visible()
    c.goto(f"{base}/web/3d/ws_v/a/index.html?nodense=1&shadows=0")
    c.wait("window.PX2V && window.PX2V.ready && document.body.dataset.wsReady === '1'", 600)
    c.js("document.querySelector('#va-colour [data-colour=\"fe\"]').click()")
    c.wait("window.PX2V.S.feStress.scales && Object.keys(window.PX2V.S.feStress.state).length > 30", 300)
    js = r"""(async () => {
      const V = window.PX2V, S = V.S, fe = S.feStress, P = S.payload;
      const parts = %s;
      const segs = P.samples.map((s) => s.segment);
      const pick = [];
      const add = (seg, k) => { const ii = segs.map((s, i) => s === seg ? i : -1).filter((i) => i >= 0); for (const j of k) if (ii[j] !== undefined) pick.push(ii[j]); };
      add('pull_away', [0, 23]); add('release', [0, 8]); add('launch', [0, 4, 9, 13, 17]); add('after_shot', [0, 4]); add('ring_down', [0, 2, 4, 8, 20, 50, 112]);
      const out = [];
      for (const i of pick) {
        for (let w = 0; w < 100 && !fe.scales; w++) await new Promise((r) => setTimeout(r, 50));
        V.setSample(i);
        for (let w = 0; w < 400; w++) {
          fe.paint(S.parts, S.look, S.selected, i, P);
          if (parts.every((n) => fe.state[n] && fe.state[n].kind !== 'loading')) {
            const sup = ['RiserLeft#1', 'RiserRight#1', 'RearLimbHolder#1'].every((n) => fe.state[n]?.feMode === 2 || fe.state[n]?.kind === 'refused');
            if (sup || w > 200) break;
          }
          await new Promise((r) => setTimeout(r, 50));
        }
        for (const node of parts) {
          const st = fe.state[node] || {}; const p = S.parts.find((q) => q.node === node);
          const U = p?.mesh?.material?.userData?.fe;
          out.push([i, P.samples[i].segment, node, st.kind, st.summary?.load_case, st.feMode ?? null, U ? +U.uFeScale.value.toFixed(4) : null,
                    st.weights ? st.weights.map((w) => +w.toFixed(3)) : null, typeof st.uLive === 'number' ? +st.uLive.toFixed(4) : null,
                    st.scaleInfo?.status ?? null]);
        }
      }
      return JSON.stringify(out);
    })()"""
    parts = ["RiserLeft#1", "RiserRight#1", "RearLimbHolder#1", "PlateSliderV3#1", "PlateMidarmV2#1", "SliderBody_OutPlateV2#1",
             "SliderBody_MidPlateV2#1", "SliderBody_MidPlate2#1", "LimbClamp#1", "EccentricBush#1", "25mm Limb#1", "25mm Limb#3"]
    res = json.loads(c.js(js % json.dumps(parts)))
    with open("scratch/probe_browser.json", "w", newline="\n") as f: json.dump(res, f)
    for r in res: print(r)
finally:
    if hb is not None:
        try: hb.close()
        finally: kill_profile(hb.prof)
    kill_tree(srv)
