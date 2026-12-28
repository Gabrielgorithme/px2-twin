"""TENSIONER-CHAMFER-CAD: Gabriel's edges back on his Tensioner, from the part saved 2026-12-26 (docs/cad/MOUNT-TAKEUP/Tensioner_hole.step).
Target: Tensioner_cad.step beside this file, within 0.02 mm. Part frame, mm: X forward, Y up (0 = the plate's top), Z sideways.
Tensioner_chamfer.step, the first design, is the same but for the four short climbs at the root: there the wall and the round do not meet
at 90 deg, and SolidWorks' chamfer opens to 1.9 mm where OpenCASCADE's stays near 1.0. Tensioner_cad.step is what was solved and drawn.

1. `Cut-Extrude7` (his 1 mm deep pocket under the middle) and its `Fillet_Pocket` go: the metal stays, its corner was the most stressed spot.
2. `Chamfer1`, his own 1.0 x 45 deg, is made again on his whole top edge too (middle, root, arm, rear corner, block), with the edges it has today.
3. The arm's edge widens to 2.0 out wide: one sketch, `Sketch_WideEdge`, its inner line; two cuts leaning 45 deg from it, top and underside; mirrored.
   Where the sketch is 1.0 from the outline the cut lies in Chamfer1's own plane, so nothing ends in a step.
4. `Chamfer_Slot` (0.5 x 45 deg) is made again on all four edges of the two knob holes: today the hole on the +Z side has none on top."""
import math

EDITS = ["Components/Tensioner.SLDPRT"]
V_START = 29050.202
V_END = 28507.853
SIDES = {"plane_flip": True, "top_dir": False, "low_dir": True, "inward": False, "start_flip": True}


def drop(d, name):
    d.ClearSelection2(True)
    assert feature(d, name).Select2(False, 0), name
    assert cast(d.Extension, "IModelDocExtension").DeleteSelection2(C.swDelete_Absorbed), name


def edges(d):
    """Every edge with its two faces: (feature, kind, normal or axis, box in mm, radius)."""
    out = []
    for e in cast(bodies(d)[0], "IBody2").GetEdges():
        e = cast(e, "IEdge")
        fs = []
        for f in e.GetTwoAdjacentFaces2():
            f = cast(f, "IFace2")
            s = cast(f.GetSurface(), "ISurface")
            kind, v, r = ("plane", s.PlaneParams[:3], 0) if s.IsPlane() else ("cylinder", s.CylinderParams[3:6], round(s.CylinderParams[6] * 1e3, 3)) if s.IsCylinder() else ("other", (0, 0, 0), 0)
            fs.append((cast(f.GetFeature(), "IFeature").Name, kind, v, [q * 1e3 for q in f.GetBox()], r))
        out.append((e, fs))
    return out


def length(e):
    c = cast(e.GetCurve(), "ICurve")
    p = cast(e.GetCurveParams3(), "ICurveParamData")
    return c.GetLength3(p.UMinValue, p.UMaxValue) * 1e3


def along(es):
    """These edges in their order along the outline, from the block's rear end on the -Z side: one unbroken run, or it stops here."""
    left = []
    for e in es:
        p = cast(e.GetCurveParams3(), "ICurveParamData")
        left.append((e, *(tuple(round(v * 1e3, 2) + 0.0 for v in q) for q in (p.StartPoint, p.EndPoint))))
    at, out = (-3.2, 0.0, -10.55), []
    while left:
        q = [x for x in left if at in x[1:]]
        assert len(q) == 1, (at, len(q), len(left))
        left.remove(q[0])
        out.append(q[0][0])
        at = q[0][2] if q[0][1] == at else q[0][1]
    assert at == (-3.2, 0.0, 10.55), at
    return out


def level(f, y):
    return f[1] == "plane" and abs(abs(f[2][1]) - 1) < 1e-6 and abs(f[3][1] - y) < 1e-3


def upright(f):
    """A wall of the outline: not a screw hole's (R under 2.56), not the block's rear end. The knob holes' own edges are cut before this is asked."""
    n, kind, v, b, r = f
    if kind == "plane":
        return abs(v[1]) < 1e-6 and not b[3] < -3.0
    return kind == "cylinder" and abs(abs(v[1]) - 1) < 1e-6 and r > 2.56


