"""Nearest point to B(-165, -15) that takes a post (pose margin included) and whose cable is clean over the whole stroke.
Output: search165.json."""
import json, numpy as np
from envelope import *
from main import free_post, both_sides
from anchors import check
from shapely.geometry import Point
case = 'maxenergy_-165_-15'; P = Point(-165, -15); STEP = 0.5
free, post = free_post([case], M_POSE)
post = both_sides(post)        # the pair of posts: the mechanism reaches further out on -Y than on +Y
cands = []
for x in np.arange(-200, -120 + 1e-9, STEP):
    for y in np.arange(-60, 60 + 1e-9, STEP):
        q = Point(x, y)
        if post.contains(q): cands.append((P.distance(q), float(x), float(y)))
cands.sort()
def clean(r): return not r['static'] and not r['other_cable']['crosses'] and not r['bolt']['crosses'] and not r['other_side_moving']['crosses'] and not r.get('no_tangent_states')
n = 0; first_fit = cands[0]; skipped = 0; r_fit = None
for d, x, y in cands:
    if y < 12.5:
        # -Y side or over the body: the +Y cable has to cross the body to get there. Checked at the nearest such point, then skipped.
        if skipped == 0:
            r_fit = check(case, (x, y), every=8, use_sim_tangent=False); assert not clean(r_fit)
        skipped += 1; continue
    r = check(case, (x, y), every=8, use_sim_tangent=False); n += 1
    if clean(r):
        r1 = check(case, (x, y), every=1, use_sim_tangent=False)
        print('nearest that fits a post', first_fit, '| first clean', x, y, round(d, 2), 'tested', n, 'full check clean', clean(r1), json.dumps(r1)[:500])
        json.dump(dict(grid_mm=STEP, nearest_that_fits_a_post=dict(point=[first_fit[1], first_fit[2]], dist=round(first_fit[0], 2), cable_clean=False, cable=r_fit),
                       point=[x, y], dist=round(d, 2), check=r1, tested_on_the_plus_y_side=n, skipped_on_the_minus_y_side_or_over_the_body=skipped,
                       full_check_clean=bool(clean(r1))), open('search165.json', 'w'), indent=1)
        break
