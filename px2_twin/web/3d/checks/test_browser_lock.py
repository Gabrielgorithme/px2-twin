"""BROWSER-LOCK: the machine-wide browser lock, without a browser (subprocesses hold it on a private lock file)."""

from __future__ import annotations

import os
import subprocess
import sys
import time
from pathlib import Path

import pytest

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))

import browser_lock as bl  # noqa: E402

HELPER = str(HERE / "browser_lock.py")
PROBE = ("import sys; sys.path.insert(0, sys.argv[1]); import browser_lock as bl; "
         "fh = open(bl.lock_path(), 'a+b'); print('FREE' if bl._try_lock(fh) else 'BUSY')")


@pytest.fixture(autouse=True)
def _one_browser_at_a_time(monkeypatch):
    """The tests below are about the lock with one slot and no merge priority, also in a suite that run2 gives several
    slots or, for a merge, the priority; the tests of the slots and of the priority set their own."""
    monkeypatch.delenv(bl.SLOTS_ENV, raising=False)
    monkeypatch.delenv(bl.PRIORITY_ENV, raising=False)


def _env(lock: Path | str) -> dict:
    return {**os.environ, bl.ENV: str(lock)}


def _start(lock: Path, hold: str) -> subprocess.Popen:
    return subprocess.Popen([sys.executable, HELPER, hold], env=_env(lock), stdin=subprocess.PIPE,
                            stdout=subprocess.PIPE, text=True)


def _read_until(p: subprocess.Popen, word: str) -> list[str]:
    lines = []
    while True:
        ln = p.stdout.readline()
        if not ln:
            p.kill()
            raise AssertionError(f"{word} never printed: {lines}")
        lines.append(ln.rstrip())
        if ln.strip() == word:
            return lines


def _holder(lock: Path, hold: str) -> subprocess.Popen:
    """A subprocess that takes the lock and holds it (``hold`` s, or until its stdin closes). Returns once it holds."""
    p = _start(lock, hold)
    _read_until(p, "HELD")
    return p


def _probe(lock: Path) -> str:
    return subprocess.run([sys.executable, "-c", PROBE, str(HERE)], env=_env(lock), capture_output=True, text=True,
                          timeout=60).stdout.strip()


def test_second_process_waits_for_the_first(tmp_path):
    lock = tmp_path / "px2_browser.lock"
    a = _holder(lock, "stdin")
    b = _start(lock, "0")
    try:
        _read_until(b, "TRYING")  # B is about to ask for the lock
        time.sleep(2.0)
        assert b.poll() is None  # B, holding for 0 s, would have exited had it got the lock
        a.stdin.close()  # A releases
        b_lines = _read_until(b, "HELD")
        b_rest, _ = b.communicate(timeout=30)
        a.wait(30)
    finally:
        for p in (a, b):
            if p.poll() is None:
                p.kill()
    assert a.returncode == 0 and b.returncode == 0
    waited = [ln for ln in b_lines if ln.startswith("browser lock: waited")]
    assert waited and float(waited[0].split()[3]) >= 1.0, b_lines  # B waited at least the 2 s A still held it
    log = [ln.split(" ", 3)[2:] for ln in (tmp_path / "px2_browser.lock.log").read_text(encoding="utf-8").splitlines()]
    order = [(pid, msg.split()[2]) for pid, msg in log]
    p1, p2 = order[0][0], order[2][0]  # (the venv's python.exe is a launcher: its child's pid is not a.pid)
    assert p1 != p2 and order == [(p1, "waited"), (p1, "released"), (p2, "waited"), (p2, "released")], order


def test_killed_holder_frees_the_lock(tmp_path, monkeypatch):
    lock = tmp_path / "px2_browser.lock"
    a = _holder(lock, "120")
    assert _probe(lock) == "BUSY"
    a.kill()
    a.wait(30)
    monkeypatch.setenv(bl.ENV, str(lock))
    t0 = time.time()
    with bl.browser_lock("after kill") as lk:
        assert lk.held
    assert time.time() - t0 < 10.0


def test_reentrant_in_one_process(tmp_path, monkeypatch, capsys):
    lock = tmp_path / "px2_browser.lock"
    monkeypatch.setenv(bl.ENV, str(lock))
    with bl.browser_lock("outer") as outer:
        with bl.browser_lock("inner") as inner:  # would deadlock if not re-entrant
            assert outer.held and inner.held and bl._depth == 2
        assert bl._depth == 1
        assert _probe(lock) == "BUSY"  # the outer hold still blocks other processes
    assert bl._depth == 0 and bl._fh is None
    assert _probe(lock) == "FREE"
    out = capsys.readouterr().out
    assert "re-entered (depth 2) (inner" in out
    lk = bl.browser_lock("twice")
    lk.acquire()
    lk.release()
    lk.release()  # idempotent: a second close() does not unbalance the count
    assert bl._depth == 0


def test_off_disables_it(tmp_path, monkeypatch, capsys):
    lock = tmp_path / "px2_browser.lock"
    a = _holder(lock, "30")
    try:
        monkeypatch.setenv(bl.ENV, "off")
        t0 = time.time()
        with bl.browser_lock("solo") as lk:
            assert not lk.held
        assert time.time() - t0 < 1.0  # did not wait for the holder
        assert "browser lock: off (solo" in capsys.readouterr().out
    finally:
        a.kill()
        a.wait(30)


