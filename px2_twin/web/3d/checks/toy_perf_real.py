"""TOY-PERF: time a scripted 10 s Play session (pull, hold, release, snap-back) on the PC's graphics card.

Opens the workstation in Play (`?build=p2_sized&play=1&perf=1`) in a normal, visible Edge/Chrome window on the GPU
(ANGLE D3D11, no headless, no SwiftShader), runs `PX2PerfReal.run` (in Play: toy/perf_play.js measurePlaySession, the
same thing the ?perf=1 Measure entry runs) and `PX2V.frameTime(120, true)` (the GPU-synced frame time, moving frame =
the scripted Play session), records the CPU load before and after, writes one JSON and closes every browser and server
process it started in a `finally` (through browser_lock: one browser at a time machine-wide).
Not collected by pytest; never in the merge suite.

    python -m px2_twin.web.3d.checks.toy_perf_real --label before [--seconds 10] [--size 1600x1000]
        [--cpu-throttle 4] [--out docs/handoffs/perf_real/toy_perf_before_<date>.json]

`--cpu-throttle N` sets Chrome's CPU throttling (DevTools Emulation.setCPUThrottlingRate): an emulation of a slower
CPU for the script side, not a phone.
"""

from __future__ import annotations

import argparse
import datetime as dt
import json
import subprocess
import sys
import tempfile
import urllib.request
from pathlib import Path

import psutil

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from headless_dump import WARM_TIMEOUT_S, alive, kill_profile, kill_tree, server_env, wait_build  # noqa: E402
from browser_lock import browser_lock  # noqa: E402
from browser_life import remove_profile  # noqa: E402
from render_checks import BROWSERS, CDP, QUIET_FLAGS, REPO, free_port, wait_http  # noqa: E402
from perf_real import _browser_pids, _cpu_load_pct, _ensure_loopback_no_proxy  # noqa: E402

SCRATCH = REPO / "scratch"
OUT_DIR = REPO / "docs" / "handoffs" / "perf_real"


