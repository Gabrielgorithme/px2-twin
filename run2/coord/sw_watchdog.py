"""SolidWorks watchdog: restarts a hard-crashed or hung SolidWorks on this PC, then says so (Gabriel's 12-14 rule).

Gabriel, 12-14, after a crash blocked CAD-TOUCH for 3 hours overnight: "kill and restart it", then "Next time you can do
this yourself". This tool does exactly that, and nothing else: it never touches a SolidWorks that is responding.

    python -I run2/coord/sw_watchdog.py loop            # every 30 s; started by `ensure` (run2.py / start_run.ps1)
    python -I run2/coord/sw_watchdog.py ensure          # start the loop detached unless one is alive (heartbeat)
    python -I run2/coord/sw_watchdog.py once            # one reading: prints the facts and the verdict, acts on nothing
    python -I run2/coord/sw_watchdog.py loop --dry-run  # verdicts only, never kills or starts anything
    python -I run2/coord/sw_watchdog.py winder          # pings Winder's SolidWorks through winder_sw.py; never kills

Each 30 s reading (read-only): the SLDWORKS and SLDEXITAPP processes (pid, Responding, CPU seconds, window titles and
classes, from `sw_windows.ps1 -Json`), the task holding the SolidWorks lane (`live.json` "sw.busy_by", only when the
run updated it in the last 10 min), the MCP's running job (`%LOCALAPPDATA%/GG-SolidWorks-MCP/jobs.json` when the MCP
writes it), STOP_NOW. The verdict comes from `classify(facts)`, a pure function (tests: tests/test_sw_watchdog.py).

When it acts (verdict "crash", or "gone" with a holder):
  * SolidWorks' own crash reporter SLDEXITAPP is up (the process is already dead: unsaved work is lost anyway); or
  * SLDWORKS has not responded for HANG_CLEAN_S (180 s) while a task holds the lane, its CPU moved less than
    CPU_FLAT_S (2 s) per 30 s over the last 3 min, no dialog is open, and a COM probe did not answer in 20 s; or
  * the 12-17 spin-hang: not responding for HANG_SPIN_S (30 min) while a task holds the lane, whatever the CPU, no MCP
    job younger than SWMCP_HANG_S (600 s), no dialog, COM silent, and no unsaved document; or
  * no SLDWORKS process at all while a task holds the lane: it only starts one (nothing to kill).
Unsaved documents: the main window title ends in " *" (read without touching COM, so it works on a hung process).
With an unsaved document it acts only when SolidWorks is truly dead: the crash reporter is up, or it has not responded
for HANG_DIRTY_S (30 min) with flat CPU and a silent COM probe. A spinning one with unsaved work is reported, not killed.

After an internal fault (SW-CRASH-2): SolidWorks can crash inside a call, catch it and go on; five of six such processes
crashed later. The MCP writes `restart_needed.json` (its data folder) when a call answers "The server threw an exception";
this tool writes the same file when Windows logs an application error (event 1000) for the running SLDWORKS. From then on
the MCP refuses every script but close_own(). The verdict "fault" restarts it, responding or not a holder, ONLY when a COM
reading says that no document is open at all, no dialog is open and no MCP job runs. An open document, saved or not, the
run's or Gabriel's, is never closed here: SW_FAULT_WAIT names it once and waits.

Once a minute: private memory, handles, GDI and USER objects, free commit -> run2_state/sw_process.csv.

Otherwise it never acts: on a responding SolidWorks (dialog or not); when a dialog (#32770 window) is open (it reports SW_DIALOG
once: a worker or Gabriel has to look); when no task holds the lane (it may be Gabriel's own session: it reports
SW_HUNG_NOT_TOUCHED; ensure_solidworks restarts a dead one at the next dispatch); with two SLDWORKS processes (SW_MULTI);
under STOP_NOW; while another restart holds the lock file.

A restart: copy SolidWorks' journals (swxJRNL.swj, .BAK) to run2_state/sw_crash_logs/<stamp>_* (the next start
overwrites them, and with them the crash stack); event line in run2_state/sw_events.jsonl with those copies and the
first stack frames; kill SLDEXITAPP and SLDWORKS by pid (taskkill /PID, never /IM);
wait until those pids are gone, then kill the dead instance's leftover helpers (sldProcMon, swCefSubProc) by pid;
if any SLDWORKS is still there, stop (never a second copy); start exactly one with `explorer.exe <SLDWORKS.exe>`
(survives this process); no process after 60 s: one more start (SW_START_RETRY, 12-21 15:39); wait up to 240 s for COM; then one line in
run2_state/sw_watchdog.log (SW_RESTARTED or SW_RESTART_FAILED, which the coordinator watch reports) and one line for
Gabriel in run2_state/sw_restarts.md ("restarted SolidWorks at HH:MM, task X: why"). The coordinator then messages
the holder task (its MCP calls failed; lock 6 parks it needs_human) and unblocks it. Not a card: Gabriel is told after.
"""
from __future__ import annotations

import argparse
import collections
import datetime as dt
import json
import os
import re
import shutil
import subprocess
import sys
import time
from dataclasses import dataclass, field

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import machine  # noqa: E402


