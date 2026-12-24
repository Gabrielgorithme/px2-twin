"""Shut down what the viewer tests and render checks start, whole process trees included (TWIN-11, 12-04).

- ``kill_tree(proc)``: a server started with Popen (uvicorn). The venv's python.exe is a launcher that starts a
  base-python child; ``terminate()`` stops the launcher only and the server lives on (two orphans, 0.9 GB, 12-04).
- ``dump_dom(args, profile, timeout)``: one headless ``--dump-dom`` page (the viewer self-tests).

Why: on Windows the msedge.exe that Popen starts hands over to a browser process that outlives it, so a timed-out
or finished ``subprocess.run`` can leave the browser, its GPU process and its renderers alive (12-04: 6.5 GB of
headless Edge left behind, a pytest self-test browser still running hours later). ``subprocess.run`` with a timeout
can also hang for ever, since those children keep the output pipe open after the parent is killed.

Here the browser's own ``--user-data-dir`` (unique per test) finds every process it left; they are killed in a
``finally``, so a failing or timed-out test cleans up too. The user's own Edge is never touched.
"""

from __future__ import annotations

import os
import subprocess
import sys
import json
import time
import urllib.error
import urllib.request
import urllib.parse
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

import psutil  # noqa: E402

from browser_life import _procs_with  # noqa: E402  (TWIN-UI's profile-based finder)
from browser_lock import browser_lock  # noqa: E402  (BROWSER-LOCK)


def kill_tree(proc: subprocess.Popen | None, timeout: float = 5.0) -> int:
    """Kill ``proc`` and all its children, recursively (the tree is listed while the parent is alive, so the children
    are still reachable). Returns the count killed. Safe on None or on a process that already exited (then its pid is
    not looked up again, since Windows may have reused it)."""
    if proc is None or proc.poll() is not None:
        return 0
    try:
        root = psutil.Process(proc.pid)
        procs = root.children(recursive=True) + [root]
    except psutil.NoSuchProcess:
        procs = []
    for p in procs:
        try:
            p.kill()
        except (psutil.NoSuchProcess, psutil.AccessDenied):
            pass
    psutil.wait_procs(procs, timeout=timeout)
    try:
        proc.wait(timeout)
    except subprocess.TimeoutExpired:
        pass
    return len(procs)


def kill_profile(profile: str | Path, wait_s: float = 3.0) -> int:
    """Wait up to ``wait_s`` for the browser of ``profile`` to exit, then kill what is left. Returns the count killed."""
    prof = str(profile)
    t0 = time.time()
    while time.time() - t0 < wait_s and _procs_with(prof):
        time.sleep(0.25)
    killed = 0
    for _ in range(5):  # a crash handler or a late child can appear while the first ones die: repeat until none
        left = _procs_with(prof)
        if not left:
            break
        for p in left:
            try:
                p.kill()
                killed += 1
            except (psutil.NoSuchProcess, psutil.AccessDenied):
                pass
        psutil.wait_procs(left, timeout=3)
    return killed


def alive(profile: str | Path) -> list[int]:
    """PIDs of browser processes still running on ``profile``."""
    return [p.pid for p in _procs_with(str(profile))]


CHROME = r"C:\Program Files\Google\Chrome\Application\chrome.exe"


def dump_dom(args: list[str], profile: str | Path, timeout: float) -> str:
    """``args`` is the full browser command line (it must contain ``--user-data-dir=<profile>``); returns stdout,
    or what was printed before ``timeout`` if the page never finished.

    12-21: Edge 159.0.4402.72 exits with code 0 after about 1 s and prints nothing for ``--dump-dom``, whatever the
    page. When Edge prints nothing at all, the same command runs once in Chrome (same flags, its own profile); an
    empty page that Edge or Chrome did render still prints its markup, so no failure of the page is hidden.

    A profile stays with one browser (GH-TESTS-GREEN, 12-24): once a visit went to Chrome, later visits with the same
    ``profile`` go straight to Chrome's. Otherwise a second visit that Edge does print reads Edge's empty profile, not
    the settings the first one saved in Chrome's (test_va_boot on GitHub: "light" where the first visit chose dark)."""
    edge = Path(args[0]).name.lower() == "msedge.exe"
    prof = f"{profile}_chrome"
    moved = edge and Path(prof).is_dir()  # an earlier visit of this profile ran in Chrome
    out = "" if moved else _dump_once(args, profile, timeout)
    if not out.strip() and edge and Path(CHROME).exists():
        print("dump_dom: " + ("this profile's earlier visit ran in Chrome" if moved else "Edge printed nothing") +
              "; the page runs in Chrome", file=sys.stderr)
        out = _dump_once([CHROME, *(f"--user-data-dir={prof}" if a == f"--user-data-dir={profile}" else a
                                    for a in args[1:])], prof, timeout)
    return out


