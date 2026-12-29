"""STEP of the five saved parts, read only. ROOT, OUTDIR set by the caller."""
for _p in ("PlateSliderV3", "PlateSliderV3_M", "FrontSpacer", "TriggerLeft", "TriggerRight"):
    with opened(ROOT + "/Components/" + _p + ".SLDPRT") as _d:
        print(_p, mass(_d)["volume_mm3"], whats_wrong(_d), export_step(_d, OUTDIR + "/" + _p + ".step"))
