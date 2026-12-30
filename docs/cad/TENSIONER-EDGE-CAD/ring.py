"""One Tensioner STEP -> glued joint (the audit's mkdeck2.py), both holds, 3 unit loads + 30 natural shapes in CalculiX on the second PC -> ringing over the 30 dry fires.
    ring.py mesh <name> <step> [h_edge]     ring.py deck <name> <grip|lip>     ring.py run <name>_<hold> ...     ring.py post <name> <hold> [all]
Everything simulated on assumed inputs. Frame B, mm, N, MPa. Same joint, loads, hold and histories as PARTS-RING (docs/dryfire/ring_parts).
As run on 2026-12-30, except the paths, now relative; Mo is PARTS-RING's modal.py. Histories: hist.py says where they come from."""
import sys, os, json, time, numpy as np
from pathlib import Path
REPO=Path(__file__).resolve().parents[3]; sys.path[:0]=[str(REPO),str(REPO/'docs/dryfire/ring_parts')]
from tools.fe.case import settings
HERE=str(REPO/'scratch/tensioner_edge')+'/'; os.makedirs(HERE,exist_ok=True); CACHE=str(settings()['cache'])+'/tensioner_edge_'
import modal as Mo
import hist as H
LOWEDGE=[(-223.2,9.9,15.4),(-221.4,10.8,16.4),(-219.9,12.1,16.0),(-218.8,13.6,14.0),(-218.3,14.5,11.2)]
TOP=(-219.28,12.73,22.0)
def mesh(name,step,hl=0.35,extra=()):
    import gmsh
    from docs.dryfire.parts import chamfer as C
    c=C.whole_case("cad_light"); a=dict(c["geometry"]["args"]); a["shape"]=dict(C.NOW,step=step)
    gmsh.initialize(); gmsh.option.setNumber("General.Terminal",0); gmsh.option.setNumber("General.NumThreads",4)
    try:
        C.whole_build(gmsh,**a); gmsh.model.occ.synchronize()
        X,T,B=Mo.grab(gmsh,3.2,[(b["at"],b["r"],1.6) for b in c["refine"]]+[(p,1.7,hl) for p in LOWEDGE]+[(TOP,2.0,0.5),((-201.1,12.2,18.9),1.5,0.5)]+[tuple(e) for e in extra])
    finally: gmsh.finalize()
    lo=[X[np.unique(T[B==b])] for b in range(3)]
    order=sorted(range(3),key=lambda b:(np.ptp(lo[b][:,0])<50,-lo[b][:,2].min())); B=np.argsort(order)[B]
    rng=np.random.default_rng(0); pts=np.vstack([Mo.BARY,np.eye(4),[[0.5*(k in e) for k in range(4)] for e in Mo.EDGE],rng.dirichlet(np.ones(4),200)]); tot=0
    for it in range(10):
        d=[]
        for L in pts:
            dd=Mo.dshape(L); dd=dd[:,:3]-dd[:,3:]; d.append(np.linalg.det(np.einsum('ni,enk->eik',dd,X[T])))
        d=np.array(d); bad=np.flatnonzero((d/d[:4].mean(0)[None]).min(0)<0.05)
        if not len(bad): break
        tot+=len(bad)
        for e in bad:
            for n,(i,j) in enumerate(Mo.EDGE): X[T[e,4+n]]=(X[T[e,i]]+X[T[e,j]])/2
    print(name,'nodes',len(X),'tets',len(T),'straightened',tot,'left',len(bad),flush=True)
    np.savez(HERE+f'mesh_{name}.npz',nodes=X,tets=T,body=B,step=step,hl=hl)
