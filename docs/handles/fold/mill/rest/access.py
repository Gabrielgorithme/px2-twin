"""Can a 1.5 mm hex key get to each link's set screw? Free straight length outside the link on the screw's line, at the best fold angle (0 down, 1 folded). Outlines of the solved handle (option 6 links.py with grip_a's sizes), key drawn 2.0 wide, layer by layer.
Run: C:/Users/gabri/.venvs/px2-twin/Scripts/python.exe docs/handles/fold/mill/rest/access.py"""
import math
import sys
from pathlib import Path

import numpy as np
from shapely.geometry import LineString
from shapely.ops import unary_union

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "grip_a"))
import grip_a  # noqa: E402,F401
import links as L  # noqa: E402

d2 = lambda a: np.array([math.cos(math.radians(a)), math.sin(math.radians(a))])


def free(link, c, a, at, still, turning):
    """longest free key along direction a from pin c, over the fold"""
    best = (0, None)
    for s in np.linspace(0, 1, 41):
        ob = unary_union([*still, *[f(q, s) for f, q in turning]])
        line = LineString([np.asarray(c) + d2(a) * 4.2, np.asarray(c) + d2(a) * 80]).buffer(1.0, cap_style=2).difference(link)
        k = at(line, s)
        pin = at(LineString([np.asarray(c), np.asarray(c) + d2(a)]), s).coords[0]
        hit = k.intersection(ob)
        far = 80.0 if hit.is_empty else hit.distance(at(LineString([np.asarray(c), np.asarray(c) + d2(a) * .01]), s))
        edge = LineString([np.asarray(c), np.asarray(c) + d2(a) * 40]).intersection(link).length
        if far - edge > best[0]:
            best = (round(far - edge, 1), round(float(s), 3))
    return best


ear = L.ear_full()
short, long_ = L.short_link(), L.long_link()
core, key = L.core(), unary_union([L.key_mid(), L.rod()])
ts, tl = (math.degrees(math.atan2(*(np.asarray(p) - q)[::-1])) for p, q in ((L.A0, L.A), (L.B0, L.B)))
mid = ([L.seat_block(), L.bow_mid(), L.tongue()], [(L.on_bow, core), (L.on_bow, key)])
plate = unary_union([L.base()])
out = ([plate, L.I.body(14.4)], [(L.on_bow, L.low_wood())])
if __name__ == "__main__":
    for how in (0, 180, 45, -45, 135, -135, 90, -90):
        print(f"short link, {how:4d} from the outward line: bow pin", free(short, L.A0, ts + how, L.short_at, *mid), " handle pin", free(short, L.A, ts + how, L.short_at, *mid))
    for how in (0, 180, 45, -45, 135, -135, 90, -90):
        print(f"long link, {how:4d}: bow pin", free(long_, L.B0, tl + how, L.long_at, *out), " handle pin", free(long_, L.B, tl + how, L.long_at, *out))
