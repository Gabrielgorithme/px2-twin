"""CAD-RESYNC-1220: FE-MOVE's MidPlateV2 moving-load stations (docs/fe/fe_move/stations_midplate.py, unchanged) on this
task's station study f0ecc4a2415d80c9 (docs/fe/resync1220/solve.py slot midplateV2_station: MID-BR's pick case, both
plates from mesh set px2_2026-12-21, the T-bone slot), into the new station cache moving_midplate_v7 (v6 = the 12-17
study 37470a4bc8f237a4, kept: the registered field reads it until the re-registration).

Memory: in-house PARDISO in core, measured 3.85-4.2 GB RSS on the 219 546-node 12-17 study (LIMB-TWIN decision 24);
this study has 207 259 nodes. Run it alone, only with >= 8 GB available (CLAUDE.md: ~3 GB per script on a shared PC).

    python docs/fe/resync1220/stations_midplate1221.py [--force]
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[2]
for p in (REPO, HERE, REPO / "docs" / "fe" / "fe_move", REPO / "docs" / "fe" / "crosscheck"):
    sys.path.insert(0, str(p))

import numpy as np  # noqa: E402

import solve as R  # noqa: E402  (this task's batch: the station case on px2_2026-12-21)
import stations_midplate as SM  # noqa: E402
from tools import fe  # noqa: E402
from tools.fe.mesh import finish  # noqa: E402
from tools.fe.twin import fe_surface  # noqa: E402

CACHE_NAME = "moving_midplate_v7"   # v7: the 12-21 T-bone plate (CAD-RESYNC-1220); v6: the 12-17 plates (LIMB-TWIN)


def load_mesh(final_cad: bool = False, move2: bool = False):
    case = R.cases()["midplateV2_station"]
    key = json.loads(R.CKPT.read_text(encoding="utf-8"))["slots"]["midplateV2_station"]["key"]
    assert key == fe.case_key(case), (key, fe.case_key(case))
    r = fe.load(key)
    assert r["name"] == case["name"] and r.get("status", "ok") == "ok"
    fd = r.fields()
    nodes = fd["nodes"].astype(np.float64)
    tets = fd["tets"].astype(np.int64)
    body = fd["body"]
    m_tools = finish(nodes, tets, body)
    t0, t1 = tets[body == 0], tets[body == 1]
    _, used_full = fe_surface(t0, full=True)
    _, used_lite = fe_surface(t0, full=False)
    surf_nodes = np.concatenate([used_lite, np.setdiff1d(used_full, used_lite)]).astype(np.int64)
    return case, r, fd, nodes, t0, t1, m_tools, surf_nodes, int(len(used_lite))


if __name__ == "__main__":
    SM.load_mesh = load_mesh
    SM.CACHE_NAME = CACHE_NAME          # run(final_cad=False, move2=False) names its cache CACHE_NAME
    SM.run(force="--force" in sys.argv, final_cad=False, move2=False)
