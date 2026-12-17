"""LIMB-PATH: redraw a limb part's Sketch1 (sweep path) from data/limb_path/sketch1_fit.json.

Run inside GG-SolidWorks-MCP sw_run_script (exec of this file), with `d` the open limb part and
`POSE` = "Load" or "Preload". Lines and tangent arcs only, every point merged, tangent relations,
design-intent dimensions (start offset from the root line, first-line angle, line lengths, arc radii
and arc lengths). Nothing is saved here.
"""
import json
import math

FIT = r"C:\PX2work\wt2\w2\data\limb_path\sketch1_fit.json"


def chain_geometry(pose):
    """Segments in Sketch1 mm, rebuilt end to end from start, angle, R and length (exact tangency).
    The whole chain is shifted in y so the start point sits on y = 0 (the Right Plane), which lets
    Sketch3's profile centre sit exactly on the path start (shift <= 0.005 mm, logged)."""
    fit = json.load(open(FIT, encoding="utf8"))["fits"][pose]
    segs = fit["segments"]
    x, y = segs[0]["start"]
    dy = -y
    y = 0.0
    th = math.radians(segs[0]["angle_start_deg"])
    out = []
    worst = 0.0
    for s in segs:
        sx, sy = s["start"]
        worst = max(worst, math.hypot(sx - x, sy + dy - y))
        if s["type"] == "line":
            L = s["len_mm"]
            ex, ey = x + L * math.cos(th), y + L * math.sin(th)
            out.append(dict(type="line", p0=(x, y), p1=(ex, ey), len=L))
            x, y = ex, ey
        else:
            R = s["R_mm"]
            phi = s["len_mm"] / R  # ccw (toward -x) for every arc of both fits
            assert s["turn"].startswith("ccw")
            cx, cy = x - R * math.sin(th), y + R * math.cos(th)
            th2 = th + phi
            ex, ey = cx + R * math.sin(th2), cy - R * math.cos(th2)
            out.append(dict(type="arc", p0=(x, y), p1=(ex, ey), c=(cx, cy), R=R, len=s["len_mm"]))
            x, y, th = ex, ey, th2
    return out, dict(dy_shift_mm=dy, worst_rebuild_mm=worst, end=(x, y), end_angle_deg=math.degrees(th),
                     start_angle_deg=segs[0]["angle_start_deg"])


def _pt(p):
    return p[0] / 1000.0, p[1] / 1000.0


