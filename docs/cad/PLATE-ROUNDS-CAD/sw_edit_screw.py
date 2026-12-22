# PLATE-ROUNDS-CAD: M2.5x16, bearing-face edge broken to the ISO 4762 ring dw 4.18 (0.16 x 45 deg; the CAD head was a sharp O4.5).
d = open_doc("C:/Users/gabri/OneDrive/PX2/Fasteners/M2.5/M2.5x16.SLDPRT"); activate(d); v0 = mass(d)["volume_mm3"]
e = [e for e, i in find_edges(d, kind="circle", radius_mm=2.25) if abs(e.GetCurveParams3().StartPoint[2]) < 1e-6]
assert len(e) == 1
with quiet():
    d.ClearSelection2(True); assert cast(e[0], "IEntity").Select4(False, None)
    f = cast(d.FeatureManager, "IFeatureManager").InsertFeatureChamfer(4, C.swChamferAngleDistance, 0.16e-3, math.radians(45), 0, 0, 0, 0)
    assert f is not None; cast(f, "IFeature").Name = "Chamfer_BearingEdge_dw4.18"; rebuild(d)
result = {"volume": [v0, mass(d)["volume_mm3"]], "check": part_check(d)}
