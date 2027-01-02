"""TENS-TOPO: can the new part of the bar be milled from above and below only? Every facet must see straight up or straight down; the thinnest metal, up and down, is read too.

    python -m docs.tens_topo.mill [shape] ...     -> mill.json"""
from __future__ import annotations

import json
import sys

import numpy as np
import pyvista as pv

from docs.tens_topo import fit as F
from docs.tens_topo import judge as J


def look(shape):
    m = pv.wrap(F.surface(shape, 0.5)[0]).triangulate()
    t, p = m.faces.reshape(-1, 4)[:, 1:], m.points
    a, b, c = (p[t[:, i]] for i in range(3))
    n = np.cross(b - a, c - a)
    area = np.linalg.norm(n, axis=1) / 2
    n, mid = n / (2 * area[:, None]), (a + b + c) / 3
    new = (mid[:, 0] > -222.6) & (abs(mid[:, 1] + 0.05) > 9.05) & (area > 1e-4)
    r = np.hypot(mid[:, 0] - J.S[0], abs(mid[:, 1] + 0.05) - (J.S[1] + 0.05))
    solid = new & (r > 9.0)                                      # the knob's hole and seat are as today
    if (n[np.argmax(mid[:, 2])][2]) < 0:
        n = -n
    hidden, thin = 0.0, (99.0, None)
    for i in np.flatnonzero(solid & (abs(n[:, 2]) > 0.05)):
        up = np.sign(n[i, 2])
        q = mid[i] + [0, 0, 0.02 * up]
        if len(m.ray_trace(q, q + [0, 0, 60 * up])[0]):
            hidden += area[i]
        if up > 0 and n[i, 2] > 0.98:
            h = m.ray_trace(mid[i] - [0, 0, 0.02], mid[i] - [0, 0, 60])[0]
            if len(h):
                thin = min(thin, (float(np.linalg.norm(h[0] - mid[i])), mid[i].round(1).tolist()), key=lambda v: v[0])
    return dict(new_mm2=round(float(area[solid].sum()), 1), hidden_from_above_and_below_mm2=round(float(hidden), 2), thinnest_up_down_mm=round(thin[0], 2), at=thin[1])


if __name__ == "__main__":
    out = {s: look(s) for s in sys.argv[1:] or ["slim"]}
    print(out)
    f = J.B.HERE / "mill.json"
    f.write_text(json.dumps((json.loads(f.read_text(encoding="utf-8")) if f.exists() else {}) | out, indent=1) + "\n", encoding="utf-8", newline="\n")
