"""SolidWorks reads for CAD-12 (run inside the MCP sw_run_script, not standalone).

Usage inside sw_run_script:
    exec(open(r'C:\\PX2work\\wt\\CAD\\data\\cad_exports\\tools\\sw_reads_cad12.py').read())
    part_dump(r'<path>.SLDPRT', 'NutV2', sections=[...])

Every document is opened alone and read-only (OpenDoc6 options 3 = Silent|ReadOnly),
nothing is rebuilt, and it is closed with CloseDoc without saving. The file mtime is
recorded before and after. Output: one JSON per part in OUT (part frame, mm, rad->deg
where named). Mapping to frame B is done offline by build_cad12.py with the CAD-01
Load transforms.

What is read:
- configurations (names), features (name, type, suppressed, error), every display
  dimension (FullName, value mm or deg, driven state), every sketch's lines, arcs,
  points and ellipses in model coordinates of the part (sketch transform applied here).
- every face of every solid body: surface type and parameters, area, the face's own
  sense (FaceInSurfaceSense) so that the outward normal of a plane is
  PlaneParams normal * (+1 if sense else -1) [WRONG: checked against the CAD-01 meshes
  in build_cad12.py, the outward normal is -n_raw if sense else +n_raw; the raw field
  n_out written by this reader is not used], and the loops as coedges in loop order:
  edge type (line, circle, ellipse, other), start and end points in loop order,
  circle centre/axis/radius, and curve tessellation points (chord 1e-4 mm) for every
  non-line edge. Feature that owns each face (IFace2.GetFeature).
- sections: for each requested plane (point, normal, in part mm), a box body 0.001 mm
  thick lying on the + side of the plane is intersected with a copy of the body
  (IBody2.Operations2 SWBODYINTERSECT 15901); the faces of the result lying on the
  plane are the exact section, read with the same loop reader. The model is not changed.
"""
import math, time, os, json

OUT = r'C:\PX2work\run\CAD.scratch\cad12'
os.makedirs(OUT, exist_ok=True)


def _mm(v):
    return [round(x * 1000.0, 7) for x in v]


def _edge(ed, sense):
    e = cast(ed, "IEdge")
    cv = cast(e.GetCurve(), "ICurve")
    cp = list(e.GetCurveParams2())
    p0, p1 = _mm(cp[0:3]), _mm(cp[3:6])
    d = {}
    if cv.IsLine():
        d['type'] = 'line'
    elif cv.IsCircle():
        c = list(cv.CircleParams)
        d['type'] = 'circle'; d['c'] = _mm(c[0:3]); d['ax'] = list(c[3:6]); d['r'] = c[6] * 1000.0
    elif cv.IsEllipse():
        c = list(cv.GetEllipseParams())
        d['type'] = 'ellipse'; d['c'] = _mm(c[0:3]); d['R'] = c[3] * 1000.0; d['ax_major'] = list(c[4:7])
        d['r'] = c[7] * 1000.0; d['ax_minor'] = list(c[8:11])
    else:
        d['type'] = 'other'
        try:
            d['bcurve'] = bool(cv.IsBcurve())
        except Exception:
            pass
    if d['type'] != 'line':
        try:
            pts = list(cv.GetTessPts(1e-7, 1e-5, VARIANT(pythoncom.VT_ARRAY | pythoncom.VT_R8, cp[0:3]),
                                     VARIANT(pythoncom.VT_ARRAY | pythoncom.VT_R8, cp[3:6])))
            d['tess'] = [_mm(pts[i:i + 3]) for i in range(0, len(pts), 3)]
        except Exception as ex:
            d['tess_err'] = str(ex)
    # loop order: coedge sense False reverses the edge
    if sense:
        d['p0'], d['p1'] = p0, p1
    else:
        d['p0'], d['p1'] = p1, p0
        if 'tess' in d:
            d['tess'] = d['tess'][::-1]
    d['coedge_sense'] = bool(sense)
    d['len'] = None
    try:
        d['len'] = cv.GetLength3(cp[6], cp[7]) * 1000.0
    except Exception:
        pass
    return d


