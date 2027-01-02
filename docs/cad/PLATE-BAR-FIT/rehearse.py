"""PLATE-BAR-FIT: tries edit.py on a copy of the plate (run inside sw_run_script) and prints the sketch tables. His file is only read."""
import shutil
exec(compile(open(r"C:\PX2work\wt2\w1\docs\cad\PLATE-BAR-FIT\edit.py",encoding="utf-8").read(),"edit.py","exec"),globals())
SRC=r"C:\Users\gabri\OneDrive\PX2\Components\SliderBody_MidPlateV2.SLDPRT"; CP=r"C:\PX2work\wt2\w1\scratch\pbf\PlateCopy.SLDPRT"
for x in list(docs()):
    pass
x=swApp.GetOpenDocumentByName(CP)
if x is not None: swApp.CloseDoc(x.GetTitle())
shutil.copy2(SRC,CP)
d=open_doc(CP)
inv=inventory(d); state["inv"]=inv
try:
    print(redraw(d))
    print("rebuild",rebuild(d)); print("wrong",whats_wrong(d))
    print(inventory_diff(inv,inventory(d)))
    print(sketch_describe(d,"Sketch13"))
except Exception as e:
    print("ERR",e); swApp.CloseDoc(d.GetTitle()); raise
print("VOL",mass(d)["volume_mm3"], save_verified(d))
print(sketch_quality_table(sketch_quality(d,sketches=["Sketch13"])))
print(edit_test(d,[("Gap@Sketch13",0.4,"-"),("Bar_Crown_R@Sketch13",5.0,"-"),("Bar_Ramp_A@Sketch13",141,"-")]))
swApp.CloseDoc(d.GetTitle())
