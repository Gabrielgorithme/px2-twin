"""CAD-14 SolidWorks calls, as run through the MCP (mcp__solidworks__sw_run_script) on MSI, 2026-12-02.

Not runnable on its own: each block below is the body of one sw_run_script call, which provides swApp, cast,
as_specific, components, comp_doc, features, snapshot_positions, whats_wrong. Kept so the reads behind
data/cad_exports/2026-12-02_CAD-14_raw/ can be repeated. Order of the session:

 0. lock acquire solidworks; sw_ping; zip backup PX2_backup_2026-12-02_CAD-14_SW.zip (157 files, testzip None).
 1. OPEN       PX2.SLDASM (OpenDoc6, Load, 19.1 s).
 2. READ_PRE   -> pos_before.json, before.json.
 3. MATES      -> mates_before.json.
 4. EDIT       SetMaterialPropertyName2 on both plates.
 5. EditRebuild3 on PX2 (not ForceRebuild3); positions compared (max |dT| 1.7e-12).
 6. SAVE       Save3 on PlateSliderV3, PlateSliderV3_M, A. Slider, PX2 only. SliderSpacer (in-context child of
               PlateSliderV3, flagged dirty by the rebuild, geometry unchanged), A. Arm and MirrorA. Cam (dirty on
               open, before any edit) were not saved.
 7. READ_POST  -> after.json.
 8. CloseAllDocuments(True) (discards the unsaved flags), reopen PX2, positions vs pos_before (max |dT| 1.4e-16 m)
               -> pos_after.json, materials re-read, MATES again -> mates_after.json, CloseAllDocuments(True).
"""

OUT = r"C:\PX2work\run\CAD.scratch\cad14"   # copied to data/cad_exports/2026-12-02_CAD-14_raw/

READ_PRE = r'''
doc=active_doc()
json.dump(snapshot_positions(),open(OUT+r"\pos_before.json","w"))
res={"config":doc.ConfigurationManager.ActiveConfiguration.Name}
mp=cast(cast(doc.Extension,"IModelDocExtension").CreateMassProperty(),"IMassProperty")
res["asm_mass_kg"]=mp.Mass; res["asm_com_m"]=list(mp.CenterOfMass)
res["inst"]=[]; seen={}
for c in [c for c in components() if "PlateSliderV3" in c.Name2]:
    md=comp_doc(c); path=md.GetPathName()
    res["inst"].append({"name":c.Name2,"path":path,"supp":c.GetSuppression2(),"refcfg":c.ReferencedConfiguration,
                        "T":list(c.Transform2.ArrayData)[:12]})
    if path not in seen:
        pd=as_specific(md); cfgs=list(md.GetConfigurationNames())
        pm=cast(cast(md.Extension,"IModelDocExtension").CreateMassProperty(),"IMassProperty")
        seen[path]={"cfgs":cfgs,"materials":{cf:pd.GetMaterialPropertyName2(cf) for cf in cfgs},"mass_kg":pm.Mass,
                    "vol_m3":pm.Volume,"density":pm.Density,"com_m":list(pm.CenterOfMass),
                    "feats":[(f.Name,f.GetTypeName2()) for f in features(md)][:40],"ext_refs":str(external_refs(md))[:800]}
res["parts"]=seen; res["whats_wrong"]=str(whats_wrong(doc))[:1500]
json.dump(res,open(OUT+r"\before.json","w"),indent=1,default=str)
'''

MATES = r'''
def F(o): return cast(o,"IFeature") if o is not None else None
def mates_of(d,tag):
    acc={"n":0,"err":[]}
    f=F(d.FirstFeature())
    while f:
        if f.GetTypeName2()=="MateGroup":
            def sub(s):
                while s:
                    if s.GetTypeName2()=="FtrFolder": sub(F(s.GetFirstSubFeature()))
                    else:
                        r=s.GetErrorCode2(); e=r[0] if isinstance(r,tuple) else r
                        acc["n"]+=1
                        if e: acc["err"].append((tag,s.Name,s.GetTypeName2(),e))
                    s=F(s.GetNextSubFeature())
            sub(F(f.GetFirstSubFeature()))
        f=F(f.GetNextFeature())
    return acc
tot={}
for d in swApp.GetDocuments():
    d=cast(d,"IModelDoc2")
    if d.GetType()==2: tot[d.GetTitle()]=mates_of(d,d.GetTitle())
'''

EDIT = r'''
DB=r"C:\Program Files\SOLIDWORKS Corp\SOLIDWORKS\lang\english\sldmaterials\solidworks materials.sldmat"
for c in components():
    if c.Name2 in ("A. Slider-1/PlateSliderV3-4","A. Slider-1/PlateSliderV3_M-2"):
        as_specific(comp_doc(c)).SetMaterialPropertyName2("Default",DB,"7075-T6, Plate (SS)")
active_doc().EditRebuild3()
'''

READ_POST = r'''
doc=active_doc()
pm=cast(cast(doc.Extension,"IModelDocExtension").CreateMassProperty(),"IMassProperty")
res={"asm_mass_kg":pm.Mass,"asm_com_m":list(pm.CenterOfMass)}
for c in components():
    if c.Name2 in ("A. Slider-1/PlateSliderV3-4","A. Slider-1/PlateSliderV3_M-2","A. Slider-1/SliderSpacer-1"):
        md=comp_doc(c); q=cast(cast(md.Extension,"IModelDocExtension").CreateMassProperty(),"IMassProperty")
        res[c.Name2]={"mat":as_specific(md).GetMaterialPropertyName2("Default"),"mass_kg":q.Mass,"vol_m3":q.Volume,
                      "dens":q.Density,"com_m":list(q.CenterOfMass),"moi_kgm2":list(q.GetMomentOfInertia(0))}
res["whats_wrong"]=whats_wrong(doc)
json.dump(res,open(OUT+r"\after.json","w"),indent=1,default=str)
'''
