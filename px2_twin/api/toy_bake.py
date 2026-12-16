"""TOY-PLAY-FIX: the slow toy packs are baked once per build, in a child process, never twice at once.

Gabriel 12-16, "clicking 'play' doesn't really do anything": the lever pack (TOY-LEVER-REF, ``part=lever``) was baked
inside the request that asked for it, about 14 min of pure Python in the server process, cached only at the end;
every Play click started another bake and the server stopped answering its other endpoints. Now:

- a request for a part in ``BACKGROUND_PARTS`` whose pack is not on disk starts ONE bake (``python -m
  px2_twin.api.toy_bake <build> <part>``, a child process at below-normal priority, so the server's own threads keep
  the interpreter) and answers 202 ``{"status": "baking", ...}`` at once; later requests during the bake get the same
  202 and start nothing (an in-process lock, and a lock file beside the pack against a second server on the same
  cache); when the child has written the pack, the request serves it from disk like any cached pack;
- the server starts the default build's bake itself once its twin build is warm (``warm_after``, off with
  ``PX2_TWIN_WARM=0`` or ``PX2_TOY_WARM=0``), so the first Play click usually finds the pack ready;
- the child runs ``toy_pack.get_pack`` unchanged: the pack's bytes are those of the in-request bake.

This module lives outside core/twin/sims/effort on purpose: it is not part of the build's code fingerprint, so it does
not by itself invalidate the build or its packs.
"""

from __future__ import annotations

import json
import os
import subprocess
import sys
import threading
import time
from pathlib import Path
from typing import Any

REPO = Path(__file__).resolve().parents[2]
BACKGROUND_PARTS = ("lever",)  # measured 12-16: lever 827 s cold (pure Python); cocking 0.1 s, served in the request
RETRY_AFTER_S = 2
STALE_LOCK_S = 3 * 3600.0  # a lock file older than this, whose process is gone, is someone's crash: taken over


def child_command() -> list[str]:
    """The bake child's command (build, part and the pack's path are appended). ``PX2_TOY_BAKE_CHILD`` (a JSON list)
    replaces it in the tests only (px2_twin/web/3d/checks/fake_toy_bake.py: a CPU-bound stand-in of known length)."""
    env = os.environ.get("PX2_TOY_BAKE_CHILD")
    return list(json.loads(env)) if env else [sys.executable, "-m", "px2_twin.api.toy_bake"]


def _pid_alive(pid: int) -> bool:
    try:
        import psutil

        return psutil.pid_exists(pid)
    except Exception:  # noqa: BLE001  (no psutil: trust the lock's age instead)
        return True


class ToyBaker:
    """One bake per (build, part) at a time; the state the 202 answers report."""

    def __init__(self) -> None:
        self._lock = threading.Lock()
        self._jobs: dict[tuple[str, str], dict[str, Any]] = {}
        self.started = 0  # bakes this process started (tests: a second request starts none)

    # ------------------------------------------------------------------------------------------------ state
    def status(self, build: str, part: str) -> dict[str, Any]:
        """None-free status of the pack: ready | baking | failed | cold."""
        from px2_twin.twin.toy_pack import pack_path

        path, _ = pack_path(build, part)
        with self._lock:
            job = self._jobs.get((build, part))
            if path.exists():
                return {"status": "ready", "build": build, "part": part}
            if job is None:
                return {"status": "cold", "build": build, "part": part}
            return self._job_status(job)

    def _job_status(self, job: dict[str, Any]) -> dict[str, Any]:
        p = job.get("proc")
        if p is not None and p.poll() is not None and p.returncode != 0:
            job["error"] = job.get("error") or f"bake exited with code {p.returncode}: {_tail(job['log'])}"
        out = {"status": "failed" if job.get("error") else "baking", "build": job["build"], "part": job["part"],
               "elapsed_s": round(time.time() - job["t0"], 1), "expected_s": job.get("expected_s"),
               "retry_after_s": RETRY_AFTER_S, "by": job["by"]}
        if job.get("error"):
            out["error"] = job["error"]
        return out

    # ------------------------------------------------------------------------------------------------ bake
    def ensure(self, build: str, part: str) -> dict[str, Any]:
        """The pack's status; starts the bake when the pack is neither on disk nor being baked."""
        from px2_twin.twin.toy_pack import pack_path

        path, _ = pack_path(build, part)
        with self._lock:
            if path.exists():
                self._jobs.pop((build, part), None)
                return {"status": "ready", "build": build, "part": part}
            job = self._jobs.get((build, part))
            if job is not None:
                st = self._job_status(job)
                if st["status"] == "failed":
                    # reported once, then forgotten: the next request (a new Play click) tries again
                    self._jobs.pop((build, part), None)
                    _drop_lock(job)
                elif job.get("proc") is not None and job["proc"].poll() == 0 and not path.exists():
                    self._jobs.pop((build, part), None)
                    _drop_lock(job)
                    st = {**st, "status": "failed", "error": f"bake ended without writing {path.name}: "
                                                              f"{_tail(job['log'])}"}
                elif job.get("proc") is None and not _foreign_alive(job["lockfile"]):
                    self._jobs.pop((build, part), None)  # the other server's bake ended without a pack: start ours
                    return self._start(build, part, path)
                return st
            return self._start(build, part, path)

    def _start(self, build: str, part: str, path: Path) -> dict[str, Any]:
        lockfile = path.with_name(path.name + ".baking")
        log = path.with_name(path.name + ".bake.log")
        job = {"build": build, "part": part, "t0": time.time(), "lockfile": lockfile, "log": log,
               "expected_s": _expected_s(path, part), "proc": None, "by": "this server"}
        path.parent.mkdir(parents=True, exist_ok=True)
        try:
            fd = os.open(str(lockfile), os.O_CREAT | os.O_EXCL | os.O_WRONLY)
        except FileExistsError:
            if _foreign_alive(lockfile):
                info = _read_lock(lockfile)
                job["t0"] = info.get("t0", job["t0"])
                job["by"] = f"another server (pid {info.get('pid')})"
                self._jobs[(build, part)] = job
                return self._job_status(job)
            lockfile.unlink(missing_ok=True)  # a crashed bake's lock
            fd = os.open(str(lockfile), os.O_CREAT | os.O_EXCL | os.O_WRONLY)
        flags = 0
        if sys.platform == "win32":
            flags = subprocess.BELOW_NORMAL_PRIORITY_CLASS | subprocess.CREATE_NO_WINDOW
        with open(log, "w", encoding="utf-8", newline="\n") as lf:
            proc = subprocess.Popen(child_command() + [build, part, str(path)], cwd=str(REPO),
                                    stdout=lf, stderr=subprocess.STDOUT, stdin=subprocess.DEVNULL,
                                    creationflags=flags)
        with os.fdopen(fd, "w", encoding="utf-8", newline="\n") as f:
            json.dump({"pid": proc.pid, "server_pid": os.getpid(), "t0": job["t0"]}, f)
        job["proc"] = proc
        self._jobs[(build, part)] = job
        self.started += 1
        threading.Thread(target=self._reap, args=(job,), name=f"toy-bake-{build}-{part}", daemon=True).start()
        return self._job_status(job)

    def _reap(self, job: dict[str, Any]) -> None:
        job["proc"].wait()
        _drop_lock(job)

    def warm_after(self, service: Any, build: str, poll_s: float = 2.0, give_up_s: float = 3600.0) -> None:
        """Start the build's background packs once the twin service has warmed the build (so the two do not fight for
        the CPU at server start)."""

        def go() -> None:
            t_end = time.time() + give_up_s
            while time.time() < t_end and service.state(build) in ("warming", "cold"):
                time.sleep(poll_s)
            if service.state(build) != "ready":
                return
            for part in BACKGROUND_PARTS:
                try:
                    self.ensure(build, part)
                except Exception:  # noqa: BLE001  (a request will start it and report the error)
                    pass

        threading.Thread(target=go, name=f"toy-warm-{build}", daemon=True).start()

    def stop(self) -> None:
        """Server shutdown: the bakes this server started stop with it (their lock files go too)."""
        with self._lock:
            for job in self._jobs.values():
                p = job.get("proc")
                if p is not None and p.poll() is None:
                    p.terminate()
                    try:
                        p.wait(10)
                    except subprocess.TimeoutExpired:
                        p.kill()
                    _drop_lock(job)
            self._jobs.clear()


