"""CARRIAGE-TAPE-CAD: IgliCoating becomes the PTFE glass-cloth tape on the outer plates' inner face. Runs inside SolidWorks (sw_run_script).
state["tape_root"], state["tape_save"] as in plates.py. File name kept (other files point to it).
Thickness 0.50 -> 0.30 in both extrusions. The openings that only the inner plates have go out as features (middle pocket, closer slot, their relief and the rounds on
their corners): with them goes the loose chip at the front. The two carriage slots are the outer plate's own (slot master), 0.5 wider all round: one offset sketch."""
ROOT = state["tape_root"]
d = activate(open_doc(ROOT + r"\Components\IgliCoating.SLDPRT"))
print("points to", {x["modele"] for x in external_refs(d)})
i0, v0 = inventory(d), [round(b.GetMassProperties(1.0)[3] * 1e9, 2) for b in bodies(d)]
sm, fm, ext = cast(d.SketchManager, "ISketchManager"), cast(d.FeatureManager, "IFeatureManager"), cast(d.Extension, "IModelDocExtension")
def drop(names):
    for n in names:
        d.ClearSelection2(True)
        assert feature(d, n).Select2(False, 0), n
        assert ext.DeleteSelection2(0), ("not deleted", n)
    d.ClearSelection2(True)
with quiet():
    drop(["Cut-LinerRelief", "LinerRelief", "Fillet1", "Fillet3", "Cut-MidPocket", "Cut-SlotsMidOnly", "Cut-Slots"])
    rebuild(d)
    set_dim(d, "D1@Boss-LinerRear", value_mm=0.3); set_dim(d, "D1@Boss-FrontOutline", value_mm=0.3)
    dim_rename(d, "D1@Boss-LinerRear", "Tape_T"); dim_rename(d, "D1@Boss-FrontOutline", "Tape_T_Front")
    d.ClearSelection2(True); assert feature(d, "Front Plane").Select2(False, 0)
    sm.InsertSketch(True)
    sk = cast(sm.ActiveSketch, "ISketch")
    have = lambda: [cast(g, "ISketchSegment") for g in sk.GetSketchSegments() or ()]
    big = lambda L: max(round(cast(g, "ISketchArc").GetRadius() * 1e3, 3) for g in L if g.GetType() == 1)
    for grp in (("Line1", "Line2", "Arc1", "Arc2"), ("Line3", "Line4", "Line5", "Arc3", "Arc4", "Arc5", "Arc6")):
        # the master's slot, projected as construction lines, then 0.5 outside it (an offset straight from the inserted sketch is refused)
        was = {g.GetName() for g in have()}; d.ClearSelection2(True)
        for k, n in enumerate(grp): assert ext.SelectByID2(n + "@Slots-SliderBody_SlotMaster", "EXTSKETCHSEGMENT", 0, 0, 0, k > 0, 1, None, 0), n
        assert sm.SketchUseEdge3(False, False)
        base = [g for g in have() if g.GetName() not in was]; ids = {g.GetName() for g in have()}
        for sign in (1, -1):
            d.ClearSelection2(True); assert base[0].Select4(False, None)
            assert sm.SketchOffset2(sign * 0.0005, False, True, 0, 1, True), "offset refused"
            new = [g for g in have() if g.GetName() not in ids]
            print("slot", grp[0], "largest round", big(base), "->", big(new), "segments", len(base), len(new))
            if big(new) > big(base): break
            d.EditUndo2(1); base = [g for g in have() if g.GetName() not in was]
        assert big(new) > big(base)
    print("status (3 = fully defined)", sk.GetConstrainedStatus())
    for g in sk.GetSketchSegments():
        g = cast(g, "ISketchSegment")
        if g.GetType() == 1: print("  round", round(cast(g, "ISketchArc").GetRadius() * 1e3, 3))
    sm.InsertSketch(True)
    f = cast(d.FeatureByPositionReverse(0), "IFeature"); f.Name = "TapeSlots"
    d.ClearSelection2(True); f.Select2(False, 0)
    cut = fm.FeatureCut4(False, False, False, 1, 1, 0.01, 0.01, False, False, False, False, 0, 0, False, False, False, False, False, True, True, True, True, False, 0, 0, False, False)
    assert cut is not None; cast(cut, "IFeature").Name = "Cut-TapeSlots"
    rebuild(d)
    dd = f.GetFirstDisplayDimension(); names = []
    while dd is not None:
        k = cast(cast(dd, "IDisplayDimension").GetDimension2(0), "IDimension"); names.append((k.FullName, round(k.SystemValue * 1e3, 4), k.DrivenState)); dd = f.GetNextDisplayDimension(dd)
    print("dimensions", names)
    for (n, v, s), new in zip(names, ("Slot_Room_Rear", "Slot_Room_Front")): dim_rename(d, "@".join(n.split("@")[:2]), new)
print("volume", v0, "->", [round(b.GetMassProperties(1.0)[3] * 1e9, 2) for b in bodies(d)], "bodies", len(bodies(d)), whats_wrong(d))
print("diff", inventory_diff(i0, inventory(d)))
# material: its own small library beside his, so that his library file stays as it is
db = "PX2 Tape"                                   # Materials/PX2 Tape.sldmat, in the folder SolidWorks already looks in
p = as_specific(d)
p.SetMaterialPropertyName2("Default", db, "PTFE glass-cloth tape")
print("material", p.GetMaterialPropertyName2("Default"), mass(d)["mass_g"], mass(d)["density_kg_m3"])
d.Extension.CustomPropertyManager("").Add3("Note", 30, "PTFE glass-cloth tape 0.25, 0.295 with its glue, on the two outer plates only; replaces the iglidur W300 sheets (Gabriel 12-29)", 2)
print("check", part_check(d))
q = sketch_quality(d); print(sketch_quality_table(q))
if state.get("tape_save"): print(save_verified(d))
