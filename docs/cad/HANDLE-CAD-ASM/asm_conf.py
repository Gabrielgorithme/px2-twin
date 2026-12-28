"""A. Handles, fifth step: the limits of the fold, the key that follows the angle, the positions Down and Folded and the save."""
exec(open(r"C:/PX2work/wt2/w2/docs/cad/HANDLE-CAD-ASM/asm_mates.py").read())
DOWN, FOLDED, HOME, OUT = 6.0, 118.75, 0.5, 5.9
SEATED = 1.25                                                      # down: the springs push the key only until it meets the tongue's wedge, 0.75 before the solved place, because
#                                                                    his bow body's rear face stands at 23.22 degrees and the hinge was solved on 23.0 (with 0.5 the two overlap 1.2 mm3)
R_ = lambda n: comp(N[n]).Transform2.ArrayData
ang = lambda: math.degrees(math.acos(sum(a * b for a, b in zip(R_("boneR")[:3], R_("longL")[:3]))))
with quiet():                                                       # the dimension itself too, so that it shows the same as the equation
    cast(d.Parameter("Key_Gap@Key_Travel"), "IDimension").SetSystemValue3(SEATED / 1e3, 1, None)
    d.EditRebuild3()
ref = places(d)
with quiet():
    # added while the angle mate holds, SolidWorks first calls it over-defined; after the rebuild it is not (checked at 6, 60, 118.75, and refused at 125)
    d.ClearSelection2(True)
    pick(("boneR", "x"), False)
    pick(("longL", "x"), True)
    m, st = ASM.AddMate5(AN, 0, False, 0, 0, 0, 0, 0, math.radians(DOWN), math.radians(FOLDED), math.radians(DOWN), False, False, 0, 0)
    d.ClearSelection2(True)
    assert m is not None
    last_mate().Name = "Handle_Limits"
    ok = []
    for a in (60, FOLDED, 125, FOLDED, 60, DOWN):
        cast(d.Parameter("Fold_A@Handle_Fold"), "IDimension").SetSystemValue3(math.radians(a), 1, None)
        d.EditRebuild3()
        ok.append((a, round(ang(), 3), len(wrong(d))))
    print("limits", ok, wrong(d))
    f, x = feature(d, "Handle_Limits"), None
    x = f.GetFirstDisplayDimension()
    while x is not None:
        dm = cast(cast(x, "IDisplayDimension").GetDimension2(0), "IDimension")
        print("   ", dm.FullName, math.degrees(dm.SystemValue))
        x = f.GetNextDisplayDimension(x)
    eq = cast(d.GetEquationMgr(), "IEquationMgr")
    txt = '"Key_Gap@Key_Travel" = IIF ( "Fold_A@Handle_Fold" < %.2f , %.2f , IIF ( "Fold_A@Handle_Fold" > %.2f , %.1f , %.1f ) )' % (DOWN + .05, SEATED, FOLDED - .05, HOME, OUT)
    print("equation", eq.Add2(-1, txt, True), eq.GetCount(), eq.Status)
    cm = cast(d.ConfigurationManager, "IConfigurationManager")
    cast(cm.ActiveConfiguration, "IConfiguration").Name = "Down"
    c = d.AddConfiguration3("Folded", "Handle folded under the bow and locked", "", 0)
    assert c is not None                                           # it is the active one now
    print(cast(d.Parameter("Fold_A@Handle_Fold"), "IDimension").SetSystemValue3(math.radians(FOLDED), 1, None))
    d.EditRebuild3()
    for n in ("Folded", "Down"):
        d.ShowConfiguration2(n)
        assert cast(cm.ActiveConfiguration, "IConfiguration").Name == n
        d.EditRebuild3()
        print(n, "angle", round(ang(), 3), "key gap", d.Parameter("Key_Gap@Key_Travel").SystemValue * 1e3, wrong(d), "moved from down:", len(moved(d, ref)[0]), {k: v for k, v in moved(d, ref)[0].items() if k not in N.values()})
    cast(d.Parameter("Fold_A@Handle_Fold"), "IDimension").SetSystemValue3(math.radians(60), 1, None)
    d.EditRebuild3()
    print("at 60: key gap", d.Parameter("Key_Gap@Key_Travel").SystemValue * 1e3, wrong(d))
    cast(d.Parameter("Fold_A@Handle_Fold"), "IDimension").SetSystemValue3(math.radians(DOWN), 1, None)
    d.EditRebuild3()
    print("back down", moved(d, ref)[0], wrong(d))
    d.ShowConfiguration2("Down")
    d.EditRebuild3()
    assert not wrong(d)
if SAVE:
    print(save_verified(d))
