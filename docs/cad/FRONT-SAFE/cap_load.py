"""FRONT-SAFE: what the two M3 cap screws of a limb clamp carry, read from solves that already exist (no new solve).

docs/dryfire/clamp_bore/bore.py joins the axle cap (ExtLimbClamp) to the clamp only through two pads r 3.2 under the screws, across a 0.6 mm gap
(part y -8.0 to -7.4). The stress on a cut through that gap is all the cap gets from the clamp: summed per pad it is the force and moment one
screw's joint must pass. Part frame: y runs along the screws, + from the cap into the clamp, z along the axle.

    python docs/cad/FRONT-SAFE/cap_load.py      -> cap_load.json
"""
import json
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[2]))
from docs.fe.crosscheck import bow_geom as BG  # noqa: E402
from tools import fe  # noqa: E402

KEYS = {"today, dry fire 4750 N": "d4b41547a7c5951e", "today, dry fire 4750 N, finer": "e3d47bc4971118e8", "one-piece, dry fire 4750 N": "dfc64baad08b17da",
        "one-piece, dry fire 4750 N, finer": "12b3e73eab4f47de", "today, shot 1815 N": "3e51a45c66c3dbef", "one-piece, shot 1815 N": "b52649be83fae4da"}
PADS = {"inner (x 3.5)": 3.493, "outer (x 16.5)": 16.507}


def cut(f, L, S, y, xc, h=0.05):
    """Force (N) and moment (N mm) about the pad's centre, that the clamp side puts on the cap side, over the plane y."""
    T = f["tets"][:, :4]
    P = L[T]
    k = (f["body"] == 0) & (P[..., 1].min(1) < y) & (P[..., 1].max(1) > y) & (np.hypot(P[..., 0] - xc, P[..., 2] + 13).min(1) < 3.4)
    T, P = T[k], P[k]
    g = np.arange(-3.3, 3.3, h) + h / 2
    q = np.array([[xc + a, y, -13 + b] for a in g for b in g])
    done, F, M = np.zeros(len(q), bool), np.zeros(3), np.zeros(3)
    for t, p in zip(T, P):
        A = np.linalg.inv(np.vstack([p.T, np.ones(4)]))
        w = np.c_[q, np.ones(len(q))] @ A.T
        m = ~done & (w > -1e-9).all(1)
        if not m.any():
            continue
        done |= m
        s = w[m] @ S[t].reshape(4, 9)
        tr = s.reshape(-1, 3, 3)[:, :, 1] * h * h              # traction on the +y face of the cap side
        F += tr.sum(0)
        M += np.cross(q[m] - [xc, y, -13], tr).sum(0)
    return F, M, done.sum() * h * h


def main():
    out = {"label": "simulated, read from existing solves", "frame": "clamp part frame; y + = pulls the cap toward the clamp (screw in tension)"}
    for name, key in KEYS.items():
        r = fe.load(key)
        f = r.fields()
        R = BG.R_CLAMP
        L = (f["nodes"] - BG.T_CLAMP) @ R.T
        s = f["stress"][:, [0, 3, 5, 3, 1, 4, 5, 4, 2]].reshape(-1, 3, 3)
        S = np.einsum("ij,njk,lk->nil", R, s, R)
        d = {}
        for p, xc in PADS.items():
            rows = [cut(f, L, S, y, xc) for y in (-7.85, -7.7, -7.55)]
            F, M = np.mean([a[0] for a in rows], 0), rows[1][1]
            d[p] = dict(F_N=F.round(0).tolist(), M_Nmm=M.round(0).tolist(), area=round(rows[1][2], 1), axial_N=round(F[1]), sideways_N=round(float(np.hypot(F[0], F[2]))),
                        spread_axial_N=round(float(np.ptp([a[0][1] for a in rows]))))
        c = L[np.unique(f["tets"][f["body"] == 0])]
        out[name] = {"key": key, "reaction_part_frame_N": {k: (R @ np.array(v)).round(0).tolist() for k, v in r["reactions"].items()}, "pads": d}
        print(name, json.dumps(out[name]), flush=True)
    (HERE / "cap_load.json").write_text(json.dumps(out, indent=1) + "\n", encoding="utf-8", newline="\n")


main()
