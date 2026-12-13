"""DRY-FIX continuation 2: clearance of the slab a thicker Tensioner wing adds below today's bottom face (z 12.9),
and of the knob washer moved down with it, to every other part of the CAD export pack (Load and Preload poses), by
TENS-ROOT2's volume sampling (docs/tens_root/clearance2.py).

    python docs/dryfire/dry_fix_tens_clear.py [z_wb ...]   -> docs/dryfire/dry_fix_tens_clear.json
"""
import json
import sys
from pathlib import Path

import numpy as np
import shapely
from shapely.geometry import Point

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


def main(zs):
    pl, _ = O.plans(WL)
    out = {}
    for z_wb in zs:
        P = grid(pl["lower"], np.arange(z_wb + 0.1, 12.9, 0.4))
        mir = P * np.array([1, -1, 1]) + np.array([0, 2 * O.Y_SYM, 0])
        slab = C.dist_to_parts(np.vstack([P, mir]), skip=SKIP)
        # washer (OD 12, 1.6 thick) under the bottom face at knob (b) and C, moved down to z_wb
        wpts = []
        for K in (root2.KB, root2.KC, root2.K2):
            disc = Point(*K).buffer(6.0).difference(Point(*K).buffer(3.2))
            wpts.append(grid(disc, np.arange(z_wb - 1.6 + 0.1, z_wb, 0.4)))
        W = np.vstack(wpts)
        W = np.vstack([W, W * np.array([1, -1, 1]) + np.array([0, 2 * O.Y_SYM, 0])])
        wash = C.dist_to_parts(W, skip=SKIP)
        out[str(z_wb)] = dict(slab_nearest=dict(list(slab.items())[:6]), washer_nearest=dict(list(wash.items())[:6]))
        print(z_wb, list(slab.items())[:3], list(wash.items())[:3], flush=True)
    # T4: the upper layer (central plate + top root block) 1.5 mm taller, z 23 -> 24.5
    P = grid(pl["upper"], np.arange(23.1, 24.5, 0.4))
    top = C.dist_to_parts(np.vstack([P, P * np.array([1, -1, 1]) + np.array([0, 2 * O.Y_SYM, 0])]), skip=SKIP)
    out["top 24.5"] = dict(slab_nearest=dict(list(top.items())[:8]))
    print("top 24.5", list(top.items())[:8], flush=True)
    (HERE / "dry_fix_tens_clear.json").write_text(json.dumps(out, indent=1) + "\n", encoding="utf-8", newline="\n")


if __name__ == "__main__":
    main([float(a) for a in sys.argv[1:]] or [11.4, 10.4])
