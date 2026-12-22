# PLATE-ROUNDS-CAD: relief slot at the pocket edge of IgliCoating (sw_run_script(path=...); path in state["prl"]).
# 2.2 mm wide slot (his R1.1 pocket corner, Ø2 mill), centre A to B 1.55 mm, parallel to the pocket's lower-front wall.
# Part frame: x = -z_B, y = x_B + 235.887. A = B(4.050, 10.540), dimensioned from the pocket's R1.1 bowl centre.
P_ = state["prl"]
d = open_doc(P_["path"]); activate(d)
ax, ay = -10.54, 239.937
ux, uy = -0.7727, 0.635                       # wall direction (B: 0.635, 0.7727)
n_ = math.hypot(ux, uy); ux, uy = ux / n_, uy / n_
L, r = 1.55, 1.1
bx, by = ax + L * ux, ay + L * uy
nx, ny = -uy, ux
state["inv_l"] = inventory(d); v0 = [round(b.GetMassProperties(1.0)[3] * 1e9, 3) for b in bodies(d)]
ext = cast(d.Extension, "IModelDocExtension"); sm = cast(d.SketchManager, "ISketchManager")
mp = cast(feature(d, "MidPocket-SliderBody_SlotMaster").GetSpecificFeature2(), "ISketch")
wall = bowl = None
for s in mp.GetSketchSegments():
    s = cast(s, "ISketchSegment")
    if s.GetType() == 0:
        p = cast(cast(s, "ISketchLine").GetEndPoint2(), "ISketchPoint")
        if abs(p.X * 1e3 - 240.481) < 0.01 and abs(p.Y * 1e3 - 10.3974) < 0.01: wall = s
    elif s.GetType() == 1 and abs(cast(s, "ISketchArc").GetRadius() * 1e3 - 1.1) < 1e-3:
        bowl = cast(cast(s, "ISketchArc").GetCenterPoint2(), "ISketchPoint")
assert wall and bowl
m = 1e-3
def sel(*o):
    d.ClearSelection2(True)
    for i, x in enumerate(o): assert x.Select4(i > 0, None), i
def dim_(fn, x, y, val, name):
    dd = fn(x * m, y * m, 0); assert dd is not None, name
    k = cast(cast(dd, "IDisplayDimension").GetDimension2(0), "IDimension"); k.SetSystemValue3(val * m, 1, None); k.Name = name
with quiet():
    d.ClearSelection2(True); assert feature(d, "Front Plane").Select2(False, 0)
    sm.InsertSketch(True); sm.AddToDB = True
    pt = lambda a, b, s: ((a + s * r * nx) * m, (b + s * r * ny) * m, 0)
    l1 = sm.CreateLine(*pt(ax, ay, 1), *pt(bx, by, 1)); l2 = sm.CreateLine(*pt(ax, ay, -1), *pt(bx, by, -1))
    a1 = sm.CreateArc(ax * m, ay * m, 0, *pt(ax, ay, 1), *pt(ax, ay, -1), 1)
    a2 = sm.CreateArc(bx * m, by * m, 0, *pt(bx, by, -1), *pt(bx, by, 1), 1)
    cl = sm.CreateLine(ax * m, ay * m, 0, bx * m, by * m, 0); sm.AddToDB = False
    l1, l2, cl, a1, a2 = [cast(o, "ISketchSegment") for o in (l1, l2, cl, a1, a2)]
    cl.ConstructionGeometry = True
    A1, A2 = cast(a1, "ISketchArc"), cast(a2, "ISketchArc")
    SP = lambda o: cast(o, "ISketchPoint")
    LS = lambda o: [SP(cast(o, "ISketchLine").GetStartPoint2()), SP(cast(o, "ISketchLine").GetEndPoint2())]
    AP = lambda o: [SP(o.GetStartPoint2()), SP(o.GetEndPoint2())]
    c1, c2 = SP(A1.GetCenterPoint2()), SP(A2.GetCenterPoint2())
    def same(p, q): return math.hypot(p.X - q.X, p.Y - q.Y) < 1e-8
    for P, Q in [(p, q) for l in (l1, l2) for p in LS(l) for A in (A1, A2) for q in AP(A)] + [(p, q) for p in LS(cl) for q in (c1, c2)]:
        if same(P, Q) and P.GetID() != Q.GetID(): sel(P, Q); d.SketchAddConstraints("sgMERGEPOINTS")
    for l in (l1, l2):
        for a in (a1, a2): sel(l, a); d.SketchAddConstraints("sgTANGENT")
    sel(l1, l2); d.SketchAddConstraints("sgPARALLEL")
    sel(cl, wall); d.SketchAddConstraints("sgPARALLEL")
    sel(a1); dim_(d.AddDimension2, ax + 2, ay - 3, r, "R_mill")
    sel(cl); dim_(d.AddDimension2, bx + 3, by + 3, L, "SlotLength")
    sel(bowl, c1); dim_(d.AddHorizontalDimension2, ax, ay - 5, 11.0959 - 10.54, "FromBowl_z")
    sel(bowl, c1); dim_(d.AddVerticalDimension2, ax + 5, ay, 239.937 - 239.6312, "FromBowl_x")
    sk = cast(sm.ActiveSketch, "ISketch"); st = sk.GetConstrainedStatus()
    print("status (3 = fully defined)", st, [(round(p.X * 1e3, 4), round(p.Y * 1e3, 4)) for p in (c1, c2)])
    sm.InsertSketch(True)
    f = cast(d.FeatureByPositionReverse(0), "IFeature"); f.Name = "LinerRelief"
    d.ClearSelection2(True); f.Select2(False, 0)
    fm = cast(d.FeatureManager, "IFeatureManager")
    cut = fm.FeatureCut4(False, False, False, 1, 1, 0.01, 0.01, False, False, False, False, 0, 0, False, False, False, False, False,
                         True, True, True, True, False, 0, 0, False, False)
    assert cut is not None; cast(cut, "IFeature").Name = "Cut-LinerRelief"
    rebuild(d)
v1 = [round(b.GetMassProperties(1.0)[3] * 1e9, 3) for b in bodies(d)]
pc = part_check(d)
result = {"bodies_before": v0, "bodies_after": v1, "status": st, "check": pc, "diff": inventory_diff(state["inv_l"], inventory(d)),
          "mill_z": flat_mill_check(d, (0, 0, 1))}
