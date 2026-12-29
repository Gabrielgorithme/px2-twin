"""FEWER-SCREWS, bolt hold bracket: the pair of countersunk M3 at the bracket's front becomes one, on the line through the rear one.
Parts: BoltHoldBracket (one hole 3.1 with the same countersink at x 8.66, y 0) and Tensioner (one drill hole 2.5 at x 35, z 0), each in its own hole sketch.
Then (EAR-AND-NECK, 28 December) the ear: bent up along the bracket's whole side instead of its front 5.65 mm, so there is no slot and no sharp inside corner beside
the bend. His own features only: the bend's height and length, the tall part's front edge, the base's side line; the notch and two rounded corners go. Bend inside radius 2.5 as before,
hinge and spring holes, tall part, tongue and stop screw as they are. Made: cut flat, bend, THEN drill and countersink the two screw holes (their heads end 0.7 inside the bend).
Then (BOLT-HINGE, 28 December) the hinge hole in the ear: tap drill 1.6 -> 2.5, for an M3 screw instead of an M2. docs/cad/BOLT-HINGE/hinge_edit.py comes right after
this script (the arm's hole and the screw itself).
A. Handles: M3x8 Countersunk-3 leaves, -2 moves to the new hole. The front one is bought as M3 x 6 (its tip then stays inside the 5.1 mm of the cable mount).
NOT RUN YET: first on a copy of the CAD folder (docs/cad/SMALL-EDITS-CAD/run_edit.py), then on his files. Volumes are computed on his STEP solids.
Not on record for the ear: which way the bend is extruded and which feature rounds the base's corners; both are read, printed and refused if unclear.
Not on record, so read here and refused if different: which circle is which (found by place), the relations of the construction lines between the holes."""
import math

EDITS = ["Components/BoltHoldBracket.SLDPRT", "Components/Tensioner.SLDPRT", "Assemblies/A. Handles.SLDASM"]
NEEDS = ["Components/*.SLDPRT", "Fasteners/**/*.SLDPRT"]
# dv, mm3: one countersunk hole (3.1 x 0.85 and the cone to 6.4) 36.83; one drill hole through the Tensioner's 5.1 top
# part mm: (rear hole, the pair, the new one)
BRACKET = {"sketch": "Sketch_MountHoles", "d": 3.1, "rear": (0.0, 0.0), "pair": ((8.66, -5.0), (8.66, 5.0)), "new": (8.66, 0.0), "uv": (0, 1), "dia": "MountFront_D", "x": "MountFront_X", "dv": 36.83}
MOUNT = {"sketch": "Sketch12", "d": 2.5, "rear": (26.34, 0.0), "pair": ((35.0, -5.0), (35.0, 5.0)), "new": (35.0, 0.0), "uv": (0, 2), "dia": "TapDrill_D", "x": "BracketFront_X", "dv": 25.035}
# the ear, part mm. Old values as read on 23 December (docs/cad/sketch_method/scan_2026-12-23.json); names given where a size changes or decides
EAR = {"LowEar_Z": 9.0, "TallEar_X0": 10.25, "Front_X": 18.15, "Rear_X": 5.0, "BendLine_Y": 2.5, "Step_R": 3.0, "Corner_R": 2.5}
EAR_WAS = {"D1@Sketch_EarBend": 2.5, "D2@Sketch_EarBend": 2.5, "D3@Sketch_EarBend": 5.0, "D4@Sketch_EarBend": 17.5, "D6@Sketch_EarBend": 2.5, "D7@Sketch_EarBend": 5.0,
           "D1@Sketch_EarUpper": 10.25, "D2@Sketch_EarUpper": 13.0, "D3@Sketch_EarUpper": 9.0, "D4@Sketch_EarUpper": 17.5,
           "D1@Sketch_Base": 5.0, "D3@Sketch_Base": 12.5, "D4@Sketch_Base": 10.0, "D5@Sketch_Base": 10.0, "D6@Sketch_Base": 2.5, "Front_X@Sketch_Base": 18.15}
