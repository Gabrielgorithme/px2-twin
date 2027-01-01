"""Largest distance between a part drawn in SolidWorks and the solved STEP, both ways: points exactly on one surface against a fine mesh of the other (chord error about 0.002 mm at R6).

    python docs/cad/KNOB-B-CAD/compare.py drawn.step solved.step"""
import sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import numpy as np
import trimesh

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "DRYFIRE-PARTS-CAD"))
import compare as C  # noqa: E402


def one(ab):
    a, b = C.surface(ab[0], 1.5, 40), C.surface(ab[1], 1.5, 130)
    p = a.vertices[np.unique(a.faces)]
    d = np.concatenate([trimesh.proximity.closest_point(b, q)[1] for q in np.array_split(p, max(1, len(p) // 1500))])
    i, out = np.argsort(-d), []
    while len(i) and len(out) < 6:
        out.append((round(float(d[i[0]]), 4), p[i[0]].round(2).tolist()))
        i = i[np.linalg.norm(p[i] - p[i[0]], axis=1) > 1.5]
    return len(p), out


if __name__ == "__main__":
    a, b = sys.argv[1:3]
    with ProcessPoolExecutor(2) as ex:
        for name, r in zip(("drawn to solved", "solved to drawn"), ex.map(one, [(a, b), (b, a)])):
            print(name, *r)
