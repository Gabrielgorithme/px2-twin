import sys; sys.path.insert(0,"scratch/skin")
import fit as F, numpy as np, m2, time, pickle
from scipy.optimize import minimize
# bow piece: only its inner underside pulls
P,N=F.G["bow"]; g=P[:,1]<18.5; F.G["bow"]=(P[g],N[g])
TT=lambda x:(np.asarray(x,float)+326)/66
def crv(v): # crease: value and slope at -326.., two bends >=0
    a,sl,c1,c2=v; c1,c2=abs(c1),abs(c2)
    return lambda x:(lambda t:a-sl*t*66-66**2*(c1*(t**2/2-t**3/6)+c2*t**3/6))(TT(x))
def ang(v):
    lo,hi,x0,w=v; return lambda x: lo+(hi-lo)/(1+np.exp((np.asarray(x,float)-x0)/w))
def dist(s):
    o={}
    for k,(P,N) in F.G.items():
        q=P@F.Q; d=(P@F.W-s.h(P[:,0],q))*(N@F.W); y=P[:,1]+ (s.h(P[:,0],q)-P@F.W)*F.W[1]
        o[k]=np.where(y>m2.Y,-np.minimum(abs(d),(23.4-P[:,1]).clip(0)),d)
    return o
def go(p,r,lam,it,v0,**kw):
    def f(v,full=False):
        zc,th=crv(v[:4]),ang(v[4:]); s=m2.build(p,r,zc,th,lam=lam,**kw)
        if full: return s,zc,th
        o=dist(s); J=sum(w*((o[k]**2).mean()+.5*(np.clip(abs(o[k])-.35,0,None)**2).mean()*6) for k,w in dict(cheek=3,metal=1.5,front=1,bow=.4,low=1).items())
        return J+1e2*max(0,v[1]*-1+.02)**2*100+1e-2*max(0,12-v[7])**2+1e-2*max(0,10-v[4])**2+ .01*max(0,v[5]-88)**2
    r_=minimize(f,v0,method="Nelder-Mead",options=dict(maxfev=it,initial_simplex=np.array([v0]+[np.array(v0)+np.eye(8)[i]*d for i,d in enumerate((.3,.03,.002,.002,3,-4,4,1.5))])))
    return r_.x,f(r_.x,True),r_.fun
if __name__=="__main__":
    p,r,lam=int(sys.argv[1]),int(sys.argv[2]),float(sys.argv[3]); t=time.time()
    v,(s,zc,th),J=go(p,r,lam,500,[6.0,.03,.003,.005,13,86,-297,6.]); print("deg",p,r,lam,"J",round(J,4),np.round(v,4),round(time.time()-t,1),"s"); m2.rep(s,zc,th)
    pickle.dump((p,r,s.c,v),open(f"scratch/skin/s{p}{r}.pkl","wb"))
