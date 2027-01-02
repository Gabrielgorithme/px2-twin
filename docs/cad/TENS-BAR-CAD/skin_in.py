"""TENS-BAR-CAD: Skin_Arms.step read once into SolidWorks and kept as a scratch part (sw_jobs), from which edit.py copies the body. Nothing open; once per SolidWorks session: the fifth read in a row crashed it (2027-01-02, SLDMODU.dll)."""
NEW, OUT = r"C:\PX2work\wt2\w6\docs\cad\TENS-BAR-CAD\Skin_Arms.step", r"C:\PX2work\sw_jobs\TENS-BAR-CAD\out\TB_skin2.SLDPRT"
assert not docs() and not os.path.exists(OUT)
k = C.swMultiCAD_Enable3DInterconnect
was = swApp.GetUserPreferenceToggle(k)
swApp.SetUserPreferenceToggle(k, False)
try:
    r = swApp.LoadFile4(NEW, "r", cast(swApp.GetImportFileData(NEW), "IImportStepData"), 0)
finally:
    swApp.SetUserPreferenceToggle(k, was)
q = cast(r[0] if isinstance(r, tuple) else r, "IModelDoc2")
print("3D Interconnect was", was, "now", swApp.GetUserPreferenceToggle(k))
print([(b.GetType(), b.GetFaceCount(), round(cast(b, "IBody2").GetMassProperties(1)[3] * 1e9, 1), cast(b, "IBody2").Check3.Count) for b in bodies(q)])
assert len(bodies(q)) == 1 and bodies(q)[0].GetType() == 0
print(cast(q.Extension, "IModelDocExtension").SaveAs3(OUT, 0, 1, None, None, 0, 0))
swApp.CloseDoc(q.GetTitle())
