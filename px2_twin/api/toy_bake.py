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
- the twin's own build warm-ups come first (rework 12-17: after a code change every build is cold, and the warm-up
  bake started beside the p2_pick warm-up the test server asks for next, which then missed its 600 s): the warm-up
  bake waits until no build has been warming for ``QUIET_S``, and while any build of the service warms, the bake
  child is suspended and resumed after (reported as ``paused`` in the 202);
- every pack Play loads is baked this way (``BACKGROUND_PARTS``); a pack whose bake reads another (``DEPS``) waits
  for that one's bake instead of baking it a second time inside its own child;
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
# Play's packs, all baked in the background (merge with TOY-TRIG 12-18: Play also loads latch, trigger and
# trigger_loads; their bakes, read from the packs' manifest.bake_s on this PC: cocking 118 s cold (draw_force), lever
# 338-827 s, latch 755 s, trigger 230 s, trigger_loads 76 s; any of them in a request starves the server as the lever
# did). DEPS: a part whose bake reads another part's pack waits for that pack's own (single) bake, so no pack is ever
# baked twice at once by two children.
BACKGROUND_PARTS = ("cocking", "lever", "latch", "trigger", "trigger_loads")
DEPS = {"latch": ("cocking",), "trigger_loads": ("trigger",)}
RETRY_AFTER_S = 2
STALE_LOCK_S = 3 * 3600.0  # a lock file older than this, whose process is gone, is someone's crash: taken over
QUIET_S = 15.0  # the warm-up bake starts once no twin build has warmed for this long (a page asks for its build
                # within a second or two of the previous one being ready: the test server asks p2_pick right after)


def child_command() -> list[str]:
    """The bake child's command (build, part and the pack's path are appended). ``PX2_TOY_BAKE_CHILD`` (a JSON list)
    replaces it in the tests only (px2_twin/web/3d/checks/fake_toy_bake.py: a CPU-bound stand-in of known length)."""
    env = os.environ.get("PX2_TOY_BAKE_CHILD")
    return list(json.loads(env)) if env else [sys.executable, "-m", "px2_twin.api.toy_bake"]


def _tree(pid: int) -> list[Any]:
    """The process and its children (the venv's python.exe is a launcher that starts the real interpreter)."""
    try:
        import psutil

        p = psutil.Process(pid)
        return [p, *p.children(recursive=True)]
    except Exception:  # noqa: BLE001  (gone, or no psutil)
        return []


def _suspend(pid: int, on: bool, done: dict[int, Any] | None = None) -> None:
    """Suspend (or resume) the process tree. With ``done`` (pid -> process, kept by the caller), a suspend skips
    the processes already suspended and records the new ones (the venv launcher may start its interpreter between
    two calls), and a resume also resumes every recorded one, then forgets them."""
    procs = _tree(pid)
    if not on and done:
        procs = list({q.pid: q for q in [*done.values(), *procs]}.values())
    for q in procs:
        if on and done is not None and q.pid in done:
            continue
        try:
            q.suspend() if on else q.resume()
            if on and done is not None:
                done[q.pid] = q
        except Exception:  # noqa: BLE001  (ended meanwhile)
            pass
    if not on and done is not None:
        done.clear()


