"""tools/fe/memgate.py: when may a heavy script start on this PC? A rule from the job's own peak, not a fixed window.

Why (audit 12-21, a09 F4): CAD-RESYNC-1220 waited 1.5-2 h for a ">= 8 GB available" window that never came, then
ran in 11 min at a 3.93 GB peak while free RAM stayed 2.9-4.1 GB: Windows paged the idle SolidWorks out (5.2 GB
private, 0.24 GB resident) and free commit never fell below 11.8 GB. Commit is the hard limit (numpy's MemoryError
comes from it); available RAM is soft as long as the rest is idle and can be paged.

The rule, for a job whose peak is `peak_gb` (measured on its last run, or declared by its author):
  * free commit >= 1.2 x peak + 4 GB   (4 GB = mem_guard's alarm line, kept for SolidWorks, sessions and tests);
  * available RAM >= 0.5 x peak + 1 GB (the other half comes from paging out idle memory);
  * peak <= local_max_gb(): installed RAM less PC_RESERVE_GB (20 GB: about 8 for SolidWorks at work, 6 for Windows and
    the sessions, 6 for the tests), never under LOCAL_MAX_GB (6 GB). A 16 GB PC keeps 6 GB (FE-1212's 5.68 GB pass is
    the largest that ran there without trouble; the 9 GB run of 12-05 nearly filled the commit); 32 GB gives 11.7 GB.
Both conditions must hold for `hold_s` (default 60 s) in a row. CAD-RESYNC (3.93 GB) needs 8.7 GB commit and
3.0 GB RAM: it would have started at once. A job whose peak is above 3 GB is `mem_class: heavy` in the task queue (QUEUE.json);
the orchestrator runs at most one heavy task at a time.

    from tools.fe.memgate import wait_for_memory
    wait_for_memory(3.93)                    # blocks until the job fits, or raises FEError after max_wait_s
    python -m tools.fe.memgate 3.93          # the same from a shell; exit 0 = go, 2 = never fits here
"""

from __future__ import annotations

import sys
import time

from .case import FEError

COMMIT_FACTOR, COMMIT_RESERVE_GB = 1.2, 4.0
RAM_FACTOR, RAM_RESERVE_GB = 0.5, 1.0
LOCAL_MAX_GB = 6.0
PC_RESERVE_GB = 20.0


def installed_gb() -> float:
    """This PC's memory as Windows counts it (31.7 on a 32 GB PC); 0 when it cannot be read: the smallest limits."""
    try:
        import psutil
        return psutil.virtual_memory().total / 2**30
    except Exception:
        return 0.0


def beyond_reserve_gb() -> float:
    """What heavy jobs may count on: installed RAM less the reserve; 0 on a PC of 20 GB or less."""
    return max(0.0, installed_gb() - PC_RESERVE_GB)


def local_max_gb() -> float:
    """The most a Python job may take on this PC."""
    return max(LOCAL_MAX_GB, beyond_reserve_gb())


def free_memory_gb() -> tuple[float, float] | None:
    """(available RAM, free commit) in GB, or None when they cannot be read."""
    try:
        import psutil
        vm = psutil.virtual_memory()
        ram = vm.available / 2**30
    except Exception:
        return None
    if sys.platform == "win32":
        try:
            import ctypes

            class MEMORYSTATUSEX(ctypes.Structure):
                _fields_ = [("dwLength", ctypes.c_ulong), ("dwMemoryLoad", ctypes.c_ulong),
                            ("ullTotalPhys", ctypes.c_ulonglong), ("ullAvailPhys", ctypes.c_ulonglong),
                            ("ullTotalPageFile", ctypes.c_ulonglong), ("ullAvailPageFile", ctypes.c_ulonglong),
                            ("ullTotalVirtual", ctypes.c_ulonglong), ("ullAvailVirtual", ctypes.c_ulonglong),
                            ("ullAvailExtendedVirtual", ctypes.c_ulonglong)]
            st = MEMORYSTATUSEX()
            st.dwLength = ctypes.sizeof(MEMORYSTATUSEX)
            if ctypes.windll.kernel32.GlobalMemoryStatusEx(ctypes.byref(st)):
                return ram, st.ullAvailPageFile / 2**30   # "page file" here is the commit limit minus the charge
        except Exception:
            return None
        return None
    try:
        import psutil
        return ram, ram + psutil.swap_memory().free / 2**30
    except Exception:
        return None


def need_gb(peak_gb: float) -> tuple[float, float]:
    """(available RAM, free commit) a job of this peak needs before it starts."""
    p = max(0.0, float(peak_gb))
    return RAM_FACTOR * p + RAM_RESERVE_GB, COMMIT_FACTOR * p + COMMIT_RESERVE_GB


def fits(peak_gb: float, mem: tuple[float, float] | None) -> tuple[bool, str]:
    """Does a job of this peak fit now? (answer, one-line reason). mem = free_memory_gb()."""
    top = local_max_gb()
    if peak_gb > top:
        return False, f"peak {peak_gb:.2f} GB is above {top:.3g} GB: too big for this PC"
    if mem is None:
        return True, "memory unreadable: not gated"
    ram, commit = mem
    n_ram, n_commit = need_gb(peak_gb)
    ok = ram >= n_ram and commit >= n_commit
    return ok, (f"needs RAM {n_ram:.1f} / commit {n_commit:.1f} GB, free RAM {ram:.1f} / commit {commit:.1f} GB"
                + ("" if ok else ": waiting"))


def wait_for_memory(peak_gb: float, max_wait_s: float = 3600.0, hold_s: float = 60.0, poll_s: float = 15.0,
                    read=free_memory_gb, sleep=time.sleep, now=time.monotonic, say=print) -> str:
    """Block until a job of `peak_gb` fits for `hold_s` in a row; return the reason line. Raises FEError when the
    job can never fit here (above local_max_gb()) or after max_wait_s."""
    top = local_max_gb()
    if peak_gb > top:
        raise FEError(f"peak {peak_gb:.2f} GB is above this PC's {top:.3g} GB limit for a Python job: make the job smaller "
                      "(fewer nodes, or cases in batches); if a second PC solves, tools.fe.pyjob runs it there")
    t0 = now()
    ok_since = None
    last_said = -1e9
    while True:
        ok, why = fits(peak_gb, read())
        t = now()
        if ok:
            ok_since = t if ok_since is None else ok_since
            if t - ok_since >= hold_s:
                return why
        else:
            ok_since = None
            if t - last_said >= 300.0:
                say(f"memgate: {why}")
                last_said = t
        if t - t0 > max_wait_s:
            raise FEError(f"memgate: no room for a {peak_gb:.2f} GB job after {max_wait_s / 60:.0f} min ({why})")
        sleep(poll_s)


def main(argv: list[str]) -> int:
    if not argv:
        print(__doc__)
        return 1
    peak = float(argv[0])
    try:
        print(wait_for_memory(peak, max_wait_s=float(argv[1]) if len(argv) > 1 else 3600.0))
    except FEError as exc:
        print(exc)
        return 2
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
