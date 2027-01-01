import gmsh,numpy as np,trimesh,sys
from scipy.spatial import cKDTree
gmsh.initialize();gmsh.option.setNumber('General.Terminal',0);o=gmsh.model.occ
def mesh(f):
    gmsh.clear();o.importShapes(f);o.synchronize()
    gmsh.option.setNumber('Mesh.MeshSizeMax',1.2);gmsh.option.setNumber('Mesh.MeshSizeFromCurvature',20);gmsh.option.setNumber('Mesh.MeshSizeMin',.06)
    gmsh.model.mesh.generate(2);n,x,_=gmsh.model.mesh.getNodes();ix=np.zeros(int(n.max())+1,int);ix[n.astype(int)]=np.arange(len(n))
    m=trimesh.Trimesh(x.reshape(-1,3),ix[gmsh.model.mesh.getElementsByType(2)[1].astype(int)].reshape(-1,3));print(f,m.is_watertight,round(m.volume,1),m.bounds.round(3).tolist(),flush=True);return m
n=sys.argv[1];a=mesh(f'scratch/sw_{n}.step');b=mesh(sys.argv[2])
if n=='fusion': # one hand only in the source
    b=trimesh.util.concatenate([b,trimesh.Trimesh(b.vertices*[1,1,-1],b.faces)])
def far(p,q):
    P=trimesh.sample.sample_surface(p,12000,seed=1)[0];P=P[(np.hypot(P[:,0]-57,abs(P[:,2])-38.55)>7.65)&(abs(P[:,2])>.02)] if n=='fusion' else P;Q,fi=trimesh.sample.sample_surface(q,1500000,seed=2);N=q.face_normals[fi]
    d,i=cKDTree(Q).query(P,k=1);h=abs(((P-Q[i])*N[i]).sum(1));h=np.where(d<.25,h,d);return h
for x,y,t in((a,b,'SolidWorks -> source'),(b,a,'source -> SolidWorks')):
    h=far(x,y);k=h
    if n=='fusion' and x is b:
        pass
    print(n,t,'median %.4f 99%% %.4f max %.4f'%(np.median(h),np.percentile(h,99),h.max()))
