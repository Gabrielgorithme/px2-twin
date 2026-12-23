"""CUSHIONS-BACK: the plastic sliders as the page draws them (scene matrices, no picture), timeline and Play.

    python docs/twin/cushions_back/page_check.py [out.json]

Opens the app's own page headless. Timeline: every sample and the midpoint to the next. Play: the lever posed every
0.25 deg from the stow stop to the rear stop. For each slider node: its flank direction (tools/twin_cushions.slot_axis) turned by the matrix the
scene draws it with, against the tangent of its slot (tools/twin_motion_check.slot_paths) at its pin."""
import json
import math
import socket
import subprocess
import sys
from pathlib import Path

import numpy as np

REPO = Path(__file__).resolve().parents[3]
V3D = REPO / "px2_twin" / "web" / "3d"
sys.path[:0] = [str(REPO), str(V3D), str(V3D / "checks")]
from browser_flags import gpu_flags  # noqa: E402
from browser_life import Headless  # noqa: E402
from headless_dump import kill_tree, wait_build  # noqa: E402
from render_checks import BROWSERS, QUIET_FLAGS  # noqa: E402

from tools import twin_motion_check as tmc  # noqa: E402

BUILD = "p2_sized"
JS = r"""(async () => {
  const S = PX2V.S, pm = S.partmap, ids = ['cushion_rear', 'cushion_front', 'cushion_closer'];
  const nodes = ids.flatMap((id) => (pm.parts[id]?.nodes || []).map((n) => [id, n]));
  const grab = (tag) => { const o = { tag, m: {} }; for (const [, n] of nodes) { const q = S.byNode[n].mesh; q.updateWorldMatrix(true, false); o.m[n] = [...q.matrixWorld.elements]; } return o; };
  const out = { mesh: pm.mesh.id, nodes, parts: Object.fromEntries(ids.map((id) => [id, pm.parts[id]])), rows: [] };
  if (%PLAY%) {
    const t = PX2V.toy; t.pause(true); t.reset('rest'); t.frame(0);
    const L = S.payload.samples.map((s) => (s.poses?.lever ? -s.poses.lever.angle_deg : null)).filter((x) => x !== null);
    const a = Math.min(...L), b = Math.max(...L);
    for (let th = a; th <= b; th += 0.25) { t.pose(th); t.frame(0); const o = grab(`lever ${th.toFixed(2)}`); o.x = t.sample().poses.carriage.origin_B[0]; out.rows.push(o); }
  } else {
    const s = S.payload.samples;
    for (let i = 0; i < s.length; i++) for (const w of i + 1 < s.length ? [0, 0.5] : [0]) {
      const u = s[i].u + (w ? w * (s[i + 1].u - s[i].u) : 0);
      PX2V.setU(u); PX2V.draw(); out.rows.push(grab(`${s[i].phase}.${s[i].segment} #${i}+${w}`));
    }
    PX2V.select(nodes[0][1]);
    out.click = document.querySelector('#part-info [data-rule]')?.textContent ?? null;
    out.mark = document.querySelector(`#tree li[data-node="${CSS.escape(nodes[0][1])}"] .amark`)?.textContent ?? null;
    PX2V.select(null);
  }
  return out;
})()"""


def judge(r):
    paths, worst = tmc.slot_paths(), {}
    for row in r["rows"]:
        for pid, n in r["nodes"]:
            M = np.array(row["m"][n]).reshape(4, 4).T
            p = r["parts"][pid]
            o = M @ np.array([*p["cad_pose"]["origin_B"], 1.0])
            a = math.radians(next(q["angle_deg"] for q in p["reference_points"] if q["feature"] == n))
            d = M[:3, :3] @ np.array([math.cos(a), 0.0, math.sin(a)])
            off, tan = tmc.on_path(paths[tmc.CUSHION_PIN[pid]], (o[0], o[2]))
            dev = tmc._ang180(math.degrees(math.atan2(d[2], d[0])) - tan)
            w = worst.setdefault(n, {"part": pid, "deg": -1.0, "mm": 0.0})
            if dev > w["deg"]:
                w.update(deg=round(dev, 3), at=row["tag"])
            w["mm"] = max(w["mm"], round(off, 4))
    return worst


def main(out=None):
    with socket.socket() as s:
        s.bind(("127.0.0.1", 0))
        port = s.getsockname()[1]
    base = f"http://127.0.0.1:{port}"
    srv = subprocess.Popen([sys.executable, "-m", "uvicorn", "px2_twin.api.server:app", "--host", "127.0.0.1", "--port", str(port)],
                           cwd=str(REPO), stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    hb, res = None, {}
    try:
        wait_build(base, BUILD, 900, srv)
        hb = Headless(next(b for b in BROWSERS if Path(b).exists()), 1600, 1000, gpu_flags("--no-proxy-server"), QUIET_FLAGS, tag="px2cushions_")
        for name, q in (("timeline", ""), ("Play", "&play=1")):
            c = hb.page()
            c.call("Page.enable")
            c.call("Runtime.enable")
            c.keep_visible()
            c.goto(f"{base}/web/3d/ws_v/a/index.html?build={BUILD}&nodense=1&shadows=0{q}")
            c.wait("document.body && document.body.dataset.vaReady === '1' && window.PX2V && PX2V.ready" + (" && PX2V.toy && PX2V.toy.on" if q else ""), 900)
            r = c.js(JS.replace("%PLAY%", "true" if q else "false"))
            res[name] = {"mesh": r["mesh"], "poses": len(r["rows"]), "click": r.get("click"), "mark": r.get("mark"), "worst": judge(r)}
            if q:
                res[name]["rear_pin_x"] = [round(f(x["x"] for x in r["rows"]), 3) for f in (min, max)]
            print(name, json.dumps(res[name], indent=1), flush=True)
    finally:
        if hb is not None:
            hb.close()
        kill_tree(srv)
    if out:
        Path(out).write_text(json.dumps(res, indent=1) + "\n", encoding="utf-8", newline="\n")


if __name__ == "__main__":
    main(*sys.argv[1:])
