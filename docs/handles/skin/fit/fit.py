import numpy as np
from scipy.special import comb
a=np.radians(57); W=np.array([0,np.cos(a),-np.sin(a)]); Q=np.array([0,np.sin(a),np.cos(a)])
D=np.load("scratch/skin/left.npz"); X0,X1,Q0,Q1=-326.,-258.,4.,25.
def bern(n,t,nu=0):
    t=np.asarray(t,float)
    if nu==0: return np.stack([comb(n,i)*t**i*(1-t)**(n-i) for i in range(n+1)],-1)
    b=bern(n-1,t,nu-1); z=np.zeros((*t.shape,1)); return n*(np.concatenate([z,b],-1)-np.concatenate([b,z],-1))
class Patch:
    def __init__(s,p,r): s.p,s.r=p,r
    def row(s,x,q,i=0,j=0):
        return (bern(s.p,(x-X0)/(X1-X0),i)[:,:,None]*bern(s.r,(q-Q0)/(Q1-Q0),j)[:,None,:]).reshape(len(x),-1)/(X1-X0)**i/(Q1-Q0)**j
    def h(s,x,q,i=0,j=0): return s.row(np.ravel(x),np.ravel(q),i,j)@s.c
    def pt(s,x,q): return np.c_[np.ravel(x),np.ravel(q)*Q[1]+s.h(x,q)*W[1],np.ravel(q)*Q[2]+s.h(x,q)*W[2]]
    def solve_y(s,x,y):
        """q where the surface is at half-width plane y (frame B)"""
        q=np.full(len(x),(y-6)/Q[1]+2.)
        for _ in range(60):
            f=q*Q[1]+s.h(x,q)*W[1]-y; d=Q[1]+s.h(x,q,0,1)*W[1]; q=np.clip(q-f/d,Q0-3,Q1+6)
        return q
    def solve_z(s,x,z):
        q=np.full(len(x),14.)
        for _ in range(60):
            f=q*Q[2]+s.h(x,q)*W[2]-z; d=Q[2]+s.h(x,q,0,1)*W[2]; q=np.clip(q-f/d,Q0-3,Q1+6)
        return q
def groups():
    o={}
    for k in D.files:
        P,N=D[k][:,:3],D[k][:,3:]; g=np.ones(len(P),bool)
        if k=="bow": g&=(N[:,2]<-.3)&(P[:,1]<20.4)&(P[:,1]>9.3)&(P[:,0]>-322)
        if k=="cheek": g&=(P[:,1]<21)|(P[:,0]>-303)
        if k in("low","lowbone"): g&=(P[:,2]>-5.0)&(P[:,0]>-294)&(P[:,0]<-274)
        o[k]=(P[g],N[g])
    return o
G=groups()
def edge():
    """underside of the metal at half-width 10.5, kept: the middle plate's own line"""
    z=np.load("scratch/skin/m/base/HandleLeft.npz"); X=z["X"][np.unique(z["T"][z["F"]==62])]; e=X[abs(X[:,1]-10.5)<.003]; return e[e[:,0].argsort()]
E=edge()
def fit(p,r,w=dict(cheek=1,metal=1,front=1,bow=.5,low=2,lowbone=1),we=6,wn=1.,lam=1.,extra=()):
    s=Patch(p,r); A,b=[],[]
    for k,(P,N) in G.items():
        f=w[k]*np.sqrt(300/len(P)); c=abs(N@W)      # normal distance
        A.append(s.row(P[:,0],P@Q)*(f*c)[:,None]); b.append(P@W*f*c)
        if k in("low","lowbone"):                     # same slope at the strip
            g=-(N@Q)/(N@W); gx=-N[:,0]/(N@W)
            A.append(s.row(P[:,0],P@Q,0,1)*f*wn); b.append(g*f*wn); A.append(s.row(P[:,0],P@Q,1,0)*f*wn); b.append(gx*f*wn)
    f=we*np.sqrt(300/len(E)); A.append(s.row(E[:,0],E@Q)*f); b.append(E@W*f)
    for x,y,z,ww in extra: q=np.array([0,y,z]); A.append(s.row(np.array([float(x)]),np.array([q@Q]))*ww); b.append(np.array([q@W])*ww)
    gx,gq=[v.ravel() for v in np.meshgrid(np.linspace(-324,-262,40),np.linspace(6,24,16))]
    for i,j,m in ((3,0,1),(2,1,1.7),(1,2,1.7),(0,3,1)): R=s.row(gx,gq,i,j)*m*np.sqrt(300/len(gx))*lam*30; A.append(R); b.append(np.zeros(len(R)))
    s.c=np.linalg.lstsq(np.vstack(A),np.concatenate(b),rcond=None)[0]; return s
def report(s):
    for k,(P,N) in G.items():
        d=(P@W-s.h(P[:,0],P@Q))*(N@W); i=abs(d).argmax(); print(f"  {k}: today outside new max {d.max():.2f} min {d.min():.2f} rms {d.std():.2f} at {P[i].round(1)}",end="")
        if k in("low","lowbone"):
            n=-s.h(P[:,0],P@Q,0,1)[:,None]*Q-s.h(P[:,0],P@Q,1,0)[:,None]*np.array([1,0,0])+W; n/=np.linalg.norm(n,axis=1)[:,None]; t=P[:,2]>-3.7; print("  turn deg at strip max",np.degrees(np.arccos(np.clip((n*N).sum(1),-1,1)))[t].max().round(1),end="")
        print()
    d=E@W-s.h(E[:,0],E@Q); print("  plate line max",abs(d).max().round(2))
    x=np.linspace(-324,-262,125); q=s.solve_y(x,23.4); c=s.pt(x,q); z=c[:,2]; sl=np.gradient(z,x); k=np.gradient(sl,x)
    print("  crease z",[(int(v),round(float(u),2)) for v,u in zip(x[::10],z[::10])]); print("  crease bend*1000",np.round(k[2:-2:8]*1e3,1))
if __name__=="__main__":
    import sys
    for p,r in ((3,3),(4,3),(5,3),(5,4),(6,4)):
        print("degree",p,r); report(fit(p,r,lam=.3))
