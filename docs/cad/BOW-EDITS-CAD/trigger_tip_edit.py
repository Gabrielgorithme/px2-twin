"""TRIGGER-TOUCH on the trigger halves: TriggerLeft's Sketch1 gets the lower tip and a line tangent to the R26 front arc, Sketch5's
lower M3x4 moves 0.25 back, VarFillet1 is made again over the new edge. TriggerRight (derived from TriggerLeft's RightBlank) must follow.

For docs/cad/SMALL-EDITS-CAD/run_edit.py. First FN="look", SAVE=False: prints the sketches and the round, changes nothing. Then edit() on a copy.
Sizes: docs/handoffs/TRIGGER-TOUCH.md as corrected by the audit in run2/specs/BOW-EDITS-CAD.md. Part frame, mm, pivot at 0, 0. Areas and volumes are hand calculations on the STEP of
23 December (trigger/check_trigger.py). GUESSED = not read from any record: see the comments. Volumes are compared as changes, so it may run
before or after OTHER-EDGES; the tip (y 38-49) does not meet that task's round (y 17-20). Before is simpler."""
import math

EDITS = ["Components/TriggerLeft.SLDPRT", "Components/TriggerRight.SLDPRT"]
CONFIGS = ("RightBlank", "Default")                                     # Default last: it is the one that is saved active
V_START, V_OTHER_EDGES = (3394.837, 3284.100), 11.23                    # measured in SolidWorks 2026-12-28; what OTHER-EDGES adds to each half (its handoff)
DV = -47.9                                                              # hand calculation, each half: outline 12.975 mm2 x 3.75, round +0.41, chamfer +0.34
DV_ROUND = -3.29                                                        # what the new VarFillet1 takes off; the old one took 3.700 (CAD-D3, CAD-D5)
C_FRONT, R_FRONT, C_BACK, R_BACK, R_TIP = (24.1033605, 30.0719135), 26.0, (25.3415468, 9.827489), 46.0, 2.0
TIP0, TIP_X = (1.8, 47.0), -0.35
LOW_START = (1.9953917, 16.3884302)                                     # lower end of the lower R26 front arc
LIP = (-1.816, 32.124)                                                  # lower end of the front arc's edge, at the groove's lip
Z_FACE = -1.5                                                           # blade's outer face, where the round and the chamfer are
UPPER_X, SCREW_DX0, SCREW_DX, SCREW_Y = 3.220263, 0.546974, 0.8, 40.0   # lower screw x = -(3.220 + 0.8) = -4.020 (spec -4.017 needs 0.797, off his grid)
CHAIN = "tangent to the R46 back arc, whose centre stays"


# ================================================================ plain geometry, runs without SolidWorks
def pol(c, r, a):
    return c[0] + r * math.cos(math.radians(a)), c[1] + r * math.sin(math.radians(a))


def ang(c, p):
    return math.degrees(math.atan2(p[1] - c[1], p[0] - c[0]))


def goal():
    g = {"T": (TIP_X, C_BACK[1] + math.sqrt((R_BACK - R_TIP) ** 2 - (TIP_X - C_BACK[0]) ** 2))}
    a = ang(C_FRONT, g["T"]) + math.degrees(math.acos((R_FRONT + R_TIP) / math.dist(C_FRONT, g["T"])))
    a = a if pol(C_FRONT, R_FRONT, a)[0] < 3 else 2 * ang(C_FRONT, g["T"]) - a                     # the tangent on the blade's side
    g["P"], g["Q"] = pol(C_FRONT, R_FRONT, a), pol(g["T"], -R_TIP, a)
    g["W"] = pol(C_BACK, R_BACK, ang(C_BACK, g["T"]))                   # tip arc to back arc
    end = ang(g["T"], g["W"]) - math.degrees(math.acos(1 - 0.5 / R_TIP))
    g["RUN"] = pol(g["T"], R_TIP, end)                                  # the 0.5 back chamfer runs on past W and cuts the tip's edge here
    g["mids"] = [pol(C_FRONT, R_FRONT, (ang(C_FRONT, LIP) % 360 + a % 360) / 2), ((g["P"][0] + g["Q"][0]) / 2, (g["P"][1] + g["Q"][1]) / 2),
                 pol(g["T"], R_TIP, (ang(g["T"], g["Q"]) + end) / 2)]
    return g


def the_arc(segs, c, r, at, tol=0.01):
    got = [s for s in segs if s["kind"] == "arc" and not s["constr"] and abs(s["r"] - r) < tol and math.dist(s["pc"], c) < tol
           and min(math.dist(s["p0"], at), math.dist(s["p1"], at)) < tol]
    assert len(got) == 1, ("arc not found, or found twice", c, r, at, [(s["name"], s["kind"], s.get("r"), s.get("pc")) for s in segs])
    return got[0]