_NOWIN = getattr(subprocess, "CREATE_NO_WINDOW", 0)


def _run(*a, **k):
    """subprocess.run with no console window: a detached tool has no console, so each child (PowerShell,
    taskkill) would otherwise flash one on Gabriel's screen (12-21)."""
    k.setdefault("creationflags", _NOWIN)
    return subprocess.run(*a, **k)

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(os.path.dirname(HERE))
STATE = os.environ.get("PX2_RUN2_STATE", "C:/PX2work/run2_state")
QUEUE = os.path.join(REPO, "run2", "QUEUE.json")
SW_WINDOWS = os.path.join(HERE, "sw_windows.ps1")

POLL_S = 30
HANG_CLEAN_S = 180          # not responding, flat CPU, COM silent, lane held: a hard hang (memory sw-crash-restart, ~3 min)
HANG_SPIN_S = 30 * 60       # not responding whatever the CPU, no fresh MCP job: the 12-17 spin-hang (36 min that night)
HANG_DIRTY_S = 30 * 60      # with an unsaved document: only this long, flat CPU, COM silent
CPU_FLAT_S = 2.0            # CPU seconds per 30 s below which the process is "not working"
CPU_WINDOW_S = 180          # CPU rate measured over the last 3 min
MCP_HANG_S = float(os.environ.get("SWMCP_HANG_S", "600"))
COM_PROBE_S = 20
START_TIMEOUT_S = 240
LIVE_FRESH_S = 600
LOCK_STALE_S = 900
HEARTBEAT_STALE_S = 120

DEFAULT_SW_PY = os.path.join(os.path.expanduser("~"), "Documents", "GitHub", "GG-SolidWorks-MCP", "sw2025", ".venv",
                             "Scripts", "python.exe")
DEFAULT_SW_EXE = machine.solidworks_exe()


# ------------------------------------------------------------------------------------------------ pure decision
@dataclass
class Facts:
    procs: list = field(default_factory=list)       # SLDWORKS: dicts pid, responding, cpu_s, title, windows
    crash_pids: list = field(default_factory=list)  # SLDEXITAPP pids
    holder: str | None = None                       # task holding the SolidWorks lane
    nr_s: float = 0.0                               # seconds the (single) SLDWORKS has not responded
    cpu_per_30s: float | None = None                # its CPU seconds per 30 s over the last CPU_WINDOW_S (None: too early)
    com_ok: bool | None = None                      # COM probe answered (None: not probed)
    mcp_job_age_s: float | None = None              # age of the MCP's running job (None: none or unknown)
    stop_now: bool = False
    locked: bool = False                            # a restart is in progress
    fault: str | None = None                        # internal fault recorded for this SLDWORKS process (None: none)
    docs: list | None = None                        # open documents, titles (None: not read, or COM did not answer)


@dataclass
class Verdict:
    kind: str       # ok | idle | gone | crash | fault | fault_wait | suspect | busy | dialog | hung_not_touched | multi | skip
    why: str

    @property
    def acts(self) -> bool:
        return self.kind in ("crash", "gone", "fault")


def dialog_of(proc: dict) -> str:
    """Title of an open dialog (#32770 window) of this process, or ""."""
    for w in proc.get("windows") or []:
        if w.get("class") == "#32770":
            return w.get("title") or "(untitled #32770)"
    return ""


def is_dirty(proc: dict) -> bool:
    """SolidWorks marks an unsaved active document with a trailing '*' in its main window title."""
    t = (proc.get("title") or "").rstrip()      # e.g. "SOLIDWORKS ... - [A. Cam * [Read-only]]" (seen 12-21)
    return t.endswith("*") or re.search(r"\s\*(\s|\])", t) is not None


