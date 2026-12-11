"""TWIN-UI: one headless Edge/Chrome for a batch of captures, always shut down with its whole process tree.

Why: on Windows the msedge.exe that Popen starts hands over to a browser process that outlives it, so
``proc.terminate()`` leaves the browser, its GPU process and its renderers running (12-04: 17 browsers, 6.5 GB left
behind by the stills and the record script). Here every process is found by its own ``--user-data-dir`` (unique per
launch), so shutting down never touches the user's own Edge or another script's browser.

    from browser_life import Headless
    with Headless(exe, W, H, gpu_flags, quiet_flags, tag="px2ws_") as hb:
        c = hb.page()          # CDP on the first page
        ...
    # here: Browser.close was sent, then anything still alive with that profile was killed

``leftovers(tag)`` lists the PIDs of any capture browser of this repo still alive (to check after a run).
"""

from __future__ import annotations

import json
import subprocess
import tempfile
import time
import urllib.request

import psutil

from browser_lock import browser_lock
from render_checks import CDP, REPO, free_port, wait_http

SCRATCH = REPO / "scratch"


def _procs_with(profile: str) -> list[psutil.Process]:
    key = profile.lower().replace("/", "\\")
    out = []
    for p in psutil.process_iter(["name", "cmdline"]):
        try:
            if (p.info["name"] or "").lower() not in ("msedge.exe", "chrome.exe"):
                continue
            cl = " ".join(p.info["cmdline"] or []).lower().replace("/", "\\")
            if key in cl:
                out.append(p)
        except (psutil.NoSuchProcess, psutil.AccessDenied):
            continue
    return out


def leftovers(tag: str = "px2") -> list[int]:
    """PIDs of capture browsers whose profile is under this repo's scratch folder and starts with ``tag``."""
    key = str(SCRATCH / tag)
    return [p.pid for p in _procs_with(key)]


class Headless:
    def __init__(self, exe: str, width: int, height: int, gpu: list[str], quiet: list[str], tag: str = "px2ws_"):
        SCRATCH.mkdir(exist_ok=True)
        self.prof = tempfile.mkdtemp(prefix=tag, dir=str(SCRATCH))
        self.port = free_port()
        # BROWSER-LOCK: wait for this machine's one browser turn before the launch; released at the end of close()
        self.lock = browser_lock(tag.rstrip("_")).acquire()
        try:
            self.proc = subprocess.Popen(
                [exe, "--headless=new", f"--remote-debugging-port={self.port}", f"--user-data-dir={self.prof}", *gpu,
                 "--hide-scrollbars", *quiet, f"--window-size={width},{height}", "--no-first-run", "about:blank"],
                stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        except BaseException:
            self.lock.release()
            raise

    def __enter__(self):
        return self

    def __exit__(self, *exc):
        self.close()
        return False

    def page(self) -> CDP:
        wait_http(f"http://127.0.0.1:{self.port}/json/version")
        t = next(t for t in json.loads(urllib.request.urlopen(f"http://127.0.0.1:{self.port}/json").read())
                 if t["type"] == "page")
        return CDP(t["webSocketDebuggerUrl"])

    def close(self, wait_s: float = 5.0) -> int:
        """Browser.close, wait, then kill what is left of this profile's processes. Returns how many were killed.
        Releases the browser lock last (BROWSER-LOCK), once nothing of this browser is left."""
        try:
            return self._close(wait_s)
        finally:
            self.lock.release()

    def _close(self, wait_s: float) -> int:
        try:
            ver = json.loads(urllib.request.urlopen(f"http://127.0.0.1:{self.port}/json/version", timeout=2).read())
            b = CDP(ver["webSocketDebuggerUrl"])
            b.ws.settimeout(3)
            b.call("Browser.close")
        except Exception:
            pass
        t0 = time.time()
        while time.time() - t0 < wait_s and _procs_with(self.prof):
            time.sleep(0.25)
        left = _procs_with(self.prof)
        for p in left:
            try:
                p.kill()
            except psutil.NoSuchProcess:
                pass
        psutil.wait_procs(left, timeout=3)
        if self.proc.poll() is None:
            self.proc.kill()
        return len(left)
