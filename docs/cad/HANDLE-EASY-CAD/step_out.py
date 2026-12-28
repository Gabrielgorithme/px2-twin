"""Saved parts -> STEP in scratch, for compare.py (working files, not an export for machining). Runs inside SolidWorks, in a call of its own. state["step_parts"] = [(file name without ending, configuration or "")]"""
exec(open(r"C:/PX2work/wt2/w1/docs/cad/HANDLE-EASY-CAD/lib.py").read())
os.makedirs(STEP, exist_ok=True)
for n, c in state["step_parts"]:
    d = begin(n)
    if c:
        d.ShowConfiguration2(c)
        assert cast(cast(d.ConfigurationManager, "IConfigurationManager").ActiveConfiguration, "IConfiguration").Name == c
    f = STEP + "/" + n + ("_" + c if c else "") + ".step"
    print(n, c, mass(d)["volume_mm3"], d.Extension.SaveAs3(f.replace("/", "\\"), 0, 1 | 2, None, None, 0, 0))
    swApp.CloseDoc(d.GetTitle())
