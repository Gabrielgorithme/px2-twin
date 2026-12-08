"""Desktop Winder solver queue runner for sandboxed Gemini workers (coordinator tool, 2026-12-06).

Polls C:\\PX2work\\fe_cache\\_winder_queue for ping/solve requests from tools/fe/ccx.py, runs CalculiX jobs
on Winder via ccx._run_winder_direct() outside the worker sandbox, and writes responses atomically.
Never deletes anything except individual C:\\PX2work\\fe_jobs\\<job> folders via ccx.remote_rmdir().
"""

from __future__ import annotations

import json
import os
import re
import subprocess
import sys
import threading
import time
from pathlib import Path

os.environ["PX2_WINDER_DIRECT"] = "1"

REPO = Path(r"C:\PX2work\main")
if str(REPO) not in sys.path:
    sys.path.insert(0, str(REPO))

import psutil  # noqa: E402
from tools.fe import ccx  # noqa: E402
from tools.fe.case import FEError, settings  # noqa: E402

_ORIG_SSH = ccx._ssh


def _robust_ssh(args: list[str], timeout: float):
    # Prevent Windows OpenSSH pipe/EOF hangs on bare `tar -czf` by wrapping in NonInteractive EncodedCommand PowerShell
    # with stdin closed and capping pack timeout at 120s so transient EOF stalls recover in <= 2 min.
    if len(args) == 1 and args[0].startswith("tar "):
        return _ORIG_SSH_WITH_DEVNULL(ccx._ps(args[0]), min(timeout, 120.0))
    return _ORIG_SSH_WITH_DEVNULL(args, timeout)


def _ORIG_SSH_WITH_DEVNULL(args: list[str], timeout: float):
    s = settings()
    cmd = ["ssh", "-F", s["ssh_config"], "-o", "BatchMode=yes", "-o", "ConnectTimeout=10", s["ssh_host"], *args]
    try:
        r = subprocess.run(cmd, stdin=subprocess.DEVNULL, capture_output=True, text=True, timeout=timeout)
    except subprocess.TimeoutExpired:
        raise FEError("Winder did not answer in time (ssh timed out): check it is on, or pass where='local'") from None
    if r.returncode == 255:
        raise FEError("Winder unreachable (ssh failed): check it is switched on and on the network, or pass where='local'")
    return r


ccx._ssh = _robust_ssh

LOG_PATH = Path(r"C:\PX2work\run2_state\winder_runner.log")

# ---- Winder away (coordinator 12-08: Gabriel takes Winder with him at 07:30 on 12-09) ----------------------------
# _winder_queue/winder_away.json = {"from": "<iso local time>", "kill_at": "<iso>", "note": "..."}.
# From "from": every new solve runs on this PC (same CalculiX, ccx_local), pings skip ssh and answer that solves are
# served. At "kill_at": a Winder solve still running is stopped there (taskkill of ccx_dynamic.exe only, no delete)
# and re-run here. Remove the file (or move it to _archive) when Winder is back: the runner uses Winder again.
AWAY_NAME = "winder_away.json"


def away_state(qdir: Path, now: float | None = None) -> dict:
    """{"away": bool, "kill": bool, "note": str} from winder_away.json; a bad or missing file means Winder is used."""
    p = qdir / AWAY_NAME
    out = {"away": False, "kill": False, "note": ""}
    if not p.exists():
        return out
    try:
        d = json.loads(p.read_text(encoding="utf-8"))
        from datetime import datetime
        t = time.time() if now is None else now
        t_from = datetime.fromisoformat(d["from"]).timestamp()
        t_kill = datetime.fromisoformat(d.get("kill_at", d["from"])).timestamp()
        out.update(away=t >= t_from, kill=t >= t_kill, note=str(d.get("note", "")))
    except (ValueError, KeyError, OSError, TypeError):
        pass
    return out


def run_here(inp: Path, timeout_s: float) -> str:
    s = settings()
    return ccx._run_local(s["ccx_local"], inp.parent, inp.stem, s["threads_local"], timeout_s)


def kill_winder_ccx() -> str:
    """Stop CalculiX on Winder (a process kill, nothing deleted)."""
    try:
        r = _ORIG_SSH_WITH_DEVNULL(["taskkill", "/IM", "ccx_dynamic.exe", "/F"], 40)
        return (r.stdout or r.stderr or "").strip()[:160]
    except FEError as exc:
        return f"kill failed: {exc}"
REQ_ID_RE = re.compile(r"^[A-Za-z0-9_\-]{1,64}$")
STEM_RE = re.compile(r"^[A-Za-z0-9_\-]{1,80}$")


def log_line(msg: str) -> None:
    line = f"[{time.strftime('%Y-%m-%dT%H:%M:%S%z')}] {msg}"
    print(line, flush=True)
    try:
        with open(LOG_PATH, "a", encoding="utf-8", newline="\n") as f:
            f.write(line + "\n")
    except OSError:
        pass


def atomic_write_json(path: Path, data: dict) -> None:
    tmp = path.with_name(path.name + ".tmp")
    tmp.write_text(json.dumps(data), encoding="utf-8", newline="\n")
    os.replace(tmp, path)


def validate_solve_request(inp_raw: str, cache_root: Path) -> Path:
    inp = Path(inp_raw).resolve()
    if not inp.is_relative_to(cache_root):
        raise ValueError(f"refused: inp_path {inp} is outside cache {cache_root}")
    if inp.suffix.lower() != ".inp":
        raise ValueError(f"refused: inp_path {inp} does not end with .inp")
    if not inp.is_file():
        raise ValueError(f"refused: inp_path {inp} does not exist")
    if not STEM_RE.fullmatch(inp.stem):
        raise ValueError(f"refused: invalid inp stem {inp.stem!r}")
    return inp


