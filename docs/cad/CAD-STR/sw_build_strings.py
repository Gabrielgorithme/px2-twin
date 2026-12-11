# CAD-STR builder: one external SolidWorks part per string and cable, from string_geometry.json (no references).
#
# Runs inside GG-SolidWorks-MCP's sw_run_script (names swApp, cast, C, VARIANT, pythoncom, quiet, sketch_define,
# sketch_audit, part_check, save_verified come from that namespace). Usage, one part per call:
#
#     CAD_STR_DIR = r"C:\PX2work\<checkout>\docs\cad\CAD-STR"
#     exec(open(CAD_STR_DIR + r"\sw_build_strings.py", encoding="utf-8").read(), globals())
#     print(build_string_part("LoadPrimaryString_ext"))            # new part, saved under OUT_DIR
#     print(rebuild_string_part("LoadPrimaryString_ext"))          # existing part: redraw its path sketches in place
#
# Since CAD-GAB3 (12-11) a cable's straight span is a 3D sketch (Path_SpanFree, see _draw_3d).
# Each part: one offset plane per cord plane (parallel to the Front plane = PX2's XY = frame B xy), one 2D sketch per
# path (true lines and arcs, coincident and tangent at every joint, fully defined by sketch_define), one sweep per
# path with SolidWorks' circular profile (cord diameter CORD_D), bodies not merged (eyes overlap the span at the
# throat as a splice does). Part origin = PX2 origin in the configuration the part is used in.
import json as _json
import math as _math
import os as _os

CORD_D = 3.0  # mm, cord diameter (CAD-A3's sweeps, 3.0 x 1.5 groove)
# set CAD_STR_DIR before exec() when the repository is checked out elsewhere
HERE_STR = globals().get("CAD_STR_DIR", r"C:\PX2work\wt2\w3\docs\cad\CAD-STR")
GEOM_JSON = _os.path.join(HERE_STR, "string_geometry.json")
OUT_DIR = r"C:\Users\gabri\OneDrive\PX2\Components\Strings"


def _load(name):
    with open(GEOM_JSON, encoding="utf-8") as f:
        return _json.load(f)["parts"][name]


def _front_plane(d):
    """The default plane whose normal is +Z (Front Plane in an English template), found by geometry, not by name."""
    f = cast(d.FirstFeature(), "IFeature")
    while f is not None:
        if f.GetTypeName2() == "RefPlane":
            rp = cast(f.GetSpecificFeature2(), "IRefPlane")
            t = cast(rp.Transform, "IMathTransform").ArrayData
            # rotation rows: the plane's z axis is the third row
            if abs(abs(t[8]) - 1) < 1e-9 and abs(t[11]) < 1e-12:
                return f
        f = cast(f.GetNextFeature(), "IFeature") if f.GetNextFeature() is not None else None
    raise RuntimeError("no Z-normal default plane")


def _plane_at(d, z_mm, name):
    ff = cast(d.FirstFeature(), "IFeature")
    while ff is not None:
        if ff.Name == name:
            return ff
        nx = ff.GetNextFeature()
        ff = cast(nx, "IFeature") if nx is not None else None
    d.ClearSelection2(True)
    fp = _front_plane(d)
    fp.Select2(False, 0)
    fm = d.FeatureManager
    def ins(flags):
        rp = fm.InsertRefPlane(flags, z_mm * 1e-3, 0, 0, 0, 0)
        assert rp is not None, "plane refused"
        t = cast(cast(rp, "IRefPlane").Transform, "IMathTransform").ArrayData
        return cast(d.FeatureByPositionReverse(0), "IFeature"), t
    pf, t = ins(8)  # swRefPlaneReferenceConstraint_Distance
    if abs(t[11] - z_mm * 1e-3) > 1e-9:  # offset went the other way: flip in place
        raise RuntimeError("plane offset sign: z %.7f wanted %.7f" % (t[11], z_mm * 1e-3))
    pf.Name = name
    return pf


