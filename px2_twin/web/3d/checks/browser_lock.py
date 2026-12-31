"""BROWSER-LOCK (12-10): one headless browser at a time, machine-wide.

Why: on 12-10 three workers, the merge check and the background full suite ran 3 to 5 headless Edge instances at once,
each rendering WebGL with SwiftShader on the CPU. Every test's clock started at its own launch, so each paid for the
others' CPU and the FE self-test's 600 s page wait ran out (VIEW-MESH, GPU-2, GPU-3 sent back). Here every browser
launch of the harness waits its turn first; no wait, timeout or threshold changes, the clocks simply start after the
turn comes, on the CPU they were calibrated on.

    from browser_lock import browser_lock
    with browser_lock("test_va_black"):
        ...start the browser, use it, close it...

- Cross-process and machine-wide: an OS file lock (``msvcrt.locking`` on Windows, ``fcntl.flock`` elsewhere) on
  ``$PX2_BROWSER_LOCK`` if set, else ``<tempfile.gettempdir()>/px2_browser.lock``: every worktree run by the same user
  shares it.
- Released by the OS if the holder dies (a crashed or killed test never blocks the others).
- Re-entrant within one process: a holder that starts a second browser does not deadlock (a depth count).
- ``PX2_BROWSER_LOCK=off`` disables it (one-off solo runs).
- Logs one stdout line per acquire, ``browser lock: waited N s``, and one per release with the hold time; the same
  lines go to ``<lock file>.log`` beside the lock (pytest captures stdout; the log shows waits across all runs).
- Waits without limit: the holder's own waits (page waits, dump timeouts) bound how long it holds the lock.
- Merge priority (audit P-E, 12-21): a waiter run with ``PX2_BROWSER_PRIORITY=1`` (run2 sets it for the merge's
  tests) puts a marker in ``<lock file>.prio/`` while it waits; other waiters do not take the lock while a live
  marker is there, so the merge goes next. A marker is itself OS-locked by its waiter: a dead waiter's marker is free
  and ignored. The holder is never interrupted.
- Several browsers at once (12-30, for a PC with many cores and a large graphics card): ``PX2_BROWSER_SLOTS=N`` (run2
  sets it from its ``suite_browser_shards``) lets N holders in: the lock file above is slot 0, ``<lock file>.s1`` ...
  the others, and a waiter takes the first free one. Unset or 1: one browser at a time, as described above.
- The frame-time tests stay alone whatever N is (``ALONE``): they take every slot, so no other browser of the harness
  runs beside them.
"""

from __future__ import annotations

import itertools
import os
import sys
import tempfile
import threading
import time
from pathlib import Path

ENV = "PX2_BROWSER_LOCK"
PRIORITY_ENV = "PX2_BROWSER_PRIORITY"
SLOTS_ENV = "PX2_BROWSER_SLOTS"
MAX_SLOTS = 8
ALONE = ("test_perf.py", "test_toy_perf.py", "perf_real", "toy_perf_real")  # test files, or labels of the scripts
POLL_S = 0.25
LOG_MAX_BYTES = 1_000_000

_mutex = threading.Lock()   # guards the per-process state below
_depth = 0                  # re-entrancy count of this process
_fh = None                  # the open lock file while this process holds the lock
_more: list = []            # the other slots' open files, held by a test that runs alone
_marks = itertools.count()  # part of a marker's name: the clock can give two markers the same time


def lock_path() -> Path | None:
    """The lock file, or None when the lock is off."""
    v = os.environ.get(ENV, "").strip()
    if v.lower() == "off":
        return None
    return Path(v) if v else Path(tempfile.gettempdir()) / "px2_browser.lock"


def slots() -> int:
    """How many browsers may run at once (``PX2_BROWSER_SLOTS``, 1 when unset or unreadable)."""
    try:
        return max(1, min(MAX_SLOTS, int(os.environ.get(SLOTS_ENV) or 1)))
    except ValueError:
        return 1


def slot_path(path: Path, i: int) -> Path:
    return path if i == 0 else path.with_name(f"{path.name}.s{i}")


def runs_alone(label: str) -> bool:
    """The holder times frames: its test file or its label is in ``ALONE``."""
    test_file = os.environ.get("PYTEST_CURRENT_TEST", "").split("::")[0].replace("\\", "/").rsplit("/", 1)[-1]
    return test_file in ALONE or label in ALONE


def _try_lock(fh) -> bool:
    fh.seek(0)
    if sys.platform == "win32":
        import msvcrt
        try:
            msvcrt.locking(fh.fileno(), msvcrt.LK_NBLCK, 1)
            return True
        except OSError:
            return False
    import fcntl
    try:
        fcntl.flock(fh.fileno(), fcntl.LOCK_EX | fcntl.LOCK_NB)
        return True
    except OSError:
        return False


def _unlock(fh) -> None:
    fh.seek(0)
    if sys.platform == "win32":
        import msvcrt
        msvcrt.locking(fh.fileno(), msvcrt.LK_UNLCK, 1)
    else:
        import fcntl
        fcntl.flock(fh.fileno(), fcntl.LOCK_UN)


def _log(path: Path | None, line: str) -> None:
    print(line, flush=True)
    if path is None:
        return
    try:
        log = path.with_name(path.name + ".log")
        if log.exists() and log.stat().st_size > LOG_MAX_BYTES:
            log.replace(log.with_name(log.name + ".old"))
        with open(log, "a", encoding="utf-8", newline="\n") as f:
            f.write(f"{time.strftime('%Y-%m-%d %H:%M:%S')} pid={os.getpid()} {line}\n")
    except OSError:
        pass  # the log is a convenience; never fail a test over it