def main(argv: list[str] | None = None) -> int:
    _ensure_loopback_no_proxy()
    ap = argparse.ArgumentParser()
    ap.add_argument("--label", required=True, help="before / after / ... (goes in the file name)")
    ap.add_argument("--url", default=None, help="existing server URL (default: start a local uvicorn)")
    ap.add_argument("--build", default="p2_sized")
    ap.add_argument("--out", default=None)
    ap.add_argument("--seconds", type=float, default=10.0)
    ap.add_argument("--size", default="1600x1000", help="browser window WxH (the page then is about 1576 x 908)")
    ap.add_argument("--cpu-throttle", type=float, default=0.0, help="Emulation.setCPUThrottlingRate (an emulation)")
    ap.add_argument("--extra", default="", help="extra URL flags, e.g. '&toylite=1'")
    a = ap.parse_args(argv)

    browser = next((b for b in BROWSERS if Path(b).exists()), None)
    if not browser:
        print("ERROR: no Edge/Chrome", file=sys.stderr)
        return 2
    w, h = (int(x) for x in a.size.lower().split("x", 1))
    date_tag = dt.datetime.now().strftime("%Y-%m-%d")
    out = Path(a.out) if a.out else OUT_DIR / f"toy_perf_{a.label}_{date_tag}.json"
    if not out.is_absolute():
        out = REPO / out
    out.parent.mkdir(parents=True, exist_ok=True)
    SCRATCH.mkdir(exist_ok=True)

    before_pids = _browser_pids()
    cpu_before = _cpu_load_pct()
    srv = None
    base = a.url.rstrip("/") if a.url else None
    prof = tempfile.mkdtemp(prefix="px2toyperf_", dir=str(SCRATCH))
    proc = None
    blk = browser_lock("toy_perf_real")
    cdp_port = free_port()
    result: dict = {}
    err_msg = None
    cpu_during = []
    try:
        if not base:
            port = free_port()
            base = f"http://127.0.0.1:{port}"
            srv = subprocess.Popen([sys.executable, "-m", "uvicorn", "px2_twin.api.server:app", "--host", "127.0.0.1",
                                    "--port", str(port)], cwd=str(REPO), env=server_env(REPO),
                                   stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
            wait_build(base, a.build, WARM_TIMEOUT_S, srv)
        cmd = [browser, f"--remote-debugging-port={cdp_port}", f"--user-data-dir={prof}", f"--window-size={w},{h}",
               "--no-first-run", "--no-proxy-server", "--use-angle=d3d11", "--disable-background-timer-throttling",
               "--disable-backgrounding-occluded-windows", "--disable-renderer-backgrounding", *QUIET_FLAGS, "about:blank"]
        blk.acquire()
        proc = subprocess.Popen(cmd, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        wait_http(f"http://127.0.0.1:{cdp_port}/json/version", timeout=60.0)
        targets = json.loads(urllib.request.urlopen(f"http://127.0.0.1:{cdp_port}/json", timeout=5.0).read())
        c = CDP(next(t for t in targets if t.get("type") == "page")["webSocketDebuggerUrl"])
        c.call("Page.enable")
        c.call("Runtime.enable")
        c.call("Page.bringToFront")
        c.keep_visible()
        c.call("Page.navigate", url=f"{base}/web/3d/ws_v/a/index.html?build={a.build}&play=1&perf=1{a.extra}")
        try:
            c.wait("document.body && document.body.dataset.vaReady === '1' && window.PX2V && PX2V.ready && PX2V.toy && PX2V.toy.on && window.PX2PerfReal", 300.0)
        except Exception:
            print("page state:", c.js("JSON.stringify({va: document.body && document.body.dataset.vaReady, ready: !!(window.PX2V && PX2V.ready), "
                                      "toy: !!(window.PX2V && PX2V.toy), pr: !!window.PX2PerfReal, err: window.PX2V && PX2V.S && PX2V.S.consoleErrors.slice(0, 5), "
                                      "e2: window.PX2V && PX2V.error})"), file=sys.stderr)
            raise
        if a.cpu_throttle > 1:
            c.call("Emulation.setCPUThrottlingRate", rate=a.cpu_throttle)
        dur = max(500, int(round(a.seconds * 1000)))
        c.js(f"""(() => {{ window.__r = null; window.__e = null;
            PX2PerfReal.run({{ durationMs: {dur} }}).then((r) => {{ window.__r = r; }}).catch((e) => {{ window.__e = String(e && e.stack || e); }});
            return true; }})()""")
        psutil.cpu_percent(interval=None)
        for _ in range(int(a.seconds * 4) + 400):
            cpu_during.append(psutil.cpu_percent(interval=0.25))
            if c.js("window.__r !== null || window.__e !== null"):
                break
        if c.js("window.__e"):
            raise RuntimeError(c.js("window.__e"))
        result = c.js("window.__r")
        c.js("""(() => { window.__ft = null; PX2V.frameTime(120, true).then((r) => { window.__ft = r; }); return true; })()""")
        c.wait("window.__ft !== null", 300.0)
        result["frameTime_120_moving"] = c.js("window.__ft")
        result["page_css"] = c.js("[innerWidth, innerHeight]")
        result["lite_detail_level"] = c.js("PX2V.S.feStress ? PX2V.S.feStress.detailLevel() : null")
        try:
            c.ws.close()
        except Exception:
            pass
    except Exception as exc:
        err_msg = repr(exc)
        print(f"ERROR: {err_msg}", file=sys.stderr)
    finally:
        try:
            ver = json.loads(urllib.request.urlopen(f"http://127.0.0.1:{cdp_port}/json/version", timeout=2.0).read())
            bc = CDP(ver["webSocketDebuggerUrl"])
            bc.ws.settimeout(3)
            bc.call("Browser.close")
            bc.ws.close()
        except Exception:
            pass
        if proc is not None and proc.poll() is None:
            try:
                proc.kill()
                proc.wait(timeout=3)
            except Exception:
                pass
        kill_profile(prof, wait_s=2.0)
        if alive(prof):
            kill_profile(prof, wait_s=0.5)
        prof_alive = alive(prof)
        remove_profile(prof, prof)
        blk.release()
        if srv is not None:
            kill_tree(srv)

    if not result:
        result = {"error": err_msg or "unknown error"}
    result["label"] = a.label
    result["cpu_throttle_emulation"] = a.cpu_throttle or None
    result["cpu_load_pct"] = {"before": cpu_before, "during_median": sorted(cpu_during)[len(cpu_during) // 2] if cpu_during else None,
                              "after": _cpu_load_pct()}
    result["window"] = [w, h]
    result["browser_exe"] = browser
    result["process_check"] = {"new_other_browser_pids": sorted(set(_browser_pids()) - set(before_pids)), "profile_alive": prof_alive}
    out.write_text(json.dumps(result, indent=2) + "\n", encoding="utf-8", newline="\n")
    print(f"Wrote {out}")
    f = result.get("frame_interval") or {}
    print(f"GPU: {result.get('gpu')} | median {f.get('median_ms')} ms p95 {f.get('p95_ms')} ms >20ms {result.get('over_20ms_share')}"
          f" | stages {result.get('stages_median_ms_moving')} | calls {result.get('draw_calls_median')} | cpu {result['cpu_load_pct']}")
    return 0 if err_msg is None and not prof_alive else 1


if __name__ == "__main__":
    raise SystemExit(main())
