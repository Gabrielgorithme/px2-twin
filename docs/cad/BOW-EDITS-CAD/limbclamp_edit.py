"""The one-piece limb clamp: LIMBCLAMP-ONE's closed end, LIMB-PRESS' opened pocket, AXLE-CAP-FLUSH's solid nose with the blind bore, in his LimbClamp's own features.

For docs/cad/SMALL-EDITS-CAD/run_edit.py. First FN="look", SAVE=False: prints both configurations, changes nothing. Then edit() on a copy of the folder, then on his files.
Goal: clamp/merged_clamp.step (5641.02 mm3, computed on the solid; the CAD comes out 1.30 less, all in the mouth round). Volumes after each feature: clamp/stages.json (computed the same way), so a wrong step shows at once.
Part frame, mm: x along the limb (floor 3, mouth 20; Lower the other way round), y across (axle side negative), z along the limb's width.
Kept on purpose, they carry mates: Line2/Line3 (pocket walls), Line4 (outer wall), EndWall's floor, the 3.0 pin hole, the axle's bore.
GUESSED = in no record; look() tells. Riskiest: (1) Sketch1's hidden relations after the open walls go, (2) the bore's 0.25 dimension, which is measured from the nose's face:
with the nose 7.25 longer the bore would move with it, so it's replaced by a size from the origin first, (3) pocket 30.10 grows at the upper end only: 30.0 -> 30.1 in his D1 would grow both ends by 0.05."""
import math

EDITS = ["Components/LimbClamp.SLDPRT", "Components/MirrorLimbClamp.SLDPRT", "SDSliderTest/MirrorLimbClamp1.SLDPRT"]
V_START = {"Default": 4577.968, "Lower": 4578.042}                    # measured in SolidWorks 2026-12-25
V_MIRROR = (4577.900, 4577.904)
V_BASE, V_FILLET1, V_NOSE, V_BORE, V_PIN = 5663.27, 5770.57, 5549.66, 5305.30, 5269.26            # computed, clamp/stages.json
V_FINAL, OPEN_CUT, DRIFT = 5639.72, 2.21, 7.44                        # final: the study solid is 5641.02; the difference is the mouth's R1.5, which here follows the opened pocket (0.69 at each end)
LOW, UP, HALF, WALL_C, WALL_T, END = -12.45, 12.55, 2.55, 4.55, -5.65, 17.10       # pocket's round centres, half width, outer faces, closed end
NOSE_Y, NOSE_Z, AXLE_Y, R_LEAD, X0 = -14.85, -6.5, -7.85, 280.0, 11.0
START = {"D1@Sketch1": 30.0, "D2@Sketch1": 5.1, "D3@Sketch1": 3.1, "D6@Sketch1": 1.95, "D7@Sketch1": 2.0, "D1@Sketch2": 6.05, "D2@Sketch2": 0.25, "D4@Sketch3": 3.0,
         "D1@Fillet1": 8.0, "D1@Cut-Extrude1": 8.5, "D1@BlindBoreCornerR0.5": 0.5}
GONE = ("Cut-Extrude3", "Sketch4", "Fillet2", "Chamfer2", "Chamfer1")            # taps, open corners' R4; his 0.5 x 45 is made again round the new outline


# ================================================================ reading
def close(got, want, tol, what):
    assert abs(got - want) < tol, (what, "got", got, "expected", want)


def show(d, c):
    m = cast(d, "IModelDoc2")
    m.ShowConfiguration2(c)
    now = cast(cast(m.ConfigurationManager, "IConfigurationManager").ActiveConfiguration, "IConfiguration").Name
    assert now == c, (now, c)


def read(d, name):
    """Segments of a sketch in part mm: [{name, kind, constr, r, pc, p0, p1}], each point (x, y, z); status."""
    import sketch_intent as SI
    sk = cast(feature(d, name).GetSpecificFeature2(), "ISketch")
    t = cast(cast(sk.ModelToSketchTransform, "IMathTransform").Inverse(), "IMathTransform").ArrayData
    pts, raw = SI._H()._sk_read(sk)

    def xyz(i):
        return tuple((pts[i]["x"] * t[k] + pts[i]["y"] * t[3 + k] + t[9 + k]) * 1e3 for k in range(3))
    return [{"name": s["name"], "kind": s["kind"], "constr": s["constr"], "r": (s.get("r") or 0) * 1e3,
             **{k: xyz(s[k]) for k in ("pc", "p0", "p1") if s.get(k) is not None}} for s in raw], sk.GetConstrainedStatus()


