"""CAD-01 SolidWorks reads, as run through the MCP tool `sw_run_script` on the MSI, 2026-11-30.

NOT a standalone script. Each block STEP_* below is the body of one sw_run_script call
(globals swApp, active_doc, cast, components, whats_wrong, cylinders, VARIANT, pythoncom
come from the MCP server). Paste one block per call, in order. All steps are read-only:
step 4 switches PX2 to Preload, which re-solves the free mechanisms, so step 5 closes
everything WITHOUT saving and reopens PX2 in its saved Load state.

Outputs (scratch, then copied to data/cad_exports/<id>/raw/):
  cad01_load_raw.json, mesh files + _index.json, cad01_preload_raw.json,
  cad01_landmark_cyls.json, cad01_mategraph.json
"""

SCRATCH = r"C:\PX2work\run\CAD.scratch"

STEP_1_OPEN = r'''
p=r"C:\Users\gabri\OneDrive\PX2\Assemblies\PX2.SLDASM"
print("docs before", [d.GetTitle() for d in docs()])
doc, err, warn = swApp.OpenDoc6(p, 2, 1, "", 0, 0)
doc=active_doc()
print("err",err,"warn",warn, doc.GetTitle(), "dirty", doc.GetSaveFlag())
print("config", doc.ConfigurationManager.ActiveConfiguration.Name)
print("ww", whats_wrong(doc))
'''

# Mass properties per component, in the assembly context (= frame B in Load).
# IMassProperty2.SelectedItems = [component]; GetMomentOfInertia(0) = about the CoM, assembly axes.
STEP_2_LOAD_MASS = r'''
import time, json
def g(o,n):
  v=getattr(o,n)
  return v() if callable(v) else v
doc=active_doc(); ext=cast(doc.Extension,"IModelDocExtension")
doc.ClearSelection2(True)
amp=cast(ext.CreateMassProperty2(),"IMassProperty2"); amp.UseSystemUnits=True
amp.IncludeHiddenBodiesOrComponents=True; amp.Recalculate()
asmrec={"mass_kg":amp.Mass,"com_m":list(amp.CenterOfMass),"I_com":list(amp.GetMomentOfInertia(0)),"volume_m3":amp.Volume,"include_hidden":True}
amp2=cast(ext.CreateMassProperty2(),"IMassProperty2"); amp2.UseSystemUnits=True; amp2.IncludeHiddenBodiesOrComponents=False; amp2.Recalculate()
asmrec["mass_kg_visible_only"]=amp2.Mass
out=[]
for c in components():
  sup=g(c,"GetSuppression2")
  r={"name":c.Name2,"path":g(c,"GetPathName"),"ref_config":c.ReferencedConfiguration,"suppression":sup,
     "virtual":bool(g(c,"IsVirtual")),"hidden":bool(c.IsHidden(True)),"fixed":bool(g(c,"IsFixed")),"envelope":bool(g(c,"IsEnvelope")),
     "exclude_bom":bool(c.ExcludeFromBOM)}
  md=g(c,"GetModelDoc2")
  r["doc_type"]=g(md,"GetType") if md else None
  try: r["T"]=list(c.Transform2.ArrayData)[:12]
  except Exception as e: r["T"]=None
  if md and r["doc_type"]==1 and sup!=0:
    try: r["material"]=list(cast(md,"IPartDoc").GetMaterialPropertyName2(c.ReferencedConfiguration))
    except Exception as e: r["material"]=str(e)
  if sup!=0:
    try:
      mp=cast(ext.CreateMassProperty2(),"IMassProperty2"); mp.UseSystemUnits=True; mp.IncludeHiddenBodiesOrComponents=True
      mp.SelectedItems=VARIANT(pythoncom.VT_ARRAY|pythoncom.VT_DISPATCH,[c]); mp.Recalculate()
      r.update(mass_kg=mp.Mass,com_m=list(mp.CenterOfMass),I_com=list(mp.GetMomentOfInertia(0)),density=mp.Density,volume_m3=mp.Volume)
    except Exception as e: r["mp_err"]=str(e)
  out.append(r)
json.dump({"config":"Load","assembly":asmrec,"components":out},open(r"C:\PX2work\run\CAD.scratch\cad01_load_raw.json","w"),indent=1)
print(len(out), asmrec["mass_kg"], asmrec["mass_kg_visible_only"], "dirty",g(doc,"GetSaveFlag"))
'''

