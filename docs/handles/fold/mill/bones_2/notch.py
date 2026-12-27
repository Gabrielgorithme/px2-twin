"""How much stress does the metal carry that the notch takes away? Read from grip_a's own finished solves (C:/PX2work/fe_cache), nothing solved again -> notch.json
The notch: the 2.8 mm floor under the bone's band at its top edge, where the band overhangs the side plates' pocket (reach.py).
"kept": the corner the notch leaves, up to 1.5 mm around it."""
import json
from pathlib import Path

import numpy as np
from scipy.spatial import cKDTree

import dexel as X
from reach import notch

HERE = Path(__file__).resolve().parent
FE = json.loads((HERE.parents[1] / "grip_a/fe.json").read_text(encoding="utf-8"))
O, C, S = np.array([-288.5754, -30.0]), 0.95106, 0.30902             # the bone's own frame in the solves' frame (HANDLE-CAD-PARTS/compare.py, without the 21 mm lift)

if __name__ == "__main__":
    c = {s: dict(np.load(X.ROOT / "scratch" / f"dex_bone_{s}.npz")) for s in ("right", "left")}
    spot = {}
    for s in c:
        i, j = np.nonzero(notch(c[s])[0])
        spot[s] = cKDTree(np.c_[c[s]["X"][i], c[s]["Z"][j]])
    out = {}
    for k in ("tongue_down_spot", "grip_right", "grip_left", "side_down_right", "side_down", "side_folded", "arm_folded", "lock_folded_fine"):
        f = np.load(f"C:/PX2work/fe_cache/{FE[k]['key']}/fields.npz")
        p, vm = f["nodes"], f["vm"]
        d = p[:, [0, 2]] - O
        q = np.c_[d[:, 0] * C - d[:, 1] * S, d[:, 0] * S + d[:, 1] * C]
        bone = np.zeros(len(p), bool)
        bone[np.unique(f["tets"][f["body"] == 0])] = True
        o = {}
        for s in c:
            r = spot[s].query(q)[0]
            h = np.abs(p[:, 1]) - 4.2
            gone = bone & (r < 0.2) & (h > -0.05) & (h < 2.85)
            near = bone & (r < 1.5) & (h > -0.05) & (h < 8.5) & ~gone
            o[s] = {"gone_MPa": round(float(vm[gone].max())) if gone.any() else None, "nodes": int(gone.sum()), "kept_MPa": round(float(vm[near].max())) if near.any() else None, "nodes_kept": int(near.sum())}
        o["bone_max_MPa"] = round(float(vm[bone].max()))
        out[k] = o
        print(k, o)
    (HERE / "notch.json").write_text(json.dumps({"label": "simulated, grip_a's solves read back", "limit_MPa": 460, "cases": out}, indent=1) + "\n", encoding="utf-8", newline="\n")
