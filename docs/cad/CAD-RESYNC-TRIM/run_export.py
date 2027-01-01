"""CAD-RESYNC-TRIM: read-only STEP copies of the two saved parts (docs/cad/CAD-RESYNC-LAST/sw_export.py, unchanged)."""
import os
import sys

OUT = "docs/cad/CAD-RESYNC-TRIM/steps"
P = {"SliderBody_MidPlate2": "Components/SliderBody_MidPlate2.SLDPRT", "StopBlock98A": "Components/StopBlock98A.SLDPRT"}
sys.path[:0] = [".", "docs/cad/CAD-RESYNC-LAST"]
import sw_export as E  # noqa: E402

os.makedirs(OUT, exist_ok=True)
E.FILES.update(P)
E.main(OUT, "docs/cad/CAD-RESYNC-TRIM/sw_export.json", *P)
