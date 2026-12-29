"""FEWER-SCREWS, the lever's middle arm: the front M3x8 between its two halves goes, with its holes and head recess. The rear one stays.
PlateMidarmV2: the front circle of Sketch10 (thread hole). PlateMidarmV2_M (derived): its circle in Sketch2 (clear hole) and the open recess in Sketch1.
Then (EAR-AND-NECK, 28 December) the neck beside the eye gets 0.5 mm more metal on its back, both halves: two sizes of his Sketch1, no new feature. NeckBack_R (his R25 round
the scallop, D19) 25 -> 25.5 about the same centre; NeckFlow_R (his R40 on to the elbow, D5) 40 -> 60, still tangent. Pocket, trigger side, eye and holes stay. Same set-up, same cutter.
A. Arm: M3x8-2 out.
Runs AFTER TRIGGER-TOUCH's midarm_touch_edit.py (that one checks the volumes and the front hole of today; the neck was sized on its shape).
NOT RUN YET: first on a copy of the CAD folder (docs/cad/SMALL-EDITS-CAD/run_edit.py), then on his files.
Read first: 25 December's export draws this screw 2.15 mm beside its hole; print() below gives the live figure, which leaves with the screw.
V2 for POSTS-SCREWS-CAD (28 December): EditRebuild3 only. midarm_touch_edit.py HAS run on his files (28 December, BOW-EDITS-CAD): never run it again. Start volumes 7570.5 and 7368.4.
Not in here: the 0.2 to 0.3 edge break at (-38.8, 7.9, 0) on both halves (drawing note, see RUN_ORDER.md) and the folded gap (check/neck_folded.py, on the copy's STEP)."""
import math

EDITS = ["Components/PlateMidarmV2.SLDPRT", "Components/PlateMidarmV2_M.SLDPRT", "Assemblies/A. Arm.SLDASM"]
NEEDS = ["Components/*.SLDPRT", "Fasteners/**/*.SLDPRT", "Bearings/*.SLDPRT"]
FRONT = (37.0705, 4.2221)                                              # left half's x, y
TO_M = (25.5864, -58.1676)                                             # left half's x, y -> right half's
FRONT_M = (62.6569, -53.9455)
SCREW = "M3x8-2"
# metal that comes back: the thread hole 2.5 x 6.45; on the right 3.1 x 3.45 and the recess 3.0 deep, open to the edge (7774.444 + 63.32 - 116.61 - 7572.313)
START = (7570.521, 7368.39)                                             # read in SolidWorks after BOW-EDITS-CAD
DV_LEFT = 31.66
DV_RIGHT = 147.45                                                       # 148.84 by hand, less 1.39: SolidWorks' own mirrored body reads 1.39 less than the left half it mirrors, today too (read before Sketch1, 7569.129 against 7570.521)
# the neck: size now, size after, new name. Volume by model with the same outer round both times (docs/fe/fewer_screws/midarm.py, thicker): +290 per half; the round at the
# elbow follows the new edge in SolidWorks its own way, so 8 either side
NECK = {"D19": (25.0, 25.5, "NeckBack_R"), "D5": (40.0, 60.0, "NeckFlow_R")}
NECK_C = {25.5: (-37.7759, -8.6776), 60.0: (-56.6457, 74.7141)}         # centres after, left half's x, y
DV_NECK = 321.6                                                         # read on the copy; the two outlines' area apart times the thickness gives 318.8 (49.42 mm2 x 6.45), the solved solid itself 328 (its elbow round is 3.5 there, his is 5). The 290 of EAR-AND-NECK was too low
DV_NECK_TOL = 0.5


def segs(d, sketch):
    sk = cast(feature(d, sketch).GetSpecificFeature2(), "ISketch")
    t = cast(cast(sk.ModelToSketchTransform, "IMathTransform").Inverse(), "IMathTransform").ArrayData

    def at(p):
        p = cast(p, "ISketchPoint")
        return [1e3 * (sum((p.X, p.Y, p.Z)[i] * t[3 * i + j] for i in range(3)) + t[9 + j]) for j in (0, 1)]
    out = []
    for s in sk.GetSketchSegments():
        s = cast(s, "ISketchSegment")
        if s.GetType() == 1:
            out.append((s.GetName(), [at(cast(s, "ISketchArc").GetCenterPoint2())]))
        else:
            ln = cast(s, "ISketchLine")
            out.append((s.GetName(), [at(ln.GetStartPoint2()), at(ln.GetEndPoint2())]))
    return out


def near(d, sketch, p, r):
    """Names of the segments whose points all lie within r of p."""
    rows = segs(d, sketch)
    got = [n for n, pts in rows if all(math.dist(q, p) < r for q in pts)]
    print(sketch, rows, "->", got)
    return got


def holes(d, r):
    return sorted({(round(i["origin"][0] * 1e3, 3), round(i["origin"][1] * 1e3, 3)) for _, i in find_faces(d, type="cylinder", radius_mm=r)
                   if i["concave"] and abs(abs(i["axis"][2]) - 1) < 1e-6})


def has(places, p):
    return any(math.dist(p, q) < 0.005 for q in places)


