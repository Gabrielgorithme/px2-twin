"""PX2 DigitalTwin file-based command runner.

Lets an agent that can only read/write files under C:\\Users\\gabri\\OneDrive\\PX2
run a small allowlist of Python commands on this PC.

    queue : DigitalTwin\\scratch\\runner\\queue\\<id>.json  {"argv": [...], "timeout_s": N}
    result: DigitalTwin\\scratch\\runner\\out\\<id>.json    (status "running", then "done")
    done  : DigitalTwin\\scratch\\runner\\queue\\done\\<id>.json
    alive : DigitalTwin\\scratch\\runner\\heartbeat.json   (rewritten every 5 s)
    stop  : create DigitalTwin\\scratch\\runner\\STOP

See tools\\runner\\README.md. Start it with start_runner.bat (double-click).
Standard library only. No shell: every command is run as an argv list.
"""

from __future__ import annotations

import datetime as _dt
import json
import msvcrt  # Windows only: single-instance lock released by the OS when the process dies
import os
import re
import subprocess
import sys
import threading
import time
from pathlib import Path

VENV_PYTHON = Path(os.environ.get("PX2_RUNNER_PYTHON", r"C:\Users\gabri\.venvs\px2-twin\Scripts\python.exe"))
ROOT = Path(__file__).resolve().parents[2]          # ...\DigitalTwin
BASE = ROOT / "scratch" / "runner"
QUEUE, DONE, OUT = BASE / "queue", BASE / "queue" / "done", BASE / "out"
HEARTBEAT, STOP, LOCK, LOG = BASE / "heartbeat.json", BASE / "STOP", BASE / "runner.lock", BASE / "runner.log"

POLL_S = 1.0
HEARTBEAT_S = 5.0
DEFAULT_TIMEOUT_S = 900
MAX_TIMEOUT_S = 4 * 3600
MAX_STREAM_CHARS = 1_000_000          # per stream; the tail is kept if longer
JOB_ID_RE = re.compile(r"^[A-Za-z0-9][A-Za-z0-9_.-]{0,79}$")
MODULE_RE = re.compile(r"^(tools\.[A-Za-z_][A-Za-z0-9_]*|px2_twin\.cli)$")
SCRIPT_DIRS = (ROOT / "scratch", ROOT / "docs")
PYTEST_BLOCKED = ("--basetemp",)      # pytest empties --basetemp: never let a job point it at real files

_state = {"job": None, "jobs_done": 0, "started": None}
_state_lock = threading.Lock()


def now_iso() -> str:
    return _dt.datetime.now().astimezone().isoformat(timespec="milliseconds")


def log(msg: str) -> None:
    line = f"{now_iso()}  {msg}"
    print(line, flush=True)
    try:
        with LOG.open("a", encoding="utf-8") as f:
            f.write(line + "\n")
    except OSError:
        pass


def write_json_atomic(path: Path, data: dict) -> None:
    tmp = path.with_name(path.name + ".tmp")
    tmp.write_text(json.dumps(data, indent=2, ensure_ascii=False), encoding="utf-8")
    for _ in range(20):                  # OneDrive / antivirus can hold the target briefly
        try:
            os.replace(tmp, path)
            return
        except PermissionError:
            time.sleep(0.1)
    os.replace(tmp, path)


# ---------------------------------------------------------------- allowlist

def _inside(p: Path, parent: Path) -> bool:
    try:
        p.relative_to(parent)
        return True
    except ValueError:
        return False


