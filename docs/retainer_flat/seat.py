"""How far the foot lifts off the riser, and how much of it still presses, from finished solves. python -m docs.retainer_flat.seat KEY ..."""
import sys

import numpy as np

from docs.retainer_flat.post import WEB
from tools import fe

for key in sys.argv[1:]:
    f = fe.load(key).fields()
    X, T, B, U = f["nodes"], f["tets"], f["body"], f["disp"]
    p = np.unique(T[B == 0])
    s = p[abs(X[p, 2] - WEB) < 0.01]
    w = np.unique(T[B == 1])
    w = w[abs(X[w, 2] - WEB) < 0.01]
    from scipy.interpolate import LinearNDInterpolator
    gap = U[s, 2] - LinearNDInterpolator(X[w, :2], U[w, 2])(X[s, :2])
    k = np.isfinite(gap)
    i = np.nanargmax(gap)
    top = p[X[p, 2] > 36.5]
    print(key, f"largest lift {1e3 * gap[i]:.1f} um at", X[s[i], :2].round(1), f"| {100 * np.mean(gap[k] < 5e-4):.0f} % of the nodes still press | top of the post moves n {U[top, 1].mean():.3f}, s {U[top, 0].mean():.3f} mm")