def end_at(s, p, tol=0.01):
    w = [k for k, q in (("start", s["p0"]), ("end", s["p1"])) if math.dist(q, p) < tol]
    assert len(w) == 1, (s["name"], "has no single end at", p)
    return "%s.%s" % (s["name"], w[0])


def find(segs):
    j0, j1 = pol(C_FRONT, R_FRONT, ang(C_FRONT, TIP0)), pol(C_BACK, R_BACK, ang(C_BACK, TIP0))
    tip, front, back = the_arc(segs, TIP0, R_TIP, j0), the_arc(segs, C_FRONT, R_FRONT, j0), the_arc(segs, C_BACK, R_BACK, j1)
    low = the_arc(segs, C_FRONT, R_FRONT, LOW_START)                     # the lower R26 arc: his D47 holds its lower end from the old tip's centre
    return {"low_start": end_at(low, LOW_START), "tip": tip["name"], "front": front["name"], "back": back["name"], "front_end": end_at(front, j0), "back_end": end_at(back, j1),
            "front_c": front["pc"]}


def recipe(n, g):
    """Arguments of sketch_edit. His D13, D14 (tip centre), D10 (tip radius) and D31 go with the old arc. D31 = 16.928 ties the height of the R26 front
    arc's centre to the tip's: kept, the whole front edge and the groove would drop 1.45 with the tip. So that centre gets its own place."""
    fx, fy = n["front_c"]
    points = {n["front_end"]: g["P"], "Q": g["Q"], "T": g["T"], n["back_end"]: g["W"]}
    entities = {"FrontLine": ("line", n["front_end"], "Q"), "Tip": ("arc", "T", "Q", n["back_end"], "ccw")}
    relations = [("tangent", n["front"], "FrontLine"), ("tangent", "FrontLine", "Tip"), ("tangent", "Tip", n["back"])]
    dims = {"FrontArc_X": ("x", "O", n["front"] + ".center", abs(fx)), "FrontArc_Y": ("y", "O", n["front"] + ".center", abs(fy)),
            "FrontArcLow_X": ("x", "O", n["low_start"], LOW_START[0]), "Tip_R": ("rad", "Tip", R_TIP), "Tip_X": ("x", "O", "T", abs(TIP_X)), "Tip_Y": ("y", "O", "T", g["T"][1])}
    why = {"FrontArc_X": "front arc where it was: was tangent to the old tip", "FrontArc_Y": "front arc where it was: was 16.928 below the old tip",
           "FrontArcLow_X": "front edge's lower end where it was: was 0.195 from the old tip's centre (D47)",
           "Tip_Y": CHAIN}
    return points, entities, relations, dims, why


def off_line(p, a, b):
    t = max(0.0, min(1.0, ((p[0] - a[0]) * (b[0] - a[0]) + (p[1] - a[1]) * (b[1] - a[1])) / math.dist(a, b) ** 2))
    return math.dist(p, (a[0] + t * (b[0] - a[0]), a[1] + t * (b[1] - a[1])))


def walls(g, p, r):
    """Metal between a hole (centre p, radius r) and the front edge, the back edge."""
    front = min(off_line(p, g["P"], g["Q"]), math.dist(p, C_FRONT) - R_FRONT if ang(C_FRONT, p) % 360 > ang(C_FRONT, g["P"]) % 360 else 1e9)
    return round(front - r, 3), round(R_BACK - math.dist(p, C_BACK) - r, 3)


# ================================================================ SolidWorks
def read(d, name="Sketch1"):
    """(driving dimensions, driven ones, segments in part mm, status, z of the plane)"""
    import sketch_intent as SI
    f = feature(d, name)
    sk = cast(f.GetSpecificFeature2(), "ISketch")
    t = cast(cast(sk.ModelToSketchTransform, "IMathTransform").Inverse(), "IMathTransform").ArrayData
    pts, raw = SI._H()._sk_read(sk)

    def xy(i):
        return tuple((pts[i]["x"] * t[k] + pts[i]["y"] * t[3 + k] + t[9 + k]) * 1e3 for k in (0, 1))
    segs = [{"name": s["name"], "kind": s["kind"], "constr": s["constr"], "r": (s.get("r") or 0) * 1e3,
             **{k: xy(s[k]) for k in ("pc", "p0", "p1") if s.get(k) is not None}} for s in raw]
    drive, driven = {}, {}
    for _, q in SI._H()._sk_dims(f):
        (driven if q.DrivenState == 1 else drive)[q.Name] = q.SystemValue * (1e3 if q.GetType() == 0 else 180 / math.pi)
    return drive, driven, segs, sk.GetConstrainedStatus(), t[11] * 1e3