def _face(fc, with_loops=True):
    fc = cast(fc, "IFace2")
    s = cast(fc.GetSurface(), "ISurface")
    sense = bool(fc.FaceInSurfaceSense())
    d = {'area': fc.GetArea() * 1e6, 'box': _mm(fc.GetBox()), 'sense': sense}
    try:
        ft = fc.GetFeature()
        d['feature'] = cast(ft, "IFeature").Name if ft else None
    except Exception:
        d['feature'] = None
    if s.IsPlane():
        pp = list(s.PlaneParams); d['type'] = 'plane'
        d['n_raw'] = pp[0:3]; d['p'] = _mm(pp[3:6])
        d['n_out'] = [x * (1 if sense else -1) for x in pp[0:3]]
    elif s.IsCylinder():
        cp = list(s.CylinderParams); d['type'] = 'cyl'; d['o'] = _mm(cp[0:3]); d['ax'] = cp[3:6]; d['r'] = cp[6] * 1000
    elif s.IsCone():
        cp = list(s.ConeParams); d['type'] = 'cone'; d['o'] = _mm(cp[0:3]); d['ax'] = cp[3:6]; d['r'] = cp[6] * 1000; d['half_angle_deg'] = math.degrees(cp[7])
    elif s.IsTorus():
        cp = list(s.TorusParams); d['type'] = 'torus'; d['o'] = _mm(cp[0:3]); d['ax'] = cp[3:6]; d['R'] = cp[6] * 1000; d['r'] = cp[7] * 1000
    elif s.IsSphere():
        cp = list(s.SphereParams); d['type'] = 'sphere'; d['o'] = _mm(cp[0:3]); d['r'] = cp[3] * 1000
    else:
        d['type'] = 'other%d' % s.Identity()
    if with_loops:
        loops = []
        for lp in (fc.GetLoops() or []):
            lp = cast(lp, "ILoop2")
            segs = []
            for ce in (lp.GetCoEdges() or []):
                ce = cast(ce, "ICoEdge")
                segs.append(_edge(ce.GetEdge(), bool(ce.GetSense())))
            loops.append({'outer': bool(lp.IsOuter()), 'edges': segs})
        d['loops'] = loops
    return d


def _sections(body, planes, t_mm=0.001, size_mm=200.0):
    """planes: list of dicts {name, p:[mm], n:[unit]} in part frame."""
    mdl = cast(swApp.GetModeler(), "IModeler")
    res = []
    for pl in planes:
        p = [v / 1000.0 for v in pl['p']]; n = pl['n']
        t = t_mm / 1000.0
        c = [p[i] + n[i] * t / 2 for i in range(3)]
        # box: centre, axis (n), reference x, width, length, height (CreateBodyFromBox3)
        ref = [1, 0, 0] if abs(n[0]) < 0.9 else [0, 1, 0]
        L = size_mm / 1000.0
        box = mdl.CreateBodyFromBox3(VARIANT(pythoncom.VT_ARRAY | pythoncom.VT_R8,
                                             [c[0] - n[0] * t / 2, c[1] - n[1] * t / 2, c[2] - n[2] * t / 2,
                                              n[0], n[1], n[2], L, L, t]))
        out = {'name': pl['name'], 'p': pl['p'], 'n': n, 'faces': []}
        if box is None:
            out['err'] = 'box None'; res.append(out); continue
        box = cast(box, "IBody2")
        cp = cast(body.Copy(), "IBody2")
        r = cp.Operations2(15901, box)
        bodies = r[0] if isinstance(r, tuple) else r
        out['op_err'] = r[1] if isinstance(r, tuple) else None
        for b in (bodies or []):
            b = cast(b, "IBody2")
            for fc in (b.GetFaces() or []):
                f2 = cast(fc, "IFace2"); s = cast(f2.GetSurface(), "ISurface")
                if not s.IsPlane():
                    continue
                pp = list(s.PlaneParams)
                nn = pp[0:3]
                if abs(abs(sum(nn[i] * n[i] for i in range(3))) - 1) > 1e-9:
                    continue
                dist = sum((pp[3 + i] - p[i]) * n[i] for i in range(3))
                if abs(dist) > 1e-9:
                    continue
                out['faces'].append(_face(f2))
        res.append(out)
    return res


