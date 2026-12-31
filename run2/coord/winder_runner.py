"""Desktop Winder solver queue runner (coordinator tool, 2026-12-06; two lanes and pyjob 2026-12-21).

Polls C:\\PX2work\\fe_cache\\_winder_queue for ping/solve/pyjob requests from tools/fe (ccx.py, pyjob.py), runs
them on Winder outside the worker sandbox, and writes responses atomically. Never deletes anything except
individual C:\\PX2work\\fe_jobs\\<job> folders via ccx.remote_rmdir() and its own staging folders
fe_cache\\_pyjobs\\<request id> (tools.fe.pyjob._remove_stage).

Two lanes (audit 12-21, a09 F3: Winder was busy 15 % of the time, yet short solves waited 33 h behind long ones):
  * the long lane runs any job; the short lane runs only jobs expected to take <= SHORT_S and peak <= SHORT_PEAK_GB;
  * a short job may also take an idle long lane when no long job is waiting ahead of it;
  * a long job takes the short lane only as a filler (12-29): the lane is idle, a job runs in the long lane and no short
    job waits. Then the first waiting solve of up to 40k nodes goes there at once, up to 90k after 5 idle minutes;
  * order: priority, higher first (12-29: "priority" in the request, or priority.json in the queue folder, see
    read_priority), then age;
  * a wrong short estimate (12-29): a job declared short whose last run took over 10 min counts as long, and while a job
    holds the short lane for over 10 min the waiting short jobs go before the long ones of the same priority. A long job
    that waits only for memory keeps its turn: no long job behind it overtakes it;
  * two jobs run at once only if their expected peaks add up to <= RAM_BUDGET_GB (Winder's RAM minus room for
    the owner's desktop);
  * threads: a job alone on Winder gets threads_winder (6); the short lane gets 2 and a long job started next to a
    running short job gets 4 (6 physical cores);
  * expected time and peak: declared by the request (expect_s, peak_gb), else the last run of the same job name
    (98 % right on 492 repeats in the 12-06..12-21 log), else the .inp size with the client's "nonlinear" hint
    (unknown counts as nonlinear, i.e. long);
  * Winder away: every solve runs on this PC, strictly in order (priority, then age); pyjobs answer fallback_local and
    the client runs them in its own worktree. A second solve starts beside the first only if room_beside says so
    (SOLVE-ROOM, 12-31), else it waits: a 16 GB PC keeps one at a time.
The solve PC ("Winder" in this file) is the one in run2_state/solve_host.json, else Winder (tools/fe/case.py,
solve_host): read once at the start, a change counts from the next start; an unusable file ends the runner.
Winder: i7-8750H, 6 cores / 12 threads, 15.9 GB RAM (read back over SSH 12-21; PX2_WINDER_RAM_GB or the settings file overrides).
"""

from __future__ import annotations

import contextlib
import json
import os
import re
import subprocess
import sys
import threading
import time
from pathlib import Path

os.environ["PX2_WINDER_DIRECT"] = "1"

REPO = Path(__file__).resolve().parents[2]   # the checkout this file is in (keep_runner.ps1 starts main's)
if str(REPO) not in sys.path:
    sys.path.insert(0, str(REPO))

import psutil  # noqa: E402
from tools.fe import ccx, memgate, pyjob  # noqa: E402
from tools.fe.case import FEError, settings, solve_host, solve_host_line, solve_pc_label, this_pc, this_pc_threads  # noqa: E402


_NOWIN = getattr(subprocess, "CREATE_NO_WINDOW", 0)


def _run(*a, **k):
    """subprocess.run with no console window: a detached tool has no console, so each child (PowerShell,
    taskkill) would otherwise flash one on Gabriel's screen (12-21)."""
    k.setdefault("creationflags", _NOWIN)
    return subprocess.run(*a, **k)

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
        r = _run(cmd, stdin=subprocess.DEVNULL, capture_output=True, text=True, timeout=timeout)
    except subprocess.TimeoutExpired:
        raise FEError(f"{solve_pc_label(s['ssh_host'])} did not answer in time (ssh timed out): check it is on, or pass where='local'") from None
    if r.returncode == 255:
        raise FEError(f"{solve_pc_label(s['ssh_host'])} unreachable (ssh failed): check it is switched on and on the network, or pass where='local'")
    return r


