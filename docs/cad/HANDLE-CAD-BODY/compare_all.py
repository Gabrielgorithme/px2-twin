"""surface distances: python cmp3.py new.stl part ref.stl(frameB or part) ..."""
import sys,numpy as np,trimesh
from scipy.spatial import cKDTree
T={"HandleLeft":(-284.994,-2.721,19.853),"HandleRight":(-326.509,-37.46,7.683),"HandleMiddle":(-236.804,28.552,14.006)}
def load(f,p=None):
    m=trimesh.load(f); m.merge_vertices()
    if p:
        v=m.vertices; t=T[p]; m.vertices=np.c_[-v[:,1]+t[0],v[:,0]+t[1],v[:,2]+t[2]]
    return m
def dist(a,b,n=60000):
    np.random.seed(0); P,fi=trimesh.sample.sample_surface(a,n)
    out=np.empty(n)
    for i in range(0,n,10000):
        _,d,_=trimesh.proximity.closest_point(b,P[i:i+10000]); out[i:i+10000]=d
    return P,out,a.face_normals[fi]
def clusters(P,d,lim,cell=3):
    k=d>lim; 
    if not k.any(): return
    import collections
    g=collections.defaultdict(list)
    for p,e in zip(P[k],d[k]): g[tuple((p//cell).astype(int))].append((e,*p))
    for c,v in sorted(g.items(),key=lambda x:-max(x[1])[0])[:14]:
        v=np.array(v); print("   max %.3f n %d at"%(v[:,0].max(),len(v)),v[v[:,0].argmax(),1:].round(2).tolist())
if __name__=="__main__":
    p=sys.argv[1]; lim=float(sys.argv[2])
    N=load("scratch/after/%s.stl"%p)
    R=load({"HandleLeft":"C:/PX2work/scratch/hinge_up/1/result_clean/solids/body left.stl","HandleRight":"C:/PX2work/scratch/hinge_up/1/result_clean/solids/body right.stl","HandleMiddle":"C:/PX2work/scratch/hinge_up/1/result_clean/solids/body middle.stl"}[p])
    O=load("scratch/before/%s.stl"%p)
    for nm,a,b in (("new to solved",N,R),("solved to new",R,N),("new to backup",N,O)):
        P,d,_=dist(a,b,30000)
        print(p,nm,"share within .001 %.3f .05 %.3f .1 %.3f .2 %.3f p99.5 %.3f max %.3f"%(*[(d<=x).mean() for x in (.001,.05,.1,.2)],np.quantile(d,.995),d.max()))
        if nm!="new to backup": clusters(P,d,lim)
