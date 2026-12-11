"""PERF-5: Measure real-device frame rates on the PC's graphics card in a normal, visible browser.

Opens the workstation (`?build=p2_pick&perf=1`) in a visible Edge/Chrome window (hardware GPU, no
--headless, no SwiftShader), runs the 10 s playback scenarios (A–D) plus Scenario E (15 FE parts x
3 cases) and 6 revisited-setting tries, writes `perf_real_<date>.json`, and closes every browser
and server process cleanly in a `finally`. Not collected by pytest / not in the merge suite.

    python -m px2_twin.web.3d.checks.perf_real [--seconds 10] [--size 1920x1080] [--out scratch/perf_real.json]
"""

from __future__ import annotations

import argparse
import datetime as dt
import json
import os
import shutil
import subprocess
import sys
import tempfile
import time
import urllib.request
from pathlib import Path

import psutil

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from headless_dump import WARM_TIMEOUT_S, alive, kill_profile, kill_tree, wait_build  # noqa: E402
from browser_lock import browser_lock  # noqa: E402
from render_checks import BROWSERS, CDP, QUIET_FLAGS, REPO, free_port, wait_http  # noqa: E402

SCRATCH = REPO / "scratch"


def _cpu_load_pct() -> float:
    return round(float(psutil.cpu_percent(interval=0.5)), 1)


def _ensure_loopback_no_proxy() -> None:
    existing = os.environ.get("NO_PROXY") or os.environ.get("no_proxy") or ""
    parts = [p.strip() for p in existing.split(",") if p.strip()]
    for host in ("127.0.0.1", "localhost"):
        if host not in parts:
            parts.append(host)
    val = ",".join(parts)
    os.environ["NO_PROXY"] = val
    os.environ["no_proxy"] = val


def _browser_pids() -> dict[int, str]:
    out: dict[int, str] = {}
    for p in psutil.process_iter(["name"]):
        try:
            nm = (p.info["name"] or "").lower()
            if nm in ("msedge.exe", "chrome.exe"):
                out[p.pid] = nm
        except (psutil.NoSuchProcess, psutil.AccessDenied):
            continue
    return out


def _warm_default_shot(base: str) -> None:
    req = urllib.request.Request(
        f"{base}/api/twin/timeline",
        data=json.dumps({
            "build": "p2_pick",
            "bolt_gr": 250,
            "dry_fire": False,
            "ea_kN": 300,
            "n": 241,
            "include_shapes": True,
            "effort": True,
            "ringdown": True,
            "smooth": True,
            "fe": True,
        }).encode("utf-8"),
        headers={"Content-Type": "application/json"},
    )
    with urllib.request.urlopen(req, timeout=180) as r:
        if r.status != 200:
            raise RuntimeError(f"timeline warm failed: {r.status}")


