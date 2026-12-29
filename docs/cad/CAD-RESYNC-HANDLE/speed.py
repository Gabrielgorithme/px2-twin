"""CAD-RESYNC-HANDLE: page load and frame time, main's checkout (old handle) against this branch, taken in turn on this PC -> speed.json. measured, on a shared PC.
    python docs/cad/CAD-RESYNC-HANDLE/speed.py C:/PX2work/main <turns>"""
import json
import socket
import subprocess
import sys
import time
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
sys.path[:0] = [str(ROOT), str(ROOT / "px2_twin/web/3d/checks")]
from browser_flags import gpu_flags  # noqa: E402
from browser_life import Headless  # noqa: E402
from headless_dump import WARM_TIMEOUT_S, kill_tree, server_env, wait_build  # noqa: E402
from render_checks import BROWSERS, QUIET_FLAGS  # noqa: E402

trees, turns = {"old": Path(sys.argv[1]), "new": ROOT}, int(sys.argv[2])
srv, base, info, rows = {}, {}, {}, {k: [] for k in trees}
num = lambda v: v["frame"]["median_ms"] if isinstance(v, dict) else v  # noqa: E731
hb = None
try:
    for k, t in trees.items():
        with socket.socket() as s:
            s.bind(("127.0.0.1", 0))
            port = s.getsockname()[1]
        srv[k] = subprocess.Popen([sys.executable, "-B", "-m", "uvicorn", "px2_twin.api.server:app", "--host", "127.0.0.1", "--port", str(port)], cwd=str(t), env=server_env(ROOT), stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        base[k] = f"http://127.0.0.1:{port}"
        wait_build(base[k], "p2_sized", WARM_TIMEOUT_S, srv[k])
    hb = Headless(next(b for b in BROWSERS if Path(b).exists()), 1600, 1000, gpu_flags("--no-proxy-server"), QUIET_FLAGS, tag="px2speed_")
    def cpu_ms(c):
        r = c.call("Performance.getMetrics")
        return 1000 * next(m["value"] for m in r.get("result", r)["metrics"] if m["name"] == "TaskDuration")

    # One tab: hb.page() always gives the browser's first tab, and a second heavy tab crashed the GPU process (12-29). Each turn loads one page, then the other.
    for n in range(turns + 1):                                        # the first turn warms both servers
        for k in (("old", "new") if n % 2 else ("new", "old")):
            c = hb.page()
            for m in ("Page.enable", "Runtime.enable", "Network.enable"):
                c.call(m)
            c.call("Performance.enable", timeDomain="threadTicks")     # CPU time of the page's main thread: other programs on the PC disturb it less
            c.call("Network.setCacheDisabled", cacheDisabled=True)
            c.keep_visible()
            c.goto(f"{base[k]}/web/3d/ws_v/a/index.html?build=p2_sized&nodense=1")
            c.wait("document.body && document.body.dataset.vaReady === '1' && window.PX2V && PX2V.ready", 900)
            r = {"load_wall_ms": c.js("PX2V.loadMs"), "load_cpu_ms": cpu_ms(c)}
            c.js("PX2V.frameTime(20, true)")
            for w, a in (("moving", "true"), ("still", "false")):
                t0 = cpu_ms(c)
                r[f"frame_{w}_wall_ms"] = num(c.js(f"PX2V.frameTime(60, {a})"))
                r[f"burst_{w}_cpu_ms"] = cpu_ms(c) - t0
            info[k] = c.js("(() => { const i = PX2V.S.looks.renderer.info.render; return { calls: i.calls, triangles: i.triangles, lines: i.lines }; })()")
            c.call("Page.navigate", url="about:blank")
            if n:
                rows[k].append(r)
                print(n, k, json.dumps(r), flush=True)
    assert info["old"]["calls"] < info["new"]["calls"], info          # two different scenes, or the comparison is void
finally:
    if hb:
        hb.close()
    for p in srv.values():
        kill_tree(p)
OUT = HERE / "speed.json"
was = json.loads(OUT.read_text(encoding="utf-8")) if OUT.exists() else {}
o = {"label": "measured, headless browser on a shared PC, turns alternating", "turns": turns, **{k: was[k] for k in ("same_scene_twice", "earlier_16_turns", "earlier_24_turns") if k in was}}
for f in rows["old"][0]:
    a, b = ([r[f] for r in rows[k]] for k in ("old", "new"))
    q = np.array(b) / a                                               # each turn's new against its own old, seconds apart
    boot = np.median(np.random.default_rng(0).choice(q, (4000, len(q))), axis=1)
    o[f] = {"paired_change_pct": round(100 * float(np.median(q) - 1), 1), "paired_95_pct": [round(100 * float(x - 1), 1) for x in np.percentile(boot, [2.5, 97.5])],
            "old": round(float(np.median(a)), 2), "new": round(float(np.median(b)), 2), "change_pct": round(100 * float(np.median(b) / np.median(a) - 1), 1), "old_range": [round(min(a), 2), round(max(a), 2)], "new_range": [round(min(b), 2), round(max(b), 2)]}
o["drawn"] = info
OUT.write_text(json.dumps(o, indent=1) + "\n", encoding="utf-8", newline="\n")
print(json.dumps(o, indent=1))
