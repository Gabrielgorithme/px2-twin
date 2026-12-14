"""FE-MOVE3: share of one side's slot-pin normal carried by the outer plate, from the solved stiffness pair.

100 N down on the front slot's lower wall at x -135.77 (sample 94's front pin), a flat 3 mm patch, on each plate's own
model (move3.py stiff_cases: the outer plate on its station model, the mid plate on FE-MOVE2's station model). One rigid
pin bears on both plates, so the two act as parallel springs: k = 100 N / mean z deflection of the loaded wall, and the
outer plate's share of its side is k_out / (k_out + k_mid) (of N1: half that). Reported only; margins keep the bound, all of the side on the outer plate = 0.5 N1 (decision 1). Writes
docs/fe/fe_move/move3.json "stiffness_share".

    python docs/fe/fe_move/move3_share.py
"""

from __future__ import annotations

import json
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[2]
sys.path.insert(0, str(REPO))
sys.path.insert(0, str(HERE))

from tools import fe  # noqa: E402

CKPT = HERE / "move3_1212_ckpt.json"   # the 12-12 STEP (decision 14); move3_ckpt.json keeps the old-STEP keys
OUT = HERE / "move3.json"
X_F = -135.77
Z_WALL = 14.9


def wall_uz(key: str, ylo: float, yhi: float) -> dict:
    r = fe.load(key)
    with np.load(Path(r["dir"]) / "fields.npz") as z:
        X, U = z["nodes"], z["disp"]
    m = ((np.abs(X[:, 0] - X_F) <= 1.5) & (X[:, 1] >= ylo) & (X[:, 1] <= yhi) & (np.abs(X[:, 2] - Z_WALL) < 0.05))
    uz = U[m, 2]
    return dict(key=key, n_nodes=int(m.sum()), mean_uz_mm=float(uz.mean()), min_uz_mm=float(uz.min()))


def main() -> dict:
    slots = json.loads(CKPT.read_text(encoding="utf-8"))["slots"]
    tag = f"x{abs(X_F):.1f}".replace(".", "p")
    out_ = wall_uz(slots[f"femove3_stiff_out_{tag}"]["key"], 10.0, 13.0)
    mid_ = wall_uz(slots[f"femove3_stiff_mid_{tag}"]["key"], 3.0, 8.0)
    k_out, k_mid = 100.0 / abs(out_["mean_uz_mm"]), 100.0 / abs(mid_["mean_uz_mm"])
    res = dict(load="100 N down, flat 3 mm patch on the front slot's lower wall at x -135.77 (sample 94)",
               outer=out_ | {"k_N_per_mm": round(k_out, 2)}, mid=mid_ | {"k_N_per_mm": round(k_mid, 2)},
               share_outer=round(k_out / (k_out + k_mid), 4), share_mid=round(k_mid / (k_out + k_mid), 4),
               share_of_N1_outer=round(0.5 * k_out / (k_out + k_mid), 4),
               bound_used_for_margins="all of the side on the outer plate (0.5 N1, share of the side 1.0)", label="simulated (linear, each plate alone on its own supports)")
    d = json.loads(OUT.read_text(encoding="utf-8"))
    d["stiffness_share"] = res
    OUT.write_text(json.dumps(d, indent=1), encoding="utf-8", newline="\n")
    print(json.dumps(res, indent=1))
    return res


if __name__ == "__main__":
    main()