def _dump_once(args: list[str], profile: str | Path, timeout: float) -> str:
    assert any(a == f"--user-data-dir={profile}" for a in args), "the profile must be the one on the command line"
    with browser_lock("dump_dom"):  # BROWSER-LOCK: one browser at a time; ``timeout`` starts after it
        proc = subprocess.Popen(args, stdout=subprocess.PIPE, stderr=subprocess.DEVNULL, text=True, encoding="utf-8",
                                errors="replace")
        out = ""
        try:
            out, _ = proc.communicate(timeout=timeout)
        except subprocess.TimeoutExpired:
            pass
        finally:
            # a browser that printed its page is closing by itself and still writing its profile (the saved settings a
            # second visit reads, test_va_look / _boot): 3 s cut that off on a loaded machine
            kill_profile(profile, 30.0 if out else 3.0)
            if proc.poll() is None:
                proc.kill()
            if not out:
                try:  # the pipe closes once every process of the profile is gone
                    out, _ = proc.communicate(timeout=10)
                except (subprocess.TimeoutExpired, ValueError):
                    out = out or ""
    return out or ""


WARM_TIMEOUT_S = 600.0  # the per-test servers' warm-up limit before the shared server (conftest.py)

# COORD-CACHE (12-21): the app servers the browser tests start read the run's shared build cache,
# <PX2work>/run2_state/twin_build_cache, which every merge pre-warms for main's new tip (run2.py merge_prewarm_one).
# They used to inherit no PX2_TWIN_CACHE_DIR, and server.py only defaults to that folder in C:\PX2work\main (it looks
# for run2_state beside the checkout, not above wt2\<name>), so in a worktree each server built p2_sized and p2_pick
# from scratch into the worktree's scratch/twin_cache and often missed its 600 s warm-up on a busy PC. Safe:
# build.cache_key hashes every .py of core/twin/sims/effort and the build's inputs, and the ring tables, answers and
# toy packs there are named by it, so a hit is for the same twin code; the packs baked by px2_twin/toy (outside that
# hash) also carry that code's fingerprint in their name (toy_pack.pack_path). An explicit PX2_TWIN_CACHE_DIR wins (a
# test of the caching itself passes its own folder, as test_toy_shell does); PX2_TWIN_ISOLATED_CACHE=1 keeps the
# checkout's own cache.
SHARED_CACHE_UP = 3  # how far above the checkout run2_state is looked for (main: 1, wt2\<name>: 2)


def shared_build_cache(repo: Path) -> Path | None:
    """The run's shared build cache folder above the checkout ``repo``, if there is one."""
    for parent in list(Path(repo).resolve().parents)[:SHARED_CACHE_UP]:
        d = parent / "run2_state" / "twin_build_cache"
        if d.is_dir():
            return d
    return None


def server_env(repo: Path) -> dict[str, str]:
    """The environment for an app server a test starts from checkout ``repo``: this process's, with
    PX2_TWIN_CACHE_DIR set to the run's shared build cache when it is unset and the folder exists."""
    env = dict(os.environ)
    if not env.get("PX2_TWIN_CACHE_DIR") and env.get("PX2_TWIN_ISOLATED_CACHE") != "1":
        d = shared_build_cache(repo)
        if d is not None:
            env["PX2_TWIN_CACHE_DIR"] = str(d)
    return env


def wait_build(base: str, build: str, timeout: float = WARM_TIMEOUT_S, srv: subprocess.Popen | None = None) -> None:
    """Wait until the app server at ``base`` answers run_info for ``build`` (asking warms it in the background)."""
    t0 = time.time()
    while True:
        try:
            with urllib.request.urlopen(f"{base}/api/twin/run_info?build={build}", timeout=30) as r:
                if r.status == 200:
                    return
        except (urllib.error.URLError, ConnectionError, TimeoutError):
            pass
        if srv is not None and srv.poll() is not None:
            raise RuntimeError(f"app server exited with code {srv.returncode}")
        if time.time() - t0 > timeout:
            raise TimeoutError(f"{build} did not warm")
        time.sleep(2.0)


