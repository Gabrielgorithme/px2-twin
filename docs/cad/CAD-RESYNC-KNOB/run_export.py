"""CAD-RESYNC-KNOB: read-only STEP copies of the parts KNOB-B-CAD saved on 2027-01-01 (docs/cad/CAD-RESYNC-LAST/sw_export.py, unchanged)."""
import os
import sys

OUT = "docs/cad/CAD-RESYNC-KNOB/steps"
P = {"Tensioner": "Components/Tensioner.SLDPRT", "CableKnob": "Components/CableKnob.SLDPRT", "M6x10 Countersunk": "Fasteners/M6/M6x10 Countersunk.SLDPRT"}
sys.path[:0] = [".", "docs/cad/CAD-RESYNC-LAST"]
import sw_export as E  # noqa: E402

os.makedirs(OUT, exist_ok=True)
E.FILES.update(P)
E.main(OUT, "docs/cad/CAD-RESYNC-KNOB/sw_export.json", *P)