def warming_builds(service: Any) -> list[str]:
    """The builds the twin service is warming right now (its warm threads), [] for a service without them."""
    try:
        return [n for n in list(getattr(service, "_threads", {})) if service.state(n) == "warming"]
    except Exception:  # noqa: BLE001
        return []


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
        self.service: Any = None  # the twin service whose build warm-ups pause the bakes (set by warm_after)
        self.pauses = 0  # times a bake was suspended for a build warm-up (tests)

    # ------------------------------------------------------------------------------------------------ state
    def status(self, build: str, part: str) -> dict[str, Any]:
        """None-free status of the pack: ready | baking | failed | cold."""
        from px2_twin.twin.toy_pack import pack_path

        path, _ = pack_path(build, part)
        with self._lock:
            job = self._jobs.get((build, part))
            if _readable(path):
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
        if job.get("paused"):
            out["paused"] = f"the twin is loading build {job['paused']} first"
        if job.get("error"):
            out["error"] = job["error"]
        return out

    # ------------------------------------------------------------------------------------------------ bake
    def ensure(self, build: str, part: str) -> dict[str, Any]:
        """The pack's status; starts the bake when the pack is neither on disk nor being baked. A part with
        dependencies (DEPS) first ensures them and reports 'baking' (``waiting_for``) until they are ready."""
        from px2_twin.twin.toy_pack import pack_path

        path, _ = pack_path(build, part)
        for dep in DEPS.get(part, ()):
            d = self.ensure(build, dep)
            if d["status"] == "failed":
                return {**d, "part": part, "error": f"the {dep} pack it needs: {d.get('error')}"}
            if d["status"] != "ready":
                own = _expected_s(path, part)
                exp = (d.get("expected_s") or 0.0) + (own or 0.0)
                return {**d, "part": part, "waiting_for": dep, "expected_s": exp or None}
        with self._lock:
            if _readable(path):
                done = self._jobs.pop((build, part), None)
                if done is not None:
                    _drop_lock(done)  # the pack is there: no bake can start again, the lock has done its job
                return {"status": "ready", "build": build, "part": part}
            job = self._jobs.get((build, part))
            if job is not None:
                st = self._job_status(job)
                if st["status"] == "failed":
                    # reported once, then forgotten: the next request (a new Play click) tries again
                    self._jobs.pop((build, part), None)
                    _drop_lock(job)
                elif job.get("proc") is not None and job["proc"].poll() == 0 and not path.exists():
                    # (a pack that exists but is not readable yet, a virus scan holding the new file, waits a poll)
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

    def _reap(self, job: dict[str, Any], poll_s: float = 1.0) -> None:
        """Wait for the bake; meanwhile suspend it while the twin service warms a build, resume it after."""
        proc = job["proc"]
        held: dict[int, Any] = {}  # the processes of the tree this pause suspended
        while True:
            try:
                proc.wait(poll_s)
                break
            except subprocess.TimeoutExpired:
                pass
            busy = warming_builds(self.service) if self.service is not None else []
            if busy:
                if not job.get("paused"):
                    job["paused"] = busy[0]
                    self.pauses += 1
                _suspend(proc.pid, True, held)  # every poll: a process that appeared since is suspended too
            elif job.get("paused"):
                job["paused"] = None
                _suspend(proc.pid, False, held)
        _drop_lock(job)

    def warm_after(self, service: Any, build: str, poll_s: float = 2.0, give_up_s: float = 3600.0,
                   quiet_s: float = QUIET_S) -> None:
        """Start the build's background packs once the twin service has warmed the build and no other build has
        warmed for ``quiet_s`` (so the bake does not fight a twin warm-up for the CPU)."""
        self.service = service

        def go() -> None:
            t_end = time.time() + give_up_s
            while time.time() < t_end and service.state(build) in ("warming", "cold"):
                time.sleep(poll_s)
            if service.state(build) != "ready":
                return
            t_quiet = time.time()  # (a service that reports no warm threads has no warm-up to wait for)
            while hasattr(service, "_threads") and time.time() < t_end and time.time() - t_quiet < quiet_s:
                if warming_builds(service):
                    t_quiet = time.time()
                time.sleep(min(poll_s, quiet_s))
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
                    for q in reversed(_tree(p.pid)):  # the launcher's interpreter too, suspended or not
                        try:
                            q.kill()
                        except Exception:  # noqa: BLE001
                            pass
                    try:
                        p.wait(10)
                    except subprocess.TimeoutExpired:
                        p.kill()
                    _drop_lock(job)
            self._jobs.clear()


def _readable(path: Path) -> bool:
    """The pack is on disk and can be opened (just after the child's rename, Windows may hold it a moment: 12-17,
    a PermissionError reading a pack the fake bake had just moved into place)."""
    try:
        with open(path, "rb"):
            return True
    except OSError:
        return False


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
    if info.get("server_pid") and not _pid_alive(int(info["server_pid"])) and _pid_alive(int(pid)):
        _suspend(int(pid), False)  # its server is gone: never leave its bake suspended, let it finish the pack
    return _pid_alive(int(pid))


def _drop_lock(job: dict[str, Any]) -> None:
    if job.get("proc") is None:
        return  # another server's lock: not ours to remove
    info = _read_lock(job["lockfile"])
    if info.get("pid") == job["proc"].pid:
        try:
            job["lockfile"].unlink(missing_ok=True)
        except PermissionError:  # the reaper and a request drop it at the same moment: the other one removes it
            pass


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


def packs_ready(build: str, parts: tuple[str, ...] = BACKGROUND_PARTS) -> bool:
    """True when every pack of ``parts`` for the build's current key is on disk (a pre-warm can skip the bake)."""
    from px2_twin.twin.toy_pack import pack_path

    return all(_readable(pack_path(build, part)[0]) for part in parts)