def classify(f: Facts) -> Verdict:
    """What the watchdog should do with these facts. "suspect" = crash conditions met but COM not probed yet: the
    caller probes COM, sets com_ok and calls again."""
    if f.stop_now:
        return Verdict("skip", "STOP_NOW is set")
    if f.locked:
        return Verdict("skip", "a restart is already in progress")
    if f.crash_pids:
        return Verdict("crash", f"SolidWorks crash reporter SLDEXITAPP is up (pid {', '.join(map(str, f.crash_pids))})")
    if not f.procs:
        if f.holder:
            return Verdict("gone", f"no SLDWORKS process while {f.holder} holds the SolidWorks lane")
        return Verdict("idle", "no SLDWORKS process, no task holds the lane (the next dispatch starts it)")
    if len(f.procs) > 1:
        return Verdict("multi", f"{len(f.procs)} SLDWORKS processes ({', '.join(str(p['pid']) for p in f.procs)}): "
                                "the coordinator decides which one is stale")
    p = f.procs[0]
    if p.get("responding", True):
        if not f.fault:
            return Verdict("ok", "responding")
        why = f"internal fault in SolidWorks (pid {p['pid']}): {f.fault}"
        if dialog_of(p):
            return Verdict("fault_wait", f"{why}; a dialog is open: {dialog_of(p)!r}")
        if f.mcp_job_age_s is not None and f.mcp_job_age_s < MCP_HANG_S:      # an older row is a dead server's
            return Verdict("fault_wait", f"{why}; an MCP job is running")
        if f.docs is None:
            return Verdict("fault_wait", f"{why}; its open documents could not be read")
        if f.docs:
            return Verdict("fault_wait", f"{why}; not restarted while a document is open: {', '.join(f.docs[:6])}")
        return Verdict("fault", f"{why}; no document is open")
    dlg = dialog_of(p)
    if dlg:
        return Verdict("dialog", f"not responding for {f.nr_s:.0f} s with a dialog open: {dlg!r}")
    if not f.holder:
        return Verdict("hung_not_touched", f"not responding for {f.nr_s:.0f} s and no task holds the lane "
                                           "(maybe Gabriel's own session): not touched")
    if f.com_ok:
        return Verdict("busy", "not responding to the window manager, but COM answers")
    dirty = is_dirty(p)
    cpu = f.cpu_per_30s
    job_fresh = f.mcp_job_age_s is not None and f.mcp_job_age_s < MCP_HANG_S
    flat = cpu is not None and cpu < CPU_FLAT_S
    base = f"{f.holder} holds the lane, not responding for {f.nr_s:.0f} s"
    cpu_txt = "CPU unknown" if cpu is None else f"CPU {cpu:.1f} s per 30 s"
    if flat and not job_fresh:
        need = HANG_DIRTY_S if dirty else HANG_CLEAN_S
        if f.nr_s >= need:
            why = f"{base}, {cpu_txt}" + (", unsaved document but dead for 30 min" if dirty else "")
            return Verdict("crash" if f.com_ok is False else "suspect", why + ("" if f.com_ok is False else
                                                                               ", COM not probed yet"))
        return Verdict("busy", f"{base}, {cpu_txt}: waiting until {need} s")
    if f.nr_s >= HANG_SPIN_S and not job_fresh:
        if dirty:
            return Verdict("hung_not_touched", f"{base}, {cpu_txt}, spinning with an unsaved document: not touched")
        return Verdict("crash" if f.com_ok is False else "suspect",
                       f"{base}, {cpu_txt}, no MCP job running: a spin-hang (12-17 case)")
    return Verdict("busy", f"{base}, {cpu_txt}" + (", MCP job running" if job_fresh else ""))


# ------------------------------------------------------------------------------------------------ facts (live)
def _settings() -> dict:
    try:
        with open(QUEUE, encoding="utf-8") as fh:
            s = json.load(fh).get("settings") or {}
    except Exception:
        s = {}
    return {"sw_python": s.get("sw_python") or DEFAULT_SW_PY, "sw_exe": s.get("sw_exe") or DEFAULT_SW_EXE}


def read_procs() -> list[dict] | None:
    """SLDWORKS and SLDEXITAPP processes from sw_windows.ps1 -Json; None when PowerShell failed."""
    try:
        p = _run(["powershell", "-NoProfile", "-ExecutionPolicy", "Bypass", "-File", SW_WINDOWS, "-Json"],
                           capture_output=True, text=True, timeout=30)
        raw = (p.stdout or "").strip()
        if not raw:
            return None
        data = json.loads(raw)
        return data if isinstance(data, list) else [data]
    except Exception:
        return None


def read_holder(now: float) -> str | None:
    try:
        with open(os.path.join(STATE, "live.json"), encoding="utf-8") as fh:
            live = json.load(fh)
        if now - os.path.getmtime(os.path.join(STATE, "live.json")) > LIVE_FRESH_S:
            return None
        busy = ((live.get("sw") or {}).get("busy_by")) or []
        return busy[0] if busy else None
    except Exception:
        return None


def _epoch(v) -> float | None:
    if isinstance(v, (int, float)):
        return float(v)
    try:
        return dt.datetime.fromisoformat(str(v)).timestamp()
    except Exception:
        return None


def mcp_jobs_path() -> str:
    data = os.environ.get("SWMCP_DATA_DIR") or os.path.join(os.environ.get("LOCALAPPDATA", ""), "GG-SolidWorks-MCP")
    return os.path.join(data, "jobs.json")


def running_job_age(data, now: float) -> float | None:
    """Age of the oldest running job in the MCP's jobs.json content, or None. The MCP writes {"server_pid", "t",
    "jobs": [{"job_id", "label", "t_start" (epoch s), "state": running | queued | done, "first_line"}]}; a row with no
    state counts as running unless it has t_end."""
    rows = data if isinstance(data, list) else ((data or {}).get("jobs") if isinstance((data or {}).get("jobs"), list)
                                                else [data])
    ages = [now - t for r in rows if isinstance(r, dict)
            and (r.get("state") == "running" if "state" in r else not r.get("t_end"))
            for t in [_epoch(r.get("t_start"))] if t is not None]
    return max(ages) if ages else None


def read_mcp_job_age(now: float) -> float | None:
    try:
        with open(mcp_jobs_path(), encoding="utf-8") as fh:
            return running_job_age(json.load(fh), now)
    except Exception:
        return None


