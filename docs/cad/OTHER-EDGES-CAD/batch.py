"""The three edits in order, each saved on its own: ROOT, LOG, SAVE set by the caller (sw_run_script)."""
JOBS = [("spacer_edit.py", [("Components/FrontSpacer.SLDPRT", ["StowNotch"], [("Notch_R@StowNotch", 2.0, "-")])]),
        ("plate_edit.py", [("Components/PlateSliderV3.SLDPRT", ["Sketch1"], [("Chin_Up_R@Sketch1", 2.5, "+"), ("Chin_Low_R@Sketch1", 3.5, "-")])]),
        ("trigger_edit.py", [("Components/TriggerLeft.SLDPRT", ["Sketch1", "Sketch_BevelBack", "Sketch_BevelBlade"],
                              [("WebCorner_R@Sketch1", 2.5, "-"), ("Web_Y@Sketch1", 17.2), ("BevelBack_W@Sketch_BevelBack", 0.4, "+"), ("BevelBlade_W@Sketch_BevelBlade", 0.4, "+")])])]
for _s, TABLES in JOBS:
    SCRIPT = "docs/cad/OTHER-EDGES-CAD/" + _s
    exec(open("C:/PX2work/wt2/w5/docs/cad/OTHER-EDGES-CAD/run_edit.py", encoding="utf-8").read(), globals())
    if "FAILED" in res:
        break
    for _k in ("sketch_quality", "edit_test", "patch_audit"):
        for _r, _v in res.get(_k, {}).items():
            print(_k, _r, _v if isinstance(_v, str) else json.dumps(_v, default=str)[:1500])
    TABLES = []
