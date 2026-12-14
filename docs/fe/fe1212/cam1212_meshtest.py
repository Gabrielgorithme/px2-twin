"""FE-1212: mesh-only check of the cam1212 case (no solve). PX2_CAM_VARIANT / PX2_CAM_STEP as run_cam1212.py.

  python docs/fe/fe1212/cam1212_meshtest.py
"""
import sys, time, json
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[3]))
from docs.fe.fe1212 import run_cam1212 as R
from tools.fe import mesh as M
from tools.fe.case import normalise
lc = R.load_case("E35")
c, _ = R.make("meshtest", lc, [])
extra = json.loads(sys.argv[1]) if len(sys.argv) > 1 else []
c["refine"] = c["refine"] + extra
c = normalise(c)
t = time.time()
try:
    m, h = M.build_mesh(c, c["h"], list(c["refine"]))
    print("OK nodes", len(m.nodes), "tets", len(m.tets), round(time.time() - t, 1), "s", flush=True)
except Exception as e:
    print("FAIL", e, round(time.time() - t, 1), "s", flush=True)
