"""Judge: exact dips over the 300 Wide builds for one variant. usage: jcalc.py name ds r dSx dSy [dn]"""
import json, math, sys
import numpy as np
from fast import K, R, base
import chk1, hold_twin as H
name=sys.argv[1]; ds=float(sys.argv[2]); r=float(sys.argv[3]); dS=np.array([float(sys.argv[4]),float(sys.argv[5])]); dn=float(sys.argv[6]) if len(sys.argv)>6 else 0.0
rng=np.random.default_rng(H.MC_SEED); SM=[chk1.sample(rng,chk1.BANDS["wide"]) for _ in range(500)]
sp0,dj0,nut,dc0=base(); k=K(nut)
mx=lambda v: np.array([-v[0],v[1]])
dc_nom=dc0-mx(SM[0]["tol_nose_dowel_B"])
N0=np.array(dj0["pivots_sim"]["nut"])-mx(SM[0]["_piv"]["nut"]); S0=np.array(dj0["pivots_sim"]["sear"])-mx(SM[0]["_piv"]["sear"])
AL=2.8
L=k.state(AL,dc_nom,S0,N0,1.5); m0,_=k.dip(dc_nom,S0,N0,1.5)
tL=R(L["th"])@(m0["cl"]-L["cl"]); tL/=np.linalg.norm(tL); nL=L["n"]; DL=L["D"]
Dw=DL+ds*tL+(r-1.5+dn)*nL
def one(b):
    S=S0+dS; N=N0.copy(); dc=R(-AL)@(Dw-S)
    if b is not None:
        s=SM[b]; dc=dc+mx(s["tol_nose_dowel_B"]); S=S+mx(s["_piv"]["sear"]); N=N+mx(s["_piv"]["nut"])
    m,_=k.dip(dc,S,N,r); Lt=k.state(AL,dc,S,N,r)
    return dict(build=b,dip=m["push"],R=m["R"],al=m["al"],th=m["th"],latched_push=Lt["push"] if Lt else None,latched_nut=Lt["th"] if Lt else None,
                overlap=float(np.linalg.norm(Lt["cl"]-m["cl"])) if Lt else None, Dn=float(np.linalg.norm(R(m["al"])@dc+S-N)))
res=[one(None)]+[one(i) for i in range(int(sys.argv[7]) if len(sys.argv)>7 else 300)]
d=np.array([x["dip"] for x in res[1:]] or [res[0]["dip"]])
print(name,"nominal dip %.2f latched push %.1f overlap %.2f R %.2f |D-N| at dip %.2f | 300: min %.2f med %.2f max %.2f argmin %d"%(res[0]["dip"],res[0]["latched_push"],res[0]["overlap"],res[0]["R"],res[0]["Dn"],d.min(),np.median(d),d.max(),int(d.argmin())))
json.dump(res,open(f"v_{name}.json","w"),indent=0,default=float)
