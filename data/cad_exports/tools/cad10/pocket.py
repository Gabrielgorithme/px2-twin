"""The pocket around the nearest clean pair for B(-165, -15): XY gaps from an R 7.5 flange to the static parts that close it, for the
points fulldraw.py tries (search point, then 1, 2, 3, 4 mm further rearward), both sides (the -Y point is the +Y one mirrored):
  - the head of the nut-pivot screw (A. Body M3x35-23-1, +Y face) at post height;
  - the Tensioner ear top flat (z 17.99, 0.01 under the flange bottom 18.00; revision 4, audit CAD-10.3);
  - the Tensioner ear under the flange (z 12.95 .. 17.50, between its edge chamfers and the top flat): what a post held from below meets;
  - every static part in the post band z 17.99 .. 23.0 (the envelope's STAT_BAND), nearest one named.
Reads static_slices.pkl and search165.json in the current folder (run after the chain). Writes pocket.json; build_snapshot.py includes it.
The gaps to the mechanism at the same points are in fulldraw.json (posts_against_the_mechanism)."""
import json, pickle, re
import numpy as np
from shapely.geometry import Point
from shapely.ops import unary_union
from load import world, section
from envelope import Z_BAND_LO, KNOB
R_FLANGE = 7.5
per = pickle.load(open('static_slices.pkl', 'rb'))
names = [n for n in per if 'M3x35-23-1' in n]; assert len(names) == 1, names
head = unary_union([g for z, g in per[names[0]].items() if z >= Z_BAND_LO])
TEN = 'A. Handles-1/Tensioner-1'
ten = world(TEN)
ear_top = section(ten, 17.99).buffer(0)
ear_below = unary_union([section(ten, z).buffer(0) for z in np.arange(12.95, 17.501, 0.25)])
band = {n: unary_union([g for z, g in d.items() if z >= Z_BAND_LO]) for n, d in per.items() if not KNOB.search(n)}
x0, y0 = json.load(open('search165.json'))['point']
out = dict(rule='XY gap from an R 7.5 flange (today\'s CableKnob) at the point to each part; negative: the part is under the flange. Clearance needed 0.5 (assumed).',
           screw_head=dict(part=names[0], bounds_B=[round(v, 2) for v in head.bounds]),
           ear_top_flat='%s section z 17.99 (top face z 18.00 = flange bottom)' % TEN,
           ear_below_flange='%s sections z 12.95 .. 17.50' % TEN,
           static_band='every static part sectioned z %.3f .. 23.0 (static_slices.pkl), today\'s knobs and screws excluded' % (Z_BAND_LO + 0.005),
           points={})
print(names[0], 'at post height: x %.2f .. %.2f, y %.2f .. %.2f' % (head.bounds[0], head.bounds[2], head.bounds[1], head.bounds[3]))
for dxr in (0.0, 1.0, 2.0, 3.0, 4.0):
    rec = {}
    for side, sg in (('+Y', 1), ('-Y', -1)):
        P = Point(x0 - dxr, sg * y0)
        near = sorted((g.distance(P) - R_FLANGE, n.split('/')[-1]) for n, g in band.items() if not g.is_empty)[:3]
        rec[side] = dict(point=[round(P.x, 2), round(P.y, 2)],
                         screw_head=round(head.distance(P) - R_FLANGE, 2) if sg > 0 else None,
                         ear_top_flat_z17p99=round(ear_top.distance(P) - R_FLANGE, 2),
                         ear_below_flange_z12p95_17p5=round(ear_below.distance(P) - R_FLANGE, 2),
                         nearest_static_in_band=[dict(part=n, gap=round(d, 2)) for d, n in near])
        print('B(%.1f, %+.1f): screw head %s | ear top flat %.2f | ear below flange %.2f | nearest static %s' % (P.x, P.y, rec[side]['screw_head'], rec[side]['ear_top_flat_z17p99'], rec[side]['ear_below_flange_z12p95_17p5'], near[:2]))
    out['points']['%.1f mm rearward' % dxr] = rec
json.dump(out, open('pocket.json', 'w'), indent=1)
