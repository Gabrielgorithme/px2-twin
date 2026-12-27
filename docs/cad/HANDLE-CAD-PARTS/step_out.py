"""Saved part -> STEP in scratch, in a call of its own, for step_stl.py (a working file, not an export for machining). Runs inside SolidWorks; state["part_file"] = the saved part."""
OUT = r"C:/PX2work/wt2/w3/scratch/step"
p = state["part_file"]
name = state.get("part_name") or os.path.splitext(os.path.basename(p))[0]
d = open_doc(p)
d = d[0] if isinstance(d, tuple) else d
print("open", d.GetTitle(), "read only", d.IsOpenedReadOnly(), mass(d)["volume_mm3"], part_check(d))
small = []
for b in cast(d, "IPartDoc").GetBodies2(0, False):
    for f in cast(b, "IBody2").GetFaces():
        f = cast(f, "IFace2")
        a = f.GetArea() * 1e6
        if a < .5:
            x = f.GetBox()
            small.append(("face", round(a, 4), [round(v * 1e3, 2) for v in x], cast(f.GetFeature(), "IFeature").Name))
    for e in cast(b, "IBody2").GetEdges():
        c = cast(e, "IEdge").GetCurveParams3()
        a, z = c.UMinValue, c.UMaxValue
        L = cast(cast(e, "IEdge").GetCurve(), "ICurve").GetLength3(a, z) * 1e3
        if L < .3:
            small.append(("edge", round(L, 4), [round(v * 1e3, 2) for v in c.StartPoint]))
for s in small:
    print(s)
print(len(small), "small ones; errors", rebuild(d) if "rebuild" in globals() else "")
if not state.get("only_look"):
    r = d.Extension.SaveAs3(os.path.join(OUT, name + ".step").replace("/", "\\"), 0, 1 | 2, None, None, 0, 0)
    print("step", r)
swApp.CloseDoc(d.GetTitle())
