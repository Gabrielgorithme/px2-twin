"""CAM-FLOW-CAD: the smooth cam t5 (docs/cam_tracks) drawn in LeftCam by correcting his own sketches. Runs inside SolidWorks on the ACTIVE part (sw_run_script).
Nothing is saved here. Set STEPS (list of step names) before exec to run some of them only; the order is that of `ORDER`. Part frame, mm, axle at O, +z = string side."""
d = active_doc()
m = cast(d, "IModelDoc2")
fm = cast(m.FeatureManager, "IFeatureManager")
FRAME = "frame coordinate from the bow model"
POST, H1, DEAD = (12.5805, 8.5594), (-8.1149, 21.332), (0.4394, -22.5068)
TOP = "Top Plane"
R_NECK = math.hypot(*POST) - 7.5                                        # the neck's arc touches the hub's R7.5



def P(**k):
    return {n: (*v, 0.0) if len(v) == 2 else v for n, v in k.items()}


def drop(names, children=0):
    """Deletes features with what they absorbed; missing names are an error."""
    ext = cast(m.Extension, "IModelDocExtension")
    m.ClearSelection2(True)
    for n in names:
        assert feature(d, n).Select2(True, 0), n
    assert ext.DeleteSelection2(1 | children), names


def show(r):
    print("   ", {k: v for k, v in r.items() if k not in ("ids", "axes")} if isinstance(r, dict) else r)
    assert not (isinstance(r, dict) and r.get("errors")), r
    return r


def seg(sketch, at):
    """The line or arc of an earlier sketch that passes through part point `at` (x, y): for refs. A model edge would be lost when SolidWorks rolls back to edit."""
    import sketch_intent as SI
    sk = cast(feature(d, sketch).GetSpecificFeature2(), "ISketch")
    t = cast(cast(sk.ModelToSketchTransform, "IMathTransform").Inverse(), "IMathTransform").ArrayData
    u, v = at[0] * t[0] + at[1] * t[1], at[0] * t[3] + at[1] * t[4]
    pts, segs = SI._H()._sk_read(sk)
    best = None
    for s in segs:
        q = [(pts[s[k]]["x"] * 1e3, pts[s[k]]["y"] * 1e3) for k in ("pc", "p0", "p1") if s.get(k) is not None]
        if s["kind"] == "line":
            (a, b), (c, e) = q
            w = abs((c - a) * (v - b) - (e - b) * (u - a)) / math.dist(*q)
        elif s["kind"] == "arc":
            w = abs(math.dist(q[0], (u, v)) - math.dist(q[0], q[1]))
        else:
            continue
        if s["kind"] == "line" and max(math.dist(q[0], (u, v)), math.dist(q[1], (u, v))) > math.dist(*q) + 0.1:
            continue
        if best is None or w < best[0]:
            best = (w, s)
    assert best[0] < 0.01, (sketch, at, best[0])
    return SI._Ref(best[1]["obj"], "ISketchSegment")


def on(c, r, a):
    return c[0] + r * math.cos(math.radians(a)), c[1] + r * math.sin(math.radians(a))


def strip():
    """Everything after his window and hole cuts goes (the patches of 12-13 to 12-23), and the four approximated grooves with their rounds."""
    fs = [f for f in features(d) if not ftype(f).endswith("Folder")]
    names = [f.Name for f in fs]
    tail = names[names.index("Fillet4"):]
    own = [n for n in tail if ftype(feature(d, n)) != "ProfileFeature"]
    keep = ("Fillet_PostRoots",)
    for n in reversed(own):
        if n not in keep and any(f.Name == n for f in features(d)):
            drop([n])
    left = [f.Name for f in features(d) if f.Name in tail and f.Name not in keep]
    for n in reversed(left):
        if any(f.Name == n for f in features(d)):
            drop([n])
    for n in ("Cut-Revolve1", "Cut-Revolve3", "Cut-Sweep2", "CompCurve2", "Cut-Revolve2", "Fillet2"):
        drop([n])
    for n in ("Sketch3", "Sketch4", "Sketch6", "Sketch11"):
        if any(f.Name == n for f in features(d)):
            drop([n])
    print([f.Name for f in features(d) if not ftype(f).endswith("Folder")], whats_wrong(d))


