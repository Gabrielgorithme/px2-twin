import json, math, sys
import numpy as np
import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt
D="C:/PX2work/wt2/w3/audit_out/sear_cad/diag/spec/"
J="C:/PX2work/wt2/w3/scratch/s5/"
def load(tag,design="l2cad_v-0.52_c2.8_s-14.0"):
    sp=json.load(open(D+f"{design}_4140_517_{tag}.json"))
    dj=json.load(open(J+f"diag_jam_{tag}_{design}.json"))
    return sp,dj
def rot(P,deg):
    c,s=math.cos(math.radians(deg)),math.sin(math.radians(deg)); P=np.asarray(P,float)
    return np.c_[c*P[:,0]-s*P[:,1], s*P[:,0]+c*P[:,1]]
if __name__=="__main__":
    sp,dj=load("f154")
    print(sp.keys()); print(sp["pivots_B"]); pr=sp["profiles_rel_B"]; print({k:(len(v), np.shape(v[0])) for k,v in pr.items()})
    print({k:v for k,v in sp["parameters"].items() if "ns_" in k or "dowel" in k or "nose" in k or k in("edge_break_mm",)})
    print(sp.get("sear_bush"))
    piv=dj["pivots_sim"]; pose=dj["stuck_pose"]
    mir=lambda R: np.c_[-np.asarray(R,float)[:,0], np.asarray(R,float)[:,1]]
    fig,ax=plt.subplots(figsize=(9,9))
    nut=rot(mir(pr["nut"]),pose["nut"])+piv["nut"]; ax.plot(*np.r_[nut,nut[:1]].T,'k-',lw=1,label="nut")
    for i,r in enumerate(pr["sear_vs_nut"]):
        q=rot(mir(r),pose["sear"])+piv["sear"]; ax.plot(*np.r_[q,q[:1]].T,'-',lw=1,label=f"sear_vs_nut[{i}]")
    q=rot(mir(pr["sear"]),pose["sear"])+piv["sear"]; ax.plot(*np.r_[q,q[:1]].T,':',color='gray',lw=.8)
    ct=dj["probe"]["nut+0.3"]["nut->sear"]; ax.plot(ct["x"],ct["y"],'r*',ms=14)
    ax.plot(*piv["sear"],'b+',ms=12); ax.plot(*piv["nut"],'k+',ms=12)
    ax.set_aspect("equal"); ax.set_xlim(-2,16); ax.set_ylim(-12,6); ax.legend(); ax.grid(alpha=.3)
    fig.savefig("geom_stuck154.png",dpi=90)
    ax.set_xlim(5.5,10); ax.set_ylim(-5,-0.5); fig.savefig("geom_stuck154_zoom.png",dpi=90)
