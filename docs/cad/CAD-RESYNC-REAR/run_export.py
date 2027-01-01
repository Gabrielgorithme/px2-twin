"""CAD-RESYNC-REAR: read-only STEP copies of the saved parts this task solves again or compares (docs/cad/CAD-RESYNC-LAST/sw_export.py, unchanged)."""
import os
import sys

OUT = "docs/cad/CAD-RESYNC-REAR/steps"
N = ("RiserLeft", "FrontLimbHolder", "RearLimbHolder", "SliderBody_OutPlateV2", "MirrorSliderBody_OutPlateV2", "HandleBowPiece", "HandleBoneLeft", "HandleBoneRight")
sys.path[:0] = [".", "docs/cad/CAD-RESYNC-LAST"]
import sw_export as E  # noqa: E402

os.makedirs(OUT, exist_ok=True)
E.FILES.update({n: f"Components/{n}.SLDPRT" for n in N})
E.main(OUT, "docs/cad/CAD-RESYNC-REAR/sw_export.json", *N)
