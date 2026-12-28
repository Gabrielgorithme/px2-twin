"""TRIGGER-TOUCH on the cocking lever's mid arms: PlateMidarmV2's TriggerPocketSketch corrected, one R1.0 round at the scallop
wall's foot, the rear M3 tie screw moved. PlateMidarmV2_M (derived) must follow.

For docs/cad/SMALL-EDITS-CAD/run_edit.py. First FN="look", SAVE=False: prints the sketch, changes nothing. Then edit() on a copy, then on his files.
Sizes: docs/handoffs/TRIGGER-TOUCH.md as corrected by the audit in run2/specs/BOW-EDITS-CAD.md. Part frame of PlateMidarmV2, mm. Areas and volumes are hand calculations on the
STEP sections of 27 December (trigger/check_midarm.py). GUESSED = not read from any record: see the comments."""
import math

EDITS = ["Components/PlateMidarmV2.SLDPRT", "Components/PlateMidarmV2_M.SLDPRT"]
SK = "TriggerPocketSketch"
V_START = (7774.444, 7572.313)                                          # measured in SolidWorks 2026-12-28, after LEVER-RING
DV_POCKET, DV_ROUND = -206.064, 2.066                                   # hand calculation: 35.087 mm2 x 5.5 + 0.079 x 3 + 5.139 x 2.5; the round
TO_M = (25.5864, -58.1676)                                              # left half's x, y -> right half's
EYE = (-54.91604770326085, 3.45563876758243)
C_BULGE, C_EDGE, R_EDGE = (-31.864495133500434, 23.060947605665323), (-37.76705360134945, -44.24393507314508), 81.72003474645494
C_TIP0, C_SCAL, C_CORNER0 = (-5.41856, 28.50267), (EYE[0] + 23.36, EYE[1] - 6.4), (-41.316, 5.0245)
R_BULGE, R_TIP, R_SCAL, R_CORNER, A_LINE, TOP, FLANK = 19.9, 5.5, 14.1, 1.5, 121.0, 11.1, 23.0
CENTRES, X_END = 27.0, -30.7                                            # tip centre stays where 21.5 + 5.5 put it; where the round ends
SCREW0, SCREW, FRONT = (-16.5, 17.5), (-17.5, 17.85), (37.0705, 4.2221)
Z_FLOOR = 0.0


# ================================================================ plain geometry, runs without SolidWorks
def pol(c, r, a):
    return c[0] + r * math.cos(math.radians(a)), c[1] + r * math.sin(math.radians(a))


def ang(c, p):
    return math.degrees(math.atan2(p[1] - c[1], p[0] - c[0]))


def two_circles(c1, r1, c2, r2, near):
    d = math.dist(c1, c2)
    a = (r1 * r1 - r2 * r2 + d * d) / (2 * d)
    h = math.sqrt(r1 * r1 - a * a)
    e = ((c2[0] - c1[0]) / d, (c2[1] - c1[1]) / d)
    return min(((c1[0] + a * e[0] - s * h * e[1], c1[1] + a * e[1] + s * h * e[0]) for s in (1, -1)), key=lambda p: math.dist(p, near))


def goal():
    """The new corners of the pocket outline."""
    g = {"T": two_circles(C_BULGE, CENTRES, C_EDGE, math.hypot(R_EDGE - R_TIP, FLANK), C_TIP0)}
    a = ang(C_BULGE, g["T"]) - math.degrees(math.acos((R_BULGE + R_TIP) / math.dist(C_BULGE, g["T"])))
    g["A"], g["B"] = pol(C_BULGE, R_BULGE, a), pol(g["T"], -R_TIP, a)
    t = ang(C_EDGE, g["T"]) - math.degrees(math.atan2(FLANK, R_EDGE - R_TIP))      # the flank touches the plate's R81.72 edge here
    g["F1"], g["F0"] = pol(C_EDGE, R_EDGE, t), pol(g["T"], R_TIP, t)
    n = (math.cos(math.radians(A_LINE)), math.sin(math.radians(A_LINE)))
    kx = EYE[0] + TOP + R_CORNER
    g["K"] = (kx, C_SCAL[1] + (R_SCAL - R_CORNER - (kx - C_SCAL[0]) * n[0]) / n[1])
    g["P"], g["Q"], g["E"] = pol(C_SCAL, R_SCAL, A_LINE), pol(g["K"], R_CORNER, A_LINE), (EYE[0] + TOP, g["K"][1])
    g["S"] = (X_END, C_SCAL[1] + math.sqrt(R_SCAL ** 2 - (X_END - C_SCAL[0]) ** 2))
    return g