# 2025 (33) and 2027 (35) can be installed side by side; the plain name then means the newest one only, and a running
# 2025 is not found under it. PX2 is on 2027 since 31 December (Gabriel), so that one comes first.
SW_FIND = ("import win32com.client\n"
           "sw = None\n"
           "for n in ('SldWorks.Application.35', 'SldWorks.Application.33', 'SldWorks.Application'):\n"
           "    try:\n"
           "        sw = win32com.client.GetActiveObject(n); break\n"
           "    except Exception: pass\n"
           "if sw is None: raise SystemExit('no running SolidWorks answers')\n")


def com_probe(sw_py: str) -> bool:
    # with or without pywin32's generated wrappers (run2.py SW_PROBE, 12-23)
    code = SW_FIND + "r = sw.RevisionNumber; print(r() if callable(r) else r)"
    try:
        p = _run([sw_py, "-c", code], capture_output=True, text=True, timeout=COM_PROBE_S)
        return p.returncode == 0 and bool(p.stdout.strip())
    except Exception:
        return False


def restart_needed_path() -> str:
    return os.path.join(os.path.dirname(mcp_jobs_path()), "restart_needed.json")


def read_fault(pid: int) -> str | None:
    """The internal fault recorded (by the MCP or by watch_event_1000) for this SLDWORKS process."""
    try:
        with open(restart_needed_path(), encoding="utf-8") as fh:
            r = json.load(fh)
        return (r.get("reason") or "no reason given") if r.get("sw_pid") == pid else None
    except Exception:
        return None


def event_1000(rows: list[dict], pid: int) -> str | None:
    """The newest application error of SLDWORKS.exe that names this pid (pure). rows: {app, pid, module, offset, at}."""
    hits = [r for r in rows if str(r.get("app", "")).lower() == "sldworks.exe" and int(str(r.get("pid") or "0"), 0) == pid]
    return f"Windows event 1000 at {hits[-1].get('at')}: {hits[-1].get('module')} +{hits[-1].get('offset')}" if hits else None


def read_events_1000(minutes: int = 5) -> list[dict]:
    ps = ("Get-WinEvent -FilterHashtable @{LogName='Application';Id=1000;ProviderName='Application Error';"
          f"StartTime=(Get-Date).AddMinutes(-{minutes})}} -ErrorAction SilentlyContinue | Sort-Object TimeCreated | ForEach-Object {{ "
          "$q=$_.Properties; @{at=$_.TimeCreated.ToString('s'); app=[string]$q[0].Value; module=[string]$q[3].Value; "
          "offset=[string]$q[7].Value; pid=[string]$q[8].Value} } | ConvertTo-Json -Compress")
    try:
        out = _run(["powershell", "-NoProfile", "-Command", ps], capture_output=True, text=True, timeout=30).stdout.strip()
        data = json.loads(out) if out else []
        return data if isinstance(data, list) else [data]
    except Exception:
        return []


def watch_event_1000(pid: int) -> None:
    """An event 1000 of a SLDWORKS that is still running is an internal fault it survived: record it once for the MCP."""
    if read_fault(pid):
        return
    why = event_1000(read_events_1000(), pid)
    if why:
        path = restart_needed_path()
        with open(path + ".tmp", "w", encoding="utf-8", newline="\n") as fh:
            json.dump({"t": time.time(), "at": time.strftime("%Y-%m-%d %H:%M:%S"), "sw_pid": pid, "server_pid": None,
                       "reason": why, "docs": None}, fh)
        os.replace(path + ".tmp", path)
        event("internal_fault", pid=pid, why=why)
        log_line("SW_FAULT", f"pid {pid}: {why}")


def read_docs(sw_py: str) -> list[str] | None:
    """Titles of every open document, "*" after an unsaved one; None when COM does not answer. Read-only."""
    code = (SW_FIND + "import json\n"
            "g = lambda o, n: (lambda v: v() if callable(v) and not hasattr(v, '_oleobj_') else v)(getattr(o, n))\n"
            "ds = [win32com.client.dynamic.Dispatch(getattr(d, '_oleobj_', d)) for d in (g(sw, 'GetDocuments') or ())]\n"
            "print(json.dumps([g(d, 'GetTitle') + ('*' if g(d, 'GetSaveFlag') else '') for d in ds]))")
    try:
        p = _run([sw_py, "-c", code], capture_output=True, text=True, timeout=COM_PROBE_S)
        return json.loads(p.stdout.strip().splitlines()[-1]) if p.returncode == 0 else None
    except Exception:
        return None


PROCESS_CSV = "sw_process.csv"
PROCESS_COLS = ("time", "pid", "private_mb", "handles", "gdi", "user", "commit_free_gb")


