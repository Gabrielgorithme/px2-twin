"""points for cheek.py: today's upper wood face read from the STEP, then the surface that changes its bend least while keeping the edges (bicubic, edges weighted 30 to 1) -> scratch/rear/cheeklead.npy. Two steps: cheek_fit.py read (build123d), cheek_fit.py fit"""
import sys; sys.path.insert(0,"docs/handles/rear"); step=sys.argv[1]; sys.argv=["x"]
if step=="read":
    import build123d as b, numpy as np, shapes as S
    n="HandleCheekLeft"; p=S.part(n).solids()[0]; f=max((q for q in p.faces() if q.geom_type==b.GeomType.BSPLINE),key=lambda q:q.area)
    a=np.radians(57); w=np.array([0,np.cos(a),-np.sin(a)]); q_=np.array([0,np.sin(a),np.cos(a)])
    I=[]
    for x in np.arange(-313.5,-280.3,.5):
        for c in np.arange(5,30,.35):
            o=np.array([x,0,0])+q_*c+w*60
            h=f.find_intersection_points(b.Axis(tuple(o),tuple(-w)))
            if h: I.append(tuple(h[0][0]))
    I=np.array(I)
    E=[];T=[]
    for k,e in enumerate(f.outer_wire().edges()):
        P=np.array([tuple(e@t) for t in np.linspace(0,1,40)]); E.append(P); T+= [k]*40
    E=np.vstack(E); T=np.array(T)
    np.savez("scratch/rear/cheekpts.npz",I=I,E=E,T=T)
    sys.exit()
import numpy as np
from scipy.interpolate import BSpline
d=np.load("scratch/rear/cheekpts.npz"); I,E,T=d["I"],d["E"],d["T"]
a=np.radians(57); w=np.array([0,np.cos(a),-np.sin(a)]); q_=np.array([0,np.sin(a),np.cos(a)])
k=T!=4; E,T=E[k],T[k]; I=I[I[:,0]<-283]
al=np.vstack([I,E]); X,Q,H=al[:,0],al@q_,al@w
kn=lambda lo,hi,n: np.r_[[lo]*3,np.linspace(lo,hi,n),[hi]*3]
B=lambda t,x,nu=0: np.column_stack([BSpline(t,np.eye(len(t)-4)[i],3)(x,nu=nu) for i in range(len(t)-4)])
tx,tq=kn(-314.2,-279.8,19),kn(Q.min()-.3,Q.max()+.3,9)
T2=lambda x,q,a=0,b=0:(B(tx,x,a)[:,:,None]*B(tq,q,b)[:,None,:]).reshape(len(x),-1)
gx,gq=[v.ravel() for v in np.meshgrid(np.linspace(-314,-280,69),np.linspace(Q.min(),Q.max(),41))]
near=np.array([np.hypot(X-x,Q-q).min()<.6 for x,q in zip(gx,gq)])
A=T2(X,Q); P=[T2(gx,gq,2,0),1.41*T2(gx,gq,1,1),T2(gx,gq,0,2)]; J=[T2(gx,gq,3,0),T2(gx,gq,2,1)*1.7,T2(gx,gq,1,2)*1.7,T2(gx,gq,0,3)]
def show(c,t):
    r=A@c-H; re=r[len(I):]; x,y,m=[(p@c)[near] for p in (P[0],P[1]/1.41,P[2])]
    k1=(x+m)/2+np.hypot((x-m)/2,y); k2=(x+m)/2-np.hypot((x-m)/2,y)
    i=np.argmax(k1); print(t,"bend in/out max",round(k1.max(),3),round(k2.min(),3),"in at x",round(gx[near][i]),"| inside max",round(abs(r[:len(I)]).max(),2),"rms",round(r[:len(I)].std(),3),"| edge miss",[round(abs(re[T==i]).max(),3) for i in (0,5,1,2,3)])
wt=np.r_[np.full(len(I),.3),np.full(len(E),10.)]
c=np.linalg.lstsq(np.vstack([A*wt[:,None]]+[q*np.sqrt(.1) for q in J]),np.r_[H*wt,np.zeros(sum(len(q) for q in J))],rcond=None)[0]
show(c,"chosen")
G=[]
for x in np.arange(-312,-281,2.5):
    for q in np.arange(Q.min(),Q.max(),1.6):
        if np.hypot(X-x,Q-q).min()<.5:
            p=np.array([x,0,0])+q_*q+w*float((T2(np.array([x]),np.array([q]))@c)[0])
            if np.linalg.norm(d["E"]-p,axis=1).min()>1.3: G.append(p)
np.save("scratch/rear/cheeklead.npy",np.array(G)); print("lead",len(G))
