import sys, math, numpy as np, time
sys.path.insert(0,'docs/as_size')
import cam_post_fe as cp, fe3d
from fe3d import fe
import gmsh
C=cp.C
def build(h, r_lo=0.25, r_hi=1.0, split=225.0):
    gmsh.initialize(); gmsh.option.setNumber("General.Terminal",0); gmsh.option.setNumber("Geometry.Tolerance",1e-3)
    occ=gmsh.model.occ; z0,zt=-4.0,0.3
    disc=occ.addCylinder(0,0,z0,0,0,zt-z0,11.0)
    a0,a1=math.radians(-176.94),math.radians(-272.36); fcx,fcy=12.3541,3.064
    pts=[(10.9843,0.5868),(fcx+1.5*math.cos(a0),fcy+1.5*math.sin(a0)),(fcx+1.5*math.cos(a1),fcy+1.5*math.sin(a1)),(12.1041,12.5309),(-1.3102,10.9217)]
    pp=[occ.addPoint(x,y,z0) for x,y in pts]; ll=[occ.addLine(pp[k],pp[(k+1)%5]) for k in range(5)]
    s=occ.addPlaneSurface([occ.addCurveLoop(ll)]); poly=[d for d in occ.extrude([(2,s)],0,0,zt-z0) if d[0]==3]
    pil=occ.addCylinder(C[0],C[1],z0,0,0,zt-z0,4.0); lug,_=occ.fuse(poly,[(3,pil)])
    fil=occ.addCylinder(fcx,fcy,z0-1,0,0,6,1.5); lug,_=occ.cut(lug,[(3,fil)])
    # post split into two halves by the vertical plane through C at `split` deg
    post=occ.addCylinder(C[0],C[1],zt,0,0,4.0-zt,4.0)
    tor=occ.addTorus(C[0],C[1],2.1,4.0,1.5); post,_=occ.cut([(3,post)],[(3,tor)])
    ang=math.radians(split); n=np.array([-math.sin(ang),math.cos(ang)])
    bx=occ.addBox(-10,-10,-1,20,10,10); occ.rotate([(3,bx)],0,0,0,0,0,1,ang); occ.translate([(3,bx)],C[0],C[1],0)
    halves,_=occ.fragment(post,[(3,bx)])
    keep=[]
    occ.synchronize()
    for d in halves:
        xmin,ymin,zmin,xmax,ymax,zmax=occ.getBoundingBox(*d)
        if zmin>zt-1e-3-0.0 and zmax<4.0+1e-3 and (xmax-xmin)<8.1: keep.append(d)
    rem=[d for d in halves if d not in keep]
    occ.remove(rem,recursive=True)
    body,_=occ.fuse([(3,disc)],lug+keep)
    occ.synchronize()
    # root edge pieces: curves at z 0.3 lying on the R4 circle, inside the lug
    cs=gmsh.model.getEntitiesInBoundingBox(C[0]-4.2,C[1]-4.2,zt-1e-3,C[0]+4.2,C[1]+4.2,zt+1e-3,1)
    sel=[];rad=[]
    for _,c in cs:
        b=gmsh.model.getParametrizationBounds(1,c)
        ts=np.linspace(b[0][0],b[1][0],7); P=np.array(gmsh.model.getValue(1,c,ts)).reshape(-1,3)
        d=np.hypot(*(P[:,:2]-C).T)
        if np.all(np.abs(d-4.0)<2e-3):
            th=np.degrees(np.arctan2(P[:,1]-C[1],P[:,0]-C[0]))%360
            mid=th[3]
            if 90<mid<275:
                sel.append(c)
                # orientation: radii given at curve start/end
                t0,t1=th[0],th[-1]
                if mid<split: rad += [r_lo,r_lo]
                else:
                    rs=[r_lo if abs(t-split)<1 else r_hi for t in (t0,t1)]
                    rad += rs
                print('edge',c,np.round([t0,mid,t1],1), rad[-2:])
    vols=[t for _,t in gmsh.model.getEntities(3)]
    out=occ.fillet(vols,sel,rad,removeVolume=True)
    occ.synchronize()
    f=gmsh.model.mesh.field
    d=f"Sqrt((x-{C[0]})^2+(y-{C[1]})^2)"
    a=f.add("MathEval"); f.setString(a,"F",f"Min(1.4, 0.35 + 0.25*Max(0, {d}-5.5))")
    g=f.add("MathEval"); f.setString(g,"F",f"{h} + 4*Max(0, Abs(z-1.95)-1.75) + 4*Max(0, {d}-4.25) + 4*Max(0, 2.35-{d})")
    q=f.add("MathEval"); f.setString(q,"F",f"0.07 + 2*Max(0, Sqrt(({d}-4.4)^2+(z-0.6)^2)-1.0)")
    r=f.add("MathEval"); df=f"Sqrt((x-{fcx})^2+(y-{fcy})^2)"; f.setString(r,"F",f"{h} + 3*Max(0, {df}-2.7) + 3*Max(0, -1.5-z)")
    m=f.add("Min"); f.setNumbers(m,"FieldsList",[a,g,q,r]); f.setAsBackgroundMesh(m)
    for k in ("MeshSizeExtendFromBoundary","MeshSizeFromPoints","MeshSizeFromCurvature"): gmsh.option.setNumber("Mesh."+k,0)
    gmsh.model.mesh.generate(3); mesh=fe3d.tet10_from_gmsh(gmsh); gmsh.finalize(); return mesh
cp_build=cp.build
r_lo,r_hi=float(sys.argv[1]),float(sys.argv[2])
split=float(sys.argv[3]) if len(sys.argv)>3 else 225.0
cp.build=lambda h,rho=0: build(h,r_lo,r_hi,split)
r=cp.run(0.2, rho=1.0)
print(r['n_tet'], r['secs'])
for k,v in r['regions'].items(): print('  ',k,v)