def string_plate():
    """Sketch1 becomes the whole string-side outline; his Sketch9 (neck and cable post stuck on it) is no longer needed."""
    show(sketch_edit(
        d, "Sketch1", remove=["Line5", "Line6"],
        points=P(CP=H1, SP=POST, W=(107.46, 2.92), a=(-0.509, 23.812), b=(5.2445, 6.1673), r0=(-13.4761, 27.2698),
                 **{"Arc5.end": (-30.5815, 11.8253), "Arc14.start": (7.4972, 0.2037), "Arc14.end": (6.2009, 4.2189), "Arc4.end": (10.1686, -20.1953)}),
        entities={"Waist": ("arc", "W", "Arc4.end", "Arc14.start", "cw"), "NeckArc": ("arc", "SP", "Arc14.end", "b", "cw"),
                  "NeckEdge": ("line", "b", "a"), "CablePost": ("arc", "CP", "a", "r0", "ccw"), "RimEdge": ("line", "r0", "Arc5.end")},
        relations=[("tangent", "Waist", "Arc4"), ("tangent", "Waist", "Arc14"), ("tangent", "NeckArc", "Arc14"), ("tangent", "NeckEdge", "NeckArc"),
                   ("tangent", "NeckEdge", "CablePost"), ("tangent", "RimEdge", "CablePost"), ("tangent", "RimEdge", "Arc5")],
        dims={"StringPost_X": ("x", "O", "SP", 12.5805), "StringPost_Y": ("y", "O", "SP", 8.5594), "CablePost_X": ("x", "O", "CP", 8.1149),
              "CablePost_Y": ("y", "O", "CP", 21.332), "CablePost_R": ("rad", "CablePost", 8), "Waist_R": ("rad", "Waist", 100)},
        why={"StringPost_X": FRAME, "StringPost_Y": FRAME, "CablePost_X": FRAME, "CablePost_Y": FRAME}))


def arm():
    """Sketch2: the arm's pull side in one straight edge, rounded into the hub by R4 where the hub's radius points 10 deg below x."""
    show(sketch_edit(
        d, "Sketch2", remove=["Line33", "Arc37", "Line35", "Line36"],
        points=P(X=(11, 0), RC=(14.7721, -2.6047), s0=(11.4395, -0.3926), **{"Arc39.end": (10.8329, -1.9101), "Arc38.start": (15.9132, 6.3473)}),
        entities={"AxisX": ("c-line", "O", "X"), "RoundDir": ("c-line", "O", "Arc39.end"), "ArmRound": ("arc", "RC", "Arc39.end", "s0", "cw"),
                  "ArmSide": ("line", "s0", "Arc38.start")},
        relations=[("along_x", "AxisX"), ("coincident", "X", "Arc39"), ("tangent", "ArmRound", "Arc39"), ("tangent", "ArmSide", "ArmRound"), ("tangent", "ArmSide", "Arc38")],
        dims={"ArmRound_R": ("rad", "ArmRound", 4), "ArmRound_A": ("angle", "AxisX", "RoundDir", 10)}))


def cable_post():
    """His cable post below z 0 and its hole now follow the outline of Sketch1."""
    show(sketch_edit(d, "Sketch10", remove=["Arc1"], points=P(C=H1), entities={"CablePost": ("circle", "C", 16)}, relations=[("coradial", "CablePost", "OUTLINE")],
                     refs={"OUTLINE": seg("Sketch1", on(H1, 8, 70))}))
    show(sketch_edit(d, "Sketch12", remove=["Arc1"], points={"C": (*H1, -4.2)}, entities={"PostHole": ("circle", "C", 7)}, relations=[("concentric", "PostHole", "OUTLINE")],
                     dims={"PostHole_D": ("dia", "PostHole", 7)}, refs={"OUTLINE": seg("Sketch1", on(H1, 8, 70))}))


