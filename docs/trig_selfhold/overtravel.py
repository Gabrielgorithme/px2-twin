"""TRIG-SELFHOLD: over-travel the trigger needs while the sear opens, per block shape (2D, outlines of the spec files).

For every sear angle from the latch to fully open, the smallest trigger angle at which the sear (roller included) clears
the trigger; its peak is what the stop bolt must allow (stop: 20.56 deg measured on the meshes, TRIG-INSERT section 4).
    python docs/trig_selfhold/overtravel.py <shape> ...   ('today' = the block before 12-21, 'copy' = the new one)
"""
import json
import sys

import numpy as np
from shapely import affinity
from shapely.geometry import Point, Polygon

import selfhold as H

STOP = 20.56


def bodies(shape):
    o = H.cadcase("x", 331.0, 0.30, -0.80, **({} if shape == "today" else {"block": shape, "v": H.ver(shape)}))
    o.pop("nose"), o.pop("axle")                        # rigid
    s = json.loads(open(H.make_spec(o), encoding="utf-8").read())
    S, T = s["pivots_B"]["sear"], s["pivots_B"]["trigger"]
    d = s["cad_contact"]["sear_trigger"]["dowel"]
    sear = Polygon([(p[0] + S[0], p[1] + S[1]) for p in s["profiles_rel_B"]["sear"]]).buffer(0)
    sear = sear.union(Point(S[0] + d["c_rel_sear_B"][0], S[1] + d["c_rel_sear_B"][1]).buffer(d["r"], 256))
    trig = Polygon([(p[0] + T[0], p[1] + T[1]) for p in s["profiles_rel_B"]["trigger"]]).buffer(0)
    return sear, trig, S, T


def need(shape, step=0.5):
    sear, trig, S, T = bodies(shape)
    out = []
    hit = lambda a, t: affinity.rotate(sear, a, origin=tuple(S)).intersection(affinity.rotate(trig, -t, origin=tuple(T))).area > 1e-5
    for a in np.arange(3.0, 45.0, step):                # sear opening (deg from sim 0, CCW in B)
        lo, hi = 3.0, 24.0
        if hit(a, hi):
            out.append((a, float("nan")))
            continue
        for _ in range(16):
            m = 0.5 * (lo + hi)
            lo, hi = (m, hi) if hit(a, m) else (lo, m)
        out.append((float(a), hi))
    return out


if __name__ == "__main__":
    for sh in sys.argv[1:]:
        r = need(sh)
        a, t = max((x for x in r if x[1] == x[1]), key=lambda x: x[1])
        print(f"{sh:12s} peak {t:.3f} deg at sear {a:.1f} open; margin to the stop {STOP - t:.3f}; end {r[-1][1]:.2f}; nan {sum(x[1] != x[1] for x in r)}", flush=True)
