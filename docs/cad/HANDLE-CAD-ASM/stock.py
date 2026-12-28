"""HandleStock: the old grip's last sketch, Sketch16 (kept only for the old swivel), goes; the three parts derived from it must stay as they are."""
exec(open(r"C:/PX2work/wt2/w2/docs/cad/HANDLE-CAD-ASM/lib.py").read())
VOL = {"HandleStock": 15999.008, "HandleLeft": 15521.091, "HandleRight": 14623.472, "HandleMiddle": 18234.024}
s = activate(open_doc(PARTS + r"\HandleStock.SLDPRT"))
with quiet():
    if any(f.Name == "Sketch16" for f in features(s)):
        assert not feature(s, "Sketch16").GetChildren()
        drop(s, ["Sketch16"])
    s.EditRebuild3()
for n, v in VOL.items():
    p = open_doc(PARTS + "\\" + n + ".SLDPRT")
    p.ForceRebuild3(False)
    w = mass(p)["volume_mm3"]
    print(n, w, wrong(p))
    assert abs(w - v) < .01 and not wrong(p)
    if SAVE and n == "HandleStock":
        print(save_verified(p))
print("modified, not saved:", [x.GetTitle() for x in docs() if x.GetSaveFlag()])
for n in [x.GetTitle() for x in docs()]:                             # the names first: closing one may close others
    swApp.CloseDoc(n)
