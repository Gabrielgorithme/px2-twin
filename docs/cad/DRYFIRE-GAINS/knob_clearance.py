"""DRYFIRE-GAINS: the knob screw's head, 0.4 mm higher with the smaller countersink, against every other part near it in Load and Preload.
Head: rim r 6.09, z 18.9 (knob top 22.0 less the cone) to 22.9 mm in frame B, taken as a full cylinder above the knob's top and as its 45 deg
cone below, at the place read from A. Handles after the edit (scratch/dgg/handles.npz). Neighbours: KNOB-M6X20-CAD's tessellation of PX2 (12-22).
    python docs/cad/DRYFIRE-GAINS/knob_clearance.py <handles.npz> <knob_mesh.npz>    -> knob_clearance.json"""
import json
import sys
from pathlib import Path

import numpy as np

T = np.array([-130.35, -0.05, 23.0])           # A. Handles -> frame B (knob -60.15 -> -190.5; Tensioner origin z 23)
H, Z = np.load(sys.argv[1]), np.load(sys.argv[2])
OWN = ("CableKnob", "M6x20", "M6 Nut", "M6 Washer")
LIM = 8.0


def near_points(tri, lo, hi, h=0.3):
    """points of these triangles inside the box, at most h apart"""
    out = []
    while len(tri):
        tri = tri[((tri.min(1) < hi) & (tri.max(1) > lo)).all(1)]
        e = np.linalg.norm(tri - np.roll(tri, -1, axis=1), axis=2)
        big = e.max(1) > h if len(tri) else np.zeros(0, bool)
        out.append(tri[~big].reshape(-1, 3))
        t = tri[big]
        if not len(t):
            break
        k, i = e[big].argmax(1), np.arange(len(t))
        a, b, c = t[i, k], t[i, (k + 1) % 3], t[i, (k + 2) % 3]
        m = (a + b) / 2
        tri = np.concatenate([np.stack([a, m, c], 1), np.stack([m, b, c], 1)])
    return np.concatenate(out) if out else np.zeros((0, 3))


rows, read = [], {}
for i in "12":
    s, n = H[f"M6x20_Countersunk-{i}"] + T, H[f"M6_Nut-{i}"] + T
    top, tip, c = float(s[..., 2].max()), float(s[..., 2].min()), (s.reshape(-1, 3).max(0) + s.reshape(-1, 3).min(0)) / 2
    rim = float(np.hypot(s[..., 0] - c[0], s[..., 1] - c[1]).max())
    read[i] = dict(head_top_z=round(top, 2), rim_r=round(rim, 2), tip_z=round(tip, 2), tip_past_nut=round(float(n[..., 2].min()) - tip, 2),
                   thread_in_nut=round(float(n[..., 2].max() - n[..., 2].min()), 2))
    lo, hi = np.array([c[0] - rim - LIM, c[1] - rim - LIM, 18.0 - LIM]), np.array([c[0] + rim + LIM, c[1] + rim + LIM, top + LIM])
    for key in Z.files:
        cfg, name = key.replace("~", "/").split("|")
        if any(o in name for o in OWN):
            continue
        p = near_points(Z[key], lo, hi)
        if not len(p):
            continue
        r, z = np.hypot(p[:, 0] - c[0], p[:, 1] - c[1]), p[:, 2]
        gaps = {}
        for tag, tp in (("new", top), ("old", top - 0.4)):
            zz = np.linspace(tp - 3.2, tp, 65)[:, None]            # the head's side line: 45 deg cone, rim at the top
            g = np.min(np.hypot(np.maximum(r - (rim - (tp - zz)), 0), z - zz), 0)
            gaps[tag] = round(float(g.min()), 2)
        if gaps["new"] < LIM:
            rows.append([int(i), name, cfg, gaps["old"], gaps["new"]])
        print(i, cfg, name, len(p), gaps, flush=True)
rows.sort(key=lambda r: r[-1])
out = {"label": "simulated geometry (CAD tessellation)", "read_after_edit": read, "columns": ["side", "part", "configuration", "head gap before, mm", "head gap now, mm"], "rows": rows}
(Path(__file__).parent / "knob_clearance.json").write_text(json.dumps(out, indent=1) + "\n", encoding="utf-8", newline="\n")
print(json.dumps(read), rows[:10])
