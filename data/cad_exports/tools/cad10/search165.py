import json, numpy as np
from envelope import *
from main import free_post
from anchors import check
from shapely.geometry import Point
case='maxenergy_-165_-15'; P=Point(-165,-15)
free, post = free_post([case])
cands=[]
for x in np.arange(-200, -120, 2.5):
    for y in np.arange(-60, 60, 2.5):
        q=Point(x,y)
        if y > 12.5 and post.contains(q): cands.append((P.distance(q), x, y))
cands.sort()
def clean(r): return not r['static'] and not r['other_cable']['crosses'] and not r['bolt']['crosses'] and not r['other_side_moving']['crosses'] and not r.get('no_tangent_states')
n=0
for d,x,y in cands:
    r=check(case,(x,y),every=8,use_sim_tangent=False); n+=1
    if clean(r):
        r1=check(case,(x,y),every=1,use_sim_tangent=False)
        print('first clean', x, y, round(d,2), 'tested', n, 'full check clean', clean(r1), json.dumps(r1)[:400]); 
        json.dump(dict(point=[x,y],dist=d,check=r1,tested=n), open('search165.json','w'), indent=1); break
