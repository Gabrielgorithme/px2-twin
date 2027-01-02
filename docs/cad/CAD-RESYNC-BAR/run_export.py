"""CAD-RESYNC-BAR: read-only STEP copy of the saved bar, solved here (docs/cad/CAD-RESYNC-LAST/sw_export.py, unchanged)."""
import os
import sys

OUT = "docs/cad/CAD-RESYNC-BAR/steps"
sys.path[:0] = [".", "docs/cad/CAD-RESYNC-LAST"]
import sw_export as E  # noqa: E402

os.makedirs(OUT, exist_ok=True)
E.FILES.update({"Tensioner": "Components/Tensioner.SLDPRT"})
E.main(OUT, "docs/cad/CAD-RESYNC-BAR/sw_export.json", "Tensioner")