def draw(d, pose, log):
    """Edit Sketch1: delete every non-construction segment, draw the chain, relate and dimension it."""
    doc = d
    ext = cast(doc.Extension, "IModelDocExtension")
    sm = cast(doc.SketchManager, "ISketchManager")
    geo, info = chain_geometry(pose)
    log["chain"] = info
    f = feature(doc, "Sketch1")
    doc.ClearSelection2(True)
    f.Select2(False, 0)
    doc.EditSketch()
    sk = cast(sm.ActiveSketch, "ISketch")
    # delete the drawn path (keep construction Line1 and its 300 mm dimension)
    doc.ClearSelection2(True)
    n_del = 0
    line1 = None
    for s in sk.GetSketchSegments():
        s = cast(s, "ISketchSegment")
        if s.ConstructionGeometry:
            line1 = s
            continue
        s.Select4(True, None)
        n_del += 1
    doc.EditDelete()
    doc.ClearSelection2(True)
    log["deleted"] = n_del
    # draw
    sm.AddToDB = True
    ents = []
    for g in geo:
        x0, y0 = _pt(g["p0"])
        x1, y1 = _pt(g["p1"])
        if g["type"] == "line":
            e = sm.CreateLine(x0, y0, 0.0, x1, y1, 0.0)
        else:
            cx, cy = _pt(g["c"])
            e = sm.CreateArc(cx, cy, 0.0, x0, y0, 0.0, x1, y1, 0.0, 1)
        ents.append(cast(e, "ISketchSegment"))
    sm.AddToDB = False
    log["drawn"] = sum(1 for e in ents if e is not None)

    def ends(e, g):
        if g["type"] == "line":
            l = cast(e, "ISketchLine")
            return cast(l.GetStartPoint2(), "ISketchPoint"), cast(l.GetEndPoint2(), "ISketchPoint")
        a = cast(e, "ISketchArc")
        return cast(a.GetStartPoint2(), "ISketchPoint"), cast(a.GetEndPoint2(), "ISketchPoint")

    pts = [ends(e, g) for e, g in zip(ents, geo)]
    rel_fail = []
    for i in range(len(ents) - 1):
        doc.ClearSelection2(True)
        pts[i][1].Select4(False, None)
        pts[i + 1][0].Select4(True, None)
        doc.SketchAddConstraints("sgMERGEPOINTS")
        pts = [ends(e, g) for e, g in zip(ents, geo)]
        doc.ClearSelection2(True)
        ents[i].Select4(False, None)
        ents[i + 1].Select4(True, None)
        doc.SketchAddConstraints("sgTANGENT")
    doc.ClearSelection2(True)
    # start point on the sketch x axis (Right Plane): horizontal with the origin
    ext.SelectByID2("Point1@Origin", "EXTSKETCHPOINT", 0, 0, 0, False, 0, None, 0)
    pts[0][0].Select4(True, None)
    doc.SketchAddConstraints("sgHORIZONTALPOINTS2D")
    doc.ClearSelection2(True)
    dims = []

    def add(kind, sel, pos, val, why):
        doc.ClearSelection2(True)
        ok = True
        for k, o in enumerate(sel):
            if o == "origin":
                ok &= ext.SelectByID2("Point1@Origin", "EXTSKETCHPOINT", 0, 0, 0, True, 0, None, 0)
            else:
                ok &= o.Select4(True, None)
        # Sketch1 lies on the Front Plane with sketch x = model y, sketch y = -model x
        x, y = -pos[1] / 1000.0, pos[0] / 1000.0
        dd = None
        try:
            if kind == "H":
                dd = doc.AddHorizontalDimension2(x, y, 0.0)
            else:
                dd = doc.AddDimension2(x, y, 0.0)
        except Exception as ex:  # noqa: BLE001
            dims.append((why, "EXC %s" % ex))
            return None
        doc.ClearSelection2(True)
        if dd is None:
            dims.append((why, "fail"))
            return None
        dm = cast(cast(dd, "IDisplayDimension").GetDimension2(0), "IDimension")
        is_ang = cast(dd, "IDisplayDimension").Type2 == 3
        dims.append((why, dm.FullName, round(dm.SystemValue * (180 / math.pi if is_ang else 1000), 6),
                     "driven" if dm.DrivenState == 1 else "driving", val))
        return dm

    g0 = geo[0]
    add("H", ["origin", pts[0][0]], (g0["p0"][0] / 2, -6.0), abs(g0["p0"][0]), "root tilt offset of the butt")
    add("A", [line1, ents[0]], (0.1, 40.0), 90 - info["start_angle_deg"], "first line angle to the root line")
    arc_len_mode = []
    for i, (e, g) in enumerate(zip(ents, geo)):
        mx = (g["p0"][0] + g["p1"][0]) / 2
        my = (g["p0"][1] + g["p1"][1]) / 2
        if g["type"] == "line":
            add("A", [e], (mx + 5, my), g["len"], "line %d length" % i)
        else:
            add("A", [e], (mx + 8, my + 2), g["R"], "arc %d radius" % i)
            # arc length: both end points and the arc, as in the UI
            add("A", [pts[i][0], pts[i][1], e], (mx + 14, my - 2), g["len"], "arc %d arc length" % i)
    log["dims"] = dims
    log["status"] = sk.GetConstrainedStatus()
    return ents, geo
