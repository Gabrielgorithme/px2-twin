"""CAD-RESYNC-RISER: read-only STEP copies of the parts saved 12-30 (docs/cad/CAD-RESYNC-LAST/sw_export.py, unchanged)."""
import os
import sys

OUT = "docs/cad/CAD-RESYNC-RISER/steps"
P = "Tensioner RiserLeft RiserRight".split()
sys.path[:0] = [".", "docs/cad/CAD-RESYNC-LAST"]
import sw_export as E  # noqa: E402

os.makedirs(OUT, exist_ok=True)
for n in P:
    E.FILES.setdefault(n, f"Components/{n}.SLDPRT")
E.main(OUT, "docs/cad/CAD-RESYNC-RISER/sw_export.json", *P)
