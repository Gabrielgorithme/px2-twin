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

PROF-CLEAN (12-13): ``close()`` also removes the profile folder (about 170 MB each; 582 of them, 98 GB, were left in
``scratch/`` in four days), once no process of it is left and before the browser lock is released. A launch that fails
removes it too. ``remove_profile`` is guarded to the one folder the caller made: a direct child of ``scratch/``, a real
folder (no link or junction). ``PX2_KEEP_PROFILE=1`` keeps it, for debugging. The cleanup never fails a test.
"""

from __future__ import annotations

import json
import os
import shutil
import stat
import subprocess
import tempfile
import time
import urllib.request
from pathlib import Path

import psutil

from browser_lock import browser_lock
from render_checks import CDP, REPO, free_port, wait_http

SCRATCH = REPO / "scratch"
KEEP_ENV = "PX2_KEEP_PROFILE"
REMOVE_RETRY_S = 5.0


def _is_link(p: Path) -> bool:
    """A symlink or a Windows junction / other reparse point."""
    try:
        st = os.lstat(p)
    except OSError:
        return False
    if stat.S_ISLNK(st.st_mode):
        return True
    return bool(getattr(st, "st_file_attributes", 0) & getattr(stat, "FILE_ATTRIBUTE_REPARSE_POINT", 0x400))


def remove_profile(profile: str | Path, made: str | Path, root: Path | None = None,
                   retry_s: float = REMOVE_RETRY_S) -> bool:
    """Remove the browser profile folder ``profile``, which must be ``made`` (the exact path the caller got from
    ``mkdtemp``), a direct child of ``root`` (default ``scratch/``) and a real folder, not a link or junction.

    Returns True when the folder is gone. Refuses (False, one printed line) anything else, keeps it when
    ``PX2_KEEP_PROFILE=1``, and retries for ``retry_s`` while Windows still holds a file of it, then leaves it with
    one printed line. Never raises: a cleanup must not fail a test."""
    try:
        root = Path(SCRATCH if root is None else root)
        prof, mine = Path(profile), Path(made)
        if os.environ.get(KEEP_ENV, "").strip() == "1":
            print(f"profile kept ({KEEP_ENV}=1): {prof}")
            return False
        if not prof.exists() and not _is_link(prof):
            return True
        why = None
        if os.path.normcase(os.path.abspath(prof)) != os.path.normcase(os.path.abspath(mine)):
            why = "not the folder this run made"
        elif os.path.normcase(os.path.abspath(prof.parent)) != os.path.normcase(os.path.abspath(root)):
            why = f"not a direct child of {root}"
        elif _is_link(prof) or _is_link(root):
            why = "a link or junction"
        elif not prof.is_dir():
            why = "not a folder"
        elif os.path.normcase(os.path.realpath(prof.parent)) != os.path.normcase(os.path.realpath(root)):
            why = f"resolves outside {root}"
        if why:
            print(f"profile not removed ({why}): {prof}")
            return False
        t0 = time.time()
        while True:
            shutil.rmtree(prof, ignore_errors=True)  # Python >= 3.8 on Windows: junctions inside are unlinked, not entered
            if not prof.exists():
                return True
            if time.time() - t0 >= retry_s:
                print(f"profile left (files still locked after {retry_s:.0f} s): {prof}")
                return False
            time.sleep(0.5)
    except Exception as exc:  # noqa: BLE001  (never fail a test on the cleanup)
        print(f"profile cleanup error ({exc!r}): {profile}")
        return False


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


def kill_left(profile: str | Path, rounds: int = 3) -> int:
    """Kill any browser process still running on ``profile`` (a late child after the first kill). Never raises."""
    n = 0
    try:
        for _ in range(rounds):
            left = _procs_with(str(profile))
            if not left:
                break
            for p in left:
                try:
                    p.kill()
                    n += 1
                except (psutil.NoSuchProcess, psutil.AccessDenied):
                    pass
            psutil.wait_procs(left, timeout=3)
    except Exception:  # noqa: BLE001
        pass
    return n


class Headless:
    def __init__(self, exe: str, width: int, height: int, gpu: list[str], quiet: list[str], tag: str = "px2ws_"):
        SCRATCH.mkdir(exist_ok=True)
        self.prof = tempfile.mkdtemp(prefix=tag, dir=str(SCRATCH))
        self._made = self.prof  # PROF-CLEAN: the only folder close() may remove
        self.profile_removed = False
        self.port = free_port()
        # BROWSER-LOCK: wait for this machine's one browser turn before the launch; released at the end of close()
        try:
            self.lock = browser_lock(tag.rstrip("_")).acquire()
        except BaseException:
            remove_profile(self.prof, self._made)
            raise
        try:
            self.proc = subprocess.Popen(
                [exe, "--headless=new", f"--remote-debugging-port={self.port}", f"--user-data-dir={self.prof}", *gpu,
                 "--hide-scrollbars", *quiet, f"--window-size={width},{height}", "--no-first-run", "about:blank"],
                stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        except BaseException:
            try:
                kill_left(self.prof)
                remove_profile(self.prof, self._made)
            finally:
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
        Then removes the profile folder (PROF-CLEAN), and releases the browser lock last (BROWSER-LOCK), once nothing
        of this browser is left."""
        try:
            return self._close(wait_s)
        finally:
            try:
                kill_left(self.prof)  # no process of the profile may hold its files any more
                self.profile_removed = remove_profile(self.prof, self._made)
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
