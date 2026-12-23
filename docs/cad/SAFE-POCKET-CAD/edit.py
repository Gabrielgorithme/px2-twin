"""SAFE-POCKET-CAD: TriggerLeft's safety pocket, two R2.08 ends 0.195 mm apart -> one round R2.15 pocket.

Edits SafetyKeyholeSketch only. Sketch frame: origin = trigger pivot, part x = -sketch y, part y = sketch x.
Arc10 (radius D7, centre on Line5, D4 deg from the drawn bolt line Line4) becomes the whole pocket; the second end (Arc2, Arc8,
Line6 with D5) and the two joining arcs (Arc1, Arc9) go. Waist R0.3 (D9), slot 3.00 (D8) and every other dimension stay.
"""
import math

EDITS = ["Components/TriggerLeft.SLDPRT"]
R_NEW = 2.15            # mm, SAFE-REAL "The pocket in the CAD"
D4_NEW = 1.30           # deg past the bolt line: centre (6.308, 1.814) mm from the pivot, part frame
CENTRE = [6.308, 1.814]


def segs(sk):
    return {cast(s, "ISketchSegment").GetName(): cast(s, "ISketchSegment") for s in sk.GetSketchSegments() or []}


def ends(seg):
    a = cast(seg, "ISketchArc")
    return [cast(p, "ISketchPoint") for p in (a.GetStartPoint2(), a.GetEndPoint2())]


def rel(d, kind, *objs):
    d.ClearSelection2(True)
    for o in objs:
        assert o.Select4(True, None), kind
    d.SketchAddConstraints(kind)
    d.ClearSelection2(True)


def edit(root):
    d = open_doc(root + "/" + EDITS[0])
    activate(d)
    name = "SafetyKeyholeSketch"
    for k, v in (("D7", 2.08), ("D8", 1.5), ("D9", 0.3)):
        assert abs(dim(d, k + "@" + name)["value_mm"] - v) < 1e-6, k
    assert abs(math.degrees(d.Parameter("D4@" + name).SystemValue) - 1.6) < 1e-6
    d.ClearSelection2(True)
    assert feature(d, name).Select2(False, 0)
    d.EditSketch()
    sk = cast(cast(d.SketchManager, "ISketchManager").ActiveSketch, "ISketch")
    s = segs(sk)
    d.ClearSelection2(True)
    for n in ("Arc1", "Arc2", "Arc8", "Arc9", "Line6"):
        assert s[n].Select4(True, None), n
    d.EditDelete()
    s = segs(sk)
    pocket, w_out, w_in = s["Arc10"], s["Arc3"], s["Arc7"]
    cast(d.Parameter("D4@" + name), "IDimension").SetSystemValue3(math.radians(D4_NEW), 2, None)
    cast(d.Parameter("D7@" + name), "IDimension").SetSystemValue3(R_NEW / 1e3, 2, None)
    c = cast(cast(pocket, "ISketchArc").GetCenterPoint2(), "ISketchPoint")

    def free_end(w):            # the waist arc's end away from the slot: the one nearest the pocket's centre line
        return min(ends(w), key=lambda p: abs(math.hypot(p.X - c.X, p.Y - c.Y) - 2.1e-3))
    for w in (w_out, w_in):
        q = free_end(w)
        p = min(ends(pocket), key=lambda e: math.hypot(e.X - q.X, e.Y - q.Y))
        rel(d, "sgMERGEPOINTS", p, q)
        rel(d, "sgTANGENT", pocket, w)
    status = sk.GetConstrainedStatus()
    d.SketchManager.InsertSketch(True)
    d.ForceRebuild3(False)
    assert not whats_wrong(d), whats_wrong(d)
    # read back
    sk = cast(feature(d, name).GetSpecificFeature2(), "ISketch")
    s = segs(sk)
    out = {"status": status, "status_after": sk.GetConstrainedStatus(), "segments": {}}
    for n, g in s.items():
        if n.startswith("Arc"):
            a = cast(g, "ISketchArc")
            q = cast(a.GetCenterPoint2(), "ISketchPoint")
            out["segments"][n] = {"r": round(a.GetRadius() * 1e3, 5), "centre_part": [round(-q.Y * 1e3, 5), round(q.X * 1e3, 5)],
                                  "ends_part": [[round(-p.Y * 1e3, 5), round(p.X * 1e3, 5)] for p in ends(g)]}
    assert out["status_after"] == 3, out
    assert sorted(out["segments"]) == ["Arc10", "Arc3", "Arc4", "Arc5", "Arc6", "Arc7"], out
    k = out["segments"]["Arc10"]
    assert abs(k["r"] - R_NEW) < 1e-4 and all(abs(a - b) < 1e-3 for a, b in zip(k["centre_part"], CENTRE)), out
    assert all(abs(out["segments"][n]["r"] - v) < 1e-4 for n, v in (("Arc3", 0.3), ("Arc7", 0.3), ("Arc5", 1.5))), out
    assert abs(out["segments"]["Arc4"]["r"] - out["segments"]["Arc6"]["r"] - 3.0) < 1e-4, out
    return out