def prio_dir(path: Path) -> Path:
    return path.with_name(path.name + ".prio")


class PriorityMark:
    """A priority waiter's marker: a file in ``prio_dir`` held OS-locked while it waits."""

    def __init__(self, path: Path):
        d = prio_dir(path)
        d.mkdir(parents=True, exist_ok=True)
        self.file = d / f"{os.getpid()}-{threading.get_ident()}-{time.time_ns()}-{next(_marks)}.mk"
        self._fh = open(self.file, "a+b")
        if not _try_lock(self._fh):  # a fresh, unique file: cannot be held by anyone else
            self._fh.close()
            raise OSError(f"cannot lock {self.file}")

    def remove(self) -> None:
        if self._fh is None:
            return
        try:
            _unlock(self._fh)
        finally:
            self._fh.close()
            self._fh = None
        try:
            self.file.unlink()
        except OSError:
            pass


def priority_waiting(path: Path) -> bool:
    """True when a live priority waiter's marker is in ``prio_dir(path)``. Dead waiters' markers are removed."""
    d = prio_dir(path)
    try:
        marks = list(d.glob("*.mk"))
    except OSError:
        return False
    live = False
    for m in marks:
        try:
            fh = open(m, "a+b")
        except OSError:
            live = True  # being created or removed right now: count it
            continue
        try:
            if _try_lock(fh):  # nobody holds it: its waiter died
                _unlock(fh)
                fh.close()
                fh = None
                try:
                    m.unlink()
                except OSError:
                    pass
            else:
                live = True
        finally:
            if fh is not None:
                fh.close()
    return live


class BrowserLock:
    """One acquire/release pair. ``release`` is idempotent, so a ``close()`` called twice is harmless."""

    def __init__(self, label: str = ""):
        test = os.environ.get("PYTEST_CURRENT_TEST", "").split(" ")[0]  # which test waited, in the log
        self.label = " ".join(x for x in (label, test) if x)
        self.alone = runs_alone(label)
        self.held = False
        self.waited_s = 0.0
        self._t_acq = 0.0
        self._path: Path | None = None

    def _tag(self) -> str:
        return f" ({self.label})" if self.label else ""

    def acquire(self) -> "BrowserLock":
        global _depth, _fh, _more
        if self.held:
            return self
        self._path = lock_path()
        if self._path is None:
            _log(None, f"browser lock: off{self._tag()}")
            return self
        with _mutex:
            if _depth > 0:  # this process already holds it: re-enter
                _depth += 1
                self.held = True
                self._t_acq = time.time()
                _log(self._path, f"browser lock: waited 0 s, re-entered (depth {_depth}){self._tag()}")
                return self
        t0 = time.time()
        self._path.parent.mkdir(parents=True, exist_ok=True)
        # with several slots a frame-time test asks new browsers to let it go first; the running ones finish
        prio = os.environ.get(PRIORITY_ENV) == "1" or (self.alone and slots() > 1)
        mark = PriorityMark(self._path) if prio else None
        files = [open(slot_path(self._path, i), "a+b") for i in range(1 if self.alone else slots())]
        more: list = []
        try:
            # a priority waiter tries at once; the others first let any live priority waiter go
            fh = None
            while fh is None:
                if prio or not priority_waiting(self._path):
                    fh = next((f for f in files if _try_lock(f)), None)
                if fh is None:
                    time.sleep(POLL_S)
            if self.alone:  # then every other slot, in order: two such waiters cannot block each other
                for i in range(1, MAX_SLOTS):
                    more.append(open(slot_path(self._path, i), "a+b"))
                    while not _try_lock(more[-1]):
                        time.sleep(POLL_S)
        except BaseException:
            for f in files + more:  # closing a file frees its lock
                f.close()
            raise
        finally:
            if mark is not None:
                mark.remove()
        for f in files:
            if f is not fh:
                f.close()
        with _mutex:
            _fh, _more, _depth = fh, more, 1
        self.held = True
        self._t_acq = time.time()
        self.waited_s = self._t_acq - t0
        _log(self._path, f"browser lock: waited {self.waited_s:.0f} s{' (priority)' if prio else ''}{self._tag()}")
        return self

    def release(self) -> None:
        global _depth, _fh, _more
        if not self.held:
            return
        self.held = False
        with _mutex:
            _depth -= 1
            fh, more = (_fh, _more) if _depth == 0 else (None, [])
            if fh is not None:
                _fh, _more = None, []
        # logged before the unlock, so the log's order is the lock's order
        _log(self._path, f"browser lock: released after {time.time() - self._t_acq:.0f} s held{self._tag()}")
        for f in [*reversed(more), fh]:
            if f is not None:
                try:
                    _unlock(f)
                finally:
                    f.close()

    def __enter__(self) -> "BrowserLock":
        return self.acquire()

    def __exit__(self, *exc) -> bool:
        self.release()
        return False


def browser_lock(label: str = "") -> BrowserLock:
    """A context manager (or ``.acquire()`` / ``.release()``) around one browser's life."""
    return BrowserLock(label)


if __name__ == "__main__":  # used by test_browser_lock.py: take the lock, hold it argv[1] seconds (or, with "stdin",
    # until stdin closes), then exit
    hold = sys.argv[1] if len(sys.argv) > 1 else "1"
    print("TRYING", flush=True)
    with browser_lock("selftest"):
        print("HELD", flush=True)
        if hold == "stdin":
            sys.stdin.read()
        else:
            time.sleep(float(hold))