def windows():
    """Sketch15: window 1 keeps 4 mm to the new rim edge; window 4 (by the dead end) keeps 3 mm to the groove's edge and runs parallel to the waist.
    Then Sketch9 (neck and cable post stuck on the old outline) has nothing left to do and goes."""
    sm = cast(m.SketchManager, "ISketchManager")
    feature(d, "Sketch15").Select2(False, 0)
    m.EditSketch()
    rm = cast(cast(sm.ActiveSketch, "ISketch").RelationManager, "ISketchRelationManager")
    lost = rm.GetRelations(1) or ()                                     # the two that held window 1 to Sketch9's rim edge
    assert len(lost) == 2, len(lost)
    for r in lost:
        rm.DeleteRelation(r)
    sm.InsertSketch(True)
    show(sketch_edit(
        d, "Sketch15", remove=["Line12", "Arc14"],
        points=P(T1=(2.0578, -15.5), T2=(-2.2204, -15.5), W=(107.46, 2.92), a=(5.7887, -21.2368), b=(4.5195, -15.0699), c=(2.0578, -13), e=(-2.2204, -13),
                 **{"Arc13.end": (5.7887, -21.2368), "Line13.start": (-4.5392, -14.5655), "Arc13.start": (0.4394, -28.0068), "Arc15.start": (-6.254, -28.0068), "Arc15.end": (-8.5727, -24.5724)}),
        entities={"Window4_In": ("arc", "W", "Arc13.end", "b", "cw"), "Corner_InTop": ("arc", "T1", "b", "c", "ccw"), "Window4_Top": ("line", "c", "e"),
                  "Corner_RibTop": ("arc", "T2", "e", "Line13.start", "ccw")},
        relations=[("concentric", "Window4_In", "WAIST"), ("tangent", "Window4_In", "Arc13"), ("tangent", "Corner_InTop", "Window4_In"), ("tangent", "Corner_InTop", "Window4_Top"),
                   ("along_x", "Window4_Top"), ("tangent", "Corner_RibTop", "Window4_Top"), ("tangent", "Corner_RibTop", "Line13"), ("equal", "Corner_InTop", "Arc15"),
                   ("equal", "Corner_RibTop", "Arc15"), ("parallel", "Line1", "RIM")],
        dims={"Window4_Top_Y": ("y", "O", "c", 13), "Rim_W": ("dist", "Line1", "RIM", 4)},
        refs={"WAIST": seg("Sketch1", (7.4601, 2.92)), "RIM": seg("Sketch1", (-22.0288, 19.5475))}))
    print(set_dim(d, "D8@Sketch15", value_mm=5.5))
    gone = {f.Name for f in features(d)}
    drop(["Boss-Extrude7"])
    for n in ("Sketch9", "Plane2", "Axis2", "Plane1"):
        if any(f.Name == n for f in features(d)):
            drop([n])
    drop(["Fillet1"])                                                   # the same R1 rounds on the new edges
    W = [(-25.0653, 11.4168), (-20.5983, -0.7160), (-16.8191, -12.0820), (-2.9073, -28.0068)]
    show(fillet_named(d, "Fillet_Windows_R1", 1, [(x, y, z) for x, y in W for z in (0, 4.2)] + [(H1[0] + 3.5, H1[1], z) for z in (-4.2, 4.2)], "WindowRound_R"))
    print("gone", sorted(gone - {f.Name for f in features(d)}))


def bar(before=None):
    """Rollback bar in front of a feature, or back to the end."""
    assert fm.EditRollback(3 if before else 1, before or ""), before


def point(sketch, at):
    """A point of an earlier sketch at part point `at` (x, y)."""
    sk = cast(feature(d, sketch).GetSpecificFeature2(), "ISketch")
    t = cast(cast(sk.ModelToSketchTransform, "IMathTransform").Inverse(), "IMathTransform").ArrayData
    return sketch_ref(d, sketch, near=(at[0] * t[0] + at[1] * t[1], at[0] * t[3] + at[1] * t[4]))