def deck(name,hold):
    m=np.load(HERE+f'mesh_{name}.npz'); X,T,B=m['nodes'],m['tets'],m['body'].astype(int); N=len(X)
    HOLE=np.array([-190.49,38.5]); Dj=np.array([3858.9,3346.9]); Dj/=np.linalg.norm(Dj)
    F={1:(0,1,2),2:(0,3,1),3:(1,3,2),4:(2,3,0)}
    def pf(body,zc):
        E=np.flatnonzero(B==body); o=[]
        for f,ix in F.items():
            p=X[T[E][:,list(ix)]]; k=(abs(p[:,:,2]-zc)<2e-3).all(1)&(np.linalg.norm(p[:,:,:2].mean(1)-HOLE,axis=1)<14.5); o+=[(int(e)+1,f) for e in E[k]]
        return o
    surf={'A_TOP':pf(0,19.0),'K_BOT':pf(1,19.0),'A_BOT':pf(0,9.0),'W_TOP':pf(2,9.06),'K_TOP':pf(1,24.0),'H_BOT':pf(2,24.0)}
    assert all(len(v)>20 for v in surf.values()),{k:len(v) for k,v in surf.items()}
    kn=np.unique(T[B==1]); c=(X[kn][:,:2].min(0)+X[kn][:,:2].max(0))/2; d=X[kn][:,:2]-c; r=np.hypot(*d.T)
    g=kn[(r<7.95)&(r>7.0)&(X[kn][:,2]>19.7)&(X[kn][:,2]<22.2)&(d@Dj<0)]
    unit={'pull':np.r_[Dj,0],'down':np.array([0,0,-1.0]),'side':np.r_[-Dj[1],Dj[0],0]}
    arm=np.zeros(N,bool); arm[np.unique(T[B==0])]=True
    mir=np.flatnonzero(abs(X[:,1]+0.05)<1e-3)
    held=np.flatnonzero((abs(X[:,1]-10.5)<1e-3)&(X[:,0]>-251.001)&(X[:,0]<-224.499)&(X[:,2]>12.99)&(X[:,2]<23.5)&arm) if hold=='grip' else np.flatnonzero((abs(X[:,2]-23.0)<1e-3)&(X[:,0]<=-235.6)&arm)
    print(name,hold,'groove',len(g),'mirror',len(mir),'held',len(held)); assert min(len(g),len(mir),len(held))>20
    o=['*HEADING','TENSIONER-EDGE','*NODE, NSET=NALL']+[f'{i+1},{x:.9g},{y:.9g},{z:.9g}' for i,(x,y,z) in enumerate(X)]
    for b,(E,nu,rho) in enumerate([(71700,0.33,2.81e-9),(71700,0.33,2.81e-9),(210000,0.3,7.85e-9)]):
        o.append(f'*ELEMENT, TYPE=C3D10, ELSET=B{b}'); o+=[f'{e+1},'+','.join(str(n+1) for n in T[e]) for e in np.flatnonzero(B==b)]
        o+=[f'*MATERIAL, NAME=M{b}','*ELASTIC',f'{E},{nu}','*DENSITY',f'{rho}',f'*SOLID SECTION, ELSET=B{b}, MATERIAL=M{b}']
    for k,v in surf.items(): o+=[f'*SURFACE, NAME={k}, TYPE=ELEMENT']+[f'{e},S{f}' for e,f in v]
    for k,(s,ms) in enumerate([('A_TOP','K_BOT'),('A_BOT','W_TOP'),('K_TOP','H_BOT')]): o+=[f'*TIE, NAME=T{k}, POSITION TOLERANCE=0.1, ADJUST=NO',f'{s},{ms}']
    ns=lambda n,a:[f'*NSET, NSET={n}']+[','.join(str(i+1) for i in a[k:k+12]) for k in range(0,len(a),12)]
    o+=ns('MIR',mir)+ns('HELD',held)+ns('GROOVE',g)+['*BOUNDARY','MIR,2,2','HELD,1,3']
    for cn in unit: o+=['*STEP','*STATIC, SOLVER=PARDISO','*CLOAD, OP=NEW']+[f'GROOVE,{k+1},{1000*unit[cn][k]/len(g):.8e}' for k in range(3)]+['*NODE FILE','U','*EL FILE','S','*END STEP']
    o+=['*STEP','*FREQUENCY, SOLVER=PARDISO','30','*NODE FILE','U','*EL FILE','S','*END STEP']
    j=f'{name}_{hold}'; dd=CACHE+j; os.makedirs(dd,exist_ok=True); open(f'{dd}/{j}.inp','w',newline='\n').write('\n'.join(o)+'\n')
    np.savez(HERE+f'meta_{j}.npz',groove=g,held=held,**{'unit_'+k:v for k,v in unit.items()}); print(f'{dd}/{j}.inp',N)
def run(j):
    from pathlib import Path
    from tools.fe.ccx import run_ccx
    t=time.time(); n=int(np.load(HERE+f"mesh_{j.rsplit('_',1)[0]}.npz")['nodes'].shape[0])
    r=run_ccx(Path(CACHE+j+f'/{j}.inp'),where='winder',timeout_s=3000,hint=dict(n_nodes=n,nonlinear=False,expect_s=120,peak_gb=3)); print(j,r,round(time.time()-t),flush=True)