def round_edges(d, name="VarFillet1"):
    """[(edge length mm, [(vertex mm, radius mm), ...])] of a variable round; nothing is changed."""
    da = cast(feature(d, name).GetDefinition(), "IVariableFilletFeatureData2")
    da.AccessSelections(d, None)
    out = []
    try:
        for i in range(da.FilletEdgeCount):
            e = cast(da.GetFilletEdgeAtIndex(i), "IEdge")
            out.append([(tuple(round(c * 1e3, 3) for c in cast(v, "IVertex").GetPoint()), round(da.GetRadius(v) * 1e3, 4))
                        for v in (e.GetStartVertex(), e.GetEndVertex())])
        out.append({"tangent": bool(da.PropagateToTangentFaces), "transition": da.TransitionType})
    finally:
        da.ReleaseSelectionAccess()
    return out


def look(root):
    d = open_doc(root + "/" + EDITS[0])
    out = {"tree": [(f.Name, ftype(f), bool(f.IsSuppressed())) for f in features(d)], "errors": whats_wrong(d), "round": round_edges(d),
           "children_of_round": [cast(c, "IFeature").Name for c in feature(d, "VarFillet1").GetChildren() or ()],
           "volume": [mass(open_doc(root + "/" + e))["volume_mm3"] for e in EDITS]}
    for s in ("Sketch1", "Sketch5"):
        out[s] = {"describe": sketch_describe(d, s), "read": read(d, s)}
    try:
        out["found"] = find(out["Sketch1"]["read"][2])
    except AssertionError as ex:
        out["found"] = "NOT FOUND: %s" % (ex,)
    print(json.dumps(out, indent=1, default=str))
    return out


def holes(d, r):
    return sorted({(round(i["origin"][0] * 1e3, 3), round(i["origin"][1] * 1e3, 3)) for _, i in find_faces(d, type="cylinder", radius_mm=r)
                   if i["concave"] and abs(abs(i["axis"][2]) - 1) < 1e-6})


def has(places, p, tol=0.005):
    return sum(math.dist(p, q) < tol for q in places)


def close(got, want, tol, what):
    assert abs(got - want) < tol, (what, "got", got, "expected", want)


def in_order(first):
    """sketch_edit moves the points, then adds relations, then sizes; the front arc, loose without the old tip, then slid away and its groove end jumped 9 mm.
    The sizes named in `first` (the places the old tip used to hold) go on before anything moves."""
    import sketch_intent as SI
    old = SI._Draw

    class Ordered(old):
        early = {}

        def draw(self, points, entities):
            self.early = {}
            for k, (kind, names, v) in first.items():
                self.early[k] = super().dimension(k, kind, names, v)
            super().draw(points, entities)

        def dimension(self, name, kind, names, target):
            return self.early.get(name) or super().dimension(name, kind, names, target)
    SI._Draw = Ordered
    return lambda: setattr(SI, "_Draw", old)


def draw(d, n, g):
    """sketch_edit; one of the two front-arc places may prove redundant (his relations aren't on record): then once more without it."""
    points, entities, relations, dims, why = recipe(n, g)
    for _ in range(3):
        back = in_order({k: (dims[k][0], list(dims[k][1:-1]), dims[k][-1]) for k in ("FrontArc_X", "FrontArc_Y", "FrontArcLow_X") if k in dims})
        try:
            z = read(d)[4]
            r = sketch_edit(d, "Sketch1", remove=[n["tip"]], points={k: (*v, z) for k, v in points.items()}, entities=entities, relations=relations,
                            dims=dims, why={k: v for k, v in why.items() if k in dims})
            print("sketch", {k: r[k] for k in ("status", "moved_mm", "relations_not_added")}, "dimensions", list(dims))
            return d, dims
        except RuntimeError as ex:
            hit = next((k for k in dims if k.startswith("FrontArc") and str(ex).startswith("dimension %s " % k) and "redundant" in str(ex)), None)
            if hit is None:
                raise
            print("RETRY without", hit, ":", ex)
            dims.pop(hit)
            d = reload(d, discard=True)
            activate(d)
        finally:
            back()
    raise RuntimeError("the sketch did not close")


