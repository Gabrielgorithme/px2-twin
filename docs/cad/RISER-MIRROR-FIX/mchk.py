exec(open(r"C:\PX2work\cad_scratch\limb_display\rebuild.py").read().replace("DOWEL is None","True"))
import hashlib
def same(x,y): return all(x[k]==y[k] for k in ("type","align","sup","dist")) and [e[0] for e in x["ents"]]==[e[0] for e in y["ents"]]
def check(path, rounds=2):
    d = open_doc(path)
    for r in range(rounds):
        for c in ("Load","Preload"):
            t=time.time(); d.ShowConfiguration2(c); d.EditRebuild3()
            P=plc(d); M=matedump(d); A=R["today"+c]
            print(os.path.basename(path),r,c,"parts",len(P),"moved",diff(P,R["today"+c+"_p"]),"mates",len(M),len(A),"differ",[k for k in A if k not in M or not same(M[k],A[k])],[k for k in M if k not in A],"wrong",whats_wrong(d),"err",[k for k in M if M[k]["err"]],round(time.time()-t,1),"s")
    d.ShowConfiguration2("Load"); swApp.CloseDoc(d.GetTitle())
