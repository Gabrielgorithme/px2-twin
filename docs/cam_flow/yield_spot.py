"""CAM-FLOW: the one place the elastic-plastic solve of f4 calls yielded, read on every mesh: a sliver element, not metal (110 to 330 MPa within 0.2 mm on every mesh).
  python -m docs.cam_flow.yield_spot  -> yield_spot.txt (redirected)"""
import json,numpy as np
from docs.cam_dryproof import run_fe as F
from tools import fe
R=F.R
d=json.load(open('docs/cam_flow/fe.json'))
for k in ('f4_own_ep','f4_own_fine','f4_own_mid','f4_own_fine2','f4_own_scr'):
  r=fe.load(d[k]['key']); f=r.fields(); X=R.B_to_part(f['nodes']); q=np.array([9.885,5.529,.504])
  w=np.linalg.norm(X-q,axis=1); i=np.argsort(w)[:10]
  print(k,'max',f['vm'][~R.strip(X)].max())
  for j in i[:6]: print('  ',w[j].round(3),X[j].round(3),f['vm'][j].round(0),f.get('peeq',np.zeros(len(X)))[j] if 'peeq' in f else '')
  if 'peeq' in f:
    m=np.nonzero(f['peeq']>1e-6)[0]; print('  yielded nodes',len(m)); 
    for j in m[np.argsort(-f['peeq'][m])][:25]: print('    ',X[j].round(3),f['peeq'][j]*100,f['vm'][j].round(0))
  T=f['tets']; near=np.nonzero((T==i[0]).any(1))[0]
  V=X[T[near][:,:4]]; vol=np.abs(np.einsum('ij,ij->i',np.cross(V[:,1]-V[:,0],V[:,2]-V[:,0]),V[:,3]-V[:,0]))/6
  L=np.array([max(np.linalg.norm(v[a]-v[b]) for a in range(4) for b in range(a)) for v in V]); print('  elements there: volume/edge^3',(vol/L**3).round(5), 'edge',L.round(2))
