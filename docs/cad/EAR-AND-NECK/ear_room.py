"""EAR-AND-NECK: room round the metal the bracket's ear gains (low ear and bend, part x -5 to 12.5), against every part of the 27 December mesh set
as drawn, and against the sear over its whole swing (as docs/cad/SMALL-PARTS/stop_screw_room.py). Rigid, points sampled on the surfaces.
    python docs/cad/EAR-AND-NECK/ear_room.py      -> ear_room.json"""
import json
import sys
from pathlib import Path

import numpy as np
import trimesh

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[2]))
from tools import pad_room  # noqa: E402

O = np.array([-221.147, -0.05, 23.0])                                  # the bracket in frame B
BOXES = [((-5, -7.5, 1.0), (12.5, -5, 9.0)), ((-5, -7.0, 0.0), (12.5, -2.5, 3.0))]      # low ear; bend, taken as a full box
SEAR = (-195.4327, 9.5901)
OWN = ("BoltHoldBracket", "Tensioner", "M3x8 Countersunk", "2x10 Dowel")               # itself, what it stands on, its screws, the stop pin that went on 28 December


def gap(p):
    q = p - O
    return min(float(np.linalg.norm(np.maximum(np.maximum(np.array(a) - q, q - np.array(b)), 0), axis=1).min()) for a, b in BOXES)


def main():
    out = {}
    for n, t in pad_room.mesh_parts("px2_2026-12-27").items():
        t = np.asarray(t, float).reshape(-1, 3, 3)
        b = t.reshape(-1, 3)
        if any(k in n for k in OWN) or (b.min(0) > O + (30, 10, 25)).any() or (b.max(0) < O - (20, 20, 15)).any():
            continue
        m = trimesh.Trimesh(b, np.arange(len(b)).reshape(-1, 3), process=False)
        p = np.vstack([trimesh.sample.sample_surface(m, 60000, seed=1)[0], b])
        g = gap(p)
        if "Sear#" in n:
            for a in np.radians(np.arange(-3.5, 49, 1)):
                x, z = p[:, 0] - SEAR[0], p[:, 2] - SEAR[1]
                g = min(g, gap(np.c_[x * np.cos(a) - z * np.sin(a) + SEAR[0], p[:, 1], x * np.sin(a) + z * np.cos(a) + SEAR[1]]))
        if g < 12:
            out[n] = round(g, 2)
    out = dict(sorted(out.items(), key=lambda q: q[1]))
    (HERE / "ear_room.json").write_text(json.dumps({"label": "simulated, rigid, mm", "gaps": out}, indent=1) + "\n", encoding="utf-8", newline="\n")
    print(out)


if __name__ == "__main__":
    main()
