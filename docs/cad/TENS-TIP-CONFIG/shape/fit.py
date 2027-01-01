import numpy as np, trimesh, time, sys
from scipy.interpolate import BSpline
import scipy.sparse as sp, scipy.sparse.linalg as sl
from scipy.spatial import cKDTree
d=np.load('scratch/samples.npz');P,s,th=d['P'],d['s'],d['th'];NS,NT=P.shape[:2]
NCS,NCT=int(sys.argv[1]),int(sys.argv[2]);lam=float(sys.argv[3])
ks=np.r_[[0]*3,np.linspace(0,1,NCS-2),[1]*3]
A=BSpline.design_matrix(s,ks,3)
h=2*np.pi/NCT; kt=np.arange(-3,NCT+4)*h
Bf=BSpline.design_matrix(th,kt,3).tolil() if False else BSpline.design_matrix(th,kt,3)
# periodic wrap: control j and j+NCT the same
W=sp.csr_matrix((np.ones(NCT+3),(np.arange(NCT+3),np.arange(NCT+3)%NCT)),(NCT+3,NCT)); Bp=Bf@W
d2=lambda n:sp.diags([1,-2,1],[0,1,2],shape=(n-2,n))
per=sp.eye(NCT)*-2+sp.csr_matrix(np.roll(np.eye(NCT),1,1)+np.roll(np.eye(NCT),-1,1))
AA=(A.T@A).toarray()+lam*NS/NCS*(d2(NCS).T@d2(NCS)).toarray(); BB=(Bp.T@Bp).toarray()+lam*NT/NCT*(per.T@per).toarray()
C=np.stack([np.linalg.solve(AA,np.linalg.solve(BB,(A.T@P[...,k]@Bp).T).T) for k in range(3)],-1)
# solve above: AA C BB = A'PB
C[-1,:,0]=P[-1,0,0]
Cf=C[:,np.arange(NCT+3)%NCT]
np.savez('scratch/ctrl.npz',C=C,ks=ks,kt=kt)
a=BSpline.design_matrix(np.linspace(0,1,400),ks,3);b=BSpline.design_matrix(np.linspace(0,2*np.pi,500,endpoint=False),kt,3)
Q=np.stack([a@Cf[...,k]@b.T for k in range(3)],-1)
e=trimesh.load('scratch/filled.stl');m=trimesh.load('scratch/tipB_uw.stl')
q=Q.reshape(-1,3)
# the real skin only: mesh vertices that are neither hole, disc, nor stub
v=m.vertices;rr=np.hypot(v[:,0],v[:,1])
t=m.triangles_center;n=m.face_normals;rr=np.hypot(t[:,0],t[:,1])
sk=(t[:,0]>-20.5)&~((rr<15.4)&(t[:,2]>17.9)&(n[:,2]>.3))&~((rr<7.5))&~((rr<15.6)&(t[:,2]>18.9)&((n[:,:2]*t[:,:2]).sum(1)<0))
dd,ii=cKDTree(q).query(t[sk]); w=m.area_faces[sk]
o=np.argsort(dd);cw=np.cumsum(w[o])/w.sum()
print('ctrl',NCS,NCT,'mesh->skin mm: area-median %.3f 95%% %.3f 99%% %.3f max %.3f'%(*[dd[o][np.searchsorted(cw,x)] for x in (.5,.95,.99)],dd.max()), 'sample spacing ~0.1')
for i in o[-400::50]: print(np.round(t[sk][i],2),round(dd[i],3),np.round(n[sk][i],2))
np.save('scratch/Q.npy',Q)
