"""FEWER-SCREWS, the lever's middle arm: the front M3x8 between its two halves goes, with its holes and head recess. The rear one stays.
PlateMidarmV2: the front circle of Sketch10 (thread hole). PlateMidarmV2_M (derived): its circle in Sketch2 (clear hole) and the open recess in Sketch1.
A. Arm: M3x8-2 out. Works before or after TRIGGER-TOUCH's midarm_touch_edit.py, which must then not ask for the front hole any more (its FRONT checks).
NOT RUN YET: first on a copy of the CAD folder (docs/cad/SMALL-EDITS-CAD/run_edit.py), then on his files.
Read first: 25 December's export draws this screw 2.15 mm beside its hole; print() below gives the live figure, which leaves with the screw."""
import math

EDITS = ["Components/PlateMidarmV2.SLDPRT", "Components/PlateMidarmV2_M.SLDPRT", "Assemblies/A. Arm.SLDASM"]
NEEDS = ["Components/*.SLDPRT", "Fasteners/**/*.SLDPRT", "Bearings/*.SLDPRT"]
FRONT = (37.0705, 4.2221)                                              # left half's x, y
TO_M = (25.5864, -58.1676)                                             # left half's x, y -> right half's
FRONT_M = (62.6569, -53.9455)
SCREW = "M3x8-2"
# metal that comes back: the thread hole 2.5 x 6.45; on the right 3.1 x 3.45 and the recess 3.0 deep, open to the edge (7774.444 + 63.32 - 116.61 - 7572.313)
DV_LEFT = 31.66
DV_RIGHT = 148.84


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


def places(a):
    return {c.Name2: [round(v, 9) for v in cast(c.Transform2, "IMathTransform").ArrayData[:12]] for c in components(a, top_only=True)}


def edit(root):
    left, right = [open_doc(root + "/" + e) for e in EDITS[:2]]
    was = []
    for d in (left, right):
        activate(d)
        assert not whats_wrong(d), whats_wrong(d)
        was.append(mass(d)["volume_mm3"])
    rest = {r: len(holes(d, r)) for d, r in ((left, 1.25), (right, 3.1))}
    assert has(holes(left, 1.25), FRONT) and has(holes(right, 1.55), FRONT_M) and rest == {1.25: 2, 3.1: 2}, rest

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

    a = open_doc(root + "/" + EDITS[2])
    activate(a)
    a.ForceRebuild3(False)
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
    a.ForceRebuild3(False)
    assert not whats_wrong(a), whats_wrong(a)
    assert set(rows) - {m["name"] for m in mates(a)} == theirs, "other mates went too"
    now = places(a)
    moved = [k for k in now if max(abs(p - q) for p, q in zip(now[k], pos[k])) > 1e-6]
    assert not moved and set(pos) - set(now) == {SCREW}, (moved, "did the front screw's mates also place the halves?")
    return {"volume_mm3": [was, v], "screw_was_off_mm": off, "halves": clearance(a, "PlateMidarmV2-2", "PlateMidarmV2_M-1")}
