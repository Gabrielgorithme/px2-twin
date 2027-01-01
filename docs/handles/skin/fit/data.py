import numpy as np
B="scratch/skin/m/base/"
def sk(n,sel):
    z=np.load(B+n+".npz"); t=z["T"][sel(z)]; i=np.unique(t); return z["X"][i],z["N"][i]
def byface(n,keep):
    z=np.load(B+n+".npz"); print(n)
    for f in np.unique(z["F"]):
        t=z["T"][z["F"]==f]; X=z["X"][np.unique(t)]; N=z["N"][np.unique(t)]; a=np.linalg.norm(np.cross(z["X"][t[:,1]]-z["X"][t[:,0]],z["X"][t[:,2]]-z["X"][t[:,0]]),axis=1).sum()/2
        if a>5 and keep(X): print(f,round(a,1),X.min(0).round(2),X.max(0).round(2),"n",N.mean(0).round(2))
if __name__=="__main__":
    o=lambda X:(abs(X[:,1]).max()>12)&(X[:,0].max()>-325)&(X[:,0].min()<-255)
    byface("HandleCheekLeft",o);byface("HandleLeft",lambda X:o(X) and X[:,2].min()<6);byface("HandleBowPiece",lambda X:X[:,1].max()>18)
    byface("HandleWoodLeft",lambda X:X[:,2].max()>-5);byface("HandleBoneLeft",lambda X:X[:,2].max()>-8 and X[:,1].max()>12)
