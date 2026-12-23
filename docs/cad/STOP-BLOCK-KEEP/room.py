"""STOP-BLOCK-KEEP: least gap of the clip alone to the sear and trigger groups over their whole travel (simulated, rigid, 2D cuts).

The parts are the display triangles of A. Slider's faces, in the block's part frame (scratch/sbk/<part>.npy, triangles as
n x 3 x 3 mm, written by sw_tess.py), cut every 0.5 mm over the clip's length and turned about their pivots.
Sear: -5 to 48.5 deg open (SEAR-CAD's room end). Trigger: -1.1 (safe stop) to 21.75 deg pulled (TRIG-STOP-TRIM).
    python docs/cad/STOP-BLOCK-KEEP/room.py  ->  room.json
"""
import json
import math
import sys
from pathlib import Path

import numpy as np
import trimesh
from shapely import affinity
from shapely.geometry import MultiLineString, Polygon

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import shape as s  # noqa: E402

DATA = HERE.parents[2] / "scratch/sbk"
SEAR = ("Sear-1", "SearRoller-1", "SearRollerAxle-1", "SearNeedle", "3x10 Dowel", "M2 Washer")
TRIG = ("TriggerLeft-1", "TriggerRight-1", "TriggerReleaseBlock-1", "TriggerBlockDowel-1")
TRIG_PIVOT = (10.397, 17.976)          # TriggerPivotPin-3's axis in the block's frame
c = s.corners()


def arc(q, a0, a1):
    return [s.off(q, s.T * math.cos(math.radians(a)), s.T * math.sin(math.radians(a))) for a in np.linspace(a0, a1, 60)]


clip = Polygon([s.F1, c["A"], *arc(s.F, -90, 0), *arc(s.S, 0, 90), c["G"], c["H"], s.S, s.F])
out = {"_label": "simulated, rigid, 2D cuts every 0.5 mm; mm; [least gap, at deg]", "clip_area_mm2": round(clip.area, 3)}
for p in sorted(DATA.glob("*.npy")):
    n = p.stem
    if not n.startswith(SEAR + TRIG):
        continue
    v = np.load(p).reshape(-1, 3)
    m = trimesh.Trimesh(v, np.arange(len(v)).reshape(-1, 3), process=False)
    cuts = [trimesh.intersections.mesh_plane(m, [1, 0, 0], [x, 0, 0]) for x in np.arange(s.X0 + 0.01, s.X1, 0.5)]
    segs = [q[:, 1:] for k in cuts for q in k]
    if not segs:
        continue
    g = MultiLineString(segs)
    if n.startswith(SEAR):
        turns, pivot, sign = np.arange(-5, 48.6, 0.5), (0, 0), 1
    else:
        turns, pivot, sign = np.arange(-1.1, 21.76, 0.457), TRIG_PIVOT, -1
    out[n] = min([round(clip.distance(affinity.rotate(g, sign * a, origin=pivot)), 3), round(float(a), 1)] for a in turns)
    print(n, out[n])
(HERE / "room.json").write_text(json.dumps(out, indent=1) + "\n", encoding="utf-8", newline="\n")
