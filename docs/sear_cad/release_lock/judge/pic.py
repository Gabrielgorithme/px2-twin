import json
import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt
J=json.load(open("judge.json"))
rows=[("Today: fixed O3 dowel (slides)","TODAY\nfixed Ø3 dowel, slides","#8a8f98"),
      ("Runner-up: O3 sleeve on O1.5 pin","RUNNER-UP\nØ3 sleeve on Ø1.5 pin","#e0a23a"),
      ("CHOSEN: O4 sleeve on O1.5 pin","CHOSEN\nØ4 sleeve on Ø1.5 pin","#1f77b4"),
      ("Carbon: pivot moved 3.2 mm (slides)","CARBON\nsear pivot moved 3.2 mm (frame holes move)","#b8a1d9")]
conds=[("dry 0.30 / pivot 0.30","DRY  μ 0.30\n(as handled)"),("dry 0.45 / pivot 0.30","DRY  μ 0.45\n(degreased)"),("dry 0.60 / pivot 0.30","DRY  μ 0.60\n(clean / worn)"),("greased 0.15 / 0.15","GREASED\nμ 0.15")]
fig,ax=plt.subplots(figsize=(9,13.5),dpi=120)
h=0.2; yt=[]
for ci,(ck,cl) in enumerate(conds):
    y0=-ci*1.15; yt.append(y0-1.5*h)
    for ri,(rk,rl,col) in enumerate(rows):
        if rk not in J: continue
        m=J[rk][ck]["margin_min"]; n=J[rk][ck]["locked"]; y=y0-ri*h
        ax.barh(y,m,height=h*0.86,color=col,edgecolor="k" if "CHOSEN" in rk else "none",lw=1.6)
        t="%+.1f°"%m+("   locks: %d of 300"%n if n else "")
        ax.text(m+(0.5 if m>=0 else -0.5),y,t,va="center",ha="left" if m>=0 else "right",fontsize=12.5,fontweight="bold" if "CHOSEN" in rk else "normal")
ax.axvline(0,color="#c0392b",lw=3); ax.axvspan(-30,0,color="#c0392b",alpha=0.07)
ax.text(-0.6,0.42,"HANGS COCKED\n(static lock)",color="#c0392b",ha="right",va="bottom",fontsize=13,fontweight="bold")
ax.text(0.6,0.42,"RELEASES even if\npushed slowly",color="#1e7d3c",ha="left",va="bottom",fontsize=13,fontweight="bold")
ax.set_yticks(yt); ax.set_yticklabels([c[1] for c in conds],fontsize=14,fontweight="bold")
ax.set_xlim(-27,28); ax.set_ylim(-4.2,0.95); ax.tick_params(axis="x",labelsize=12)
ax.set_xlabel("Release margin of the WORST of 300 builds, degrees  (dip angle − lock angle)",fontsize=12.5)
for s in ("top","right","left"): ax.spines[s].set_visible(False)
ax.grid(axis="x",alpha=0.25)
import matplotlib.patches as mp
ax.legend(handles=[mp.Patch(color=c,label=l.replace("\n",": ")) for _,l,c in rows],loc="lower center",bbox_to_anchor=(0.4,1.0),fontsize=12.5,frameon=False,ncol=1)
fig.suptitle("SEAR-CAD release lock: today vs the roller nose",fontsize=18,fontweight="bold",y=0.985)
fig.text(0.5,0.01,"μ = friction on the nut contact (for the roller: in the sleeve's journal).\nSear pivot at 0.30 when dry, 0.15 when greased. Springs included.\n"
 "COMPUTED: dip angles (exact kinematics, 300 builds, checked on twin draws 0 and 154).\nHAND FORMULA on them: the lock angles.\n"
 "ESTIMATE: friction values (handbook); pin and hole strength of the roller not yet solved.\nNut tolerance (about ±0.9°) is not in the 300 builds.",
 ha="center",va="bottom",fontsize=11,color="#333")
fig.subplots_adjust(left=0.2,right=0.97,top=0.86,bottom=0.17)
fig.savefig("verdict.png")
