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

A CalculiX solve on this PC (SOLVE-GUARD, 12-31) goes through wait_for_room: the same two conditions, without the
hold (solves last seconds to minutes) and on its careful peak plus what the solves already running may still ask for.
"""

from __future__ import annotations

import sys
import time

from .case import FEError

COMMIT_FACTOR, COMMIT_RESERVE_GB = 1.2, 4.0
RAM_FACTOR, RAM_RESERVE_GB = 0.5, 1.0
LOCAL_MAX_GB = 6.0
PC_RESERVE_GB = 20.0
CAREFUL_ENV = "PX2_FE_CAREFUL_GB"            # a solve's careful peak, in the environment of its CalculiX process
ROOM_POLL_S = 2.0
ROOM_EXPECTED_S = 900.0                      # waited this long and nothing else solves: the expected peak is enough
ROOM_GIVE_UP_S = 3600.0                      # then an error; under the 3720 s a client gives the queue beyond its solve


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


# ---- a solve on this PC -----------------------------------------------------------------------------------------------
class StartLock:
    """One solve at a time between its look at the memory and the start of its CalculiX, in every process of this
    PC. A Windows mutex: Windows frees it when its owner dies, so a crash blocks nothing. Take and release it in one
    thread. Where there is none (not Windows, or refused) every take succeeds."""

    NAME = "Global\\px2_fe_solve_start"

    def __init__(self):
        self._h, self._held = None, False
        if sys.platform == "win32":
            import ctypes
            from ctypes import wintypes
            k = self._k = ctypes.WinDLL("kernel32", use_last_error=True)
            k.CreateMutexW.argtypes, k.CreateMutexW.restype = [ctypes.c_void_p, wintypes.BOOL, wintypes.LPCWSTR], wintypes.HANDLE
            k.WaitForSingleObject.argtypes, k.WaitForSingleObject.restype = [wintypes.HANDLE, wintypes.DWORD], wintypes.DWORD
            k.ReleaseMutex.argtypes = k.CloseHandle.argtypes = [wintypes.HANDLE]
            self._h = k.CreateMutexW(None, False, self.NAME)

    def take(self, wait_s: float = 5.0) -> bool:
        if self._h and not self._held:
            self._held = self._k.WaitForSingleObject(self._h, int(wait_s * 1000)) in (0x0, 0x80)    # free, or its owner died
            return self._held
        return True

    def release(self) -> None:
        if self._held:
            self._held = False
            self._k.ReleaseMutex(self._h)

    def close(self) -> None:
        self.release()
        if self._h:
            self._k.CloseHandle(self._h)
            self._h = None


def solves_here() -> list[tuple[float | None, float]]:
    """(careful peak GB or None when it gave none, GB it holds now) of each CalculiX running on this PC, whoever started
    it. Read from the processes themselves: nothing is left behind by one that ended or crashed."""
    import psutil
    out = []
    for p in psutil.process_iter(["name"]):
        if not (p.info["name"] or "").lower().startswith("ccx"):
            continue
        careful, held = None, 0.0
        try:
            mi = p.memory_info()
            held = getattr(mi, "pagefile", mi.rss) / 2**30
            careful = float(p.environ()[CAREFUL_ENV])
        except psutil.NoSuchProcess:
            continue
        except (psutil.Error, OSError, KeyError, ValueError):
            pass
        out.append((careful, held))
    return out


def room_for_solve(peak_gb: float, others: list, mem: tuple[float, float] | None) -> tuple[bool, str]:
    """Does a solve of this peak fit now, beside `others` (solves_here())? (answer, reason). The two start conditions,
    on its own peak plus what the others may still take: a solve that has just started holds almost nothing yet."""
    if mem is None:
        return True, "memory unreadable: not gated"
    still = sum(max(0.0, c - held) for c, held in others if c is not None)
    n_ram, n_commit = need_gb(peak_gb + still)
    beside = f" and {still:.1f} GB still to come for {len(others)} running" if others else ""
    return (mem[0] >= n_ram and mem[1] >= n_commit,
            f"needs RAM {n_ram:.1f} / commit {n_commit:.1f} GB (its peak {peak_gb:.1f} GB{beside}), "
            f"free RAM {mem[0]:.1f} / commit {mem[1]:.1f} GB")


def _say(msg: str) -> None:
    print(msg, file=sys.stderr, flush=True)


def wait_for_room(careful_gb: float, expected_gb: float, what: str = "solve", say=_say, sleep=time.sleep,
                  now=time.monotonic) -> StartLock:
    """Block until a solve fits this PC's free memory; returns the start lock, held: release it once CalculiX runs, so
    that the next look counts it. It never waits for good. After ROOM_EXPECTED_S with nothing else solving, the peak it
    is expected to reach is enough (the careful one is 1.6 to 2.7 times that and may never fit a PC in use); after
    ROOM_GIVE_UP_S it raises FEError: a start without room makes other programs on the PC fail, SolidWorks among them."""
    lock, t0, said = StartLock(), now(), None
    try:
        while True:
            waited = now() - t0
            ok, why = False, "another solve is starting"
            if lock.take():
                others, mem = solves_here(), free_memory_gb()
                ok, why = room_for_solve(careful_gb, others, mem)
                if not ok and waited >= ROOM_EXPECTED_S and not others:
                    ok, _ = room_for_solve(expected_gb, others, mem)
                    if ok:
                        say(f"{what}: nothing else solves, starting on its expected peak {expected_gb:.1f} GB ({why})")
                if ok:
                    if said is not None:
                        say(f"{what} starts after {waited:.0f} s of waiting for memory")
                    return lock
                lock.release()
            if waited >= ROOM_GIVE_UP_S:
                raise FEError(f"no room for {what} on this PC after {waited / 60:.0f} min: {why}; "
                              "close programs or let other solves end, or make the solve smaller")
            if said is None or now() - said >= 300.0:
                say(f"{what} waits for memory: {why}")
                said = now()
            sleep(ROOM_POLL_S)
    except BaseException:
        lock.close()
        raise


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