def line(segs, a, b, tol=0.02):
    """The solid line between two (y, z) places."""
    hit = [s for s in segs if s["kind"] == "line" and not s["constr"] and (
        max(math.dist(s["p0"][1:], a), math.dist(s["p1"][1:], b)) < tol or max(math.dist(s["p0"][1:], b), math.dist(s["p1"][1:], a)) < tol)]
    assert len(hit) == 1, ("line", a, b, [s["name"] for s in hit])
    return hit[0]


def end(s, p):
    return s["name"] + (".start" if math.dist(s["p0"][1:], p) < math.dist(s["p1"][1:], p) else ".end")


def holes(d, r):
    """Hole centres of radius r (part mm) and axis."""
    return [([round(v * 1e3, 3) for v in i["origin"]], [round(abs(v), 6) for v in i["axis"]], round(i["area_mm2"], 2)) for _, i in find_faces(d, type="cylinder", radius_mm=r) if i["concave"]]


def box(d):
    return px2_box(d)                                                   # exact extreme points (tools/cad_rehearse_sw.py); GetBodyBox reads 0.2 too large on the opened pocket


def look(root):
    d = open_doc(root + "/" + EDITS[0])
    out = {"equations": equations(d), "tree": [(f.Name, f.GetTypeName2()) for f in features(d)]}
    for c in ("Lower", "Default"):
        show(d, c)
        out[c] = {"volume": mass(d)["volume_mm3"], "errors": whats_wrong(d), "box": box(d), "off": [f.Name for f in features(d) if f.IsSuppressed()], "dims": {k: dim(d, k)["value_mm"] for k in START}}
    for s in ("Sketch1", "Sketch2", "Sketch3", "EndWallSketch"):
        out[s] = {"describe": sketch_describe(d, s), "segments": read(d, s)}
    out["fillets"] = fillet_record(d)
    print(json.dumps(out, indent=1, default=str))
    return {"volume": {c: out[c]["volume"] for c in ("Default", "Lower")}, "equations": out["equations"]}


# ================================================================ changing
def equations(d):
    q = cast(d.GetEquationMgr(), "IEquationMgr")
    return [q.Equation(i) for i in range(q.GetCount())]


def value(d, name, mm):
    """In every configuration, no rebuild: several sizes change together."""
    cast(cast(d, "IModelDoc2").Parameter(name), "IDimension").SetSystemValue3(mm / 1e3, 2, None)


def delete(d, names):
    for n in names:
        f = feature(d, n)
        if f is None:                                                   # a sketch goes with its cut, sometimes
            continue
        d.ClearSelection2(True)
        assert f.Select2(False, 0) and cast(d.Extension, "IModelDocExtension").DeleteSelection2(0), n
        assert feature(d, n) is None, n


def bar(d, before=None):
    assert cast(d.FeatureManager, "IFeatureManager").EditRollback(3 if before else 1, before or ""), before


def only_in(d, name, cfg):
    f, other = feature(d, name), "Lower" if cfg == "Default" else "Default"
    v = lambda c: VARIANT(pythoncom.VT_ARRAY | pythoncom.VT_BSTR, [c])  # noqa: E731
    assert f.SetSuppression2(0, 3, v(other)) and f.SetSuppression2(1, 3, v(cfg)), (name, cfg)


def chamfer(d, name, near):
    import sketch_intent as SI
    d.ClearSelection2(True)
    for i, p in enumerate(near):
        assert SI._nearest_edge(d, p).select(i > 0), p
    f = cast(d.FeatureManager, "IFeatureManager").InsertFeatureChamfer(4, 1, 0.5e-3, math.pi / 4, 0, 0, 0, 0)       # 4 = along tangent edges
    assert f is not None, name
    cast(f, "IFeature").Name = name
    dim_rename(d, "D1@" + name, "Edge_W")


def upto(d, v, tol, what):
    bad = whats_wrong(d)
    got = mass(d)["volume_mm3"]
    print("%-28s %.2f expected %.2f" % (what, got, v), bad or "")
    assert not bad, (what, bad)
    close(got, v, tol, what)


