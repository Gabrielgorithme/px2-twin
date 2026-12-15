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
"""

from __future__ import annotations

import os

import pytest

from px2_twin.core import node_cache


@pytest.hookimpl(hookwrapper=True, tryfirst=True)
def pytest_runtest_protocol(item, nextitem):
    node_cache.set_enabled(not node_cache.file_patches(str(item.path)))
    try:
        yield
    finally:
        node_cache.set_enabled(True)


SLOW_LIST = os.path.join(os.path.dirname(os.path.abspath(__file__)), "tests", "slow_tests.txt")


def slow_ids(path: str = SLOW_LIST) -> set[str]:
    """Node ids (or file paths) from slow_tests.txt: one per line, `#` starts a comment."""
    try:
        with open(path, encoding="utf-8") as fh:
            rows = [ln.split("#", 1)[0].strip() for ln in fh]
    except OSError:
        return set()
    return {r.replace("\\", "/") for r in rows if r}


def pytest_configure(config):
    config.addinivalue_line("markers", "slow: long test; skipped by the merge train's quick runs (tests/slow_tests.txt)")


def pytest_collection_modifyitems(config, items):
    ids = slow_ids()
    extra = os.environ.get("PX2_SLOW_EXTRA")     # the run's own list of newer slow tests (run2.py, merge_quick_budget_s)
    if extra:
        ids |= slow_ids(extra)
    if not ids:
        return
    for item in items:
        nid = item.nodeid.replace("\\", "/")
        base = nid.split("[", 1)[0]
        if nid in ids or base in ids or nid.split("::", 1)[0] in ids:
            item.add_marker(pytest.mark.slow)
