"""SMALL-MOVERS: the bolt-hold arm, the trigger plunger and the springs as the page draws them, timeline and Play.

The page (headless, no picture: setU and a scripted Play frame place the parts before any drawing, so no pose is rendered) gives the matrices and spring vertices it draws at every timeline sample and midpoint,
and in Play over the lever's whole range, the trigger pull and the loaded bolt. checks/small_movers.py then
measures how deep each of these parts goes into any neighbour, on sections of the CAD mesh: at most 0.1 mm (spec).
Also: the same rule in both modes, the "display rule" mark, and the rule file of every served mesh set up to date.

    python px2_twin/web/3d/test_small_movers.py out.json [port]    # the same numbers as a table, with "before"
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

import numpy as np
import pytest

V3D = Path(__file__).resolve().parent
REPO = V3D.parents[2]
sys.path[:0] = [str(REPO), str(V3D), str(V3D / "checks")]
import small_movers as sm  # noqa: E402
from browser_flags import gpu_flags  # noqa: E402
from browser_life import Headless  # noqa: E402
from render_checks import BROWSERS, QUIET_FLAGS  # noqa: E402

USES_TOY_PACKS = True
PAGE_BUILDS = ("p2_sized",)  # conftest: the page's answer is solved before the browser's clock starts
LIMIT_MM = 0.1
INDEX = json.loads((V3D / "meshes" / "index.json").read_text(encoding="utf-8"))
SERVED = sorted(set(INDEX["builds"].values()))
BROWSER = next((b for b in BROWSERS if Path(b).exists()), None)
PARTS = ("lever", "midarm", "carriage", "nut", "sear", "trigger", "cushion_rear", "cushion_front", "cushion_closer")

JS = r"""(async () => {
  const S = PX2V.S, A = S.anim, PARTS = %PARTS%;
  const rows = [], springs = {}, row = (m) => [0, 1, 2, 3].flatMap((i) => [0, 1, 2, 3].map((j) => m.elements[4 * j + i]));
  const grab = (tag) => {
    const o = { tag, m: {}, v: {}, d: {}, bolt: S.shot?.drawnBoltX() ?? null };
    for (const id of PARTS) { const q = A.rigid[id]?.nodes[0]; if (q) { q.mesh.updateWorldMatrix(true, false); o.m[id] = row(q.mesh.matrixWorld); } }
    for (const d of Object.values(A.movers)) {
      o.d[d.id] = { value: d.value, drivers: d.drivers ?? null };
      for (const q of d.nodes) {
        q.mesh.updateWorldMatrix(true, false); o.m[q.node] = row(q.mesh.matrixWorld);
        if (d.kind === 'twist') { const k = `${q.node}|${d.sig}`; springs[k] ||= Array.from(q.mesh.geometry.attributes.position.array); o.v[q.node] = k; }
      }
    }
    rows.push(o);
  };
  const out = { mesh: S.partmap.mesh.id };
  if (%PLAY%) {
    const t = PX2V.toy; t.pause(true); t.queueDraw(true); t.reset('rest'); t.frame(0); // queueDraw: placed at once, one picture at the end (mode.js)
    const L = S.payload.samples.map((s) => (s.poses?.lever ? -s.poses.lever.angle_deg : null)).filter((x) => x !== null);
    const a = Math.min(...L), b = Math.max(...L);
    for (const [way, n] of [['pull', 1], ['return', -1]]) for (let k = 0; k <= Math.ceil((b - a) / 0.5); k++) {
      const th = n > 0 ? Math.min(b, a + 0.5 * k) : Math.max(a, b - 0.5 * k);
      t.pose(th); t.frame(0); grab(`${way} lever ${th.toFixed(1)}`);
    }
    %AFTER%
  } else {
    const s = S.payload.samples;
    for (let i = 0; i < s.length; i++) for (const w of i + 1 < s.length ? [0, 0.5] : [0]) {
      PX2V.setU(s[i].u + (w ? w * (s[i + 1].u - s[i].u) : 0)); grab(`${s[i].phase}.${s[i].segment} #${i}+${w}`);
    }
    out.marks = Object.values(A.movers).flatMap((d) => d.nodes.map((q) => {
      PX2V.select(q.node);
      return [q.node, document.querySelector(`#tree li[data-node="${CSS.escape(q.node)}"] .amark`)?.textContent ?? null, document.querySelector('#part-info [data-rule]')?.textContent ?? null];
    }));
    PX2V.select(null);
  }
  return Object.assign(out, { rows, springs });
})()"""

# Play: cocked, a bolt loaded, the trigger pulled through the break, then the shot at a few times (the bolt under the arm)
AFTER = r"""
    t.reset('cocked'); t.frame(0); grab('cocked, no bolt');
    t.selectBolt(250); t.loadBolt(); const w = t.shotWait(t.shot().loaded.key); if (w) await w;
    t.frame(1 / 60); grab('bolt loaded');
    t.grab('trigger'); for (let k = 1; k <= 40 && !t.fired(); k++) { t.frame(1 / 60, null, 4.2 * k / 40); grab(`trigger pull ${k}`); }
    t.release('trigger'); out.fired = !!t.fired();
    for (let ms = 0; ms <= 8; ms += 0.25) { t.shotAt(ms / 1e3); grab(`shot ${ms} ms`); }
    t.reset('rest'); t.frame(0); grab('rest again');
