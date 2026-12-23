import win32com.client as wc,sys,json,os,time,datetime
from win32com.client import gencache
M=gencache.EnsureModule('{83A33D31-27C5-11CE-BFD4-00400513BB57}',0,33,0)
T=lambda o,n: None if o is None else getattr(M,n)(getattr(o,'_oleobj_',o))
app=T(wc.GetActiveObject('SldWorks.Application'),'ISldWorks')
root,out=sys.argv[1],sys.argv[2]; pat=sys.argv[3].lower().split(',') if len(sys.argv)>3 else None
files=[os.path.join(r,f) for r,_,fs in os.walk(root) for f in fs if f.lower().endswith('.sldprt')]
if pat: files=[f for f in files if any(p==os.path.basename(f).lower()[:-7] for p in pat)]
res=json.load(open(out)) if os.path.exists(out) else {}
def dims(f):
    L=[]; dd=f.GetFirstDisplayDimension(); g=0
    while dd is not None and g<400:
        g+=1; D=T(dd,'IDisplayDimension'); d=T(D.GetDimension2(0),'IDimension')
        L.append((d.FullName.split('@')[0],d.SystemValue,D.Type2,d.DrivenState)); dd=f.GetNextDisplayDimension(dd)
    return L
app.DocumentVisible(False,1)
try:
  for p in files:
    k=os.path.relpath(p,root).replace('\\','/')
    if k in res and 'err' not in res[k]: continue
    t=time.time(); title=None
    try:
        r=app.OpenDoc6(p,1,1|2,'',0,0); d=r[0] if isinstance(r,tuple) else r
        d=T(d,'IModelDoc2'); title=d.GetTitle()
        sk=[]; seen=set()
        def rec(f,sub):
            while f is not None:
                F=T(f,'IFeature'); ty=F.GetTypeName2(); nm=F.Name
                if ty in('ProfileFeature','3DProfileFeature') and nm not in seen:
                    seen.add(nm); s=T(F.GetSpecificFeature2(),'ISketch')
                    segs=s.GetSketchSegments() or (); kinds=[T(q,'ISketchSegment').GetType() for q in segs]
                    sk.append(dict(n=nm,st=s.GetConstrainedStatus(),seg=len(segs),spl=kinds.count(3),dims=dims(F),made=str(F.DateCreated),mod=str(F.DateModified),sup=bool(F.IsSuppressed())))
                if not sub: rec(F.GetFirstSubFeature(),True)
                f=F.GetNextSubFeature() if sub else F.GetNextFeature()
        rec(d.FirstFeature(),False)
        res[k]=dict(sk=sk,s=round(time.time()-t,1))
    except Exception as e: res[k]=dict(err=repr(e)[:200])
    finally:
        if title: app.CloseDoc(title)
    json.dump(res,open(out,'w')); print(k,res[k].get('s'),len(res[k].get('sk',[])),res[k].get('err',''),flush=True)
finally: app.DocumentVisible(True,1)
