"""MOUNT-TAKEUP: the loose piece that fills the Tensioner's slot ahead of the knob's screw (sw_run_script, OUT = the file to make, must not exist).
Origin on the screw's axis, X along the cable's pull, Z up. One part, a configuration per length."""
LENGTHS = (1.0, 1.5, 2.0, 2.5, 3.0, 3.5)
assert not os.path.exists(OUT), OUT
d = cast(swApp.NewDocument(swApp.GetUserPreferenceStringValue(C.swDefaultTemplatePart), 0, 0, 0), "IModelDoc2")
top = plane_facing(d, "z")
P = lambda **k: {n: (v[0], v[1], 0.0) for n, v in k.items()}  # noqa: E731
r = sketch_from_intent(
    d, "Sketch_Piece", top, P(C=(1, 0), A=(2, -4), B=(2, 4), F=(3, -4), G=(3, 4), M=(5, 0)),
    {"ScrewRound": ("arc", "O", "A", "B", "ccw"), "SlotRound": ("arc", "C", "F", "G", "ccw"), "SideA": ("line", "A", "F"), "SideB": ("line", "B", "G")},
    [("along_x", "SideA"), ("along_x", "SideB"), ("same_y", "O", "C"), ("equal", "ScrewRound", "SlotRound"), ("same_x", "A", "B")],
    {"Piece_L": ("x", "O", "C", 1.0), "Slot_R": ("rad", "SlotRound", 5.05), "Piece_W": ("dist", "SideA", "SideB", 9.0)})
print({k: v for k, v in r.items() if k != "ids"})
assert not r.get("errors"), r
print(extrude_named(d, "Sketch_Piece", "Boss_Piece", 9.9, "Piece_H", toward="+z"))
cast(d, "IPartDoc").SetMaterialPropertyName2("", "SOLIDWORKS Materials", "7075-T6 (SN)")
cm = cast(d.ConfigurationManager, "IConfigurationManager")
cast(d.GetActiveConfiguration(), "IConfiguration").Name = "L1.0"
for L in LENGTHS[1:]:
    assert d.AddConfiguration3("L%.1f" % L, "", "", 0) is not None
    d.ShowConfiguration2("L%.1f" % L)
    q = cast(d.Parameter("Piece_L@Sketch_Piece"), "IDimension")
    print(L, q.SetSystemValue3(L / 1000.0, C.swSetValue_InThisConfiguration, None))
for L in LENGTHS:
    d.ShowConfiguration2("L%.1f" % L)
    d.EditRebuild3()
    v = mass(d)
    print(L, v["volume_mm3"], v["mass_g"], whats_wrong(d))
    assert abs(v["volume_mm3"] - 9.0 * 9.9 * L) < 0.01
d.ShowConfiguration2("L1.0")
print("mass", mass(d), "wrong", whats_wrong(d))
print(sketch_quality_table(sketch_quality(d)))
err = cast(d.Extension, "IModelDocExtension").SaveAs3(OUT, 0, 1, None, None, 0, 0)
print("saved", err, os.path.exists(OUT))
result = {"title": d.GetTitle()}
