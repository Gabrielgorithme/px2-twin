"""One app server for every headless-browser self-test of the 3D viewer (TWIN-11, 12-04).

Each browser test used to start its own uvicorn and wait for it to warm p2_pick: six servers and six warm-ups (the
build from its disk cache plus about 25 s of shot family each, minutes on a loaded PC) in one run of this folder,
which pushed the targeted run past the orchestrator's 900 s. The pages ask the same server for the same builds, the
server's answers are cached on disk anyway, and no test changes server state, so one session server is equivalent.
The tests' pages, budgets and assertions are unchanged. The server is shut down with its whole process tree.
"""

from __future__ import annotations

import socket
import subprocess
import sys
from pathlib import Path

import pytest

from px2_twin.twin.defaults import DEFAULT_BUILD

REPO = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(Path(__file__).resolve().parent / "checks"))
from headless_dump import WARM_TIMEOUT_S, kill_tree, wait_build, wait_toy_pack  # noqa: E402


@pytest.fixture(scope="session")
def twin_server():
    """Base URL of a running app server whose default build (p2_sized since TWIN-FIX3) and p2_pick, which the tests
    name, are warm, and the default build's lever pack (Play) is baked."""
    with socket.socket() as s:
        s.bind(("127.0.0.1", 0))
        port = s.getsockname()[1]
    base = f"http://127.0.0.1:{port}"
    srv = subprocess.Popen([sys.executable, "-m", "uvicorn", "px2_twin.api.server:app", "--host", "127.0.0.1",
                            "--port", str(port)], cwd=str(REPO), stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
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