def frd(path,N):
    c=path+'.npz'
    if os.path.exists(c): z=np.load(c); return z['U'],z['S']
    U,S,name=[],[],None
    with open(path,'rb') as f:
        for ln in f:
            if ln.startswith(b' -4'):
                name=ln[3:].split()[0].decode(); nc={'DISP':3,'STRESS':6}.get(name)
                if nc: a=np.zeros((N,nc),np.float32)
            elif ln.startswith(b' -1') and name in('DISP','STRESS'): a[int(ln[3:13])-1]=[float(ln[13+12*k:25+12*k]) for k in range(a.shape[1])]
            elif ln.startswith(b' -3') and name in('DISP','STRESS'): (U if name=='DISP' else S).append(a); name=None
    U,S=np.array(U),np.array(S); np.savez(c,U=U,S=S); return U,S
def mises(s):
    a,b,c,d,e,f=np.moveaxis(s,-1,0); return np.sqrt(0.5*((a-b)**2+(b-c)**2+(c-a)**2)+3*(d*d+e*e+f*f))
def comb(ss,sn,p,q):
    """stress(node, time, 6) = static x load + shapes x lag, by one matrix product"""
    n,_,k=sn.shape; v=(sn.reshape(n*6,k).astype(np.float32)@q.T.astype(np.float32)).reshape(n,6,-1)+ss.astype(np.float32)[:,:,None]*p.astype(np.float32)[None,None,:]
    return np.moveaxis(v,1,2)
class Case:
    def __init__(s,name,hold):
        s.name,s.hold=name,hold; j=f'{name}_{hold}'; z=np.load(HERE+f'mesh_{name}.npz'); s.X,s.T,s.B=z['nodes'],z['tets'],z['body'].astype(int); N=len(s.X)
        U,S=frd(CACHE+j+f'/{j}.frd',N); L=open(CACHE+j+f'/{j}.dat').read().split('\n'); i=next(k for k,l in enumerate(L) if 'E I G E N V A L U E   O U T P U T' in l); fr=[]
        for l in L[i+5:]:
            p=l.split()
            if len(p)>=4 and p[0].isdigit(): fr.append(float(p[3]))
            elif fr: break
        s.fr=np.array(fr); nm=len(fr); s.w=2*np.pi*s.fr; m=np.load(HERE+f'meta_{j}.npz'); ids=m['groove']
        s.Us,s.Ss,s.Um,s.Sm=U[:3].astype(float)/1000,S[:3].astype(float)/1000,U[3:3+nm].astype(float),S[3:3+nm].astype(float)
        s.G=np.array([[(s.Um[n][ids]@m['unit_'+c]).sum()/len(ids) for n in range(nm)] for c in ('pull','down','side')])
        s.arm=np.zeros(N,bool); s.arm[np.unique(s.T[s.B==0])]=True; s.kn=np.unique(s.T[s.B==1])
        x,y,zz=s.X.T; near=s.arm&(x>-226)&(x<-213.5)&(y>8)&(y<24); far=np.hypot(x+190.49,y-38.5)>13.5
        s.Z={'corner_low':near&(zz<18.6),'corner_mid':near&(zz>=18.6)&(zz<21),'corner_top':near&(zz>=21)&(x<-217.0),'root':s.arm&(x>-218)&(x<-184)&(y>15)&(y<27)&(zz>17.95)&~(near&(zz<18.6)),
             'middle':s.arm&(x>-213.5)&(x<-190)&(y<15)&(np.linalg.norm(s.X-np.array([-201.1,12.2,18.9]),axis=1)>2.6),'mid_front':s.arm&(np.linalg.norm(s.X-np.array([-201.1,12.2,18.9]),axis=1)<=2.6),'arm_out':s.arm&(y>24)&far,'knob_hole':s.arm&~far}
P=None
def loads():
    global P
    if P is None: P=np.array([np.load(H.SRC/f'dry_{i:02d}.npz')['h'][:23800,2].astype(float) for i in range(30)])
    return P
def modal_resp(w,zeta):
    """d_n(t)=w^2 q_n/g_n under the load itself, exact for a load linear between samples (1 us); starts at rest under P[0]. (runs, t/4, modes)"""
    from scipy.signal import cont2discrete, lfilter
    P=loads(); out=np.empty((P.shape[0],len(range(0,P.shape[1],4)),len(w)),np.float32)
    for n,wn in enumerate(w):
        b,a,_=cont2discrete(([wn*wn],[1,2*zeta*wn,wn*wn]),1e-6,method='foh'); out[:,:,n]=(P[:,:1]+lfilter(np.ravel(b),a,P-P[:,:1],axis=1))[:,::4]
    return out
