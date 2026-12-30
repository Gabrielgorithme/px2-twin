"""SHOT-RING: the Tensioner's arm, the cable knob and its screw, swinging in ordinary shots, every swing counted.

    python -m docs.ballistics.shot_ring.arm [lip | grip] ...        -> arm.json

PARTS-RING's part, mesh, holds and loads (docs/dryfire/ring_parts/swing.py, tensioner.py), today's shape (not yet TENSIONER-EDGE-CAD's), fed with the cable's pull at the knob from push.py's shots (root still), 50 ms each.
`peak`: highest von Mises; `one pull`: count.py's, against 338 MPa from 0 to max. Rows whose steady part is the screw's squeeze (knob hole's edge, knob, screw) are counted on their swings alone: `one swing`, a factor
on the cable's share of the row. Per side, N, MPa. Simulated on assumed weight, damping and hold."""
from __future__ import annotations

import json
import math
import sys
from pathlib import Path

import numpy as np

from docs.ballistics.shot_ring import count as C

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(C.REPO / "docs/dryfire/ring_parts"))
import hist as H  # noqa: E402
import modal as Mo  # noqa: E402
import swing as W  # noqa: E402
import tensioner as Q  # noqa: E402

HOLE = (-190.49, 38.5)
OTHERS = {"knob hole's edge under the washer": (0, (*HOLE, 9.0), 9.0), "knob, groove": (1, (HOLE[0] - 7.5 * Q.D[0], HOLE[1] - 7.5 * Q.D[1], 21.0), 3.0), "screw, thread by the nut": (2, (*HOLE, 9.6), 4.2)}


def one_swing(x: np.ndarray) -> float:
    """The swing from 0 that does one shot's harm when a steady pull sets the mean: sizes only."""
    return float(sum(n * (hi - lo) ** (1 / C.B) for lo, hi, n in C.swings(x, 0.02 * float(x.max()))) ** C.B)


def main(hold: str) -> dict:
    z = W.fine()
    p = Q.part(z, (Q.AL, Q.AL, Q.ST), hold)
    f, _, _ = Q.pull(p)
    u = p.solve(f)
    fr, phi = p.modes(28)
    fr, phi = fr[fr < 42e3], phi[:, fr < 42e3]
    gen = phi.T @ f / (2 * math.pi * fr) ** 2
    out = dict(nodes=p.n, Hz=[round(float(x)) for x in fr[:4]], crowds={})
    T = {}
    for n, (b, c, r) in {**{k: (0, *v) for k, v in W.ZONES.items()}, **OTHERS}.items():
        i, ss = p.stress(u, c, r, b)
        sn = p.stress(phi, c, r, b)[1]
        most = Mo.mises(ss[:, :, 0]) + (Mo.mises(np.moveaxis(sn, 1, 2)) * np.abs(gen)).sum(1)
        k = np.unique(np.r_[np.argsort(-most)[:40], np.argsort(-Mo.mises(ss[:, :, 0]))[:15]])
        T[n] = (i[k], np.concatenate([ss[k].transpose(2, 0, 1), (sn[k] * gen).transpose(2, 0, 1)]))      # loads: the pull itself, then each shape's lag; nodes; 6
    for crowd in ("190stiff", "250"):
        R = [r["cable"] for r in C.runs("still", crowd).values()]
        if not R:
            continue
        o = out["crowds"][crowd] = dict(runs=len(R), cable_N=C.spread([c.max() for c in R]), cable_one_pull_N=C.spread([C.one_pull(c) for c in R]))
        for zeta in (0.02, 0.05):
            v = {n: [] for n in T}
            for c in R:
                x = np.vstack([c, [H.sdof(c, q, zeta, 2e-6) - c for q in fr]])
                for n, (_, S) in T.items():
                    at = Mo.mises(S[0])
                    V = np.concatenate([Mo.mises(np.tensordot(x[:, a:a + 2000:2].T, S, 1)) for a in range(0, x.shape[1], 2000)])      # every 4 us; instants, nodes
                    best = (0.0, 0.0, 0)
                    for j in np.argsort(-V.max(0))[:3]:
                        s, _ = C.along_worst(S[:, j], x, 2 * int(V[:, j].argmax()))
                        a = (C.one_pull(s), one_swing(s), int(j))
                        best = max(best, a)
                    j = int(at.argmax())
                    v[n].append((at.max() * c.max(), V.max(), best[0], best[1], at[best[2]] * c.max(), best[2], at[j] * one_swing(c)))
            g = o[f"{zeta:g}"] = {}
            for n, a in v.items():
                a = np.array(a)
                q = np.percentile(a, 90, axis=0)
                w = p.X[T[n][0][int(np.median(a[:, 5]))]].round(1).tolist()
                g[n] = dict(at_once_MPa=round(q[0], 1), swinging_MPa=round(q[1], 1), one_pull_MPa=round(q[2], 1), one_pull_high_MPa=round(float(a[:, 2].max()), 1), u_counted=round(q[2] / C.F75, 3), one_swing_MPa=round(q[3], 1),
                            swing_factor=round(float(q[3] / q[0]), 3), swing_factor_if_it_followed_at_once=round(float(q[6] / q[0]), 3), at=w)
                print(hold, crowd, zeta, n, g[n], flush=True)
    return out


if __name__ == "__main__":
    db = json.loads((HERE / "arm.json").read_text(encoding="utf-8")) if (HERE / "arm.json").is_file() else {"label": "simulated on assumed weight, damping and hold; nine shots in ten of each crowd"}
    for h in sys.argv[1:] or ["lip", "grip"]:
        db[h] = main(h)
        (HERE / "arm.json").write_text(json.dumps(db, indent=1) + "\n", encoding="utf-8", newline="\n")
