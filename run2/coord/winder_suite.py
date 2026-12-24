"""Run waiting slow test files on Winder, so they do not wait behind the workers on this PC (Gabriel 12-22: "If the
trial works and it could help then implement it").

A file counts as passed only when Winder ran at least one of its tests, none failed and none was skipped (a skip can
mean Winder lacks something this PC has). Everything else stays on the run's own list: this PC alone turns main red.

  here:    run_batch(...) copies this file to Winder and starts it over SSH with one JSON line on its stdin.
  Winder:  `python winder_suite.py remote` checks the commit out in its own clone, runs one pytest process per file
           (a few at a time, BELOW_NORMAL priority) and prints one JSON line per file. It stops, with everything it
           started, when its stdin closes: a dropped connection or a stopped run leaves nothing behind.

Winder's side lives in C:/PX2work/winder_suite (clone, twin cache) and C:/PX2work/winder_py/suite_python (Python with
this PC's test packages; a copy, so the FE solves' Python stays as it is). Setup: winder_suite_setup.ps1 with
winder_suite_requirements.txt. SolidWorks and the FE queue on Winder are not touched.
By hand: python winder_suite.py try <file> [<file> ...]
"""

from __future__ import annotations

import json
import os
import subprocess
import sys
import tempfile
import threading
import time
import xml.etree.ElementTree as ET

ROOT_W = "C:/PX2work/winder_suite"
REPO_W = ROOT_W + "/repo"
REPO_CLEAN = ROOT_W + "/repo_clean"
LOW_MEM_WAIT_S = 600        # nothing running and memory still low after this: the batch ends, its files stay waiting
PY_W = "C:/PX2work/winder_py/suite_python/python.exe"
NOWIN = getattr(subprocess, "CREATE_NO_WINDOW", 0)
BELOW = getattr(subprocess, "BELOW_NORMAL_PRIORITY_CLASS", 0)


# ---------------------------------------------------------------- on Winder
def _emit(**row) -> None:
    print(json.dumps(row), flush=True)


def read_junit(path: str) -> dict:
    """{"run", "failed", "skipped", "bad": [names]} of one pytest junit file."""
    out = {"run": 0, "failed": 0, "skipped": 0, "bad": []}
    for c in ET.parse(path).getroot().iter("testcase"):
        kinds = {k.tag for k in c}
        out["run"] += 1
        if kinds & {"failure", "error"}:
            out["failed"] += 1
            out["bad"].append(f"{c.get('classname')}::{c.get('name')}"[:160])
        elif "skipped" in kinds:
            out["skipped"] += 1
            out["bad"].append(f"skipped {c.get('name')}"[:160])
    return out


def verdict(rc: int, j: dict | None) -> str:
    """pass / none (nothing selected) / fail / skip / error, from pytest's exit code and its junit counts."""
    if rc == 5 and not (j and j["run"]):
        return "none"
    if j is None or rc not in (0, 1):
        return "error"
    if j["failed"] or rc == 1:
        return "fail"
    return "skip" if j["skipped"] else ("pass" if j["run"] else "error")


def check_out(git, sha: str) -> tuple[str, str]:
    """(the folder with commit `sha` checked out, "") or ("", why not). When the clone refuses (a stale lock, a file
    held open), once more in REPO_CLEAN, a second working copy of the same clone. Nothing is deleted."""
    if git(REPO_W, "cat-file", "-e", sha + "^{commit}").returncode:
        git(REPO_W, "fetch", "--quiet", "origin")
    r = git(REPO_W, "checkout", "-q", "-f", "--detach", sha)
    if not r.returncode:
        return REPO_W, ""
    why = r.stderr.strip()[-200:]
    if git(REPO_W, "cat-file", "-e", sha + "^{commit}").returncode:     # the fetch failed: a clean copy lacks it too
        git(REPO_W, "fetch", "--quiet", "origin")
    if os.path.isdir(REPO_CLEAN):
        r = git(REPO_CLEAN, "checkout", "-q", "-f", "--detach", sha)
    else:
        r = git(REPO_W, "worktree", "add", "-q", "-f", "--detach", REPO_CLEAN, sha)
    return (REPO_CLEAN, "") if not r.returncode else ("", f"{why}; in a clean copy: {r.stderr.strip()[-200:]}")