def outline(d):
    """Sketch1: the open walls go, the pocket closes, the nose grows."""
    segs, status = read(d, "Sketch1")
    assert status == 3 and len(segs) == 19, (status, len(segs))
    wl, wr = line(segs, (-HALF, LOW), (-HALF, 12.45)), line(segs, (HALF, LOW), (HALF, 12.45))
    comp_, tens = line(segs, (WALL_C, LOW), (WALL_C, 12.45)), line(segs, (WALL_T, -9.0), (WALL_T, 12.45))
    keep = {s["name"] for s in (wl, wr, comp_, tens)}
    old = [s["name"] for s in segs if s["name"] not in keep and max(s["p0"][2], s["p1"][2]) > 12.4]       # open walls, their ends, the upper construction arcs, the centre line (D1)
    print("out of Sketch1:", old)
    assert len(old) == 10, ("6 lines, 3 construction arcs, 1 centre line", old)        # GUESSED from 12-01's sketch and CAD-B's record
    low = [s for s in segs if s["kind"] == "arc" and not s["constr"] and abs(s["r"] - HALF) < 1e-3]
    assert len(low) == 1, low
    x = wr["p0"][0]
    at = lambda y, z: (x, y, z)  # noqa: E731
    r, l, c, t = end(wr, (HALF, 12.45)), end(wl, (-HALF, 12.45)), end(comp_, (WALL_C, 12.45)), end(tens, (WALL_T, 12.45))
    pts = {r: at(HALF, UP), l: at(-HALF, UP), c: at(WALL_C, UP), t: at(WALL_T, UP), "SeatUp": at(0, UP), "TopR": at(0, END), "TopL": at(-1.1, END), "CornerT": at(-1.1, UP)}
    ent = {"PocketEnd": ("arc", "SeatUp", r, l, "ccw"), "CornerThin": ("arc", "SeatUp", c, "TopR", "ccw"), "ClosedEnd": ("line", "TopR", "TopL"),
           "CornerThick": ("arc", "CornerT", "TopL", t, "ccw")}
    rel = [("tangent", "PocketEnd", wr["name"]), ("tangent", "PocketEnd", wl["name"]), ("tangent", "CornerThin", comp_["name"]), ("tangent", "CornerThin", "ClosedEnd"), ("along_y", "ClosedEnd"),
           ("tangent", "ClosedEnd", "CornerThick"), ("tangent", "CornerThick", tens["name"]), ("equal", "CornerThin", "CornerThick")]
    lc = low[0]["name"] + ".center"
    dims = {"SeatLow_Z": ("z", "O", lc, -LOW), "SeatUp_Z": ("z", "O", "SeatUp", UP)}
    rel.append(("same_y", lc, "O"))                                     # the centre line that held it there is gone
    res = sketch_edit(d, "Sketch1", remove=old, points=pts, entities=ent, relations=rel, dims=dims)
    print({k: res[k] for k in ("status", "moved_mm", "relations_not_added", "free")})
    now = {s["name"]: s for s in read(d, "Sketch1")[0]}
    for s in segs:                                                      # nothing else moved, only the four upper ends
        for k in ("pc", "p0", "p1"):
            if s["name"] in now and k in s and s[k][2] < 12.4:
                assert math.dist(s[k], now[s["name"]][k]) < 0.002, ("moved", s["name"], k, s[k], now[s["name"]][k])


def edges_to(d, name, pts):
    """A round whose edge got lost with a redrawn line gets it back, in its own feature."""
    import sketch_intent as SI
    f, ok = feature(d, name), False
    x = cast(f.GetDefinition(), "ISimpleFilletFeatureData2")
    assert x.AccessSelections(d, None), name
    try:
        x.Edges = VARIANT(pythoncom.VT_ARRAY | pythoncom.VT_DISPATCH, [cast(SI._nearest_edge(d, p).obj, "IEdge")._oleobj_ for p in pts])
        ok = f.ModifyDefinition(x, d, None)
    finally:
        if not ok:
            x.ReleaseSelectionAccess()
    assert ok, name


def onto_wall(d, name):
    """Sketch3 lay on the outer wall that Line4 and Line8 made together: the wall is one line now, the sketch gets it again."""
    wall = [f for f, i in find_faces(d, type="plane") if abs(abs(i["normal"][1]) - 1) < 1e-6 and abs(cast(f, "IFace2").GetClosestPointOn(.01, WALL_T / 1e3, .005)[1] * 1e3 - WALL_T) < 1e-4]
    assert len(wall) == 1, len(wall)
    d.ClearSelection2(True)
    assert feature(d, name).Select2(False, 0) and cast(wall[0], "IEntity").Select4(True, None)
    assert cast(d.Extension, "IModelDocExtension").ChangeSketchPlane(C.swAllConfiguration, None), name


