import json, math, sys
import numpy as np
from fast import K, R, base, mir, load
import chk1, hold_twin as H
rng=np.random.default_rng(H.MC_SEED); SM=[chk1.sample(rng,chk1.BANDS["wide"]) for _ in range(500)]
sp0,dj0,nut,dc0=base(); k=K(nut)
mx=lambda v: np.array([-v[0],v[1]])
dc_nom=dc0-mx(SM[0]["tol_nose_dowel_B"])
N_nom=np.array(dj0["pivots_sim"]["nut"])-mx(SM[0]["_piv"]["nut"]); S_nom=np.array(dj0["pivots_sim"]["sear"])-mx(SM[0]["_piv"]["sear"])
print("nominal: dowel c rel sear (sim)",dc_nom.round(4),"|SD|",np.linalg.norm(dc_nom).round(3),"N",N_nom.round(4),"S",S_nom.round(4))
def build(i):
    s=SM[i]; return dc_nom+mx(s["tol_nose_dowel_B"]), S_nom+mx(s["_piv"]["sear"]), N_nom+mx(s["_piv"]["nut"])
def dip(i=None, ddc=(0,0), dS=(0,0), r=1.5, dc=None):
    if i is None: d,S,N=dc_nom.copy(),S_nom.copy(),N_nom.copy()
    else: d,S,N=build(i)
    if dc is not None: d=np.array(dc)+(d-dc_nom)
    m,_=k.dip(d+np.array(ddc),S+np.array(dS),N,r); return m
out={}
m=dip(); L=k.state(2.8,dc_nom,S_nom,N_nom,1.5)
# face end = contact local point at dip; overlap = distance along nut face between latched contact and dip contact
ov=float(np.linalg.norm(L["cl"]-m["cl"]))
print("nominal dip %.2f at sear %.2f nut %.2f lever %.3f farm %.3f R %.3f | latched(2.8): nut %.2f push %.1f overlap %.3f mm"%(m["push"],m["al"],m["th"],m["lever"],m["farm"],m["R"],L["th"],L["push"],ov))
out["nominal"]={"dip":m["push"],"lever":m["lever"],"farm":m["farm"],"R":m["R"],"latched_push":L["push"],"overlap":ov,"nut_latched":L["th"],"nut_rel":m["th"]}
n=int(sys.argv[1]) if len(sys.argv)>1 else 300
d=np.array([dip(i)["push"] for i in range(n)])
out["mc"]={"n":n,"dips":d.round(3).tolist()}
print("MC exact dips n=%d: min %.2f p1 %.2f p5 %.2f median %.2f max %.2f | argmin %s"%(n,d.min(),np.percentile(d,1),np.percentile(d,5),np.median(d),d.max(),np.argsort(d)[:8]))
for thr,lab in ((16.70,"mu .30 contact only"),(18.4,"mu .30 + pivot .10"),(19.6,"mu.30 + pivot .10 + springs"),(21.8,"mu .30 + pivot .30"),(11.07,"mu .15 both"),(12.3,"mu .15 both + springs"),(24.2,"mu .45 contact only"),(31.0,"mu .6 contact only"),(14.0,"mu .25"),(20.8,"mu .38")):
    print("  below %.2f (%s): %d of %d"%(thr,lab,(d<thr).sum(),n))
json.dump(out,open("study_mc.json","w"),indent=1)
