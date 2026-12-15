"""BOW-CAD: split the LimbClamp R0.5 corner into zones from a cached tools/fe result (no solve).

    python docs/bow_cad/clamp_r05_zones.py <fe key>   (prints one JSON line per zone)
"""
import sys, json, numpy as np
sys.path.insert(0,'.')
from tools import fe
from docs.fe.crosscheck import bow_geom as BG
key=sys.argv[1]
r=fe.load(key)
f=r.fields(); X,vm=f["nodes"],f["vm"]; body=f["body"]
m0=np.zeros(len(X),bool); m0[np.unique(f["tets"][body==0])]=True
loc=(X-BG.T_CLAMP)@BG.R_CLAMP.T; rr=np.hypot(loc[:,0]-10.0,loc[:,1]+7.75)
s=f["stress"]
def p13(m):
    q=s[m]; S=np.stack([np.stack([q[:,0],q[:,3],q[:,5]],-1),np.stack([q[:,3],q[:,1],q[:,4]],-1),np.stack([q[:,5],q[:,4],q[:,2]],-1)],1)
    return np.linalg.eigvalsh(S)
cp=f.get("cpress")
zones={"fillet z -9.52..-8.95 (surface band r<3.3)":m0&(loc[:,2]>-9.52)&(loc[:,2]<-8.95)&(rr<3.3)&(rr>2.4),
 "pin-end contact edge z -9.9..-9.52":m0&(loc[:,2]>-9.9)&(loc[:,2]<=-9.52)&(rr<3.4),
 "bore wall z -17..-9.9":m0&(loc[:,2]>-16.5)&(loc[:,2]<=-9.9)&(rr<3.4),
 "floor face z>-9.05 r<2.6":m0&(loc[:,2]>-9.05)&(loc[:,2]<-8.9)&(rr<2.6)}
out={}
for k,m in zones.items():
    ev=p13(m); i=int(np.argmax(np.where(m,vm,-1))); j=int(np.argmax(ev[:,2]))
    idx=np.where(m)[0]
    e=dict(n=int(m.sum()),vm_max=round(float(vm[i]),1),vm_at=[round(float(v),3) for v in loc[i]],r_vm=round(float(rr[i]),3),
           p1_max=round(float(ev[j,2]),1),p1_at=[round(float(v),3) for v in loc[idx[j]]],r_p1=round(float(rr[idx[j]]),3),
           p3_min=round(float(ev[:,0].min()),1))
    if cp is not None:
        c=np.where(m&np.isfinite(cp),cp,-1); e["cpress_max"]=round(float(c.max()),1)
    if "peeq" in f: e["peeq_max"]=round(float(np.max(np.where(m,f["peeq"],0))),5)
    out[k]=e; print(k,json.dumps(e))
