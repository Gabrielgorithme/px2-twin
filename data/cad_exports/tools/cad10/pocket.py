"""The pocket rearward of the nearest clean pair for B(-165, -15): XY gap from an R 7.5 flange to the head of the nut-pivot screw
(A. Body M3x35-23-1, +Y face, static) for the points fulldraw.py tries (search point, then 1, 2, 3, 4 mm further rearward).
Reads static_slices.pkl and search165.json in the current folder (run after the chain). Prints only; not part of the snapshot.
The gaps to the mechanism at the same points are in fulldraw.json (posts_against_the_mechanism)."""
import json, pickle
from shapely.geometry import Point
from shapely.ops import unary_union
from envelope import Z_BAND_LO
per = pickle.load(open('static_slices.pkl', 'rb'))
names = [n for n in per if 'M3x35-23-1' in n]; assert len(names) == 1, names
head = unary_union([g for z, g in per[names[0]].items() if z >= Z_BAND_LO])
x0, y0 = json.load(open('search165.json'))['point']
print(names[0], 'at post height: x %.2f .. %.2f, y %.2f .. %.2f' % (head.bounds[0], head.bounds[2], head.bounds[1], head.bounds[3]))
for dxr in (0.0, 1.0, 2.0, 3.0, 4.0):
    print('B(%.1f, +%.1f): flange to the screw head %.2f mm' % (x0 - dxr, y0, head.distance(Point(x0 - dxr, y0)) - 7.5))
