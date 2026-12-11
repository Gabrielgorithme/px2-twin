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
"""

from __future__ import annotations

import os
import sys
import tempfile
import threading
import time
from pathlib import Path

ENV = "PX2_BROWSER_LOCK"
POLL_S = 0.25
LOG_MAX_BYTES = 1_000_000

_mutex = threading.Lock()   # guards the per-process state below
_depth = 0                  # re-entrancy count of this process
_fh = None                  # the open lock file while this process holds the lock


def lock_path() -> Path | None:
    """The lock file, or None when the lock is off."""
    v = os.environ.get(ENV, "").strip()
    if v.lower() == "off":
        return None
    return Path(v) if v else Path(tempfile.gettempdir()) / "px2_browser.lock"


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


class BrowserLock:
    """One acquire/release pair. ``release`` is idempotent, so a ``close()`` called twice is harmless."""

    def __init__(self, label: str = ""):
        test = os.environ.get("PYTEST_CURRENT_TEST", "").split(" ")[0]  # which test waited, in the log
        self.label = " ".join(x for x in (label, test) if x)
        self.held = False
        self.waited_s = 0.0
        self._t_acq = 0.0
        self._path: Path | None = None

    def _tag(self) -> str:
        return f" ({self.label})" if self.label else ""

    def acquire(self) -> "BrowserLock":
        global _depth, _fh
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
        fh = open(self._path, "a+b")
        try:
            while not _try_lock(fh):
                time.sleep(POLL_S)
        except BaseException:
            fh.close()
            raise
        with _mutex:
            _fh, _depth = fh, 1
        self.held = True
        self._t_acq = time.time()
        self.waited_s = self._t_acq - t0
        _log(self._path, f"browser lock: waited {self.waited_s:.0f} s{self._tag()}")
        return self

    def release(self) -> None:
        global _depth, _fh
        if not self.held:
            return
        self.held = False
        with _mutex:
            _depth -= 1
            fh = _fh if _depth == 0 else None
            if fh is not None:
                _fh = None
        # logged before the unlock, so the log's order is the lock's order
        _log(self._path, f"browser lock: released after {time.time() - self._t_acq:.0f} s held{self._tag()}")
        if fh is not None:
            try:
                _unlock(fh)
            finally:
                fh.close()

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
