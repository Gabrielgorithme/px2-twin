"""Warm a worktree's twin caches (p2_sized, p2_pick, toy packs) through an app server with long limits (HSS-FATIGUE c4; test helper, not part of the twin)."""
import socket, subprocess, sys, time
from pathlib import Path
REPO = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(REPO / "px2_twin/web/3d/checks"))
sys.path.insert(0, str(REPO))
from headless_dump import kill_tree, wait_build, wait_toy_pack
from px2_twin.twin.defaults import DEFAULT_BUILD
from px2_twin.api.toy_bake import BACKGROUND_PARTS
with socket.socket() as s:
    s.bind(("127.0.0.1", 0)); port = s.getsockname()[1]
base = f"http://127.0.0.1:{port}"
srv = subprocess.Popen([sys.executable, "-m", "uvicorn", "px2_twin.api.server:app", "--host", "127.0.0.1", "--port", str(port)],
                       cwd=str(REPO), stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
print("server pid", srv.pid, flush=True)
t0 = time.time()
try:
    for b in (DEFAULT_BUILD, "p2_pick"):
        wait_build(base, b, 7000, srv); print(b, "warm", round(time.time() - t0), flush=True)
    for part in BACKGROUND_PARTS:
        wait_toy_pack(base, DEFAULT_BUILD, part, timeout=7000, srv=srv); print("pack", part, round(time.time() - t0), flush=True)
finally:
    kill_tree(srv); print("done", round(time.time() - t0), flush=True)
