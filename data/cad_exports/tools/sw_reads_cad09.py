"""SolidWorks reads used by CAD-09 (run through the MCP sw_run_script, not standalone).

Kept for the record: these are the functions as run on 2026-12-01 on the MSI.
Every document was opened read-only (OpenDoc6 options 3 = Silent|ReadOnly) and
closed with CloseDoc / CloseAllDocuments(True); nothing was saved.

1. part_read(path, with_sketch, with_faces, tess): open one part file read-only and
   dump features (name, type, suppressed, error), every display dimension
   (FullName, SystemValue in m or rad), the lines and arcs of every sketch in
   sketch coordinates plus the sketch-to-model transform, and every face
   (surface type and parameters, area, box; with tess=True the tessellation
   triangle vertices). Output files: part_*.json, part2_*.json, tess_*.json,
   plate_*.json, latch_*.json in data/cad_exports/2026-12-01_CAD-09_raw/.
   Part-frame values are mapped to B with the component transforms of
   comps.json (this read) or data/cad_exports/2026-11-30_v1/transforms.json
   (CAD-01, Load pose; CAD-02 showed the Load pose unchanged to 5e-6 mm).
2. Edge treatments (latch_*.json "treatments"): for every Fillet / Chamfer /
   VarFillet / Cut feature, IFeature.GetFaces(), and for each face the faces on
   the other side of its edges (IEdge.GetTwoAdjacentFaces2).
3. Interference volumes (limbroot_interf.json, midarm_interf.json): copies of the
   component bodies (IBody2.Copy + ApplyTransform(component Transform2)),
   IBody2.Operations2(SWBODYINTERSECT = 15901), volume from GetMassProperties.
   The model is not changed. limbroot_interf boxes are in the A. Riser frame,
   midarm_interf boxes in B (PX2 Load). The "dy-0.5" rows translate the midarm
   copy by -0.5 mm in y before intersecting.
4. A. Riser mates (riser_mates.json): walk of the MateGroup with
   GetFirstSubFeature / GetNextSubFeature, IMate2 type, alignment and entities.
5. Preload string sketches (preload_string_sketches.json): PX2 read-only,
   ShowConfiguration2("Preload"), ISketch.GetSketchSegments of the Preload
   string virtual parts (points in sketch space, sketch_to_model given),
   component Transform2 in that solve; then CloseAllDocuments(True) unsaved.
6. Printed-only reads are copied in session_reads_printed.json.
"""

PART_READ_SRC = r'''
def part_read(path, with_sketch=True, with_faces=True, tess=False):
    t0=time.time()
    doc,err,warn=swApp.OpenDoc6(path,1,3,"",0,0)
    doc=cast(doc,"IModelDoc2")
    out={'path':path,'err':err,'cfg':cast(doc.GetActiveConfiguration(),"IConfiguration").Name,'features':[],'dims':{},'sketches':{},'faces':[]}
    f=cast(doc.FirstFeature(),"IFeature")
    while f:
        fd={'name':f.Name,'type':f.GetTypeName2(),'suppressed':bool(f.IsSuppressed2(1,None)[0]) if False else None}
        try:
            fd['suppressed']=bool(f.IsSuppressed())
        except Exception as e: pass
        try:
            ec=f.GetErrorCode2(); fd['err']=ec[0] if isinstance(ec,tuple) else ec
        except Exception: pass
        out['features'].append(fd)
        dd=f.GetFirstDisplayDimension()
        while dd:
            dd=cast(dd,"IDisplayDimension"); dm=cast(dd.GetDimension2(0),"IDimension")
            try: out['dims'][dm.FullName]={'v':dm.GetSystemValue3(1,None)[0] if False else dm.SystemValue,'feat':f.Name,'driven':dm.DrivenState}
            except Exception as e: out['dims'][str(dm.FullName)]={'err':str(e)}
            dd=f.GetNextDisplayDimension(dd)
        if with_sketch and f.GetTypeName2() in ('ProfileFeature','3DProfileFeature'):
            sk=cast(f.GetSpecificFeature2(),"ISketch")
            xa=list(cast(sk.ModelToSketchTransform.Inverse(),"IMathTransform").ArrayData)
            segs=[]
            for s in (sk.GetSketchSegments() or []):
                s=cast(s,"ISketchSegment"); st=s.GetType(); sd={'name':s.GetName(),'type':st,'constr':s.ConstructionGeometry,'len':s.GetLength()*1000}
                try:
                    if st==0:
                        l=cast(s,"ISketchLine"); a=cast(l.GetStartPoint2(),"ISketchPoint"); b=cast(l.GetEndPoint2(),"ISketchPoint")
                        sd['p0']=[a.X*1000,a.Y*1000]; sd['p1']=[b.X*1000,b.Y*1000]
                    elif st==1:
                        a_=cast(s,"ISketchArc"); a=cast(a_.GetStartPoint2(),"ISketchPoint"); b=cast(a_.GetEndPoint2(),"ISketchPoint"); c=cast(a_.GetCenterPoint2(),"ISketchPoint")
                        sd['p0']=[a.X*1000,a.Y*1000]; sd['p1']=[b.X*1000,b.Y*1000]; sd['c']=[c.X*1000,c.Y*1000]; sd['r']=a_.GetRadius()*1000; sd['dir']=a_.GetRotationDir()
                except Exception as e: sd['e']=str(e)
                segs.append(sd)
            out['sketches'][f.Name]={'sketch_to_model':xa,'segs':segs}
        f=cast(f.GetNextFeature(),"IFeature") if f.GetNextFeature() else None
    if with_faces:
        pd=cast(doc,"IPartDoc")
        for b in (pd.GetBodies2(0,True) or []):
            b=cast(b,"IBody2")
            for fc in b.GetFaces() or []:
                fc=cast(fc,"IFace2"); s=cast(fc.GetSurface(),"ISurface")
                d={'area':fc.GetArea()*1e6,'box':[v*1000 for v in fc.GetBox()]}
                if s.IsPlane(): pp=s.PlaneParams; d['type']='plane'; d['n']=list(pp[0:3]); d['p']=[v*1000 for v in pp[3:6]]
                elif s.IsCylinder(): cp=s.CylinderParams; d['type']='cyl'; d['o']=[v*1000 for v in cp[0:3]]; d['ax']=list(cp[3:6]); d['r']=cp[6]*1000
                elif s.IsCone(): cp=s.ConeParams; d['type']='cone'; d['o']=[v*1000 for v in cp[0:3]]; d['ax']=list(cp[3:6]); d['r']=cp[6]*1000; d['ha']=math.degrees(cp[7])
                elif s.IsTorus(): cp=s.TorusParams; d['type']='torus'; d['o']=[v*1000 for v in cp[0:3]]; d['ax']=list(cp[3:6]); d['R']=cp[6]*1000; d['r']=cp[7]*1000
                else: d['type']='other%d'%s.Identity()
                if tess:
                    tr=fc.GetTessTriangles(True)
                    if tr:
                        tr=list(tr); d['pts']=[[round(tr[i]*1000,4),round(tr[i+1]*1000,4),round(tr[i+2]*1000,4)] for i in range(0,len(tr),3)]
                out['faces'].append(d)
    out['t']=time.time()-t0
    return doc,out
'''