def validate(argv) -> list[str]:
    """Return the real argv to execute, or raise ValueError with the reason."""
    if not isinstance(argv, list) or not argv or not all(isinstance(a, str) for a in argv):
        raise ValueError("argv must be a non-empty list of strings")
    if any("\x00" in a for a in argv):
        raise ValueError("NUL byte in argv")
    if argv[0] != "python":
        raise ValueError("argv[0] must be 'python'")
    if len(argv) < 2:
        raise ValueError("nothing to run")
    rest = argv[1:]
    if rest[0] == "-m":
        if len(rest) < 2:
            raise ValueError("-m needs a module")
        mod, args = rest[1], rest[2:]
        if mod == "pytest":
            for a in args:
                if any(a == b or a.startswith(b + "=") for b in PYTEST_BLOCKED):
                    raise ValueError(f"pytest option not allowed: {a}")
        elif not MODULE_RE.match(mod):
            raise ValueError(f"module not allowed: {mod} (allowed: pytest, tools.<name>, px2_twin.cli)")
        elif mod == "tools.runner":
            raise ValueError("the runner cannot run itself")
        return [str(VENV_PYTHON), "-m", mod, *args]
    script = rest[0]
    if script.startswith("-"):
        raise ValueError(f"python option not allowed: {script}")
    if not script.lower().endswith(".py"):
        raise ValueError("a script must be a .py file")
    p = Path(script)
    p = (p if p.is_absolute() else ROOT / p).resolve()
    if not any(_inside(p, d.resolve()) for d in SCRIPT_DIRS):
        raise ValueError("scripts must be under DigitalTwin\\scratch\\ or DigitalTwin\\docs\\")
    if not p.is_file():
        raise ValueError(f"script not found: {p}")
    return [str(VENV_PYTHON), str(p), *rest[1:]]


# ---------------------------------------------------------------- execution

def _tail(s: str) -> str:
    return s if len(s) <= MAX_STREAM_CHARS else "[...truncated...]\n" + s[-MAX_STREAM_CHARS:]