def _draw_into(d, z, segs):
    """Draw segs (model mm, x y) into the sketch being edited, whose plane is at model z (m)."""
    skm = d.SketchManager
    sk = cast(skm.ActiveSketch, "ISketch")
    mu = cast(swApp.GetMathUtility(), "IMathUtility")
    xf = cast(sk.ModelToSketchTransform, "IMathTransform")

    def to_sk(p):
        mp = cast(mu.CreatePoint(VARIANT(pythoncom.VT_ARRAY | pythoncom.VT_R8, [p[0] * 1e-3, p[1] * 1e-3, z])), "IMathPoint")
        q = cast(mp.MultiplyTransform(xf), "IMathPoint").ArrayData
        assert abs(q[2]) < 1e-9, ("point off the sketch plane", p, q[2])
        return q[0], q[1]

    # handedness of the sketch frame relative to model xy (a mirrored frame reverses arc senses)
    o, ex, ey = to_sk((0, 0)), to_sk((1, 0)), to_sk((0, 1))
    hand = (ex[0] - o[0]) * (ey[1] - o[1]) - (ex[1] - o[1]) * (ey[0] - o[0])
    skm.AddToDB = True
    skm.DisplayWhenAdded = False
    try:
        for s in segs:
            a = to_sk(s["p0"]); b = to_sk(s["p1"])
            if s["k"] == "L":
                e = skm.CreateLine(a[0], a[1], 0, b[0], b[1], 0)
            else:
                c = to_sk(s["c"])
                sense = (1 if s["ccw"] else -1) * (1 if hand > 0 else -1)
                e = skm.CreateArc(c[0], c[1], 0, a[0], a[1], 0, b[0], b[1], 0, sense)
            # SolidWorks returns an empty arc (length -1) when the ends are not on the radius
            assert e is not None and cast(e, "ISketchSegment").GetLength() > 0, ("segment refused", s)
    finally:
        skm.AddToDB = False
        skm.DisplayWhenAdded = True


def _plane_z(plane):
    return cast(cast(plane.GetSpecificFeature2(), "IRefPlane").Transform, "IMathTransform").ArrayData[11]


def _draw_sketch(d, plane, name, segs):
    """New 2D sketch on `plane`; segs in model mm (x, y). Returns the sketch feature."""
    d.ClearSelection2(True)
    plane.Select2(False, 0)
    d.SketchManager.InsertSketch(True)
    _draw_into(d, _plane_z(plane), segs)
    d.SketchManager.InsertSketch(True)
    f = cast(d.FeatureByPositionReverse(0), "IFeature")
    f.Name = name
    return f


def _sweep(d, path_feat, name, dia_mm=None):
    fm = d.FeatureManager
    d.ClearSelection2(True)
    path_feat.Select2(False, 4)  # the path goes in by selection mark 4 (data.Path is refused on this install)
    data = cast(fm.CreateDefinition(17), "ISweepFeatureData")  # swFmSweep
    data.CircularProfile = True
    data.CircularProfileDiameter = (CORD_D if dia_mm is None else dia_mm) * 1e-3
    data.Merge = False
    f = fm.CreateFeature(data)
    if f is None:
        raise RuntimeError("sweep refused on " + path_feat.Name)
    f = cast(f, "IFeature"); f.Name = name
    return f


def _new_part():
    tpl = swApp.GetUserPreferenceStringValue(C.swDefaultTemplatePart)
    d = cast(swApp.NewDocument(tpl, 0, 0, 0), "IModelDoc2")
    return d


def build_string_part(name, save=True, define=True):
    spec = _load(name)
    d = _new_part()
    rep = {"part": name, "sketches": {}}
    with quiet():
        planes = {}
        for sk in _planar(spec):
            z = round(sk["z"], 4)
            pname = "Plane_z%.4f" % z
            if pname not in planes:
                planes[pname] = _plane_at(d, z, pname)
            f = _draw_sketch(d, planes[pname], sk["name"], sk["segs"])
            rep["sketches"][sk["name"]] = {"segs": len(sk["segs"]), "len_mm": sk["len"]}
        if define:
            rep["define"] = _define(d)
        for sk in _planar(spec):
            pf = _feat(d, sk["name"])
            _sweep(d, pf, "Cord_" + sk["name"].replace("Path_", ""), sk.get("d"))
        _do_3d(d, spec, rep)
        d.ForceRebuild3(False)
    rep["check"] = measure(d, spec)
    if save:
        if not _os.path.isdir(OUT_DIR):
            _os.makedirs(OUT_DIR)
        path = _os.path.join(OUT_DIR, name + ".SLDPRT")
        assert not _os.path.exists(path), "exists: use rebuild_string_part " + path
        ok = d.Extension.SaveAs3(path, 0, 1, None, None, 0, 0)  # current version, silent
        rep["saved"] = (path, ok)
    return rep


