SRC = "C:/PX2work/wt2/w3/docs/cad/PLATE-CAD/edit.py"
PARTS = "C:/PX2work/sw_jobs/PLATE-CAD/x1"
for t in ("PX2", "IgliCoating", "MirrorSliderBody_MidPlateV2", "SliderBody_MidPlateV2", "SliderBody_SlotMaster", "BoltGuide"):
    q = [x.GetTitle() for x in docs()]
    if any(x.split(".")[0] == t for x in q): swApp.CloseDoc(t)      # all opened by this session; unsaved memory dropped
bad = [x.GetPathName() for x in docs()]
print("open:", bad)
assert not bad
g = dict(globals())
exec(compile(open(SRC, encoding="utf-8").read(), "edit.py", "exec"), g)
with quiet():
    import traceback
    try: result = g["edit"](PARTS)
    except Exception: print(traceback.format_exc()[-1800:])
