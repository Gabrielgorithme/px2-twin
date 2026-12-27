"""HANDLE-DESIGN-6: pulled before the click: over which stretch, in mm short of home at the grip end, can the lock hold at first and then let go?

The catalogue's own engine (C:/PX2work/scratch/handle_catalogue/check/halflock/engine.py, read only: flat, rigid, friction 0.08 to 0.3, edges broken 0.2 mm)
on this design's two locks: down the key's second bar on the tongue, folded the key in the cam. Run: C:/Users/gabri/.venvs/px2-twin/Scripts/python.exe docs/handles/fold/option6/band.py  -> numbers.json, "band"
"""
import contextlib
import io
import json
import math
import os
import sys
import tempfile

import numpy as np

import links as L
from links import A, B, D, HERE, I

sys.path[:0] = ["C:/PX2work/scratch/handle_catalogue/check/halflock"]
import engine as E  # noqa: E402

END = np.array(I.g(I.U_END, 21))
F0, F1 = 17.0, 25.0                                               # the two springs together, seated and open, N (assumed)
XS = tuple(round(0.25 * i, 2) for i in range(1, 45))


def band():
    X, _, b = L.path()
    rel = np.degrees(b - X[:, 2])                                  # the long link seen from the handle, 0 .. REL
    end = np.array([q[:2] + L.R(q[2]) @ (END - A) for q in X])     # the way of the grip end itself: the handle's turn is not even near the folded end
    way = np.r_[0, np.cumsum(np.linalg.norm(np.diff(end, axis=0), axis=1))]
    M_, G = E.slider(L.U)
    Q = lambda v: F0 + (F1 - F0) * v / D["travel"]
    f = lambda x: float(np.interp(x, way[-1] - way[::-1], rel[::-1]))
    ends = {"folded": E.Lock([(E.brk(L.key_end()), E.brk(L.long_link()))], lambda x: E.Ro(-f(x), B), M_, D["travel"], Q, G, b=10)}
    S_ = np.linspace(0, 1, len(way))

    def on_bow(x):                                                 # the handle x mm short of its down place, as a matrix
        a, th, _, _ = L.pose(float(np.interp(x, way, S_)))
        r = L.R(th)
        t = a - r @ A
        return np.array([[r[0, 0], r[0, 1], t[0]], [r[1, 0], r[1, 1], t[1]], [0, 0, 1.0]])
    ends["down"] = E.Lock([(E.brk(L.bar_nose()), E.brk(L.tongue()))], on_bow, M_, D["travel"], Q, G, b=10)
    cwd = os.getcwd()
    os.chdir(tempfile.mkdtemp())
    with contextlib.redirect_stdout(io.StringIO()):
        o = E.run("x", ends, xs=XS)
    os.chdir(cwd)
    r = {}
    for e, q in o.items():
        c = [k for k in q["rows"] if k["k"] == "C"]
        r[e] = {"slips_mm_short_of_home": q["sum"]["C"], "key_still_out_mm": [c[0]["v"], c[-1]["v"]] if c else None, "holds_the_full_pull_to_mm": q["sum"]["D_to"]}
    return r


if __name__ == "__main__":
    r = band()
    print(json.dumps(r))
    f = HERE / "numbers.json"
    d = json.loads(f.read_text(encoding="utf-8"))
    d["band"] = r
    f.write_text(json.dumps(d, indent=1) + "\n", encoding="utf-8", newline="\n")
