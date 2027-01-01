import numpy as np
from scipy.spatial import cKDTree
B="scratch/skin/m/base/"; Y0=-.05
def area(n,f,h=.35,seed=0):
    z=np.load(B+n+".npz"); t=z["T"][np.isin(z["F"],f)]; X,N=z["X"],z["N"]
    A=np.linalg.norm(np.cross(X[t[:,1]]-X[t[:,0]],X[t[:,2]]-X[t[:,0]]),axis=1)/2
    r=np.random.default_rng(seed); k=int(A.sum()/h**2*2); i=r.choice(len(t),k,p=A/A.sum()); u=r.random((k,2)); u=np.where(u.sum(1)[:,None]>1,1-u,u); w=np.c_[1-u.sum(1),u]
    P=(X[t[i]]*w[...,None]).sum(1); M=(N[t[i]]*w[...,None]).sum(1); M/=np.linalg.norm(M,axis=1)[:,None]
    return P,M
L={"cheek":("HandleCheekLeft",[10]),"metal":("HandleLeft",[62]),"front":("HandleLeft",[19]),"bow":("HandleBowPiece",[54]),"low":("HandleWoodLeft",[141,249]),"lowbone":("HandleBoneLeft",[43])}
R={}
if __name__=="__main__":
    d={}
    for k,(n,f) in L.items():
        P,M=area(n,f); d[k]=np.c_[P,M]; print(k,len(P))
    np.savez("scratch/skin/left.npz",**d)
    P,M=d["cheek"][:,:3],d["cheek"][:,3:]
    # underside of bow piece and metal at chosen y: z along x
    for y in (11,13,15,17,19,21,22,23):
        for k in ("bow","metal","cheek"):
            q=d[k]; q=q[(abs(q[:,1]-y)<.15)&(q[:,5]<-.3)]; q=q[q[:,0].argsort()]
            if len(q)>3: print(y,k,[(round(a[0],1),round(a[2],2)) for a in q[::max(1,len(q)//9)]])
    # mirror check
    from numpy import load
    for a,b,f,g in (("HandleCheekLeft","HandleCheekRight",[10],None),("HandleLeft","HandleRight",[62],None),("HandleWoodLeft","HandleWoodRight",[141,249],None),("HandleBowPiece","HandleBowPiece",[54],None)):
        zr=np.load(B+b+".npz"); V=zr["X"].copy(); V[:,1]=-.1-V[:,1]
        P,_=area(a,f,.8); import trimesh
        m=trimesh.Trimesh(V,zr["T"],process=False); dd=abs(trimesh.proximity.closest_point(m,P)[1]); print(a,"against mirrored right: max",dd.max().round(3),"p95",np.percentile(dd,95).round(3))
