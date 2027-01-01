"""CAD-RESYNC-KNOB: does the cable, as the page draws it, lie in the groove of its knob? Numbers from the scene, both sides, in the
timeline (every sample and half way between) and in Play (lever pulled and returned, latched, trigger, shot).

The page gives the drawn cord near each knob (centreline and drawn radius at every ring of its tubes: the eye round the knob and the
cable's leg from the eye's throat to the cam). Each ring is measured against the closed mesh of every still part within reach:
depth = r - distance (r + distance when the centreline itself is inside). For the eye also its height and how far it stands off the knob.

    python px2_twin/web/3d/checks/knob_cable.py [--url http://127.0.0.1:PORT] [--out FILE]      (without --url it starts its own server)"""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
V3D, REPO = HERE.parent, HERE.parents[3]
sys.path[:0] = [p for p in (str(REPO), str(V3D), str(HERE)) if p not in sys.path]
import string_clearance as sc  # noqa: E402

REACH = 30.0                     # mm round the knob's axis
BUILD = "p2_sized"

JS = r"""(async () => {
  const S = PX2V.S, A = S.anim, rows = [];
  for (let k = 0; k < 600 && !A.wrapGeo && !S.wrapError; k++) await new Promise((r) => setTimeout(r, 100));
  const r4 = (x) => Math.round(x * 1e4) / 1e4;
  const grab = (tag) => {
    const o = { tag, c: {} };
    for (const tb of Object.values(A.tubes)) {
      if (tb.role !== 'cable_secondary') continue;
      const w = A.wraps[`knob:${tb.sid}`], side = tb.sid.endsWith('_left') ? 'left' : 'right';
      if (!tb.mesh.visible) { o.c[side] = null; continue; }
      const K = w && w.points ? w.knob_centre : A.knobs?.[side];
      const near = (q) => {
        const P = q.cordP || q.points, R = q.cordR;
        // the leg: one point past the reach is kept, so the line is whole
        let n = P.length; if (q === tb) { n = P.findIndex((p) => Math.hypot(p[0] - K[0], p[1] - K[1]) > %REACH%); n = n < 0 ? P.length : n + 1; }
        return P.slice(0, n).map((p, i) => [...p, R ? R[i] : q.diameter / 2].map(r4));
      };
      tb.mesh.updateWorldMatrix(true, false);
      o.c[side] = { K, leg: near(tb), eye: w && w.mesh.visible && w.points ? near(w) : null, world: tb.mesh.matrixWorld.elements.every((v, i) => Math.abs(v - (i % 5 ? 0 : 1)) < 1e-9) };
    }
    rows.push(o);
  };
  if (%PLAY%) {
    const t = PX2V.toy; t.pause(true); t.queueDraw(true); t.reset('rest'); t.frame(0); grab('rest');
    const L = S.payload.samples.map((s) => (s.poses?.lever ? -s.poses.lever.angle_deg : null)).filter((x) => x !== null);
    const a = Math.min(...L), b = Math.max(...L);
    for (const [way, n] of [['pull', 1], ['return', -1]]) for (let k = 0; k <= Math.ceil(b - a); k++) {
      const th = n > 0 ? Math.min(b, a + k) : Math.max(a, b - k);
      t.pose(th); t.frame(0); grab(`${way} lever ${th.toFixed(1)}`);
    }
    t.reset('cocked'); t.frame(0); grab('cocked');
    t.selectBolt(250); t.loadBolt(); const w = t.shotWait(t.shot().loaded.key); if (w) await w;
    t.frame(1 / 60); grab('bolt loaded');
    t.grab('trigger'); for (let k = 1; k <= 40 && !t.fired(); k++) { t.frame(1 / 60, null, 4.2 * k / 40); grab(`trigger ${k}`); }
    t.release('trigger');
    for (let ms = 0; ms <= 40; ms += 0.5) { t.shotAt(ms / 1e3); grab(`shot ${ms} ms`); }
    t.reset('rest'); t.frame(0); grab('rest again');
  } else {
    const s = S.payload.samples;
    for (let i = 0; i < s.length; i++) for (const w of i + 1 < s.length ? [0, 0.5] : [0]) {
      PX2V.setU(s[i].u + (w ? w * (s[i + 1].u - s[i].u) : 0)); grab(`${s[i].phase}.${s[i].segment} #${i}+${w}`);
    }
  }
  return { mesh: S.partmap.mesh.id, error: S.wrapError || null, eye: A.wrapGeo?.knob ?? null, rows };
})()"""