def top_face(f):
    """The plate's top, the arm's top and the two rounds of the root between them."""
    n, kind, v, b, r = f
    return level(f, 0) or level(f, -4) or (kind == "cylinder" and abs(abs(v[0]) - 1) < 1e-6 and r > 2.9 and b[1] > -4.01 and b[0] > 29)


def slot_wall(f):
    n, kind, v, b, r = f
    z = sorted((abs(b[2]), abs(b[5])))
    return kind != "other" and abs(abs(v[1]) - (kind == "cylinder")) < 1e-6 and b[0] > 40 and b[3] < 64 and z[0] > 32 and z[1] < 47


def rim(f):
    """A wall of the outline a cutter goes round: the front, the arm and its rear edge; not the block, the arm's root nor the rear corner."""
    n, kind, v, b, r = f
    if not n.startswith(("Boss-Extrude", "Mirror1")) or slot_wall(f):
        return False
    if kind == "plane":
        return abs(v[1]) < 1e-6 and abs(abs(v[2]) - 1) > 1e-6 and b[3] > 35
    z = max(abs(b[2]), abs(b[5]))
    return kind == "cylinder" and abs(abs(v[1]) - 1) < 1e-6 and b[3] > 35 and not (r == 3 and z > 17)


def is_rear(w):
    return w[1] == "plane" and w[3][0] < 31


def today(d, pairs):
    """The 41 edges Chamfer1 holds now (DRYFIRE-PARTS-CAD's break_edges, unchanged): the underside first, SolidWorks refused another order."""
    one = []
    for e, (f, g) in pairs:
        a, b = rim(f), rim(g)
        if a and b:
            continue
        if not (a or b):
            continue
        w, o = (f, g) if a else (g, f)
        rear = is_rear(w)
        if level(o, -14):
            one.append((0 if level(o, -14) else 2 if level(o, 0) else 1, len(one), e))
        elif rear:
            continue
        elif level(o, 0) or (level(o, -5.1) and w[3][3] > 46.5) or o[0] == "Fillet22" or o[4] == 1.5:
            one.append((0 if level(o, -14) else 2 if level(o, 0) else 1, len(one), e))
        elif o[1] == "plane" and abs(abs(o[2][2]) - 1) < 1e-6 and o[3][0] > 46:
            one.append((0 if level(o, -14) else 2 if level(o, 0) else 1, len(one), e))
    assert len(one) == 41, len(one)
    return [e for _, _, e in sorted(one, key=lambda q: q[:2])]


def chamfer(d, name, width, picked):
    d.ClearSelection2(True)
    for e in picked:
        assert cast(e, "IEntity").Select4(True, None)
    f = cast(d.FeatureManager, "IFeatureManager").InsertFeatureChamfer(0, 1, width / 1e3, math.pi / 4, 0, 0, 0, 0)
    assert f is not None, (name, len(picked), whats_wrong(d))
    cast(f, "IFeature").Name = name
    dim_rename(d, "D1@" + name, "Edge_W")
    dim_rename(d, "D2@" + name, "Edge_A")


def holes(d):
    """The knob holes' four round edges, each perhaps in two halves."""
    es = [e for e, (f, g) in edges(d) if slot_wall(f) != slot_wall(g) and any(level(q, y) for q in (f, g) for y in (-4, -14))]
    n = sum(length(e) for e in es)
    assert abs(n - 4 * math.pi * 10.1) < 0.1, (len(es), n)
    chamfer(d, "Chamfer_Slot", 0.5, es)


def chain(d):
    """Chamfer1 again, one feature: today's 41 edges and his whole top edge."""
    pairs = edges(d)
    low, top = today(d, pairs), []
    for e, (f, g) in pairs:
        a, b = (f, g) if upright(f) else (g, f)
        if upright(a) and top_face(b) and not upright(b):
            top.append(e)
    assert len(top) == 43, len(top)
    top = along(top)                                             # SolidWorks refuses the same edges in the body's own order
    low = [e for e in low if not any(swApp.IsSame(e, t) == 1 for t in top)]
    chamfer(d, "Chamfer1", 1, low + top)
    return {"top": len(top), "others": len(low)}


