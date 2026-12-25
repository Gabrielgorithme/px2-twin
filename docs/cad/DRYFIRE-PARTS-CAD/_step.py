import shutil
B=r"C:\PX2work\sw_jobs\DRYFIRE-PARTS-CAD"
swApp.CloseDoc("s5"); shutil.copy2(B+r"\explore\s4.SLDPRT",B+r"\explore\s5.SLDPRT")
exec(compile(open(r"C:\PX2work\wt2\w6\docs\cad\DRYFIRE-PARTS-CAD\tensioner_edit.py",encoding="utf8").read(),"tensioner_edit.py","exec"),globals())
d=open_doc(B+r"\explore\s5.SLDPRT"); activate(d)
with quiet():
    try: break_edges(d)
    finally: print(whats_wrong(d), mass(d)["volume_mm3"])
for q in feature(d,"Chamfer1").GetFaces():
    b=[round(v*1000,2) for v in cast(q,"IFace2").GetBox()]
    if b[2]<0.1: print(face_info(q)["type"],b)
print(export_step(d,B+r"\explore\Tensioner_x2.step")["ok"])
print("BOX",[round(v*1000,3) for v in cast(bodies(d)[0],"IBody2").GetBodyBox()])