def dump(base: str, build: str = BUILD, modes=("timeline", "Play")) -> dict:
    from browser_flags import gpu_flags
    from browser_life import Headless
    from render_checks import BROWSERS, QUIET_FLAGS
    browser = next(b for b in BROWSERS if Path(b).exists())
    hb, out = Headless(browser, 1600, 1000, gpu_flags("--no-proxy-server"), QUIET_FLAGS, tag="px2knob_"), {}
    try:
        for mode in modes:
            q = "&play=1" if mode == "Play" else ""
            c = hb.page()
            c.call("Page.enable")
            c.call("Runtime.enable")
            c.keep_visible()
            c.goto(f"{base}/web/3d/ws_v/a/index.html?build={build}&nodense=1&shadows=0{q}")
            c.wait("document.body && document.body.dataset.vaReady === '1' && window.PX2V && PX2V.ready" + (" && PX2V.toy && PX2V.toy.on" if q else ""), 900)
            c.js_drained("PX2V.toy?.pause(true)")
            out[mode] = c.js_drained(JS.replace("%PLAY%", "true" if q else "false").replace("%REACH%", str(REACH)))
    finally:
        hb.close()
    return out


class Parts:
    """Closed meshes of the still parts that come within reach of a knob."""

    def __init__(self, mesh: str):
        import trimesh
        pm = json.loads((V3D / "twin" / f"partmap_{mesh}.json").read_text(encoding="utf-8"))
        skip = {b["node"] for b in pm["string"]["bodies"] if b.get("node")} | set(pm["limbs"]["nodes"]) | {n for p in pm["parts"].values() if p.get("animated") for n in p["nodes"]}
        scene = trimesh.load(REPO / "data/meshes" / mesh / "px2.glb", force="scene")
        self.tri = {}
        K = None
        box = {}
        for n in scene.graph.nodes_geometry:
            if n in skip or sc.CAD_BOLT.match(n):
                continue
            T, g = scene.graph[n]
            m = scene.geometry[g].copy()
            m.apply_transform(T)
            box[n] = (m.bounds, m)
        knobs = {n: b.mean(0) for n, (b, _) in box.items() if n.startswith("CableKnob#")}
        for n, (b, m) in box.items():
            if any(np.all(b[0, :2] <= K[:2] + REACH) and np.all(b[1, :2] >= K[:2] - REACH) and b[0, 2] < K[2] + 15 and b[1, 2] > K[2] - 15 for K in knobs.values()):
                self.tri[n] = sc.closed_mesh(m)
        self.knobs = knobs

    def depth(self, pts: np.ndarray) -> dict:
        """{part: [deepest mm, at]} of a cord's rings (x, y, z, r) that come within 0.5 mm of the part."""
        out = {}
        for n, (t, _) in self.tri.items():
            lo, hi = t.min((0, 1)), t.max((0, 1))
            k = np.all((pts[:, :3] >= lo - 2.5) & (pts[:, :3] <= hi + 2.5), axis=1)
            if not k.any():
                continue
            P = pts[k]
            d, w = sc.distance_winding(t, P[:, :3], 2.5)
            dep = np.where(np.abs(w) > 0.5, P[:, 3] + d, P[:, 3] - d)
            j = int(np.argmax(dep))
            if dep[j] > -0.5:
                out[n] = [round(float(dep[j]), 3), P[j, :3].round(2).tolist()]
        return out