# Meshes: IFace2.GetTessTriangles(True) on the component's bodies returns PART-frame coordinates (m),
# geometry of the referenced configuration. Written as binary STL in mm, one file per (part file, config).
MESH_BLOCK = r'''
import os, struct, json
def g(o,n):
  v=getattr(o,n); return v() if callable(v) else v
OUT=r"C:\PX2work\run\CAD.scratch\meshes"; os.makedirs(OUT,exist_ok=True)
idxp=os.path.join(OUT,"_index.json"); idx=json.load(open(idxp)) if os.path.exists(idxp) else {}
CFG=active_doc().ConfigurationManager.ActiveConfiguration.Name
for c in components():
  if g(c,"GetSuppression2")==0: continue
  md=g(c,"GetModelDoc2")
  if not md or g(md,"GetType")!=1: continue
  path=g(c,"GetPathName"); key=os.path.basename(path)[:-7]+"__"+c.ReferencedConfiguration
  if key in idx: continue
  bods=c.GetBodies3(0); bods=bods[0] if isinstance(bods,tuple) else bods
  tris=[]; nb=0
  for b in (bods or []):
    b=cast(b,"IBody2"); nb+=1
    for f in b.GetFaces():
      t=cast(f,"IFace2").GetTessTriangles(True)
      if t: tris.extend(t)
  n=len(tris)//9
  fn=key.replace(" ","_").replace("^","_")+".stl"
  with open(os.path.join(OUT,fn),"wb") as fh:
    fh.write(b"PX2 CAD-01 part-frame mesh, mm".ljust(80,b" ")); fh.write(struct.pack("<I",n))
    for i in range(n):
      p=[v*1000.0 for v in tris[9*i:9*i+9]]
      ax,ay,az,bx,by,bz,cx,cy,cz=p
      ux,uy,uz=bx-ax,by-ay,bz-az; vx,vy,vz=cx-ax,cy-ay,cz-az
      nx,ny,nz=uy*vz-uz*vy,uz*vx-ux*vz,ux*vy-uy*vx
      L=(nx*nx+ny*ny+nz*nz)**0.5 or 1.0
      fh.write(struct.pack("<12fH",nx/L,ny/L,nz/L,*p,0))
  idx[key]={"file":fn,"part_path":path,"ref_config":c.ReferencedConfiguration,"triangles":n,"bodies":nb,"from_component":c.Name2,"read_in_config":CFG}
json.dump(idx,open(idxp,"w"),indent=1)
'''
STEP_3_MESHES_LOAD = MESH_BLOCK

# Preload: ShowConfiguration2 re-solves the free mechanisms (document dirty). Same reads, then MESH_BLOCK
# for the parts only resolved in Preload (25mm Limb Preload, Preload strings).
STEP_4_PRELOAD = r'''
import json
def g(o,n):
  v=getattr(o,n); return v() if callable(v) else v
doc=active_doc(); ext=cast(doc.Extension,"IModelDocExtension")
ok=doc.ShowConfiguration2("Preload")
doc.ClearSelection2(True)
amp=cast(ext.CreateMassProperty2(),"IMassProperty2"); amp.UseSystemUnits=True; amp.IncludeHiddenBodiesOrComponents=False; amp.Recalculate()
asmrec={"mass_kg_visible_only":amp.Mass,"com_m":list(amp.CenterOfMass)}
out=[]
for c in components():
  sup=g(c,"GetSuppression2")
  r={"name":c.Name2,"ref_config":c.ReferencedConfiguration,"suppression":sup,"hidden":bool(c.IsHidden(True))}
  try: r["T"]=list(c.Transform2.ArrayData)[:12]
  except Exception: r["T"]=None
  md=g(c,"GetModelDoc2")
  if sup!=0 and md and g(md,"GetType")==1:
    try:
      mp=cast(ext.CreateMassProperty2(),"IMassProperty2"); mp.UseSystemUnits=True; mp.IncludeHiddenBodiesOrComponents=True
      mp.SelectedItems=VARIANT(pythoncom.VT_ARRAY|pythoncom.VT_DISPATCH,[c]); mp.Recalculate()
      r.update(mass_kg=mp.Mass,com_m=list(mp.CenterOfMass),I_com=list(mp.GetMomentOfInertia(0)),density=mp.Density,volume_m3=mp.Volume)
      r["material"]=list(cast(md,"IPartDoc").GetMaterialPropertyName2(c.ReferencedConfiguration))
    except Exception as e: r["mp_err"]=str(e)
  out.append(r)
json.dump({"config":"Preload","assembly":asmrec,"components":out,"whats_wrong":whats_wrong(doc)},open(r"C:\PX2work\run\CAD.scratch\cad01_preload_raw.json","w"),indent=1,default=str)
''' + MESH_BLOCK