def plate():
    """The 0.6 plate between hub, cable post and neck, one outline (it replaces six patches)."""
    bar("Sketch5")
    s = show(sketch_from_intent(
        d, "Sketch_NeckPlate", TOP,
        P(H=(-10.95, 1.0477), C=H1, p=(-14.8352, 16.9918), a=(-0.509, 23.812), e=(2.233, 15.4028), N=(6.9867, 16.9529), f=(7.5822, 11.9885), t=(-1.3102, 10.9217), S=(-35.8363, 3.4289)),
        {"StepEdge": ("arc", "S", "H", "p", "ccw"), "AlongPost": ("arc", "C", "p", "a", "ccw"), "NeckEdge": ("line", "a", "e"), "NeckRound": ("arc", "N", "e", "f", "ccw"),
         "ArmTop": ("line", "f", "t"), "AlongHub": ("arc", "O", "t", "H", "ccw")},
        [("coincident", "C", "CPOST"), ("coincident", "a", "NECK_END"), ("coincident", "e", "NECK"), ("coincident", "t", "HUB_END"), ("coincident", "f", "ARM_TOP"),
         ("tangent", "StepEdge", "AlongHub"), ("tangent", "StepEdge", "AlongPost"), ("tangent", "NeckRound", "NeckEdge"), ("tangent", "NeckRound", "ArmTop")],
        {"Step_R": ("rad", "StepEdge", 25), "NeckRound_R": ("rad", "NeckRound", 5)},
        refs={"CPOST": point("Sketch1", H1), "NECK_END": point("Sketch1", (-0.509, 23.812)), "NECK": seg("Sketch1", (2.4, 14.9)), "HUB_END": point("Sketch2", (-1.3102, 10.9217)),
              "ARM_TOP": seg("Sketch2", (5.0, 11.6787))}))
    show(extrude_named(d, s, "Boss_NeckPlate", 0.6, "Plate_T", back_mm=0.1, back_name="IntoHub_T", toward="-z"))
    bar()


def post_foot():
    """The string post's foot: the arm's end 1.6 higher, then turned to the foot's curve."""
    r7 = lambda a: on(POST, 7, a)  # noqa: E731
    A, B = (12.1041, 12.5309), (15.9132, 6.3473)
    u = (-0.99288, -0.11914)
    q1 = (A[0] + u[0] * 33 ** .5, A[1] + u[1] * 33 ** .5)
    w = (11.4395 - 15.9132, -0.3926 - 6.3473)
    L = math.hypot(*w)
    q2 = (B[0] + w[0] / L * 33 ** .5, B[1] + w[1] / L * 33 ** .5)
    s = show(sketch_from_intent(
        d, "Sketch_PostFoot", TOP, P(S=POST, A=A, B=B, q1=q1, q2=q2),
        {"PostEnd": ("arc", "S", "B", "A", "ccw"), "ArmTop": ("line", "A", "q1"), "Reach": ("arc", "S", "q1", "q2", "ccw"), "ArmSide": ("line", "q2", "B")},
        [("coincident", "S", "SPOST"), ("coincident", "A", "PA"), ("coincident", "B", "PB"), ("coincident", "q1", "ARM_TOP"), ("coincident", "q2", "ARM_SIDE")],
        {"Reach_R": ("rad", "Reach", 7)},
        refs={"SPOST": point("Sketch2", POST), "PA": point("Sketch2", A), "PB": point("Sketch2", B), "ARM_TOP": seg("Sketch2", (5.0, 11.6787)), "ARM_SIDE": seg("Sketch2", (13.6764, 2.9774))}))
    show(extrude_named(d, s, "Boss_PostFoot", 1.7, "FootTop_Z", toward="+z"))
    show(plane_named(d, "Plane_StringPost", plane_facing(d, "y"), through=point("Sketch5", POST)))
    x, y = POST
    RC = 5.5 + (6.5 ** 2 - 6.4 ** 2) ** .5
    T = ((RC * -1.5 + 5.5 * 8) / 6.5, (8.1 * -1.5 + 1.7 * 8) / 6.5)
    q = lambda r, z: (x + r, y, z)  # noqa: E731
    s = show(sketch_from_intent(
        d, "Sketch_PostFootCurve", "Plane_StringPost",
        {"Z0": q(0, 0), "Z1": q(0, 2.5), "A": q(RC, .1), "CB": q(RC, 8.1), "T": q(*T), "CS": q(5.5, 1.7), "C": q(4, 1.7), "D": q(4, 2.5), "E": q(7.2, 2.5), "F": q(7.2, .1)},
        {"Axis": ("c-line", "Z0", "Z1"), "Dish": ("arc", "CB", "A", "T", "ccw"), "Foot": ("arc", "CS", "T", "C", "ccw"), "AtPost": ("line", "C", "D"), "Over": ("line", "D", "E"),
         "Out": ("line", "E", "F"), "ArmFace": ("line", "F", "A")},
        [("coincident", "Z0", "SPOST"), ("along_z", "Axis"), ("along_z", "AtPost"), ("along_z", "Out"), ("along_x", "Over"), ("along_x", "ArmFace"), ("tangent", "Dish", "ArmFace"),
         ("tangent", "Dish", "Foot"), ("tangent", "Foot", "AtPost"), ("same_z", "Z1", "D")],
        {"Dish_R": ("rad", "Dish", 8), "Foot_R": ("rad", "Foot", 1.5), "ArmFace_Z": ("z", "Z0", "A", 0.1), "Foot_Z": ("z", "Z0", "C", 1.7), "Post_R": ("x", "Z0", "C", 4),
         "Clear_Z": ("z", "Z0", "D", 2.5), "Clear_R": ("x", "Z0", "E", 7.2)},
        refs={"SPOST": point("Sketch5", POST)}))
    show(revolve_named(d, s, "Cut_PostFoot", cut=True))


