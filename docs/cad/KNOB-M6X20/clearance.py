"""KNOB-M6X20-CAD: smallest gap of the M6x20 shank, its new tip and the nut to every other part, with the knob anywhere in its
slot, both sides, Load and Preload. Neighbours: SolidWorks tessellation (mesh_dump.py -> scratch/knob_mesh.npz), points
0.5 mm apart at most; the shank against its own cable only at today's place, because the cable follows the knob; screw and nut are exact cylinders (nut at its corner radius). -> clearance.json

    python docs/cad/KNOB-M6X20/clearance.py
"""
import json
from pathlib import Path

import numpy as np

HERE = Path(__file__).parent
REPO = HERE.parents[2]
# slot-end centres of the R3.05 slot, read from Tensioner.SLDPRT (part x, z), and the part's place in frame B
SLOT = np.array([[57.507, 38.43], [50.5323, 40.0396], [46.094, 37.737]]) - [247.4868, 0]
Y0, STEP = -0.05, 0.5                             # the knobs are symmetric about y -0.05
KB = np.array([-190.5, 38.55])                    # today's place, (b)
CYL = {"shank": (3.0, 2.5, 18.7), "new tip (z 2.5-6.5)": (3.0, 2.5, 6.5), "nut": (5.774, 3.9, 8.9)}
OWN = ("CableKnob", "M6 Nut", "M6 Washer", "M6x20")


def sample(tri, h=0.5):
    """vertices and interior points of triangles, at most h apart, after splitting long edges"""
    while True:
        e = np.linalg.norm(tri - np.roll(tri, -1, axis=1), axis=2)
        big = e.max(1) > h
        if not big.any():
            return tri.reshape(-1, 3)
        t, k = tri[big], e[big].argmax(1)
        i = np.arange(len(t))
        a, b, c = t[i, k], t[i, (k + 1) % 3], t[i, (k + 2) % 3]
        m = (a + b) / 2
        tri = np.concatenate([tri[~big], np.stack([a, m, c], 1), np.stack([m, b, c], 1)])


def main():
    path = [KB]
    for p, q in zip(SLOT[:-1], SLOT[1:]):
        n = int(np.ceil(np.linalg.norm(q - p) / STEP))
        path += [p + (q - p) * i / n for i in range(n + 1)]
    path = np.array(path)
    z = np.load(REPO / "scratch/knob_mesh.npz")
    best = {}
    for key in z.files:
        cfg, name = key.replace("~", "/").split("|")
        if any(o in name for o in OWN):
            continue
        t = z[key]
        lo, hi = t.min(1), t.max(1)
        R = 25.0                                  # search window round the slots
        near = ((lo[:, 0] < path[:, 0].max() + R) & (hi[:, 0] > path[:, 0].min() - R) & (lo[:, 2] < 18.7 + R) & (hi[:, 2] > 2.5 - R)
                & (np.minimum(abs(lo[:, 1]), abs(hi[:, 1])) < path[:, 1].max() + R) & (np.maximum(abs(lo[:, 1]), abs(hi[:, 1])) > path[:, 1].min() - R))
        if not near.any():
            continue
        P = sample(t[near])
        for side in (1, -1):
            for k, (x, y) in enumerate(path):
                d = np.hypot(P[:, 0] - x, P[:, 1] - (side * y + Y0))
                for c, (r, z0, z1) in CYL.items():
                    if c == "shank" and k and "Cable" in name:
                        continue                  # the drawn cable stays at today's place; the real one moves with its knob
                    g = np.hypot(np.maximum(d - r, 0), np.maximum(np.maximum(z0 - P[:, 2], P[:, 2] - z1), 0))
                    i = int(g.argmin())
                    row = best.setdefault((c, name, cfg), [1e9])
                    if g[i] < row[0]:
                        best[(c, name, cfg)] = [round(float(g[i]), 2), side, [round(float(x), 2), round(float(side * y + Y0), 2)],
                                                [round(float(v), 2) for v in P[i]], "today's place" if k == 0 else "along the slot"]
    out = {"label": "simulated geometry (CAD tessellation)", "knob_positions_per_side": len(path), "slot_centres_B": (SLOT.tolist())}
    for c in CYL:
        rows = sorted(([v[0], n, cfg, *v[1:]] for (cc, n, cfg), v in best.items() if cc == c), key=lambda r: r[0])
        out[c] = rows[:12]
        print(c)
        for r in rows[:12]:
            print("  ", r)
    (HERE / "clearance.json").write_text(json.dumps(out, indent=1) + "\n", encoding="utf-8", newline="\n")


if __name__ == "__main__":
    main()
