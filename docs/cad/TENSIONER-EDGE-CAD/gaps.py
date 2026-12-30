"""Gaps round the Tensioner's low rear corner in PX2 (state['g_root']), Load and Preload, handle down and folded. Read only."""
# runs inside SolidWorks (sw_run_script): state["g_root"] = the CAD folder, state["g_out"] = the output file. Closes every document at the end: run it with none open.
ROOT=state["g_root"]; A=open_doc(ROOT+"/Assemblies/PX2.SLDASM",readonly=True)
out={"outside":[x.GetPathName() for x in docs() if not x.GetPathName().replace("\\","/").lower().startswith(ROOT.lower())]}; assert not out["outside"],out["outside"][:5]
def low_faces(c):
    o=[]
    for f in bodies(c)[0].GetFaces():
        f=cast(f,"IFace2"); b=[v*1e3 for v in f.GetBox()]; z=sorted((abs(b[2]),abs(b[5])))
        if b[3]<38 and b[0]>16 and b[1]<-5 and z[1]>9 and not(b[4]>-0.5 and b[1]<-13): o.append(f)
        elif b[3]<32 and b[0]>20 and z[1]<22 and b[1]<-5: o.append(f)
    return o
for cfg in ("Load","Preload"):
    A.ShowConfiguration2(cfg); A.EditRebuild3()
    for pos in ("Down","Folded"):
        h=comp("A. Handles-1")
        if h.ReferencedConfiguration!=pos: h.ReferencedConfiguration=pos; A.EditRebuild3()
        assert comp("A. Handles-1").ReferencedConfiguration==pos
        T=comp("A. Handles-1/Tensioner-1"); tb=T.GetBox(False,False); fs=low_faces(T); r={}
        lim=[tb[0],tb[1],tb[2],-.200,tb[4],tb[5]]
        for q in comps(A):
            if q.Name2==T.Name2 or q.GetSuppression2() not in (2,3) or q.GetChildren(): continue
            b=q.GetBox(False,False)
            if not b or not all(lim[i]-.006<=b[i+3] and b[i]-.006<=lim[i+3] for i in range(3)): continue
            best=None
            for f in fs:
                d=A.ClosestDistance(f,q)
                if d[0]>=0 and (best is None or d[0]*1e3<best[0]): best=[round(d[0]*1e3,3),[round(v*1e3,2) for v in d[1]]]
            r[q.Name2]=best
        key=cfg+"/"+pos; out[key]=dict(errors=len(whats_wrong(A)),faces=len(fs),gaps=r,place=[round(v,9) for v in cast(T.Transform2,"IMathTransform").ArrayData[:12]],parts=len(comps(A,resolved_only=True)))
        print(key,out[key]["errors"],len(fs),out[key]["parts"],sorted([(v[0],k.split("/")[-1],v[1]) for k,v in r.items() if v and v[0]<4])[:14])
json.dump(out,open(state["g_out"],"w"),indent=1); swApp.CloseAllDocuments(True); print(len(docs()))
