import sys; sys.path.insert(0,"scratch/skin")
import fit as F, numpy as np, m2, opt, pickle
from scipy.optimize import minimize
def ang(v): return lambda x: v[0]+(v[1]-v[0])*opt.TT(x)+v[2]*4*opt.TT(x)*(1-opt.TT(x))
def run(p,r,lam,it,v0,wb,wc,ws,fixed=None):
    kw=dict(w=dict(bow=wb),wc=wc,ws=ws)
    def f(v,full=False):
        zc,th=opt.crv(v[:4]),ang(v[4:]); s=m2.build(p,r,zc,th,lam=lam,**kw)
        if full: return s,zc,th
        o=opt.dist(s); J=sum(w*((o[k]**2).mean()+3*(np.clip(abs(o[k])-.35,0,None)**2).mean()) for k,w in dict(cheek=3,metal=1.5,front=1,bow=1,low=1).items())
        return J+1e4*max(0,.05-v[1])**2+1e-2*max(0,10-v[5])**2
    r_=minimize(f,v0,method="Nelder-Mead",options=dict(maxfev=it,initial_simplex=np.array([v0]+[np.array(v0)+np.eye(7)[i]*d for i,d in enumerate((.3,.03,.002,.002,4,4,4))])))
    return r_.x,f(r_.x,True),r_.fun
if __name__=="__main__":
    a=sys.argv[1]; p,r,lam,wb,wc,ws=[float(x) for x in a.split(",")]; p,r=int(p),int(r)
    v,(s,zc,th),J=run(p,r,lam,350,[8.4,.09,.001,.008,32,20,0],wb,wc,ws); print("###",a,"J",round(J,4),np.round(v,4)); m2.rep(s,zc,th)
    pickle.dump((p,r,s.c,v),open(f"scratch/skin/t_{a}.pkl","wb")); m2.secplot([s],f"scratch/skin/t_{a}.png",zc)
