"""GUIDE-PAD step 1: every pad to the bolt guide at named carriage poses, before and after, and the least room with the pads 0.05 and 0.1 mm up in their slots.

    python docs/cad/GUIDE-PAD/poses.py <before.npz> <after.npz>  -> poses.json      (simulated on his CAD's triangles; None = more than 2 mm away)"""
import json
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[2]))
from tools import pad_room as R  # noqa: E402

POSES = {"rear stop": (R.STOP, 0.0), "latched": (-180.5, 0.0), "front pads as A. Slider is saved": (-179.4, 0.0), "closer pads under the guide's end": (-176.8, 0.0),
         "mid-travel": (-100.0, 0.0), "stowed": R.on_arc(R.STOWED)}
o = {"label": "simulated on CAD geometry, mm, negative = overlap", "poses_rear_pin_x": {k: round(float(v[0]), 2) for k, v in POSES.items()}}
for name, src in zip(("before", "after"), sys.argv[1:3]):
    z = {k: v for k, v in np.load(src).items() if "Oblong Slider" in k or "BoltGuide" in k}
    row = {}
    for k, p in POSES.items():
        g = {}
        for r in R.room(z, [p]):
            g[r["pin"]] = min(g.get(r["pin"], 9), r["gap"])
        row[k] = g or None
        print(name, k, g, flush=True)
    for up in (0.05, 0.1):          # the guide lowered = the pads lifted, along the whole travel
        g = {}
        for r in R.room({k: v - [0, 0, up] if "BoltGuide" in k else v for k, v in z.items()}, R.poses(2.0)):
            g[r["pin"]] = min(g.get(r["pin"], 9), r["gap"])
        row[f"whole travel, pads {up} up"] = g
        print(name, up, g, flush=True)
    o[name] = row
(HERE / "poses.json").write_text(json.dumps(o, indent=1) + "\n", encoding="utf-8", newline="\n")
