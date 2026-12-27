exec(open(r"C:\PX2work\cad_scratch\limb_display\mchk.py").read())
def pstate(d):
    t={}
    for x in components(d):
        a=cast(x.Transform2,"IMathTransform").ArrayData if x.Transform2 is not None else None
        t[x.Name2]=[x.GetSuppression2(), x.Visible, x.ReferencedConfiguration, [round(v,8) for v in a[:12]] if a else None]
    m={}
    for f in matefeats(d): m[f.Name]=[bool(f.IsSuppressed()), f.GetErrorCode2()[0]]
    return dict(comps=t, mates=m, wrong=[str(w) for w in (whats_wrong(d) or [])])
def handle(d): return [c for c in components(d) if c.Name2=="A. Handles-1"][0]
def four(d):
    o={}; c0=cfgname(d); h0=handle(d).ReferencedConfiguration
    for c in ("Load","Preload"):
        d.ShowConfiguration2(c)
        for h in ("Down","Folded"):
            x=handle(d); was=x.ReferencedConfiguration
            if was!=h: x.ReferencedConfiguration=h
            d.EditRebuild3(); o[c+"/"+h]=pstate(d)
            if was!=h: handle(d).ReferencedConfiguration=was
        d.EditRebuild3()
    d.ShowConfiguration2(c0); o["start"]=[c0,h0]; return o
def cmpf(a,b,ren=lambda s:s):
    for k in a:
        if k=="start": print(k,a[k],b[k]); continue
        A,B=a[k],b[k]; bc=B["comps"]
        mv=[]
        for n,v in A["comps"].items():
            w=bc.get(ren(n))
            if w is None: mv.append((n,"missing")); continue
            if v[:2]+[v[2]]!=w[:2]+[w[2]]: mv.append((n,v[:3],w[:3]))
            if v[3] and w[3]:
                q=max(abs(i-j) for i,j in zip(v[3][9:],w[3][9:]))*1e3; r=max(abs(i-j) for i,j in zip(v[3][:9],w[3][:9]))
                if q>1e-3 or r>1e-6: mv.append((n,round(q,4),r))
        print(k,"parts",len(A["comps"]),len(bc),"different",len(mv),mv[:8],"mates",len(A["mates"]),len(B["mates"]),[x for x in A["mates"] if A["mates"][x]!=B["mates"].get(x)][:8],"wrong",A["wrong"][:4],B["wrong"][:4])
