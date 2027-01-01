"""all four views of one state: state["pic_root"], state["pic_tag"]"""
state.update(pic_zoom={"his": 1.25, "close": 1.9, "front": 1.5, "corner": 2.2}, pic_px=1 / 4373)
p_ = r"C:/PX2work/wt2/w6/docs/cad/HANDLE-REAR-CAD/picture_sw.py"
for v_ in ("his", "close", "front"):
    state["pic_view"] = v_
    exec(compile(open(p_, encoding="utf-8").read(), p_, "exec"), globals())
swApp.CloseAllDocuments(True)
assert not (swApp.GetDocuments() or ())
# the block behind the bow by itself, from below, towards its inner corner
d = open_doc(state["pic_root"] + r"\Components\HandleBowPiece.SLDPRT", readonly=True)
show(d)
mv = cast(d.ActiveView, "IModelView")
z = unit([.75, .9, -.75])
x = unit(cross([0, 0, 1], z))
y = cross(z, x)
mv.Orientation3 = mu.CreateTransform(VARIANT(pythoncom.VT_ARRAY | pythoncom.VT_R8, [x[0], y[0], z[0], x[1], y[1], z[1], x[2], y[2], z[2], 0, 0, 0, 1, 0, 0, 0]))
d.ViewZoomtofit2()
d.GraphicsRedraw2()
print("block", d.SaveBMP(OUT_P + "\\%s_block.bmp" % state["pic_tag"], 1000, 780))
swApp.CloseAllDocuments(True)