def neck(left, right):
    """0.5 mm more metal on the neck's back. Room afterwards over the lever's whole swing: 0.70 to PlateArm, folded (docs/cad/EAR-AND-NECK/neck_room.json)."""
    activate(left)
    assert "ScallopFoot" in [f.Name for f in features(left)], "run TRIGGER-TOUCH's midarm_touch_edit.py first"
    was = [mass(d)["volume_mm3"] for d in (left, right)]
    kept = [holes(left, 1.25), holes(right, 1.55), holes(right, 3.1)]
    for n, (old, _, _) in NECK.items():
        assert abs(dim(left, n + "@Sketch1")["value_mm"] - old) < 1e-4, (n, dim(left, n + "@Sketch1"))
    for n in ("D5", "D19"):                                             # the long arc first: the R25.5 then only slides along it
        set_dim(left, n + "@Sketch1", value_mm=NECK[n][1])
    assert not rebuild(left), (whats_wrong(left), "a round of his that no longer fits at the elbow? Read which, do not drop it")
    assert cast(feature(left, "Sketch1").GetSpecificFeature2(), "ISketch").GetConstrainedStatus() == 3
    for n, (_, _, new) in NECK.items():
        dim_rename(left, n + "@Sketch1", new)
    activate(right)
    assert not rebuild(right), whats_wrong(right)
    for d, t in ((left, (0.0, 0.0)), (right, TO_M)):
        for r, c in NECK_C.items():
            got = [i["origin"] for _, i in find_faces(d, type="cylinder", radius_mm=r)]
            assert any(math.dist((o[0] * 1e3, o[1] * 1e3), (c[0] + t[0], c[1] + t[1])) < 0.01 for o in got), ("arc not where it was sized", r, c, got)
    assert kept == [holes(left, 1.25), holes(right, 1.55), holes(right, 3.1)], "a hole moved"
    v = [mass(d)["volume_mm3"] for d in (left, right)]
    dv = [b - a for a, b in zip(was, v)]
    assert all(abs(q - DV_NECK) < DV_NECK_TOL for q in dv) and abs(dv[0] - dv[1]) < 0.5, (was, v, "expected", DV_NECK)
    return {"volume_mm3": [was, v]}


def places(a):
    return {c.Name2: [round(v, 9) for v in cast(c.Transform2, "IMathTransform").ArrayData[:12]] for c in components(a, top_only=True)}


def edit(root):
    left, right = [open_doc(root + "/" + e) for e in EDITS[:2]]
    was = []
    for d in (left, right):
        activate(d)
        assert not whats_wrong(d), whats_wrong(d)
        was.append(mass(d)["volume_mm3"])
    assert abs(was[0] - START[0]) < 0.1 and abs(was[1] - START[1]) < 0.1, (was, START, "not the arm BOW-EDITS-CAD left")
    rest = {r: len(holes(d, r)) for d, r in ((left, 1.25), (right, 3.1))}
    assert has(holes(left, 1.25), FRONT) and has(holes(right, 1.55), FRONT_M) and rest == {1.25: 2, 3.1: 3}, rest      # the third R3.1: a 0.02 mm2 sliver at the mouth of the front recess, it goes with it

    # the right half first: its circles follow the left's hole and would be left hanging
    n = near(right, "Sketch2", FRONT_M, 0.05)
    assert len(n) == 1, n
    sketch_edit(right, "Sketch2", remove=n)
    n = near(right, "Sketch1", FRONT_M, 8.0)
    assert 1 <= len(n) <= 4, n
    sketch_edit(right, "Sketch1", remove=n)
    assert not rebuild(right), whats_wrong(right)
    activate(left)
    n = near(left, "Sketch10", FRONT, 0.05)
    assert len(n) == 1, n
    sketch_edit(left, "Sketch10", remove=n)
    assert not rebuild(left), whats_wrong(left)
    activate(right)
    assert not rebuild(right), whats_wrong(right)

    assert len(holes(left, 1.25)) == 1 and not has(holes(left, 1.25), FRONT), holes(left, 1.25)
    assert not has(holes(right, 1.55), FRONT_M) and len(holes(right, 3.1)) == 1, (holes(right, 1.55), holes(right, 3.1))
    v = [mass(d)["volume_mm3"] for d in (left, right)]
    assert abs(v[0] - was[0] - DV_LEFT) < 0.1 and abs(v[1] - was[1] - DV_RIGHT) < 0.5, (was, v, "expected", DV_LEFT, DV_RIGHT)

    more = neck(left, right)

    a = open_doc(root + "/" + EDITS[2])
    activate(a)
    a.EditRebuild3()
    pos = places(a)
    rows = {m["name"]: [(e["composant"] or "").split("/")[-1] for e in m["entites"]] for m in mates(a)}
    theirs = {k for k, cs in rows.items() if SCREW in cs}
    wrong = {w["fonction"] for w in whats_wrong(a)}
    assert wrong <= theirs, (wrong, "only the outgoing screw's mates may have lost their hole")
    t = cast(comp(a, "PlateMidarmV2-2").Transform2, "IMathTransform").ArrayData
    hole = [sum((FRONT[0], FRONT[1], 0.0)[i] * t[3 * i + j] for i in range(3)) + t[9 + j] * 1e3 for j in range(3)]
    off = math.dist((hole[0], hole[2]), (pos[SCREW][9] * 1e3, pos[SCREW][11] * 1e3))
    print("front screw beside its hole, mm:", off, "mates", sorted(theirs))
    assert off < 4.0, "this is not the front screw"
    a.ClearSelection2(True)
    assert comp(a, SCREW).Select4(False, None, False) and cast(a.Extension, "IModelDocExtension").DeleteSelection2(0)
    a.EditRebuild3()
    assert not whats_wrong(a), whats_wrong(a)
    assert set(rows) - {m["name"] for m in mates(a)} == theirs, "other mates went too"
    now = places(a)
    moved = [k for k in now if max(abs(p - q) for p, q in zip(now[k], pos[k])) > 1e-6]
    assert not moved and set(pos) - set(now) == {SCREW}, (moved, "did the front screw's mates also place the halves?")
    return {"volume_mm3": [was, v], "neck": more, "screw_was_off_mm": off, "halves": clearance(a, "PlateMidarmV2-2", "PlateMidarmV2_M-1")}