def may_start(live: int, shards: int, free_gb: float, min_free_gb: float) -> bool:
    """One more test file may start: a place is free and so is the memory, for the first file as for the others."""
    return live < shards and free_gb > min_free_gb


def remote() -> int:
    import psutil
    job = json.loads(sys.stdin.readline())
    gone = threading.Event()

    def watch_stdin() -> None:
        while sys.stdin.read(1):
            pass
        gone.set()
    threading.Thread(target=watch_stdin, daemon=True).start()
    os.makedirs(ROOT_W + "/tmp", exist_ok=True)
    import msvcrt
    lock = open(ROOT_W + "/tmp/batch.lock", "a+")       # held until this process ends: one batch at a time in the clone
    try:
        lock.seek(0)
        msvcrt.locking(lock.fileno(), msvcrt.LK_NBLCK, 1)
    except OSError:
        _emit(error="another batch is running on Winder")
        return 3
    sha = job["sha"]

    def git(where: str, *a: str) -> subprocess.CompletedProcess:
        return subprocess.run(["git", "-C", where, *a], capture_output=True, text=True, creationflags=NOWIN, timeout=600)
    repo, why = check_out(git, sha)
    if not repo:
        _emit(error=f"cannot check out {sha[:10]}: {why}")
        return 2
    extra = ROOT_W + "/tmp/slow_extra.txt"
    with open(extra, "w", encoding="utf-8", newline="\n") as f:
        f.write(job.get("slow_extra") or "")
    # The page is drawn by the processor on Winder: its graphics driver took Windows down during browser tests (stops of
    # 12-23 06:48 and 12-24 19:15, the last with a driver error logged just before; its driver is the newest there is).
    env = dict(os.environ, PX2_WEBGL="swiftshader", PX2_SLOW_EXTRA=extra, PX2_TWIN_CACHE_DIR=ROOT_W + "/twin_cache", PYTHONUTF8="1",
               OMP_NUM_THREADS="4", MKL_NUM_THREADS="4", PATH=os.path.dirname(PY_W) + os.pathsep + os.environ["PATH"])
    todo, live, n = list(job["files"]), {}, 0
    shards, min_free, busy_at = int(job.get("shards") or 3), float(job.get("min_free_gb") or 4), time.time()

    def kill(p: subprocess.Popen) -> None:
        try:
            tree = psutil.Process(p.pid)
            for q in tree.children(recursive=True) + [tree]:
                try:
                    q.kill()
                except psutil.Error:
                    pass
        except psutil.Error:
            pass
    try:
        while (todo or live) and not gone.is_set():
            free = psutil.virtual_memory().available / 2 ** 30
            if live:
                busy_at = time.time()
            elif todo and free <= min_free and time.time() - busy_at > LOW_MEM_WAIT_S:
                _emit(error=f"Winder's memory is low ({free:.1f} GB free, {min_free:.0f} needed): {len(todo)} file(s) not started")
                return 4
            if todo and may_start(len(live), shards, free, min_free):
                f, n = todo.pop(0), n + 1
                x, log = f"{ROOT_W}/tmp/r{n}.xml", open(f"{ROOT_W}/tmp/r{n}.log", "w", encoding="utf-8")
                if os.path.exists(x):
                    os.remove(x)
                mk = ["-m", job["marker"]] if job.get("marker") else []
                live[f] = (subprocess.Popen([PY_W, "-m", "pytest", "-q", "-p", "no:cacheprovider", *mk,
                                             f"--junitxml={x}", f], cwd=repo, env=env, stdout=log,
                                            stderr=subprocess.STDOUT, stdin=subprocess.DEVNULL,
                                            creationflags=NOWIN | BELOW), time.time(), x, log)
                time.sleep(1)
                continue
            for f, (p, t0, x, log) in list(live.items()):
                limit = float((job.get("limits") or {}).get(f) or 1800)
                if p.poll() is None and time.time() - t0 < limit:
                    continue
                late = p.poll() is None
                if late:
                    kill(p)
                log.close()
                live.pop(f)
                try:
                    j = read_junit(x)
                except (OSError, ET.ParseError):
                    j = None
                v = "timeout" if late else verdict(p.returncode, j)
                tail = ""
                if v in ("fail", "error"):
                    with open(log.name, encoding="utf-8", errors="replace") as fh:
                        tail = "\n".join(ln.rstrip()[:200] for ln in fh if ln.startswith(("E  ", "FAILED", "ERROR")))[-900:]
                _emit(file=f, v=v, s=round(time.time() - t0, 1), n=(j or {}).get("run", 0), bad=(j or {}).get("bad", [])[:6], tail=tail)
            time.sleep(0.5)
    finally:
        for p, *_ in live.values():
            kill(p)
    _emit(done=not gone.is_set())
    return 0