def process_usage(pid: int) -> dict:
    """Private memory, handles, GDI and USER objects of a process, and the PC's free commit (Windows API, read-only)."""
    import ctypes
    from ctypes import wintypes as w

    class Pmc(ctypes.Structure):
        _fields_ = [("cb", w.DWORD), ("faults", w.DWORD)] + [(n, ctypes.c_size_t) for n in (
            "peak_ws", "ws", "ppq", "pq", "pnq", "nq", "pagefile", "peak_pagefile", "private")]

    class Mem(ctypes.Structure):
        _fields_ = [("cb", w.DWORD), ("load", w.DWORD)] + [(n, ctypes.c_uint64) for n in (
            "phys", "phys_free", "commit", "commit_free", "virt", "virt_free", "ext")]
    k, u = ctypes.WinDLL("kernel32"), ctypes.WinDLL("user32")
    k.OpenProcess.restype = w.HANDLE
    k.OpenProcess.argtypes = [w.DWORD, w.BOOL, w.DWORD]
    k.CloseHandle.argtypes = [w.HANDLE]
    k.K32GetProcessMemoryInfo.argtypes = [w.HANDLE, ctypes.c_void_p, w.DWORD]
    k.GetProcessHandleCount.argtypes = [w.HANDLE, ctypes.c_void_p]
    u.GetGuiResources.argtypes = [w.HANDLE, w.DWORD]
    pmc, mem, n = Pmc(), Mem(), w.DWORD()
    pmc.cb, mem.cb = ctypes.sizeof(pmc), ctypes.sizeof(mem)
    h = k.OpenProcess(0x0400 | 0x0010, False, pid)      # query information, read
    if not h:
        raise OSError(f"no access to process {pid}")
    try:
        k.K32GetProcessMemoryInfo(h, ctypes.byref(pmc), pmc.cb)
        k.GetProcessHandleCount(h, ctypes.byref(n))
        gdi, user = u.GetGuiResources(h, 0), u.GetGuiResources(h, 1)
    finally:
        k.CloseHandle(h)
    k.GlobalMemoryStatusEx(ctypes.byref(mem))
    return {"pid": pid, "private_mb": round(pmc.private / 2**20), "handles": n.value, "gdi": gdi, "user": user,
            "commit_free_gb": round(mem.commit_free / 2**30, 2)}


def log_usage(pid: int) -> None:
    path = os.path.join(STATE, PROCESS_CSV)
    row = {"time": dt.datetime.now().isoformat(timespec="seconds"), **process_usage(pid)}
    new = not os.path.exists(path)
    with open(path, "a", encoding="utf-8", newline="\n") as fh:
        if new:
            fh.write(",".join(PROCESS_COLS) + "\n")
        fh.write(",".join(str(row[c]) for c in PROCESS_COLS) + "\n")


class Tracker:
    """Per-pid history: when it stopped responding, and CPU samples for the rate."""

    def __init__(self):
        self.pid = None
        self.nr_since: float | None = None
        self.cpu = collections.deque(maxlen=64)

    def update(self, proc: dict | None, now: float) -> tuple[float, float | None]:
        if proc is None or proc["pid"] != self.pid:
            self.pid = proc["pid"] if proc else None
            self.nr_since = None
            self.cpu.clear()
        if proc is None:
            return 0.0, None
        self.cpu.append((now, float(proc.get("cpu_s") or 0.0)))
        if proc.get("responding", True):
            self.nr_since = None
            return 0.0, None
        if self.nr_since is None:
            self.nr_since = now
        old = [s for s in self.cpu if now - s[0] >= CPU_WINDOW_S]
        rate = None
        if old:
            t0, c0 = old[-1]
            rate = (self.cpu[-1][1] - c0) / max(1.0, now - t0) * 30.0
        return now - self.nr_since, rate


def gather(tr: Tracker, now: float) -> Facts | None:
    procs = read_procs()
    if procs is None:
        return None
    sw = [p for p in procs if str(p.get("name", "")).upper() == "SLDWORKS"]
    crash = [int(p["pid"]) for p in procs if str(p.get("name", "")).upper() == "SLDEXITAPP"]
    nr_s, rate = tr.update(sw[0] if len(sw) == 1 else None, now)
    return Facts(procs=sw, crash_pids=crash, holder=read_holder(now), nr_s=nr_s, cpu_per_30s=rate,
                 mcp_job_age_s=read_mcp_job_age(now), stop_now=os.path.exists(os.path.join(STATE, "STOP_NOW")),
                 locked=_lock_held(now), fault=read_fault(int(sw[0]["pid"])) if len(sw) == 1 else None)


# ------------------------------------------------------------------------------------------------ output
def _hhmm() -> str:
    return time.strftime("%H:%M")


def log_line(kind: str, text: str) -> str:
    line = f"{_hhmm()} {kind} {text}"
    print(line, flush=True)
    with open(os.path.join(STATE, "sw_watchdog.log"), "a", encoding="utf-8", newline="\n") as fh:
        fh.write(f"{dt.date.today().isoformat()} {line}\n")
    return line


def event(kind: str, **kw) -> None:
    row = dict({"t": dt.datetime.now().isoformat(timespec="seconds"), "kind": kind}, **kw)
    with open(os.path.join(STATE, "sw_events.jsonl"), "a", encoding="utf-8", newline="\n") as fh:
        fh.write(json.dumps(row) + "\n")


def note_for_gabriel(text: str) -> None:
    with open(os.path.join(STATE, "sw_restarts.md"), "a", encoding="utf-8", newline="\n") as fh:
        fh.write(f"- {dt.date.today().isoformat()} {text}\n")


LOCK = lambda: os.path.join(STATE, "sw_watchdog.restart.lock")  # noqa: E731


def _lock_held(now: float) -> bool:
    try:
        return now - os.path.getmtime(LOCK()) < LOCK_STALE_S
    except OSError:
        return False


