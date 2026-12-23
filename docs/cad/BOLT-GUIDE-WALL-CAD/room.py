"""BOLT-GUIDE-WALL-CAD: vertical room above and below the dry fire's string over the front of the bow, every CAD part, stowed lever.

    python docs/cad/BOLT-GUIDE-WALL-CAD/room.py scratch/dry.json     (dry.json: string_pass.py writes it; needs mesh set px2_2026-12-22)

Prints parts closer than 60 mm above or 2 mm below the drawn string (|y| < 60, x > -40), points sampled on the meshes.
"""
import json,sys,numpy as np,trimesh,importlib
from pathlib import Path
REPO = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(REPO))
sc_=importlib.import_module('px2_twin.web.3d.checks.string_clearance')
P=json.load(open(sys.argv[1])); r=0.9475
S=[s for s in P['samples'] if s['phase'] in('launch','after_shot')]
mesh='px2_2026-12-22'
pm=json.load(open(REPO / f'px2_twin/web/3d/twin/partmap_{mesh}.json'))
sc=trimesh.load(REPO / f'data/meshes/{mesh}/px2.glb',force='scene')
skip={b['node'] for b in pm['string']['bodies'] if b.get('node')}|set(pm['limbs']['nodes'])
npart={n:pid for pid,p in pm['parts'].items() if p.get('animated') for n in p['nodes']}
s0=S[-1]; pts=np.array([s['shapes']['string_primary_left']['points_B'][0] for s in S]); e=np.array([s['shapes']['string_primary_left']['points_B'][-1] for s in S])
print({k:pm['parts'][k].get('nodes') for k in('carriage','lever')}, 'x range',pts[:,0].min(),pts[:,0].max())
L=np.median(e[:,1]); xmaxn=pts[:,0].max(); xe=np.median(e[:,0])
rows=[]
for n in sc.graph.nodes_geometry:
    if n in skip or sc_.CAD_BOLT.match(n): continue
    T,g=sc.graph[n]; m=sc.geometry[g].copy(); m.apply_transform(T)
    pid=npart.get(n)
    if pid and pid not in ('carriage','lever','midarm'):
        if pid.startswith(('cam','limb')): continue
    if pid in s0['poses']: m.apply_transform(sc_.pose_matrix(s0['poses'][pid])@np.linalg.inv(sc_.pose_matrix(pm['parts'][pid]['cad_pose'])))
    p=m.sample(60000,seed=1); p=np.vstack([p,m.vertices])
    y=np.abs(p[:,1]); ok=y<60
    f=y/L; xhi=xmaxn+(xe-xmaxn)*f+r; ok&=(p[:,0]<xhi)&(p[:,0]>-40)   # after first passing the cradle region
    zs=24.985+(25.51-24.985)*f; q=p[ok]; d=q[:,2]-zs[ok]
    ab=d[d>0]; be=d[d<=0]
    if len(ab) and ab.min()-r<60: i=np.argmin(np.where(d>0,d,99)); rows.append((n,pid,'above',round(ab.min()-r,2),q[i].round(1)))
    if len(be) and -be.max()-r<2: i=np.argmax(np.where(d<=0,d,-99)); rows.append((n,pid,'below',round(-be.max()-r,2),q[i].round(1)))
for x in sorted(rows,key=lambda a:(a[2],a[3])): print(*x)