def nose(d):
    """D6 = nose over the wall; D4 or D5 (both 8.0 in the scan) = its length along the axle: tried, the sketch decides."""
    value(d, "D1@Fillet1", 5.0)
    value(d, "D6@Sketch1", WALL_T - NOSE_Y)
    hit = None
    for k in ("D4@Sketch1", "D5@Sketch1"):
        try:
            close(dim(d, k)["value_mm"], 8.0, 1e-4, k)
        except (LookupError, AssertionError):
            continue
        value(d, k, 10.5)
        cast(d, "IModelDoc2").EditRebuild3()
        try:
            line(read(d, "Sketch1")[0], (NOSE_Y, NOSE_Z), (NOSE_Y, -17.0))
            hit = k
            break
        except AssertionError:
            value(d, k, 8.0)
    assert hit, "neither D4 nor D5 is the nose's length: read look()"
    dim_rename(d, hit, "Nose_L")
    dim_rename(d, "D6@Sketch1", "Nose_Out")
    dim_rename(d, "D3@Sketch1", "WallThick_T")
    dim_rename(d, "D7@Sketch1", "WallThin_T")


def axle_place(d):
    """Sketch2: the bore held from the origin. His 0.25 is measured outward from the old nose face."""
    segs, _ = read(d, "Sketch2")
    c = [s for s in segs if s["kind"] in ("circle", "arc") and not s["constr"]]
    assert len(segs) == 2 and len(c) == 1 and math.dist(c[0]["pc"][:2], (10, AXLE_Y)) < 0.002, segs
    sketch_edit(d, "Sketch2", remove=[s["name"] for s in segs if s["constr"]], dims={"Axle_X": ("x", "O", c[0]["name"] + ".center", 10.0), "Axle_Y": ("y", "O", c[0]["name"] + ".center", -AXLE_Y)})


def pin_only(d):
    segs, _ = read(d, "Sketch3")
    pin = [s for s in segs if not s["constr"] and abs(s["r"] - 1.5) < 1e-3]
    assert len(pin) == 1 and math.dist((pin[0]["pc"][0], pin[0]["pc"][2]), (10, 0)) < 0.002, segs
    n = pin[0]["name"] + ".center"
    sketch_edit(d, "Sketch3", remove=[s["name"] for s in segs if s["name"] != pin[0]["name"]], dims={"Pin_X": ("x", "O", n, 10.0)}, relations=[("same_z", n, "O")])


def floor_sketch(d):
    """EndWallSketch follows the pocket itself: corners and centres on Sketch1's. His equations (half of 30 - 5.1 each side) go."""
    segs, _ = read(d, "EndWallSketch")
    x = segs[0]["p0"][0]
    at = lambda y, z: (x, y, z)  # noqa: E731
    ref = lambda y, z: sketch_ref(d, "Sketch1", near=(y, z))  # noqa: E731      Sketch1's own x, y = the part's y, z
    sketch_edit(d, "EndWallSketch", remove=[s["name"] for s in segs],
                points={"a": at(HALF, LOW), "b": at(HALF, UP), "c": at(-HALF, UP), "e": at(-HALF, LOW), "cu": at(0, UP), "cl": at(0, LOW)},
                entities={"Right": ("line", "a", "b"), "Up": ("arc", "cu", "b", "c", "ccw"), "Left": ("line", "c", "e"), "Low": ("arc", "cl", "e", "a", "ccw")},
                relations=[("coincident", "a", "A"), ("coincident", "b", "B"), ("coincident", "cu", "CU"), ("coincident", "cl", "CL"), ("tangent", "Left", "Up"), ("tangent", "Left", "Low")],
                refs={"A": ref(HALF, LOW), "B": ref(HALF, UP), "CU": ref(0, UP), "CL": ref(0, LOW)})