def near_points(g):
    """One point on each edge that gets the round. The line's foot lies on the web only as far as x -40.16."""
    m = (-40.1624, 8.3339)
    return [((g["P"][0] + m[0]) / 2, (g["P"][1] + m[1]) / 2, Z_FLOOR), (*pol(C_SCAL, R_SCAL, (ang(C_SCAL, g["S"]) + A_LINE) / 2), Z_FLOOR)]


def the_arc(segs, c, r, tol=0.01):
    got = [s for s in segs if s["kind"] == "arc" and not s["constr"] and abs(s["r"] - r) < tol and math.dist(s["pc"], c) < tol]
    assert len(got) == 1, ("arc not found, or found twice", c, r, [(s["name"], s["kind"], s.get("r"), s.get("pc")) for s in segs])
    return got[0]


def end_at(s, p, tol=0.01):
    w = [k for k, q in (("start", s["p0"]), ("end", s["p1"])) if math.dist(q, p) < tol]
    assert len(w) == 1, (s["name"], "has no single end at", p, s["p0"], s["p1"])
    return "%s.%s" % (s["name"], w[0])


def the_line(segs, p, tol=0.01):
    got = [s for s in segs if s["kind"] == "line" and not s["constr"] and min(math.dist(s["p0"], p), math.dist(s["p1"], p)) < tol]
    assert len(got) == 1, ("one line expected at", p, [s["name"] for s in got])
    return got[0]


def find(segs):
    """Names of the six segments and their ends, from today's geometry."""
    def shared(a, b):
        return next(p for p in (a["p0"], a["p1"]) for q in (b["p0"], b["p1"]) if math.dist(p, q) < 0.002)
    bulge, tip, corner, scal = the_arc(segs, C_BULGE, 21.5), the_arc(segs, C_TIP0, 5.5), the_arc(segs, C_CORNER0, 1.5), the_arc(segs, C_SCAL, 14.1)
    n = {"bulge": bulge["name"], "tip": tip["name"], "corner": corner["name"], "scallop": scal["name"]}
    j, k = shared(bulge, tip), shared(scal, corner)
    n["bulge_end"], n["scallop_end"] = end_at(bulge, j), end_at(scal, k)
    p = max((tip["p0"], tip["p1"]), key=lambda q: math.dist(q, j))
    q = max((corner["p0"], corner["p1"]), key=lambda q_: math.dist(q_, k))
    f, t = the_line(segs, p), the_line(segs, q)
    assert abs(math.dist(f["p0"], f["p1"]) - FLANK) < 0.002 and abs(t["p0"][0] - t["p1"][0]) < 0.002, ("flank or top line", f, t)
    n.update(flank=f["name"], flank_end=end_at(f, p), top=t["name"], top_end=end_at(t, q))
    return n


def recipe(n, g, up=True):
    """Arguments of sketch_edit. up: the sketch's normal is the part's +z."""
    points = {n["bulge_end"]: g["A"], "B": g["B"], "T": g["T"], n["flank_end"]: g["F0"], n["scallop_end"]: g["P"], "Q": g["Q"],
              "K": g["K"], n["top_end"]: g["E"]}
    entities = {"NotchLine": ("line", n["bulge_end"], "B"), "NotchTip": ("arc", "T", "B", n["flank_end"], "cw"),
                "ScallopLine": ("line", n["scallop_end"], "Q"), "ScallopCorner": ("arc", "K", "Q", n["top_end"], "ccw")}
    relations = [("tangent", n["bulge"], "NotchLine"), ("tangent", "NotchLine", "NotchTip"), ("tangent", "NotchTip", n["flank"]),
                 ("tangent", n["scallop"], "ScallopLine"), ("tangent", "ScallopLine", "ScallopCorner"), ("tangent", "ScallopCorner", n["top"])]
    dims = {"NotchTip_R": ("rad", "NotchTip", R_TIP), "NotchCentres_D": ("dist", n["bulge"] + ".center", "T", CENTRES),
            "ScallopCorner_R": ("rad", "ScallopCorner", R_CORNER), "ScallopLine_A": ("angle", "ScallopLine", n["top"], A_LINE)}
    return points, entities, relations, dims


