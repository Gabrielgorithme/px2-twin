# PLATE-R075-CHECK: read-only SolidWorks MCP script (sw_run_script path=...). Lists every edge of the active part with a
# closest-point concavity test: from each planar face, step 0.3 mm along its normal; if the other face has a point
# ~0.3 mm out along that normal the edge is an internal (concave) corner. Values far from 0.3 are other parts of a
# face, not this edge. Writes nothing; the part must be opened read-only first.
doc = swApp.ActiveDoc
part = as_specific(doc)
body = part.GetBodies2(0, True)[0]
def V(a): return [float(x) for x in a]
def dot(a,b): return sum(a[i]*b[i] for i in range(3))
def sd(f):
    s = f.GetSurface()
    if s.IsPlane(): return ["plane", [round(x,3) for x in V(f.Normal)]]
    if s.IsCylinder(): c = V(s.CylinderParams); return ["cyl", round(c[6]*1000,4), [round(x,3) for x in c[3:6]], [round(x*1000,3) for x in c[0:3]]]
    if s.IsTorus(): t = V(s.TorusParams); return ["torus", round(t[7]*1000,4), round(t[6]*1000,4), [round(x*1000,3) for x in t[0:3]]]
    return ["other", s.Identity()]
def side(A, B, p, n, step=3e-4):
    q = [p[k]+step*n[k] for k in range(3)]
    cp = V(B.GetClosestPointOn(q[0],q[1],q[2]))[0:3]
    return dot([cp[k]-p[k] for k in range(3)], n)*1000
out = []
for e in body.GetEdges():
    fs = e.GetTwoAdjacentFaces2()
    c = e.GetCurve(); pr = e.GetCurveParams3()
    t0, t1 = pr.UMinValue, pr.UMaxValue
    ev = V(c.Evaluate2(0.5*(t0+t1), 1)); p = ev[0:3]
    sv = V(pr.StartPoint); ev2 = V(pr.EndPoint)
    a, b = fs[0], fs[1]
    rec = {"fa": sd(a), "fb": sd(b), "len_mm": round(c.GetLength3(t0,t1)*1000,3),
           "curve": "line" if c.IsLine() else ("circle" if c.IsCircle() else "other"),
           "r": round(V(c.CircleParams)[6]*1000,4) if c.IsCircle() else None,
           "p": [round(x*1000,3) for x in p], "s": [round(x*1000,3) for x in sv], "e": [round(x*1000,3) for x in ev2]}
    tests = []
    for A, B in ((a, b), (b, a)):
        if A.GetSurface().IsPlane():
            tests.append(side(A, B, p, V(A.Normal)))
    rec["side_mm"] = [round(x,3) for x in tests]
    rec["concave"] = (max(tests) > 0.02) if tests else None
    out.append(rec)
mp = doc.Extension.CreateMassProperty()
result = {"title": doc.GetTitle(), "readonly": doc.IsOpenedReadOnly(), "dirty": doc.GetSaveFlag(),
          "volume_mm3": round(mp.Volume*1e9, 4), "edges": out}
