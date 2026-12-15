"""BOW-CAD: clearance of the Tensioner T6 outline (wing +2.5 mm, leg-end R10.45) to every other part of the CAD
export pack (Load and Preload poses), by TENS-ROOT2's volume sampling (docs/tens_root/clearance2.py).

Gabriel's Sketch10 keeps Line126's angle (D8 104.606 deg), so growing Arc22 9.45 -> 10.45 shifts Line126 (27.3 mm)
1.0 mm outward: the CAD adds 736.7 mm3 where the FE model (convex hull of the F/C/L circles) adds 410.7 mm3.
Conservative check: the T5 plan's outer outline (upper and lower layers, both mirrored halves; holes and the knob slot
excluded) grown by 1.0 mm within 32 mm of the leg-end centre L (Arc22 and the whole 27.3 mm Line126 lie inside that
disc), sampled over the part's full height (z 10.4 .. 23.0), and its distance to every other part. The real strip is
a subset. (A first pass that grew the whole plan, slot included, only found the knob's own nut and screws in the slot
and the riser faces the Tensioner already sits on: not informative.)

    python docs/bow_cad/tens_t6_clear.py   -> docs/bow_cad/tens_t6_clear.json
"""
import json
import sys
from pathlib import Path

import numpy as np
import shapely
from shapely.geometry import Point, Polygon

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path.insert(0, str(ROOT / "docs" / "tens_root"))
sys.path.insert(0, str(ROOT / "docs" / "tens_opt"))
sys.path.insert(0, str(ROOT / "data" / "cad_exports" / "tools" / "cad10"))
import clearance2 as C  # noqa: E402
import geom_occ as O  # noqa: E402
import root2  # noqa: E402

WL = {**root2.ROOT_FIX, "nose_r": [7.45, 7.45, 9.45]}
SKIP = ("Tensioner-1", "M6 Washer-1", "M6 Washer-2", "CableKnob-1", "CableKnob-2")


def grid(area, zs, h=0.25):
    x0, y0, x1, y1 = area.bounds
    X, Y = np.meshgrid(np.arange(x0, x1, h), np.arange(y0, y1, h), indexing="ij")
    ins = shapely.contains_xy(area, X.ravel(), Y.ravel())
    return np.vstack([np.column_stack([X.ravel()[ins], Y.ravel()[ins], np.full(ins.sum(), z)]) for z in zs])


def main():
    O.Z_WB = 10.4
    pl, _ = O.plans(WL)
    out = {}
    for name, poly, z0, z1 in (("lower +1.0 mm", pl["lower"], 10.4, 18.0), ("upper +1.0 mm", pl["upper"], 17.9, 23.0)):
        outer = Polygon(poly.exterior)
        ring = outer.buffer(1.0).difference(outer).intersection(Point(*root2.KL[:2]).buffer(32.0))
        P = grid(ring, np.arange(z0 + 0.1, z1, 0.5))
        P = np.vstack([P, P * np.array([1, -1, 1]) + np.array([0, 2 * O.Y_SYM, 0])])
        d = C.dist_to_parts(P, skip=SKIP)
        out[name] = dict(n_points=int(len(P)), nearest=dict(list(d.items())[:6]))
        print(name, len(P), list(d.items())[:4], flush=True)
    (HERE / "tens_t6_clear.json").write_text(json.dumps(out, indent=1) + "\n", encoding="utf-8", newline="\n")


if __name__ == "__main__":
    main()
