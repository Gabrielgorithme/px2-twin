import trimesh,numpy as np,matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
s=trimesh.load('data/meshes/px2_2026-12-25/px2.glb'); M={}
for n in s.graph.nodes_geometry:
    T,g=s.graph[n]; m=s.geometry[g].copy(); m.apply_transform(T); M[n]=m
def sec(n,y):
    p=M[n].section([0,1,0],[0,y,0])
    return [] if p is None else [d[:,[0,2]] for d in p.discrete]
f,ax=plt.subplots(3,1,figsize=(17,22))
for a,(xl,zl) in zip(ax,(((-275,20),(-20,30)),((-40,16),(-15,27)),((-40,16),(-15,27)))):
    a.set_xlim(xl);a.set_ylim(zl);a.set_aspect('equal');a.grid(alpha=.4)
def d(a,n,y,c,lw=1,**k):
    for q in sec(n,y): a.plot(q[:,0],q[:,1],c,lw=lw,label=f'{n} {y}',**k); 
for a in ax[:2]:
    d(a,'SliderBody_MidPlateV2#1',5.5,'k'); d(a,'PlateArm#1',6,'r'); d(a,'FrontLock#1',0,'g'); d(a,'4.3x0 Oblong Slider#1',5,'c'); d(a,'2x1 Oblong Slider#1',5,'c')
d(ax[1],'ArmSpacer#1',1,'m')
d(ax[2],'SliderBody_OutPlateV2#1',11.5,'b'); d(ax[2],'PlateArm#1',11.5,'r');d(ax[2],'PlateArm#1',13.5,'r');d(ax[2],'FrontSpacer#1',9,'g'); d(ax[2],'IgliCoating#1',10.2,'y'); d(ax[2],'PlateSliderV3#1',8.5,'m')
ax[1].set_xticks(range(-40,17,2)); ax[1].set_yticks(range(-15,28,2));ax[2].set_xticks(range(-40,17,2)); ax[2].set_yticks(range(-15,28,2))
plt.tight_layout(); plt.savefig('scratch/lever_land_sec.png',dpi=60)
for y in (4.6,5,6,7,8,9,10,11,12,13,14,14.4,15,16): 
    P=sec('PlateArm#1',y); 
    if P:
        q=np.vstack(P); w=q[(q[:,0]>-16)&(q[:,0]<-4)]; print(y, w.min(0).round(2) if len(w) else None, w.max(0).round(2) if len(w) else None)