# ------------------------------------------------------------------------------------------------ actions
# Child processes a SLDWORKS starts and that can outlive it when it is killed (seen 12-21 under SLDWORKS:
# sldProcMon.exe, swCefSubProc.exe). Killed with their dead parent, by pid, before the new start. Never the long-lived
# services sldworks_fs / sldBgDwld (they are not children of SLDWORKS and are left alone by name too).
HELPER_NAMES = ("sldprocmon.exe", "swcefsubproc.exe")
KEEP_NAMES = ("sldworks_fs.exe", "sldbgdwld.exe")
START_SEEN_S = 45        # a SLDWORKS process must exist this long after the start, else one retry
START_RETRY_WAIT_S = 15


def helper_pids(rows: list[dict], dead: list[int]) -> list[int]:
    """Pids of SLDWORKS helper processes whose parent is one of the dead SLDWORKS pids (pure)."""
    dead_set = {int(d) for d in dead}
    return [int(r["pid"]) for r in rows
            if int(r.get("ppid") or -1) in dead_set and str(r.get("name", "")).lower() in HELPER_NAMES
            and str(r.get("name", "")).lower() not in KEEP_NAMES]


def read_children() -> list[dict]:
    """pid, ppid, name of the SolidWorks-related processes (Win32_Process keeps a dead parent's pid)."""
    ps = ("Get-CimInstance Win32_Process | Where-Object { $_.Name -match '^(sld|sw)' } | "
          "ForEach-Object { @{pid=$_.ProcessId; ppid=$_.ParentProcessId; name=$_.Name} } | ConvertTo-Json -Compress")
    try:
        out = _run(["powershell", "-NoProfile", "-Command", ps], capture_output=True, text=True,
                             timeout=30).stdout.strip()
        data = json.loads(out) if out else []
        return data if isinstance(data, list) else [data]
    except Exception:
        return []


def start_once_seen(start, count_sw, sleep, log) -> tuple[bool, bool]:
    """Start SolidWorks and make sure a SLDWORKS process appears (12-21 15:39: the explorer.exe start produced none,
    the same start by hand at 15:43 worked). (seen, retried). If no process after START_SEEN_S, wait
    START_RETRY_WAIT_S and, still none, start once more (never when a process exists, never a second retry)."""
    start()
    waited = 0
    while waited < START_SEEN_S:
        sleep(5)
        waited += 5
        if count_sw() > 0:
            return True, False
    sleep(START_RETRY_WAIT_S)
    if count_sw() > 0:
        return True, False
    log("SW_START_RETRY", f"no SLDWORKS process {START_SEEN_S + START_RETRY_WAIT_S} s after the start: starting once more")
    start()
    waited = 0
    while waited < START_SEEN_S:
        sleep(5)
        waited += 5
        if count_sw() > 0:
            return True, True
    return False, True


JOURNALS = ("swxJRNL.swj", "swxJRNL.BAK")     # the running process's journal, and the one before it
STACK_FRAMES = 6
_FRAME = re.compile(r"^'\{[^}]*\}\s*(\S.*)$")


def journal_dir() -> str:
    return os.environ.get("SW_JOURNAL_DIR") or os.path.join(os.environ.get("APPDATA", ""), "SolidWorks",
                                                            "SOLIDWORKS 2027")


def last_stack(text: str) -> tuple[list[str], int]:
    """First STACK_FRAMES frames ("module:function") of the last stack trace in a journal, and how many journal lines
    follow that trace (0: the process died there; many: it survived that fault and went on). Pure."""
    lines = text.splitlines()
    heads = [i for i, ln in enumerate(lines) if ln.startswith("'The stack trace for this error is")]
    if not heads:
        return [], 0
    frames, last = [], heads[-1]
    for i in range(heads[-1] + 1, len(lines)):
        m = _FRAME.match(lines[i])
        if m:
            frames.append(m.group(1).strip())
        elif not lines[i].startswith("'Build:"):
            break
        last = i
    return frames[:STACK_FRAMES], sum(1 for ln in lines[last + 1:] if ln.strip())


def save_crash_logs() -> dict:
    """Copy the journals before the kill. {journals, stack, lines_after_stack, journal_error}; never raises: the
    restart goes on whatever happens here."""
    out: dict = {"journals": [], "stack": []}
    errs = []
    try:
        dest = os.path.join(STATE, "sw_crash_logs")
        os.makedirs(dest, exist_ok=True)
        stamp = time.strftime("%Y-%m-%d_%H%M%S")
        for name in JOURNALS:
            try:
                to = os.path.join(dest, f"{stamp}_{name}")
                shutil.copyfile(os.path.join(journal_dir(), name), to)
                out["journals"].append(os.path.basename(to))
                if name == JOURNALS[0]:       # the .BAK belongs to an older process: its stack is not this crash's
                    with open(to, encoding="utf-8", errors="replace") as fh:
                        out["stack"], out["lines_after_stack"] = last_stack(fh.read())
            except Exception as exc:          # noqa: BLE001
                errs.append(f"{name}: {exc!r}"[:200])
    except Exception as exc:                  # noqa: BLE001
        errs.append(repr(exc)[:200])
    if errs:
        out["journal_error"] = "; ".join(errs)
    return out


