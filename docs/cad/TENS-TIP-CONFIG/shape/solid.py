import gmsh,numpy as np,trimesh,sys,time
from scipy.interpolate import BSpline,RectBivariateSpline
from scipy.ndimage import gaussian_filter
t0=time.time()
d=np.load('scratch/ctrl.npz');C,ks,kt=d['C'],d['ks'],d['kt'];NCS,NCT=C.shape[:2]
C=C.copy();C[0,:,0]=float(next((x[2:] for x in sys.argv if x.startswith('u=')),-20.9))
Cf=C[:,np.arange(NCT+3)%NCT]
S=np.array([57.0,-38.55])   # knob axis, part x,z
U=np.array([0.75328863,0.65769008]);U/=np.hypot(*U);W=np.array([-U[1],U[0]])
def part(q):  # u,w,z -> part frame, +y hand = -z side
    q=np.asarray(q,float); b=q[...,:1]*U+q[...,1:2]*W
    return np.stack([S[0]+b[...,0],q[...,2]-23.0,S[1]-b[...,1]],-1)
def halves():
    out=[]
    for a,b in((0,np.pi),(np.pi,2*np.pi)):
        sp=BSpline(kt,np.moveaxis(Cf,1,0),3)
        for x in(a,b):
            n=np.sum(np.abs(kt-x)<1e-9)
            sp=sp.insert_knot(x,3-n) if n<3 else sp
        t,c=sp.t,sp.c
        i0=np.where(np.abs(t-a)<1e-9)[0]; i1=np.where(np.abs(t-b)<1e-9)[0]
        lo,hi=i0[0]-1,i1[0]-1
        ker=t[(t>a+1e-9)&(t<b-1e-9)]
        cc=np.moveaxis(c[lo:hi+1],0,1); k=np.r_[[a]*4,ker,[b]*4]
        assert cc.shape[1]==len(k)-4,(cc.shape,len(k))
        out.append((cc,k))
    return out
def uniq(k): v,m=np.unique(np.round(k,12),return_counts=True); return v.tolist(),m.tolist()
gmsh.initialize();gmsh.option.setNumber('General.Terminal',0);o=gmsh.model.occ
gmsh.option.setNumber('Geometry.OCCUnionUnify',0)
def skin():
    f=[];ends=([],[])
    H=halves(); H[1][0][:,0]=H[0][0][:,-1]; H[1][0][:,-1]=H[0][0][:,0]
    for cc,k in H:
        X=part(cc); pt=[o.addPoint(*x) for v in range(X.shape[1]) for x in X[:,v]]
        ku,mu=uniq(ks);kv,mv=uniq(k)
        f.append(o.addBSplineSurface(pt,X.shape[0],degreeU=3,degreeV=3,knotsU=ku,knotsV=kv,multiplicitiesU=mu,multiplicitiesV=mv))
        for e,row in zip(ends,(0,-1)):
            p=[o.addPoint(*x) for x in X[row]]; e.append((p,kv,mv))
    for (p,kv,mv),(q,kw,mw) in ends:
        q=[p[-1],*q[1:-1],p[0]]
        f.append(o.addPlaneSurface([o.addCurveLoop([o.addBSpline(p,degree=3,knots=kv,multiplicities=mv),o.addBSpline(q,degree=3,knots=kw,multiplicities=mw)])]))
    return [(3,o.addVolume([o.addSurfaceLoop(f,sewing=True)]))]
