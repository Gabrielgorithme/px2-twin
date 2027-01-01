"""Can SolidWorks hold the master? It draws a boundary surface between lines along the handle through a few section curves. Here: one section = the 5 Bezier points of a style spline from a smooth low line (hidden, under the parts) up to the crease; the surface through N such sections, against the master -> lines.json. Simulated geometry, no SolidWorks run."""
import json
import sys
sys.argv = ["x"]
sys.path.insert(0, "docs/handles/skin")
import numpy as np
from scipy.interpolate import CubicSpline
from scipy.special import comb
import build as B

LOW0 = B.LOW                                                         # the parts end above this
M = B.Master("docs/handles/skin/master.json")
x = np.linspace(-324, -264, 121)
k = np.polyfit(x, B.LOW(x), 3)
top = (np.polyval(k, x) - B.LOW(x)).max()
low = lambda v: np.polyval(k, v) - top
B.LOW = low
sec = lambda v: np.array(M.below(v, M.crease(v, B.SIDE_Y)))             # crease first
t = np.linspace(0, 1, 41)
b = np.array([[comb(4, i) * s ** i * (1 - s) ** (4 - i) for i in range(5)] for s in t])
o = {"label": "simulated geometry, no SolidWorks run", "low line q, least and most": [round(float(f(low(x))), 2) for f in (np.min, np.max)]}


def off(P):
    """height over the master of points (x, t, 3)"""
    q, h = P @ B.Q, P @ B.W
    return np.array([[h[i, j] - M.sec(x[i], q[i, j])[0] for j in range(len(t))] for i in range(len(x))])


def flips(P):
    """how often the bend along x changes sign, worst line"""
    d = np.gradient(np.gradient(P @ B.W, x, axis=0), x, axis=0)[3:-3]
    return int(max((np.diff(np.sign(v[abs(v) > 2e-4])) != 0).sum() for v in d.T))


true = np.array([b @ sec(v) for v in x])
for n in (3, 5, 7, 8, 9):
    s = -294 - 30 * np.cos(np.pi * np.arange(n) / (n - 1))             # closer together at the two ends
    c = CubicSpline(s, np.array([sec(v) for v in s]))
    P = np.einsum("tk,xkd->xtd", b, c(x))
    e = np.where(P @ B.Q > LOW0(x)[:, None] - .3, off(P), np.nan)        # where the parts are
    N = []
    for Z in (P, true):
        v = np.cross(np.gradient(Z, x, axis=0), np.gradient(Z, axis=1))
        N.append(v / np.linalg.norm(v, axis=2)[..., None])
    sl = np.where(np.isnan(e), np.nan, np.degrees(np.linalg.norm(np.cross(*N), axis=2)))
    i, j = np.unravel_index(np.nan_to_num(abs(e)).argmax(), e.shape)
    o[f"{n} sections"] = {"off the master, mm: most, mean": [round(float(np.nanmax(abs(e))), 3), round(float(np.nanmean(abs(e))), 3)], "most at": P[i, j].round(1).tolist(), "slope off, deg: most, mean": [round(float(np.nanmax(sl)), 2), round(float(np.nanmean(sl)), 2)], "bend sign changes along x, master and this": [flips(true), flips(P)]}
    print(n, o[f"{n} sections"])
o["sections: x -> five Bezier points (y, z), crease first, frame B, left side"] = {str(v): sec(v)[:, 1:].round(3).tolist() for v in np.round(-294 - 30 * np.cos(np.pi * np.arange(8) / 7), 2).tolist()}
# the other way round: seven lines ALONG the handle, each the exact degree-6 curve of the master in its own plane (planes square to q); a surface lofted across them
B.LOW = LOW0
n, lo, hi = 7, 6.9, 24.6
k7 = np.round((lo + hi) / 2 - (hi - lo) / 2 * np.cos(np.pi * np.arange(n) / (n - 1)), 2)
u, res = np.linspace(lo, hi, 90), {}
for end in ("not-a-knot", "natural"):                                # how a loft ends at its first and last line is the program's choice: two cases
    e, g = [], []
    for v in x:
        f = CubicSpline(k7, [M.sec(v, q)[0] for q in k7], bc_type=end)
        on = (u > LOW0(v) - .1) & (u < M.crease(v, B.SIDE_Y) + .1)
        e.append(abs(f(u) - [M.sec(v, q)[0] for q in u])[on].max())
        g.append(np.degrees(abs(np.arctan(f(u, 1)) - np.arctan([M.sec(v, q, 1)[1] for q in u])))[on].max())
    res["ends " + end] = {"off the master, mm, most": round(float(max(e)), 3), "slope off across, deg, most": round(float(max(g)), 2)}
T = lambda q: np.array([comb(M.r, i) * ((q - M.q[0]) / (M.q[1] - M.q[0])) ** i * (1 - (q - M.q[0]) / (M.q[1] - M.q[0])) ** (M.r - i) for i in range(M.r + 1)])
o["seven lines along the handle"] = {"how": "line at q = const, in the plane square to (0, 0.83867, 0.54464); its 7 control points: x evenly from -326 to -258, h out of the tilted plane along (0, 0.54464, -0.83867); place = (x, 0, 0) + q (0, 0.83867, 0.54464) + h (0, 0.54464, -0.83867), frame B, left side",
    "x of the control points": np.linspace(*M.x, M.p + 1).round(3).tolist(), "h by q": {str(q): (M.c @ T(q)).round(4).tolist() for q in k7.tolist()}, "loft across them": res}
print(res)
json.dump(o, open("docs/handles/skin/lines.json", "w", encoding="utf-8", newline="\n"), indent=1)
