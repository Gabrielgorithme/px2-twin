"""FE-PLATES-1219: FE-MOVE3's OutPlateV2 moving-load stations (docs/fe/fe_move/stations_outplate.py, unchanged) on the
12-20 station study (plates1219.py slot outplate_station: the 12-20 STEP cut, held at the body holes with pin D moved),
into the new station cache moving_outplate_v4 (v3 = the 12-17 study 384dd522e1cb3536, kept).

    python docs/fe/plates1219/stations_outplate1220.py [--force]     (in-house PARDISO, ~2.2 GB, spills each path)
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[2]
for p in (REPO, HERE, REPO / "docs" / "fe" / "fe_move"):
    sys.path.insert(0, str(p))

import numpy as np  # noqa: E402

import plates1219 as P  # noqa: E402
import stations_outplate as SO  # noqa: E402
from tools import fe  # noqa: E402
from tools.fe.mesh import finish  # noqa: E402
from tools.fe.twin import fe_surface  # noqa: E402

CACHE_NAME = "moving_outplate_v4"   # v4: the 12-20 STEP (FE-PLATES-1219); v3: the 12-17 STEP (LIMB-TWIN 12-18)


def load_mesh():
    case = P.cases()["outplate_station"]          # patches move3 (BODY_HOLES_1220, STEP_1220) before station_case()
    key = json.loads(P.CKPT.read_text(encoding="utf-8"))["slots"]["outplate_station"]["key"]
    assert key == fe.case_key(case), (key, fe.case_key(case))
    r = fe.load(key)
    assert r["name"] == case["name"] and r.get("status", "ok") == "ok"
    fd = r.fields()
    nodes = fd["nodes"].astype(np.float64)
    tets = fd["tets"].astype(np.int64)
    assert (fd["body"] == 0).all()
    m_tools = finish(nodes, tets, fd["body"])
    _, used_full = fe_surface(tets, full=True)
    _, used_lite = fe_surface(tets, full=False)
    surf_nodes = np.concatenate([used_lite, np.setdiff1d(used_full, used_lite)]).astype(np.int64)
    return case, r, fd, nodes, tets, m_tools, surf_nodes, int(len(used_lite))


if __name__ == "__main__":
    P._patch()
    SO.load_mesh = load_mesh
    SO.CACHE_NAME = CACHE_NAME
    SO.HERE = HERE / "stations_out"
    SO.HERE.mkdir(exist_ok=True)
    SO.run(force="--force" in sys.argv[1:])
