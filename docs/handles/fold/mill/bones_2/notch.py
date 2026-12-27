"""How much stress does the metal carry that the notch takes away? Read from grip_a's own finished solves (C:/PX2work/fe_cache), nothing solved again -> notch.json
The notch: the 2.8 mm floor under the bone's band at its top edge, where the band overhangs the side plates' pocket (reach.py).
"kept": the corner the notch leaves, up to 1.5 mm around it."""
import json
from pathlib import Path

import numpy as np
import shapely

import solids as M

HERE = Path(__file__).resolve().parent
FE = json.loads((HERE.parents[1] / "grip_a/fe.json").read_text(encoding="utf-8"))

if __name__ == "__main__":
    cut = M.notch()                                                  # side view, the solves' own frame
    out = {}
    for k in ("tongue_down_spot", "grip_right", "grip_left", "side_down_right", "side_down", "side_folded", "arm_folded", "lock_folded_fine"):
        f = np.load(f"C:/PX2work/fe_cache/{FE[k]['key']}/fields.npz")
        p, vm = f["nodes"], f["vm"]
        r = shapely.distance(cut, shapely.points(p[:, [0, 2]]))
        bone = np.zeros(len(p), bool)
        bone[np.unique(f["tets"][f["body"] == 0])] = True
        h = np.abs(p[:, 1]) - 4.2
        layer = bone & (h > -0.05) & (h < 8.8)
        gone, near = layer & (r < 0.2), layer & (r >= 0.2) & (r < 1.5)
        o = {"gone_MPa": round(float(vm[gone].max())), "nodes": int(gone.sum()), "kept_MPa": round(float(vm[near].max())), "nodes_kept": int(near.sum())}
        o["bone_max_MPa"] = round(float(vm[bone].max()))
        out[k] = o
        print(k, o)
    (HERE / "notch.json").write_text(json.dumps({"label": "simulated, grip_a's solves read back", "limit_MPa": 460, "cases": out}, indent=1) + "\n", encoding="utf-8", newline="\n")