"""


def dump(base: str, build: str = "p2_sized", modes=("timeline", "Play")) -> dict:
    """What the page draws in both modes: {"timeline": {...}, "Play": {...}}."""
    hb, out = Headless(BROWSER, 1600, 1000, gpu_flags("--no-proxy-server"), QUIET_FLAGS, tag="px2movers_"), {}
    try:
        for mode in modes:
            q = "&play=1" if mode == "Play" else ""
            c = hb.page()
            c.call("Page.enable")
            c.call("Runtime.enable")
            c.keep_visible()
            c.goto(f"{base}/web/3d/ws_v/a/index.html?build={build}&nodense=1&shadows=0{q}")
            c.wait("document.body && document.body.dataset.vaReady === '1' && window.PX2V && PX2V.ready" + (" && PX2V.toy && PX2V.toy.on" if q else ""), 900)
            js = JS.replace("%PLAY%", "true" if q else "false").replace("%PARTS%", json.dumps(PARTS)).replace("%AFTER%", AFTER)
            c.js_drained("PX2V.toy?.pause(true)")  # the page's own first pictures are out of the way before the long script
            out[mode] = c.js_drained(js)
    finally:
        hb.close()
    return out


def judge(G: sm.Geo, d: dict, before: bool = False) -> dict:
    """{"part | neighbour": [worst overlap mm, where]} over the drawn poses. before: the small parts as the part map alone
    draws them (arm and springs still, plunger and trigger spring fixed in the trigger), at the same poses."""
    D, worst = sm.Drawn(G), {}
    own = {k: np.array(v, dtype=np.float32).reshape(-1, 3).round(5) for k, v in d["springs"].items()}
    # the page keeps the mesh file's vertex order, so the CAD-pose mesh gives the springs' faces
    seen = set()
    for r in d["rows"]:
        mats = dict(r["m"])
        if before:
            for n in sm.moved(G.nodes):
                mats.pop(n, None)
            verts = {}
        else:
            verts = {n: own[k] for n, k in r["v"].items()}
        key = json.dumps([sorted((k, np.round(v, 4).tolist()) for k, v in mats.items() if k not in ("lever", "midarm")), sorted(r["v"].values()), r["bolt"] if (r["bolt"] or 0) < -140 else None])
        if key in seen:
            continue
        seen.add(key)
        for (a, b), mm in D.at(mats, verts, r["bolt"]).items():
            if mm > worst.get(f"{a} | {b}", [0.0])[0]:
                worst[f"{a} | {b}"] = [round(mm, 3), r["tag"]]
    return dict(sorted(worst.items(), key=lambda t: -t[1][0]))


# ------------------------------------------------------------------------------------------------ tests
@pytest.mark.parametrize("mesh", SERVED)
def test_every_served_mesh_has_its_rule_and_it_is_this_meshs(mesh):
    """A CAD resync that points a build at a new set without a rule file would leave these parts frozen again."""
    R = json.loads(sm.out_path(mesh).read_text(encoding="utf-8"))
    pm = json.loads((V3D / "twin" / f"partmap_{mesh}.json").read_text(encoding="utf-8"))
    assert R["mesh"] == mesh and R["parts_json_sha256"] == pm["mesh"]["parts_json_sha256"], "run checks/small_movers.py --mesh"
    assert "display rule" in R["provenance"] and "not a simulation" in R["provenance"]
    assert {n for r in R["rules"] for n in r["nodes"]} == set(sm.moved(sm.Geo(mesh).nodes))


@pytest.mark.skipif(BROWSER is None, reason="no Edge/Chrome for the headless test")
def test_small_parts_do_not_enter_their_neighbours_in_either_mode(twin_server):
    G = sm.Geo(INDEX["builds"]["p2_sized"])
    got = dump(twin_server)
    assert got["Play"]["fired"]
    for mode, d in got.items():
        assert d["mesh"] == G.id
        # every third drawn pose here, every pose in docs/twin/small_movers/overlaps.json (the script below)
        w = judge(G, {**d, "rows": d["rows"][::3]})
        assert {k: v for k, v in w.items() if v[0] > LIMIT_MM} == {}, mode
        # the check sees the old drawing: carriage through the arm, plunger in its bolt, sear in the spring leg
        old = judge(G, {**d, "rows": d["rows"][::12]}, before=True)
        assert old["BoltHoldArm#1 | SliderSpacer#1"][0] > 3 and old["TriggerPlunger#1 | SafetyStopBolt#1"][0] > 1 and old["SearSpring#1 | Sear#1"][0] > 1, old
    # one rule: the same table read at the same driver gives the same value in both modes
    R = {r["part"]: r for r in json.loads(sm.out_path(G.id).read_text(encoding="utf-8"))["rules"]}
    for mode, d in got.items():
        for r in d["rows"]:
            for part in ("bolt_hold", "trigger_plunger"):
                x = r["d"][part]
                want = max(np.interp(q, t["x"], t["y"]) for q, t in zip(x["drivers"], R[part]["tables"]) if q is not None)
                assert abs(want - x["value"]) < 1e-6, (mode, r["tag"], part)
    marks = got["timeline"]["marks"]
    assert len(marks) == len(sm.moved(G.nodes)) and all(m[1] == "display rule" and "not a simulation" in m[2] for m in marks), marks


if __name__ == "__main__":
    base, res = f"http://127.0.0.1:{sys.argv[2] if len(sys.argv) > 2 else 8000}", {}
    for build, modes in (("p2_sized", ("timeline", "Play")), ("p2_pick", ("timeline",))):
        geo = sm.Geo(INDEX["builds"][build])
        for m, d in dump(base, build, modes).items():
            res[f"{build}, {m}"] = r = {"mesh": geo.id, "poses": len(d["rows"]), "before": judge(geo, d, True), "after": judge(geo, d)}
            print(build, m, json.dumps(r, indent=1), flush=True)
    Path(sys.argv[1]).write_text(json.dumps({"unit": "mm, deepest point inside the other part", **res}, indent=1) + "\n", encoding="utf-8", newline="\n")
