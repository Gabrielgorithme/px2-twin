"""Points on the computed R3.5 rolling-ball face (build_step.ball), inside the plate's outline, both sides: written
into the SolidWorks read script (readback.py), which returns each point's distance to the live Fillet25 face."""
import json
import math
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
from build_step import R, ball  # noqa: E402


def points(r=R):
    a, n = np.array([26.66470870713166, 12.55]), np.array([-0.967683, 0.252171])
    out = []
    for s in np.linspace(0.05, 0.40, 15):
        e, c, t = ball(s, r)
        u, v = (e - c) / r, (t - c) / r
        w = math.acos(float(u @ v))
        for k in np.linspace(0, 1, 9):
            p = c + r * (math.sin((1 - k) * w) * u + math.sin(k * w) * v) / math.sin(w)
            q = p[[0, 2]] - a
            behind = (np.hypot(*q) < 2.0) or (q @ n > -2.0 and q[1] > (-2.0 * n)[1])
            if not behind:
                out += [[p[0], p[1], p[2]], [p[0], p[1], -p[2]]]
    return np.round(np.array(out), 6).tolist()


if __name__ == "__main__":
    print(json.dumps(points()))