def walls(g, p):
    """Metal between a hole's centre p and the notch: to the R19.9, to the new line."""
    (ax, ay), (bx, by) = g["A"], g["B"]
    t = max(0.0, min(1.0, ((p[0] - ax) * (bx - ax) + (p[1] - ay) * (by - ay)) / math.dist(g["A"], g["B"]) ** 2))
    return R_BULGE - math.dist(p, C_BULGE), math.dist(p, (ax + t * (bx - ax), ay + t * (by - ay)))


# ================================================================ SolidWorks
def read(d, name=SK):
    """({name: value mm or deg} of the driving dimensions, segments in part mm, status, normal along +z, z of the plane)"""
    import sketch_intent as SI
    f = feature(d, name)
    sk = cast(f.GetSpecificFeature2(), "ISketch")
    t = cast(cast(sk.ModelToSketchTransform, "IMathTransform").Inverse(), "IMathTransform").ArrayData
    pts, raw = SI._H()._sk_read(sk)

    def xy(i):
        return tuple((pts[i]["x"] * t[k] + pts[i]["y"] * t[3 + k] + t[9 + k]) * 1e3 for k in (0, 1))
    segs = [{"name": s["name"], "kind": s["kind"], "constr": s["constr"], "r": (s.get("r") or 0) * 1e3,
             **{k: xy(s[k]) for k in ("pc", "p0", "p1") if s.get(k) is not None}} for s in raw]
    dims = {m.Name: m.SystemValue * (1e3 if m.GetType() == 0 else 180 / math.pi) for _, m in SI._H()._sk_dims(f) if m.DrivenState != 1}
    return dims, segs, sk.GetConstrainedStatus(), t[8] > 0, t[11] * 1e3


def look(root):
    d = open_doc(root + "/" + EDITS[0])
    out = {"describe": sketch_describe(d, SK), "read": read(d), "tree": [f.Name for f in features(d)], "errors": whats_wrong(d),
           "volume": [mass(open_doc(root + "/" + e))["volume_mm3"] for e in EDITS]}
    try:
        out["found"] = find(out["read"][1])
    except AssertionError as ex:
        out["found"] = "NOT FOUND: %s" % (ex,)
    print(json.dumps(out, indent=1, default=str))
    return out


def m(p):
    return p[0] + TO_M[0], p[1] + TO_M[1]


def holes(d, r):
    return sorted({(round(i["origin"][0] * 1e3, 3), round(i["origin"][1] * 1e3, 3)) for _, i in find_faces(d, type="cylinder", radius_mm=r)
                   if i["concave"] and abs(abs(i["axis"][2]) - 1) < 1e-6})


def has(places, p, tol=0.005):
    return sum(math.dist(p, q) < tol for q in places)


def close(got, want, tol, what):
    assert abs(got - want) < tol, (what, "got", got, "expected", want)


def draw(d, n, g, up):
    """sketch_edit; one of the new dimensions may prove redundant (his relations aren't on record): then once more without it."""
    points, entities, relations, dims = recipe(n, g, up)
    for _ in range(3):
        try:
            z = read(d)[4]
            r = sketch_edit(d, SK, remove=[n["tip"], n["corner"]], points={k: (*v, z) for k, v in points.items()}, entities=entities,
                            relations=relations, dims=dims)
            print("sketch", {k: r[k] for k in ("status", "moved_mm", "relations_not_added")}, "dimensions", list(dims))
            return d
        except RuntimeError as ex:
            hit = next((k for k in dims if str(ex).startswith("dimension %s " % k) and "redundant" in str(ex)), None)
            if hit is None:
                raise
            print("RETRY without", hit, ":", ex)
            dims.pop(hit)
            d = reload(d, discard=True)
            activate(d)
            size(d)
    raise RuntimeError("the sketch did not close")


