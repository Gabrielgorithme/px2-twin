B=r"C:\PX2work\sw_jobs\DRYFIRE-PARTS-CAD"
for n in ("handles_edit.py",):
    exec(compile(open(r"C:\PX2work\wt2\w6\docs\cad\DRYFIRE-PARTS-CAD\\"[:-1]+n,encoding="utf8").read(),n,"exec"),globals())
swApp.CloseAllDocuments(True)
d=open_doc(B+r"\full\Components\Tensioner.SLDPRT")
for a_,b_ in (("Sketch10","Sketch_Arm"),("Sketch7","Sketch_KnobSlot"),("Sketch6","Sketch_Plate")):
    if any((f["name"] if isinstance(f,dict) else f.Name)==a_ for f in features(d)): print(rename(d,a_,b_))
print(d.Save3(1,0,0)); swApp.CloseAllDocuments(True)
h=open_doc(B+r"\full\Assemblies\A. Handles.SLDASM"); activate(h)
state["pos"]=snapshot_all(h)
print("before",whats_wrong(h))
for m in mates(h):
    if m["nom"] in OLD_MATES or m["erreur"]: print(m["nom"],m["erreur"])
import traceback,sys
with quiet():
    try: h=edit_handles(B+r"\full")
    except Exception: traceback.print_exc(file=sys.stdout); h=active_doc()
print("after",whats_wrong(h))
print("moved",{k:str(v)[:200] for k,v in nothing_moved(state["pos"],snapshot_all(h)).items()} )
for c in comps(h):
    if any(k in c.Name2 for k in("M8","CableKnob")): print(c.Name2,c.GetConstrainedStatus(),[round(v*1000,2) for v in c.Transform2.ArrayData[9:12]],[round(v,2) for v in c.Transform2.ArrayData[:9]])
