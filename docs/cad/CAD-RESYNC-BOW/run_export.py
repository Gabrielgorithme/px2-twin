"""CAD-RESYNC-BOW: read-only STEP copies of the changed parts the derived files are made from (docs/cad/CAD-RESYNC-LAST/sw_export.py, unchanged)."""
import os
import sys

OUT = "docs/cad/CAD-RESYNC-BOW/steps"
P = ("Tensioner LeftCam MirrorLeftCam TriggerLeft TriggerRight Sear SliderBody_OutPlateV2 SliderBody_MidPlateV2 MirrorSliderBody_MidPlateV2 "
     "LimbClamp MirrorLimbClamp PlateMidarmV2 PlateArm PlateSliderV3 PlateSliderV3_M RiserLeft RiserRight").split()
sys.path[:0] = [".", "docs/cad/CAD-RESYNC-LAST"]
import sw_export as E  # noqa: E402

os.makedirs(OUT, exist_ok=True)
for n in P:
    E.FILES.setdefault(n, f"Components/{n}.SLDPRT")
E.main(OUT, "docs/cad/CAD-RESYNC-BOW/sw_export.json", *P)