def fillets():
    """The rounds he mills: waist into hub, feet of the walls R0.5, foot of the hub under the neck R1.5."""
    show(fillet_named(d, "Fillet_WaistHub_R3", 3, [(8.00893, -7.54036, 0.05)], "WaistHub_R"))
    nk = on(POST, R_NECK, 208)
    show(fillet_named(d, "Fillet_Feet_R05", 0.5, [(*nk, 0.1), (*on((0, 0), 11, 250), 0.0)], "Feet_R"))
    show(fillet_named(d, "Fillet_HubFoot_R15", 1.5, [(3.0, 11.4388, -0.6), (*on(H1, 8, 285), -0.6)], "HubFoot_R"))


def cutter(name, start, side):
    """The head of his groove cutter (D6, edge R1.5, 3.0 thick) as a body of its own at the start of a path, its middle on the path. The D2.7 shank is left out:
    SolidWorks refuses to sweep the body with it, and it runs over air (tracks.py checks that)."""
    pl = "Plane_" + name
    show(plane_named(d, pl, plane_facing(d, "y"), through=point("Path_" + name, start)))
    q = lambda r, z: (start[0] + r, start[1], side * z)  # noqa: E731
    s = show(sketch_from_intent(
        d, "Sketch_%s_Cutter" % name, pl,
        {"Z0": q(0, 2.1), "A": q(0, .6), "B": q(1.5, .6), "M": q(1.5, 2.1), "E": q(1.5, 3.6), "K": q(0, 3.6)},
        {"Mid": ("point", "Z0"), "Axis": ("c-line", "A", "K"), "Tip": ("line", "A", "B"), "Edge": ("arc", "M", "B", "E", "cw" if side > 0 else "ccw"), "Back": ("line", "E", "K"), "Core": ("line", "K", "A")},
        [("coincident", "Z0", "START"), ("along_z", "Axis"), ("midpoint", "Z0", "Axis"), ("along_x", "Tip"), ("along_x", "Back"), ("tangent", "Edge", "Tip"), ("tangent", "Edge", "Back")],
        {"Cutter_T": ("len", "Axis", 3), "Cutter_R": ("x", "Z0", "M", 1.5)},
        refs={"START": point("Path_" + name, start)}))
    m.ClearSelection2(True)
    feature(d, s["sketch"]).Select2(False, 0)
    f = fm.FeatureRevolve2(True, True, False, False, False, False, 0, 0, 2 * math.pi, 0, False, False, 0, 0, 0, 0, 0, False, True, True)
    assert f is not None and len(bodies(d)) == 2, (f, len(bodies(d)))
    f = cast(f, "IFeature")
    f.Name = "Cutter_" + name