def main() -> int:
    cache_root = Path(settings()["cache"]).resolve()
    qdir = cache_root / "_winder_queue"
    qdir.mkdir(parents=True, exist_ok=True)
    alive_path = qdir / "runner_alive.json"

    if alive_path.exists():
        try:
            old = json.loads(alive_path.read_text(encoding="utf-8"))
            pid = int(old.get("pid", -1))
            if (time.time() - float(old.get("t", 0))) < 20.0 and pid != os.getpid() and psutil.pid_exists(pid):
                print(f"winder_runner already running (pid {pid})", flush=True)
                return 0
        except (ValueError, OSError):
            pass

    stop_ev = threading.Event()
    winder_state = {"ok": True}

    solving = {"winder": False, "killed": False}

    def away_watch() -> None:
        while not stop_ev.is_set():
            st = away_state(qdir)
            if st["kill"] and solving["winder"] and not solving["killed"]:
                solving["killed"] = True
                log_line(f"Winder away: stopping the Winder solve still running ({kill_winder_ccx()})")
            stop_ev.wait(5.0)

    threading.Thread(target=away_watch, name="winder-away", daemon=True).start()

    def ping_loop() -> None:
        while not stop_ev.is_set():
            if away_state(qdir)["away"]:
                winder_state["ok"] = False
                stop_ev.wait(30.0)
                continue
            try:
                winder_state["ok"] = bool(ccx.winder_ok())
            except Exception:
                winder_state["ok"] = False
            stop_ev.wait(30.0)

    def heartbeat_loop() -> None:
        while not stop_ev.is_set():
            try:
                atomic_write_json(
                    alive_path,
                    {
                        "pid": os.getpid(),
                        "t": time.time(),
                        "winder_ok": winder_state["ok"],
                        "winder_away": away_state(qdir)["away"],
                        "updated": time.strftime("%Y-%m-%dT%H:%M:%S%z"),
                    },
                )
            except OSError:
                pass
            stop_ev.wait(4.0)

    threading.Thread(target=ping_loop, name="winder-ping", daemon=True).start()
    hb = threading.Thread(target=heartbeat_loop, name="winder-heartbeat", daemon=True)
    hb.start()
    log_line(f"winder_runner started (pid={os.getpid()}, qdir={qdir}, cache={cache_root})")

    try:
        while not stop_ev.is_set():
            reqs = sorted(qdir.glob("req_*.json"))
            for rp in reqs:
                req_id = rp.stem[4:]
                if not REQ_ID_RE.fullmatch(req_id):
                    log_line(f"ignoring invalid req file name: {rp.name}")
                    try:
                        rp.unlink(missing_ok=True)
                    except OSError:
                        pass
                    continue
                resp_path = qdir / f"resp_{req_id}.json"
                try:
                    req = json.loads(rp.read_text(encoding="utf-8"))
                    op = req.get("op")
                    if op == "ping":
                        if away_state(qdir)["away"]:
                            # solves are still served (on this PC), so callers keep using the runner
                            resp = {"ok": True, "winder_ok": True, "served_on": "msi (Winder away)"}
                        else:
                            ok_val = bool(ccx.winder_ok())
                            winder_state["ok"] = ok_val
                            resp = {"ok": True, "winder_ok": ok_val}
                    elif op == "solve":
                        inp = validate_solve_request(str(req.get("inp_path") or ""), cache_root)
                        t_raw = float(req.get("timeout_s", 3600.0))
                        timeout_s = max(10.0, min(7200.0, t_raw))
                        t0 = time.time()
                        if away_state(qdir)["away"]:
                            log_line(f"solve start {req_id} on msi (Winder away): {inp} (timeout={timeout_s:.0f}s)")
                            out = run_here(inp, timeout_s)
                        else:
                            log_line(f"solve start {req_id}: {inp} (timeout={timeout_s:.0f}s)")
                            out = None
                            solving.update(winder=True, killed=False)
                            try:
                                for att in (1, 2):
                                    try:
                                        out, _ = ccx._run_winder_direct(inp, timeout_s)
                                        break
                                    except FEError as exc:
                                        if solving["killed"]:
                                            break
                                        msg = str(exc).lower()
                                        if att == 1 and ("timed out" in msg or "unreachable" in msg):
                                            log_line(f"solve retry {req_id} after transient ssh/scp error: {exc}")
                                            time.sleep(3.0)
                                            continue
                                        raise
                            finally:
                                solving["winder"] = False
                            if solving["killed"]:
                                log_line(f"solve {req_id} stopped on Winder (away): re-running it on msi")
                                t0 = time.time()
                                out = run_here(inp, timeout_s)
                        log_line(f"solve done  {req_id}: {inp.name} in {time.time() - t0:.1f}s -> {out}")
                        resp = {"ok": True, "out": out}
                    else:
                        resp = {"ok": False, "error": f"refused: unknown op {op!r}"}
                except (FEError, Exception) as exc:
                    log_line(f"req failed  {req_id}: {exc}")
                    resp = {"ok": False, "error": str(exc)}
                try:
                    atomic_write_json(resp_path, resp)
                except OSError as exc:
                    log_line(f"failed writing {resp_path.name}: {exc}")
                try:
                    rp.unlink(missing_ok=True)
                except OSError:
                    pass
            time.sleep(0.4)
    except KeyboardInterrupt:
        log_line("winder_runner stopped (KeyboardInterrupt)")
    finally:
        stop_ev.set()
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
