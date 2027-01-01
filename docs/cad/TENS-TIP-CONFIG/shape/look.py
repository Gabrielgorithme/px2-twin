import trimesh,numpy as np,matplotlib;matplotlib.use("Agg")
import matplotlib.pyplot as plt
t=trimesh.load('scratch/tt/docs/tens_topo/tip/fusion/tip_02_3axis_7075_it18.stl');t.merge_vertices()
U=np.array([0.7533,0.6577,0]);U/=np.linalg.norm(U);W=np.array([-U[1],U[0],0]);S=np.array([-190.487,38.5,0])
v=t.vertices-S;q=np.c_[v@U,v@W,t.vertices[:,2]]
m=trimesh.Trimesh(q,t.faces);print(m.bounds)
m.export('scratch/tipB_uw.stl')
fig,ax=plt.subplots(4,5,figsize=(22,13))
for a,u in zip(ax.flat,[-24.8,-23,-21,-19,-17,-15,-13,-11,-9,-7,-5,-2.5,0,2.5,5,7,8,9,9.5,9.9]):
    s=m.section([1,0,0],[u,0,0])
    if s is not None:
        for p in s.discrete: a.plot(p[:,1],p[:,2],lw=1)
    a.set_title(f"u {u}");a.set_aspect('equal');a.set_xlim(-15,15);a.set_ylim(8,25);a.grid(alpha=.4)
fig.tight_layout();fig.savefig('scratch/sec.png',dpi=65)
fig,ax=plt.subplots(2,3,figsize=(21,14))
for a,z in zip(ax.flat,[9.2,11,14,17,19.5,22]):
    s=m.section([0,0,1],[0,0,z])
    for p in s.discrete: a.plot(p[:,0],p[:,1],lw=1)
    a.set_title(f"z {z}");a.set_aspect('equal');a.grid(alpha=.4)
fig.tight_layout();fig.savefig('scratch/secz.png',dpi=55)
import pyvista as pv
p=pv.Plotter(off_screen=True,shape=(1,3),window_size=(1800,600))
for i,c in enumerate([(20,-60,80),(-10,50,60),(20,-50,-60)]):
    p.subplot(0,i);p.add_mesh(pv.wrap(m),color='lightgray',smooth_shading=False);p.camera_position=[c,(-7,0,16),(0,0,1)];
p.screenshot('scratch/v.png')
