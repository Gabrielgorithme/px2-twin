"""KNOB-B-CAD: the knob's end of the four drawn cables. The eye sits on the new knob's groove floor at the groove's height; the free span stays one straight 3D line to the cam, whose own end is not touched.
Needs docs/cad/CAD-STR/sw_build_strings.py (its _draw_3d) loaded first. mm, frame B."""

CABLES = ["LoadCableP_ext", "LoadCableM_ext", "PreloadCableP_ext", "PreloadCableM_ext"]
KNOB = {"P": (-190.4868, 38.5), "M": (-190.4868, -38.6)}         # the knob's axis, read in PX2 (docs/cad/MOUNT-TAKEUP/cad_places.json)
GROOVE_Z, EYE_R, THROAT = 21.0, 9.78, 23.5                       # eye: groove floor 8.3 and half the served leg, 1.4785


def cam_end(d):
    """Where the free span ends on the cam side: the 3D line's far end."""
    p = [cast(q, "ISketchPoint") for q in cast(feature(d, "Path_SpanFree").GetSpecificFeature2(), "ISketch").GetSketchPoints2()]
    q = max(p, key=lambda q: q.X)
    return q.X * 1e3, q.Y * 1e3, q.Z * 1e3


def cable(d, name):
    K = KNOB[name.split("Cable")[1][0]]
    E = cam_end(d)
    pl = [f for f in features(d) if f.Name.startswith("Plane_z20")]
    assert len(pl) == 1
    pl[0].Name = "Plane_KnobGroove"
    set_dim(d, "D1@Plane_KnobGroove", value_mm=GROOVE_Z)
    dim_rename(d, "D1@Plane_KnobGroove", "Groove_Height")
    L = math.dist(K, E[:2])
    u = ((E[0] - K[0]) / L, (E[1] - K[1]) / L)
    a = math.acos(EYE_R / THROAT)
    at = lambda r, t: (K[0] + r * (u[0] * math.cos(t) - u[1] * math.sin(t)), K[1] + r * (u[0] * math.sin(t) + u[1] * math.cos(t)), GROOVE_Z)  # noqa: E731
    old = [cast(g, "ISketchSegment").GetName() for g in cast(feature(d, "Path_EyeKnob").GetSpecificFeature2(), "ISketch").GetSketchSegments()]
    cam = (E[1], -E[0])                                          # Path_Span's own frame: its X is the bow's Y, its Y the bow's -X
    place = "the knob's place in the bow, read in PX2"
    r = sketch_edit(d, "Path_EyeKnob", remove=old, refs={"Cam": sketch_ref(d, "Path_Span", near=cam)},
                    points={"Knob": (*K, GROOVE_Z), "Throat": at(THROAT, 0), "A": at(EYE_R, a), "B": at(EYE_R, -a)},
                    entities={"Pull": ("c-line", "Knob", "Throat"), "Leg1": ("line", "Throat", "A"), "Eye": ("arc", "Knob", "A", "B", "ccw"), "Leg2": ("line", "B", "Throat")},
                    relations=[("tangent", "Leg1", "Eye"), ("tangent", "Leg2", "Eye"), ("coincident", "Cam", "Pull")],
                    dims={"Knob_X": ("x", "O", "Knob", abs(K[0])), "Knob_Y": ("y", "O", "Knob", abs(K[1])), "Eye_R": ("rad", "Eye", EYE_R), "Throat_L": ("len", "Pull", THROAT)},
                    why={"Knob_X": place, "Knob_Y": place, "Eye_R": "knob's Floor_D / 2 + half the served leg, 1.4785"})
    T = at(THROAT, 0)
    g, st = _draw_3d(d, {"name": "Path_SpanFree", "segs": [{"k": "L3", "p0": list(T), "p1": list(E)}], "joins": [["Path_EyeKnob", 0], ["Path_Span", 0]]})
    d.EditRebuild3()
    assert not whats_wrong(d), whats_wrong(d)
    assert len(bodies(d)) == 4
    return dict(sketch=r["status"], span=st, throat=[round(v, 3) for v in T], cam=[round(v, 4) for v in E], climb_deg=round(math.degrees(math.atan2(E[2] - GROOVE_Z, math.dist(T[:2], E[:2]))), 3), mm3=round(sum(b.GetMassProperties(1)[3] for b in map(lambda b: cast(b, "IBody2"), bodies(d))) * 1e9, 2))
