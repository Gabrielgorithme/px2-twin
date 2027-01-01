import gmsh,numpy as np,trimesh,sys
from scipy.spatial import cKDTree
gmsh.initialize();gmsh.option.setNumber('General.Terminal',0);o=gmsh.model.occ
def mesh(f,h=.5):
    gmsh.clear();gmsh.merge(f) if 0 else o.importShapes(f);o.synchronize()
    print(f,'vols',[(round(o.getMass(*e),2),np.round(gmsh.model.getBoundingBox(*e),2).tolist()) for e in gmsh.model.getEntities(3)],len(gmsh.model.getEntities(2)))
    gmsh.option.setNumber('Mesh.MeshSizeMax',h);gmsh.option.setNumber('Mesh.MeshSizeFromCurvature',16);gmsh.option.setNumber('Mesh.MeshSizeMin',.08)
    gmsh.model.mesh.generate(2)
    n,x,_=gmsh.model.mesh.getNodes();ix=np.zeros(int(n.max())+1,int);ix[n.astype(int)]=np.arange(len(n))
    t=gmsh.model.mesh.getElementsByType(2)[1].astype(int)
    m=trimesh.Trimesh(x.reshape(-1,3),ix[t].reshape(-1,3),process=True); print('watertight',m.is_watertight,m.volume); return m
w=mesh('scratch/fusion_whole.step')

U=np.array([0.75328863,0.65769008]);U/=np.hypot(*U);W=np.array([-U[1],U[0]])
def loc(p): q=np.c_[p[:,0]-57.0,-(p[:,2]+38.55)]; return np.c_[q@U,q@W,p[:,1]+23]
w.apply_transform(np.eye(4));P,fi=trimesh.sample.sample_surface(w,500000,seed=1);Q=loc(P)
m=trimesh.load('scratch/tipB_uw.stl');m.merge_vertices()
M,mi=trimesh.sample.sample_surface(m,30000,seed=1);r=np.hypot(M[:,0],M[:,1])
ok=(M[:,0]>-20.9)&(r>7.7)
d,_=cKDTree(Q).query(M[ok]);X=M[ok];N=m.face_normals[mi][ok]
print('mesh->solid, area weighted: median %.3f 95%% %.3f 99%% %.3f 99.9%% %.3f max %.3f'%(*np.percentile(d,[50,95,99,99.9]),d.max()), 'share under 0.3: %.4f'%(d<.3).mean())
for i in np.argsort(d)[::-1][::40][:12]: print(np.round(X[i],2),round(d[i],3),np.round(N[i],2))
k=(Q[:,0]>-20.9)&(np.hypot(Q[:,0],Q[:,1])>7.7)&(P[:,2]<-.01)
d2,_=cKDTree(trimesh.sample.sample_surface(m,500000,seed=2)[0]).query(Q[k][::8])
print('solid->mesh: median %.3f 99%% %.3f max %.3f'%(*np.percentile(d2,[50,99]),d2.max()),Q[k][::8][d2.argmax()])
import pyvista as pv
p=pv.Plotter(off_screen=True,shape=(2,3),window_size=(1800,1200))
w2=w.copy();w2.vertices=np.c_[loc(w.vertices)]
for j,g in enumerate((m,w2)):
  for i,c in enumerate([(20,-60,80),(-10,50,60),(20,-50,-60)]):
    p.subplot(j,i);p.add_mesh(pv.wrap(g).compute_normals(feature_angle=25,split_vertices=True),color='lightgray',smooth_shading=True);p.camera_position=[c,(-7,0,16),(0,0,1)]
p.screenshot('scratch/v2.png')