def test_default_path_is_shared_temp(monkeypatch):
    monkeypatch.delenv(bl.ENV, raising=False)
    import tempfile
    assert bl.lock_path() == Path(tempfile.gettempdir()) / "px2_browser.lock"


def test_priority_marker_is_live_while_held_and_stale_after(tmp_path):
    lock = tmp_path / "px2_browser.lock"
    assert bl.priority_waiting(lock) is False
    mark = bl.PriorityMark(lock)
    assert bl.priority_waiting(lock) is True
    mark.remove()
    assert bl.priority_waiting(lock) is False and not list(bl.prio_dir(lock).glob("*.mk"))
    # a marker nobody holds (its waiter died) is ignored and cleaned up
    (bl.prio_dir(lock) / "123-dead.mk").write_bytes(b"")
    assert bl.priority_waiting(lock) is False and not list(bl.prio_dir(lock).glob("*.mk"))


def test_ordinary_waiter_lets_a_priority_waiter_go_first(tmp_path, monkeypatch):
    import threading

    lock = tmp_path / "px2_browser.lock"
    monkeypatch.setenv(bl.ENV, str(lock))
    monkeypatch.delenv(bl.PRIORITY_ENV, raising=False)
    mark = bl.PriorityMark(lock)  # a priority waiter is waiting (the lock itself is free)
    got = threading.Event()
    lk = bl.browser_lock("ordinary")

    def run():
        lk.acquire()
        got.set()

    t = threading.Thread(target=run, daemon=True)
    t.start()
    try:
        assert not got.wait(1.5), "an ordinary waiter took the lock while a priority waiter was waiting"
        mark.remove()
        assert got.wait(10), "the ordinary waiter never got the free lock"
    finally:
        mark.remove()
        t.join(10)
        lk.release()
    assert bl._depth == 0


def test_priority_waiter_does_not_defer_and_cleans_its_marker(tmp_path, monkeypatch, capsys):
    lock = tmp_path / "px2_browser.lock"
    monkeypatch.setenv(bl.ENV, str(lock))
    monkeypatch.setenv(bl.PRIORITY_ENV, "1")
    other = bl.PriorityMark(lock)  # another priority waiter: they compete, neither defers
    try:
        t0 = time.time()
        with bl.browser_lock("merge") as lk:
            assert lk.held
        assert time.time() - t0 < 5.0
    finally:
        other.remove()
    assert not list(bl.prio_dir(lock).glob("*.mk"))
    assert "waited 0 s (priority) (merge" in capsys.readouterr().out


def _slot_env(lock: Path, n: int, test: str = "") -> dict:
    return {**_env(lock), bl.SLOTS_ENV: str(n), "PYTEST_CURRENT_TEST": test}


def _held(lock: Path, n: int, test: str = "") -> subprocess.Popen:
    p = subprocess.Popen([sys.executable, HELPER, "stdin"], env=_slot_env(lock, n, test), stdin=subprocess.PIPE,
                         stdout=subprocess.PIPE, text=True)
    _read_until(p, "TRYING")
    return p


def _holds_within(p: subprocess.Popen, seconds: float) -> bool:
    import threading

    got = threading.Event()

    def read():
        for ln in p.stdout:
            if ln.strip() == "HELD":
                got.set()

    threading.Thread(target=read, daemon=True).start()
    p.got = got  # asked again later: the reader goes on waiting
    return got.wait(seconds)


def test_slots_let_that_many_browsers_run_and_no_more(tmp_path):
    lock = tmp_path / "px2_browser.lock"
    ps = []
    try:
        for want in (True, True, False):
            ps.append(_held(lock, 2))
            assert _holds_within(ps[-1], 20 if want else 2) is want, len(ps)
        ps[0].stdin.close()  # one slot is free again: the third gets it
        assert ps[2].got.wait(20)
    finally:
        for p in ps:
            p.kill()
            p.wait(30)


def test_a_frame_time_test_runs_alone_whatever_the_slots(tmp_path):
    lock = tmp_path / "px2_browser.lock"
    ps = []
    try:
        ps.append(_held(lock, 4))
        assert _holds_within(ps[0], 20)
        ps.append(_held(lock, 4, "px2_twin/web/3d/test_perf.py::test_perf_harness_desktop_and_phone (call)"))
        assert not _holds_within(ps[1], 2), "a frame-time test started beside another browser"
        ps.append(_held(lock, 4))
        assert not _holds_within(ps[2], 2), "a new browser went past the waiting frame-time test"
        ps[0].stdin.close()
        assert ps[1].got.wait(20)
        assert not ps[2].got.wait(2), "a browser started beside the frame-time test"
        ps[1].stdin.close()
        assert ps[2].got.wait(20)
    finally:
        for p in ps:
            p.kill()
            p.wait(30)


def test_slots_default_to_one_browser(monkeypatch):
    for v, n in ((None, 1), ("", 1), ("x", 1), ("0", 1), ("3", 3), ("99", bl.MAX_SLOTS)):
        monkeypatch.delenv(bl.SLOTS_ENV, raising=False)
        if v is not None:
            monkeypatch.setenv(bl.SLOTS_ENV, v)
        assert bl.slots() == n, v