EAR_VOLUME = 1460.34                                                   # docs/fe/fewer_screws/ear.py, shape(-5, 0)
HINGE_TAP = (1.6, 2.5)                                                 # BOLT-HINGE: M2 -> M3
GONE = "M3x8 Countersunk-3"
STAYS = "M3x8 Countersunk-2"


def segs(d, sketch):
    """(name, kind, construction, centre or None, radius) in part mm."""
    sk = cast(feature(d, sketch).GetSpecificFeature2(), "ISketch")
    t = cast(cast(sk.ModelToSketchTransform, "IMathTransform").Inverse(), "IMathTransform").ArrayData
    out = []
    for s in sk.GetSketchSegments():
        s = cast(s, "ISketchSegment")
        c = r = None
        if s.GetType() == 1:
            a = cast(s, "ISketchArc")
            p = cast(a.GetCenterPoint2(), "ISketchPoint")
            c = [1e3 * (sum((p.X, p.Y, p.Z)[i] * t[3 * i + j] for i in range(3)) + t[9 + j]) for j in range(3)]
            r = a.GetRadius() * 1e3
        out.append((s.GetName(), s.GetType(), s.ConstructionGeometry, c, r))
    return out


def one(rows, q, uv):
    got = [r for r in rows if r[3] and not r[2] and math.dist((r[3][uv[0]], r[3][uv[1]]), q) < 0.02]
    assert len(got) == 1, (q, rows)
    return got[0]


def part(d, w):
    activate(d)
    assert not whats_wrong(d), whats_wrong(d)
    v0, rows = mass(d)["volume_mm3"], segs(d, w["sketch"])
    print(w["sketch"], sketch_describe(d, w["sketch"]))
    rear, keep, gone = one(rows, w["rear"], w["uv"]), one(rows, w["pair"][0], w["uv"]), one(rows, w["pair"][1], w["uv"])
    assert len([r for r in rows if not r[2]]) == 3, rows                 # three holes and construction lines, nothing else
    p = list(keep[3])
    p[w["uv"][1]] = w["new"][1]
    # his triangle placed the pair; the rear hole keeps its place by its own two sizes, the front one by its distance and the common line
    ax = "xyz"[w["uv"][0]]
    dims = {w["dia"]: ("dia", keep[0], w["d"]), w["x"]: (ax, "O", keep[0] + ".center", w["new"][0])}
    rel = [("same_" + "xyz"[w["uv"][1]], "O", keep[0] + ".center"), ("same_" + "xyz"[w["uv"][1]], "O", rear[0] + ".center"), ("equal", rear[0], keep[0])]
    if math.hypot(*w["rear"]) > 0.01:
        dims["BracketRear_X"] = (ax, "O", rear[0] + ".center", w["rear"][0])
    # old sizes on the holes that stay go first, or the new ones are one too many
    for n in [m["name"].split("@")[0] for m in dim_list(d, w["sketch"])]:
        drop_dim(d, n + "@" + w["sketch"])
    sketch_edit(d, w["sketch"], remove=[gone[0]] + [r[0] for r in rows if r[2]], points={keep[0] + ".center": tuple(p)}, relations=rel, dims=dims,
                why={k: "the bracket's own hole distance, 8.66, kept" for k in (w["x"], "BracketRear_X")})
    assert not rebuild(d), whats_wrong(d)
    sk = cast(feature(d, w["sketch"]).GetSpecificFeature2(), "ISketch")
    assert sk.GetConstrainedStatus() == 3, w["sketch"]
    after = [r for r in segs(d, w["sketch"]) if not r[2]]
    assert len(after) == 2
    one(after, w["rear"], w["uv"]), one(after, w["new"], w["uv"])
    v1 = mass(d)["volume_mm3"]
    assert abs(v1 - v0 - w["dv"]) < 0.1, (w["sketch"], v0, v1, "expected", w["dv"], "more: is the countersink on the moved hole?")
    assert len(body_list(d)) == 1
    return {"volume_mm3": [v0, v1]}


