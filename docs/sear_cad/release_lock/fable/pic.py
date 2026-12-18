import math, numpy as np, matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
off=16.06-18.40   # worst of 300 builds minus nominal (computed)
eq=lambda dip,ratio: math.degrees(math.atan(math.tan(math.radians(dip))/ratio))
rows=[  # label, worst-build dip, kind
 ("As drawn (300 builds, exact)",16.06,"computed"),
 ("(b) axle moved 0.08 mm: no change",16.06,"computed"),
 ("Tighter hole positions (half bands)",17.2,"estimate"),
 ("Ø4 nose dowel instead of Ø3",19.51+off,"computed"),
 ("(c) dowel 0.35 mm toward the edge\n(overlap 1.54 → 1.19 mm)",21.47+off,"computed"),
 ("Dowel 0.8 mm toward the edge\n(overlap 0.74 mm: too little)",25.38+off,"computed"),
 ("Sear pivot moved 0.7 mm (frame holes)",22.99+off,"computed"),
 ("Sear pivot moved 1.4 mm (frame holes)",27.37+off,"computed"),
 ("ROLLER SLEEVE Ø3 on Ø1.5 pin\n(same contact, friction halved)",eq(16.06,0.5),"estimate"),
 ("Roller sleeve Ø4 on Ø1.5 pin",eq(19.51+off,0.375),"estimate"),
]
fig,ax=plt.subplots(figsize=(7.2,9.6),dpi=110)
bands=[(0.15,"#2e7d32"),(0.30,"#f9a825"),(0.45,"#ef6c00"),(0.60,"#c62828")]
y=np.arange(len(rows))[::-1]
for (lab,v,kind),yy in zip(rows,y):
    ax.barh(yy,v,color="#1565c0" if kind=="computed" else "#90caf9",edgecolor="#0d47a1",hatch=None if kind=="computed" else "//",height=0.62)
    ax.text(v+0.5,yy,f"{v:.1f}°  {kind}",va="center",fontsize=10.5,fontweight="bold")
for mu,c in bands:
    a=math.degrees(math.atan(mu)); b=a+math.degrees(math.asin(0.15*1.5/5.08))+1.2
    ax.axvspan(a,b,color=c,alpha=0.28,lw=0); ax.axvline(a,color=c,lw=2)
    ax.text((a+b)/2,len(rows)-0.5+0.55*([m for m,_ in bands].index(mu)%2),f"µ {mu:.2f}",color=c,ha="center",va="bottom",fontsize=12,fontweight="bold")
ax.set_yticks(y); ax.set_yticklabels([r[0] for r in rows],fontsize=10.5)
ax.set_xlim(0,62); ax.set_ylim(-0.6,len(rows)+0.9)
ax.set_xlabel("smallest push angle, worst build (deg)\nA bar must reach PAST a band to fire at that friction\neven when pushed slowly. Line = nut contact only;\nband = plus greased sear pivot and springs.",fontsize=10.5)
ax.set_title("Sear release: ideas vs friction lock (Fable)\nsolid = computed on the task's outlines\nhatched = estimate; roller bars = equivalent angle",fontsize=11.5)
ax.grid(axis="x",alpha=.3); 
for s in ("top","right"): ax.spines[s].set_visible(False)
fig.tight_layout(); fig.savefig("fable_ideas.png")
