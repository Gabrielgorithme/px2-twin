import sys, math, numpy as np
sys.path.insert(0,'docs/as_size')
import fe3d, cam_post_fe as cp
from fe3d import fe
import gmsh
def build(h, zb=0.3):
    gmsh.initialize(); gmsh.option.setNumber("General.Terminal",0)
    occ=gmsh.model.occ; C=cp.C
    post=occ.addCylinder(C[0],C[1],zb,0,0,4.0-zb,4.0)
    tor=occ.addTorus(C[0],C[1],2.1,4.0,1.5)
    occ.cut([(3,post)],[(3,tor)]); occ.synchronize()
    gmsh.option.setNumber("Mesh.MeshSizeMax",h); gmsh.option.setNumber("Mesh.MeshSizeMin",h*0.5)
    gmsh.model.mesh.generate(3); m=fe3d.tet10_from_gmsh(gmsh); gmsh.finalize(); return m
for h in (0.25,0.15):
    m=build(h); X=m.nodes
    faces=fe.boundary_faces(m); xc=fe3d.face_centroids(m,faces)
    rel=xc[:,:2]-cp.C; d=np.hypot(*rel.T); th=np.degrees(np.arctan2(rel[:,1],rel[:,0]))
    sel=((th>=-23.4)&(th<=195.5)|(th<=-164.5))&(np.abs(xc[:,2]-2.1)<1.5)&(d<3.99)&(d>2.4)
    a_lo,a_hi=math.radians(-23.4),math.radians(195.5)
    def tr(x):
        r=x[:,:2]-cp.C; dd=np.hypot(*r.T); t_=np.arctan2(r[:,1],r[:,0]); t_=np.where(t_<a_lo,t_+2*np.pi,t_)
        on=(t_>=a_lo)&(t_<=a_hi); b=np.arctan2(x[:,2]-2.1,4.0-dd); w=np.clip(np.cos(b),0,None)*on
        er=r/dd[:,None]; t=np.zeros_like(x); t[:,0]=-er[:,0]*w; t[:,1]=-er[:,1]*w; return t
    f=fe3d.traction_load(m,faces[sel],tr); u_dir=(cp.THROAT-cp.C)/np.linalg.norm(cp.THROAT-cp.C)
    F=np.array([f[0::3].sum(),f[1::3].sum()]); f*=1000/float(F@u_dir)
    fixed=np.where(X[:,2]<0.3+1e-6)[0]
    u,avg,el,info=fe3d.solve(m,71700,0.33,f,fixed)
    vm=fe.von_mises(avg); dd=np.hypot(*(X[:,:2]-cp.C).T)
    g=(X[:,2]>0.6)&(X[:,2]<3.6)&(dd<4.05); g2=g&(X[:,2]>0.45)
    j=np.where(g)[0][np.argmax(vm[g])]
    print(h, m.info, 'groove max vm/kN', round(vm[j],1), np.round(X[j],3), 'angle', round(np.degrees(np.arctan2(*(X[j,:2]-cp.C)[::-1])),1))
    k=np.where(X[:,2]>0.45)[0]; j2=k[np.argmax(vm[k])]; print('   max above z0.45', round(vm[j2],1), np.round(X[j2],3))
