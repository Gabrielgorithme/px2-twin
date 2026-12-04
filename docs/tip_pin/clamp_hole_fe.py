"""TIP-PIN: LimbClamp wall stress at the new Ø3 cross-pin hole (x 10, z 0, through both walls), 3D FE.

Reuses AS-SIZE-FE's clamp model unchanged (`docs/as_size_fe/clamp_fe.py`: loads, supports, spacer, pin springs,
7075-T6, results per kN of the "clamp" load of one cam). Only the geometry and the refinement change:
- ``pin``: `OneDrive/PX2/STEP/LimbClamp.step` after TIP-PIN (copied to scratch/tip_pin/LimbClamp_pin.step);
- ``nohole``: the same part from the TIP-PIN backup zip (scratch/tip_pin/LimbClamp_nohole.step), same mesh rules,
  so the hole's own effect is read on like-for-like meshes.
Only ``pin 1`` was run: the TIP-PIN re-scope (12-04 18:35) stopped the ``nohole 1`` and ``pin 2`` runs (information only).
Two extra refinement balls sit on the hole in each wall; two extra regions read the stress around it.
The pin itself carries nothing in these cases (the clamp load pushes the limb into the end wall; the hole in the
limb is 0.2 mm oversize), so the hole is loaded only by the wall's own bending: an open hole.

    python docs/tip_pin/clamp_hole_fe.py <pin|nohole> <level 1|2>   -> appends to docs/tip_pin/clamp_hole_fe.jsonl
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "as_size_fe"))
import clamp_fe  # noqa: E402  (AS-SIZE-FE's model)

ROOT = clamp_fe.ROOT
HOLE_BALLS = [(10.0, -4.05, 0.0, 2.2), (10.0, 3.55, 0.0, 2.0)]


def r_hole(X):
    return np.hypot(X[:, 0] - 10.0, X[:, 2])


EXTRA = {
    "pin hole, tension wall (y -5.55..-2.55, r < 3 about x 10 z 0)":
        lambda X: (X[:, 1] < -2.5) & (X[:, 1] > -5.6) & (r_hole(X) < 3.0),
    "pin hole, compression wall (y 2.55..4.55, r < 3)":
        lambda X: (X[:, 1] > 2.5) & (r_hole(X) < 3.0),
    "tension wall plate, x 6..14, z -5..5 (the hole's neighbourhood)":
        lambda X: (X[:, 1] < -2.5) & (X[:, 1] > -5.6) & (X[:, 0] > 6) & (X[:, 0] < 14) & (np.abs(X[:, 2]) < 5),
}


def main() -> None:
    which, lvl = sys.argv[1], int(sys.argv[2])
    clamp_fe.STEP = ROOT / "scratch" / "tip_pin" / ("LimbClamp_pin.step" if which == "pin" else "LimbClamp_nohole.step")
    clamp_fe.REGIONS.update(EXTRA)
    r = clamp_fe.run(lvl, clamp_fe.BALLS + HOLE_BALLS)
    r["geometry"] = which
    with open(HERE / "clamp_hole_fe.jsonl", "a", encoding="utf-8", newline="\n") as fh:
        fh.write(json.dumps(r) + "\n")
    print(which, lvl, r["n_tet"], r["secs"], r["peak_mem_GB"])
    for k, c in r["cases"].items():
        print(" ", k, {kk: v[0]["vm"] for kk, v in c["regions"].items() if v and ("hole" in kk or "plate" in kk or "corner" in kk)})


if __name__ == "__main__":
    main()