def stop_short(d, name, g):
    """The round on the arc's edge ends at x -30.7: so far along the edge from its end at the plate's edge."""
    f, ok = feature(d, name), False
    x = cast(f.GetDefinition(), "ISimpleFilletFeatureData2")
    assert x.AccessSelections(d, None), name
    try:
        x.EnablePartialEdgeParameters = True
        arc = [e for e in (cast(q, "IEdge") for q in x.Edges) if cast(e.GetCurve(), "ICurve").IsCircle()]
        assert len(arc) == 1, len(arc)
        pts = [[v * 1e3 for v in cast(v, "IVertex").GetPoint()] for v in (arc[0].GetStartVertex(), arc[0].GetEndVertex())]
        far = max(pts, key=lambda p: p[0])
        off = round(R_SCAL * math.radians(abs(ang(C_SCAL, g["S"]) - ang(C_SCAL, far))), 1)
        p = cast(x.GetPartialEdgeFilletData(arc[0]), "IPartialEdgeFilletData")
        start = far is pts[0]
        a, b = ((0, 0.0), (1, off / 1e3)) if start else ((1, off / 1e3), (0, 0.0))        # read back on the copy: SolidWorks counts from the edge's other end
        print("partial edge: from", pts, "off", off, "->", p.SetPartialFilletParameters(True, a[0], a[1], None, b[0], b[1], None))
        assert x.SetPartialEdgeFilletData(arc[0], p), "partial edge refused"
        ok = f.ModifyDefinition(x, d, None)
    finally:
        if not ok:
            x.ReleaseSelectionAccess()
    assert ok, name


def size(d):
    set_dim(d, "D1@" + SK, value_mm=R_BULGE)                            # first, while the old arcs still hold: at 21.5 + 5.5 = 27.0 the new line has no length
    set_dim(d, "D9@" + SK, value_mm=TOP)