def _sw_pids() -> list[int]:
    procs = read_procs() or []
    return [int(p["pid"]) for p in procs if str(p.get("name", "")).upper() == "SLDWORKS"]


def restart(f: Facts, v: Verdict, settings: dict) -> bool:
    """Kill the crashed SolidWorks by pid, start exactly one, wait for COM. Returns True when COM answers."""
    now = time.time()
    if _lock_held(now):
        return False
    try:
        fd = os.open(LOCK(), os.O_CREAT | os.O_EXCL | os.O_WRONLY)
    except FileExistsError:                       # stale lock (older than LOCK_STALE_S): take it over
        os.utime(LOCK(), None)
        fd = None
    if fd is not None:
        os.write(fd, f"{os.getpid()} {dt.datetime.now().isoformat(timespec='seconds')}\n".encode())
        os.close(fd)
    t0 = time.time()
    holder = f.holder or "none"
    kill = list(f.crash_pids) + [int(p["pid"]) for p in f.procs]
    try:
        event("crash_detected", verdict=v.kind, why=v.why, holder=holder, kill_pids=kill,
              titles=[p.get("title") for p in f.procs], **save_crash_logs())
        log_line("SW_RESTARTING", f"task {holder}: {v.why}; killing pids {kill or 'none'}")
        for pid in kill:
            _run(["taskkill", "/PID", str(pid), "/F"], capture_output=True, timeout=30)
        for _ in range(30):
            left = set(_sw_pids()) & set(kill)
            if not left:
                break
            time.sleep(1)
        dead_sw = [int(p["pid"]) for p in f.procs]
        helpers = helper_pids(read_children(), dead_sw)
        if helpers:                               # leftovers of the dead instance, by pid, then wait until gone
            for pid in helpers:
                _run(["taskkill", "/PID", str(pid), "/F"], capture_output=True, timeout=30)
            for _ in range(20):
                if not helper_pids(read_children(), dead_sw):
                    break
                time.sleep(1)
            event("helpers_killed", holder=holder, pids=helpers)
        others = _sw_pids()
        if others:
            msg = f"SLDWORKS still running (pid {', '.join(map(str, others))}) after the kill: not starting a second copy"
            event("restart_failed", holder=holder, why=msg)
            log_line("SW_RESTART_FAILED", f"task {holder}: {msg}")
            return False
        exe = settings["sw_exe"]
        if not os.path.isfile(exe):
            msg = f"SolidWorks executable not found: {exe}"
            event("restart_failed", holder=holder, why=msg)
            log_line("SW_RESTART_FAILED", f"task {holder}: {msg}")
            return False
        seen, retried = start_once_seen(
            lambda: subprocess.Popen(["explorer.exe", exe]),   # memory 12-19: survives the caller, Gabriel's session
            lambda: len(_sw_pids()), time.sleep, log_line)
        if retried:
            event("start_retry", holder=holder, seen=seen)
        deadline = time.time() + START_TIMEOUT_S
        ok = False
        while seen and time.time() < deadline and not os.path.exists(os.path.join(STATE, "STOP_NOW")):
            time.sleep(5)
            if com_probe(settings["sw_python"]):
                ok = True
                break
        took = time.time() - t0
        n = len(_sw_pids())
        if ok:
            event("restarted", holder=holder, seconds=round(took), sldworks_processes=n)
            to_the_right_display(os.path.basename(exe))
            log_line("SW_RESTARTED", f"task {holder}: SolidWorks back in {took:.0f} s ({v.why}). "
                                     f"Tell {holder} to re-open its working copy and save nothing from before; unblock it.")
            note_for_gabriel(f"restarted SolidWorks at {_hhmm()}, task {holder}: {v.why} (your 12-14 rule)")
        else:
            event("restart_failed", holder=holder, seconds=round(took), why="COM did not answer in time",
                  sldworks_processes=n)
            log_line("SW_RESTART_FAILED", f"task {holder}: started SolidWorks but COM did not answer in "
                                          f"{START_TIMEOUT_S} s ({n} SLDWORKS process(es)); look at it")
            note_for_gabriel(f"tried to restart SolidWorks at {_hhmm()}, task {holder}: it did not come back ({v.why})")
        return ok
    finally:
        try:
            os.remove(LOCK())
        except OSError:
            pass


def to_the_right_display(exe_name: str) -> None:
    """Gabriel 2027-01-01: agents' programs on the right display, the left one is an OLED. Never fails a restart."""
    try:
        here = os.path.dirname(os.path.abspath(__file__))     # python -I leaves the script's own folder out
        if here not in sys.path:
            sys.path.append(here)
        import right_display
        for line in right_display.move([exe_name]):
            event("moved_right", window=line)
    except Exception as exc:                          # noqa: BLE001 - a window in the wrong place is not a failed restart
        event("moved_right_failed", why=repr(exc)[:200])


REPORT_ONCE = {"dialog": "SW_DIALOG", "hung_not_touched": "SW_HUNG_NOT_TOUCHED", "multi": "SW_MULTI",
               "fault_wait": "SW_FAULT_WAIT"}
