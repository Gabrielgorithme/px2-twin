import sys, numpy as np
sys.path.insert(0,'docs/cad/CAD-SYNC2'); import midarm_scan as ms
a=ms.mesh_step(r'C:/Users/gabri/OneDrive/PX2/STEP/BoltGuide.step',0.08)
b=ms.mesh_step('scratch/BoltGuide_2026-12-12.step',0.08)
for x in np.arange(144,150.01,0.25):
    out=[]
    for m in (a,b):
        s=m.section([1,0,0],[x,0,0]); p=s.vertices if s is not None else np.zeros((0,3))
        c=p[np.abs(p[:,1])<=1.0]; w=p[np.abs(p[:,1])<=3.0]
        out.append((round(c[:,2].max(),3) if len(c) else None, round(w[:,2].max(),3) if len(w) else None))
    print(f'x {x:7.2f}  B x {x-173.10327:8.3f}  CAD-E {out[0]}  today {out[1]}')