STEP_5_CLOSE_NO_SAVE_AND_VERIFY = r'''
import json
def g(o,n):
  v=getattr(o,n); return v() if callable(v) else v
swApp.CloseAllDocuments(True)          # discards the Preload re-solve: nothing is saved
p=r"C:\Users\gabri\OneDrive\PX2\Assemblies\PX2.SLDASM"
doc,err,warn=swApp.OpenDoc6(p,2,1,"",0,0); doc=active_doc()
print("err",err,warn,doc.ConfigurationManager.ActiveConfiguration.Name,"dirty",g(doc,"GetSaveFlag"),"ww",whats_wrong(doc))
L=json.load(open(r"C:\PX2work\run\CAD.scratch\cad01_load_raw.json"))
T0={c["name"]:c["T"] for c in L["components"]}
mx=0;n=0
for c in components():
  try: t=list(c.Transform2.ArrayData)[:12]
  except Exception: continue
  if T0.get(c.Name2): mx=max(mx,max(abs(a-b) for a,b in zip(t,T0[c.Name2]))); n+=1
print("compared",n,"max |dT|",mx)
'''

STEP_6_LANDMARKS = r'''
import json
cs={c.Name2:c for c in components()}
lm={"nut pivot":"A. Slider-1/NutV2-1","trigger pivot":"A. Slider-1/TriggerLeft-1",
    "lever pivot":"A. Arm-1/PlateArm-1","sear pivot":"A. Slider-1/Sear-1"}
res={k:cylinders(cs[cn]) for k,cn in lm.items()}
json.dump(res,open(r"C:\PX2work\run\CAD.scratch\cad01_landmark_cyls.json","w"),default=str)
'''

# Mate graph of every assembly document (walks MateGroup and its folders; InPlace mates have no IMate2).
STEP_7_MATEGRAPH = r'''
import json
def g(o,n):
  v=getattr(o,n); return v() if callable(v) else v
res={}; top=active_doc(); asmdocs={"PX2":top}
for c in components():
  md=g(c,"GetModelDoc2")
  if md and g(md,"GetType")==2:
    md=cast(md,"IModelDoc2"); asmdocs.setdefault(md.GetTitle(),md)
def walk(f,out,folder=""):
  sub=f.GetFirstSubFeature()
  while sub:
    sub=cast(sub,"IFeature"); tn=sub.GetTypeName2()
    if tn=="FtrFolder": walk(sub,out,sub.Name)
    else:
      rec={"mate":sub.Name,"type":tn,"suppressed":bool(sub.IsSuppressed()),"folder":folder,"comps":[]}
      try:
        m=cast(sub.GetSpecificFeature2(),"IMate2")
        rec["mtype"]=m.Type; rec["align"]=m.Alignment
        for i in range(m.GetMateEntityCount()):
          e=cast(m.MateEntity(i),"IMateEntity2"); rc=e.ReferenceComponent
          rec["comps"].append(cast(rc,"IComponent2").Name2 if rc else None)
      except Exception as ex: rec["err"]=str(ex)[:80]
      out.append(rec)
    sub=sub.GetNextSubFeature()
for t,d in asmdocs.items():
  out=[]; f=d.FirstFeature()
  while f:
    f=cast(f,"IFeature")
    if f.GetTypeName2()=="MateGroup": walk(f,out)
    f=f.GetNextFeature()
  res[t]=out
json.dump(res,open(r"C:\PX2work\run\CAD.scratch\cad01_mategraph.json","w"),indent=1)
'''