def wide_sketch(d):
    """The inner line of the 2.0 mm edge on the arm's top face, closed well outside the arm. Its rounds share the centres of Sketch_Arm.
    It ends (FrontEnd_Z, FadeEnd_L) at least 1.0 past where it meets Chamfer1's line and before the root starts to climb at Z 22.85: further would undercut the root."""
    plane_named(d, "Plane_ArmTop", "Top Plane", 4, flip=SIDES["plane_flip"], offset_name="ArmTop_Y")
    P = {"QC": (62.0, -16.3), "NC": (57.5, -38.4), "BC": (50.5, -40.0), "LC": (46.1, -37.8), "FE": (56.24, -23.3), "PQ": (57.12, -23.90), "PF": (64.03, -28.38), "A1": (55.02, -50.19), "A2": (48.69, -48.86),
         "B1": (45.56, -47.54), "B2": (41.42, -44.78), "RT": (37.93, -39.88), "P1": (36.94, -36.05), "S1C": (-1.77, -46.13), "M": (34.86, -30.07), "S2C": (71.50, -14.02), "P0": (32.79, -24.10), "RE": (32.54, -23.13),
         "R0": (29.5, -15.5), "R9": (36.0, -40.4), "O1": (59.0, -20.0), "O2": (80.0, -20.0), "O3": (80.0, -60.0), "O4": (24.0, -60.0), "O5": (24.0, -21.0)}
    near = lambda *p: sketch_ref(d, "Sketch_Arm", near=p)  # noqa: E731
    return sketch_from_intent(
        d, "Sketch_WideEdge", "Plane_ArmTop", points={k: (x, -4.0, z) for k, (x, z) in P.items()},
        refs={"QR": near(62.02, -16.35), "NR": near(57.5, -38.45), "BR": near(50.55, -40.05), "LR": near(46.11, -37.75), "R0R": near(29.51, -15.53), "R9R": near(36.0, -40.38)},
        entities={"Blend": ("arc", "QC", "FE", "PQ", "cw"), "Front": ("line", "PQ", "PF"), "Nose": ("arc", "NC", "PF", "A1", "ccw"), "Tip": ("line", "A1", "A2"), "Bend": ("arc", "BC", "A2", "B1", "ccw"),
                  "Back": ("line", "B1", "B2"), "RearEnd": ("arc", "LC", "B2", "RT", "ccw"), "Rear": ("line", "RT", "P1"), "Fade1": ("arc", "S1C", "P1", "M", "cw"), "Fade2": ("arc", "S2C", "M", "P0", "ccw"),
                  "RearIn": ("line", "P0", "RE"), "Out5": ("line", "RE", "O5"), "Out4": ("line", "O5", "O4"), "Out3": ("line", "O4", "O3"), "Out2": ("line", "O3", "O2"), "Out1": ("line", "O2", "O1"),
                  "Out0": ("line", "O1", "FE"), "RearEdge": ("c-line", "R0", "R9")},
        relations=[("coincident", "QC", "QR"), ("coincident", "NC", "NR"), ("coincident", "BC", "BR"), ("coincident", "LC", "LR"), ("coincident", "R0", "R0R"), ("coincident", "R9", "R9R"),
                   ("tangent", "Blend", "Front"), ("tangent", "Front", "Nose"), ("tangent", "Nose", "Tip"), ("tangent", "Tip", "Bend"), ("tangent", "Bend", "Back"), ("tangent", "Back", "RearEnd"), ("tangent", "RearEnd", "Rear"),
                   ("parallel", "Rear", "RearEdge"), ("tangent", "Rear", "Fade1"), ("tangent", "Fade1", "Fade2"), ("tangent", "Fade2", "RearIn"), ("parallel", "RearIn", "RearEdge"), ("equal", "Fade1", "Fade2"),
                   ("perpendicular", "Out5", "RearIn"), ("coincident", "QC", "Out0"), ("along_z", "Out4"), ("along_x", "Out3"), ("along_z", "Out2"), ("along_x", "Out1")],
        dims={"Nose_Ri": ("rad", "Nose", 12), "Bend_Ri": ("rad", "Bend", 9), "RearEnd_Ri": ("rad", "RearEnd", 8.45), "Blend_Ri": ("rad", "Blend", 9), "Fade_R": ("rad", "Fade1", 40), "Rear_W": ("dist", "RearEdge", "RearIn", 1),
              "Fade_Z": ("z", "O", "P0", 24.1), "FadeEnd_L": ("len", "RearIn", 1), "FrontEnd_Z": ("z", "O", "FE", 23.3), "Out_X": ("x", "O", "O2", 80), "Out_Z": ("z", "O", "O3", 60), "In_X": ("x", "O", "O4", 24), "Out0_L": ("len", "Out0", 4)},
        why={"RearEnd_Ri": "Sketch_Arm's RearEnd_R 10.45 less the 2.0 edge"})