def part_dump(path, tag, sections=(), with_sketch=True, tlimit=110.0):
    t0 = time.time()
    mt0 = os.path.getmtime(path)
    doc, err, warn = swApp.OpenDoc6(path, 1, 3, "", 0, 0)
    doc = cast(doc, "IModelDoc2")
    out = {'path': path, 'tag': tag, 'open_err': err, 'open_warn': warn, 'read_only': bool(doc.IsOpenedReadOnly()),
           'active_cfg': cast(doc.GetActiveConfiguration(), "IConfiguration").Name,
           'configurations': list(doc.GetConfigurationNames() or []),
           'features': [], 'dims': {}, 'sketches': {}, 'bodies': [], 'sections': [], 'incomplete': []}
    f = cast(doc.FirstFeature(), "IFeature")
    while f:
        fd = {'name': f.Name, 'type': f.GetTypeName2()}
        try:
            fd['suppressed'] = bool(f.IsSuppressed())
        except Exception:
            pass
        try:
            ec = f.GetErrorCode2(); fd['err'] = ec[0] if isinstance(ec, tuple) else ec
        except Exception:
            pass
        out['features'].append(fd)
        dd = f.GetFirstDisplayDimension()
        while dd:
            dd = cast(dd, "IDisplayDimension"); dm = cast(dd.GetDimension2(0), "IDimension")
            try:
                out['dims'][dm.FullName] = {'v_si': dm.SystemValue, 'feat': f.Name, 'driven': dm.DrivenState}
            except Exception as e:
                out['dims'][str(dm.FullName)] = {'err': str(e)}
            dd = f.GetNextDisplayDimension(dd)
        if with_sketch and f.GetTypeName2() in ('ProfileFeature', '3DProfileFeature'):
            sk = cast(f.GetSpecificFeature2(), "ISketch")
            xa = list(cast(sk.ModelToSketchTransform.Inverse(), "IMathTransform").ArrayData)
            R = xa[0:9]; T = xa[9:12]; sc = xa[12]

            def tm(pt):
                x, y, z = pt
                return [round(1000 * (sc * (x * R[0] + y * R[3] + z * R[6]) + T[0]), 7),
                        round(1000 * (sc * (x * R[1] + y * R[4] + z * R[7]) + T[1]), 7),
                        round(1000 * (sc * (x * R[2] + y * R[5] + z * R[8]) + T[2]), 7)]
            segs = []
            for s in (sk.GetSketchSegments() or []):
                s = cast(s, "ISketchSegment"); st = s.GetType()
                sd = {'name': s.GetName(), 'type': st, 'constr': bool(s.ConstructionGeometry), 'len': s.GetLength() * 1000}
                try:
                    if st == 0:
                        l = cast(s, "ISketchLine"); a = cast(l.GetStartPoint2(), "ISketchPoint"); b = cast(l.GetEndPoint2(), "ISketchPoint")
                        sd['p0'] = tm((a.X, a.Y, a.Z)); sd['p1'] = tm((b.X, b.Y, b.Z))
                    elif st == 1:
                        a_ = cast(s, "ISketchArc"); a = cast(a_.GetStartPoint2(), "ISketchPoint"); b = cast(a_.GetEndPoint2(), "ISketchPoint"); c = cast(a_.GetCenterPoint2(), "ISketchPoint")
                        sd['p0'] = tm((a.X, a.Y, a.Z)); sd['p1'] = tm((b.X, b.Y, b.Z)); sd['c'] = tm((c.X, c.Y, c.Z)); sd['r'] = a_.GetRadius() * 1000; sd['dir'] = a_.GetRotationDir()
                except Exception as e:
                    sd['e'] = str(e)
                segs.append(sd)
            pts = []
            for p in (sk.GetSketchPoints2() or []):
                p = cast(p, "ISketchPoint"); pts.append(tm((p.X, p.Y, p.Z)))
            out['sketches'][f.Name] = {'segs': segs, 'points': pts}
        nf = f.GetNextFeature()
        f = cast(nf, "IFeature") if nf else None
    pd = cast(doc, "IPartDoc")
    bodies = [cast(b, "IBody2") for b in (pd.GetBodies2(0, True) or [])]
    for bi, b in enumerate(bodies):
        bd = {'name': b.Name, 'faces': []}
        mp = b.GetMassProperties(1.0)
        bd['volume_mm3'] = mp[3] * 1e9
        for fc in (b.GetFaces() or []):
            if time.time() - t0 > tlimit:
                out['incomplete'].append('faces of body %d' % bi); break
            bd['faces'].append(_face(fc))
        out['bodies'].append(bd)
    if sections and bodies and time.time() - t0 < tlimit:
        out['sections'] = _sections(bodies[0], list(sections))
    elif sections:
        out['incomplete'].append('sections')
    title = doc.GetTitle()
    out['save_flag_at_close'] = bool(doc.GetSaveFlag())
    swApp.CloseDoc(title)
    out['mtime_before'] = mt0; out['mtime_after'] = os.path.getmtime(path)
    out['t_s'] = time.time() - t0
    with open(os.path.join(OUT, 'part_%s.json' % tag), 'w') as fh:
        json.dump(out, fh)
    nfaces = sum(len(b['faces']) for b in out['bodies'])
    print(tag, 'cfgs', out['configurations'], 'feats', len(out['features']), 'faces', nfaces,
          'sections', [(s['name'], len(s['faces']), s.get('op_err')) for s in out['sections']],
          'incomplete', out['incomplete'], 'ro', out['read_only'], 'dirty', out['save_flag_at_close'],
          'mtime same', mt0 == out['mtime_after'], 't %.1f' % out['t_s'])
    return out
