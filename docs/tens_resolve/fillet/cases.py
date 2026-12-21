"""TENSIONER-FILLET-REJUDGE: TENSIONER-RESOLVE's two per-kN cases (docs/tens_resolve/cases.py: same support, knob load,
material, mesh sizes, peak boxes) on the solid with Gabriel's R3.5 Fillet25 (Tensioner_2026-12-21.step).

    python docs/tens_resolve/fillet/cases.py [--keys] [wing] [root] ...
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

REPO = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(REPO))
from docs.tens_resolve import cases as old  # noqa: E402
from docs.tens_resolve.geom import AFFINE  # noqa: E402

STEP = REPO / "docs" / "fe" / "inputs" / "Tensioner_2026-12-21.step"


def build(gmsh, **_):
    occ = gmsh.model.occ
    ents = occ.importShapes(str(STEP))
    occ.affineTransform(ents, AFFINE)
    occ.synchronize()


def case(which):
    pt = json.loads((REPO / "docs/tens_resolve/patches.json").read_text(encoding="utf-8"))
    c = old.case(which, pt)
    c["name"] = f"TENSFIL_b_brace_{which}"
    c["geometry"] = {"py": "docs.tens_resolve.fillet.cases:build", "cache_tag": "tens1221_r35_v1"}
    return c


def main():
    from tools import fe
    names = [a for a in sys.argv[1:] if not a.startswith("--")] or ["wing", "root"]
    for w in names:
        c = case(w)
        print(w, fe.case_key(c), flush=True)
        if "--keys" not in sys.argv:
            fe.solve(c)


if __name__ == "__main__":
    main()
