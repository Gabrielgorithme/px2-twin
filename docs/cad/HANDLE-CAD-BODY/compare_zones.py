"""CAD against the solved solids where 0.05 mm is asked: joint, tongue, screw seats, faces. Reads scratch/after/<part>.stl (export_step, then step_stl.py), frame B."""
import trimesh,numpy as np
S="C:/PX2work/scratch/hinge_up/1/result_clean/solids/"
def rep(n,p,b):
    if len(p)<20: print("  ",n,"few",len(p)); return
    d=np.concatenate([trimesh.proximity.closest_point(b,p[i:i+4000])[1] for i in range(0,len(p),4000)])
    bad=p[d>.05]; print("  %-34s n %5d  <=.05 %.3f  p99 %.3f max %.3f"%(n,len(p),(d<=.05).mean(),np.quantile(d,.99),d.max()), "bad near",np.median(bad,0).round(1).tolist() if len(bad) else "-", "box",bad.min(0).round(1).tolist()+bad.max(0).round(1).tolist() if len(bad) else "")
for part,s in (("HandleLeft","body left"),("HandleRight","body right"),("HandleMiddle","body middle")):
    a=trimesh.load(f"scratch/after/{part}.stl"); b=trimesh.load(S+s+".stl"); print(part)
    np.random.seed(1); p,f=trimesh.sample.sample_surface(a,60000); n=a.face_normals[f]
    cyl=lambda x,z,r:np.abs(np.hypot(p[:,0]-x,p[:,2]-z)-r)<.02
    if part!="HandleMiddle":
        rep("joint z -3",p[(abs(p[:,2]+3)<.01)],b)
        ins=10.5 if part=="HandleLeft" else -10.6
        rep("inside face",p[abs(p[:,1]-ins)<.01],b)
        rep("outer flat face",p[abs(abs(p[:,1])-(23.5 if part=="HandleLeft" else 23.6))<.01],b)
        rep("top z 23",p[abs(p[:,2]-23)<.01],b)
        for nm,x,z in (("cross M4 low",-272.627,4.40),("cross M4 high",-279.296,13.0)):
            rep(nm+" bore+seat",p[(np.hypot(p[:,0]-x,p[:,2]-z)<3.8)&(abs(p[:,1])<23.4)],b)
        rep("front hole/nut",p[(np.hypot(p[:,0]+226.387,p[:,2]-17.668)<4.3)],b)
        rep("riser M4 holes",p[(abs(n[:,2])<.2)&(np.minimum(np.hypot(p[:,0]+262.685-0,p[:,1]*0),9)<2)],b) if 0 else None
    else:
        rep("joint z 0",p[(abs(p[:,2])<.01)],b); rep("tongue (z<-0.01)",p[p[:,2]<-.01],b)
        rep("side faces",p[(abs(n[:,1])>.999)&(p[:,2]>0)],b)
        for nm,x,z in (("cross M4 low",-272.627,4.40),("cross M4 high",-279.296,13.0)): rep(nm,p[np.hypot(p[:,0]-x,p[:,2]-z)<2.3],b)
