"""HANDLE-REAR-CAD: what every script here shares; the base is HANDLE-LOOK-CAD/lib.py. Runs inside SolidWorks (sw_run_script), executed at the top of each.
state["rear_root"]: the CAD folder to work in (a copy by default; his own for the replay). Files are saved only by save().
Adds to sketch_from_intent: a conic ("conic", start, apex, end, bulge) = one smooth curve, its end tangents through the apex, and its dimension ("rho", conic, bulge 0..1)."""
W6 = r"C:/PX2work/wt2/w6"
state["look_root"] = state.get("rear_root") or r"C:\PX2work\sw_jobs\HANDLE-REAR-CAD\r1"
exec(open(W6 + "/docs/cad/HANDLE-LOOK-CAD/lib.py", encoding="utf-8").read())
STEP = W6 + "/scratch/cad"
import sketch_intent as SI

if "rho" not in SI._KINDS:
    SI._KINDS = type(SI._KINDS)(list(SI._KINDS) + ["rho"]) if not isinstance(SI._KINDS, dict) else {**SI._KINDS, "rho": 1}
if not hasattr(SI._Draw, "_draw0"):
    SI._Draw._draw0, SI._Draw._dim0 = SI._Draw.draw, SI._Draw.dimension


def _draw_conics(s, points, entities):
    con = {n: e for n, e in entities.items() if e[0] == "conic"}
    s._draw0(points, {n: e for n, e in entities.items() if e[0] != "conic"})
    for n, (_, a, t, b, rho) in con.items():
        p = {k: s.uv(points[k]) for k in (a, t, b)}
        m = [(p[a][i] + p[b][i]) / 2 for i in (0, 1)]
        f = [m[i] + rho * (p[t][i] - m[i]) for i in (0, 1)]
        was = {tuple(cast(q, "ISketchPoint").GetID()) for q in s.sk.GetSketchPoints2() or ()}
        s.sm.AddToDB = True
        try:
            g = s.sm.CreateConic(*[v for q in (p[t], f, p[a], p[b]) for v in (*q, 0)])
        finally:
            s.sm.AddToDB = False
        assert g is not None, ("conic refused", n)
        new = [cast(q, "ISketchPoint") for q in s.sk.GetSketchPoints2()]
        new = [q for q in new if tuple(q.GetID()) not in was]
        s.ents[n], s.kind[n] = cast(g, "ISketchSegment"), "conic"
        for k in (a, t, b):
            q = min(new, key=lambda q: math.dist((q.X, q.Y), p[k]))
            if k not in s.pts:
                s.pts[k] = q
                continue
            s.d.ClearSelection2(True)
            s.pts[k].Select4(False, None)
            q.Select4(True, None)
            s.d.SketchAddConstraints("sgMERGEPOINTS")


def _dimension(s, name, kind, names, target):
    if kind != "rho":
        return s._dim0(name, kind, names, target)
    s.select(names)
    g = cast(cast(s.ents[names[0]].GetCurve(), "ICurve"), "ICurve").Evaluate2(.5, 0)
    dd = cast(s.d.AddDimension2(*s.model(g[0] * 1.2, g[1] * 1.2)), "IDisplayDimension")
    dm = cast(dd.GetDimension2(0), "IDimension")
    dm.Name = name
    dm.SetSystemValue3(target, 1, None)
    assert abs(dm.SystemValue - target) < 1e-9
    return dd


_cand0 = SI._Draw.candidates if not hasattr(SI._Draw, "_cand0") else SI._Draw._cand0
SI._Draw._cand0 = _cand0


def _cand(s, kind, names, W):
    if kind == "rho":
        g = s.ents[names[0]].GetCurve()
        g = cast(g, "ICurve").Evaluate2(.5, 0)
        return [(g[0] + k * .04 * W, g[1] + k * .04 * W) for k in range(1, 12)]
    return s._cand0(kind, names, W)


SI._Draw.draw, SI._Draw.dimension, SI._Draw.candidates = _draw_conics, _dimension, _cand


def loft(name, sketches, near, cut=False):
    """straight loft through two or more sketches; near: one place per sketch (part mm), same corner each time"""
    d.ClearSelection2(True)
    for i, (s, p) in enumerate(zip(sketches, near)):
        assert cast(d.Extension, "IModelDocExtension").SelectByID2(s, "SKETCH", *[v / 1e3 for v in p], i > 0, 1, None, 0), s
    fm = cast(d.FeatureManager, "IFeatureManager")
    f = fm.InsertCutBlend(False, True, False, 1, 0, 0, False, 0, 0, 0, True, True) if cut else fm.InsertProtrusionBlend2(False, True, False, 1, 0, 0, 1, 1, True, True, False, 0, 0, 0, True, True, True, 0)
    assert f is not None, ("loft refused", whats_wrong(d))
    cast(f, "IFeature").Name = name
    d.ClearSelection2(True)
    print("%5.1f s" % (time.time() - T0), name, mass(d)["volume_mm3"], len(bodies(d)), rebuild(d))


def step_out(name=None, tag=""):
    n = name or d.GetTitle().split(".")[0]
    p = (STEP + "/%s%s.step" % (n, tag)).replace("/", "\\")
    print("step", d.Extension.SaveAs3(p, 0, 3, None, None, 0, 0)[0], p)


def add_note(text):
    """adds to the part's own Note, once"""
    old = d.Extension.CustomPropertyManager("").Get("Note") or ""
    return old if text in old else (old.rstrip() + " " + text).strip()
