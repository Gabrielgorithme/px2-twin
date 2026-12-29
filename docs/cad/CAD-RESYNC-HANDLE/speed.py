"""CAD-RESYNC-HANDLE: page load and frame time, main's checkout (old handle) against this branch, taken in turn on this PC -> speed.json. measured, on a shared PC.
    python docs/cad/CAD-RESYNC-HANDLE/speed.py C:/PX2work/main [turns]"""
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

trees, turns = {"old": Path(sys.argv[1]), "new": ROOT}, int(sys.argv[2]) if len(sys.argv) > 2 else 6
srv, base, rows = {}, {}, {k: [] for k in trees}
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
    for n in range(turns + 1):
        for k in (("old", "new") if n % 2 else ("new", "old")):
            c = hb.page()
            for m in ("Page.enable", "Runtime.enable", "Network.enable"):
                c.call(m)
            c.call("Network.setCacheDisabled", cacheDisabled=True)
            c.keep_visible()
            t0 = time.time()
            c.goto(f"{base[k]}/web/3d/ws_v/a/index.html?build=p2_sized&nodense=1")
            c.wait("document.body && document.body.dataset.vaReady === '1' && window.PX2V && PX2V.ready", 900)
            r = {"load_s": time.time() - t0, "page_load_ms": c.js("PX2V.loadMs")}
            for w, a in (("moving", "true"), ("still", "false")):
                r[f"frame_{w}"] = c.js(f"PX2V.frameTime(60, {a})")
            r["info"] = c.js("(() => { const i = PX2V.S.looks.renderer.info.render; return { calls: i.calls, triangles: i.triangles, lines: i.lines }; })()")
            c.call("Page.navigate", url="about:blank")
            if n:                                                     # the first turn warms both servers
                rows[k].append(r)
            print(n, k, {q: num(r[q]) for q in ("load_s", "page_load_ms", "frame_moving", "frame_still")}, flush=True)
finally:
    if hb:
        hb.close()
    for p in srv.values():
        kill_tree(p)
o = {"label": "measured, headless browser on a shared PC, turns alternating", "turns": turns}
for f in ("load_s", "page_load_ms", "frame_moving", "frame_still"):
    a, b = ([num(r[f]) for r in rows[k]] for k in ("old", "new"))
    q = np.array(b) / a                                               # each turn's new against its own old, seconds apart
    boot = np.median(np.random.default_rng(0).choice(q, (4000, len(q))), axis=1)
    o[f] = {"paired_change_pct": round(100 * float(np.median(q) - 1), 1), "paired_95_pct": [round(100 * float(x - 1), 1) for x in np.percentile(boot, [2.5, 97.5])],
            "old": round(float(np.median(a)), 2), "new": round(float(np.median(b)), 2), "change_pct": round(100 * float(np.median(b) / np.median(a) - 1), 1), "old_range": [round(min(a), 2), round(max(a), 2)], "new_range": [round(min(b), 2), round(max(b), 2)]}
o["drawn"] = {k: rows[k][-1]["info"] for k in rows}
(HERE / "speed.json").write_text(json.dumps(o, indent=1) + "\n", encoding="utf-8", newline="\n")
print(json.dumps(o, indent=1))
