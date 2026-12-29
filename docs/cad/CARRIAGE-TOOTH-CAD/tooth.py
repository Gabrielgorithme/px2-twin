"""CARRIAGE-TOOTH-CAD: 0.10 off the outer face of the left plate's tooth. Runs inside SolidWorks (sw_run_script).
state["tooth_root"]: CAD folder (a copy, or his own for the replay); state["tooth_save"]: save at the end. The right plate is a mirror and follows.
Cut_ToothRelief goes in right after Fillet_CARW_StringRound (rollback bar), before the root round, which then starts from the new face.
Why a cut and not the tooth's own thickness: the R1.5 round is tangent to the tooth's face, so a thinner tooth takes the string 0.10 towards the middle."""
import sketch_intent as SI
ROOT = state["tooth_root"]
swApp.CloseAllDocuments(True)
d = activate(open_doc(ROOT + r"\Components\PlateSliderV3.SLDPRT"))
i0, f0, v0, e0 = inventory(d), [f.Name for f in features(d)], mass(d)["volume_mm3"], whats_wrong(d)
fm = cast(d.FeatureManager, "IFeatureManager")
with quiet():
    assert fm.EditRollback(4, "Fillet_CARW_StringRound"), "rollback"       # 4: after this feature
    face = [cast(f, "IFace2") for f, _ in find_faces(d, "plane") if abs(cast(cast(f, "IFace2").GetSurface(), "ISurface").PlaneParams[5] - 4.1e-3) < 1e-7]
    print("faces at 4.10", [round(f.GetArea() * 1e6, 3) for f in face]); assert len(face) == 1
    T = "Sketch_CARW_Tooth"
    def line(name):
        for g in cast(feature(d, T).GetSpecificFeature2(), "ISketch").GetSketchSegments():
            if cast(g, "ISketchSegment").GetName() == name: return SI.Ref(g, "ISketchSegment") if hasattr(SI, "Ref") else type(sketch_ref(d, T, near=(0, 0)))(g, "ISketchSegment")
    s = sketch_from_intent(d, "Sketch_ToothRelief", face[0],
        points={"A": (-17.0, -1.0, 4.1), "B": (-11.4, -12.5, 4.1), "C": (-7.0, -10.5, 4.1), "D": (-12.5, 1.0, 4.1)},
        entities={"Head": ("line", "A", "B"), "Rear": ("line", "B", "C"), "Bottom": ("line", "C", "D"), "Front": ("line", "D", "A")},
        relations=[("collinear", "Head", "HeadLine"), ("perpendicular", "Rear", "Head"), ("parallel", "Bottom", "Head"), ("perpendicular", "Front", "Head")],
        dims={"Past_Front": ("dist", "Front", "ToothFront", 1.0), "Past_Bottom": ("dist", "Bottom", "ToothBottom", 1.0), "Relief_L": ("len", "Bottom", 12.0)},
        refs={"HeadLine": line("Line3"), "ToothFront": line("Line2"), "ToothBottom": line("Line1")})
    print(s)
    print(extrude_named(d, s, "Cut_ToothRelief", 0.10, "Tooth_Relief", cut=True, toward="+z"))
    assert fm.EditRollback(1, ""), "roll to end"
    print("errors after rolling on", rebuild(d))
    # the root round again on its two edges: along the new face, and round the string's round
    def edges(want):
        got = []
        for b in cast(as_specific(d), "IPartDoc").GetBodies2(0, True):
            for e in cast(b, "IBody2").GetEdges():
                e = cast(e, "IEdge"); cp = e.GetCurveParams3(); p = sorted([tuple(round(v * 1e3, 3) for v in cp.StartPoint), tuple(round(v * 1e3, 3) for v in cp.EndPoint)])
                if any(max(math.dist(a, b) for a, b in zip(p, sorted(w))) < 0.02 for w in want): got.append(e)
        assert len(got) == len(want), ("edges", len(got), len(want)); return got
    def fillet_edges(name, want, keep=False):
        f = feature(d, name); fd = cast(f.GetDefinition(), "ISimpleFilletFeatureData2")
        assert fd.AccessSelections(d, None)
        E = ([e for e in fd.Edges if e is not None] if keep else []) + edges(want)
        fd.Edges = VARIANT(pythoncom.VT_ARRAY | pythoncom.VT_DISPATCH, E)
        ok = f.ModifyDefinition(fd, d, None)
        if not ok: fd.ReleaseSelectionAccess()
        print(name, "changed", ok, "edges", len(E), "errors", rebuild(d), mass(d)["volume_mm3"])
    fillet_edges("Fillet_CARW_ToothRoot", [((-12.708, -9.783, 4.2), (-16.458, -2.033, 4.2)), ((-12.708, -9.783, 4.2), (-12.276, -10.676, 5.6))])
    # where the string's round now ends on the new face: broken 0.3 like the channel's other edges
    fillet_edges("Fillet_CARW_ChannelEdgeBreak", [((-11.577, -8.961, 4.2), (-9.256, -8.651, 4.2)), ((-11.577, -8.961, 4.2), (-11.886, -9.185, 4.2))], keep=True)
def faces_z(d):
    z = {}
    for f, _ in find_faces(d, "plane"):
        pp = cast(cast(f, "IFace2").GetSurface(), "ISurface").PlaneParams
        if abs(pp[2]) > .9999: k = round(pp[5] * 1e3, 3); z[k] = round(z.get(k, 0) + cast(f, "IFace2").GetArea() * 1e6, 2)
    return sorted(z.items())
out = {"PlateSliderV3": [v0, mass(d)["volume_mm3"]]}
print("errors before", e0, "after", whats_wrong(d), "volume", out["PlateSliderV3"], "new in the tree", [f.Name for f in features(d) if f.Name not in f0], "gone", [n for n in f0 if n not in [f.Name for f in features(d)]])
print("diff", inventory_diff(i0, inventory(d)), "faces", faces_z(d)); print("check", part_check(d))
assert not whats_wrong(d) and abs(out["PlateSliderV3"][1] - 1063.554) < 2e-3, "not the shape of the copy"
if state["tooth_save"]: print(save_verified(d))
m = activate(open_doc(ROOT + r"\Components\PlateSliderV3_M.SLDPRT"))
i1 = state.get("inv_M") or inventory(m); vm = state.get("vol_M") or mass(m)["volume_mm3"]
with quiet(): print("right plate errors", rebuild(m))
out["PlateSliderV3_M"] = [1021.164, mass(m)["volume_mm3"]]
print("right plate", out["PlateSliderV3_M"], "faces", faces_z(m)); print("check", part_check(m))
assert not whats_wrong(m) and abs(1021.164 - out["PlateSliderV3_M"][1] - (v0 - out["PlateSliderV3"][1])) < 0.01, "right plate did not follow"
if state["tooth_save"]: print(save_verified(m))
result = out