def _read_lock(lockfile: Path) -> dict[str, Any]:
    try:
        return json.loads(lockfile.read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return {}


def _foreign_alive(lockfile: Path) -> bool:
    if not lockfile.exists():
        return False
    info = _read_lock(lockfile)
    t0 = info.get("t0") or lockfile.stat().st_mtime
    if time.time() - t0 > STALE_LOCK_S:
        return False
    pid = info.get("pid")
    if pid is None:  # being written by its owner right now
        return time.time() - lockfile.stat().st_mtime < 30
    return _pid_alive(int(pid))


def _drop_lock(job: dict[str, Any]) -> None:
    if job.get("proc") is None:
        return  # another server's lock: not ours to remove
    info = _read_lock(job["lockfile"])
    if info.get("pid") == job["proc"].pid:
        job["lockfile"].unlink(missing_ok=True)


def _tail(log: Path, n: int = 600) -> str:
    try:
        return log.read_text(encoding="utf-8", errors="replace")[-n:].strip()
    except OSError:
        return ""


def _expected_s(path: Path, part: str) -> float | None:
    """The bake time an older pack of this build and part recorded (manifest.bake_s), for the 'preparing' message."""
    build = path.name.split("_toy_")[0].rsplit("_", 1)[0]
    olds = sorted(path.parent.glob(f"{build}_*_toy_{part}_*.json"), key=lambda p: p.stat().st_mtime, reverse=True)
    for p in olds[:3]:
        try:
            v = json.loads(p.read_text(encoding="utf-8"))["manifest"].get("bake_s")
            if v:
                return float(v)
        except (OSError, ValueError, KeyError, TypeError):
            continue
    return None


BAKER = ToyBaker()


def main(argv: list[str]) -> int:
    """The child: bake one pack with toy_pack.get_pack (which writes it to the cache atomically)."""
    build, part = argv[0], argv[1]
    import px2_twin.toy.toy_latch  # noqa: F401  (registers part=latch, as the server does)
    import px2_twin.toy.toy_trigger  # noqa: F401  (registers part=trigger)
    from px2_twin.twin.toy_pack import get_pack

    from px2_twin.twin.toy_pack import pack_path

    if len(argv) > 2 and Path(argv[2]).resolve() != pack_path(build, part)[0].resolve():
        print(f"refused: the server expects {argv[2]}, this process would write {pack_path(build, part)[0]}", flush=True)
        return 2
    t0 = time.perf_counter()
    pack = get_pack(build, part)
    print(f"baked {build} {part} in {time.perf_counter() - t0:.1f} s (manifest bake_s {pack['manifest'].get('bake_s')})",
          flush=True)
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
