"""Largest distance between two Tensioner STEPs away from the two slots (compare.py's meshes), both ways: did anything but the slot move?

    python docs/cad/MOUNT-TAKEUP/compare_rest.py NEW.step OLD.step"""
import sys
from pathlib import Path

import numpy as np
import trimesh

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "DRYFIRE-PARTS-CAD"))
from compare import surface  # noqa: E402

LEG = [(-57.35, -38.9), (-54.749, -36.558), (-46.094, -37.737), (-50.532, -40.04), (-57.507, -38.43)]     # both slots' points, -X and -|Z|


def away(p, r=6.2):
    """Not on a slot's wall or its edge breaks."""
    q = np.c_[-p[:, 0], -np.abs(p[:, 2])]
    ok = np.ones(len(p), bool)
    for a, b in zip(LEG, LEG[1:]):
        a, b = np.array(a), np.array(b)
        s = np.clip((q - a) @ (b - a) / ((b - a) @ (b - a)), 0, 1)
        ok &= np.linalg.norm(q - a - s[:, None] * (b - a), axis=1) > r
    return ok


A, B = (surface(p) for p in sys.argv[1:3])
print("volumes", round(abs(A.volume), 1), round(abs(B.volume), 1))
for n, a, b in (("new to old", A, B), ("old to new", B, A)):
    p = np.unique(np.r_[a.vertices[np.unique(a.faces)], a.triangles_center], axis=0)
    p = p[away(p)]
    d = np.concatenate([trimesh.proximity.closest_point(b, q)[1] for q in np.array_split(p, 40)])
    i, out = np.argsort(-d), []
    while len(i) and len(out) < 5:
        out.append((round(float(d[i[0]]), 3), p[i[0]].round(2).tolist()))
        i = i[np.linalg.norm(p[i] - p[i[0]], axis=1) > 2]
    print(n, out)