ccx._ssh = _robust_ssh

# PX2_WINDER_RUNNER_LOG: a test runner (its own PX2_FE_CACHE queue) keeps its lines out of the run's log
LOG_PATH = Path(os.environ.get("PX2_WINDER_RUNNER_LOG", r"C:\PX2work\run2_state\winder_runner.log"))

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


# ---- lanes ---------------------------------------------------------------------------------------------------------
try:
    SOLVE_HOST = solve_host()
except FEError as exc:       # never on to Winder by itself; the keeper logs the exit too and tries again
    log_line(f"winder_runner not started: {exc}")
    raise
WINDER_RAM_GB = SOLVE_HOST["ram_gb"]
RAM_BUDGET_GB = WINDER_RAM_GB - 3.5          # Winder is also the owner's desktop
SHORT_S = 300.0
SHORT_PEAK_GB = 6.0
SHORT_THREADS = 2
OVERRUN_S = 2 * SHORT_S                      # a "short" job that took longer than this was clearly wrongly estimated
FILL_NODES = 40_000                          # a waiting long solve up to this size takes the idle short lane at once,
FILL_NODES_LATER = 90_000                    # up to this size after FILL_IDLE_S
FILL_IDLE_S = 300.0
CAREFUL = {"inp size, linear": 1.8, "inp size, nonlinear": 2.7, "last run": 1.7, "declared": 1.6}   # careful_peak
PRIORITY_NAME = "priority.json"
LANES = ("long", "short")
DONE_RE = re.compile(r"solve done  \S+: ([A-Za-z0-9_\-]+)\.inp in [\d.]+s -> CCX_DONE 0 (\d+) (\d+)")


def load_history(log_path: Path) -> dict:
    """{job name: {"secs", "peak_gb"}} from the last successful Winder solve of each name in the runner log."""
    hist: dict = {}
    try:
        with open(log_path, encoding="utf-8", errors="replace") as f:
            for ln in f:
                if "on msi" in ln:
                    continue
                m = DONE_RE.search(ln)
                if m:
                    hist[m.group(1)] = {"secs": int(m.group(3)) / 1000.0, "peak_gb": int(m.group(2)) / 2**30}
    except OSError:
        pass
    return hist


def predict(req: dict, name: str, size_bytes: int, history: dict) -> tuple[float, float, str]:
    """(expected seconds, expected peak GB, how it was guessed) for a solve or pyjob request."""
    h = history.get(name)
    if req.get("expect_s") and req.get("peak_gb"):
        exp_s, pk = float(req["expect_s"]), float(req["peak_gb"])
        if h and exp_s <= SHORT_S and h["secs"] > OVERRUN_S:
            return float(h["secs"]), max(pk, float(h["peak_gb"])), f"last run, declared {exp_s:.0f} s"
        return exp_s, pk, "declared"
    if h:
        return float(h["secs"]), float(h["peak_gb"]), "last run"
    if req.get("op") == "pyjob":
        return float(req.get("expect_s") or 3600.0), float(req.get("peak_gb") or 8.0), "declared peak, time unknown"
    # medians of 802 Winder solves (12-06..12-21): linear 2.25 GB and nonlinear 3.0 GB of peak per 100 k nodes
    mb = size_bytes / 1e6
    nn = req.get("n_nodes")
    if req.get("nonlinear", True):
        pk = 3.1 * nn / 1e5 if nn else 0.5 + 0.5 * mb
        return 120.0 + 100.0 * mb, pk, "inp size, nonlinear"
    pk = 2.3 * nn / 1e5 if nn else 0.3 + 0.3 * mb
    return 10.0 + 8.0 * mb, pk, "inp size, linear"


def is_short(expect_s: float, peak_gb: float) -> bool:
    return expect_s <= SHORT_S and peak_gb <= SHORT_PEAK_GB