def _feat(d, name):
    ff = cast(d.FirstFeature(), "IFeature")
    while ff is not None:
        if ff.Name == name:
            return ff
        nx = ff.GetNextFeature()
        ff = cast(nx, "IFeature") if nx is not None else None
    return None


def _define(d):
    r = sketch_define(d, include_unused=True)
    return {"ok": r.get("ok") if isinstance(r, dict) else r, "audit": sketch_audit(d, all_sketches=True)}


def measure(d, spec):
    """Read back: length of every path sketch (sum of its segment lengths, mm) against the JSON, rebuild errors,
    bodies and volume."""
    out = {}
    for sk in spec["sketches"]:
        f = _feat(d, sk["name"])
        s = cast(f.GetSpecificFeature2(), "ISketch")
        tot = 0.0; n = 0
        for e in (s.GetSketchSegments() or []):
            e = cast(e, "ISketchSegment")
            if e.ConstructionGeometry:
                continue
            tot += e.GetLength() * 1e3; n += 1
        out[sk["name"]] = {"n": n, "len_mm": round(tot, 4), "diff_mm": round(tot - sk["len"], 5)}
    pc = part_check(d, rebuild=False)
    out["part_check"] = {k: pc.get(k) for k in ("clean", "volume_mm3", "bodies", "under_defined", "errors")
                         if isinstance(pc, dict)}
    return out


def rebuild_string_part(name, path=None, save=True):
    """Regenerate an existing string part in place after string_geometry.json changed: move each cord plane to its
    new z, clear each path sketch and redraw it, define it, rebuild. The sweeps and the PX2 component (fixed at
    the origin) are kept, so PX2 needs no new insertion or mate. Returns the same report as build_string_part."""
    spec = _load(name)
    path = path or _os.path.join(OUT_DIR, name + ".SLDPRT")
    d = open_doc(path)
    d = activate(d)
    rep = {"part": name, "path": path, "sketches": {}}
    with quiet():
        # planes: one per distinct z, in the order the sketches use them
        zs = []
        for sk in _planar(spec):
            z = round(sk["z"], 4)
            if z not in zs:
                zs.append(z)
        planes = [f for f in _features(d) if f.GetTypeName2() == "RefPlane" and f.Name.startswith("Plane_z")]
        assert len(planes) == len(zs), ("plane count changed: rebuild the part from scratch", [p.Name for p in planes], zs)
        pmap = {}
        for pf, z in zip(sorted(planes, key=lambda f: f.Name), sorted(zs)):
            if abs(_plane_z(pf) - z * 1e-3) > 1e-10:
                data = cast(pf.GetDefinition(), "IRefPlaneFeatureData")
                data.AccessSelections(d, None)
                data.Distance = z * 1e-3
                assert pf.ModifyDefinition(data, d, None), ("plane edit refused", pf.Name)
            pf.Name = "Plane_z%.4f" % z
            pmap[z] = pf
        for sk in _planar(spec):
            f = _feat(d, sk["name"])
            assert f is not None, ("missing sketch", sk["name"])
            d.ClearSelection2(True)
            f.Select2(False, 0)
            d.EditSketch()
            s = cast(d.SketchManager.ActiveSketch, "ISketch")
            d.ClearSelection2(True)
            for e in (s.GetSketchSegments() or []):
                cast(e, "ISketchSegment").Select4(True, None)
            d.EditDelete()
            for pt in (s.GetSketchPoints2() or []):  # stray points (arc centres are removed with their arcs)
                cast(pt, "ISketchPoint").Select4(True, None)
            d.EditDelete()
            _draw_into(d, _plane_z(pmap[round(sk["z"], 4)]), sk["segs"])
            d.SketchManager.InsertSketch(True)
            rep["sketches"][sk["name"]] = {"segs": len(sk["segs"]), "len_mm": sk["len"]}
        rep["define"] = _define(d)
        _do_3d(d, spec, rep)
        d.ForceRebuild3(False)
    rep["check"] = measure(d, spec)
    if save:
        rep["saved"] = save_verified(d)
    return rep