MINUTE_S = 55                # two 30 s passes


def step(tr: Tracker, settings: dict, last: dict, act: bool) -> Verdict | None:
    now = time.time()
    f = gather(tr, now)
    if f is None:
        return None
    if len(f.procs) == 1 and now - last.get("minute", 0) >= MINUTE_S:
        last["minute"], pid = now, int(f.procs[0]["pid"])
        for job in (log_usage, watch_event_1000):
            try:
                job(pid)
            except Exception as exc:              # noqa: BLE001 - a missing row never stops the watch
                if last.get("usage_error") != repr(exc):
                    last["usage_error"] = repr(exc)
                    log_line("SW_WATCHDOG_ERROR", f"{job.__name__}: {exc!r}"[:300])
        f.fault = read_fault(pid)
    if f.fault and f.procs and f.procs[0].get("responding", True):
        f.docs = read_docs(settings["sw_python"])
    v = classify(f)
    if v.kind == "suspect":
        f.com_ok = com_probe(settings["sw_python"])
        v = classify(f)
    if v.kind in REPORT_ONCE and last.get("kind") != v.kind:
        log_line(REPORT_ONCE[v.kind], v.why)
    if v.acts:
        if act:
            restart(f, v, settings)
            tr.update(None, now)
        elif last.get("kind") != v.kind:
            log_line("SW_WOULD_RESTART", f"(dry run) {v.why}")
    last["kind"] = v.kind
    return v


def heartbeat(mode: str) -> None:
    with open(os.path.join(STATE, f"sw_watchdog.{mode}.alive.json"), "w", encoding="utf-8", newline="\n") as fh:
        json.dump({"pid": os.getpid(), "t": time.time()}, fh)


def alive(mode: str = "local") -> bool:
    try:
        path = os.path.join(STATE, f"sw_watchdog.{mode}.alive.json")
        return time.time() - os.path.getmtime(path) < HEARTBEAT_STALE_S
    except OSError:
        return False


def ensure_running(python: str | None = None, mode: str = "loop") -> bool:
    """For run2.py (at run start, and each scheduler pass if cheap) or start_run.ps1: start `sw_watchdog.py loop`
    detached unless a live heartbeat exists. Returns True when it started one."""
    if alive("local" if mode == "loop" else "winder"):
        return False
    flags = 0
    for name in ("DETACHED_PROCESS", "CREATE_NEW_PROCESS_GROUP", "CREATE_NO_WINDOW"):
        flags |= getattr(subprocess, name, 0)
    subprocess.Popen([python or sys.executable, "-I", os.path.abspath(__file__), mode], creationflags=flags,
                     stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, close_fds=True)
    return True


def loop(act: bool) -> int:
    if alive("local"):
        print("sw_watchdog: another loop is alive (heartbeat fresh); not starting a second one", file=sys.stderr)
        return 1
    settings, tr, last = _settings(), Tracker(), {}
    log_line("SW_WATCHDOG_START", f"pid {os.getpid()}, {'acting' if act else 'dry run'}")
    while not os.path.exists(os.path.join(STATE, "STOP_WATCHDOG")):
        heartbeat("local")
        try:
            step(tr, settings, last, act)
        except Exception as exc:                  # noqa: BLE001 - a watchdog keeps watching
            log_line("SW_WATCHDOG_ERROR", repr(exc)[:300])
        time.sleep(POLL_S)
    return 0


def winder_loop(every_s: int = 120) -> int:
    """Read-only: ping Winder's SolidWorks through winder_sw.py; WINDER_SW_DOWN / WINDER_SW_UP on a change."""
    settings, up = _settings(), None
    while not os.path.exists(os.path.join(STATE, "STOP_WATCHDOG")):
        heartbeat("winder")
        try:
            p = _run([settings["sw_python"], os.path.join(HERE, "winder_sw.py"), "sw_ping"],
                               capture_output=True, text=True, timeout=120)
            ok, why = p.returncode == 0, (p.stderr or p.stdout or "").strip().splitlines()[-1:] or [""]
        except Exception as exc:                  # noqa: BLE001
            ok, why = False, [repr(exc)]
        if ok != up:
            log_line("WINDER_SW_UP" if ok else "WINDER_SW_DOWN", "" if ok else why[0][:200])
            up = ok
        time.sleep(every_s)
    return 0


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("mode", choices=["loop", "once", "ensure", "winder"])
    ap.add_argument("--dry-run", action="store_true", help="loop: report verdicts, never kill or start")
    a = ap.parse_args(argv)
    os.makedirs(STATE, exist_ok=True)
    if a.mode == "loop":
        return loop(act=not a.dry_run)
    if a.mode == "winder":
        return winder_loop()
    if a.mode == "ensure":
        print("started" if ensure_running() else "already running")
        return 0
    tr = Tracker()
    f = gather(tr, time.time())
    if f is None:
        print("sw_watchdog: could not read the processes (PowerShell failed)", file=sys.stderr)
        return 2
    v = classify(f)
    print(json.dumps({"facts": f.__dict__, "verdict": v.kind, "why": v.why}, indent=1, default=str))
    return 0


if __name__ == "__main__":
    sys.exit(main())
