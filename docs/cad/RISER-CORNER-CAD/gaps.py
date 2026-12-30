"""Gaps round the window corner in PX2, old and new, Load and Preload, folding handle down and folded. Read only, nothing saved."""
# runs inside SolidWorks (sw_run_script): state["g_root"] = the CAD folder, state["g_out"] = the output file. Closes every document: run it with none open.
swApp.CloseAllDocuments(True)
ROOT=state["g_root"]; OUT=state["g_out"]
A=open_doc(ROOT+"/Assemblies/PX2.SLDASM",readonly=True)
out={"root":ROOT,"outside":[x.GetPathName() for x in docs() if not x.GetPathName().replace("\\","/").lower().startswith(ROOT.lower())]}
assert not out["outside"], out["outside"][:5]
LO,HI=(-299.0,13.0,14.0),(-278.0,37.0,33.0)
def wbox(c,f):
    b=f.GetBox(); T=cast(c.Transform2,"IMathTransform").ArrayData; P=[]
    for i in range(8):
        p=[b[(i>>k&1)*3+k] for k in range(3)]
        P.append([(p[0]*T[j]+p[1]*T[3+j]+p[2]*T[6+j]+T[9+j])*1e3 for j in range(3)])
    return [min(q[k] for q in P) for k in range(3)]+[max(q[k] for q in P) for k in range(3)]
def corner_faces(c,s):
    o=[]
    for b in c.GetBodies3(0)[0]:
        for f in cast(b,"IBody2").GetFaces():
            f=cast(f,"IFace2"); w=wbox(c,f)
            y=sorted((s*w[1],s*w[4]))
            if w[0]>LO[0] and w[3]<HI[0] and y[0]>LO[1] and y[1]<HI[1]: o.append(f)
    return o
hs=comp("A. Handles-1")
for cfg in ("Load","Preload"):
    A.ShowConfiguration2(cfg); A.EditRebuild3()
    for pos in ("Down","Folded"):
        h=comp("A. Handles-1")
        if h.ReferencedConfiguration!=pos: h.ReferencedConfiguration=pos; A.EditRebuild3()
        assert comp("A. Handles-1").ReferencedConfiguration==pos
        key=cfg+", handle "+pos; r=out[key]={"places":{k:[round(x,9) for x in v] for k,v in snapshot_positions(A).items()},"parts":len(comps(A,resolved_only=True)),"errors":[e for e in whats_wrong(A)] and len(whats_wrong(A))}
        for n,s in (("A. Riser-1/RiserLeft-1",1),("A. Riser-1/RiserRight-1",-1)):
            c=comp(n); fs=corner_faces(c,s); rows={}
            lim=[LO[0]/1e3,(LO[1] if s>0 else -HI[1])/1e3,LO[2]/1e3,HI[0]/1e3,(HI[1] if s>0 else -LO[1])/1e3,HI[2]/1e3]
            near=[]
            for q in comps(A):
                if q.Name2==c.Name2 or q.GetSuppression2() not in(2,3) or q.GetChildren(): continue
                b=q.GetBox(False,False)
                if b and all(lim[i]-.012<=b[i+3] and b[i]-.012<=lim[i+3] for i in range(3)): near.append(q)
            for q in near:
                best=None
                for f in fs:
                    d=A.ClosestDistance(f,q)
                    if d[0]>=0 and (best is None or d[0]*1e3<best[0]): best=[round(d[0]*1e3,4),[round(v*1e3,2) for v in d[1]],[round(v*1e3,2) for v in d[2]]]
                rows[q.Name2.split("-1/",1)[-1] if False else q.Name2]=best
            r[n.split("/")[-1]]={"faces":len(fs),"gaps":dict(sorted(rows.items(),key=lambda t:(t[1] is None,(t[1] or [9e9])[0]))),"whole":{k["b"]:k["distance_mm"] for k in clearances(A,c,[q for q in near],limit=60)}}
json.dump(out,open(OUT,"w"),indent=1)
for k,v in out.items():
    if isinstance(v,dict):
        for n in ("RiserLeft-1","RiserRight-1"): print(k,n,v["errors"],v[n]["faces"],[(a,b[0] if b else None) for a,b in list(v[n]["gaps"].items())[:9]])
swApp.CloseAllDocuments(True)