def _sweep_diameter(d, f, dia_mm):
    """Set an existing circular-profile sweep's diameter (mm); returns (before_mm, after_mm)."""
    data = cast(f.GetDefinition(), "ISweepFeatureData")
    data.AccessSelections(d, None)
    before = data.CircularProfileDiameter * 1e3
    if abs(before - dia_mm) > 1e-9:
        data.CircularProfileDiameter = dia_mm * 1e-3
        assert f.ModifyDefinition(data, d, None), ("sweep edit refused", f.Name)
    else:
        data.ReleaseSelectionAccess()
    after = cast(f.GetDefinition(), "ISweepFeatureData").CircularProfileDiameter * 1e3
    return round(before, 4), round(after, 4)


def resize_string_part(name, path=None, save=True):
    """STR-MODEL: regenerate an existing string part in place on the sized cords (string_geometry.json with a
    diameter "d" per sketch). Existing path sketches are cleared and redrawn (as rebuild_string_part); a sketch the
    part does not have yet (the primary's zones Path_EndMinus / BareMinus / BarePlus / EndPlus) is drawn on its
    cord plane and gets its own sweep Cord_<zone>; every sweep then takes its zone's diameter. Planes, existing
    sketches, sweeps and the A. Strings component are kept, so no assembly edit is needed for the geometry."""
    spec = _load(name)
    path = path or _os.path.join(OUT_DIR, name + ".SLDPRT")
    d = open_doc(path)
    d = activate(d)
    rep = {"part": name, "path": path, "sketches": {}, "sweeps": {}}
    with quiet():
        zs = []
        for sk in _planar(spec):
            z = round(sk["z"], 4)
            if z not in zs:
                zs.append(z)
        planes = [f for f in _features(d) if f.GetTypeName2() == "RefPlane" and f.Name.startswith("Plane_z")]
        assert len(planes) == len(zs), ("plane count changed", [p.Name for p in planes], zs)
        pmap = {}
        for pf, z in zip(sorted(planes, key=lambda f: _plane_z(f)), sorted(zs)):
            if abs(_plane_z(pf) - z * 1e-3) > 1e-10:
                data = cast(pf.GetDefinition(), "IRefPlaneFeatureData")
                data.AccessSelections(d, None)
                data.Distance = z * 1e-3
                assert pf.ModifyDefinition(data, d, None), ("plane edit refused", pf.Name)
            pf.Name = "Plane_z%.4f" % z
            pmap[z] = pf
        new = []
        for sk in _planar(spec):
            f = _feat(d, sk["name"])
            if f is None:
                _draw_sketch(d, pmap[round(sk["z"], 4)], sk["name"], sk["segs"])
                new.append(sk["name"])
                rep["sketches"][sk["name"]] = {"segs": len(sk["segs"]), "len_mm": sk["len"], "new": True}
                continue
            d.ClearSelection2(True)
            f.Select2(False, 0)
            d.EditSketch()
            s = cast(d.SketchManager.ActiveSketch, "ISketch")
            d.ClearSelection2(True)
            for e in (s.GetSketchSegments() or []):
                cast(e, "ISketchSegment").Select4(True, None)
            d.EditDelete()
            for pt in (s.GetSketchPoints2() or []):
                cast(pt, "ISketchPoint").Select4(True, None)
            d.EditDelete()
            _draw_into(d, _plane_z(pmap[round(sk["z"], 4)]), sk["segs"])
            d.SketchManager.InsertSketch(True)
            rep["sketches"][sk["name"]] = {"segs": len(sk["segs"]), "len_mm": sk["len"]}
        rep["define"] = _define(d)
        for sk in _planar(spec):
            cname = "Cord_" + sk["name"].replace("Path_", "")
            cf = _feat(d, cname)
            if cf is None:
                _sweep(d, _feat(d, sk["name"]), cname, sk["d"])
                rep["sweeps"][cname] = {"new": True, "d_mm": sk["d"]}
            else:
                rep["sweeps"][cname] = {"d_mm": _sweep_diameter(d, cf, sk["d"])}
        _do_3d(d, spec, rep)
        d.ForceRebuild3(False)
    rep["check"] = measure(d, spec)
    if save:
        rep["saved"] = save_verified(d)
    return rep