def lines(d, sketch):
    """{name: [start, end]} of the lines, part mm."""
    sk = cast(feature(d, sketch).GetSpecificFeature2(), "ISketch")
    t = cast(cast(sk.ModelToSketchTransform, "IMathTransform").Inverse(), "IMathTransform").ArrayData
    at = lambda p: [1e3 * (sum((p.X, p.Y, p.Z)[i] * t[3 * i + j] for i in range(3)) + t[9 + j]) for j in range(3)]
    out = {}
    for s in sk.GetSketchSegments():
        s = cast(s, "ISketchSegment")
        if s.GetType() == 0 and not s.ConstructionGeometry:
            ln = cast(s, "ISketchLine")
            out[s.GetName()] = [at(cast(q, "ISketchPoint")) for q in (ln.GetStartPoint2(), ln.GetEndPoint2())]
    return out, t


def line_at(rows, a, b):
    """(name, word of the end at a, word of the end at b) of the one line from a to b (x, y)."""
    got = [(n, w) for n, q in rows.items() for w in (("start", "end"), ("end", "start"))
           if math.dist(q[w[0] == "end"][:2], a) < 0.01 and math.dist(q[w[1] == "end"][:2], b) < 0.01]
    assert len(got) == 1, (a, b, rows)
    return got[0][0], got[0][1][0], got[0][1][1]