TOY_PACK_TIMEOUT_S = 1800.0  # the lever pack's one bake per build: 452-827 s measured (TOY-PLAY-FIX), x2 for load


def wait_toy_pack(base: str, build: str, part: str = "lever", timeout: float = TOY_PACK_TIMEOUT_S,
                  srv: subprocess.Popen | None = None) -> float:
    """TOY-PLAY-FIX: wait until the app server serves the ``part`` toy pack of ``build`` (202 while its single
    background bake runs, px2_twin/api/toy_bake.py), so a Play test's browser limit covers the page and not the bake
    (after a code change under core/twin/sims/effort the pack is cold: one bake of minutes). Returns the seconds
    waited; raises on a failed bake (500) or after ``timeout``."""
    t0 = time.time()
    while True:
        try:
            with urllib.request.urlopen(f"{base}/api/twin/toy_pack?build={build}&part={part}", timeout=60) as r:
                if r.status == 200:
                    r.read()
                    return time.time() - t0
        except urllib.error.HTTPError as exc:
            if exc.code == 500:
                raise RuntimeError(f"toy pack {part} of {build}: {exc.read()[:600]!r}") from exc
        except (urllib.error.URLError, ConnectionError, TimeoutError):
            pass
        if srv is not None and srv.poll() is not None:
            raise RuntimeError(f"app server exited with code {srv.returncode}")
        if time.time() - t0 > timeout:
            raise TimeoutError(f"toy pack {part} of {build} not baked in {timeout:.0f} s")
        time.sleep(5.0)


PAGE_BOLT_GR = 250  # the bolt and the answer's options the page opens with (shot.js ShotControl.req, cycle.js loadTwinTimeline)


def warm_page(base: str, build: str, timeout: float = 1800.0) -> str:
    """GH-TESTS-GREEN (12-23): ask the server once for the answer the page of ``build`` opens with, before its browser
    starts, as warm_run does for a run and wait_toy_pack for Play. A cold answer is a shot solve of minutes on a machine
    with few cores (246 s measured on 4 threads), and a page wait then timed the solve instead of the page. The page's
    other slow request, the mechanism geometry, is asked too (kept in the server's memory): 12 s alone, 115 s beside a
    browser drawing on the same 4 threads. Returns the answer's cache status ("computed", "hit (memory)", "hit (disk)")."""
    with urllib.request.urlopen(f"{base}/api/twin/run_info?build={build}", timeout=60) as r:
        ea = json.loads(r.read())["ea_kN"]["default"]
    body = json.dumps({"build": build, "bolt_gr": PAGE_BOLT_GR, "dry_fire": False, "ea_kN": ea, "ringdown": True, "n": 241,
                       "include_shapes": True, "effort": True, "smooth": True, "fe": True}).encode()
    req = urllib.request.Request(f"{base}/api/twin/timeline", data=body, headers={"Content-Type": "application/json"})
    with urllib.request.urlopen(req, timeout=timeout) as r:
        if r.status != 200:
            raise RuntimeError(f"/api/twin/timeline answered {r.status}")
        status = json.loads(r.read())["cache"]["status"]
    with urllib.request.urlopen(f"{base}/api/twin/mechanism_geometry?build={build}", timeout=timeout) as r:
        r.read()
    return status


def warm_run(base: str, overrides_q: str, preset: str = "cad_baseline", timeout: float = 900.0) -> None:
    """Solve the run a ``?overrides=<overrides_q>`` page asks for first (viewer.js: POST /api/run {preset, overrides})
    before its browser starts, as test_animate does for its payload. The engine caches it, so a self-test's browser
    limit covers the page and not a cold solve (that solve alone took 396 s on a loaded PC, TWIN-11 handoff)."""
    body = json.dumps({"preset": preset, "overrides": json.loads(urllib.parse.unquote(overrides_q))}).encode()
    req = urllib.request.Request(f"{base}/api/run", data=body, headers={"Content-Type": "application/json"})
    with urllib.request.urlopen(req, timeout=timeout) as r:
        if r.status != 200:
            raise RuntimeError(f"/api/run answered {r.status}")
