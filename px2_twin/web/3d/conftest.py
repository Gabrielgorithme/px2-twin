"""One app server for every headless-browser self-test of the 3D viewer (TWIN-11, 12-04).

Each browser test used to start its own uvicorn and wait for it to warm p2_pick: six servers and six warm-ups (the
build from its disk cache plus about 25 s of shot family each, minutes on a loaded PC) in one run of this folder,
which pushed the targeted run past the orchestrator's 900 s. The pages ask the same server for the same builds, the
server's answers are cached on disk anyway, and no test changes server state, so one session server is equivalent.
The tests' pages, budgets and assertions are unchanged. The server is shut down with its whole process tree.

TOY-SHELL-FIX (12-17): Play fetches the build's cocking and lever toy packs, baked once per build key and cached
beside the build. The lever bake alone took 395 s cold (measured on the merged branch, idle-ish PC; 337 to 2419 s in
the worktrees' caches), longer than the toy tests' Play waits (120 s, 300 s), which time Play turning on (about 9 s
warm). The full suite bakes it earlier (sims/toy_dynamics/test_lever_model.py, same cache folder); a targeted run of
the toy browser tests did not, so it went red on every cold cache. ``_toy_packs_warm`` asks the session server for
both packs once, before the first test_toy_* browser test, as wait_build does for the builds (and warm_run for a
solve): the waits keep timing the page, not a cold bake. No wait, budget or assertion changed.
"""

from __future__ import annotations

import socket
import subprocess
import sys
import time
import urllib.request
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

import pytest

from px2_twin.twin.defaults import DEFAULT_BUILD

REPO = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(Path(__file__).resolve().parent / "checks"))
from headless_dump import WARM_TIMEOUT_S, kill_tree, server_env, wait_build, wait_toy_pack  # noqa: E402


@pytest.fixture(scope="session")
def twin_server():
    """Base URL of a running app server whose default build (p2_sized since TWIN-FIX3) and p2_pick, which the tests
    name, are warm, and the default build's lever pack (Play) is baked."""
    with socket.socket() as s:
        s.bind(("127.0.0.1", 0))
        port = s.getsockname()[1]
    base = f"http://127.0.0.1:{port}"
    srv = subprocess.Popen([sys.executable, "-m", "uvicorn", "px2_twin.api.server:app", "--host", "127.0.0.1",
                            "--port", str(port)], cwd=str(REPO), env=server_env(REPO),  # the run's shared build cache
                           stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    try:
        wait_build(base, DEFAULT_BUILD, WARM_TIMEOUT_S, srv)  # the server warms its default in the background at start (TWIN-6)
        wait_build(base, "p2_pick", WARM_TIMEOUT_S, srv)  # the pages the tests open name p2_pick
        # TOY-PLAY-FIX: Play needs the default build's packs, baked once per build by the server's warm-up (minutes
        # after a code change); the Play tests' page limits are for the page, as warm_run does for a cold solve
        from px2_twin.api.toy_bake import BACKGROUND_PARTS

        for part in BACKGROUND_PARTS:  # (baked side by side: after the first, each wait is what is left of its bake)
            wait_toy_pack(base, DEFAULT_BUILD, part, srv=srv)
        yield base
    finally:
        kill_tree(srv)


# TRIG-INSERT (12-21): test_play_trigger.py and test_play_shot.py re-export test_toy_trigger.py::test_play_trigger and
# test_toy_shot.py::test_play_shot under the file names a targeted list gives. A folder or suite run skips them (pytest
# never applies collect_ignore to a file named on the command line), and when both a re-export and its original are
# collected, the second copy of the same test function is dropped: a browser test never runs twice.
collect_ignore = ["test_play_trigger.py", "test_play_shot.py"]


def pytest_collection_modifyitems(config, items):
    seen, keep, drop = set(), [], []
    for it in items:
        fn = getattr(it, "function", None)
        key = (getattr(fn, "__module__", None), getattr(fn, "__qualname__", None), getattr(it, "_genid", None), it.name) if fn else None
        if key is not None and key in seen:
            drop.append(it)
            continue
        if key is not None:
            seen.add(key)
        keep.append(it)
    if drop:
        config.hook.pytest_deselected(items=drop)
        items[:] = keep


TOY_PACK_PARTS = ("cocking", "lever", "latch")  # what toy/mode.js enterPlay() fetches (latch since TOY-LATCH)
TOY_PACK_TIMEOUT_S = 3600.0  # a cold lever bake: 2419 s was the slowest seen on a loaded PC (a warm-up, not a budget)
_toy_warm: dict[str, float] = {}


def _get_pack(base: str, part: str) -> float:
    t0 = time.time()
    with urllib.request.urlopen(f"{base}/api/twin/toy_pack?build={DEFAULT_BUILD}&part={part}",
                                timeout=TOY_PACK_TIMEOUT_S) as r:
        if r.status != 200:
            raise RuntimeError(f"toy pack {part}: HTTP {r.status}")
        r.read()
    return time.time() - t0


@pytest.fixture(autouse=True)
def _toy_packs_warm(request):
    """Before the first test_toy_* test that uses the session server: its default build's toy packs, baked (or read from
    the cache) by the server itself, so Play's first fetch reads the cached file."""
    if request.path.name.startswith(("test_toy_", "test_play_")) and "twin_server" in request.fixturenames and not _toy_warm:
        base = request.getfixturevalue("twin_server")
        with ThreadPoolExecutor(len(TOY_PACK_PARTS)) as ex:
            took = dict(zip(TOY_PACK_PARTS, ex.map(lambda p: _get_pack(base, p), TOY_PACK_PARTS)))
        _toy_warm.update(took)
        print("toy packs warm: " + ", ".join(f"{k} {v:.0f} s" for k, v in took.items()))
    yield