def solid_sweep(name):
    """The cutter's body moved along its path and taken off the cam."""
    ext = cast(m.Extension, "IModelDocExtension")
    bs = sorted((cast(b, "IBody2") for b in cast(d, "IPartDoc").GetBodies2(0, True)), key=lambda b: b.GetMassProperties(1.0)[3])
    m.ClearSelection2(True)
    assert ext.SelectByID2(bs[0].Name, "SOLIDBODY", 0, 0, 0, False, 1, None, 0) and ext.SelectByID2("Path_" + name, "SKETCH", 0, 0, 0, True, 4, None, 0)
    assert ext.SelectByID2(bs[-1].Name, "SOLIDBODY", 0, 0, 0, True, 2048, None, 0)
    f = fm.CreateFeature(cast(fm.CreateDefinition(C.swFmSweepCut), "ISweepFeatureData"))
    assert f is not None, "solid sweep refused: " + name
    f = cast(f, "IFeature")
    f.Name = "Cut_" + name
    show({"feature": f.Name, "volume_mm3": mass(d)["volume_mm3"], "bodies": len(bodies(d)), "errors": whats_wrong(d)})


def mid_plane(side):
    """The plane half-way up a groove layer, 2.1 from the cam's middle: the cutter's centre path is drawn there."""
    n = "Plane_StringGrooves" if side > 0 else "Plane_CableGrooves"
    if not any(f.Name == n for f in features(d)):
        up = cast(cast(feature(d, TOP).GetSpecificFeature2(), "IRefPlane").Transform, "IMathTransform").ArrayData[8]
        show(plane_named(d, n, TOP, offset_mm=2.1, flip=(up * side < 0), offset_name="Mid_Z"))
    return n


def cable_path():
    a = on(H1, 9.5, 220.4)
    lead = (a[0] - 4.7 * math.cos(math.radians(130.4)), a[1] - 4.7 * math.sin(math.radians(130.4)))
    b = on((0, 0), 12.5, 308.5)
    e = (b[0] + 5.5 * math.cos(math.radians(38.5)), b[1] + 5.5 * math.sin(math.radians(38.5)))
    show(sketch_from_intent(
        d, "Path_CableGroove", mid_plane(-1),
        P(C=H1, L=lead, a=a, t1=(-2.4956, 13.6721), t2=(-7.3938, 10.0788), b=b, e=e, X=(12.5, 0), Y=(H1[0] - 9.5, H1[1])),
        {"Leg": ("line", "L", "a"), "RoundPost": ("arc", "C", "a", "t1", "cw"), "PostToHub": ("line", "t1", "t2"), "RoundHub": ("arc", "O", "t2", "b", "ccw"), "Out": ("line", "b", "e"),
         "PostLevel": ("c-line", "C", "Y"), "PostIn": ("c-line", "C", "a"), "HubLevel": ("c-line", "O", "X"), "HubOut": ("c-line", "O", "b")},
        [("coincident", "C", "CPOST"), ("tangent", "Leg", "RoundPost"), ("tangent", "RoundPost", "PostToHub"), ("tangent", "PostToHub", "RoundHub"), ("tangent", "RoundHub", "Out"),
         ("along_x", "PostLevel"), ("coincident", "Y", "RoundPost"), ("along_x", "HubLevel"), ("coincident", "X", "RoundHub")],
        {"RoundPost_R": ("rad", "RoundPost", 9.5), "RoundHub_R": ("rad", "RoundHub", 12.5), "PostIn_A": ("angle", "PostLevel", "PostIn", 40.4), "HubOut_A": ("angle", "HubLevel", "HubOut", 51.5),
         "Leg_L": ("len", "Leg", 4.7), "Out_L": ("len", "Out", 5.5)},
        why={"PostIn_A": "where the cable's leg leaves the post in the bow model, less 8 deg"},
        refs={"CPOST": point("Sketch1", H1)}))
    return lead


def cable_groove():
    cutter("CableGroove", cable_path(), -1)
    solid_sweep("CableGroove")