def careful_peak(peak_gb: float, how: str) -> float:
    """The peak a solve counts with when two share this PC: about the 95th percentile of real / expected peak, never
    above the stop of one solve. how: predict()'s."""
    f = next((v for k, v in CAREFUL.items() if k in how), max(CAREFUL.values()))
    return min(ccx.WINDER_MAX_GB, f * peak_gb)


def ccx_now_gb() -> float:
    """Memory the CalculiX processes of this runner hold now (committed); 0 when unreadable, the careful side."""
    tot = 0.0
    try:
        for p in psutil.Process().children(recursive=True):
            try:
                if p.name().lower().startswith("ccx"):
                    mi = p.memory_info()
                    tot += getattr(mi, "pagefile", mi.rss) / 2**30
            except psutil.Error:
                pass
    except psutil.Error:
        pass
    return tot


def room_beside(first_gb: float, second_gb: float, held_gb: float, mem: tuple[float, float] | None, threads: int,
                cpus: int) -> tuple[bool, str]:
    """May a second solve start beside the running one on this PC? (answer, reason). first_gb, second_gb: careful peaks;
    held_gb: what the first holds already; mem: memgate.free_memory_gb(); threads: of each solve."""
    if 2 * threads > cpus:
        return False, f"2 x {threads} threads are more than this PC's {cpus}"
    first_gb = max(first_gb, held_gb)        # it may have passed its careful peak already
    top = memgate.beyond_reserve_gb()
    if first_gb + second_gb > top:
        return False, f"peaks {first_gb:.1f} + {second_gb:.1f} GB are over the {top:.1f} GB beyond this PC's reserve"
    if mem is None:
        return False, "memory unreadable"
    n_ram, n_commit = memgate.need_gb(max(0.0, first_gb - held_gb) + second_gb)     # what both may still ask for
    return (mem[0] >= n_ram and mem[1] >= n_commit,
            f"needs RAM {n_ram:.1f} / commit {n_commit:.1f} GB, free {mem[0]:.1f} / {mem[1]:.1f} GB")


def pick_lane(short: bool, peak_gb: float, busy: dict, long_waiting: bool, away: bool, room: bool = False) -> str | None:
    """Which lane a job may start in now, or None. busy = {lane: running job's expected peak GB, or None}.
    room: away only, room_beside's answer for this job beside the running one."""
    if away:   # everything runs here: one at a time, two when there is room (the lane is then only a place)
        free = [ln for ln in LANES if busy.get(ln) is None]
        return free[0] if len(free) == len(LANES) or (free and room) else None
    other = {"long": busy.get("short"), "short": busy.get("long")}
    fits = {ln: (other[ln] or 0.0) + peak_gb <= RAM_BUDGET_GB or other[ln] is None for ln in LANES}
    if not short:
        return "long" if busy.get("long") is None and not long_waiting and fits["long"] else None
    if busy.get("short") is None and fits["short"]:
        return "short"
    if busy.get("long") is None and not long_waiting and fits["long"]:
        return "long"
    return None


def pick_filler(pending: list, busy: dict, idle_s: float) -> tuple[str | None, float]:
    """(request id, expected peak GB) of the long solve that may use the short lane, idle for idle_s, or (None, 0.0)."""
    if busy.get("short") is not None or busy.get("long") is None or any(p[4] for p in pending):
        return None, 0.0
    cap = FILL_NODES_LATER if idle_s > FILL_IDLE_S else FILL_NODES
    for req_id, _, req, _, _, peak, note, _ in pending:
        nn = req.get("n_nodes")
        if req.get("op") != "solve" or not isinstance(nn, (int, float)) or not 0 < nn <= cap:
            continue
        if "by inp size" in note:   # median 1.4 to 1.9 times that guess in 205 nonlinear solves up to 90k nodes, 12-25..12-29
            peak = max(peak, 1.0 + nn / 22000)
        if busy["long"] + peak <= RAM_BUDGET_GB:
            return req_id, peak
    return None, 0.0


def read_priority(qdir: Path) -> dict:
    """priority.json: {"<request id or client pid>": number}, e.g. {"22604": 10}; a bad or missing file sets nothing."""
    try:
        d = json.loads((qdir / PRIORITY_NAME).read_text(encoding="utf-8"))
        return d if isinstance(d, dict) else {}
    except (ValueError, OSError):
        return {}


