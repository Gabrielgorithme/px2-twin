"""FE-TRIG2: can a finer twin tessellation of TriggerReleaseBlock#1 pass the field check's coinciding-vertex count?

Re-tessellates the twin's CAD export (PX2_2026-12-07_b.STEP, the source of mesh set px2_2026-12-07_final) with the
twin pipeline's own library (cascadio, as tools/mesh_pipeline.py) at three tolerances, takes the block occurrence
(NAUO203) in frame B, and counts, exactly as tools/fe/twin.py check 2 does, the vertices within 1 micron of a node of
the cached block field solve 42b850cdc6ae98d2 (body 2) whose value exceeds 20 % of the 164.6 MPa FE peak.
No solve, no repo writes: the raw GLBs and tess_study.json go to the folder given as argv[1] (default scratch/).

    python docs/fe/trig/block_tess_study.py scratch
"""
import sys, json
from pathlib import Path
import numpy as np
import cascadio, trimesh
from scipy.spatial import cKDTree
REPO=Path(__file__).resolve().parents[3]
sys.path.insert(0,str(REPO))
from tools.mesh_pipeline import parse_step_structure
from tools.fe import twin
step=Path.home()/'OneDrive/PX2/STEP/PX2_2026-12-07_b.STEP'
st=parse_step_structure(step); occ=st['occurrences']
nauo=[k for k,v in occ.items() if v['product']=='TriggerReleaseBlock']; print('nauo',nauo)
f=np.load('C:/PX2work/fe_cache/42b850cdc6ae98d2/fields.npz')
nodes=f['nodes']; tets=f['tets'][f['body']==2]; vm=f['vm'].astype(float); used=np.unique(tets)
kd=cKDTree(nodes[used])
out={}
OUTDIR=Path(sys.argv[1] if len(sys.argv)>1 else 'scratch')
for tl,ta in ((0.05,0.5),(0.01,0.2),(0.002,0.05)):
    raw=OUTDIR/f'raw_{tl}.glb'
    if not raw.exists():
        rc=cascadio.step_to_glb(str(step),str(raw),tol_linear=tl,tol_angular=ta,merge_primitives=True); assert rc==0
    src=trimesh.load(str(raw),force='scene',process=False)
    T,g=src.graph['NAUO203']; m=src.geometry[g].copy(); m.apply_transform(T); m.apply_scale(1000.0)
    X=np.asarray(m.vertices,float)
    vmv,dist=twin.interpolate(nodes,tets,vm,X)
    d,_=kd.query(X)
    row=dict(n_vert=len(X),n_unique=len(np.unique(X.round(5),axis=0)),coinc=int((d<1e-3).sum()),
             coinc_hi=int(((d<1e-3)&(vmv>0.2*164.6)).sum()),hi=int((vmv>0.2*164.6).sum()),max_vm=round(float(vmv.max()),1),
             near_peak_mm=round(float(np.linalg.norm(X-np.array([-197.954,1.522,-0.345]),axis=1).min()),3))
    out[f'{tl}/{ta}']=row; print(tl,ta,row,flush=True)
    del src
json.dump(out,open(OUTDIR/'tess_study.json','w'),indent=1)
