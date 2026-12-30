"""Repository-wide pytest hook.

One job: the engine-node sharing of a suite run (px2_twin/core/node_cache.py, on only when run2.py sets
PX2_TWIN_NODE_CACHE) is switched off for every test file that patches anything. A test that changes a sim's
internals (a step size, a tolerance, a function) must get a result computed with that change, never a node another
test computed without it. The rule is by file and by text, on purpose: it is simple, it errs on the side of
computing, and it also covers a module-scoped fixture first built inside a patching test.

Writing a test that changes sim internals: use pytest's patching fixture (node_cache.PATCH_WORDS lists the words
that mark a file; tests/test_node_cache.py checks the rule).

Second job: the `slow` marker. tests/slow_tests.txt lists the slowest tests (node ids, or a whole file), written by
`python tools/slow_tests.py` from a timed suite run. The merge train runs `-m "not slow"` on affected merges and
runs everything on the periodic full suite, so a slow test still guards main, only less often. Your own targeted
tests always run in full. A test can also carry `@pytest.mark.slow` itself.

A test that checks a part against the CAD by hash is never marked slow, listed or not (12-30): the cam's fatigue test was red
for a day unseen, because its whole file is listed. It is known by its own text (CAD_PIN_WORDS) or by `@pytest.mark.cad_pin`;
its file must name derived.json, which every CAD resync rewrites, so the merge picks the file (tests/test_slow_list.py).

Third job (audit P-E, 2026-12-21): three more sets, each a list beside slow_tests.txt, read the same way; why each test
is in a set, and how to move it back, is in TEST_SETS.md at the repo root.
- `nightly` (tests/nightly_tests.txt): skipped unless PX2_RUN_NIGHTLY=1, `-m` names nightly, or the test is named on
  the command line as file::test. The nightly full run sets PX2_RUN_NIGHTLY=1.
- `smoke_browser` (tests/smoke_browser_tests.txt): the browser smoke set the merge runs for UI, twin and toy branches.
- `load_sensitive` (tests/load_sensitive_tests.txt): timing tests that fail more often on a busy PC; a failure is
  rerun once alone before it counts.
Fourth job: after each test the Windows PATH that gmsh cuts is put back (tools/process_env.py), so a test that uses gmsh
cannot make a later one in the same shard fail to find git.
Sixth job: each test's own seconds go into the JUnit report as the property `own_s`: its time without the set-up of
fixtures that other tests share (module, class, package, session scope), which pytest books on whichever test ran first.
run2.py picks the extra slow list from them.
Fifth job: PX2_TEST_TERSE=1 (set by run2 for worker sessions) trims the output for agents (tools/pytest_terse.py).
"""

from __future__ import annotations

import inspect
import os
import time

import pytest

from px2_twin.core import node_cache
from tools import process_env

pytest_plugins = ["tools.pytest_terse"]  # inert unless PX2_TEST_TERSE=1


@pytest.hookimpl(hookwrapper=True, tryfirst=True)
def pytest_runtest_protocol(item, nextitem):
    node_cache.set_enabled(not node_cache.file_patches(str(item.path)))
    try:
        yield
    finally:
        node_cache.set_enabled(True)
        process_env.restore()


_SHARED = {"depth": 0, "s": 0.0}     # seconds spent setting up shared fixtures so far in this process


@pytest.hookimpl(hookwrapper=True, tryfirst=True)
def pytest_fixture_setup(fixturedef, request):
    if fixturedef.scope == "function":
        yield
        return
    _SHARED["depth"] += 1       # one shared fixture may ask for another while it is set up: counted once
    t0 = time.perf_counter()
    try:
        yield
    finally:
        _SHARED["depth"] -= 1
        if not _SHARED["depth"]:
            _SHARED["s"] += time.perf_counter() - t0


def _own_time(item, last=False):
    """Around one phase of a test: its seconds without shared fixture set-up are added to the test's own time."""
    t0, s0 = time.perf_counter(), _SHARED["s"]
    yield
    item._px2_own_s = getattr(item, "_px2_own_s", 0.0) + time.perf_counter() - t0 - (_SHARED["s"] - s0)
    if last:
        item.user_properties.append(("own_s", f"{max(item._px2_own_s, 0.0):.3f}"))


@pytest.hookimpl(hookwrapper=True, tryfirst=True)
def pytest_runtest_setup(item):
    item._px2_own_s = 0.0
    yield from _own_time(item)


@pytest.hookimpl(hookwrapper=True, tryfirst=True)
def pytest_runtest_call(item):
    yield from _own_time(item)