def opening(d, cfg):
    """The pocket's round ends bend 0.10 outward between x 11 and 18.5 (R280): the end's half disc turned about an axis across the clamp. 2 deg = 9.8 mm, out through the mouth."""
    s = 1 if cfg == "Default" else -1
    tag = "" if s == 1 else "_Lower"
    side = plane_facing(d, "x")
    x = 10 + s * (X0 - 10)
    plane_named(d, "Plane_Opening" + tag, side, x)
    got = cast(cast(feature(d, "Plane_Opening" + tag).GetSpecificFeature2(), "IRefPlane").Transform, "IMathTransform").ArrayData[9] * 1e3
    close(got, x, 1e-6, "opening's plane, flip it")
    names = []
    for end_, c, away in (("Low", LOW, -1), ("Up", UP, 1)):
        axis = c + away * (HALF + R_LEAD)                               # the axis is outside the clamp: the end bends away from the limb, R280
        n = "Opening_%s%s" % (end_, tag)
        # the end's half disc and 1.0 of the straight walls: without them a 0.004 step stays where the round end begins, and the mouth's round refuses
        inn = c - away * 1.0
        sk = sketch_from_intent(d, "Sketch_" + n, "Plane_Opening" + tag,
                                {"C": (x, 0, c), "p": (x, HALF, c), "q": (x, -HALF, c), "p2": (x, HALF, inn), "q2": (x, -HALF, inn), "u": (x, -5, axis), "v": (x, 5, axis)},
                                {"End": ("arc", "C", "p", "q", "ccw" if away > 0 else "cw"), "Left": ("line", "q", "q2"), "Shut": ("line", "q2", "p2"), "Right": ("line", "p2", "p"), "Axis": ("c-line", "u", "v")},
                                [("along_y", "Shut"), ("along_y", "Axis"), ("same_y", "C", "O"), ("along_z", "Left"), ("along_z", "Right"), ("tangent", "Left", "End"), ("tangent", "Right", "End")],
                                {"End_R": ("rad", "End", HALF), "End_Z": ("z", "O", "C", abs(c)), "Straight_L": ("len", "Left", 1.0), "Lead_R": ("dist", "Axis", "C", R_LEAD + HALF), "Axis_In": ("y", "O", "u", 5), "Axis_L": ("len", "Axis", 10)},
                                why={"Lead_R": "280 and the end's 2.55: opens the pocket 0.10 at 7.5 from its start (LIMB-PRESS)"})
        v0 = mass(d)["volume_mm3"]
        for flip in (False, True):
            try:
                r = revolve_named(d, sk, n, cut=True, angle_deg=2, flip=flip)
            except RuntimeError as e:
                print(n, "flip", flip, e)
                assert not flip, (n, "refused both ways round")
                continue
            took = v0 - mass(d)["volume_mm3"]
            print(n, "flip", flip, "took", took)
            if abs(took - OPEN_CUT) < 0.1 and not r["errors"]:
                break
            assert not flip, (n, took, r)
            delete(d, [n])                                              # turned into the metal behind: the other way round
        names.append(n)
        only_in(d, n, cfg)
    return names