def ringing(c,zeta,down=0.0,zones=None,keep=60,R=None):
    P=loads(); R=modal_resp(c.w,zeta) if R is None else R; gl=(c.G[0]+down*c.G[1])/c.w**2; res={}
    A=(R-P[:,::4][:,:,None])*gl.astype(np.float32); Pt=P[:,::4]; ns=A.shape[1]
    for zn,mask in c.Z.items():
        if zones and zn not in zones: continue
        i=np.flatnonzero(mask); ss=c.Ss[0][i]+down*c.Ss[1][i]; sn=np.moveaxis(c.Sm[:,i,:],0,2)
        # shortlist: exact on a coarse time grid of three runs, plus the static highest
        q=A[[3,11,22]][:,1250:3000:8].reshape(-1,A.shape[2]); pt=Pt[[3,11,22]][:,1250:3000:8].ravel(); est=np.zeros(len(i))
        for ch in np.array_split(np.arange(len(pt)),12):
            est=np.maximum(est,mises(comb(ss,sn,pt[ch],q[ch])).max(1))
        kk=np.unique(np.r_[np.argsort(-est)[:keep],np.argsort(-mises(ss))[:10]])
        v=np.zeros((len(P),2)); who=np.zeros(len(P),int); peak=np.zeros((len(P),len(kk)))
        for r in range(len(P)):
            for ch in np.array_split(np.arange(ns),4):
                V=mises(comb(ss[kk],sn[kk],Pt[r,ch],A[r,ch])); m=V.max(1)
                if m.max()>v[r,0]: v[r]=m.max(),ch[V[m.argmax()].argmax()]*4e-3; who[r]=m.argmax()
                peak[r]=np.maximum(peak[r],m)
        p90=np.percentile(peak,90,axis=0); top=kk[p90.argmax()]
        res[zn]=dict(ring=round(float(np.percentile(v[:,0],90)),1),u=round(float(np.percentile(v[:,0],90))/460,3),worst=round(float(v[:,0].max()),1),at_once=round(float(mises(ss).max()*np.percentile(P.max(1),90)),1),ms=round(float(np.median(v[:,1])),2),at=c.X[i[top]].round(2).tolist())
        c.last=dict(i=i[kk],p90=p90,zone=zn) if zn=='corner_low' else getattr(c,'last',None)
    return res
def post(name,hold,which='all'):
    c=Case(name,hold); out=dict(name=name,hold=hold,Hz=c.fr[:4].round(0).tolist(),nodes=len(c.X),knob_z_per_kN=[round(float(c.Us[k][c.kn,2].mean()*1000),4) for k in (0,1)],cases={}); print(name,hold,out['Hz'],flush=True)
    runs=[('2 %',.02,0),('5 %',.05,0),('2 %, 0.5 deg down',.02,.0087)]
    if which=='all': runs+=[('2 %, 0.5 deg up',.02,-.0087),('5 %, 0.5 deg down',.05,.0087),('5 %, 0.5 deg up',.05,-.0087),('10 %',.10,0)]
    R={}
    for n,z,d in runs:
        if z not in R: R[z]=modal_resp(c.w,z)
        r=out['cases'][n]=ringing(c,z,d,R=R[z]); print(f'  {n:20s}',{k:(v["u"],v["at"]) if v["u"]>0.45 else v["u"] for k,v in r.items()},'at once low/top',r['corner_low']['at_once'],r['corner_top']['at_once'],flush=True)
        if n=='2 %':
            o=np.argsort(-c.last['p90'])[:14]; out['low_edge_2pct']=[(round(float(c.last['p90'][q])),c.X[c.last['i'][q]].round(2).tolist()) for q in o]
    json.dump(out,open(HERE+f'out_{name}_{hold}.json','w',newline='\n'),indent=1); return out
if __name__=='__main__':
    a=sys.argv[1:]
    if a[0]=='mesh': mesh(a[1],a[2],float(a[3]) if len(a)>3 else 0.35)
    elif a[0]=='deck': deck(a[1],a[2])
    elif a[0]=='run': [run(j) for j in a[1:]]
    elif a[0]=='post': post(a[1],a[2],a[3] if len(a)>3 else 'all')
    elif a[0]=='try':      # name step h: lip hold only, 5 and 2 %
        mesh(a[1],a[2],float(a[3]) if len(a)>3 else 0.35); deck(a[1],'lip'); run(a[1]+'_lip'); post(a[1],'lip','two')
    elif a[0]=='go':      # name step h: everything, both holds
        mesh(a[1],a[2],float(a[3]) if len(a)>3 else 0.35)
        for h in ('lip','grip'): deck(a[1],h)
        for h in ('lip','grip'): run(f'{a[1]}_{h}')
        for h in ('lip','grip'): post(a[1],h,'all')