def edit(root):
    left, right = [open_doc(root + "/" + e) for e in EDITS]
    activate(left)
    g = goal()
    # ---- the arm this was worked out on
    for d, v in zip((left, right), V_START):
        assert not whats_wrong(d), whats_wrong(d)
        close(mass(d)["volume_mm3"], v, 0.05, "start volume")
    names = [f.Name for f in features(left)]
    assert "CrankHole_Mouth" in names and "ScallopFoot" not in names, names
    dims, segs, status, up, _z = read(left)
    assert status == 3, status
    for k, v in (("D1", 21.5), ("D2", 5.5), ("D3", 14.1), ("D4", 23.0), ("D5", 6.4), ("D6", 23.36), ("D7", 8.5), ("D8", 6.0), ("D9", 12.1), ("D10", 1.5)):
        close(dims[k], v, 1e-4, k)
    assert len(dims) == 10, dims
    close(dim(left, "RearScrew_X@Sketch10")["value_mm"], -SCREW0[0], 1e-4, "RearScrew_X")
    close(dim(left, "RearScrew_Y@Sketch10")["value_mm"], SCREW0[1], 1e-4, "RearScrew_Y")
    assert has(holes(left, 1.25), SCREW0) == 1 and has(holes(right, 1.55), m(SCREW0)) == 1 and has(holes(right, 3.1), m(SCREW0)) == 1
    n = find(segs)
    print("segments", n)

    # ---- the outline
    size(left)
    first, before = ({s["name"]: s for s in q} for q in (segs, read(left)[1]))
    left = draw(left, n, g, up)
    dims2, segs2, status, _, _ = read(left)
    assert status == 3, status
    lost = {k for k in dims if k not in dims2}
    assert lost == {"D2", "D10"}, ("only the two redrawn radii may go", lost)
    now = {s["name"]: s for s in segs2}
    ends = {n[k].split(".")[0]: n[k].split(".")[1] for k in ("bulge_end", "flank_end", "scallop_end", "top_end")}
    for k, s in before.items():                                         # nothing else moved
        if k in (n["tip"], n["corner"]):
            continue
        for key, word in (("pc", "center"), ("p0", "start"), ("p1", "end")):
            # the flank slid with the old tip while D1 changed and is back where it began: a point may stand where it was first, or after the two sizes
            if key in s and ends.get(k) != word:
                assert min(math.dist(q[k][key], now[k][key]) for q in (first, before)) < 0.002, ("moved", k, word, s[key], now[k][key])
    want = [(C_BULGE, R_BULGE), (g["T"], R_TIP), (C_SCAL, R_SCAL), (g["K"], R_CORNER)]
    for c, r in want:
        got = [s for s in segs2 if s["kind"] == "arc" and not s["constr"] and abs(s["r"] - r) < 0.002 and math.dist(s["pc"], c) < 0.003]
        assert len(got) == 1, ("arc", c, r, got)
    places = [p for s in segs2 if not s["constr"] for p in (s.get("p0"), s.get("p1")) if p]
    for k in ("A", "B", "F0", "F1", "P", "Q", "E"):
        assert has(places, g[k], 0.003) >= (1 if k == "F1" else 2), ("corner", k, g[k])
    dim_rename(left, "D1@" + SK, "NotchBulge_R")
    dim_rename(left, "D9@" + SK, "ScallopTop_X")
    assert not rebuild(left), whats_wrong(left)
    v1 = mass(left)["volume_mm3"]
    close(v1, V_START[0] + DV_POCKET, 0.15, "after the outline")

    # ---- the round at the wall's foot: SolidWorks' own "partial edge" ends it at x -30.7, one feature, nothing split
    r = fillet_named(left, "ScallopFoot", 1.0, near=near_points(g), radius_name="ScallopFoot_R", tangent=False)
    assert not r["errors"], r
    stop_short(left, "ScallopFoot", g)
    assert not rebuild(left), whats_wrong(left)
    v2 = mass(left)["volume_mm3"]
    boxes = [[v * 1e3 for v in f.GetBox()] for f, _ in find_faces(left, feature_name="ScallopFoot")]
    x1 = max(b[3] for b in boxes)
    print("round: faces", len(boxes), "x up to", x1, "volume", v2 - v1)
    assert -30.95 < x1 < -30.4, ("the round must end at x -30.7: if it runs on to the plate's edge, see NOTES", boxes)
    close(v2 - v1, DV_ROUND, 0.35, "the round's volume")                # its end cap at x -30.7 is not in the hand calculation

    # ---- the rear tie screw
    set_dim(left, "RearScrew_X@Sketch10", value_mm=-SCREW[0])
    set_dim(left, "RearScrew_Y@Sketch10", value_mm=SCREW[1])
    assert not rebuild(left), whats_wrong(left)
    activate(right)
    assert not rebuild(right), whats_wrong(right)
    h = holes(left, 1.25)
    assert has(h, SCREW) == 1 and has(h, FRONT) == 1 and not has(h, SCREW0, 0.5), h
    for q in (1.55, 3.1):
        h = holes(right, q)
        assert has(h, m(SCREW)) == 1 and has(h, m(FRONT)) == 1 and not has(h, m(SCREW0), 0.5), (q, h, "the right half must follow")
    wall = [i["area_mm2"] for _, i in find_faces(right, type="cylinder", radius_mm=3.1) if math.dist((i["origin"][0] * 1e3, i["origin"][1] * 1e3), m(SCREW)) < 0.005]
    close(sum(wall), 2 * math.pi * 3.1 * 3.0, 0.05, "head recess: a whole wall, 3.0 deep")
    left_over = []
    for d, c, hole in ((left, C_BULGE, 1.25), (right, m(C_BULGE), 3.1)):
        n19 = [i for _, i in find_faces(d, type="cylinder", radius_mm=R_BULGE) if math.dist((i["origin"][0] * 1e3, i["origin"][1] * 1e3), c) < 0.005]
        assert n19, "no R19.9 wall in " + d.GetTitle()
        left_over.append(round(min(walls(g, SCREW)) - hole, 3))
    assert left_over[0] >= 3.3 and left_over[1] >= 1.5, ("metal between the screw and the notch", left_over)     # 3.37 and 1.52
    v = [mass(d)["volume_mm3"] for d in (left, right)]
    close(v[0], v2, 0.02, "the screw only moves in full metal")
    close(v[1] - V_START[1], v[0] - V_START[0], 0.05, "right half's change against the left's")
    return {"volume_mm3": v, "expected": [round(q + DV_POCKET + DV_ROUND, 3) for q in V_START], "round_x_to": x1, "metal_hole_recess": left_over, "names": n}