def make_round(d, g):
    """VarFillet1 again, same name and place in the tree: R1.0 on the front arc and the new line, 1.0 -> 0 over the tip. The API can't add an edge to an
    existing one. Steps as docs/cad/CAM-STRONGER-CAD/edit.py, where they worked; on this part they have not been tried."""
    import sketch_intent as SI
    fm = cast(d.FeatureManager, "IFeatureManager")
    names = [f.Name for f in features(d)]
    after = next((f.Name for f in features(d)[names.index("VarFillet1") + 1:] if ftype(f) not in ("ProfileFeature", "RefPlane")), None)
    d.ClearSelection2(True)
    assert feature(d, "VarFillet1").Select2(False, 0)
    assert cast(d.Extension, "IModelDocExtension").DeleteSelection2(0), "old round not deleted"
    rebuild(d)
    assert not whats_wrong(d), ("something used the old round", whats_wrong(d))
    v0 = mass(d)["volume_mm3"]
    if after:
        assert fm.EditRollback(C.swMoveRollbackBarToBeforeFeature, after), after
    try:
        edges = [SI._nearest_edge(d, (*p, Z_FACE)).obj for p in g["mids"]]
        sd = cast(cast(d.SelectionManager, "ISelectionMgr").CreateSelectData(), "ISelectData")
        d.ClearSelection2(True)
        ends = set()
        for i, e in enumerate(edges):
            sd.Mark = 1
            assert cast(e, "IEntity").Select4(i > 0, sd), i
            e = cast(e, "IEdge")
            ends |= {tuple(round(c * 1e3, 2) for c in cast(v, "IVertex").GetPoint()) for v in (e.GetStartVertex(), e.GetEndVertex())}
        print("round's vertices", sorted(ends))
        assert len(ends) == 4 and has([p[:2] for p in ends], g["RUN"], 0.1) == 1, ("lip, P, Q and the run-out expected", ends, g["RUN"])
        rr = VARIANT(pythoncom.VT_ARRAY | pythoncom.VT_R8, [1.0e-3] * len(ends))
        assert fm.FeatureFillet3(4 | 64 | 128, 1.0e-3, 0, 0, 1, 0, 0, rr, None, None, None, None, None, None) is not None, "variable round refused"
        f = [x for x in features(d) if ftype(x) == "VarFillet"][-1]
        f.Name = "VarFillet1"
        for _ in range(4):                                              # one ModifyDefinition moves one end of a shared vertex only
            da = cast(f.GetDefinition(), "IVariableFilletFeatureData2")
            da.AccessSelections(d, None)
            ok = not da.PropagateToTangentFaces and da.FilletEdgeCount == 3
            for i in range(da.FilletEdgeCount):
                e = cast(da.GetFilletEdgeAtIndex(i), "IEdge")
                for v in (e.GetStartVertex(), e.GetEndVertex()):
                    p = [c * 1e3 for c in cast(v, "IVertex").GetPoint()[:2]]
                    want = 0.0 if math.dist(p, g["RUN"]) < 0.1 else 1.0e-3
                    ok = ok and abs(da.GetRadius(v) - want) < 1e-9
                    da.SetRadius(v, want)
            if ok:
                da.ReleaseSelectionAccess()
                break
            da.PropagateToTangentFaces = False                          # on, it would run into the groove's R0.5 lips (CAD-D3)
            assert f.ModifyDefinition(da, d, None), "variable round not modified"
        else:
            raise RuntimeError("the round's radii did not settle: %s" % round_edges(d))
        f.SetSuppression2(C.swUnSuppressFeature, C.swAllConfiguration, None)                       # RightBlank may suppress new features
    finally:
        if after:
            fm.EditRollback(C.swMoveRollbackBarToEnd, "")
    assert not rebuild(d), whats_wrong(d)
    return mass(d)["volume_mm3"] - v0