def post_groove():
    a, b = on(POST, 5.5, -35), on(POST, 5.5, 207.2)
    lead = (a[0] + 4.5 * math.cos(math.radians(-125)), a[1] + 4.5 * math.sin(math.radians(-125)))
    e = (b[0] + 16 * math.cos(math.radians(297.2)), b[1] + 16 * math.sin(math.radians(297.2)))
    show(sketch_from_intent(
        d, "Path_PostGroove", mid_plane(1), P(S=POST, L=lead, a=a, b=b, e=e, X=(POST[0] + 5.5, POST[1]), Y=(POST[0] - 5.5, POST[1])),
        {"LegIn": ("line", "L", "a"), "RoundPost": ("arc", "S", "a", "b", "ccw"), "LegOut": ("line", "b", "e"), "LevelIn": ("c-line", "S", "X"), "In": ("c-line", "S", "a"),
         "LevelOut": ("c-line", "S", "Y"), "Out": ("c-line", "S", "b")},
        [("coincident", "S", "SPOST"), ("tangent", "LegIn", "RoundPost"), ("tangent", "RoundPost", "LegOut"), ("along_x", "LevelIn"), ("along_x", "LevelOut"),
         ("coincident", "X", "RoundPost"), ("coincident", "Y", "RoundPost")],
        {"RoundPost_R": ("rad", "RoundPost", 5.5), "In_A": ("angle", "LevelIn", "In", 35), "Out_A": ("angle", "LevelOut", "Out", 27.2), "LegIn_L": ("len", "LegIn", 4.5),
         "LegOut_L": ("len", "LegOut", 16)},
        refs={"SPOST": point("Sketch5", POST)}, why={"Out_A": "where the string's leg leaves the post in the bow model, less 12 deg"}))
    cutter("PostGroove", lead, 1)
    solid_sweep("PostGroove")


def string_groove():
    """The path stays 1.5 outside his track (Sketch1): every arc shares its centre with the track's, so the track still drives the groove."""
    t = 132.0788
    C5, LOBE = (-26.5606, 7.372), (0.4394, 0.4932)
    a, z = on(H1, 9.5, 60), on(DEAD, 11.5, 3.1)
    lead = (a[0] + 16 * math.cos(math.radians(-30)), a[1] + 16 * math.sin(math.radians(-30)))
    e = (z[0] + 13 * math.cos(math.radians(93.1)), z[1] + 13 * math.sin(math.radians(93.1)))
    show(sketch_from_intent(
        d, "Path_StringGroove", mid_plane(1),
        P(C=H1, R=C5, T=LOBE, D=DEAD, L=lead, a=a, b=on(H1, 9.5, t), c=on(C5, 7.5, t), f=on(C5, 7.5, 180), g=on(LOBE, 34.5, 180), h=on(LOBE, 34.5, 270), z=z, e=e,
          X=(H1[0] + 9.5, H1[1]), Y=(DEAD[0] + 11.5, DEAD[1])),
        {"RunIn": ("line", "L", "a"), "RoundPost": ("arc", "C", "a", "b", "ccw"), "Rim": ("line", "b", "c"), "Rear": ("arc", "R", "c", "f", "ccw"), "Flat": ("line", "f", "g"),
         "Track": ("arc", "T", "g", "h", "ccw"), "DeadEnd": ("arc", "D", "h", "z", "ccw"), "RunOut": ("line", "z", "e"),
         "PostLevel": ("c-line", "C", "X"), "In": ("c-line", "C", "a"), "EndLevel": ("c-line", "D", "Y"), "Out": ("c-line", "D", "z")},
        [("concentric", "RoundPost", "K_POST"), ("concentric", "Rear", "K_REAR"), ("concentric", "Track", "K_TRACK"), ("concentric", "DeadEnd", "K_DEAD"), ("parallel", "Rim", "K_RIM"),
         ("tangent", "RunIn", "RoundPost"), ("tangent", "RoundPost", "Rim"), ("tangent", "Rim", "Rear"), ("tangent", "Rear", "Flat"), ("along_y", "Flat"), ("tangent", "Flat", "Track"),
         ("tangent", "Track", "DeadEnd"), ("tangent", "DeadEnd", "RunOut"), ("along_x", "PostLevel"), ("along_x", "EndLevel"), ("coincident", "X", "RoundPost"), ("coincident", "Y", "DeadEnd")],
        {"TrackToCutter_W": ("dist", "Rim", "K_RIM", 1.5), "In_A": ("angle", "PostLevel", "In", 60), "Out_A": ("angle", "EndLevel", "Out", 3.1), "RunIn_L": ("len", "RunIn", 16),
         "RunOut_L": ("len", "RunOut", 13)},
        refs={"K_POST": seg("Sketch1", on(H1, 8, 90)), "K_REAR": seg("Sketch1", on(C5, 6, 155)), "K_TRACK": seg("Sketch1", on(LOBE, 33, 225)), "K_DEAD": seg("Sketch1", on(DEAD, 10, -40)),
              "K_RIM": seg("Sketch1", (-22.0288, 19.5475))},
        why={"Out_A": "7 deg past where the string's tail leaves the dead end in the bow model"}))
    cutter("StringGroove", lead, 1)
    solid_sweep("StringGroove")