# ---------------------------------------------------------------- on the run PC
def run_batch(cfg: str, sha: str, files: list[str], marker: str, slow_extra: str = "", limits: dict | None = None,
              shards: int = 3, stop=lambda: False, on_row=None) -> tuple[list[dict], str]:
    """Run `files` on Winder at commit `sha` (pushed: Winder fetches it from origin). Returns (the rows it printed,
    an error text or ""). `stop()` is asked twice a second: true closes the connection and Winder stops its tests."""
    base = ["-F", cfg, "-o", "ConnectTimeout=15", "-o", "BatchMode=yes", "-o", "ServerAliveInterval=20", "-o", "ServerAliveCountMax=4"]
    try:
        c = subprocess.run(["scp", "-q", *base, os.path.abspath(__file__), f"winder:{ROOT_W}/winder_suite.py"],
                           capture_output=True, text=True, timeout=60, creationflags=NOWIN)
    except (OSError, subprocess.TimeoutExpired) as e:
        return [], f"Winder does not answer ({type(e).__name__})"
    if c.returncode:
        return [], "Winder does not answer: " + c.stderr.strip()[-160:]
    err = tempfile.TemporaryFile("w+", encoding="utf-8", errors="replace")
    p = subprocess.Popen(["ssh", *base, "winder", PY_W, "-u", ROOT_W + "/winder_suite.py", "remote"], stdin=subprocess.PIPE,
                         stdout=subprocess.PIPE, stderr=err, text=True, encoding="utf-8", errors="replace", creationflags=NOWIN)
    rows: list[dict] = []

    def read() -> None:
        for ln in p.stdout:
            try:
                row = json.loads(ln)
            except ValueError:
                continue
            rows.append(row)
            if on_row and row.get("file"):
                on_row(row)
    th = threading.Thread(target=read, daemon=True)
    th.start()
    stopped = False
    try:
        p.stdin.write(json.dumps({"sha": sha, "files": files, "marker": marker, "slow_extra": slow_extra,
                                  "limits": limits or {}, "shards": shards}) + "\n")
        p.stdin.flush()
        while p.poll() is None:
            if stop():
                stopped = True
                break
            time.sleep(0.5)
    except OSError:
        pass
    finally:
        try:
            p.stdin.close()
        except OSError:
            pass
        try:
            p.wait(30)
        except subprocess.TimeoutExpired:
            p.kill()
        th.join(5)
    out = [r for r in rows if r.get("file")]
    bad = next((r["error"] for r in rows if r.get("error")), "")
    if bad or stopped or any(r.get("done") for r in rows):
        return out, bad or ("stopped" if stopped else "")
    err.seek(0)
    return out, "the connection ended early: " + err.read().strip()[-160:]


def main(argv: list[str]) -> int:
    if argv[:1] == ["remote"]:
        return remote()
    if argv[:1] == ["try"] and argv[1:]:
        here = os.path.dirname(os.path.abspath(__file__))
        repo = os.path.dirname(os.path.dirname(here))
        sha = subprocess.run(["git", "-C", repo, "rev-parse", "origin/main"], capture_output=True, text=True).stdout.strip()
        cfg = "C:/PX2work/run2_state/winder/ssh_config"
        rows, e = run_batch(cfg, sha, argv[1:], "not nightly", on_row=lambda r: print(json.dumps(r), flush=True))
        print(f"{sum(r['v'] == 'pass' for r in rows)} of {len(argv) - 1} passed on Winder at {sha[:10]}. {e}")
        return 0 if not e else 1
    print(__doc__)
    return 2


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
