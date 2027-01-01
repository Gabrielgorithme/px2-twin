import sys; sys.path.insert(0,"scratch/skin")
import fit as F, numpy as np, m2, opt, opt2, pickle, time
from scipy.optimize import minimize, nnls
xs=np.linspace(-325,-260,34); PL=np.polynomial.Polynomial.fit(F.E[:,0],F.E[:,2],4)
gx,gq=[v.ravel() for v in np.meshgrid(np.linspace(-324,-262,40),np.linspace(6,24,16))]
HOL=-.0015
class B:
    def __init__(s,p,r,lam,w,we=6,wn=2.,wc=6,ws=3,xh=-262.):
        s.S=F.Patch(p,r); s.p,s.r,s.wc,s.ws,s.xh=p,r,wc,ws,xh; A,b=[],[]; s.k=[]
        for k,(P,N) in F.G.items():
            f=w[k]*np.sqrt(300/len(P)); c=abs(N@F.W)
            if k in("cheek","front"): s.k.append((k,s.S.row(P[:,0],P@F.Q)*(f*c)[:,None],P@F.W*f*c,P)); continue
            A.append(s.S.row(P[:,0],P@F.Q)*(f*c)[:,None]); b.append(P@F.W*f*c)
            if k in("low","lowbone"):
                g=-(N@F.Q)/(N@F.W); gx_=-N[:,0]/(N@F.W)
                A.append(s.S.row(P[:,0],P@F.Q,0,1)*f*wn); b.append(g*f*wn); A.append(s.S.row(P[:,0],P@F.Q,1,0)*f*wn); b.append(gx_*f*wn)
        f=we*np.sqrt(300/len(F.E)); A.append(s.S.row(F.E[:,0],F.E@F.Q)*f); b.append(F.E@F.W*f)
        for i,j,mm in ((3,0,1),(2,1,1.7),(1,2,1.7),(0,3,1)): R=s.S.row(gx,gq,i,j)*mm*np.sqrt(300/len(gx))*lam*30; A.append(R); b.append(np.zeros(len(R)))
        A,b=np.vstack(A),np.concatenate(b); s.AA,s.Ab=A.T@A,A.T@b; s.H=s.S.row(gx,gq,0,2); s.obs={k:(s.S.row(P[:,0],P@F.Q),P@F.W,N@F.W,P) for k,(P,N) in F.G.items()}
        s.q0=s.S.row
    def make(s,zc,th,hollow=0.,it=6):
        AA,Ab=s.AA.copy(),s.Ab.copy()
        for k,A,b,P in s.k:
            g=P[:,2]<zc(P[:,0])-(.3 if k=="cheek" else .8)
            if k=="front": g&=P[:,0]<-264
            AA+=A[g].T@A[g]; Ab+=A[g].T@b[g]
        C=np.c_[0*xs,0*xs+m2.Y,zc(xs)]; f=s.wc*3; R=s.S.row(xs,C@F.Q)*f; AA+=R.T@R; Ab+=R.T@(C@F.W*f)
        t=np.radians(th(xs)); m=(np.sin(t)*F.W[1]+np.cos(t)*F.W[2])/(np.sin(t)*F.Q[1]+np.cos(t)*F.Q[2]); cw=np.sin(t)*F.Q[1]+np.cos(t)*F.Q[2]
        R=s.S.row(xs,C@F.Q,0,1)*(s.ws*3*cw)[:,None]; AA+=R.T@R; Ab+=R.T@(m*s.ws*3*cw)
        # hollow all the way from the plate's line (or 2 under the strip) to the crease
        zi=np.where(gx<-296,PL(gx),-3.6); yi=np.where(gx<-296,10.3,np.interp(gx,[-296,-290,-280,-262],[9.5,16.5,20.3,22.5])); ql=yi*F.Q[1]+zi*F.Q[2]; qh=m2.Y*F.Q[1]+zc(gx)*F.Q[2]+.5
        dom=(gq>ql)&(gq<qh)&(gx<s.xh); H=-s.H[dom]; L=np.linalg.cholesky(AA+1e-9*np.eye(len(AA))); G=np.linalg.solve(L,H.T); u=np.linalg.solve(L,Ab)
        # min |L'c-u|^2, H c >= e : dual, non-negative least squares
        e=np.full(len(H),hollow); M_=np.vstack([G,(e-G.T@u)[None]]); y=np.zeros(len(M_)); y[-1]=1
        lam_,_=nnls(M_,y,maxiter=4000); res=M_@lam_-y
        c=np.linalg.solve(L.T,u-(G@lam_)/res[-1])
        if (H@c-e).min()<-1e-3: print("QP",(H@c-e).min())
        o=F.Patch(s.p,s.r); o.c=c; o.zc,o.th=zc,th; return o
    def dist(s,S):
        o={}
        for k,(A,h,n,P) in s.obs.items():
            e=A@S.c; d=(h-e)*n; y=P[:,1]+(e-h)*F.W[1]; o[k]=np.where(y>m2.Y,-np.minimum(abs(d),(23.4-P[:,1]).clip(0)),d)
        return o
WT=dict(cheek=1,metal=1,front=.6,bow=1,low=2,lowbone=1)
def run(p,r,lam,it,v0,**kw):
    M=B(p,r,lam,WT,**kw)
    def f(v,full=False):
        S=M.make(opt.crv(v[:4]),opt2.ang(v[4:]),HOL)
        if full: return S
        o=M.dist(S); J=sum(w*((o[k]**2).mean()+3*(np.clip(abs(o[k])-.35,0,None)**2).mean()) for k,w in dict(cheek=3,metal=1.5,front=1,bow=1,low=1).items())
        return J+1e4*max(0,.05-v[1])**2+1e-2*max(0,10-v[5])**2
    r_=minimize(f,v0,method="Nelder-Mead",options=dict(maxfev=it,initial_simplex=np.array([v0]+[np.array(v0)+np.eye(7)[i]*d for i,d in enumerate((.3,.03,.002,.002,4,4,4))])))
    return r_.x,f(r_.x,True),r_.fun
if __name__=="__main__":
    a=sys.argv[1]; p,r,lam,wc,ws=[float(x) for x in a.split(",")]; p,r=int(p),int(r); t=time.time()
    v,S,J=run(p,r,lam,900,[7.9,.05,.003,.007,58,11,-5],wc=wc,ws=ws); print("###",a,"J",round(J,4),np.round(v,4),round(time.time()-t,1)); m2.rep(S,S.zc,S.th)
    pickle.dump((p,r,S.c,v),open(f"scratch/skin/u_{a}.pkl","wb")); m2.secplot([S],f"scratch/skin/u_{a}.png",S.zc)
