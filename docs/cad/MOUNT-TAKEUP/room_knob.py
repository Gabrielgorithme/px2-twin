"""MOUNT-TAKEUP: room round the largest knob and its cable eye over the whole twin cycle, dry fire included (`simulated`, distances to the twin's meshes).

The eye lies in the groove, so its outside is a disc of the groove's floor + one served leg (2.96); the two legs run from it to the throat.
    PYTHONPATH=. python docs/cad/MOUNT-TAKEUP/room_knob.py      -> room_knob.json"""
import json
from argparse import Namespace
from pathlib import Path

import numpy as np

from docs.dryfire.parts import cablepath as CP
from docs.dryfire.parts import geom as G
from docs.tens_resolve.slot_nose import clearance as C
from tools import twin_motion_check as tm
from tools.fe.twin import part_mesh

KNOB = np.array([-190.5, 38.5])
SKIP = CP.SKIP + ("M8",)
out = {"label": "simulated, distances to the twin meshes px2_2026-12-21, whole cycle with a dry fire", "knob_axis_B": KNOB.tolist()}
P = tm._payload(Namespace(payload=None, build="p2_pick", bolt_gr=190.0, ea_kN=300.0, dry_fire=True, smooth=True))
pm, _ = tm._mesh_files(None, "p2_pick")
owner = {n: pid for pid, p in pm["parts"].items() for n in p["nodes"]}
names = [p.get("node") or p.get("name") for p in json.loads((G.REPO / "data/meshes/px2_2026-12-21/parts.json").read_text(encoding="utf-8"))["parts"]]
M = {n: part_mesh(n) for n in names if not n.startswith(SKIP)}
a = np.radians(np.arange(0, 360, 6))
for floor in (15.0, 17.0):
    eye, top = floor / 2 + 2.957, floor / 2 + 1.5
    best = {}
    for i in range(0, len(P["samples"]), 6):
        s = P["samples"][i]
        for sd in (1, -1):
            K = KNOB * [1, sd]
            q = np.vstack([np.c_[K + r * np.c_[np.cos(a), np.sin(a)], np.full(len(a), z)] for r, z in ((eye, 21.0), (eye - 0.6, 22.3), (eye - 0.6, 19.7), (top, 24.0))])
            for n, m in M.items():
                p = pm["parts"].get(owner.get(n), {})
                ride = p.get("ride_with")
                pose = (s.get("poses") or {}).get(owner.get(n))
                cad = p.get("cad_pose") if pose is not None else pm["parts"][ride]["cad_pose"] if ride else None
                pose = pose or ((s.get("poses") or {}).get(ride) if ride else None)
                if pose is None and i:
                    continue                                    # a part that does not move: once is enough
                y = tm._place(cad, pose, q) if pose is not None else q
                b = best.setdefault(n, [40.0, None])
                v, at = C.dist(m, y, b[0])
                if v < b[0]:
                    best[n] = [v, [i, f"{s['phase']}.{s['segment']}"]]
    out[f"groove floor D{floor:g}"] = dict(eye_outside_r=round(eye, 2), closest=sorted([[n, round(v, 2), w] for n, (v, w) in best.items() if w], key=lambda r: r[1])[:8])
    print(json.dumps(out[f"groove floor D{floor:g}"]), flush=True)
Path(__file__).with_suffix(".json").write_text(json.dumps(out, indent=1) + "\n", encoding="utf-8", newline="\n")
