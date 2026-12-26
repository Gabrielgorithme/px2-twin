import traceback
t0=time.time()
for t in ("IgliCoating", "MirrorSliderBody_MidPlateV2", "SliderBody_MidPlateV2", "SliderBody_SlotMaster", "BoltGuide"):
    if any(x.split(".")[0] == t for x in [y.GetTitle() for y in docs()]): swApp.CloseDoc(t)
g = dict(globals())
exec(compile(open("C:/PX2work/wt2/w3/docs/cad/PLATE-CAD/edit.py", encoding="utf-8").read(), "edit.py", "exec"), g)
P="C:/PX2work/sw_jobs/PLATE-CAD/x1/Components/"
with quiet():
    for n,f in (("BoltGuide","guide"),("SliderBody_MidPlateV2","pockets")):
        try:
            d=open_doc(P+n+".SLDPRT"); activate(d); g[f](d); print(n,"OK",mass(d)["volume_mm3"],mass(d)["mass_g"],whats_wrong(d))
        except Exception: print(n,traceback.format_exc()[-1500:])
        print(round(time.time()-t0),"s")
