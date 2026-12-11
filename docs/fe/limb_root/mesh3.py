"""LIMB-ROOT rework (12-11): third mesh at the crown contact (dens 2 + contact zone refined x2 along s, limb graded
toward the crown face), full draw and rear stop, nominal material, mu 0.2. Merged into results.json["root_mesh3"].
Run: PYTHONPATH=. python docs/fe/limb_root/mesh3.py   (2 worker processes, one line per case)"""
from __future__ import annotations

import json
import sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

HERE = Path(__file__).parent
sys.path.insert(0, str(HERE.parents[2]))
OUT = HERE / "results.json"


def _one(state):
    sys.path.insert(0, str(HERE))
    import root2d
    return root2d.solve_root(state, dens=2, ref=2)


if __name__ == "__main__":
    with ProcessPoolExecutor(2) as ex:
        rows = list(ex.map(_one, ["full", "rear_stop"]))
    res = json.loads(OUT.read_text(encoding="utf-8"))
    res["root_mesh3"] = rows
    OUT.write_text(json.dumps(res, indent=1), encoding="utf-8", newline="\n")
    print("done", flush=True)
