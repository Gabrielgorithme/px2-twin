"""PARTS-RING: the loads that come when the limb whips past straight (post, cushion, rear holder's lift) and the push along the limb's root: how fast they rise and what a mass on a spring makes of them.

    python <folder>/whip.py            from the repository's root -> whip.json

Histories of docs/dryfire/swing/posts/push.py, scratch/settle/post_swing/dry_00.npz ... (every 2 us); another folder: environment PX2_POST_HIST. Per limb, N.
push.py writes 0 for post, cushion and rear where the limb is nearly straight; that is a step the limb never makes, so the three are read again from the junction's M, V, P with the table carried
on in a straight line, as posts/load.py does. Simulated on assumed inputs."""
from __future__ import annotations

import json
import os
from pathlib import Path

import sys

import numpy as np

import hist as H

sys.path.insert(0, str(H.REPO))

SRC = Path(os.environ.get("PX2_POST_HIST", H.REPO / "scratch" / "settle" / "post_swing"))
KEYS = ("post", "cushion", "rear", "limb_end_half", "root_P")


def main() -> None:
    from docs.dryfire.swing.posts.push import GRID
    from scipy.interpolate import RegularGridInterpolator

    R = RegularGridInterpolator(GRID, np.load(next(SRC.glob("table_*.npy"))), bounds_error=False, fill_value=None)
    db = []
    for i in range(30):
        z = np.load(SRC / f"dry_{i:02d}.npz")
        J, y = z["J"].astype(float), z["y"].astype(float)
        y[:, :3] = np.clip(R(np.c_[np.minimum(J[:, 0], 0.0), J[:, 1:]]), 0.0, None)
        db.append(dict(t=z["t"].astype(float), y=y))
    out = dict(label="simulated on assumed inputs; per limb; 30 dry fires, whole runs")
    q = lambda x: [round(float(np.percentile(x, a)), 3) for a in (10, 50, 90)]  # noqa: E731
    for j, k in enumerate(KEYS):
        y = [z["y"][:, j] for z in db]
        t = db[0]["t"]
        r = [H.rise(a, t) for a in y]
        o = out[k] = dict(peak_N=q([x["peak"] for x in r]), at_ms=q([x["at"] for x in r]), rise_10_90_ms=q([2 * x["up"] for x in r]), width_half_ms=q([2 * x["half"] for x in r]), factor={})
        for z in H.ZETA:
            for f in H.F_KHZ:
                v = np.array([[H.sdof(a, f * 1e3, z, 2e-6).max(), a.max()] for a in y])
                o["factor"].setdefault(f"{z:g}", {})[f"{f:g}"] = round(float(np.percentile(v[:, 0], 90) / np.percentile(v[:, 1], 90)), 3)
        print(k, {a: b for a, b in o.items() if a != "factor"})
        for z in H.ZETA:
            print("  ", z, o["factor"][f"{z:g}"], flush=True)
    (H.HERE / "whip.json").write_text(json.dumps(out, indent=1) + "\n", encoding="utf-8", newline="\n")


if __name__ == "__main__":
    main()
