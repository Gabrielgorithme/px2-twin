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
from headless_dump import WARM_TIMEOUT_S, kill_tree, server_env, wait_build, wait_toy_pack, warm_page  # noqa: E402


@pytest.fixture(scope="session")
def twin_server():
    """Base URL of a running app server whose default build (p2_sized since TWIN-FIX3) and p2_pick, which the tests
    name, are warm. The toy packs (Play) are waited for by ``_toy_packs_warm``, only before a test that uses them
    (audit P-D 12-21: every browser test waited for all five bakes, up to ~25 min on a cold key)."""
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
        _servers[base] = srv
        yield base
    finally:
        kill_tree(srv)


_servers: dict[str, subprocess.Popen] = {}  # base URL -> the session server's process (for wait_toy_pack)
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


def uses_toy_packs(request) -> bool:
    """A test uses the toy packs (Play) when its file is a test_toy_* file or its module sets USES_TOY_PACKS = True."""
    return request.path.name.startswith("test_toy_") or bool(getattr(request.module, "USES_TOY_PACKS", False))


_pages_warm: set[tuple[str, str]] = set()


@pytest.fixture(autouse=True)
def _page_answers_warm(request):
    """GH-TESTS-GREEN (12-23): before a browser test of a module that names PAGE_BUILDS, the answer each of those pages
    opens with, solved once by the session server (headless_dump.warm_page). As with the toy packs: no wait, budget or
    assertion changed, the page's limits time the page."""
    builds = getattr(request.module, "PAGE_BUILDS", ())
    if builds and "twin_server" in request.fixturenames:
        base = request.getfixturevalue("twin_server")
        for b in builds:
            if (base, b) not in _pages_warm:
                t0 = time.time()
                status = warm_page(base, b)
                _pages_warm.add((base, b))
                print(f"page answer warm: {b} {status}, {time.time() - t0:.0f} s")
    yield


@pytest.fixture(autouse=True)
def _toy_packs_warm(request):
    """Before the first test that uses the toy packs and the session server: the default build's packs, baked (or read
    from the cache) by the server itself, so Play's first fetch reads the cached file. First every pack Play loads
    (``BACKGROUND_PARTS``, baked side by side by the server's warm-up: after the first, each wait is what is left of its
    bake; TOY-PLAY-FIX, moved here from twin_server by audit P-D 12-21), then Play's own three fetched once. The Play
    tests' page limits stay for the page, as warm_run does for a cold solve. No wait, budget or assertion changed."""
    if uses_toy_packs(request) and "twin_server" in request.fixturenames and not _toy_warm:
        base = request.getfixturevalue("twin_server")
        from px2_twin.api.toy_bake import BACKGROUND_PARTS

        for part in BACKGROUND_PARTS:
            wait_toy_pack(base, DEFAULT_BUILD, part, srv=_servers.get(base))
        with ThreadPoolExecutor(len(TOY_PACK_PARTS)) as ex:
            took = dict(zip(TOY_PACK_PARTS, ex.map(lambda p: _get_pack(base, p), TOY_PACK_PARTS)))
        _toy_warm.update(took)
        print("toy packs warm: " + ", ".join(f"{k} {v:.0f} s" for k, v in took.items()))
    yield
