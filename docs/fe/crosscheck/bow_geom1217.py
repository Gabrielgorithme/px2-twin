"""LIMB-TWIN (12-18): the Tensioner's 12-17 shape (BOW-CAD T6 wing) for the FE-BOW re-solve, in its own module so
bow_geom.py (and the FE keys of the CAD-A3 solves) stay untouched. The STEP is already in frame B
(docs/fe/crosscheck/tens1217.py cut it out of PX2_2026-12-17.STEP; max node-to-twin 0.032 mm)."""
from __future__ import annotations

from pathlib import Path

REPO = Path(__file__).resolve().parents[3]
STEP_TENSIONER_1217 = REPO / "docs" / "fe" / "inputs" / "fe_bow1217" / "Tensioner_1217_frameB.step"
TENS_Y_SYM = -0.05


def tensioner_half_1217(gmsh):
    """12-17 Tensioner (frame B) cut at the mirror plane y >= -0.05 (+Y half), as bow_geom.tensioner_half."""
    occ = gmsh.model.occ
    ents = occ.importShapes(str(STEP_TENSIONER_1217))
    vols = [e for e in ents if e[0] == 3]
    if len(vols) > 1:
        vols = occ.fuse(vols[:1], vols[1:])[0]
    occ.synchronize()
    x0, y0, z0, x1, y1, z1 = occ.getBoundingBox(3, vols[0][1])
    half = occ.addBox(x0 - 5.0, TENS_Y_SYM, z0 - 5.0, (x1 - x0) + 10.0, (y1 - TENS_Y_SYM) + 5.0, (z1 - z0) + 10.0)
    occ.intersect(vols, [(3, half)])
    occ.synchronize()