def rings(P: list, step: float) -> np.ndarray:
    P = np.asarray(P, float)
    return sc.densify(P, step)


def judge(d: dict) -> dict:
    parts, out = Parts(d["mesh"]), {"mesh": d["mesh"], "eye": d["eye"], "samples": len(d["rows"]), "sides": {}}
    for side, sg in (("left", 1), ("right", -1)):
        rows = [(r["tag"], r["c"].get(side)) for r in d["rows"]]
        drawn = [(t, c) for t, c in rows if c]
        worst, seen, eye = {}, set(), dict(z=[], off_axis=[], radius=[], r_drawn=[], join=[])
        knob = next(n for n, K in parts.knobs.items() if K[1] * sg > 0)
        for tag, c in drawn:
            assert c["world"], "the cable's tube is moved in the scene"
            if c["eye"] is None:
                worst.setdefault("no eye drawn", [0.0, None, tag])
                continue
            K, E, L = np.array(c["K"]), np.array(c["eye"]), np.array(c["leg"])
            R = np.hypot(*(E[1:-1, :2] - K[:2]).T)
            on = R < R.min() + 0.01
            eye["z"] += [E[:, 2].min(), E[:, 2].max()]
            eye["radius"] += [R[on].min(), R[on].max()]
            eye["r_drawn"] += [E[1:-1, 3][on].min(), E[1:-1, 3][on].max()]
            eye["join"].append(float(np.linalg.norm(E[0, :3] - L[0, :3])))
            eye["off_axis"].append(float(np.linalg.norm(K[:2] - parts.knobs[knob][:2])))
            key = (*E[0, :2].round(2), *L[-1, :3].round(1))      # same place of the cable: same depths
            if key in seen:
                continue
            seen.add(key)
            for what, P in (("eye", E), ("leg", L)):
                for n, (mm, at) in parts.depth(rings(P, 0.5)).items():
                    if mm > worst.get(f"{what} | {n}", [-9.0])[0]:
                        worst[f"{what} | {n}"] = [mm, at, tag]
        out["sides"][side] = dict(drawn=len(drawn), not_drawn=len(rows) - len(drawn), places_measured=len(seen), knob=knob, deepest_mm=dict(sorted(worst.items(), key=lambda q: -q[1][0])),
                                  **{k: [round(float(min(v)), 4), round(float(max(v)), 4)] for k, v in eye.items() if v})
    return out


def main(argv=None) -> dict:
    ap = argparse.ArgumentParser()
    ap.add_argument("--url")
    ap.add_argument("--out", default=str(REPO / "audit_out/knob_cable.json"))
    a = ap.parse_args(argv)
    res = {"label": "drawn cable against the CAD's mesh, read from the page"}

    def run(base, mode):
        raw = dump(base, modes=(mode,))[mode]
        (REPO / "audit_out").mkdir(exist_ok=True)
        (REPO / f"audit_out/knob_cable_raw_{mode}.json").write_text(json.dumps(raw), encoding="utf-8", newline="\n")
        res[mode] = judge(raw)
        Path(a.out).write_text(json.dumps(res, indent=1) + "\n", encoding="utf-8", newline="\n")
        print(mode, json.dumps(res[mode], indent=1), flush=True)

    if a.url:
        for m in ("timeline", "Play"):
            run(a.url, m)
        return res
    import importlib.util
    import inspect
    spec = importlib.util.spec_from_file_location("px2_web_conftest", V3D / "conftest.py")
    cf = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(cf)
    from px2_twin.api.toy_bake import BACKGROUND_PARTS
    gen = inspect.unwrap(cf.twin_server)()
    try:
        base = next(gen)
        run(base, "timeline")
        for p in BACKGROUND_PARTS:                                   # Play's own data, baked by the server in the background
            cf.wait_toy_pack(base, BUILD, p, srv=cf._servers.get(base))
        run(base, "Play")
    finally:
        gen.close()
    return res


if __name__ == "__main__":
    main()
