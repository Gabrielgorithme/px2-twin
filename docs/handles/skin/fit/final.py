import sys; sys.path.insert(0,"scratch/skin")
import m3,m2,opt,opt2,numpy as np,pickle
from scipy.optimize import minimize
def run(p,r,lam,wc,ws,t0,t1,wn=2.,we=6):
    M=m3.B(p,r,lam,m3.WT,wc=wc,ws=ws,wn=wn,we=we); th=lambda x:t0+(t1-t0)*opt.TT(x)
    def f(v,full=False):
        S=M.make(opt.crv(v),th,m3.HOL)
        if full: return S
        o=M.dist(S); J=sum(w*((o[k]**2).mean()+3*(np.clip(abs(o[k])-.35,0,None)**2).mean()) for k,w in dict(cheek=3,metal=1.5,front=1.5,bow=1,low=1.5,lowbone=1.5).items())
        return J+1e4*max(0,.03-v[1])**2+1e4*max(0,.003-abs(v[2]))**2
    v0=[8.2,.05,.004,.012]
    r_=minimize(f,v0,method="Nelder-Mead",options=dict(maxfev=250,initial_simplex=np.array([v0]+[np.array(v0)+np.eye(4)[i]*d for i,d in enumerate((.3,.03,.003,.004))])))
    return M,f(r_.x,True),r_.fun,r_.x
if __name__=="__main__":
    if len(sys.argv)>2: m3.WT.update(bow=float(sys.argv[2]),lowbone=float(sys.argv[3]),front=float(sys.argv[4]))
    a=sys.argv[1]; z=[float(q) for q in a.split(",")]; M,S,J,v=run(int(z[0]),int(z[1]),*z[2:])
    print("###",a,"J",round(J,4),np.round(v,4)); m2.rep(S,S.zc,S.th); pickle.dump((S.p,S.r,S.c,v),open(f"scratch/skin/f_{"_".join(sys.argv[1:])}.pkl","wb")); m2.secplot([S],f"scratch/skin/f_{a}.png",S.zc)