m=trimesh.load('scratch/tipB_uw.stl')
def cyl(r,y0,y1): return (3,o.addCylinder(S[0],y0-23,S[1],0,y1-y0,0,r))
def dimple():
    u=np.linspace(-14.45,-7.0,70);w=np.linspace(-4.2,4.2,60);g=np.stack(np.meshgrid(u,w,indexing='ij'),-1).reshape(-1,2)
    loc,ir,_=m.ray.intersects_location(np.c_[g,np.full(len(g),30.)],np.tile([0,0,-1.],(len(g),1)),multiple_hits=False)
    z=np.full(len(g),19.);z[ir]=loc[:,2]; dep=np.clip(19-z.reshape(70,60),0,None); dep=gaussian_filter(dep,1.6,mode='nearest')
    sm=lambda x:(lambda q:q*q*(3-2*q))(np.clip(x,0,1)); dep=dep*sm((-7.2-u)/.9)[:,None]*sm((4.0-abs(w))/.8)[None]; tz=19.04-dep
    k=3;un=np.linspace(u[0],u[-1],22);wn=np.linspace(w[0],w[-1],20)
    Z=RectBivariateSpline(u,w,tz,s=.3)(un,wn); print('dimple deepest',19-Z.min(),flush=True)
    wires=[]
    P=part(np.stack([*np.meshgrid(un,wn,indexing='ij'),Z],-1))
    # interpolate: control = fit, tiny difference; greville grid
    ku=np.r_[[un[0]]*4,np.linspace(un[0],un[-1],20)[1:-1],[un[-1]]*4];kw=np.r_[[wn[0]]*4,np.linspace(wn[0],wn[-1],18)[1:-1],[wn[-1]]*4]
    gu=np.array([ku[i+1:i+4].mean() for i in range(22)]);gw=np.array([kw[i+1:i+4].mean() for i in range(20)])
    Z=RectBivariateSpline(u,w,tz,s=.3)(gu,gw)
    X=part(np.stack([*np.meshgrid(gu,gw,indexing='ij'),Z],-1))
    pt=[o.addPoint(*x) for v in range(20) for x in X[:,v]]
    a,b=uniq(ku);c,e=uniq(kw)
    f=o.addBSplineSurface(pt,22,degreeU=3,degreeV=3,knotsU=a,knotsV=c,multiplicitiesU=b,multiplicitiesV=e)
    return [v for v in o.extrude([(2,f)],0,3,0) if v[0]==3]
def tip():
    s=skin(); o.synchronize(); print('skin',o.getMass(*s[0]),flush=True)
    R=15.1
    cut=[(3,o.addBox(20,-40,-80,80,26,80)),cyl(R,19,26)]   # below z 9 ; the knob's round clearance
    s=o.cut(s,cut)[0]; print('cut',[round(o.getMass(*e),1) for e in s],flush=True)
    s=o.cut(s,dimple())[0]; print('dimple',[round(o.getMass(*e),1) for e in s],flush=True)
    return s
def half(u0,sgn):   # everything ahead of u0 along the pull, for one hand
    q=part(np.array([[u0,-60,9],[u0+80,-60,9],[u0+80,60,9],[u0,60,9]])); q[:,2]*=sgn
    p=[o.addPoint(x[0],-40,x[2]) for x in q]
    return [e for e in o.extrude([(2,o.addPlaneSurface([o.addCurveLoop([o.addLine(p[i],p[(i+1)%4]) for i in range(4)])]))],0,60,0) if e[0]==3]
def keep():
    return [(3,o.addBox(-10,-30,-30,34.5,60,60)),(3,o.addBox(-10,-30,-8.8,43,60,17.6)),(3,o.addBox(-10,-30,-1.9,46.6,60,3.8)),
            *[(3,o.addCylinder(57.0,-40,z,0,60,0,7.6)) for z in(-38.55,)]]
def save(v,name):
    o.synchronize(); o.remove([e for e in gmsh.model.getEntities(3) if e not in v],recursive=True); o.synchronize()
    for dim in(2,1,0):
        up={abs(t) for e in gmsh.model.getEntities(dim+1) for _,t in gmsh.model.getBoundary([e],oriented=False)}
        o.remove([(dim,t) for _,t in gmsh.model.getEntities(dim) if t not in up]); o.synchronize()
    print(name,'solids',[round(o.getMass(*e),1) for e in v],'faces',len(gmsh.model.getEntities(2)),'box',np.round(gmsh.model.getBoundingBox(-1,-1),2).tolist(),round(time.time()-t0),'s',flush=True)
    gmsh.write(f'scratch/{name}'+next((x for x in sys.argv if x.startswith('u=')),'')+'.step')
def load(n): return [e for e in o.importShapes(f'scratch/tens_topo/{n}_h.step') if e[0]==3]
if __name__=='__main__':
    if 'clean' in sys.argv:
        save(load('swell'),'clean_whole'); gmsh.clear()
        save(o.cut(load('swell'),keep())[0],'clean_new')
    if 'fusion' in sys.argv:
        a=tip(); 
        mid=o.cut(load('tie'),half(-20.9,1))[0]; mid=[max(mid,key=lambda e:o.getMass(*e))]
        N=o.fuse(mid,a)[0]; save(N,'fusion_whole'); gmsh.clear()
        N=[e for e in o.importShapes('scratch/fusion_whole'+next((x for x in sys.argv if x.startswith('u=')),'')+'.step') if e[0]==3]
        save(o.cut(N,keep())[0],'fusion_new')
