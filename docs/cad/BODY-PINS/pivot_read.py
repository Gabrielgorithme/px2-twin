"""Arm's highest stresses round the hinge hole of a finished pivot solve, loaded side (+x) apart, with the neighbours, to tell a single-node spike from a stress.
    python docs/cad/BODY-PINS/pivot_read.py <key> ..."""
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[3]))
from tools import fe

for key in sys.argv[1:]:
    f = fe.load(key).fields()
    X, vm, a = f["nodes"], f["vm"], np.unique(f["tets"][f["body"] == 0])
    r, th = np.hypot(X[a, 0], X[a, 1]), np.degrees(np.arctan2(X[a, 1], X[a, 0]))
    hub = r < 6
    side = hub & (np.abs(th) < 45)
    print(key, "loaded side within 45 deg:", round(float(vm[a[side]].max())), X[a[side]][vm[a[side]].argmax()].round(2).tolist(), flush=True)
    for j in a[hub][np.argsort(vm[a[hub]])[::-1][:4]]:
        d = np.linalg.norm(X[a] - X[j], axis=1)
        print("   ", round(float(vm[j])), X[j].round(2).tolist(), "neighbours within 0.5:", np.sort(vm[a[(d < .5) & (d > 0)]])[::-1][:5].round().astype(int).tolist())
