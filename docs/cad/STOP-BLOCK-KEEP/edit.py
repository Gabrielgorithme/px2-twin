"""STOP-BLOCK-KEEP: the printed stop block gets a clip round the end of its steel bar (one sketch, one boss, merged).

The clip starts on the block's side, goes round the bar's end at pin D and 2.5 mm back over the bar's back, wall 1.2 mm.
It has its own extrusion because it is shorter than the block: the spring's coil stands where the block's first 3.1 mm are.
Sketch1 (landing face, sides, back) is not touched. Outline: shape.py, same numbers.
"""
import math

EDITS = ["Components/StopBlock98A.SLDPRT"]
VOLUME_BEFORE = 126.885
OUT = {"A": (9.75, 4.0358), "B": (10.7422, 4.7394), "C": (11.027, 6.4124), "D": (9.8701, 8.0438), "E": (8.1971, 8.3286),
       "G": (6.1578, 6.8825), "H": (6.8519, 5.9036), "S": (8.8912, 7.3497), "F": (10.0481, 5.7183), "F1": (9.75, 5.5069)}
START = 3.45
DEPTH = 4.65


def face_list(d):
    """Planes of the part: normal, distance, area."""
    out = []
    for b in bodies(d):
        for f in b.GetFaces():
            f = cast(f, "IFace2")
            s = cast(f.GetSurface(), "ISurface")
            if s.IsPlane():
                p = s.PlaneParams
                out.append([round(abs(v), 3) for v in p[:3]] + [round(abs(sum(p[i] * p[i + 3] for i in range(3))) * 1e3, 3),
                                                              round(f.GetArea() * 1e6, 3)])
    return sorted(out)


def edge_x0(d, p, q):
    """The block's edge at part x = 0 between two (y, z) points."""
    found = []
    for b in bodies(d):
        for e in b.GetEdges():
            e = cast(e, "IEdge")
            a, z = cast(e.GetStartVertex(), "IVertex").GetPoint(), cast(e.GetEndVertex(), "IVertex").GetPoint()
            pts = [[v * 1e3 for v in a], [v * 1e3 for v in z]]
            for m, n in (pts, pts[::-1]):
                if math.dist(m, (0, *p)) < 2e-3 and math.dist(n, (0, *q)) < 2e-3:
                    found.append(cast(e, "IEntity"))
    assert len(found) == 1, "edge not found: " + str((p, q))
    return found[0]


