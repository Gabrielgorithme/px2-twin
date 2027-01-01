import sys,os,pathlib
sys.path[:0]=[os.getcwd(),os.path.join(os.getcwd(),'scratch','tt')]
import gmsh,numpy as np,math
occ=gmsh.model.occ
def rigid(v,A):
    A=np.array(list(A)[:12],float).reshape(3,4);R=A[:,:3];t=A[:,3]
    assert np.allclose(R@R.T,np.eye(3),atol=1e-9),R
    if np.linalg.det(R)<0:
        # mirror = reflection through a coordinate plane only
        k=[i for i in range(3) if R[i,i]<0]; assert len(k)==1 and np.allclose(abs(R),np.eye(3)),R
        c=[0,0,0,0];c[k[0]]=1;occ.mirror(v,*c)
    else:
        a=math.acos(max(-1,min(1,(np.trace(R)-1)/2)))
        if a>1e-9:
            x=np.array([R[2,1]-R[1,2],R[0,2]-R[2,0],R[1,0]-R[0,1]])/(2*math.sin(a)); occ.rotate(v,0,0,0,*x,a)
    occ.translate(v,*t)
occ.affineTransform=staticmethod(rigid)
import docs.tens_topo as _D; _D.__path__.insert(0,os.path.join(os.getcwd(),'scratch','tt','docs','tens_topo'))
from docs.tens_topo import tie as T, slim as L
L.OUTDIR=pathlib.Path('scratch/redrawn').resolve(); (pathlib.Path('scratch/tens_topo')).mkdir(exist_ok=True)
from docs.dryfire.knob_look import export as E
def whole(occ,half):
    gmsh.option.setNumber('Geometry.OCCFixSmallEdges',0)
    f=f'scratch/tens_topo/{sys.argv[1]}_h.step'; rigid([(3,half)],E.BACK); occ.synchronize(); occ.remove([e for e in gmsh.model.getEntities(3) if e[1]!=half],recursive=True);occ.synchronize(); gmsh.write(f); gmsh.clear()
    os._exit(0)
E.whole=whole
T.main(sys.argv[1])