def bake_missing(build: str, parts: tuple[str, ...] = BACKGROUND_PARTS, poll_s: float = 5.0) -> dict[str, str]:
    """Bake, in this process and in order (``BACKGROUND_PARTS`` lists each part after the ones it reads, DEPS), every
    pack of ``parts`` not on disk yet, for a background pre-warm (audit P-D 12-21: so the first Play test after a merge
    finds them ready). Takes the same lock file as a server's bake, so a server never bakes the same pack at once (it
    reports "another server" baking and serves the file when it lands); a pack a live server is baking is waited for
    instead. Returns {part: "ready" | "baked in N s" | "waited N s" | "failed: ..."}."""
    _register_parts()
    from px2_twin.twin.toy_pack import get_pack, pack_path

    out: dict[str, str] = {}
    for part in parts:
        path, _ = pack_path(build, part)
        if _readable(path):
            out[part] = "ready"
            continue
        lockfile = path.with_name(path.name + ".baking")
        path.parent.mkdir(parents=True, exist_ok=True)
        t0 = time.time()
        while _foreign_alive(lockfile) and not _readable(path):
            time.sleep(poll_s)
        if _readable(path):
            out[part] = f"waited {time.time() - t0:.0f} s"
            continue
        lockfile.unlink(missing_ok=True)  # a crashed bake's lock (or none)
        try:
            fd = os.open(str(lockfile), os.O_CREAT | os.O_EXCL | os.O_WRONLY)
        except FileExistsError:  # a server took it in between: wait for its pack
            while _foreign_alive(lockfile) and not _readable(path):
                time.sleep(poll_s)
            out[part] = "ready" if _readable(path) else "failed: another bake ended without the pack"
            continue
        with os.fdopen(fd, "w", encoding="utf-8", newline="\n") as f:
            json.dump({"pid": os.getpid(), "server_pid": os.getpid(), "t0": t0}, f)
        try:
            get_pack(build, part)
            out[part] = f"baked in {time.time() - t0:.0f} s"
        except Exception as exc:  # noqa: BLE001  (reported; the next part may not need it)
            out[part] = f"failed: {type(exc).__name__}: {exc}"
        finally:
            if _read_lock(lockfile).get("pid") == os.getpid():
                lockfile.unlink(missing_ok=True)
    return out


JOBS_ENV = "PX2_TOY_BAKE_JOBS"  # bake processes of one --all (run2 sets it from suite_toy_jobs); unset or 1: one, in order


def bake_chains(parts: tuple[str, ...] = BACKGROUND_PARTS) -> list[list[str]]:
    """``parts`` as chains that do not read each other's packs (DEPS), each in its baking order: one process a chain."""
    chains: list[list[str]] = []
    for p in parts:
        near = [c for c in chains if any(q in DEPS.get(p, ()) for q in c)]
        chains = [c for c in chains if c not in near] + [[q for c in near for q in c] + [p]]
    return chains


def bake_all(build: str, jobs: int = 1) -> dict[str, str]:
    """bake_missing; with ``jobs`` > 1 each chain in its own process, ``jobs`` at a time. The packs are the same: every
    bake runs in one thread of one process either way, and the build itself is on disk first (one of them loads it)."""
    from concurrent.futures import ThreadPoolExecutor

    from px2_twin.twin.build import run_build

    if jobs <= 1 or packs_ready(build):
        return bake_missing(build)
    run_build(build)  # cold: built once here, not claimed by one child while the others wait

    def chain(parts: list[str]) -> dict[str, str]:
        p = subprocess.run([sys.executable, "-m", "px2_twin.api.toy_bake", "--parts", build, *parts], cwd=str(REPO),
                           stdin=subprocess.DEVNULL, capture_output=True, text=True, encoding="utf-8", errors="replace")
        line = next((ln for ln in p.stdout.splitlines() if ln.startswith("TOYPARTS ")), "")
        if not line:
            return {q: f"failed: exit code {p.returncode}: {(p.stderr or p.stdout)[-300:].strip()}" for q in parts}
        return json.loads(line[len("TOYPARTS "):])

    out: dict[str, str] = {}
    with ThreadPoolExecutor(jobs) as ex:
        for got in ex.map(chain, bake_chains()):
            out.update(got)
    return {p: out[p] for p in BACKGROUND_PARTS}


def _register_parts() -> None:
    import px2_twin.toy.toy_latch  # noqa: F401  (registers part=latch, as the server does)
    import px2_twin.toy.toy_trigger  # noqa: F401  (registers part=trigger)
    import px2_twin.toy.toy_trigger_loads  # noqa: F401  (registers part=trigger_loads)


def main(argv: list[str]) -> int:
    """The child: bake one pack with toy_pack.get_pack (which writes it to the cache atomically).
    ``--all <build> [<build> ...]``: every pack of each build (the pre-warm's entry), one line per build;
    ``--parts <build> <part> ...``: those packs, in order (one chain of a ``--all`` with several processes)."""
    if argv and argv[0] == "--all":
        try:
            jobs = int(os.environ.get(JOBS_ENV) or 1)
        except ValueError:
            jobs = 1
        for build in argv[1:]:
            print(f"TOYPACKS {build} {json.dumps(bake_all(build, jobs))}", flush=True)
        return 0
    if argv and argv[0] == "--parts":
        print(f"TOYPARTS {json.dumps(bake_missing(argv[1], tuple(argv[2:])))}", flush=True)
        return 0
    build, part = argv[0], argv[1]
    _register_parts()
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