def edit(root):
    d = open_doc(root + "/" + EDITS[0])
    activate(d)
    assert not whats_wrong(d), "rebuild errors before the edit"
    assert abs(mass(d)["volume_mm3"] - VOLUME_BEFORE) < 0.01, "not the block this edit was worked out on"
    before = face_list(d)
    back = edge_x0(d, (6.0, 2.8477), OUT["F1"])
    side = edge_x0(d, (9.75, 0.0), OUT["F1"])
    d.ClearSelection2(True)
    assert feature(d, "Front Plane").Select2(False, 0), "plane not selected"      # Sketch1's own plane: part y, z
    sm = d.SketchManager
    sm.InsertSketch(True)
    sm.AddToDB = True
    P = {k: (x / 1e3, y / 1e3, 0.0) for k, (x, y) in OUT.items()}
    S = {}
    for a, b in ("AB", "CD", "EG", "GH", "HS", "SF", ("F", "F1"), ("F1", "A")):
        S[a + b] = cast(sm.CreateLine(*P[a], *P[b]), "ISketchSegment")
    S["BC"] = cast(sm.CreateArc(*P["F"], *P["B"], *P["C"], 1), "ISketchSegment")
    S["DE"] = cast(sm.CreateArc(*P["S"], *P["D"], *P["E"], 1), "ISketchSegment")
    sm.AddToDB = False

    def ends(k):
        s = cast(S[k], "ISketchArc" if k in ("BC", "DE") else "ISketchLine")
        r = [cast(s.GetStartPoint2(), "ISketchPoint"), cast(s.GetEndPoint2(), "ISketchPoint")]
        return r + ([cast(s.GetCenterPoint2(), "ISketchPoint")] if k in ("BC", "DE") else [])

    def near(name):
        got = []
        for k in S:
            for q in ends(k):
                if math.dist((q.X, q.Y), P[name][:2]) < 5e-7 and q.GetID() not in [g.GetID() for g in got]:
                    got.append(q)
        return got

    def rel(kind, *objs):
        d.ClearSelection2(True)
        for i, o in enumerate(objs):
            assert o.Select4(i > 0, None), "selection failed for " + kind
        d.SketchAddConstraints(kind)
        d.ClearSelection2(True)

    def size(name, mm, at, *objs):
        d.ClearSelection2(True)
        for i, o in enumerate(objs):
            assert o.Select4(i > 0, None), "selection failed for " + name
        with dim_input_off():
            dd = d.AddDimension2(0.0, at[0] / 1e3, at[1] / 1e3)
        assert dd is not None, "no dimension " + name
        m = cast(cast(dd, "IDisplayDimension").GetDimension2(0), "IDimension")
        assert abs(m.SystemValue * 1e3 - mm) < 2e-3, name + " reads " + str(m.SystemValue * 1e3)
        m.SystemValue = mm / 1e3
        m.Name = name
        d.ClearSelection2(True)

    for name in P:
        g = near(name)
        while len(g) > 1:
            rel("sgMERGEPOINTS", g[0], g[1])
            n = near(name)
            assert len(n) < len(g), "points not merged at " + name
            g = n
    pt = {name: near(name)[0] for name in P}
    rel("sgCOLINEAR", S["FF1"], back)
    rel("sgCOINCIDENT", pt["F1"], side)
    rel("sgCOLINEAR", S["F1A"], side)
    rel("sgPERPENDICULAR", S["SF"], S["FF1"])
    rel("sgPERPENDICULAR", S["HS"], S["SF"])
    rel("sgPERPENDICULAR", S["GH"], S["HS"])
    rel("sgPARALLEL", S["AB"], S["FF1"])
    rel("sgPARALLEL", S["CD"], S["SF"])
    rel("sgPARALLEL", S["EG"], S["HS"])
    for a, b in (("AB", "BC"), ("CD", "BC"), ("CD", "DE"), ("EG", "DE")):
        rel("sgTANGENT", S[a], S[b])
    rel("sgSAMELENGTH", S["BC"], S["DE"])
    size("BarPastBlock", 0.3655, (9.5, 6.0), S["FF1"])
    size("BarThickness", 2.0, (9.0, 6.3), S["SF"])
    size("LipOverBack", 2.5, (8.0, 6.2), S["HS"])
    size("ClipWall", 1.2, (12.0, 5.0), S["BC"])
    sk = cast(sm.ActiveSketch, "ISketch")
    status = sk.GetConstrainedStatus()
    assert status == 3, "ClipSketch is not fully defined: " + str(status)
    placed = {k: [round(pt[k].X * 1e3, 4), round(pt[k].Y * 1e3, 4)] for k in P}
    sm.InsertSketch(True)
    f = cast(d.FeatureByPositionReverse(0), "IFeature")
    f.Name = "ClipSketch"
    d.ClearSelection2(True)
    assert f.Select2(False, 0)
    b = d.FeatureManager.FeatureExtrusion3(True, False, False, 0, 0, DEPTH / 1e3, 0.0, False, False, False, False, 0.0, 0.0,
                                           False, False, False, False, True, True, True, 3, START / 1e3, False)
    assert b is not None, "no boss"
    cast(b, "IFeature").Name = "BarClip"
    assert d.ForceRebuild3(False), "the rebuild failed"
    assert not whats_wrong(d), "rebuild errors after the edit"
    assert len(bodies(d)) == 1, "the clip is not joined to the block"
    after = face_list(d)
    landing = [0.0, 0.0, 1.0, 0.0, 30.375]
    assert landing in before and landing in after, "the landing face changed"
    box = [round(v * 1e3, 3) for v in cast(d, "IPartDoc").GetPartBox(True)]
    return {"status": status, "placed": placed, "volume_mm3": mass(d)["volume_mm3"], "box": box, "faces_before": before,
            "faces_after": after}
