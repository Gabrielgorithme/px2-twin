"""OTHER-EDGES: does the soft chin raise the stress at the slot corner, or is it the mesh? Both fields compared at the same points.
    python docs/cad/OTHER-EDGES/plate_same_points.py r5 | r3     -> plate_same_points_<r5|r3>.json   (simulated)
Today's stress tensor is interpolated to the soft plate's nodes round the governing spot (within 1.2 mm, over 150 MPa), then soft / today, point by point."""
import json
import sys

import numpy as np
from scipy.interpolate import LinearNDInterpolator

import plate_fe as F
import plate_pass1 as P1
from tools.fe import ccx

SPOT = {"R": ([4.30, -8.09, 9.60], [2.62, -7.52, 12.88]), "L": ([4.1, 8.09, 9.95], [4.6, 8.42, 8.77])}

TODAY = ("4187590c626daff2", "a1e7a025f7f5677d", "b6d956949d72294c")
SOFT = {"r5": ("cc607b1a56da7a7a", "5b5589075a55c19b", "2048cfe2163da26f"), "r3": ("9e27d7fd86f7c7d4", "60edd08628e937ee", "df7fb407c0aeee3b")}


def field(key, name):
    p = P1.C / key / f"{name}.frd"
    X = P1.nodes(p)
    return X, ccx.read_frd(p, len(X))["STRESS"]


def frd_name(key):
    return next((P1.C / key).glob("*.frd")).stem


out = dict(label="simulated", quantity="von Mises soft / today at the same points", rows={})
for tag, soft, today in zip(("R", "Rcoarse", "L"), SOFT[sys.argv[1]], TODAY):
    (Xt, St), (Xs, Ss) = field(today, frd_name(today)), field(soft, frd_name(soft))
    out["rows"][f"{tag}, peaks"] = dict(today=F.spots(Xt, ccx.von_mises(St), tag[0]), soft=F.spots(Xs, ccx.von_mises(Ss), tag[0]))
    print(tag, "u", {w: {k: v["u"] for k, v in q.items()} for w, q in out["rows"][f"{tag}, peaks"].items()})
    # the "front_edge" row of spots() reaches the slot corner (6 mm round the chin); this is the rounded chin alone
    out["rows"][f"{tag}, chin within 3.5 mm"] = q = {w: round(float((ccx.von_mises(S) * F.P.K)[np.hypot(X[:, 0] - F.TIP[0], X[:, 2] - F.TIP[1]) < 3.5].max()), 1)
                                                    for w, X, S in (("today_MPa", Xt, St), ("soft_MPa", Xs, Ss))}
    print(tag, "chin", q)
    for n, c in zip(("slot corner", "second spot"), SPOT[tag[0]]):
        mt, ms = np.linalg.norm(Xt - c, axis=1) < 2.0, np.linalg.norm(Xs - c, axis=1) < 1.2
        a = ccx.von_mises(LinearNDInterpolator(Xt[mt], St[mt])(Xs[ms]))
        b = ccx.von_mises(Ss[ms])
        k = np.isfinite(a) & (np.maximum(a, b) * F.P.K > 150)
        r = b[k] / a[k]
        hot = np.maximum(a, b)[k] >= np.quantile(np.maximum(a, b)[k], 0.9)
        out["rows"][f"{tag}, {n}"] = q = dict(points=int(k.sum()), median=round(float(np.median(r)), 4), hottest_tenth_median=round(float(np.median(r[hot])), 4), scatter_1sd=round(float(r.std()), 4))
        print(tag, n, q)
(F.HERE / f"plate_same_points_{sys.argv[1]}.json").write_text(json.dumps(out, indent=1) + "\n", encoding="utf-8", newline="\n")