def priority_of(req_id: str, req: dict, table: dict) -> float:
    """The side file's number for this request id, else for its client's pid (<ms>_<pid>_<hex>), else the request's own, else 0."""
    pid = (req_id.split("_") + [""])[1]
    try:
        v = float(table.get(req_id, table.get(pid, req.get("priority", 0))))
        return v if v == v else 0.0
    except (TypeError, ValueError):
        return 0.0


def threads_for(lane: str, busy: dict, alone_threads: int) -> int:
    if lane == "short":
        return SHORT_THREADS
    return alone_threads if busy.get("short") is None else max(1, alone_threads - SHORT_THREADS)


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
    lock = threading.Lock()          # guards `lanes` and `history`
    local_lock = threading.Lock()    # one job at a time on this PC, but for a job started beside another ("beside")
    lanes: dict = {ln: None for ln in LANES}   # lane -> {"req_id", "peak", "kind", "winder", "stopped", "rd"}
    taken: set = set()
    history = load_history(LOG_PATH)

    def away_watch() -> None:
        while not stop_ev.is_set():
            st = away_state(qdir)
            if st["kill"]:
                with lock:
                    running = [j for j in lanes.values() if j and j["winder"] and not j["stopped"]]
                    for j in running:
                        j["stopped"] = True
                if any(j["kind"] == "solve" for j in running):
                    log_line(f"Winder away: stopping the Winder solve still running ({kill_winder_ccx()})")
                for j in running:
                    if j["kind"] == "pyjob" and j.get("rd"):
                        log_line(f"Winder away: stopping the Winder pyjob {j['req_id']} ({pyjob.kill_on_winder(j['rd'])})")
            stop_ev.wait(5.0)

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
                with lock:
                    busy = {ln: (j["req_id"] if j else None) for ln, j in lanes.items()}
                atomic_write_json(
                    alive_path,
                    {
                        "pid": os.getpid(),
                        "t": time.time(),
                        "winder_ok": winder_state["ok"],
                        "solve_host": {k: SOLVE_HOST[k] for k in ("host", "threads", "ram_gb", "source")},
                        "winder_away": away_state(qdir)["away"],
                        "lanes": busy,
                        "updated": time.strftime("%Y-%m-%dT%H:%M:%S%z"),
                    },
                )
            except OSError:
                pass
            stop_ev.wait(4.0)

    def respond(req_id: str, rp: Path, resp: dict) -> None:
        try:
            atomic_write_json(qdir / f"resp_{req_id}.json", resp)
        except OSError as exc:
            log_line(f"failed writing resp_{req_id}.json: {exc}")
        try:
            rp.unlink(missing_ok=True)
        except OSError:
            pass

    def run_solve(req_id: str, req: dict, inp: Path, job: dict, threads: int) -> dict:
        t_raw = float(req.get("timeout_s", 3600.0))
        timeout_s = max(10.0, min(7200.0, t_raw))
        t0 = time.time()
        if away_state(qdir)["away"]:
            log_line(f"solve start {req_id} on {this_pc()} (Winder away): {inp} (timeout={timeout_s:.0f}s; {job['note']})")
            with contextlib.nullcontext() if job["beside"] else local_lock:
                out = run_here(inp, timeout_s)
        else:
            log_line(f"solve start {req_id}: {inp} (timeout={timeout_s:.0f}s; {job['note']})")
            out = None
            job["winder"] = True
            try:
                for att in (1, 2):
                    try:
                        out, _ = ccx._run_winder_direct(inp, timeout_s, threads=threads)
                        break
                    except FEError as exc:
                        if job["stopped"]:
                            break
                        msg = str(exc).lower()
                        if att == 1 and ("timed out" in msg or "unreachable" in msg):
                            log_line(f"solve retry {req_id} after transient ssh/scp error: {exc}")
                            time.sleep(3.0)
                            continue
                        raise
            finally:
                job["winder"] = False
            if job["stopped"]:
                log_line(f"solve {req_id} stopped on Winder (away): re-running it on {this_pc()}")
                t0 = time.time()
                with local_lock:
                    out = run_here(inp, timeout_s)
        m = re.search(r"CCX_DONE 0 (\d+) (\d+)", out or "")      # wherever it ran: the next estimate of this job
        if m:
            with lock:
                history[inp.stem] = {"secs": int(m.group(2)) / 1000.0, "peak_gb": int(m.group(1)) / 2**30}
        log_line(f"solve done  {req_id}: {inp.name} in {time.time() - t0:.1f}s -> {(out or '').strip()}")
        return {"ok": True, "out": out}

    def run_pyjob(req_id: str, req: dict, job: dict, threads: int) -> dict:
        log_line(f"pyjob start {req_id}: {req.get('script')} at {str(req.get('commit'))[:10]} ({job['note']})")
        t0 = time.time()
        job["winder"] = True

        def started(rd: str) -> None:
            job["rd"] = rd
        try:
            resp = pyjob.run_on_winder(req_id, req, threads, on_started=started)
        except FEError as exc:
            msg = str(exc).lower()
            if job["stopped"] or "unreachable" in msg or "timed out" in msg or "copy failed" in msg:
                log_line(f"pyjob {req_id} could not run on Winder ({exc}): the client runs it on {this_pc()}")
                return {"ok": False, "fallback_local": True, "error": f"Winder not usable: {exc}"}
            raise
        finally:
            job["winder"] = False
        if job["stopped"]:
            log_line(f"pyjob {req_id} stopped on Winder (away): the client runs it on {this_pc()}")
            return {"ok": False, "fallback_local": True, "error": "Winder away: stopped there, run it here"}
        m = re.search(r"PYJOB_DONE 0 (\d+) (\d+)", resp.get("out", ""))
        if m:
            with lock:
                history[f"pyjob:{req.get('script')}"] = {"secs": int(m.group(2)) / 1000.0,
                                                         "peak_gb": int(m.group(1)) / 2**30}
        log_line(f"pyjob done  {req_id}: {req.get('script')} in {time.time() - t0:.1f}s -> {resp.get('out', '')[-120:]}"
                 f"; placed {len(resp.get('placed') or [])} files")
        return resp

    def lane_worker(lane: str, req_id: str, rp: Path, req: dict, inp: Path | None, threads: int) -> None:
        job = lanes[lane]
        try:
            if req.get("op") == "pyjob":
                resp = run_pyjob(req_id, req, job, threads)
            else:
                resp = run_solve(req_id, req, inp, job, threads)
        except Exception as exc:
            log_line(f"req failed  {req_id}: {exc}")
            resp = {"ok": False, "error": str(exc)}
        respond(req_id, rp, resp)
        with lock:
            lanes[lane] = None
            taken.discard(req_id)

    threading.Thread(target=away_watch, name="winder-away", daemon=True).start()
    threading.Thread(target=ping_loop, name="winder-ping", daemon=True).start()
    hb = threading.Thread(target=heartbeat_loop, name="winder-heartbeat", daemon=True)
    hb.start()
    log_line(f"winder_runner started (pid={os.getpid()}, qdir={qdir}, cache={cache_root}, lanes long+short, "
             f"RAM budget {RAM_BUDGET_GB:g} GB, {len(history)} job names in history)")
    log_line(solve_host_line())

    short_used = time.time()         # when the short lane was last seen busy
    told = None                      # the request whose wait for room is already in the log
    try:
        while not stop_ev.is_set():
            pending = []   # (req_id, rp, req, inp, short, peak, note, priority) in file-name (= time) order
            prio = read_priority(qdir)
            for rp in sorted(qdir.glob("req_*.json")):
                req_id = rp.stem[4:]
                if req_id in taken:
                    continue
                if not REQ_ID_RE.fullmatch(req_id):
                    log_line(f"ignoring invalid req file name: {rp.name}")
                    try:
                        rp.unlink(missing_ok=True)
                    except OSError:
                        pass
                    continue
                try:
                    req = json.loads(rp.read_text(encoding="utf-8"))
                    op = req.get("op")
                    away = away_state(qdir)["away"]
                    if op == "ping":
                        # answered at once from the ping thread's state; solves are served even when Winder is away
                        resp = ({"ok": True, "winder_ok": True, "served_on": f"{this_pc()} (Winder away)"} if away
                                else {"ok": True, "winder_ok": winder_state["ok"]})
                        respond(req_id, rp, resp)
                        continue
                    if op == "pyjob" and away:
                        respond(req_id, rp, {"ok": False, "fallback_local": True, "error": "Winder away"})
                        continue
                    if op == "solve":
                        inp = validate_solve_request(str(req.get("inp_path") or ""), cache_root)
                        name, size = inp.stem, inp.stat().st_size
                    elif op == "pyjob":
                        inp, name, size = None, f"pyjob:{req.get('script')}", 0
                    else:
                        respond(req_id, rp, {"ok": False, "error": f"refused: unknown op {op!r}"})
                        continue
                    with lock:
                        exp_s, peak, how = predict(req, name, size, history)
                    pending.append((req_id, rp, req, inp, is_short(exp_s, peak), peak,
                                    f"expect {exp_s:.0f} s, {peak:.1f} GB by {how}", priority_of(req_id, req, prio)))
                except Exception as exc:
                    log_line(f"req failed  {req_id}: {exc}")
                    respond(req_id, rp, {"ok": False, "error": str(exc)})
            away = away_state(qdir)["away"]
            now = time.time()
            with lock:
                busy = {ln: (j["peak"] if j else None) for ln, j in lanes.items()}
                overrun = not away and bool(lanes["short"]) and now - lanes["short"]["t0"] > OVERRUN_S
            if busy["short"] is not None:
                short_used = now
            pending.sort(key=lambda p: (-p[7], overrun and not p[4]))   # stable: then by age
            filler, fill_peak = (None, 0.0) if away else pick_filler(pending, busy, now - short_used)
            placed: set = set()
            for i, (req_id, rp, req, inp, short, peak, note, _) in enumerate(pending):
                if req_id == filler:
                    short, peak, note = True, fill_peak, f"{note}, fills the idle short lane at {fill_peak:.1f} GB"
                long_waiting = any(not p[4] and p[0] not in placed for p in pending[:i])
                try:
                    waited = max(0.0, time.time() - rp.stat().st_mtime)
                except OSError:      # the client gave up on it meanwhile
                    continue
                with lock:
                    busy = {ln: (j["peak"] if j else None) for ln, j in lanes.items()}
                    running = [j for j in lanes.values() if j]
                    careful, room, why = careful_peak(peak, note), False, ""
                    if away and len(running) == 1:
                        room, why = room_beside(running[0]["careful"], careful, ccx_now_gb(), memgate.free_memory_gb(),
                                                this_pc_threads(), os.cpu_count() or 1)
                    lane = pick_lane(short, peak, busy, long_waiting, away, room)
                    if lane is None:
                        if away:        # in order: nothing behind it overtakes a solve that waits for room
                            if why and req_id != told:
                                told = req_id
                                log_line(f"solve waits {req_id}: {why}")
                            break
                        continue
                    threads = this_pc_threads() if away else threads_for(lane, busy, int(settings()["threads_winder"]))
                    where = ("beside another" if running else "alone") if away else f"lane {lane}"
                    lanes[lane] = {"req_id": req_id, "peak": peak, "careful": careful, "kind": req.get("op"), "winder": False,
                                   "beside": away and bool(running), "stopped": False, "rd": None, "t0": now,
                                   "note": f"{where}, {threads} threads, {note}, waited {waited:.0f} s"
                                           + (f"; {why}" if why else "")}
                    taken.add(req_id)
                placed.add(req_id)
                threading.Thread(target=lane_worker, args=(lane, req_id, rp, req, inp, threads),
                                 name=f"winder-{lane}", daemon=True).start()
            time.sleep(0.4)
    except KeyboardInterrupt:
        log_line("winder_runner stopped (KeyboardInterrupt)")
    finally:
        stop_ev.set()
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