def edit(root):
    d, *mirrors = [open_doc(root + "/" + e) for e in EDITS]
    activate(d)
    for c in ("Lower", "Default"):
        show(d, c)
        assert not rebuild(d), (c, whats_wrong(d))
        close(mass(d)["volume_mm3"], V_START[c], 0.02, "start, " + c)
        for k, a in START.items():
            close(dim(d, k)["value_mm"], a, 1e-4, (c, k))
    first = [f.Name for f in features(d)]
    assert set(GONE) <= set(first) and "BoreMouth" not in first, first

    # ---- what hangs on the open end goes, then the outline. The bar stands under his old chamfers: the pocket's floor and rounds wait
    q = cast(d.GetEquationMgr(), "IEquationMgr")
    for i in reversed(range(q.GetCount())):
        if "@EndWallSketch" in q.Equation(i):
            print("equation out:", q.Equation(i))
            q.Delete(i)
    delete(d, GONE)
    axle_place(d)                                                       # before the nose moves
    pin_only(d)
    bar(d, "EndWall")
    outline(d)
    nose(d)
    cast(d, "IModelDoc2").EditRebuild3()
    edges_to(d, "Fillet1", [(10, WALL_T, NOSE_Z)])
    cast(d, "IModelDoc2").EditRebuild3()
    onto_wall(d, "Sketch3")
    cast(d, "IModelDoc2").EditRebuild3()
    # with bore and pin hole in, the R7 corners still out: 5269.26 + what the corners will take
    upto(d, V_PIN + V_FILLET1 - V_NOSE, 0.1, "outline, bore, pin hole")
    r = fillet_named(d, "NoseCorner", 7.0, near=[(0, NOSE_Y, -12), (20, NOSE_Y, -12)], radius_name="Nose_R")
    assert not r["errors"], r
    upto(d, V_PIN, 0.1, "nose corners R7")
    chamfer(d, "OuterEdges", [(0, WALL_C, 0), (20, WALL_C, 0)])         # the whole outline is one tangent chain, nose included
    print("chamfer took", V_PIN - mass(d)["volume_mm3"], "expected about 23 to 26")

    # ---- pocket floor, opening, mouth
    bar(d)
    floor_sketch(d)
    assert {e["fonction"] for e in rebuild(d)} <= {"ExitEdgeR1.5", "ExitEdgeR1.5Lower"}, whats_wrong(d)      # they lost the pocket's two long edges with the open walls
    first_round = next(f.Name for f in features(d) if f.Name.startswith("ExitEdgeR1.5"))
    bar(d, first_round)
    new = []
    for c in ("Lower", "Default"):
        show(d, c)
        new += opening(d, c)
    bar(d)
    wide = R_LEAD - math.sqrt(R_LEAD ** 2 - (20 - X0) ** 2)             # 0.14 at the mouth itself, which the round then takes
    for c, n, x in (("Lower", "ExitEdgeR1.5Lower", 0), ("Default", "ExitEdgeR1.5", 20)):
        show(d, c)
        cast(d, "IModelDoc2").EditRebuild3()
        edges_to(d, n, [(x, HALF, 0), (x, -HALF, 0), (x, 0, UP + HALF + wide), (x, 0, LOW - HALF - wide)])        # the pocket's whole mouth
        assert not rebuild(d), (c, whats_wrong(d))
        print(c, n, mass(d)["volume_mm3"])
    r = fillet_named(d, "BoreMouth", 1.0, near=[(10 + 3.025, AXLE_Y, -17.0)], radius_name="Mouth_R")
    assert not r["errors"], r
    for c, x in (("Lower", 8.7), ("Default", 11.3)):
        show(d, c)
        n = "DriftHole" + ("_Lower" if c == "Lower" else "")
        sk = sketch_from_intent(d, "Sketch_" + n, plane_facing(d, "z"), {"H": (x, -8.85, 0)}, {"Hole": ("circle", "H", 2)}, [],
                                {"Drift_D": ("dia", "Hole", 2.0), "Drift_X": ("x", "O", "H", x), "Drift_Y": ("y", "O", "H", 8.85)})
        v0 = mass(d)["volume_mm3"]
        extrude_named(d, sk, n, cut=True, through=True)
        close(v0 - mass(d)["volume_mm3"], DRIFT, 0.05, n)                # through the bore's floor only: more means it met the wall
        only_in(d, n, c)
        new.append(n)

    # ---- both configurations against the solid
    out = {"features before": len(first), "features now": len(features(d))}
    for c in ("Lower", "Default"):
        show(d, c)
        assert not rebuild(d), (c, whats_wrong(d))
        lo = c == "Lower"
        close(mass(d)["volume_mm3"], V_FINAL, 0.05, "final, " + c)
        for a, b in zip(box(d), (0, NOSE_Y, -17.0, 20, WALL_C, END)):
            close(a, b, 0.002, ("box", c))
        assert not holes(d, 2.05) and not holes(d, 1.25), "M4 holes or M3 taps left"
        bore, pin = holes(d, 3.025), holes(d, 1.5)
        assert len(bore) == 1 and math.dist(bore[0][0][:2], (10, AXLE_Y)) < 0.002, ("one whole bore", bore)
        close(bore[0][2], 2 * math.pi * 3.025 * (8.5 - 0.5 - 1.0), 0.1, "bore's wall")
        assert {tuple(p[0][::2]) for p in pin} == {(10.0, 0.0)}, pin
        sup = {f.Name for f in features(d) if f.IsSuppressed()}
        assert {n for n in new if n in sup} == {n for n in new if n.endswith("_Lower") != lo}, (c, sup)
        fl = [i for _, i in find_faces(d, type="plane", feature_name="EndWallLower" if lo else "EndWall") if abs(abs(i["normal"][0]) - 1) < 1e-6 and 120 < i["area_mm2"] < 160]
        assert len(fl) == 1, ("pocket floor", fl)
        close(fl[0]["area_mm2"], 25.0 * 5.1 + math.pi * HALF ** 2, 0.05, "pocket floor")
        out[c] = mass(d)["volume_mm3"]
    for m, v in zip(mirrors, V_MIRROR):
        activate(m)
        assert not rebuild(m), whats_wrong(m)
        out[m.GetTitle()] = mass(m)["volume_mm3"]
        close(out[m.GetTitle()], V_FINAL, 0.05, m.GetTitle())
    activate(d)
    return out
