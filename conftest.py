"""Repository-wide pytest hook.

One job: the engine-node sharing of a suite run (px2_twin/core/node_cache.py, on only when run2.py sets
PX2_TWIN_NODE_CACHE) is switched off for every test file that patches anything. A test that changes a sim's
internals (a step size, a tolerance, a function) must get a result computed with that change, never a node another
test computed without it. The rule is by file and by text, on purpose: it is simple, it errs on the side of
computing, and it also covers a module-scoped fixture first built inside a patching test.

Writing a test that changes sim internals: use pytest's patching fixture (node_cache.PATCH_WORDS lists the words
that mark a file; tests/test_node_cache.py checks the rule).
"""

from __future__ import annotations

import pytest

from px2_twin.core import node_cache


@pytest.hookimpl(hookwrapper=True, tryfirst=True)
def pytest_runtest_protocol(item, nextitem):
    node_cache.set_enabled(not node_cache.file_patches(str(item.path)))
    try:
        yield
    finally:
        node_cache.set_enabled(True)
