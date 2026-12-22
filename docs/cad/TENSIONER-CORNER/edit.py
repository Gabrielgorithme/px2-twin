"""TENSIONER-CORNER: the edit, run inside SolidWorks (sw_run_script), on the ACTIVE part document (a copy, then his file).
Sketch6 D12 (the plate's rear corner radius) -> RC; new last feature Fillet_RearCornerEdge, RE, on the lower border of
the rear face from the block side to the arm's Chamfer1, both sides, no tangent propagation (it would run round the
clamped block). Globals RC, RE come from the caller; nothing is saved here."""
m = cast(swApp.ActiveDoc, "IModelDoc2")
d = as_specific(active_doc())
NAME = "Fillet_RearCornerEdge"


def ends(e):
    c = e.GetCurveParams2()
    return [x * 1e3 for x in c[:3]], [x * 1e3 for x in c[3:6]]


def rear(f):
    """the R corner cylinder or the arm's rear plane"""
    s = f.GetSurface()
    if s.IsPlane():
        n = f.Normal
        return n[0] < -.96 and abs(n[2]) > .2 and abs(n[1]) < .01
    if s.IsCylinder():
        c = s.CylinderParams
        return abs(c[4]) > .99 and .024 < c[0] < .028 and .012 < abs(c[2]) < .018
    return False


def chain(sgn):
    out = []
    for b in d.GetBodies2(0, True):
        for e in b.GetEdges():
            p, q = ends(e)
            if sgn * p[2] < 10.5 or sgn * q[2] < 10.5:
                continue
            if sum(rear(f) for f in e.GetTwoAdjacentFaces2()) != 1:
                continue
            if -11.7 < min(p[1], q[1]) and max(p[1], q[1]) < -5.0 and min(sgn * p[2], sgn * q[2]) < 14.5:
                out.append((e, p, q))
    return out


def edge_fillet(r):
    m.ClearSelection2(True)
    n = 0
    for s in (1, -1):
        for e, p, q in chain(s):
            assert cast(e, "IEntity").Select4(n > 0, None)
            n += 1
    fd = cast(m.FeatureManager.CreateDefinition(C.swFmFillet), "ISimpleFilletFeatureData2")
    fd.Initialize(0)
    fd.DefaultRadius = r / 1e3
    fd.PropagateToTangentFaces = False
    f = m.FeatureManager.CreateFeature(fd)
    assert f is not None, "fillet refused"
    f = cast(f, "IFeature")
    f.Name = NAME
    return n


def remove_edge_fillet():
    if [f.Name for f in features(d)][-1] == NAME:
        m.ClearSelection2(True)
        feature(d, NAME).Select2(False, 0)
        m.EditDelete()


def apply(rc, re_):
    print("before", mass(d)["volume_mm3"])
    print(set_dim(d, "D12@Sketch6", value_mm=rc), mass(d)["volume_mm3"])
    print("edges", edge_fillet(re_), "after", mass(d)["volume_mm3"], part_check(d))
