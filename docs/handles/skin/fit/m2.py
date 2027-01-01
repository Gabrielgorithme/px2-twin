import sys; sys.path.insert(0,"scratch/skin")
import fit as F, numpy as np
from try2 import crease
from scipy.interpolate import PchipInterpolator, CubicSpline
Y=23.4
def build(p,r,zc,th,lam=.1,wc=3,ws=3,w=None,we=6,wn=2.,xs=np.linspace(-325,-260,34)):
    s=F.Patch(p,r); A,b=[],[]
    ww=dict(cheek=1,metal=1,front=.6,bow=.4,low=2,lowbone=1); ww.update(w or {})
    for k,(P,N) in F.G.items():
        g=np.ones(len(P),bool)
        if k in("cheek","front"): g=P[:,2]<zc(P[:,0])-.8
        if k=="front": g&=P[:,0]<-264
        P,N=P[g],N[g]; f=ww[k]*np.sqrt(300/len(P)); c=abs(N@F.W)
        A.append(s.row(P[:,0],P@F.Q)*(f*c)[:,None]); b.append(P@F.W*f*c)
        if k in("low","lowbone"):
            g=-(N@F.Q)/(N@F.W); gx=-N[:,0]/(N@F.W)
            A.append(s.row(P[:,0],P@F.Q,0,1)*f*wn); b.append(g*f*wn); A.append(s.row(P[:,0],P@F.Q,1,0)*f*wn); b.append(gx*f*wn)
    E=F.E; f=we*np.sqrt(300/len(E)); A.append(s.row(E[:,0],E@F.Q)*f); b.append(E@F.W*f)
    C=np.c_[0*xs,0*xs+Y,zc(xs)]; f=wc*3; A.append(s.row(xs,C@F.Q)*f); b.append(C@F.W*f)
    t=np.radians(th(xs)); m=(np.sin(t)*F.W[1]+np.cos(t)*F.W[2])/(np.sin(t)*F.Q[1]+np.cos(t)*F.Q[2]); cw=np.sin(t)*F.Q[1]+np.cos(t)*F.Q[2]
    A.append(s.row(xs,C@F.Q,0,1)*(ws*3*cw)[:,None]); b.append(m*ws*3*cw)
    gx,gq=[v.ravel() for v in np.meshgrid(np.linspace(-324,-262,40),np.linspace(6,24,16))]
    for i,j,mm in ((3,0,1),(2,1,1.7),(1,2,1.7),(0,3,1)): R=s.row(gx,gq,i,j)*mm*np.sqrt(300/len(gx))*lam*30; A.append(R); b.append(np.zeros(len(R)))
    s.c=np.linalg.lstsq(np.vstack(A),np.concatenate(b),rcond=None)[0]; return s
def solve(s,x,axis,val,guess):
    q=np.array(guess,float)
    for _ in range(40):
        f=q*F.Q[axis]+s.h(x,q)*F.W[axis]-val; d=F.Q[axis]+s.h(x,q,0,1)*F.W[axis]; q=q-np.clip(f/np.where(abs(d)<.05,.05*np.sign(d+1e-9),d),-1,1)
    return q
def rep(s,zc,th):
    for k,(P,N) in F.G.items():
        q=P@F.Q; d=(P@F.W-s.h(P[:,0],q))*(N@F.W)
        new_y=s.pt(P[:,0],q)[:,1]
        # where the master is outside the side plane, the plane is the skin
        g=new_y>Y; d=np.where(g,-np.minimum(abs(d),(23.4-P[:,1]).clip(0)),d); i=abs(d).argmax()
        print(f"  {k}: cut up to {d.max():.2f} added up to {-d.min():.2f} rms {np.sqrt((d**2).mean()):.2f} worst at {P[i].round(1)}",end="")
        if k in("low","lowbone"):
            n=-s.h(P[:,0],q,0,1)[:,None]*F.Q-s.h(P[:,0],q,1,0)[:,None]*np.array([1,0,0])+F.W; n/=np.linalg.norm(n,axis=1)[:,None]; t=P[:,2]>-3.7; print("  turn deg at strip",np.degrees(np.arccos(np.clip((n*N).sum(1),-1,1)))[t].max().round(1),end="")
        print()
    E=F.E; print("  plate line max",abs(E@F.W-s.h(E[:,0],E@F.Q)).max().round(2))
    x=np.linspace(-324,-262,125); q=solve(s,x,1,Y,23.4*F.Q[1]+zc(x)*F.Q[2]); z=s.pt(x,q)[:,2]; sl=np.gradient(z,x); k=np.gradient(sl,x); hq=s.h(x,q,0,1); ang=np.degrees(np.arctan2(F.Q[1]+hq*F.W[1],F.Q[2]+hq*F.W[2]))
    i=np.arange(0,125,8); print("  crease x",x[i].round(0).astype(int).tolist()); print("   z ",z[i].round(2).tolist()); print("   1000k",(k[2:-2][i[:-1]]*1e3).round(1).tolist()); print("   angle from side",ang[i].round(0).astype(int).tolist())
def secplot(S,out,zc):
    import matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
    fig,ax=plt.subplots(2,1,figsize=(24,15)); xs=[-322,-318,-314,-311,-308,-305,-302,-299,-296,-293,-290,-287,-284,-281,-278,-274,-270,-265]
    al=np.vstack([F.D[k] for k in F.D.files])
    for i,x in enumerate(xs):
        a=ax[i//9]; o=(i%9)*16; P=al[abs(al[:,0]-x)<.2]; a.plot(P[:,1]+o,P[:,2],"k.",ms=2)
        for s,c in zip(S,("r","b","g")):
            q=np.linspace(3,26,150); p=s.pt(np.full(150,x),q); g=(p[:,1]>8)&(p[:,1]<24.5); a.plot(p[g,1]+o,p[g,2],c,lw=.8)
        a.text(10+o,11,x); a.axhline(-3,lw=.3); a.axvline(23.4+o,lw=.3)
    for a in ax: a.set_aspect("equal"); a.set_ylim(-9,12); a.set_xlim(5,155)
    plt.tight_layout(); plt.savefig(out,dpi=75)
if __name__=="__main__":
    # today's own angle at the crease
    c=F.D["cheek"]; 
    zc=crease([(-322,6.3,1),(-313,5.35,2),(-299,4.6,2),(-292,3.9,1),(-281,1.9,2),(-274,0,2),(-262,-3.3,2)],3)
    th=PchipInterpolator([-326,-313,-305,-299,-293,-287,-281,-274,-262,-255],[86,84,76,65,47,32,23,17,11,9])
    S=[]
    for p,r in ((4,3),(5,3),(5,4),(6,4)):
        s=build(p,r,zc,th); print("deg",p,r); rep(s,zc,th); S.append(s)
    secplot([S[1],S[3]],"scratch/skin/s2.png",zc)
