import json, numpy as np
import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt
from judge import load, lock
def lim(d,R,mp,rho=None):
    lo,hi=0,3.0
    for _ in range(40):
        m=(lo+hi)/2
        if (d-lock(R,m,mp,rho,m)).min()>0: lo=m
        else: hi=m
    return lo
b=load("base"); o4=load("o4"); cp=load("carbon_pivot")
rows=[("1. AS DRAWN + lubricant on the nose dowel\nNo CAD change. Nothing re-opens.",lim(*b,0.15),"#1f77b4"),
      ("2. Ø3 sleeve on Ø1.5 pin (same circle)\nNose holes only. Latch batch stays.",lim(*b,0.15,0.5),"#e0a23a"),
      ("3. Ø4 sleeve on Ø1.5 pin\nNose + 300-draw latch batch re-run.",lim(*o4,0.15,0.375),"#8a8f98"),
      ("4. Dowel 0.35 mm to the edge (card's c)\nAll of Part A re-runs.",lim(b[0]+3.0,b[1],0.15),"#8a8f98"),
      ("5. Sear pivot moved 3.2 mm\nFrame holes + new Part A.",lim(*cp,0.15),"#8a8f98")]
json.dump({r[0].split("\n")[0]:r[1] for r in rows},open("context_limits.json","w"),indent=1)
fig,ax=plt.subplots(figsize=(9,12.5),dpi=120)
for a,bb,c,t in ((0.08,0.15,"#2e8b57","greased /\ndry film"),(0.15,0.35,"#d9a400","dry,\nas handled"),(0.40,0.80,"#c0392b","degreased\nor galled")):
    ax.axvspan(a,bb,color=c,alpha=0.13); ax.text((a+bb)/2,-0.78,t,ha="center",va="center",fontsize=12,color=c,fontweight="bold")
for i,(l,v,c) in enumerate(rows):
    ax.barh(i,v,height=0.42,color=c,edgecolor="k" if i==0 else "none",lw=1.8)
    ax.text(v+0.012,i,"μ %.2f"%v,va="center",fontsize=14,fontweight="bold")
    ax.text(0.0,i-0.33,l,va="bottom",fontsize=12.5,fontweight="bold" if i==0 else "normal")
ax.plot([0.45,0.45],[-0.25,0.25],color="k",lw=2.5,ls="--"); ax.text(0.46,0.24,"real shot: momentum carries\nit to about μ 0.45 (rough estimate)",fontsize=11,va="top")
ax.set_ylim(4.6,-1.05); ax.set_xlim(0,0.95); ax.set_yticks([]); ax.tick_params(axis="x",labelsize=12)
ax.set_xlabel("Highest friction at which the WORST of 300 builds still releases\nwhen pushed slowly (sear pivot greased)",fontsize=12.5)
for s in ("top","right","left"): ax.spines[s].set_visible(False)
fig.suptitle("SEAR-CAD release: options ranked by what they keep",fontsize=17,fontweight="bold",y=0.975)
fig.text(0.5,0.012,"Bars: COMPUTED dip angles (300 builds) with a HAND lock formula. Row 4: computed on 4 builds, shifted.\nFriction bands and the momentum line: ESTIMATES (handbook, crude dynamic model, ±0.1).\n"
 "Option 1 releases by lubricant and momentum, not by geometry. Options 2-5 add geometry.",ha="center",va="bottom",fontsize=11,color="#333")
fig.subplots_adjust(left=0.05,right=0.96,top=0.92,bottom=0.17)
fig.savefig("verdict_context.png")
print([(r[0].split(chr(10))[0],round(r[1],2)) for r in rows])
