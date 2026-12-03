import sys, time; sys.path.insert(0,'docs/as_size')
import numpy as np, cam_post_fe as cp
import gmsh
orig=gmsh.finalize
def fin():
    print('volumes', gmsh.model.getEntities(3))
    orig()
gmsh.finalize=fin
t=time.time(); m=cp.build(0.35); print(m.info, time.time()-t)
# connectivity check
import scipy.sparse as sp, scipy.sparse.csgraph as cg
T=m.tets[:,:4]; n=m.n_corner
rows=np.repeat(T,4,axis=1).ravel(); cols=np.tile(T,(1,4)).ravel()
A=sp.coo_matrix((np.ones(len(rows)),(rows,cols)),shape=(n,n))
print('components', cg.connected_components(A)[0])
