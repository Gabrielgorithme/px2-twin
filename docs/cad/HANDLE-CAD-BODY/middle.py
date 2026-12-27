"""HandleMiddle: one outline sketch with the tongue in it, a 14.9 plate straight from it, two cuts beside the tongue. The V-groove, the tapped holes, the bow piece's bore and the two cross holes that stay hang where they did.
Part axes: x = frame B's y - 28.552, y = -frame B's x - 236.804, z = frame B's z - 14.006."""
exec(open(r"C:/PX2work/wt2/w2/docs/cad/HANDLE-CAD-BODY/lib.py").read())
DO = state.get("middle_do", ("drop", "outline", "boss", "holes", "tongue", "material"))
M = open_doc(PARTS + r"\HandleMiddle.SLDPRT")
d = activate(M)
X0 = -18.0524


def B(x, z):
    return (X0, -x - 236.804, z - 14.006)


with quiet():
    if "drop" in DO:
        # Plane1 (the plate's middle) stays: the assembly stands on it
        drop(d, ["Chamfer2", "Chamfer1", "Mirror1", "Cut-Extrude1", "Sketch2"])
        loosen(d, "Sketch1", ["Line231", "Line29", "Line30", "Line26"])
    if "outline" in DO:
        r = sketch_edit(d, "Sketch1",
            points={"Line26.start": B(-262.89, 0), "Line30.end": B(-317.11, -3.23), "P1": B(-303.74, 0), "c1": B(-303.74, -2.5), "P2": B(-306.185, -1.98), "P3": B(-307.434, -7.85), "c3": B(-306.26, -8.099), "P4": B(-306.591, -9.252), "P5": B(-303.207, -10.223),
                    "c5": B(-303.317, -10.607), "P6": B(-302.926, -10.69), "P7": B(-303.542, -13.588), "c7": B(-305.498, -13.172), "P8": B(-305.914, -15.128), "P9": B(-314.782, -13.243), "c9": B(-314.262, -10.798), "P10": B(-316.76, -10.91)},
            entities={"Joint": ("line", "Line26.start", "P1"), "Root": ("arc", "c1", "P1", "P2", "cw"), "Hook_Front": ("line", "P2", "P3"), "In": ("arc", "c3", "P3", "P4", "cw"), "Lip": ("line", "P4", "P5"), "Tip": ("arc", "c5", "P5", "P6", "ccw"), "Tongue_Front": ("line", "P6", "P7"),
                      "Low": ("arc", "c7", "P7", "P8", "ccw"), "Bottom": ("line", "P8", "P9"), "Back": ("arc", "c9", "P9", "P10", "ccw"), "Tongue_Rear": ("line", "P10", "Line30.end")},
            relations=[("collinear", "Line29", "TopEdge"), ("collinear", "Line30", "RearEdge"), ("along_z", "Line231"), ("along_y", "Joint"), ("tangent", "Joint", "Root"), ("tangent", "Root", "Hook_Front"), ("tangent", "Hook_Front", "In"), ("tangent", "In", "Lip"), ("tangent", "Lip", "Tip"),
                       ("tangent", "Tip", "Tongue_Front"), ("tangent", "Tongue_Front", "Low"), ("tangent", "Low", "Bottom"), ("tangent", "Bottom", "Back"), ("tangent", "Back", "Tongue_Rear"), ("parallel", "Hook_Front", "Tongue_Front"), ("perpendicular", "Tongue_Front", "Bottom")],
            dims={"Plate_H": ("dist", "Joint", "Line29", 23), "Front_Y": ("y", "O", "Line231.start", 13.8419), "Front_H": ("len", "Line231", 10.759), "Front_A": ("angle", "Line26", "Joint", 135), "Tongue_A": ("angle", "Joint", "Tongue_Front", 102), "Lip_A": ("angle", "Lip", "Tongue_Front", 94), "Rear_A": ("angle", "Joint", "Tongue_Rear", 87.5),
                  "Root_R": ("rad", "Root", 2.5), "Root_Y": ("y", "O", "c1", 66.95), "In_R": ("rad", "In", 1.2), "In_Z": ("dist", "Joint", "c3", 8.1), "Tip_R": ("rad", "Tip", 0.4), "Hook_T": ("dist", "Hook_Front", "Tongue_Front", 5), "Low_R": ("rad", "Low", 2), "Low_Z": ("dist", "Joint", "c7", 13.15), "Back_R": ("rad", "Back", 2.5), "Back_Y": ("y", "O", "c9", 77.45)},
            refs={"TopEdge": (X0, 40, 8.9942), "RearEdge": (X0, 74.66, -4.006)}, why={"Front_Y": "the front face where it was: the bow stands on it", "Front_H": "the 45 degree face where it was"})
        print({k: r[k] for k in ("status", "moved_mm", "relations_not_added", "free")})
        sk = cast(cast(feature(d, "Sketch1"), "IFeature").GetSpecificFeature2(), "ISketch")
        X = cast(cast(sk.ModelToSketchTransform, "IMathTransform").Inverse(), "IMathTransform").ArrayData
        for q in sk.GetSketchPoints2():
            q = cast(q, "ISketchPoint")
            p = [(q.X * X[j] + q.Y * X[3 + j] + q.Z * X[6 + j] + X[9 + j]) * 1e3 for j in range(3)]
            print("   ", round(-p[1] - 236.804, 3), round(p[2] + 14.006, 3), end=";")
        print()
    if "boss" in DO:
        f = feature(d, "Boss-Extrude1")
        v = cast(f.GetDefinition(), "IExtrudeFeatureData2")
        assert v.AccessSelections(d, None)
        v.FromType, v.FromOffsetDistance = 3, 0.0031
        v.SetDepth(True, 0.0149)
        print("boss", cast(f, "IFeature").ModifyDefinition(v, d, None))
        report_state(d, "boss")
        b = [cast(x, "IBody2") for x in as_specific(d).GetBodies2(0, True)]
        print([[round(c * 1e3, 3) for c in x.GetBodyBox()] for x in b])
    PLACE = "the place it had: "
    if "holes" in DO:
        for n in ("Cut-Extrude2", "Cut-Extrude3"):                   # they were tied to the old plate's body
            f = feature(d, n)
            v = cast(f.GetDefinition(), "IExtrudeFeatureData2")
            assert v.AccessSelections(d, None)
            v.AutoSelect = True
            assert cast(f, "IFeature").ModifyDefinition(v, d, None), n
        loosen(d, "Sketch4", ["Arc1", "Arc2", "Arc3", "Arc4"])
        r = sketch_edit(d, "Sketch4", relations=[("equal", "Arc1", "Arc2"), ("equal", "Arc1", "Arc3"), ("equal", "Arc1", "Arc4"), ("same_x", "Arc2.center", "Arc3.center"), ("same_x", "Arc1.center", "Arc4.center"), ("same_y", "Arc1.center", "Arc2.center"), ("same_y", "Arc3.center", "Arc4.center")],
            dims={"Riser_D": ("dia", "Arc3", 3.3), "Riser_X": ("x", "O", "Arc3.center", 24.1024), "Riser_Y": ("y", "O", "Arc3.center", 32.6397), "Pitch_X": ("x", "Arc3.center", "Arc4.center", 9), "Pitch_Y": ("y", "Arc3.center", "Arc2.center", 15)}, why={"Riser_X": PLACE + "riser holes", "Riser_Y": PLACE + "riser holes"})
        print("Sketch4", r["status"])
        loosen(d, "Sketch6", ["Arc19", "Arc20"])
        r = sketch_edit(d, "Sketch6", relations=[("equal", "Arc19", "Arc20")],
            dims={"Cross_D": ("dia", "Arc19", 4.1), "High_Y": ("y", "O", "Arc19.center", 35.8235), "High_Z": ("z", "O", "Arc19.center", 9.6043), "Low_Y": ("y", "O", "Arc20.center", 42.4921), "Low_Z": ("z", "O", "Arc20.center", 1.0058)}, why={k: PLACE + "holes of the side plates" for k in ("High_Y", "High_Z", "Low_Y", "Low_Z")})
        print("Sketch6", r["status"])
        loosen(d, "Sketch7", ["Arc1"])
        r = sketch_edit(d, "Sketch7", dims={"Bow_D": ("dia", "Arc1", 5.2), "Bow_X": ("x", "O", "Arc1.center", 28.6024), "Bow_L": ("dist", "TopRear", "Arc1.center", 8)}, refs={"TopRear": (-21.6, 69.0829, 8.9942)}, why={"Bow_X": PLACE + "middle of the plate"})
        print("Sketch7", r["status"])
        report_state(d, "holes")
        for q in ("Sketch4", "Sketch6", "Sketch7"):
            sk = cast(cast(feature(d, q), "IFeature").GetSpecificFeature2(), "ISketch")
            X = cast(cast(sk.ModelToSketchTransform, "IMathTransform").Inverse(), "IMathTransform").ArrayData
            for g in sk.GetSketchSegments():
                if cast(g, "ISketchSegment").GetType() == 1:
                    c = cast(cast(g, "ISketchArc").GetCenterPoint2(), "ISketchPoint")
                    print("  ", q, cast(g, "ISketchSegment").GetName(), [round((c.X * X[j] + c.Y * X[3 + j] + X[9 + j]) * 1e3, 4) for j in range(3)])
    if "tongue" in DO:
        fm = cast(d.FeatureManager, "IFeatureManager")
        assert fm.EditRollback(C.swMoveRollbackBarToAfterFeature, "Boss-Extrude1")
        try:
            z0, y0 = -14.006, 26.083
            s = sketch_from_intent(d, "Sketch_TongueSides", plane_facing(d, "y"), points={"a": (-32.55, 0, z0), "b": (-32.55, 0, -32), "c": (-40, 0, -32), "e": (-40, 0, z0), "f": (-24.55, 0, z0), "g": (-24.55, 0, -32), "h": (-17, 0, -32), "i": (-17, 0, z0)},
                entities={"R1": ("line", "a", "b"), "R2": ("line", "b", "c"), "R3": ("line", "c", "e"), "R4": ("line", "e", "a"), "L1": ("line", "f", "g"), "L2": ("line", "g", "h"), "L3": ("line", "h", "i"), "L4": ("line", "i", "f")},
                relations=[("collinear", "R4", "JointEdge"), ("collinear", "L4", "JointEdge"), ("along_z", "R1"), ("along_z", "R3"), ("along_z", "L1"), ("along_z", "L3"), ("along_x", "R2"), ("collinear", "L2", "R2")],
                dims={"Tongue_X": ("x", "O", "f", 24.55), "Tongue_T": ("x", "f", "a", 8), "Low_Z": ("z", "O", "b", 32), "Right_X": ("x", "O", "c", 40), "Left_X": ("x", "O", "h", 17)}, refs={"JointEdge": (-28.6, y0, z0)})
            print(s["status"], s["relations_not_added"])
            print(extrude_named(d, s, "Cut_TongueSides", cut=True, through=True))
        finally:
            fm.EditRollback(C.swMoveRollbackBarToEnd, "")
        report_state(d, "tongue")
    if "material" in DO:
        cast(d, "IPartDoc").SetMaterialPropertyName2("", "SOLIDWORKS Materials", "7075-T6 (SN)")
        m = mass(d)
        print({k: m[k] for k in ("mass_g", "volume_mm3", "material")})