def ear(d):
    """The ear along the whole side. After part(): the screw hole at y -5 stood where the bend goes now."""
    activate(d)
    v0 = mass(d)["volume_mm3"]
    for n, v in EAR_WAS.items():
        assert abs(dim(d, n)["value_mm"] - v) < 1e-4, (n, dim(d, n), v)
    print("Sketch_EarBend", sketch_describe(d, "Sketch_EarBend"), "Sketch_EarUpper", sketch_describe(d, "Sketch_EarUpper"))

    # 1. the tall part reaches the front edge by itself, the bend stops at the step's height
    set_dim(d, "D2@Sketch_EarUpper", value_mm=EAR["Front_X"])
    set_dim(d, "D4@Sketch_EarBend", value_mm=EAR["LowEar_Z"])
    assert not rebuild(d), whats_wrong(d)
    assert abs(mass(d)["volume_mm3"] - v0) < 0.05, (v0, mass(d)["volume_mm3"], "the same body, only split elsewhere")

    # 2. the bend's length: from the front edge back to the rear edge
    long = EAR["Front_X"] + EAR["Rear_X"]
    assert abs(dim(d, "D1@Boss-EarBend")["value_mm"] - 5.65) < 1e-4, dim(d, "D1@Boss-EarBend")
    x = lines(d, "Sketch_EarBend")[1][9] * 1e3
    print("the bend's sketch stands at part x", x)
    assert abs(x - EAR["Front_X"]) < 0.01, ("drawn from the other end: move Sketch_EarBend to the front face first (its plane at 12.5 goes with the notch)", x)

    # 3. the base's side: the rounds of the two corners that go, then the notch and the outer line; one line on the bend line instead
    rounds = {f.Name for f in features(d) if f.GetTypeName2() == "Fillet"}
    mine = {n for n in rounds if find_faces(d, type="cylinder", radius_mm=2.5, feature_name=n)}
    faces = [i for n in mine for _, i in find_faces(d, type="cylinder", feature_name=n)]
    assert len(mine) == 1 and len(faces) == 3 and all(abs(abs(i["axis"][2]) - 1) < 1e-6 for i in faces), ("one feature with the base's three corners expected", mine, faces)
    d.ClearSelection2(True)
    assert feature(d, mine.pop()).Select2(False, 0) and cast(d.Extension, "IModelDocExtension").DeleteSelection2(0)
    rows, _ = lines(d, "Sketch_Base")
    x0, x1, xn, y0, y1 = -EAR["Rear_X"], EAR["Front_X"], 12.5, -10.0, -EAR["BendLine_Y"]
    side, notch, bend = line_at(rows, (x0, y0), (xn, y0)), line_at(rows, (xn, y0), (xn, y1)), line_at(rows, (xn, y1), (x1, y1))
    rear, front = line_at(rows, (x0, y0), (x0, 10.0)), line_at(rows, (x1, y1), (x1, -2.0))
    a, b = rear[0] + "." + rear[1], front[0] + "." + front[1]
    sketch_edit(d, "Sketch_Base", remove=[side[0], notch[0], bend[0]], points={a: (x0, y1, 0.0)}, entities={"BendLine": ("line", a, b)},
                relations=[("along_x", "BendLine")], dims={"BendLine_Y": ("y", "O", a, EAR["BendLine_Y"])})
    set_dim(d, "D1@Boss-EarBend", value_mm=long)
    assert not rebuild(d), whats_wrong(d)

    # 4. the rear corner's round again, and one in the step up to the tall part
    y = -6.25
    for n, r, at, w in (("Corner_Rear", EAR["Corner_R"], (x0, 10.0, 1.25), "Corner_R"), ("Ear_Step", EAR["Step_R"], (EAR["TallEar_X0"], y, EAR["LowEar_Z"]), "Step_R")):
        f = fillet_named(d, n, r, near=[at], radius_name=w, tangent=False)
        assert not f["errors"], f
    for old, new in (("D4@Sketch_EarBend", "LowEar_Z"), ("D1@Sketch_EarUpper", "TallEar_X0"), ("D2@Sketch_EarUpper", "TallEar_X1"), ("D1@Boss-EarBend", "Ear_L")):
        dim_rename(d, old, new)

    # 5. the hinge hole, M3 instead of M2
    assert abs(mass(d)["volume_mm3"] - EAR_VOLUME) < 0.1, (mass(d)["volume_mm3"], EAR_VOLUME)
    assert abs(dim(d, "D3@Sketch_EarHoles")["value_mm"] - HINGE_TAP[0]) < 1e-5, dim(d, "D3@Sketch_EarHoles")
    set_dim(d, "D3@Sketch_EarHoles", value_mm=HINGE_TAP[1])
    dim_rename(d, "D3@Sketch_EarHoles", "HingeTap_D")
    assert not rebuild(d), whats_wrong(d)

    # read back
    assert not whats_wrong(d), whats_wrong(d)
    for n in ("Sketch_Base", "Sketch_EarBend", "Sketch_EarUpper", "Sketch_EarHoles"):
        assert cast(feature(d, n).GetSpecificFeature2(), "ISketch").GetConstrainedStatus() == 3, n
    v = mass(d)["volume_mm3"]
    want = EAR_VOLUME - math.pi / 4 * (HINGE_TAP[1] ** 2 - HINGE_TAP[0] ** 2) * 2.5        # 1453.09
    assert abs(v - want) < 0.1 and len(body_list(d)) == 1, (v, want)
    inside = [i for _, i in find_faces(d, type="cylinder", radius_mm=2.5) if i["concave"] and abs(abs(i["axis"][0]) - 1) < 1e-6]
    assert inside, "the bend's inside radius 2.5 is gone"
    for r, area in ((0.8, 0.0), (0.6, math.pi * 1.2 * 2.5), (1.25, 2 * math.pi * 2.5 * 2.5)):      # 1.25: hinge and stop screw
        assert abs(sum(i["area_mm2"] for _, i in find_faces(d, type="cylinder", radius_mm=r) if i["concave"]) - area) < 0.05, ("hinge, spring or stop hole", r)
    return {"volume_mm3": [v0, v]}


def dim_list(d, sketch):
    out, f = [], feature(d, sketch)
    dd = f.GetFirstDisplayDimension()
    while dd:
        m = cast(cast(dd, "IDisplayDimension").GetDimension2(0), "IDimension")
        out.append({"name": m.Name, "driven": m.DrivenState})
        dd = f.GetNextDisplayDimension(dd)
    return out


def drop_dim(d, full):
    d.ClearSelection2(True)
    assert cast(d.Extension, "IModelDocExtension").SelectByID2(full, "DIMENSION", 0, 0, 0, False, 0, None, 0), full
    assert cast(d.Extension, "IModelDocExtension").DeleteSelection2(0), full


def spot(c):
    return [round(v * 1e3, 4) for v in cast(c.Transform2, "IMathTransform").ArrayData[9:12]]


