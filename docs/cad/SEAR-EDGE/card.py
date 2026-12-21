import json, numpy as np, matplotlib
matplotlib.use("Agg"); import matplotlib.pyplot as plt
O=json.load(open("scratch/se/outlines.json")); R=json.load(open("docs/cad/SEAR-EDGE/ledges.json"))
fig,axs=plt.subplots(1,2,figsize=(12,6.6),dpi=100,gridspec_kw={"width_ratios":[1,1.25]})
for ax,(xl,zl) in zip(axs,[((-207,-184),(-4,22)),((-196.2,-191.2),(7.8,19.9))]):
    for k,(col,lab) in {"0.0":("#1f6fb4","cheek layer outline"),"5.25":("#e8771e","centre layer outline")}.items():
        for i,p in enumerate(O["2"][k]):
            p=np.array(p); ax.plot(p[:,0],p[:,1],color=col,lw=1.6 if k=="0.0" else 1.2,label=lab if i==0 else None)
    ax.set_xlim(*xl); ax.set_ylim(*zl); ax.set_aspect("equal"); ax.grid(alpha=.25)
    ax.set_xlabel("x (mm, frame B)"); ax.set_ylabel("z (mm)")
axs[0].add_patch(plt.Rectangle((-196.2,7.8),5,12.1,fill=False,ls="--",color="k")); axs[0].set_title("Sear, +y half: the two layers seen along the tool")
axs[0].legend(loc="lower right",fontsize=9)
ax=axs[1]; ax.set_title("Nose arm (dashed box): steps are hairline ledges")
for r in R:
    if r["half"]!="+y": continue
    x,z=r["B"]
    if not (-196.2<x<-191.2 and 7.8<z<19.9): continue
    ok=r["ledge_med"]>=0.65
    ax.annotate(f'{r["ledge_med"]:.2f}',(x,z),xytext=(8 if x>-193.6 else -34,0),textcoords="offset points",fontsize=9,
                color="#1a7f37" if ok else "#c62828",weight="bold",arrowprops=dict(arrowstyle="-",color="grey",lw=.6))
c=plt.Circle((-195.3,9.0),0.5,fill=False,color="k",lw=1.2); ax.add_patch(c); ax.text(-195.3,9.75,"his smallest cutter\nround >= R0.25: r0.5",ha="center",fontsize=8.5)
ax.text(-193.35,9.3,"numbers = ledge width (mm) at each step\nred: narrower than the r0.5 round -> a knife edge\ngreen: wide enough",fontsize=8,va="top",
        bbox=dict(fc="white",ec="#bbb"))
fig.suptitle("Sear layer steps: 21 of 28 step edges are ledges 0.02-0.62 mm wide: too narrow for his r0.5 / r0.75 rounds without a knife edge",fontsize=11)
fig.tight_layout(); fig.savefig("docs/cards/SEAR-EDGE_ledges.png",facecolor="white")