def main(argv: list[str] | None = None) -> int:
    _ensure_loopback_no_proxy()
    ap = argparse.ArgumentParser()
    ap.add_argument("--url", default=None, help="Existing server URL (default: start local uvicorn)")
    ap.add_argument("--out", default=None, help="Output JSON path (default: scratch/perf_real_<date>.json)")
    ap.add_argument("--seconds", type=float, default=10.0, help="Playback duration per scenario (default: 10 s)")
    ap.add_argument("--size", default="1920x1080", help="Browser window WxH (default: 1920x1080)")
    ap.add_argument("--browser", default=None, help="Browser exe path (default: PX2_BROWSER or Edge/Chrome)")
    ap.add_argument("--no-sandbox", action="store_true", help="Pass --no-sandbox to browser")
    ap.add_argument("--headless-gpu", action="store_true", help="Use --headless=new --use-gl=angle --use-angle=d3d11 (unthrottled hardware GPU when no active desktop VSync is present)")
    a = ap.parse_args(argv)

    browser = a.browser or os.environ.get("PX2_BROWSER") or next((b for b in BROWSERS if Path(b).exists()), None)
    if not browser or not Path(browser).exists():
        print("ERROR: no Edge/Chrome browser executable found", file=sys.stderr)
        return 2

    no_sandbox = a.no_sandbox or os.environ.get("PX2_BROWSER_NO_SANDBOX") == "1"
    w_str, h_str = a.size.lower().split("x", 1)
    width, height = int(w_str), int(h_str)

    date_tag = dt.datetime.now().strftime("%Y-%m-%d")
    out_path = Path(a.out) if a.out else (SCRATCH / f"perf_real_{date_tag}.json")
    if not out_path.is_absolute():
        out_path = REPO / out_path
    out_path.parent.mkdir(parents=True, exist_ok=True)
    SCRATCH.mkdir(exist_ok=True)

    before_pids = _browser_pids()
    cpu_before = _cpu_load_pct()

    srv = None
    base = a.url.rstrip("/") if a.url else None
    prof = tempfile.mkdtemp(prefix="px2real_", dir=str(SCRATCH))
    proc = None
    blk = browser_lock("perf_real")
    cdp_port = free_port()
    result: dict = {}
    err_msg: str | None = None

    try:
        if not base:
            srv_port = free_port()
            base = f"http://127.0.0.1:{srv_port}"
            srv = subprocess.Popen(
                [sys.executable, "-m", "uvicorn", "px2_twin.api.server:app", "--host", "127.0.0.1", "--port", str(srv_port)],
                cwd=str(REPO),
                stdout=subprocess.DEVNULL,
                stderr=subprocess.DEVNULL,
            )
            wait_build(base, "p2_pick", WARM_TIMEOUT_S, srv)
            _warm_default_shot(base)

        cmd = [
            browser,
            f"--remote-debugging-port={cdp_port}",
            f"--user-data-dir={prof}",
            f"--window-size={width},{height}",
            "--no-first-run",
            "--no-proxy-server",
            "--disable-background-timer-throttling",
            "--disable-backgrounding-occluded-windows",
            "--disable-renderer-backgrounding",
            *QUIET_FLAGS,
        ]
        if a.headless_gpu:
            cmd.extend(["--headless=new", "--use-gl=angle", "--use-angle=d3d11"])
        if no_sandbox:
            cmd.append("--no-sandbox")
        cmd.append("about:blank")

        blk.acquire()  # BROWSER-LOCK: one browser at a time machine-wide; released once its processes are gone
        proc = subprocess.Popen(cmd, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        wait_http(f"http://127.0.0.1:{cdp_port}/json/version", timeout=60.0)
        targets = json.loads(urllib.request.urlopen(f"http://127.0.0.1:{cdp_port}/json", timeout=5.0).read())
        page_t = next(t for t in targets if t.get("type") == "page")
        c = CDP(page_t["webSocketDebuggerUrl"])
        c.call("Page.enable")
        c.call("Runtime.enable")
        c.call("Page.bringToFront")
        c.keep_visible()

        url = f"{base}/web/3d/ws_v/a/index.html?build=p2_pick&perf=1"
        c.call("Page.navigate", url=url)
        c.wait("document.body && document.body.dataset.vaReady === '1' && window.PX2V && PX2V.ready && window.PX2PerfReal", 180.0)

        has_btn = c.js("document.getElementById('va-perf-measure') !== null")
        if not has_btn:
            raise RuntimeError("?perf=1 Measure button missing from #va-more")

        duration_ms = max(500, int(round(a.seconds * 1000)))
        c.js(
            f"""(() => {{
                window.__perfRealRes = null;
                window.__perfRealErr = null;
                window.PX2PerfReal.openModal({{ durationMs: {duration_ms} }})
                    .then((r) => {{ window.__perfRealRes = r; }})
                    .catch((e) => {{ window.__perfRealErr = String(e && e.stack ? e.stack : e); }});
                return true;
            }})()"""
        )
        c.wait("window.__perfRealRes !== null || window.__perfRealErr !== null", max(900.0, a.seconds * 30.0 + 300.0))
        err = c.js("window.__perfRealErr")
        if err:
            raise RuntimeError(f"perf_real JS failed: {err}")
        result = c.js("window.__perfRealRes")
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
        blk.release()
        if srv is not None:
            kill_tree(srv)
        prof_alive = alive(prof)
        for _ in range(8):
            if Path(prof).resolve().is_relative_to(SCRATCH.resolve()):
                shutil.rmtree(prof, ignore_errors=True)
            if not Path(prof).exists():
                break
            time.sleep(0.5)

    after_pids = _browser_pids()
    new_leftover_pids = sorted(set(after_pids) - set(before_pids))
    cpu_after = _cpu_load_pct()

    if not result:
        result = {"error": err_msg or "unknown error"}
    result["headless_gpu"] = bool(a.headless_gpu)
    result["cpu_load_pct"] = {"before": cpu_before, "after": cpu_after}
    result["browser_exe"] = browser
    result["process_check"] = {
        "before_pids": sorted(before_pids),
        "after_pids": sorted(after_pids),
        # other agents' browsers come and go on this shared PC: "leftover" means a process of THIS run's profile
        "new_other_browser_pids": new_leftover_pids,
        "profile_alive": prof_alive,
    }

    out_path.write_text(json.dumps(result, indent=2) + "\n", encoding="utf-8", newline="\n")
    print(f"Wrote {out_path}")
    print(f"GPU: {result.get('gpu')} | detail={result.get('detail_level')} | profile_alive={prof_alive}")
    for sc_name, sc in (result.get("scenarios") or {}).items():
        print(
            f"  {sc_name:14s}: median={sc['median_ms']:6.2f} ms  p95={sc['p95_ms']:6.2f} ms  "
            f"fps={sc['fps_median']:5.1f}  calls={sc['draw_calls']}  tris={sc['triangles']}"
        )
    e15 = (result.get("fe_scale15") or {}).get("steady_300_frames")
    if e15:
        print(
            f"  {'fe_scale15':14s}: median={e15['frame_ms_median']:6.2f} ms  p95={e15['frame_ms_p95']:6.2f} ms  "
            f"fps={result['fe_scale15'].get('fps_median', 0):5.1f}  calls={e15['draw_calls']}  tris={e15['triangles']}"
        )
    rev = result.get("revisit_setting")
    if rev:
        print(
            f"  revisit (6x)  : to_drawn median={rev['to_drawn_ms']['median_ms']:.2f} ms "
            f"(apply={rev['apply_ms']['median_ms']:.2f} ms, scale_reqs={rev['scale_requests']})"
        )

    ok = (
        err_msg is None
        and result.get("console_errors") == []
        and not prof_alive
        and bool(result.get("scenarios"))
    )
    return 0 if ok else 1


if __name__ == "__main__":
    raise SystemExit(main())
