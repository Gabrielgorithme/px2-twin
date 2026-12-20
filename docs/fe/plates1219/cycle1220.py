"""FE-PLATES-1219: FE-MOVE3's whole-cycle read (docs/fe/fe_move/move3_cycle.py, unchanged) on the 12-20 stations
(moving_outplate_v4, station study 9f3bf5e19c4024a4; held holes with pin D moved) -> docs/fe/plates1219/move3_1220.json.

    python docs/fe/plates1219/cycle1220.py
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[2]
for p in (REPO, HERE, REPO / "docs" / "fe" / "fe_move", REPO / "docs" / "trigger_hw"):
    sys.path.insert(0, str(p))

import plates1219 as P  # noqa: E402
import move3_cycle as C  # noqa: E402
from tools.fe.case import settings  # noqa: E402

CACHE = "moving_outplate_v4"


def load_stations():
    cdir = settings()["cache"] / CACHE
    meta = json.loads((cdir / "meta.json").read_text(encoding="utf-8"))
    z = np.load(cdir / "stations.npz")
    paths = [z[f"path_{i}"].astype(np.float64) for i in range(len(meta["paths"]))]
    return meta, paths, z["surf_nodes"], z["s_ref"].astype(np.float64)


if __name__ == "__main__":
    P._patch()
    C.load_stations = load_stations
    C.OUT = HERE / "move3_1220.json"
    C.run()