def names():
    """Every dimension says what it is, his own ones too; a value that must stay odd says why."""
    for old, new in (("Boss-Extrude1", "Boss_StringPlate"), ("Boss-Extrude2", "Boss_HubArm"), ("Boss-Extrude8", "Boss_CablePost"), ("Boss-Extrude3", "Boss_StringPost"),
                     ("Cut-Extrude3", "Cut_Windows"), ("Cut-Extrude2", "Cut_PostHole"), ("Sketch1", "Sketch_StringPlate"), ("Sketch2", "Sketch_HubArm"), ("Sketch10", "Sketch_CablePost"),
                     ("Sketch5", "Sketch_StringPost"), ("Sketch15", "Sketch_Windows"), ("Sketch12", "Sketch_PostHole")):
        feature(d, old).Name = new
    his = "his window drawing, kept"
    for old, new, why in (
            ("D1@Sketch_StringPlate", "Bore_D", None), ("D2@Sketch_StringPlate", "Track_A", None), ("D3@Sketch_StringPlate", "Hub_D", None), ("D4@Sketch_StringPlate", "DeadEnd_R", None),
            ("D1@Sketch_HubArm", "Hub_R", None), ("D2@Sketch_HubArm", "ArmEnd_R", None), ("D4@Sketch_HubArm", "StringPost_Y", FRAME), ("D5@Sketch_HubArm", "StringPost_X", FRAME),
            ("D1@Sketch_StringPost", "StringPost_D", None), ("D2@Sketch_StringPost", "StringPost_Y", FRAME), ("D3@Sketch_StringPost", "StringPost_X", FRAME),
            ("D1@Sketch_Windows", "Window1_R", None), ("D2@Sketch_Windows", "OuterCorners_D", None), ("D4@Sketch_Windows", "Rib12_W", None), ("D5@Sketch_Windows", "Window2_R", None),
            ("D6@Sketch_Windows", "InnerCorners_D", None), ("D7@Sketch_Windows", "Rib23_W", None), ("D8@Sketch_Windows", "Window4_DeadEnd_R", None), ("D9@Sketch_Windows", "Window3_R", his),
            ("D10@Sketch_Windows", "Rib34_W", None), ("D11@Sketch_Windows", "Window1_A", None), ("D12@Sketch_Windows", "Window2_A", None), ("D13@Sketch_Windows", "Window3_L", None), ("D14@Sketch_Windows", "Window4_R", None),
            ("D1@Cut_Windows", "Depth", None), ("D1@Boss_StringPlate", "StringLayer_T", None), ("D1@Boss_HubArm", "CableLayer_T", None), ("D2@Boss_HubArm", "IntoPlate_T", None), ("D1@Boss_CablePost", "CableLayer_T", None),
            ("D1@Boss_StringPost", "StringLayer_T", None), ("D1@Sketch14", "Hub_D", None), ("D2@Sketch14", "Bore_D", None)):
        if m.Parameter(old) is not None:
            dim_rename(d, old, new, why=why)
        else:
            print("not there:", old)
    for n in ("StringPost_X", "StringPost_Y", "CablePost_X", "CablePost_Y"):
        dim_rename(d, n + "@Sketch_StringPlate", why=FRAME)
    feature(d, "Sketch14").Name = "Sketch_HubCircles"                   # his two circles, used by nothing in the part


ORDER = [strip, string_plate, arm, cable_post, windows, plate, post_foot, fillets, cable_groove, post_groove, string_groove, names]
for f in ORDER:
    if "STEPS" not in globals() or f.__name__ in STEPS:
        t = time.time()
        f()
        print("%-14s %5.1f s" % (f.__name__, time.time() - t), "features", len([x for x in features(d) if not ftype(x).endswith("Folder")]), "bodies", len(bodies(d)), "vol", mass(d)["volume_mm3"], whats_wrong(d))