def _kill_tree(proc: subprocess.Popen) -> None:
    subprocess.run(["taskkill", "/T", "/F", "/PID", str(proc.pid)],
                   stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    try:
        proc.kill()
    except OSError:
        pass


def run_job(job_id: str, path: Path) -> None:
    result = {"id": job_id, "status": "done", "argv": None, "exec_argv": None, "cwd": str(ROOT),
              "timeout_s": None, "exit_code": None, "timed_out": False, "error": None,
              "stdout": "", "stderr": "", "start": now_iso(), "end": None, "duration_s": 0.0}
    t0 = time.monotonic()
    try:
        job = json.loads(path.read_text(encoding="utf-8-sig"))
        if not isinstance(job, dict):
            raise ValueError("job must be a JSON object")
        result["argv"] = job.get("argv")
        timeout = job.get("timeout_s", DEFAULT_TIMEOUT_S)
        if not isinstance(timeout, (int, float)) or isinstance(timeout, bool) or not 0 < timeout <= MAX_TIMEOUT_S:
            raise ValueError(f"timeout_s must be a number in (0, {MAX_TIMEOUT_S}]")
        result["timeout_s"] = timeout
        exec_argv = validate(job.get("argv"))
        result["exec_argv"] = exec_argv
    except (ValueError, json.JSONDecodeError, OSError) as e:
        result["error"] = f"rejected: {e}"
        log(f"[{job_id}] REJECTED {e}")
    else:
        write_json_atomic(OUT / f"{job_id}.json", {**result, "status": "running"})
        log(f"[{job_id}] RUN {job['argv']} (timeout {timeout} s)")
        env = dict(os.environ, PYTHONIOENCODING="utf-8", PYTHONUTF8="1")
        try:
            proc = subprocess.Popen(exec_argv, cwd=ROOT, env=env, stdin=subprocess.DEVNULL,
                                    stdout=subprocess.PIPE, stderr=subprocess.PIPE,
                                    creationflags=subprocess.CREATE_NEW_PROCESS_GROUP)
            try:
                out, err = proc.communicate(timeout=timeout)
            except subprocess.TimeoutExpired:
                _kill_tree(proc)
                out, err = proc.communicate()
                result["timed_out"] = True
                result["error"] = f"killed after {timeout} s timeout"
            result["exit_code"] = proc.returncode
            result["stdout"] = _tail(out.decode("utf-8", "replace"))
            result["stderr"] = _tail(err.decode("utf-8", "replace"))
        except OSError as e:
            result["error"] = f"could not start: {e}"
        log(f"[{job_id}] END exit={result['exit_code']} timed_out={result['timed_out']} "
            f"in {time.monotonic() - t0:.1f} s")
    result["end"] = now_iso()
    result["duration_s"] = round(time.monotonic() - t0, 3)
    write_json_atomic(OUT / f"{job_id}.json", result)
    dest = DONE / path.name
    if dest.exists():
        dest = DONE / f"{path.stem}__{int(time.time())}.json"
    os.replace(path, dest)


def next_job() -> tuple[str, Path] | None:
    """Oldest *.json in the queue. Files that don't parse yet are retried for 15 s (partial write)."""
    for p in sorted(QUEUE.glob("*.json"), key=lambda q: q.stat().st_mtime):
        job_id = p.stem
        if not JOB_ID_RE.match(job_id):
            log(f"ignoring badly named job file {p.name} (allowed: letters, digits, _ . -)")
            os.replace(p, DONE / (re.sub(r"[^A-Za-z0-9_.-]", "_", p.name)))
            continue
        try:
            json.loads(p.read_text(encoding="utf-8-sig"))
        except (json.JSONDecodeError, OSError):
            if time.time() - p.stat().st_mtime < 15:
                continue                      # still being written; reject later in run_job
        return job_id, p
    return None


# ---------------------------------------------------------------- lifecycle

def heartbeat_loop(stop_evt: threading.Event) -> None:
    while not stop_evt.is_set():
        with _state_lock:
            hb = {"alive": True, "pid": os.getpid(), "time": now_iso(), "epoch": time.time(),
                  "started": _state["started"], "current_job": _state["job"],
                  "jobs_done": _state["jobs_done"], "python": str(VENV_PYTHON)}
        try:
            write_json_atomic(HEARTBEAT, hb)
        except OSError as e:
            log(f"heartbeat write failed: {e}")
        stop_evt.wait(HEARTBEAT_S)


def main() -> int:
    for d in (QUEUE, DONE, OUT):
        d.mkdir(parents=True, exist_ok=True)
    lock_f = open(LOCK, "a+")
    try:
        msvcrt.locking(lock_f.fileno(), msvcrt.LK_NBLCK, 1)
    except OSError:
        print("Another runner is already running (runner.lock is held). Exiting.")
        return 1
    if not VENV_PYTHON.is_file():
        print(f"venv python not found: {VENV_PYTHON}")
        return 1
    if STOP.exists():
        STOP.unlink()                         # a stale STOP from last time must not kill this start
    _state["started"] = now_iso()
    log(f"runner started, pid {os.getpid()}, root {ROOT}")
    stop_evt = threading.Event()
    threading.Thread(target=heartbeat_loop, args=(stop_evt,), daemon=True).start()
    try:
        while not STOP.exists():
            nj = next_job()
            if nj is None:
                time.sleep(POLL_S)
                continue
            with _state_lock:
                _state["job"] = nj[0]
            try:
                run_job(*nj)
            except Exception as e:            # never let one bad job kill the runner
                log(f"[{nj[0]}] runner error: {e!r}")
                try:
                    os.replace(nj[1], DONE / nj[1].name)
                except OSError:
                    pass
            with _state_lock:
                _state["job"] = None
                _state["jobs_done"] += 1
    except KeyboardInterrupt:
        log("Ctrl+C")
    finally:
        stop_evt.set()
        try:
            STOP.unlink()
        except OSError:
            pass
        write_json_atomic(HEARTBEAT, {"alive": False, "pid": os.getpid(), "time": now_iso(),
                                      "epoch": time.time(), "jobs_done": _state["jobs_done"]})
        log("runner stopped")
    return 0


if __name__ == "__main__":
    sys.exit(main())