def edit(root):
    left, right = [open_doc(root + "/" + e) for e in EDITS]
    activate(left)
    g = goal()
    # ---- the trigger this was worked out on
    start = [mass(d)["volume_mm3"] for d in (left, right)]
    extra = V_OTHER_EDGES if start[0] - V_START[0] > 5 else 0.0
    for d, v, w in zip((left, right), start, V_START):
        assert not whats_wrong(d), whats_wrong(d)
        close(v, w + extra, 0.3 if extra else 0.05, "start volume " + d.GetTitle())
    assert sorted(left.GetConfigurationNames()) == sorted(CONFIGS), left.GetConfigurationNames()
    want = {"Sketch1": (("D3", R_BACK), ("D10", R_TIP), ("D13", TIP0[1]), ("D14", TIP0[0]), ("D17", R_FRONT), ("D18", R_FRONT), ("D31", TIP0[1] - C_FRONT[1])),
            "Sketch5": (("D3", SCREW_Y), ("D4", UPPER_X), ("D6", SCREW_DX0))}
    vols = {}
    for c in CONFIGS:
        assert left.ShowConfiguration2(c), c
        for s, row in want.items():
            dims = read(left, s)[0]
            for k, v in row:
                close(dims[k], v, 1e-4, (c, s, k))
        assert not feature(left, "VarFillet1").IsSuppressed(), c
        vols[c] = mass(left)["volume_mm3"]
    drive, driven, segs, status, _ = read(left)
    assert status == 3 and "Tip_R" not in drive, status
    n = find(segs)
    print("segments", n)
    kids = [cast(c, "IFeature").Name for c in feature(left, "VarFillet1").GetChildren() or ()]
    assert not kids, ("features hang on VarFillet1: deleting it breaks them", kids)
    inv = inventory(left)["features"]
    print("round before", round_edges(left))

    # ---- the outline
    left, made = draw(left, n, g)
    for k in made:                                                      # a new dimension takes its value in the open configuration only
        set_dim(left, k + "@Sketch1", value_mm=made[k][-1], all_configs=True, rebuild=False)
    drive2, driven2, segs2, status, _ = read(left)
    assert status == 3, status
    assert set(drive) - set(drive2) == {"D10", "D13", "D14", "D31", "D47"}, ("other dimensions went with the old arc", set(drive) - set(drive2))
    print("driven dimensions gone", set(driven) - set(driven2))
    now = {s["name"]: s for s in segs2}
    skip = {tuple(n["front_end"].split(".")), tuple(n["back_end"].split("."))}
    for s in segs:                                                      # nothing else moved
        for key, word in (("pc", "center"), ("p0", "start"), ("p1", "end")):
            if s["name"] != n["tip"] and key in s and (s["name"], word) not in skip:
                assert math.dist(s[key], now[s["name"]][key]) < 0.002, ("moved", s["name"], word, s[key], now[s["name"]][key])
    tip = the_arc(segs2, g["T"], R_TIP, g["Q"], 0.003)
    line = [s for s in segs2 if s["kind"] == "line" and has((s["p0"], s["p1"]), g["P"], 0.003) and has((s["p0"], s["p1"]), g["Q"], 0.003)]
    assert len(line) == 1 and has((tip["p0"], tip["p1"]), g["W"], 0.003) == 1, (line, tip)
    bad = [e for e in rebuild(left) if e["fonction"] != "VarFillet1"]
    assert not bad, bad

    # ---- the round, then the screw
    dv = make_round(left, g)
    print("round after", round_edges(left), "takes off", dv)
    close(dv, DV_ROUND, 0.35, "the round's volume")
    set_dim(left, "D6@Sketch5", value_mm=SCREW_DX, all_configs=True)
    dim_rename(left, "D6@Sketch5", "LowerScrew_dX")

    # ---- read back
    screw = (-(UPPER_X + SCREW_DX), SCREW_Y)
    for c in CONFIGS:
        assert left.ShowConfiguration2(c), c
        assert not rebuild(left), (c, whats_wrong(left))
        close(dim(left, "LowerScrew_dX@Sketch5")["value_mm"], SCREW_DX, 1e-6, c)
        assert not feature(left, "VarFillet1").IsSuppressed(), ("the round is off in", c)
        close(mass(left)["volume_mm3"] - vols[c], DV, 0.6, ("volume change", c))
    a, b = inv["Chamfer4"], inventory(left)["features"]["Chamfer4"]
    assert a.get("edges") == b.get("edges") and not b["suppressed"] and not b["error"], ("back chamfer", a, b)     # 2 edges on record
    h = holes(left, 1.25)
    assert has(h, screw) == 1, h
    activate(right)
    assert not rebuild(right), whats_wrong(right)
    for r in (1.55, 2.9):                                               # GUESSED: TriggerRight's Sketch7 is centred on TriggerLeft's circles
        assert has(holes(right, r), screw) == 1, (r, holes(right, r), "TriggerRight must follow")
    v = [mass(d)["volume_mm3"] for d in (left, right)]
    for q, s in zip(v, start):
        close(q - s, DV, 0.6, "volume change")
    w = walls(g, screw, 2.9)
    assert w[0] >= 0.90 and w[1] >= 0.99, ("metal round the head recess", w)
    activate(left)
    return {"volume_mm3": v, "change": [q - s for q, s in zip(v, start)], "round_mm3": dv, "metal_front_back": w, "names": n}
