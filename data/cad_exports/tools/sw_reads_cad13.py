"""CAD-13 SolidWorks read (run through sw_run_script, body below as PART_READ).
Opens each changed part file read-only, writes a part-frame binary STL (mm, same writer as CAD-01) and the
mass properties, dimensions and planar/cylindrical faces to data/cad_exports/2026-12-01_CAD-13/raw/.
"""
PART_READ = r'''
import os, struct, json
OUT=r"C:\PX2work\wt\CAD\data\cad_exports\2026-12-01_CAD-13"
PARTS=[r"C:\Users\gabri\OneDrive\PX2\Components\FrontLimbHolder.SLDPRT",
       r"C:\Users\gabri\OneDrive\PX2\Components\LimbCushion.SLDPRT",
       r"C:\Users\gabri\OneDrive\PX2\Fasteners\M3\M3x8.SLDPRT"]
for p in PARTS:
  mt0=os.path.getmtime(p)
  doc,err,warn=swApp.OpenDoc6(p,1,1,"",0,0)   # read-only
  pd=as_specific(doc); name=os.path.basename(p)[:-7]
  cfg=doc.ConfigurationManager.ActiveConfiguration.Name
  bods=pd.GetBodies2(0,False); tris=[]; faces=[]
  for b in bods:
    for f in cast(b,"IBody2").GetFaces():
      f=cast(f,"IFace2"); t=f.GetTessTriangles(True)
      if t: tris.extend(t)
      s=cast(f.GetSurface(),"ISurface"); rec={"area_mm2":f.GetArea()*1e6,"box_mm":[v*1000 for v in f.GetBox()]}
      if s.IsPlane(): rec.update(type="plane",params=list(s.PlaneParams))
      elif s.IsCylinder(): rec.update(type="cyl",o_mm=[v*1000 for v in s.CylinderParams[:3]],ax=list(s.CylinderParams[3:6]),r_mm=s.CylinderParams[6]*1000)
      else: rec.update(type="other")
      faces.append(rec)
  n=len(tris)//9; fn=name.replace(" ","_")+"__"+cfg+".stl"
  with open(os.path.join(OUT,"meshes",fn),"wb") as fh:
    fh.write(b"PX2 CAD-13 part-frame mesh, mm".ljust(80,b" ")); fh.write(struct.pack("<I",n))
    for i in range(n):
      q=[v*1000.0 for v in tris[9*i:9*i+9]]
      ax,ay,az,bx,by,bz,cx,cy,cz=q
      ux,uy,uz=bx-ax,by-ay,bz-az; vx,vy,vz=cx-ax,cy-ay,cz-az
      nx,ny,nz=uy*vz-uz*vy,uz*vx-ux*vz,ux*vy-uy*vx
      L=(nx*nx+ny*ny+nz*nz)**0.5 or 1.0
      fh.write(struct.pack("<12fH",nx/L,ny/L,nz/L,*q,0))
  gm=cast(doc.Extension,"IModelDocExtension").GetMassProperties2(1,0,False)[0]  # [com xyz m, vol m3, area m2, mass kg, ...]
  dims={}
  for nm in ["D1@Sketch1","D2@Sketch1","D3@Sketch1","D4@Sketch1","D1@Boss-Extrude1","D1@Sketch4","D2@Sketch4","D1@Sketch3","D1@Cut-Extrude3","D1@Cut-Extrude1","D1@Sketch2"]:
    prm=doc.Parameter(nm)
    if prm: dims[nm]=prm.SystemValue*1000
  feats=[(f.Name,f.GetTypeName2()) for f in features(doc)]
  rec={"path":p,"config":cfg,"material":pd.GetMaterialPropertyName2(cfg,"")[0] if isinstance(pd.GetMaterialPropertyName2(cfg,""),tuple) else pd.GetMaterialPropertyName2(cfg,""),
       "volume_mm3":gm[3]*1e9,"mass_g":gm[5]*1000,"density_g_cm3":gm[5]/gm[3]/1000,"com_part_mm":[v*1000 for v in gm[0:3]],
       "dims_mm":dims,"features":feats,"faces":faces,"mesh":fn,"triangles":n}
  swApp.CloseDoc(doc.GetTitle())
  rec["mtime_before"]=mt0; rec["mtime_after"]=os.path.getmtime(p)
  json.dump(rec,open(os.path.join(OUT,"raw","part_"+name+".json"),"w"),indent=1)
  print(name,cfg,rec["material"],round(rec["volume_mm3"],3),round(rec["mass_g"],4),n,rec["mtime_before"]==rec["mtime_after"])
'''
