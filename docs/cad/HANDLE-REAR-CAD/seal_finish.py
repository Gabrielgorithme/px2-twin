"""HandleSeal, second half: the two configurations, Squeeze, material, note, checks, save. After seal.py, on the document it left open.
Squeeze is one number per configuration: 0 in InBow, 0.1 in Print; every height of the table marked "+" follows it."""
exec(open(r"C:/PX2work/wt2/w6/docs/cad/HANDLE-REAR-CAD/lib.py", encoding="utf-8").read())
d = activate(state["seal_title"])
assert not d.GetPathName()
OUT = state.get("seal_out") or r"C:\PX2work\sw_jobs\HANDLE-REAR-CAD\r1\Components\HandleSeal.SLDPRT"
RISE = [tuple(r) for r in json.load(open(STEP + "/rise.json"))]
cm = cast(d.ConfigurationManager, "IConfigurationManager")
with quiet():
    print("millimetres", d.Extension.SetUserPreferenceInteger(C.swUnitSystem, 0, C.swUnitSystem_MMGS))
    eq = cast(d.GetEquationMgr(), "IEquationMgr")
    for k in range(eq.GetCount() - 1, -1, -1):
        eq.Delete(k)
    first = cast(cm.ActiveConfiguration, "IConfiguration")
    first.Name = "InBow"
    eq = cast(d.GetEquationMgr(), "IEquationMgr")
    # an equation can't be set per configuration from a script, a dimension can: the gauge line is 1.0 long in InBow, 1.1 in Print
    if feature(d, "Sketch_Squeeze") is None:
        SK("Sketch_Squeeze", plane_facing(d, "x"), {"a": (0, 0, 10), "b": (0, 0, 11)}, {"Gauge": ("c-line", "a", "b")}, [("along_z", "Gauge"), ("same_y", "O", "a")], {"Place_Z": ("z", "O", "a", 10), "Gauge_L": ("len", "Gauge", 1)})
    print("global", eq.Add2(-1, '"Squeeze" = "Gauge_L@Sketch_Squeeze" - 1mm', True))
    bad = []
    for n, sk, w in RISE:
        t = '"%s@%s" = %gmm %s "Squeeze"' % (n, sk, abs(w), "+" if w > 0 else "-")
        if eq.Add2(-1, t, False) < 0:
            bad.append(t)
    print("equations", eq.GetCount(), "refused", bad)
    print("InBow", rebuild(d), mass(d)["volume_mm3"], len(bodies(d)), whats_wrong(d))
    c2 = "Print" in d.GetConfigurationNames() or cm.AddConfiguration2("Print", "free shape, for the print: outer lips stand Squeeze higher", "", 0, "", "free shape for the print", True)
    print("Print", c2 is not None, d.GetConfigurationNames())
    d.ShowConfiguration2("Print")
    print(set_dim(d, "Gauge_L@Sketch_Squeeze", 1.1))
    R_ = {}
    for c in ("InBow", "Print", "InBow"):
        d.ShowConfiguration2(c)
        R_[c] = (rebuild(d), round(mass(d)["volume_mm3"], 2), len(bodies(d)), dim(d, "Gauge_L@Sketch_Squeeze")["value_mm"], dim(d, next("%s@%s" % r[:2] for r in RISE if r[1] == "Sketch_LipLeft" and r[2] == .05))["value_mm"], mass(d)["mass_g"], whats_wrong(d))
        print(c, R_[c])
        if c == "Print" or "done_" in state:
            step_out("HandleSeal", "_" + c)
    step_out("HandleSeal", "_InBow")
    step_out("HandleSeal", "_a")
q_ = sketch_quality(d)
print("editable", q_["editable"], "agent standard", q_["agent_ok"], q_["why"], q_["agent_why"], q_["totals"])
json.dump(q_, open(STEP + "/quality_HandleSeal.json", "w"), default=str)
assert R_["InBow"][4] == .05 and abs(R_["Print"][4] - .15) < 1e-6 and not whats_wrong(d)
assert abs(R_["InBow"][1] - 358.05) < .2 and abs(R_["Print"][1] - 359.4) < .2, R_   # volumes of the shape built outside SolidWorks from the same table (seal_check.py)
print("density", d.Extension.SetUserPreferenceDouble(C.swMaterialPropertyDensity, 0, 1220.0))   # TPU 98A; the material library has no 98A and isn't on this PC's path
# black: the template's own pale appearance goes, SolidWorks' "black soft touch plastic" comes; helper planes and sketches out of sight
e_ = cast(d.Extension, "IModelDocExtension")
I4 = lambda l: VARIANT(pythoncom.VT_ARRAY | pythoncom.VT_I4, l)
for c in ("Print", "InBow"):
    d.ShowConfiguration2(c)
    for r in e_.GetRenderMaterials2(1, None) or ():
        i = cast(r, "IRenderMaterial").GetMaterialIds()
        e_.DeleteDisplayStateSpecificRenderMaterial(I4([i[0]]), I4([i[1]]))
    m = cast(e_.CreateRenderMaterial(r"C:\Program Files\SOLIDWORKS Corp\SOLIDWORKS\data\graphics\materials\plastic\soft touch\black soft touch plastic.p2m"), "IRenderMaterial")
    m.AddEntity(d)
    print(c, e_.AddDisplayStateSpecificRenderMaterial(m, 2, None))
for f in features(d):
    if f.Name.startswith(("Plane_", "Sketch_")):
        d.ClearSelection2(True)
        f.Select2(False, 0)
        d.BlankRefGeom() if f.Name.startswith("Plane_") else d.BlankSketch()
d.ClearSelection2(True)
prop("Note", "Soft strip round the folding handle's seam, one piece, printed in TPU 98A (reel P40). Print configuration Print (outer lips 0.1 higher), underside down with supports. InBow is the pressed shape. Front two pegs go in 2.0 holes drilled by hand after a strip has been tried on.")
if not d.GetPathName():
    print("saved as", d.SaveAs3(OUT, 0, 0) if not os.path.exists(OUT) or state.get("seal_over") else "file exists: not written", d.GetPathName())
print(save_verified(d), part_check(d))