def lean(d, name, low):
    """A cut 2.3 deep whose wall leans 45 deg outwards from the sketch: from the arm's top face down, or (low) from its underside up."""
    d.ClearSelection2(True)
    assert feature(d, "Sketch_WideEdge").Select2(False, 0)
    v = mass(d)["volume_mm3"]
    f = cast(d.FeatureManager, "IFeatureManager").FeatureCut4(
        True, False, SIDES["low_dir"] if low else SIDES["top_dir"], 0, 0, 2.3e-3, 0, True, False, SIDES["inward"], False, math.pi / 4, 0, False, False, False, False, False, True, True, False, False, False,
        3 if low else 0, 0.010 if low else 0, SIDES["start_flip"], False)
    assert f is not None, (name, whats_wrong(d))
    cast(f, "IFeature").Name = name
    dim_rename(d, "D1@" + name, "Wide_Depth")
    dim_rename(d, "D3@" + name, "Lean_A")
    if low:
        dim_rename(d, "D19@" + name, "Arm_T")
    dv = v - mass(d)["volume_mm3"]
    assert 90 < dv < 130, (name, dv, "one arm loses about 112 mm3 a face: a sign in SIDES is wrong")
    return round(dv, 2)


def mirror(d):
    d.ClearSelection2(True)
    sd = cast(cast(d.SelectionManager, "ISelectionMgr").CreateSelectData(), "ISelectData")
    ext = cast(d.Extension, "IModelDocExtension")
    assert ext.SelectByID2("Front Plane", "PLANE", 0, 0, 0, False, 2, None, 0), "Front Plane"
    for n in ("Cut_WideEdgeTop", "Cut_WideEdgeUnder"):
        assert ext.SelectByID2(n, "BODYFEATURE", 0, 0, 0, True, 1, None, 0), n
    f = cast(d.FeatureManager, "IFeatureManager").InsertMirrorFeature2(False, False, False, False, 0)
    assert f is not None, whats_wrong(d)
    cast(f, "IFeature").Name = "Mirror_WideEdge"


def edit(root):
    d = open_doc(root + "/" + EDITS[0])
    activate(d)
    v0 = mass(d)["volume_mm3"]
    assert abs(v0 - V_START) < 0.01, v0
    assert abs(dim(d, "Edge_W@Chamfer1")["value_mm"] - 1.0) < 1e-6
    for n in ("Chamfer1", "Chamfer_Slot", "Fillet_Pocket", "Cut-Extrude7"):
        drop(d, n)
    d.EditRebuild3()
    assert not whats_wrong(d), whats_wrong(d)
    holes(d)
    picked = chain(d)
    wide_sketch(d)
    cuts = [lean(d, "Cut_WideEdgeTop", False), lean(d, "Cut_WideEdgeUnder", True)]
    mirror(d)
    d.EditRebuild3()
    assert not whats_wrong(d), whats_wrong(d)
    v1 = mass(d)["volume_mm3"]
    assert abs(v1 - V_END) < 0.01, v1
    return {"volume_mm3": [v0, v1], "chamfer1": picked, "wide_cuts_mm3": cuts}
