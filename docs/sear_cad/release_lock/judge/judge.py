"""Judge: release margins over the 300 Wide builds. dips = computed (exact kinematics); lock lines = hand formula; mu = handbook."""
import json, math, os
import numpy as np
RP=1.5; SPR=69.0; NREL=606.0   # pivot radius mm; sear+trigger spring torque N.mm (handoff 36-45 + ~24); contact force at the dip N
def load(name):
    f=f"v_{name}.json"
    if not os.path.exists(f): return None
    r=json.load(open(f))[1:]; return np.array([x["dip"] for x in r]), np.array([x["R"] for x in r])
def lock(R, mu_c, mu_p, rho=None, mu_j=None):
    psi=math.atan(mu_c)
    if rho is not None: psi=min(psi, math.asin(rho*math.sin(math.atan(mu_j))))
    return np.degrees(psi+np.arcsin(RP*math.sin(math.atan(mu_p))/R)+np.arcsin(SPR/(NREL*R)))
COND=[("dry 0.30 / pivot 0.30",0.30,0.30),("dry 0.45 / pivot 0.30",0.45,0.30),("dry 0.60 / pivot 0.30",0.60,0.30),("greased 0.15 / 0.15",0.15,0.15)]
DES=[("Today: fixed O3 dowel (slides)","base",None),("Runner-up: O3 sleeve on O1.5 pin","base",0.5),("CHOSEN: O4 sleeve on O1.5 pin","o4",0.375),
     ("O4 sleeve, greased pivot (0.15)","o4",0.375),("Carbon: pivot moved 3.2 mm (slides)","carbon_pivot",None),("Carbon: O4 dowel +0.5 (slides)","carbon_o4",None),("O4 sleeve + 0.3 to edge","o4e3",0.375)]
out={}
if __name__=="__main__":
    base=load("base")
    for nm,key,rho in DES:
        v=load(key)
        if v is None: print(nm,"missing"); continue
        d,R=v; row={"dip_min":float(d.min()),"dip_med":float(np.median(d)),"dip_max":float(d.max())}
        s="%-38s dip min %.2f med %.2f max %.2f |"%(nm,d.min(),np.median(d),d.max())
        for cn,mu,mp in COND:
            if "greased pivot" in nm and mp>0.15: mp=0.15
            L=lock(R,mu,mp,rho,mu); m=d-L; row[cn]={"margin_min":float(m.min()),"locked":int((m<=0).sum()),"lock_med":float(np.median(L))}
            s+=" %s: %+.1f (%d)"%(cn.split(" /")[0],m.min(),(m<=0).sum())
        print(s); out[nm]=row
    # roller in service: nut contact dry at any mu, journal and pivot greased 0.15
    for key,rho in (("base",0.5),("o4",0.375)):
        v=load(key)
        if v: d,R=v; m=d-lock(R,0.6,0.15,rho,0.15); print("service (contact dry, journal+pivot greased .15)",key,rho,"margin min %.1f"%m.min()); out[f"service_{key}"]=float(m.min())
    if base:
        d,R=base; print("\ncurrent design: builds of 300 statically locked (contact mu rows, pivot mu cols)")
        mps=(0.0,0.10,0.15,0.30,0.45); tab={}
        print("mu\\mup "+" ".join("%5.2f"%p for p in mps))
        for mu in (0.10,0.15,0.20,0.22,0.25,0.30,0.38,0.45,0.60):
            c=[int((d-lock(R,mu,p)<=0).sum()) for p in mps]; tab[mu]=c; print("%5.2f  "%mu+" ".join("%5d"%x for x in c))
        c0=int((d<=math.degrees(math.atan(0.30))).sum()); print("card criterion (contact only, no pivot, no springs) mu .30:",c0,"of",len(d))
        out["lock_table"]={"pivot_mu":mps,"rows":tab,"card_criterion_mu030":c0}
        # limits
        for lab,mp,rho in (("slide, greased pivot .15",0.15,None),("slide, dry pivot .30",0.30,None),("O3 sleeve, dry pivot",0.30,0.5),("O3 sleeve, greased pivot",0.15,0.5)):
            lo,hi=0,2.0
            for _ in range(40):
                m_=(lo+hi)/2
                if (d-lock(R,m_,mp,rho,m_)).min()>0: lo=m_
                else: hi=m_
            print("static-safe limit",lab,"mu < %.2f"%lo); out["limit "+lab]=lo
    v=load("o4")
    if v:
        d,R=v
        for lab,mp in (("O4 sleeve, dry pivot",0.30),("O4 sleeve, greased pivot",0.15)):
            lo,hi=0,3.0
            for _ in range(40):
                m_=(lo+hi)/2
                if (d-lock(R,m_,mp,0.375,m_)).min()>0: lo=m_
                else: hi=m_
            print("static-safe limit",lab,"journal mu < %.2f"%lo); out["limit "+lab]=lo
    json.dump(out,open("judge.json","w"),indent=1)
