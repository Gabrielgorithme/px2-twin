"""HANDLE-ERGO: room round the folded handle at every fold angle, with HANDLE-CONCEPT's own functions -> clearance.json.
Run through the gate: python C:/PX2work/scratch/handle_catalogue/kit/slot.py docs/handles/fold/ergo/clearance.py
(interface.py comes from docs/handles/fold/ once HANDLE-CONCEPT is merged, else from the catalogue's copy on slot.py's path.)
"""
import json
import sys
from pathlib import Path

import numpy as np
from shapely.geometry import Point
from shapely.ops import unary_union

HERE = Path(__file__).resolve().parent
if (HERE.parent / "interface.py").exists():
    sys.path.insert(0, str(HERE.parent))
import interface as I  # noqa: E402

FOLDS = list(range(60, 201, 5))


def row(fold):
    gr = unary_union([I.grip_outline(), I.neck_outline()])
    f, hz = I.fold(gr, fold), I.fold(I.hand_zone(), fold)
    pull = Point(I.lever_hand(-I.ARM_STOP_DEG)).buffer(45)
    b17 = I.body(17)
    path = min(I.fold(gr, a).distance(b17) for a in np.arange(4, fold + 0.1, 4))
    return {"fold": fold, "grip_to_arm_sweep": round(f.distance(I.sweep()), 1), "grip_to_bow": round(f.distance(I.body(46)), 1),
            "hand_to_bow": round(hz.distance(I.body(46)), 1), "hand_to_arm_sweep": round(hz.distance(I.sweep()), 1),
            "hand_to_pulling_hand": round(hz.distance(pull), 1), "swing_gap_to_bow": round(path, 2),
            "rearmost_x": round(f.bounds[0], 1), "top_z": round(f.bounds[3], 1)}


if __name__ == "__main__":
    st = json.loads((HERE / "stroke.json").read_text(encoding="utf-8"))["stroke_alpha_deg_hand_N"]
    P = np.array(I.PIVOT)
    sq = max((-I.torque(I.lever_hand(a) - P, I.pull_dir(a) * h), a) for a, h in st)
    out = {"labels": "geometry, CAD px2_2026-12-22, HANDLE-CONCEPT's functions; mm",
           "lock_unfold_square_peak_Nm": round(sq[0], 1), "at_lever_deg": sq[1],
           "lock_unfold_square_at_120N_Nm": round(sq[0] * 120 / max(h for _, h in st), 1), "rows": []}
    for d in FOLDS:
        out["rows"].append(row(d))
        print(out["rows"][-1], flush=True)
    (HERE / "clearance.json").write_text(json.dumps(out, indent=1) + "\n", encoding="utf-8", newline="\n")
