"""TWIN-MESH session 5: where the 25mm Limb#1 latched_E35 clamp-edge vertices fall in s (12-12 vs 12-14 set) and what the twin peak would be with the root mask at s < 0 vs s < -0.05 mm. Run: PYTHONPATH=. python docs/twin_mesh/limb_root_edge.py. Read-only."""
import json, numpy as np
from tools.fe import twin, beam
from tools.fe.beam import place_on_centreline
e=[e for e in twin.manifest_entries() if e.get("beam_field") and e["part"]=="25mm_Limb#1" and "latched_E35" in e["load_case"].replace(" ","_")]
e=e[0] if e else [e for e in twin.manifest_entries() if e.get("beam_field")][0]
bf=e["beam_field"]; res=json.load(open(bf["results"],encoding="utf-8")); st=res["states"][bf["state"]]
cl=np.asarray(res["twin_pose_centreline"]["xy"],float); c=float(st["field"]["c_mm"])
for mesh in ("px2_2026-12-12","px2_2026-12-14"):
    X=np.asarray(twin.part_mesh(e["part"],mesh,merged=False).vertices,float); xy=X[:,:2]
    s_v,eta_v=place_on_centreline(xy,cl); cl_a=cl.copy()
    for _ in range(6):
        s_cl,_=place_on_centreline(cl_a,cl_a)
        stations=np.unique(np.round(s_v[(s_v>-60)&(s_v<240)],0)); ds=[];dd=[]
        for s0 in stations:
            m=np.abs(s_v-s0)<1.0
            if m.sum()>=4 and abs((eta_v[m].max()-eta_v[m].min())-2*c)<=0.5: ds.append(s0); dd.append(0.5*(eta_v[m].max()+eta_v[m].min()))
        if len(ds)<3: break
        t=np.gradient(cl_a,axis=0); t/=np.linalg.norm(t,axis=1)[:,None]; n=np.column_stack([-t[:,1],t[:,0]])
        sh=np.interp(s_cl,ds,dd); cl_a=cl_a+sh[:,None]*n; s_v,eta_v=place_on_centreline(xy,cl_a)
        if np.abs(sh).max()<0.005: break
    near=np.sort(np.unique(np.round(s_v[(s_v>-3)&(s_v<8)],3)))
    print(mesh,e["part"],e["load_case"],"vertex s near the clamp edge:",near[:20])
    m=(s_v>=0)&(s_v<1.0)
    print("  s in [0,1): n",m.sum()," |eta| max",np.abs(eta_v[m]).max().round(3), " eta range",eta_v[m].min().round(3),eta_v[m].max().round(3), "c",c)
    m=(s_v>5)&(s_v<7)
    print("  s in (5,7): |eta| max",np.abs(eta_v[m]).max().round(3) if m.any() else None, "eta range", (eta_v[m].min().round(3),eta_v[m].max().round(3)) if m.any() else None)
    fld=st["field"]; s_b=np.asarray(fld["s"],float); kap=np.asarray(fld["kappa_per_mm"],float); epm=np.asarray(fld["eps_m_pct"],float); E=float(fld["E_MPa"]); L=s_b[-1]
    sc=np.clip(s_v,0,L); vm=np.abs(-np.interp(sc,s_b,kap)*eta_v*100+np.interp(sc,s_b,epm))/100*E
    mag=np.maximum(np.abs(-kap*c*100+epm),np.abs(kap*c*100+epm)); k=np.argmax(mag); pk=mag[k]/100*E
    for tol in (0.0,0.05):
        v=(s_v>=-tol)&(s_v<=L+tol); iv=np.argmax(np.where(v,vm,-1))
        print(f"  mask tol {tol}: twin peak {vm[iv]:.1f} vs beam {pk:.1f} ({(vm[iv]/pk-1)*100:+.2f} %) at s {s_v[iv]:.3f} (beam s {s_b[k]:.2f})")
