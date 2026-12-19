import json, math, sys
import numpy as np
from fast import K, R, base, mir
import chk1, hold_twin as H
rng=np.random.default_rng(H.MC_SEED); SM=[chk1.sample(rng,chk1.BANDS["wide"]) for _ in range(500)]
sp0,dj0,nut,dc0=base(); k=K(nut)
mx=lambda v: np.array([-v[0],v[1]])
dc_nom=dc0-mx(SM[0]["tol_nose_dowel_B"])
N0=np.array(dj0["pivots_sim"]["nut"])-mx(SM[0]["_piv"]["nut"]); S0=np.array(dj0["pivots_sim"]["sear"])-mx(SM[0]["_piv"]["sear"])
AL=2.8
L=k.state(AL,dc_nom,S0,N0,1.5); m0,_=k.dip(dc_nom,S0,N0,1.5)
tL=R(L["th"])@(m0["cl"]-L["cl"]); tL/=np.linalg.norm(tL)   # along the nut face, towards the catch edge (world, latched)
nL=L["n"]; DL=L["D"]
print("latched: D",DL.round(3),"n",nL.round(3),"t",tL.round(3))
def variant(name, ds=0.0, r=1.5, dS=(0,0), dn=0.0, builds=()):
    """ds: dowel moved along the face towards the edge (mm) at the latched pose; r: dowel radius (latched contact point kept);
    dS: sear pivot moved (sim x,y), the dowel kept where it is in the world at latch; dn: dowel moved along the latched normal."""
    Dw=DL+ds*tL+(r-1.5+dn)*nL
    res=[]
    for b in (None,)+tuple(builds):
        S=S0+np.array(dS); N=N0.copy(); dc=R(-AL)@(Dw-S)
        if b is not None:
            s=SM[b]; dc=dc+mx(s["tol_nose_dowel_B"]); S=S+mx(s["_piv"]["sear"]); N=N+mx(s["_piv"]["nut"])
        m,_=k.dip(dc,S,N,r); Lt=k.state(AL,dc,S,N,r)
        res.append(dict(build=b,dip=m["push"],lever=m["lever"],farm=m["farm"],R=m["R"],al=m["al"],th=m["th"],
                        latched_push=Lt["push"],latched_nut=Lt["th"],overlap=float(np.linalg.norm(Lt["cl"]-m["cl"])),Rd=float(np.linalg.norm(dc))))
    a=res[0]
    print("%-34s dip %5.2f (worst of builds %5.2f) | lever %.2f farm %.2f | latched push %.1f nut %.2f overlap %.2f | release sear %.1f nut %.2f | |SD| %.2f"%(
        name,a["dip"],min(x["dip"] for x in res),abs(a["lever"]),a["farm"],a["latched_push"],a["latched_nut"],a["overlap"],a["al"],a["th"],a["Rd"]))
    return res
W=tuple(int(x) for x in sys.argv[1].split(",")) if len(sys.argv)>1 else (96,154,12)
out={}
out["base"]=variant("baseline",builds=W)
for ds in (0.1,0.2,0.3,0.4,0.5,0.6,0.8): out[f"ds{ds}"]=variant(f"dowel +{ds} toward edge",ds=ds,builds=W)
for r in (1.0,1.25,2.0,2.5,3.0): out[f"r{r}"]=variant(f"dowel O{2*r:g} (same latched contact)",r=r,builds=W)
for dS in ((0.3,0),(0.5,0),(1.0,0),(-0.5,0),(0,0.5),(0,1.0),(0,-0.5),(0.5,0.5),(1.0,1.0)): out[f"S{dS}"]=variant(f"sear pivot moved {dS}",dS=dS,builds=W)
out["combo1"]=variant("dowel +0.3 edge & O4",ds=0.3,r=2.0,builds=W)
out["combo2"]=variant("pivot (0.5,0.5) & dowel +0.3",ds=0.3,dS=(0.5,0.5),builds=W)
json.dump(out,open("ideas.json","w"),indent=1,default=float)
