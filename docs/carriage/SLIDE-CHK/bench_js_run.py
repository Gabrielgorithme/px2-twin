"""SLIDE-CHK: run Gabriel's bench page engine (docs/reference/PX2_Slider_and_Lever_Bench.html, its own JavaScript) in
headless Edge at the twin's full-draw pose of p2_pick, and write docs/carriage/SLIDE-CHK/bench_js_fulldraw.json.

Two runs of the page's engine:
  same_inputs: its beam() on the twin's inputs at that pose (carriage_statics N1, N2, C, u; the preset's flanks and
               plate bands, the build's 5.0 rear pin, the CAD midarm bands): the method cross-check. The Python port
               per_slider.bench_beam must reproduce it (test_per_slider.py).
  page_as_is:  the page's own evaluate() (its kinematics, hook height, statics and its 11-29 geometry: 3.0 dowels,
               flats 1.8, 2.0 flank depth) at its own full draw (its hook at its nut hand-off x -183.6, 0.08 mm
               ahead of the twin's full-draw rear pin, where the page's string force is already 0), with the twin's
               string force and mu, constant curve.
The page file is read, never changed: the engine script is copied out and its api object is given beam() too.

Run: python docs/carriage/SLIDE-CHK/bench_js_run.py   (needs Microsoft Edge; about 2 minutes with the build)
"""

from __future__ import annotations

import json
import re
import sys
import tempfile
from pathlib import Path

REPO = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(REPO))
sys.path.insert(0, str(REPO / "px2_twin" / "web" / "3d" / "checks"))

from headless_dump import dump_dom  # noqa: E402

from px2_twin.sims.carriage_statics.schema import CarriagePoint  # noqa: E402
from px2_twin.sims.slider_beam.per_slider import bench_inputs  # noqa: E402
from px2_twin.sims.slider_beam.trig22 import rear_pin_design  # noqa: E402
from px2_twin.twin.build import build_design, load_definition, rear_pin, run_build  # noqa: E402

EDGE = [r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe",
        r"C:\Program Files\Microsoft\Edge\Application\msedge.exe"]
PAGE = REPO / "docs" / "reference" / "PX2_Slider_and_Lever_Bench.html"
OUT = Path(__file__).resolve().parent / "bench_js_fulldraw.json"


def engine_js() -> str:
    html = PAGE.read_text(encoding="utf-8")
    m = re.search(r"<script>(/\* PX2 slider and lever engine.*?)</script>", html, re.S)
    js = m.group(1)
    assert "var api = { defaults: defaults," in js
    return js.replace("var api = { defaults: defaults,", "var api = { beam: beam, lateral: lateral, defaults: defaults,")


def main() -> None:
    defn = load_definition("p2_pick")
    res = run_build("p2_pick")
    design = build_design(defn)
    rd = rear_pin_design(design, rear_pin(defn))
    p = CarriagePoint(**res.sims["carriage_statics"]["points"][-1])
    inputs = bench_inputs(design, rd, p)
    page = {"x2": p.xR_B, "Fpeak": p.F_N, "mu": float(design.plates_sliders.mu)}
    script = """
var E = Engine, I = %s, Q = %s, out = {same_inputs: {}, page_as_is: null};
['D1', 'D2'].forEach(function (k) {
  var a = I[k], P = E.defaults(); P.dowelD = a.d; P.across = a.across; P.flat = a.flat; P.sliderE = a.slider_E; P.dowelE = a.dowel_E;
  var r = E.beam(P, {sl: a.sl}, a.loads);
  out.same_inputs[k] = r.fl.map(function (f) { return {n: f.n, load: f.load, pMean: f.pMean, pPeak: f.pPeak}; });
});
var P = E.defaults(); P.Fpeak = Q.Fpeak; P.mu = Q.mu; P.curve = 'constant';
var e0 = E.evaluate(P, Q.x2), x2 = Q.x2 + (P.stringNutX - e0.S.hook[0]) + 1e-4, e = E.evaluate(P, x2);
out.page_as_is = {x2: x2, x2_twin: Q.x2, F: e.F, frac: e.frac, C: e.R && e.R.C, N1: e.R && e.R.N1, N2: e.R && e.R.N2, hand: e.R && e.R.hand,
  u: e.R && e.R.u, hook: e.S.hook, D1: e.S.D1, flat: P.flat, depth: P.depth, dowelD: P.dowelD,
  flanks: e.L ? {D1: e.L.D1.fl.map(function (f) { return {n: f.n, fl: f.fl, load: f.load, pMean: f.pMean, pPeak: f.pPeak}; }),
                 D2: e.L.D2.fl.map(function (f) { return {n: f.n, fl: f.fl, load: f.load, pMean: f.pMean, pPeak: f.pPeak}; })} : null};
document.getElementById('out').textContent = JSON.stringify(out);
""" % (json.dumps(inputs), json.dumps(page))
    html = ("<!doctype html><html><body><pre id='out'>pending</pre><script>" + engine_js() + "</script><script>"
            + script + "</script></body></html>")
    edge = next(e for e in EDGE if Path(e).exists())
    with tempfile.TemporaryDirectory() as td:
        f = Path(td) / "bench.html"
        f.write_text(html, encoding="utf-8")
        prof = Path(td) / "profile"
        args = [edge, "--headless=new", "--disable-gpu", "--no-first-run", f"--user-data-dir={prof}",
                "--dump-dom", f.as_uri()]
        dom = dump_dom(args, prof, 120.0)
    m = re.search(r"<pre id=\"out\">(.*?)</pre>", dom, re.S)
    js_out = json.loads(m.group(1).replace("&amp;", "&").replace("&lt;", "<").replace("&gt;", ">"))
    rec = {
        "about": "SLIDE-CHK: Gabriel's bench page engine run in headless Edge (bench_js_run.py) at p2_pick's full draw "
                 "(carriage_statics points[-1]). same_inputs = its beam() on the twin's inputs; page_as_is = its own "
                 "evaluate() on its 11-29 geometry with the twin's F and mu. Simulated (both models); inputs assumed "
                 "or from CAD as in the build definition.",
        "pose": {"xR_B": p.xR_B, "draw_mm": p.draw_mm, "F_N": p.F_N, "C_N": p.C_N, "N1_N": p.N1_N, "N2_N": p.N2_N,
                 "u_coupler": list(p.u_coupler), "hand_N": p.hand_N},
        "inputs": inputs, "page_inputs": page, "js": js_out,
    }
    OUT.write_text(json.dumps(rec, indent=1) + "\n", encoding="utf-8", newline="\n")
    print(json.dumps(js_out, indent=1))


if __name__ == "__main__":
    main()
