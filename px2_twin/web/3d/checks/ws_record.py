"""TWIN-UI: render the workstation's record mode (ws.html?record) to an MP4, frame by frame, from a headless
Edge/Chrome (GPU by default). Deterministic: each frame calls ``PX2WS.record.at(t)`` and grabs the page, so the
video does not depend on the PC's speed. Encoder: the ffmpeg that ships with the venv's imageio-ffmpeg (H.264,
yuv420p, plays on phones). Muted: there is no sound track.

    python px2_twin/web/3d/checks/ws_record.py --out docs/twin_ui/px2_twin_tour_16x9.mp4
    python px2_twin/web/3d/checks/ws_record.py --format 45 --out docs/twin_ui/px2_twin_tour_4x5.mp4

``--format 169`` is 1920x1080, ``45`` is 1080x1350 (the 4:5 crop). ``--fps`` (default 24), ``--seconds`` (default:
the script's length, 45 s), ``--frames-dir`` keeps the JPEG frames too.
"""

from __future__ import annotations

import argparse
import base64
import json
import subprocess
import sys
import tempfile
import time
import urllib.request
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from render_checks import BROWSERS, CDP, QUIET_FLAGS, REPO, free_port, wait_http  # noqa: E402


def main(argv=None) -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--url", default="http://127.0.0.1:8792")
    ap.add_argument("--build", default="p2_pick")
    ap.add_argument("--format", default="169", choices=["169", "45"])
    ap.add_argument("--fps", type=int, default=24)
    ap.add_argument("--seconds", type=float, default=None)
    ap.add_argument("--out", required=True)
    ap.add_argument("--frames-dir", default=None)
    ap.add_argument("--backend", default="d3d11", choices=["d3d11", "swiftshader"])
    a = ap.parse_args(argv)
    W, H = (1920, 1080) if a.format == "169" else (1080, 1350)
    import imageio_ffmpeg

    ffmpeg = imageio_ffmpeg.get_ffmpeg_exe()
    exe = next((b for b in BROWSERS if Path(b).exists()), None)
    if not exe:
        print("no Edge/Chrome found", file=sys.stderr)
        return 3
    (REPO / "scratch").mkdir(exist_ok=True)
    prof = tempfile.mkdtemp(prefix="px2rec_", dir=str(REPO / "scratch"))
    dport = free_port()
    gpu = (["--use-angle=swiftshader", "--enable-unsafe-swiftshader"] if a.backend == "swiftshader"
           else ["--use-angle=d3d11", "--ignore-gpu-blocklist", "--enable-gpu"])
    br = subprocess.Popen([exe, "--headless=new", f"--remote-debugging-port={dport}", f"--user-data-dir={prof}", *gpu,
                           "--hide-scrollbars", *QUIET_FLAGS, f"--window-size={W},{H}", "--no-first-run", "about:blank"],
                          stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    out = Path(a.out)
    out.parent.mkdir(parents=True, exist_ok=True)
    fdir = Path(a.frames_dir) if a.frames_dir else None
    if fdir:
        fdir.mkdir(parents=True, exist_ok=True)
    enc = None
    try:
        wait_http(f"{a.url}/web/3d/ws.html")
        wait_http(f"http://127.0.0.1:{dport}/json/version")
        page = next(t for t in json.loads(urllib.request.urlopen(f"http://127.0.0.1:{dport}/json").read())
                    if t["type"] == "page")
        c = CDP(page["webSocketDebuggerUrl"])
        c.call("Page.enable")
        c.call("Runtime.enable")
        c.call("Emulation.setDeviceMetricsOverride", width=W, height=H, deviceScaleFactor=1, mobile=False)
        c.keep_visible()
        rec = "record=45" if a.format == "45" else "record"
        c.goto(f"{a.url}/web/3d/ws.html?build={a.build}&{rec}&grab")
        c.wait("document.body && document.body.dataset.wsReady === '1' && window.PX2WS && PX2WS.record", 300)
        c.wait("document.body.dataset.wsDense === '1'", 120)
        time.sleep(1.0)
        T = a.seconds or c.js("PX2WS.record.T")
        n = int(round(T * a.fps))
        enc = subprocess.Popen([ffmpeg, "-y", "-loglevel", "error", "-f", "image2pipe", "-vcodec", "mjpeg", "-framerate",
                                str(a.fps), "-i", "-", "-c:v", "libx264", "-pix_fmt", "yuv420p", "-crf", "20",
                                "-movflags", "+faststart", str(out)], stdin=subprocess.PIPE)
        t_start = time.time()
        for k in range(n):
            c.js(f"PX2WS.record.at({k / a.fps:.4f}), true")
            shot = c.call("Page.captureScreenshot", format="jpeg", quality=92)
            data = base64.b64decode(shot["data"])
            enc.stdin.write(data)
            if fdir:
                (fdir / f"f{k:05d}.jpg").write_bytes(data)
            if k % (a.fps * 5) == 0:
                print(f"frame {k}/{n}  {time.time() - t_start:.0f} s", flush=True)
        enc.stdin.close()
        enc.wait()
        errs = c.js("(PX2V.S.consoleErrors||[]).slice(-5)")
        print(json.dumps({"out": str(out), "frames": n, "fps": a.fps, "size": [W, H], "bytes": out.stat().st_size,
                          "errors": errs}))
    finally:
        if enc and enc.poll() is None:
            enc.kill()
        br.terminate()
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