def bores(c, r):
    out = []
    for b in c.GetBodies3(0)[0]:
        for f in cast(b, "IBody2").GetFaces():
            s = cast(cast(f, "IFace2").GetSurface(), "ISurface")
            if s.IsCylinder() and abs(s.CylinderParams[6] * 1e3 - r) < 0.002:
                out.append((s.CylinderParams, f))
    return out


def assembly(root):
    a = open_doc(root + "/" + EDITS[2])
    activate(a)
    a.ForceRebuild3(False)
    was = {c.Name2: spot(c) for c in components(a, top_only=True)}
    rows = {m["name"]: [e["composant"] or "" for e in m["entites"]] for m in mates(a)}
    mine = {n for n, cs in rows.items() if any(x.split("/")[-1] in (GONE, STAYS) for x in cs)}
    wrong = {w["fonction"] for w in whats_wrong(a)}
    assert wrong <= mine, (wrong, "only the two screws' own mates may have lost their holes")
    a.ClearSelection2(True)
    assert comp(a, GONE).Select4(False, None, False) and cast(a.Extension, "IModelDocExtension").DeleteSelection2(0)
    # the screw that stays: its concentric mate is made again on the new hole, whichever hole it hung on
    left = [m for m in mates(a) if any((e["composant"] or "").split("/")[-1] == STAYS for e in m["entites"])]
    print("mates of the screw that stays:", [(m["name"], m["type"], [e["composant"] for e in m["entites"]]) for m in left])
    for m in left:
        if "oncentric" in str(m["type"]) + m["name"]:
            a.ClearSelection2(True)
            assert m["feature"].Select2(False, 0) and cast(a.Extension, "IModelDocExtension").DeleteSelection2(0), m["name"]
    hole = [f for p, f in bores(comp(a, "BoltHoldBracket-1"), 1.55) if math.hypot(p[0] * 1e3 - 8.66, p[1] * 1e3) < 0.02]
    shank = [f for _, f in bores(comp(a, STAYS), 1.5)]
    assert hole and shank, (len(hole), len(shank))
    old = {m["name"] for m in mates(a)}
    a.ClearSelection2(True)
    assert cast(hole[0], "IEntity").Select4(False, None) and cast(shank[0], "IEntity").Select4(True, None)
    m, err = cast(a, "IAssemblyDoc").AddMate5(1, 2, False, 0, 0, 0, 0.0, 0.0, 0.0, 0.0, 0.0, False, False, 0)
    assert m is not None and err in (0, 1), err
    [q for q in mates(a) if q["name"] not in old][0]["feature"].Name = "Concentric_Bracket_Front"
    a.ForceRebuild3(False)
    assert not whats_wrong(a), whats_wrong(a)
    now = {c.Name2: spot(c) for c in components(a, top_only=True)}
    assert set(was) - set(now) == {GONE}, set(was) ^ set(now)
    moved = {k: (was[k], now[k]) for k in now if math.dist(was[k], now[k]) > 1e-3}
    assert set(moved) == {STAYS}, moved
    assert math.dist(now[STAYS][:2], (-212.487, -0.05)) < 0.005 and abs(now[STAYS][2] - was[STAYS][2]) < 0.001, now[STAYS]
    return {"moved": moved, "to": {k: clearance(a, STAYS, k) for k in ("BoltHoldBracket-1", "Tensioner-1", "BoltHoldArm-1")},
            "ear_to": {k: clearance(a, "BoltHoldBracket-1", k) for k in ("BoltHoldArm-1", "BoltHoldSpring-1")}}


def edit(root):
    out = {e: part(open_doc(root + "/" + e), w) for e, w in ((EDITS[0], BRACKET), (EDITS[1], MOUNT))}
    out["ear"] = ear(open_doc(root + "/" + EDITS[0]))
    # hole over hole: bracket origin -221.147, Tensioner origin -247.487 (data/cad_sync/reference.json)
    assert abs((-221.147 + 8.66) - (-247.487 + 35.0)) < 0.01
    return {**out, "A. Handles": assembly(root)}