@pytest.hookimpl(hookwrapper=True, tryfirst=True)
def pytest_runtest_teardown(item, nextitem):
    if nextitem is not None and nextitem.path == item.path:
        yield from _own_time(item, last=True)
    else:       # the last test of a file also takes the shared fixtures down: not its own time
        item.user_properties.append(("own_s", f"{max(getattr(item, '_px2_own_s', 0.0), 0.0):.3f}"))
        yield


SLOW_LIST = os.path.join(os.path.dirname(os.path.abspath(__file__)), "tests", "slow_tests.txt")
_TESTS = os.path.dirname(SLOW_LIST)
SET_LISTS = {  # marker -> list file (TEST_SETS.md says why each test is where it is)
    "nightly": os.path.join(_TESTS, "nightly_tests.txt"),
    "smoke_browser": os.path.join(_TESTS, "smoke_browser_tests.txt"),
    "load_sensitive": os.path.join(_TESTS, "load_sensitive_tests.txt"),
}


def slow_ids(path: str = SLOW_LIST) -> set[str]:
    """Node ids (or file paths) from slow_tests.txt: one per line, `#` starts a comment."""
    try:
        with open(path, encoding="utf-8") as fh:
            rows = [ln.split("#", 1)[0].strip() for ln in fh]
    except OSError:
        return set()
    return {r.replace("\\", "/") for r in rows if r}


CAD_PIN_WORDS = ("derived.json", "load_manifest(")  # the record of each CAD file's hash, and its reader (px2_twin/cad_stale.py)


def cad_pin(item) -> bool:
    """The test ties something to the CAD by hash: by its marker, or its own source names the hash record."""
    if item.get_closest_marker("cad_pin"):
        return True
    try:
        text = inspect.getsource(item.function)
    except (AttributeError, OSError, TypeError):
        return False
    return any(w in text for w in CAD_PIN_WORDS)


def pytest_configure(config):
    config.addinivalue_line("markers", "cad_pin: checks a part against today's CAD; never slow, so every merge that takes its file runs it")
    config.addinivalue_line("markers", "slow: long test; skipped by the merge train's quick runs (tests/slow_tests.txt)")
    config.addinivalue_line("markers", "nightly: runs only in the nightly full run or on an idle PC (tests/nightly_tests.txt)")
    config.addinivalue_line("markers", "smoke_browser: browser smoke set run at merge for UI/twin/toy branches "
                                       "(tests/smoke_browser_tests.txt)")
    config.addinivalue_line("markers", "load_sensitive: timing test that fails more often on a busy PC; rerun once "
                                       "alone before a failure counts (tests/load_sensitive_tests.txt)")


def listed(nodeid: str, ids: set[str]) -> bool:
    """True when the node id, the id without its parameters, or its file is in ``ids``."""
    nid = nodeid.replace("\\", "/")
    return nid in ids or nid.split("[", 1)[0] in ids or nid.split("::", 1)[0] in ids


def _named_on_command_line(config, item) -> bool:
    """The test was asked for by name (path::test[...]), not only through its file or folder."""
    from pathlib import Path

    root = Path(str(config.invocation_params.dir))
    for arg in config.args:
        if "::" not in arg:
            continue
        p, rest = arg.split("::", 1)
        try:
            same = (root / p).resolve() == Path(str(item.path)).resolve()
        except OSError:
            same = False
        if not same:
            continue
        own = item.nodeid.split("::", 1)[1] if "::" in item.nodeid else ""
        if own == rest or own.startswith(rest + "[") or own.startswith(rest + "::"):
            return True
    return False


def nightly_runs(config) -> bool:
    """Nightly tests run in this session: PX2_RUN_NIGHTLY=1, or the -m expression names them."""
    return os.environ.get("PX2_RUN_NIGHTLY") == "1" or "nightly" in (config.getoption("markexpr", "") or "")


def pytest_collection_modifyitems(config, items):
    ids = slow_ids()
    extra = os.environ.get("PX2_SLOW_EXTRA")     # the run's own list of newer slow tests (run2.py, merge_quick_budget_s)
    if extra:
        ids |= slow_ids(extra)
    sets = {name: slow_ids(path) for name, path in SET_LISTS.items()}
    run_nightly = nightly_runs(config)
    skip_nightly = pytest.mark.skip(reason="nightly only (tests/nightly_tests.txt; PX2_RUN_NIGHTLY=1 or name the test to run it)")
    for item in items:
        if ids and listed(item.nodeid, ids) and not cad_pin(item):
            item.add_marker(pytest.mark.slow)
        for name, set_ids in sets.items():
            if set_ids and listed(item.nodeid, set_ids):
                item.add_marker(getattr(pytest.mark, name))
        if not run_nightly and item.get_closest_marker("nightly") and not _named_on_command_line(config, item):
            item.add_marker(skip_nightly)