# ---- 3D path sketches (CAD-GAB3, 12-11): the cable's straight span from the knob eye's throat (z_knob) to the R11
# tangent point (z_cable). One 3D sketch, one line, its two ends coincident with the first points of the sketches
# named in "joins" (fully defined by those two relations, no coordinates). Drawn after every 2D sketch.
def _sketch_point_near(f, xyz_mm, tol_mm=1e-3):
    """The sketch point of 2D sketch feature f that lies at model xyz (mm)."""
    s = cast(f.GetSpecificFeature2(), "ISketch")
    inv = cast(cast(s.ModelToSketchTransform, "IMathTransform").Inverse(), "IMathTransform").ArrayData
    best = None
    for pt in (s.GetSketchPoints2() or []):
        pt = cast(pt, "ISketchPoint")
        x, y, z = pt.X, pt.Y, pt.Z
        m = [x * inv[0] + y * inv[3] + z * inv[6] + inv[9], x * inv[1] + y * inv[4] + z * inv[7] + inv[10],
             x * inv[2] + y * inv[5] + z * inv[8] + inv[11]]
        dd = _math.dist([v * 1e3 for v in m], xyz_mm)
        if best is None or dd < best[0]:
            best = (dd, pt)
    assert best is not None and best[0] < tol_mm, ("no sketch point at", f.Name, xyz_mm, best and best[0])
    return best[1]


def _draw_3d(d, sk):
    """Create (or clear and redraw) the 3D sketch sk["name"]; returns (feature, constrained status)."""
    skm = d.SketchManager
    f = _feat(d, sk["name"])
    d.ClearSelection2(True)
    if f is None:
        skm.Insert3DSketch(True)
    else:
        f.Select2(False, 0)
        d.EditSketch()
        s = cast(skm.ActiveSketch, "ISketch")
        d.ClearSelection2(True)
        for e in (s.GetSketchSegments() or []):
            cast(e, "ISketchSegment").Select4(True, None)
        d.EditDelete()
    skm.AddToDB = True
    skm.DisplayWhenAdded = False
    try:
        g = sk["segs"][0]
        assert len(sk["segs"]) == 1 and g["k"] == "L3", "3D sketches hold one line"
        a, b = [v * 1e-3 for v in g["p0"]], [v * 1e-3 for v in g["p1"]]
        ln = skm.CreateLine(a[0], a[1], a[2], b[0], b[1], b[2])
        assert ln is not None, ("3D line refused", sk["name"])
    finally:
        skm.AddToDB = False
        skm.DisplayWhenAdded = True
    ln = cast(ln, "ISketchLine")
    ends = (cast(ln.GetStartPoint2(), "ISketchPoint"), cast(ln.GetEndPoint2(), "ISketchPoint"))
    for (other, _end), mine, q in zip(sk["joins"], ends, (g["p0"], g["p1"])):
        d.ClearSelection2(True)
        mine.Select4(False, None)
        _sketch_point_near(_feat(d, other), q).Select4(True, None)
        d.SketchAddConstraints("sgCOINCIDENT")
    d.ClearSelection2(True)
    s = cast(skm.ActiveSketch, "ISketch")
    status = s.GetConstrainedStatus()
    skm.Insert3DSketch(True)
    f = _feat(d, sk["name"]) or cast(d.FeatureByPositionReverse(0), "IFeature")
    if f.Name != sk["name"]:
        f.Name = sk["name"]
    return f, status


def _planar(spec):
    return [sk for sk in spec["sketches"] if not sk.get("sketch3d")]


def _do_3d(d, spec, rep):
    """Draw every 3D sketch of spec and give it its sweep (created if missing, diameter set otherwise)."""
    for sk in spec["sketches"]:
        if not sk.get("sketch3d"):
            continue
        f, st = _draw_3d(d, sk)
        cname = "Cord_" + sk["name"].replace("Path_", "")
        cf = _feat(d, cname)
        if cf is None:
            _sweep(d, f, cname, sk.get("d"))
            sw = {"new": True, "d_mm": sk.get("d")}
        else:
            sw = {"d_mm": _sweep_diameter(d, cf, sk["d"])}
        rep["sketches"][sk["name"]] = {"segs": 1, "len_mm": sk["len"], "constrained": st, "sweep": sw}


def _features(d):
    out = []
    ff = cast(d.FirstFeature(), "IFeature")
    while ff is not None:
        out.append(ff)
        nx = ff.GetNextFeature()
        ff = cast(nx, "IFeature") if nx is not None else None
    return out
