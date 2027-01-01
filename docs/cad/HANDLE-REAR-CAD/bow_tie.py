"""HandleBowPiece: the two end outlines follow the plate's own sizes, so Plate_T, PlateTop_Z and the half-width can be changed.
Run with fast=False: the part is opened in a window by OpenDoc6, as a double-click does. Without a window SolidWorks refuses every new equation (Add2 gives -1, even for a plain number). Never ActivateDoc3: it hung on this part on 1 January 2027, 15:45.
One equation at a time, a rebuild and its time after each; then every driving size +/-0.1. state["tie_save"]: save right after the ties and stop, without the trials (run the trials on a copy first). state["tie_file"]: another file than the copy.
Half_W@Boss_Plate drives the plate, the ears and both end outlines (all 9.2 today); the driven sizes can then no longer be typed by hand."""
COPY = state.get("tie_file") or r"C:\PX2work\sw_jobs\HANDLE-REAR-CAD\r4\Components\HandleBowPiece.SLDPRT"
V0 = 16295.14
T, TOP, HALF = "Plate_T@Sketch_Plate", "PlateTop_Z@Sketch_Plate", "Half_W@Boss_Plate"
TIES = [('Plate_T@Plane_EndBack', '"%s"' % T),
        ('Low_Z@Sketch_EndBack', '"Low_Z@Sketch_EndFace" + 0.2 * "%s"' % T),         # the underside's slope, 2 in 10
        ('Top_Z@Sketch_EndFace', '"%s"' % TOP), ('Top_Z@Sketch_EndBack', '"%s"' % TOP),
        ('Half_W_Back@Boss_Plate', '"%s"' % HALF), ('Out_Y@Boss_Ears', '"%s"' % HALF), ('Out_Y_Back@Boss_Ears', '"%s"' % HALF),
        ('Ear_Y@Sketch_EndFace', '"%s"' % HALF), ('Ear_Y@Sketch_EndBack', '"%s"' % HALF)]
assert swApp.GetOpenDocumentByName(COPY) is None
d = cast(swApp.OpenDoc6(COPY, 1, 0, "", 0, 0)[0], "IModelDoc2")
qq = quiet()
qq.__enter__()
try:
    assert d.Visible, "run with fast=False"
    mm = lambda n: cast(d.Parameter(n), "IDimension").SystemValue * 1e3
    vol = lambda: mass(d)["volume_mm3"]

    def timed_rebuild(what):
        t = time.time()
        d.EditRebuild3()
        t = time.time() - t
        print("%-60s %5.1f s  %.3f mm3 %s" % (what, t, vol(), whats_wrong(d)))
        assert t < 60, "slow rebuild: stop"
        return whats_wrong(d)

    assert not timed_rebuild("as saved") and abs(vol() - V0) < 0.05
    want = {"Plate_T": 10.0, "Top_Z": 7.1, "Low_Z": 14.0}
    for n, _ in TIES:
        assert abs(mm(n) - want.get(n.split("@")[0], 9.2)) < 1e-6, (n, mm(n))     # a tie must change no size today
    eq = cast(d.GetEquationMgr(), "IEquationMgr")
    for n, right in TIES:
        assert eq.Add2(-1, '"%s" = %s' % (n, right), True) >= 0, ("equation refused", n)
        assert not timed_rebuild("tie " + n) and abs(vol() - V0) < 0.05, n
    bad = []
    if state.get("tie_save"):
        print(save_verified(d))
    for n in () if state.get("tie_save") else (T, TOP, HALF):
        v = mm(n)
        for step in (-0.1, 0.1):
            cast(d.Parameter(n), "IDimension").SetSystemValue3((v + step) / 1e3, 1, None)
            wrong = timed_rebuild("%s %+.1f" % (n, step))
            cast(d.Parameter(n), "IDimension").SetSystemValue3(v / 1e3, 1, None)
            back = timed_rebuild("   back")
            if wrong or back or abs(vol() - V0) > 0.05:
                bad.append((n, step, wrong, back, vol() - V0))
    print("FAILS" if bad else "ALL PASS", bad)
finally:
    qq.__exit__(None, None, None)
    swApp.CloseDoc(d.GetTitle())          # what was not saved goes
result = {"bad": bad}
