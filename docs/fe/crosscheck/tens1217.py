"""LIMB-TWIN (12-18, coordinator: re-solve the fields on parts other tasks reshaped): the Tensioner's 12-17 shape (BOW-CAD
T6 wing: Boss-Extrude5 5.0 -> 7.5 mm, Sketch10 R10.45; 55.56 g), cut out of Gabriel's 12-17 assembly STEP (read-only),
frame B, as docs/fe/fe_move/geom1217.py cut the 12-17 OutPlateV2: match the twin node by volume (1 %) and box, write a
one-solid STEP, re-import, check every surface node of a coarse mesh against the twin surface. Never rewrites a written
STEP (its bytes are in the FE keys).

    python docs/fe/crosscheck/tens1217.py   -> docs/fe/inputs/fe_bow1217/geometry_check_1217.json
"""

from __future__ import annotations

import hashlib
import json
import sys
from pathlib import Path

import numpy as np

REPO = Path(__file__).resolve().parents[3]
if str(REPO) not in sys.path:
    sys.path.insert(0, str(REPO))

SRC = Path("C:/Users/gabri/OneDrive/PX2/STEP/PX2_2026-12-17.STEP")
MESH_SET = "px2_2026-12-17"
PART = "Tensioner#1"
OUT = REPO / "docs" / "fe" / "inputs" / "fe_bow1217" / "Tensioner_1217_frameB.step"
CHECK = OUT.parent / "geometry_check_1217.json"


def main() -> dict:
    sys.path.insert(0, str(REPO / "docs" / "fe" / "fe_move"))
    import geom1217 as G
    G.PART, G.OUT, G.CHECK, G.SRC, G.MESH_SET = PART, OUT, CHECK, SRC, MESH_SET
    G.REPO = REPO
    return G.main()


if __name__ == "__main__":
    main()
